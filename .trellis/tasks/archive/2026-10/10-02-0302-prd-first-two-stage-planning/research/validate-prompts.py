from pathlib import Path
import ast
import importlib.util
import json
import subprocess
import sys
import tempfile
from types import SimpleNamespace

ROOT = Path.cwd()
TPL = ROOT/'templates/embedded-c-overlay'
TASK = ROOT/'.trellis/tasks/10-02-0302-prd-first-two-stage-planning'
RESEARCH = TASK/'research'
sys.path.insert(0, str(TPL/'.trellis/scripts'))

def policy(output):
    for text in ('Stage A first:', 'explicit PRD lock', 'Exception:', 'full planning / design+implement', 'resolving every user-owned decision', 'subsequent explicit approval', 'overall Planning Convergence pending'):
        assert text in output, text

def string_free_tree(source):
    class RemoveStrings(ast.NodeTransformer):
        def visit_Constant(self, node):
            if isinstance(node.value, str):
                return ast.copy_location(ast.Constant(value='TEXT'), node)
            return node
    return ast.dump(RemoveStrings().visit(ast.parse(source)), include_attributes=False)

outputs=[]
for f in ('.claude/hooks/session-start.py', '.codex/hooks/session-start.py'):
    p=TPL/f
    baseline=(RESEARCH/'baseline-files'/f).read_text(encoding='utf-8')
    source=p.read_text(encoding='utf-8')
    assert string_free_tree(baseline)==string_free_tree(source), f+' logic changed'
    spec=importlib.util.spec_from_file_location('prompt_hook_'+f.split('/')[0][1:], p)
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory() as temp:
        task=Path(temp)
        (task/'task.json').write_text(json.dumps({'status':'planning','title':'test'}),encoding='utf-8')
        module._resolve_active_task=lambda *a: SimpleNamespace(task_path='test',stale=False)
        module._resolve_task_dir=lambda *a: task
        for stage in ('no-prd','prd-only','complete-artifacts'):
            if stage=='prd-only': (task/'prd.md').write_text('draft',encoding='utf-8')
            if stage=='complete-artifacts':
                for name in ('design.md','implement.md'): (task/name).write_text('draft',encoding='utf-8')
            output=module._get_task_status(task,{})
            policy(output); outputs.append(f+' / '+stage+' PASS\n'+output)
            cache=RESEARCH/'syntax-cache'/f
            cache.parent.mkdir(parents=True,exist_ok=True)
            import py_compile
            py_compile.compile(str(p),cfile=str(cache)+'.pyc',doraise=True)

node_code='''
import {getTaskStatus} from %s;
import {mkdtempSync,writeFileSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
const task=mkdtempSync(join(tmpdir(),'prd-first-'));
const ctx={resolveMainTask:()=>({taskPath:'test',stale:false}),resolveTaskDir:()=>task};
writeFileSync(join(task,'task.json'),JSON.stringify({status:'planning',title:'test'}));
try {
for(const stage of ['no-prd','prd-only','complete-artifacts']) {
if(stage==='prd-only')writeFileSync(join(task,'prd.md'),'draft');
if(stage==='complete-artifacts')for(const f of ['design.md','implement.md'])writeFileSync(join(task,f),'draft');
console.log(JSON.stringify({stage,output:getTaskStatus(ctx,{})}));
}
} finally {rmSync(task,{recursive:true,force:true});}
''' % json.dumps((TPL/'.opencode/lib/session-utils.js').as_uri())
with tempfile.NamedTemporaryFile(suffix='.mjs',mode='w',encoding='utf-8',delete=False) as temp:
    temp.write(node_code); node_path=Path(temp.name)
try:
    result=subprocess.run(['node',str(node_path)],capture_output=True,text=True,encoding='utf-8',check=True)
finally: node_path.unlink()
for line in result.stdout.splitlines():
    row=json.loads(line); policy(row['output']); outputs.append('OpenCode / '+row['stage']+' PASS\n'+row['output'])
subprocess.run(['node','--check',str(TPL/'.opencode/lib/session-utils.js')],check=True)

workflow=(TPL/'.trellis/workflow.md').read_text(encoding='utf-8')
for block in ('planning','planning-inline'):
    output=workflow.split('[workflow-state:'+block+']')[1].split('[/workflow-state:'+block+']')[0]
    policy(output)
for platform in ('claude','codex','opencode'):
    result=subprocess.run([sys.executable,'-B','.trellis/scripts/get_context.py','--mode','phase','--step','1.1','--platform',platform],cwd=TPL,capture_output=True,text=True,encoding='utf-8',check=True)
    assert '#### 1.1' in result.stdout
    policy(result.stdout); outputs.append('CLI 1.1 '+platform+' PASS\n'+result.stdout)
result=subprocess.run([sys.executable,'-B','.trellis/scripts/get_context.py','--mode','phase'],cwd=TPL,capture_output=True,text=True,encoding='utf-8',check=True)
assert 'Stage A first:' in result.stdout
a=(TPL/'.agents/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md').read_bytes()
b=(TPL/'.opencode/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md').read_bytes()
assert a==b
(RESEARCH/'prompt-validation.log').write_text('\n\n'.join(outputs),encoding='utf-8')
print('PASS: Python string-only AST parity; syntax; 9 Hook outputs; both state blocks; 3 real CLI outputs; adapter mirrors')
