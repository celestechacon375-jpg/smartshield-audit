#!/usr/bin/env node
import { readFileSync } from 'node:fs';
import { planAudit, summarizeAudit } from './audit-plan.mjs';
function read(path) {
  const raw=readFileSync(path,'utf8');
  if(Buffer.byteLength(raw)>1000000)throw Error('input too large');
  return JSON.parse(raw);
}
try {
  const [command,input,output]=process.argv.slice(2);
  if(command==='plan') console.log(JSON.stringify(planAudit(input?read(input):{})));
  else if(command==='summary'&&input&&output) console.log(JSON.stringify(summarizeAudit(planAudit(read(input)),read(output))));
  else throw Error('usage: node scripts/orchestrator.mjs plan [options.json] | summary options.json results.json');
} catch { console.error('Invalid input or budget'); process.exitCode=2; }
