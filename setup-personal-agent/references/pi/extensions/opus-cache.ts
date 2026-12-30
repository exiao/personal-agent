import type { ExtensionAPI } from '@earendil-works/pi-coding-agent';

type Block = { cache_control?: { type: string; ttl?: string } };
type Payload = Block & { model?: string; tools?: Block[]; system?: Block[]; messages?: { content: Block[] | string }[] };

// shortcut: T3 uses RPC for both roles. Prefer a public role flag when available.
async function mainThread() {
  const { T3CODE_HOME, T3CODE_THREAD_ID } = process.env;
  if (!T3CODE_THREAD_ID) return !T3CODE_HOME;
  try {
    const { DatabaseSync } = await import('node:sqlite');
    const db = new DatabaseSync(`${T3CODE_HOME}/userdata/statev2.sqlite`, { readOnly: true });
    try {
      return !!db.prepare(`SELECT 1 FROM orchestration_v2_projection_threads WHERE thread_id = ?
        AND json_type(payload_json,'$.lineage.relationshipToParent') IN ('null','text')
        AND coalesce(json_extract(payload_json,'$.lineage.relationshipToParent'),'root') IN ('root','fork')`).get(T3CODE_THREAD_ID);
    } finally { db.close(); }
  } catch { return false; }
}

export default function opusCache(pi: ExtensionAPI) {
  let main: Promise<boolean> | undefined;
  pi.on('before_provider_request', async (event, ctx) => {
    const body = event.payload as Payload;
    if (ctx.model?.provider !== 'hermes-claude' || body?.model !== 'claude-opus-5-6') return;
    if (!ctx.hasUI || !(await (main ??= mainThread()))) return;
    // Only extend existing Anthropic breakpoints, never nested tool inputs or schemas.
    function extend(block: Block) {
      if (block.cache_control?.type === 'ephemeral') {
        block.cache_control = { ...block.cache_control, ttl: '1h' };
      }
    }
    extend(body);
    if (Array.isArray(body.tools)) body.tools.forEach(extend);
    if (Array.isArray(body.system)) body.system.forEach(extend);
    for (const message of body.messages ?? []) {
      if (Array.isArray(message.content)) message.content.forEach(extend);
    }
    return body;
  });
}
