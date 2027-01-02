import { Database } from "bun:sqlite";
import { readFileSync } from "node:fs";
import { homedir } from "node:os";

const base = homedir() + "/.t3";
const version = "0.1.18";
const age = 180_000;

export function deadline(row) {
  const request = JSON.parse(row.payload_json);
  const ref = request.nativeRequestRef;
  if (row.kind !== "user_input" || request.kind !== row.kind ||
      row.status !== "pending" || request.status !== row.status ||
      row.resolved_at !== null || request.resolvedAt !== null ||
      request.answers !== undefined || request.id !== row.runtime_request_id ||
      !row.thread_id || request.createdAt !== row.created_at ||
      ref?.driver !== "codex" || ref.strength !== "strong" ||
      !/^async:call_[\w-]+$/.test(ref.nativeId) ||
      request.responseCapability?.type !== "message") return Infinity;
  const time = Date.parse(row.created_at);
  return Number.isFinite(time) && new Date(time).toISOString() === row.created_at
    ? time + age : Infinity;
}

function pending(root) {
  const db = new Database(root + "/userdata/statev2.sqlite", { readonly: true });
  try {
    return db.query(`SELECT * FROM orchestration_v2_projection_runtime_requests
      WHERE status='pending' AND kind='user_input' AND resolved_at IS NULL`).all();
  } finally { db.close(); }
}

function runtime(root) {
  const server = JSON.parse(readFileSync(root + "/userdata/server-runtime.json","utf8"));
  if (server.serverVersion !== version || server.origin !== "http://127.0.0.1:" + server.port)
    throw Error("unsupported runtime");
  process.kill(server.pid, 0);
  return server;
}

// Use T3's headless session flow shortly before expiry. Never persist a token.
async function session(root, binary) {
  const child = Bun.spawn([binary, "auth", "session", "issue", "--base-dir", root,
    "--scope", "orchestration:operate", "--ttl", "1m", "--label", "Local question expiry",
    "--token-only"], { stdout:"pipe", stderr:"ignore", timeout:10000 });
  const token = (await new Response(child.stdout).text()).trim();
  if (await child.exited || !token || /\s/.test(token)) throw Error("session unavailable");
  return token;
}

export function dismiss(server, token, row) {
  const payload = { type:"thread.user-input.dismiss", commandId:crypto.randomUUID(),
    threadId:row.thread_id, requestId:row.runtime_request_id };
  return new Promise((resolve,reject) => {
    const ws = new WebSocket("ws://127.0.0.1:" + server.port + "/ws?orchestrationProtocol=2",
      { headers:{ Authorization:"Bearer " + token }, redirect:"manual" });
    const timer = setTimeout(fail, 5000);
    function fail() { clearTimeout(timer); reject(Error("dispatch failed")); ws.close(); }
    ws.onerror = fail;
    ws.onclose = () => { clearTimeout(timer); reject(Error("connection closed")); };
    ws.onopen = () => ws.send(JSON.stringify({ _tag:"Request", id:"1",
      tag:"orchestration.dispatchCommand", payload, headers:[] }) + "\n");
    ws.onmessage = ({data}) => {
      try {
        for (const line of data.trim().split("\n")) {
          const msg = JSON.parse(line);
          if (msg._tag !== "Exit" || msg.requestId !== "1") continue;
          if (msg.exit._tag !== "Success") return fail();
          clearTimeout(timer);
          resolve();
          ws.close();
        }
      } catch { fail(); }
    };
  });
}

export async function sweep(root=base, binary=root+"/runtime/versions/"+version+"/t3",
    read=pending, authorize=session, send=dismiss, now=Date.now, inspect=runtime, sleep=Bun.sleep) {
  const server = inspect(root);
  const rows = read(root);
  // Prepare the session before expiry so CLI startup does not extend the deadline.
  const horizon = now() + 3000;
  const due = rows.filter(row => deadline(row) <= horizon)
    .sort((a,b) => deadline(a)-deadline(b));
  if (due.length) {
    const token = await authorize(root,binary);
    for (const row of due) {
      const remaining = deadline(row) - now();
      if (remaining > 0) await sleep(remaining);
      const fresh = read(root).find(r => r.thread_id === row.thread_id &&
        r.runtime_request_id === row.runtime_request_id);
      if (!fresh || deadline(fresh) > now()) continue;
      const current = inspect(root);
      if (current.pid !== server.pid || current.port !== server.port) throw Error("server changed");
      await send(server,token,fresh);
      console.log(new Date().toISOString(), "dismissed");
    }
    return 500;
  }
  return Math.max(1, Math.min(5000, ...rows.map(deadline).map(t => t-now()-3000)));
}

if (import.meta.main) {
  let failed = false;
  while (true) {
    try {
      const delay = await sweep();
      if (failed) console.log(new Date().toISOString(), "resumed");
      failed = false;
      await Bun.sleep(delay);
    } catch {
      if (!failed) console.error(new Date().toISOString(), "expiry unavailable, retrying");
      failed = true;
      await Bun.sleep(10000);
    }
  }
}
