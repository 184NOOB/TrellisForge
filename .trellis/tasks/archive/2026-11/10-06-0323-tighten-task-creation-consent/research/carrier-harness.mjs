
import {readFileSync, writeFileSync} from 'fs';
import {join} from 'path';
import {pathToFileURL} from 'url';
const repo=process.argv[2], sid=process.argv[3], dest=process.argv[4];
for (const k of Object.keys(process.env)) if (/^(TRELLIS_|CODEX_|CLAUDE_|OPENCODE_)/.test(k)) delete process.env[k];
const ctxmod=await import(pathToFileURL(join(repo,'.opencode/lib/trellis-context.js')).href);
const su=await import(pathToFileURL(join(repo,'.opencode/lib/session-utils.js')).href);
const wf=(await import(pathToFileURL(join(repo,'.opencode/plugins/inject-workflow-state.js')).href)).default;
const ss=(await import(pathToFileURL(join(repo,'.opencode/plugins/session-start.js')).href)).default;
const ctx=new ctxmod.TrellisContext(repo), input={sessionID:sid,agent:'build'};
const task=su.getTaskStatus(ctx,input);
const turn={parts:[{type:'text',text:'直接修改命名；保留原任务状态'}]};
await (await wf({directory:repo}))['chat.message'](input,turn);
const start={parts:[{type:'text',text:'直接修改命名'}]};
const client={session:{messages:async()=>({data:[]})}};
await (await ss({directory:repo,client}))['chat.message'](input,start);
writeFileSync(dest,JSON.stringify({task,turn:turn.parts[0].text,start:start.parts[0].text},null,2));
