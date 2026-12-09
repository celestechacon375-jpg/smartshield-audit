// Pure deterministic planning and aggregation. No tools, model calls, or filesystem access.
export function planAudit(options={}) {
  const areas = ["auth","authorization","input","secrets","dependencies","configuration","privacy","business_logic","regression"];
  const selected = options.areas === undefined ? areas : options.areas;
  const cap = options.maxCalls === undefined ? 4 : options.maxCalls;
  const parallel = options.parallel === undefined ? 2 : options.parallel;
  if (!Array.isArray(selected) || !selected.length || selected.some(a=>!areas.includes(a)) || new Set(selected).size!==selected.length) throw Error("invalid areas");
  if (!Number.isInteger(cap)||cap<2||cap>8||!Number.isInteger(parallel)||parallel<1||parallel>3) throw Error("invalid budget");
  const ordered=areas.filter(a=>selected.includes(a));
  const lanes=[
    {agent:"smartshield-access",areas:ordered.filter(a=>["auth","authorization","business_logic"].includes(a))},
    {agent:"smartshield-data",areas:ordered.filter(a=>["input","privacy","secrets"].includes(a))},
    {agent:"smartshield-platform",areas:ordered.filter(a=>["dependencies","configuration","regression"].includes(a))}
  ].filter(x=>x.areas.length);
  const count=Math.min(lanes.length,cap-1);
  const tasks=Array.from({length:count},(_,i)=>({id:"R"+(i+1),agent:lanes[i].agent,areas:[]}));
  lanes.forEach((lane,i)=>tasks[i%count].areas.push(...lane.areas));
  const batches=[];
  for(let i=0;i<tasks.length;i+=parallel)batches.push(tasks.slice(i,i+parallel));
  return {scope:ordered.length===areas.length?"full":"partial",areas:ordered,maxCalls:cap,parallel,reviewBatches:batches,verify:{id:"V1",agent:"smartshield-verifier",areas:ordered},initialCalls:tasks.length+1,remainingCalls:cap-tasks.length-1};
}

export function summarizeAudit(plan, results) {
  if(!Array.isArray(results)||results.length>8)throw Error("invalid results");
  const tasks=plan.reviewBatches.flat().concat([plan.verify]);
  const seen=new Set(), missing=[], gaps=[], counts={critical:0,high:0,medium:0,low:0,info:0};
  const findings=new Map();
  for(const r of results){
    if(!r||typeof r!=="object"||!tasks.some(t=>t.id===r.id)||seen.has(r.id))throw Error("unknown or duplicate result");
    seen.add(r.id);
    const task=tasks.find(t=>t.id===r.id);
    if(!["complete","partial","failed"].includes(r.status)||!Array.isArray(r.areas)||r.areas.some(a=>!task.areas.includes(a))||!Array.isArray(r.findings)||r.findings.length>100)throw Error("invalid worker result");
    if(r.status!=="complete"||task.areas.some(a=>!r.areas.includes(a)))gaps.push(r.id);
    for(const f of r.findings){
      if(!f||typeof f.id!=="string"||!/^F-[a-zA-Z0-9_-]{1,48}$/.test(f.id)||!Object.hasOwn(counts,f.severity))throw Error("invalid finding");
      const previous=findings.get(f.id);
      const rank=Object.keys(counts);
      if(!previous||rank.indexOf(f.severity)<rank.indexOf(previous))findings.set(f.id,f.severity);
    }
  }
  for(const t of tasks)if(!seen.has(t.id))missing.push(t.id);
  for(const s of findings.values())counts[s]++;
  return {status:missing.length||gaps.length||plan.scope==="partial"?"INCOMPLETE":"REVIEW_RESULTS_COLLECTED",missing,gaps,counts,uniqueFindings:findings.size,requiresSupervisor:true};
}
