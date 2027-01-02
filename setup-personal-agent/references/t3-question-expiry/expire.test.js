import {test, expect} from "bun:test";
import {sweep} from "./expire.js";

const start = "2026-01-01T00:00:00.000Z";
const due = Date.parse(start)+180000;
function card(changes={}) {
  const r = { id:"request",kind:"user_input",status:"pending",createdAt:start,resolvedAt:null,
    nativeRequestRef:{driver:"codex",strength:"strong",nativeId:"async:call_fixture"},
    responseCapability:{type:"message"},...changes };
  return {thread_id:"thread",runtime_request_id:r.id,kind:r.kind,status:r.status,
    created_at:r.createdAt,resolved_at:r.resolvedAt,payload_json:JSON.stringify(r)};
}
async function check(first, fresh=first, time=due) {
  const calls=[];
  let rows=first;
  const delay=await sweep("", "", ()=>rows, ()=>{calls.push("session");rows=fresh;return "test"},
    (_,__,row)=>calls.push(row.runtime_request_id),()=>time,()=>({pid:1,port:1}),ms=>calls.push(ms));
  return {calls,delay};
}
test("one millisecond early",async()=>{
  expect(await check([card()],undefined,due-1)).toEqual({calls:["session",1],delay:500});
});
test("exact deadline and resume after sleep",async()=>{
  for(const time of [due,due+19988000])
    expect((await check([card()],undefined,time)).calls).toEqual(["session","request"]);
});
test("exclude approvals, secrets, Pi, synchronous, weak, answered and malformed requests",async()=>{
  const cards = [{kind:"approval"},{kind:"secret"},{kind:"credential"},
    ...[{driver:"pi"},{nativeId:"call_sync"},{strength:"weak"}].map(change=>({
      nativeRequestRef:{driver:"codex",nativeId:"async:call_fixture",strength:"strong",...change}})),
    {responseCapability:{type:"live"}},{status:"resolved"},{status:"cancelled"},
    {resolvedAt:start},{answers:{}},{createdAt:"invalid"}].map(card);
  cards.push({...card(),status:"resolved"},{...card(),runtime_request_id:"different"});
  expect((await check(cards)).calls).toEqual([]);
});
test("response, removal, replacement, or reset during authentication",async()=>{
  for(const fresh of [[],[card({status:"resolved"})],[card({id:"other"})],
    [card({createdAt:new Date(due).toISOString()})],[{...card(),thread_id:"other"}]])
    expect((await check([card()],fresh)).calls).toEqual(["session"]);
});
test("multiple questions checked independently",async()=>{
  const rows=[card(),card({id:"second"})];
  expect((await check(rows,rows.slice(1))).calls).toEqual(["session","second"]);
});
test("fail closed on server restart", async()=>{
  let pid=0, sent=false;
  await expect(sweep("","",()=>[card()],()=>"test",()=>{sent=true},()=>due,
    ()=>({pid:++pid,port:1}))).rejects.toThrow("server changed");
  expect(sent).toBe(false);
});
test("prepare once, then dispatch in deadline order without crossing early",async()=>{
  let clock=due-2800;
  const second=card({id:"later",createdAt:new Date(Date.parse(start)+100).toISOString()});
  const sent=[];
  let sessions=0;
  const run=()=>sweep("","",()=>[second,card()],()=>{
    sessions++; clock+=1200; return "test";
  },(_,__,row)=>sent.push([row.runtime_request_id,clock]),()=>clock,
  ()=>({pid:1,port:1}),ms=>{clock+=ms});
  await run();
  expect(sent).toEqual([["request",due],["later",due+100]]);
  expect(sessions).toBe(1);
});
