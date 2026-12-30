import { SettingsManager, type ExtensionAPI } from '@earendil-works/pi-coding-agent';

import compact from '../npm/node_modules/pi-cc-compaction/index.ts';
import { IdleCompactor, idleDelayMs, type IdleContext } from '../npm/node_modules/pi-cc-compaction/idle.ts';
import { runtime } from '../npm/node_modules/pi-cc-compaction/patches.ts';

// shortcut: remove this private planner override when upstream supports 30m caches.
const planner = IdleCompactor.prototype as any;
const originalPlan = planner.plan;
planner.plan = function (ctx: IdleContext) {
  const c = runtime().captures.get(ctx.sessionManager.getSessionId());
  if (c?.ttlMs !== 1_800_000 || !c.modelKey?.startsWith('opencodex/gpt-')) return originalPlan.call(this, ctx);
  if (this.ready(ctx)) return { due: c.at + idleDelayMs(c.ttlMs), requestAt: c.at };
};

export default function (pi: ExtensionAPI) {
  compact(pi);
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
      return base;
    };
    proto.getCompactionSettings = Object.assign(settings, original, { codexLimit: true });
  });
}
