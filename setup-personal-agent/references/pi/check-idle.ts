import assert from 'node:assert/strict';
import setup from './extensions/codex-compaction.ts';
import { runtime } from './npm/node_modules/pi-cc-compaction/patches.ts';

// Run in a fresh pi --mode rpc --no-session -e ~/.pi/agent/check-idle.ts with /check-idle.
export default pi => pi.registerCommand('check-idle', { description: 'Test idle deadlines without model requests', handler() {
  const handlers = {};
  setup(new Proxy(pi, { get: (p,k) => k === 'on' ? (name,fn) => handlers[name]=fn : k === 'registerCommand' ? () => {} : p[k] }));
  const ctx = { sessionManager:{getSessionId:()=> 'test'}, isIdle:()=>true, hasPendingMessages:()=>false, getContextUsage:()=>({tokens}) };
  let tokens = 100000;
  const original = globalThis.setTimeout;
  const delays = [];
  try {
    globalThis.setTimeout = ((fn,ms)=>{delays.push(ms);return {}}) as any;
    for (const [modelKey, ttlMs, count, expected] of [
      ['opencodex/gpt-6.3-astra',1800000,100000,1350000], ['opencodex/gpt-6.3-astra',1800000,99999,0],
      ['other/model',1800000,100000,0], ['hermes-claude/claude-opus-5-6',3600000,100000,2700000]
    ] as const) {
      tokens=count; delays.length=0;
      runtime().captures.set('test',{at:Date.now(),modelKey,ttlMs,payload:{}});
      handlers.agent_settled({},ctx);
      assert.equal(delays.length,expected?1:0);
      if(expected) assert(Math.abs(delays[0]-expected)<1000);
    }
    console.error('idle checks passed');
  } finally {globalThis.setTimeout=original;runtime().captures.delete('test')}
}});
