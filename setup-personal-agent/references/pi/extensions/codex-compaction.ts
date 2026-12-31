import { SettingsManager, type ExtensionAPI, type ExtensionContext, type SessionBeforeCompactEvent } from '@earendil-works/pi-coding-agent';

import { handleCompaction } from '../npm/node_modules/pi-cc-compaction/compact.ts';
import { loadConfig } from '../npm/node_modules/pi-cc-compaction/config.ts';
import compact from '../npm/node_modules/pi-cc-compaction/index.ts';
import { IdleCompactor, idleDelayMs, type IdleContext } from '../npm/node_modules/pi-cc-compaction/idle.ts';
import { runtime } from '../npm/node_modules/pi-cc-compaction/patches.ts';
import { forkPlan } from '../npm/node_modules/pi-cc-compaction/plan.ts';

// shortcut: remove this private planner override when upstream supports 30m caches.
const planner = IdleCompactor.prototype as any;
const originalPlan = planner.plan;
planner.plan = function (ctx: IdleContext) {
  const c = runtime().captures.get(ctx.sessionManager.getSessionId());
  if (c?.ttlMs !== 1_800_000 || !c.modelKey?.startsWith('opencodex/gpt-')) return originalPlan.call(this, ctx);
  if (this.ready(ctx)) return { due: c.at + idleDelayMs(c.ttlMs), requestAt: c.at };
};

// GPT models compact through dot-packages/codex-compact (settings: pi-codex-compact.json). pi-cc-compaction
// keeps every other model, plus the idle timer for both.
const usesCodex = (model: any) => model?.provider === 'opencodex' && model.api === 'openai-responses';
// It also keeps a chat that moved to another model until its checkpoint has become a readable summary.
const codexOwns = (model: any, entries: any[]) => usesCodex(model)
  || entries.findLast((entry) => entry.type === 'compaction')?.details?.kind === 'pi-codex-remote-compaction';

// True when something was edited or removed after leafId from the part of the chat leafId had already sent.
const editedSince = (entries: any[], leafId?: string | null) => {
  const leaf = entries.findIndex((entry) => entry.id === leafId);
  return entries.slice(leaf + 1).some((e) => e.type === 'context_edit' && entries.findIndex((entry) => entry.id === e.targetId) <= leaf);
};
// pi-cc-compaction stays out when it is turned off or another session shares the process.
const active = () => loadConfig().compaction && runtime().activeSessions.size <= 1;

// Background compaction: near the limit, ask for pi-cc-compaction's cached summary while the agent keeps
// working, then use it when Pi compacts. Everything after the summarized request stays word for word.
function background(pi: ExtensionAPI) {
  type Job = { model: string; at: number; leafId?: string | null; abort: AbortController; done: Promise<any> };
  let job: Job | undefined;
  const drop = () => { job?.abort.abort(); job = undefined; };
  const key = (model: any) => `${model?.provider}/${model?.id}`;
  const lead = (limit: number) => Math.min(75_000, limit * 0.15);
  const limitFor = (model: any) => {
    const settings = runtime().settings?.getCompactionSettings(model);
    return settings?.enabled && model?.contextWindow ? model.contextWindow - settings.reserveTokens : undefined;
  };
  // T3's own background summary is uncached and shorter. Clearing its status keeps T3 from starting one.
  const muteT3 = (_event: unknown, ctx: ExtensionContext) => ctx.ui.setStatus('t3-compaction-point', undefined);

  pi.on('agent_start', muteT3);
  pi.on('model_select', (event, ctx) => { drop(); muteT3(event, ctx); });
  pi.on('session_compact', drop);
  pi.on('session_tree', drop);
  pi.on('session_shutdown', drop);
  pi.on('turn_end', (_event, ctx) => {
    const { model, modelRegistry, sessionManager, cwd, ui } = ctx;
    const tokens = ctx.getContextUsage()?.tokens;
    const limit = limitFor(model);
    if (job || !tokens || !limit || tokens < limit - lead(limit) || !active() || codexOwns(model, sessionManager.getBranch())) return;
    const plan = forkPlan(sessionManager.getSessionId(), model as any);
    if (!plan.ok) return;
    const abort = new AbortController();
    const branchEntries = sessionManager.getBranch();
    // 'manual' keeps this out of the automatic-compaction failure counters; hasUI false keeps it quiet.
    const done = handleCompaction(
      { reason: 'manual', preparation: { tokensBefore: tokens }, branchEntries, signal: abort.signal },
      { model, modelRegistry, sessionManager, cwd, ui, hasUI: false },
      { compaction: loadConfig().compaction },
    ).then((result) => result?.compaction, () => undefined);
    job = { model: key(model), at: tokens, leafId: plan.capture.leafId, abort, done };
  });

  return async (event: SessionBeforeCompactEvent, ctx: ExtensionContext) => {
    if (!active()) return drop();
    // Never summarize from a request that still holds edited or removed content: Pi's own compaction runs instead.
    const { captures } = runtime();
    const sessionId = ctx.sessionManager.getSessionId();
    if (editedSince(event.branchEntries, captures.get(sessionId)?.leafId)) captures.delete(sessionId);
    const current = job;
    if (!current || event.customInstructions || current.model !== key(ctx.model)) return;
    const { tokensBefore } = event.preparation;
    const limit = limitFor(ctx.model);
    // Too much arrived since: keeping it all would leave the context nearly full.
    if (!limit || tokensBefore - current.at > 2 * lead(limit)) return;
    const leaf = event.branchEntries.findIndex((entry) => entry.id === current.leafId);
    if (leaf < 0 || editedSince(event.branchEntries, current.leafId) || event.branchEntries.slice(leaf + 1).some((e) => e.type === 'compaction')) return;
    const cancelled = new Promise<'cancelled'>((resolve) => {
      if (event.signal.aborted) resolve('cancelled');
      event.signal.addEventListener('abort', () => resolve('cancelled'), { once: true });
    });
    const compaction = await Promise.race([current.done, cancelled]);
    if (compaction === 'cancelled') return { cancel: true };
    if (!active()) return drop();
    if (!compaction?.firstKeptEntryId || job !== current) return;
    return { compaction: { ...compaction, tokensBefore, details: { ...compaction.details, background: true } } };
  };
}

export default function (pi: ExtensionAPI) {
  let prepared: ReturnType<typeof background>;
  compact(new Proxy(pi, {
    get: (target, name) => name !== 'on' ? Reflect.get(target, name) : (event: string, handler: any) =>
      target.on(event as any, event !== 'session_before_compact' ? handler
        : async (e: any, ctx: any) => codexOwns(ctx.model, e.branchEntries) ? undefined : (await prepared(e, ctx)) ?? handler(e, ctx)),
  }));
  prepared = background(pi); // After compact(pi): its turn_end records the request this one reuses.
  // pi-cc-compaction overrides native model settings. Apply Codex's limit after it loads.
  pi.on('session_start', () => {
    const proto = SettingsManager.prototype;
    const original = proto.getCompactionSettings;
    if ('codexLimit' in original) return;
    const settings: typeof original = function (this: SettingsManager, model) {
      const base = original.call(this, model);
      const window = (model as { contextWindow?: number })?.contextWindow;
      if (model?.provider === 'opencodex' && model.id.startsWith('gpt-') && window && window > 500_000)
        base.reserveTokens = Math.max(base.reserveTokens, window - 500_000);
      if (usesCodex(model)) base.keepRecentTokens = this.getCompactionKeepRecentTokens(model);
      return base;
    };
    proto.getCompactionSettings = Object.assign(settings, original, { codexLimit: true });
  });
}
