"""Named syntax, mirror, semantic domain and runtime-prompt evidence."""
import hashlib
import json
import py_compile
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
BASE = ROOT / 'templates/embedded-c-overlay'
changed = subprocess.check_output(['git', 'diff', '--name-only'], cwd=ROOT).decode().splitlines()
compiled = OUT / 'compiled'
compiled.mkdir(exist_ok=True)
for relative in changed:
    path = ROOT / relative
    if path.suffix == '.py':
        py_compile.compile(str(path), cfile=str(compiled / (hashlib.sha256(relative.encode()).hexdigest() + '.pyc')), doraise=True)
        print('py_compile PASS', relative)
    if path.suffix == '.js':
        subprocess.run(['node', '--check', str(path)], check=True)
        print('node --check PASS', relative)
for role in ('check', 'implement'):
    path = BASE / '.codex/agents' / ('trellis-' + role + '.toml')
    prompt = tomllib.loads(path.read_text(encoding='utf-8'))['developer_instructions']
    assert prompt.count('<!-- tf:slot project-rules START -->') == 1
    assert prompt.count('<!-- tf:slot project-rules END -->') == 1
    assert 'AGENTS.md repository facts' in prompt
    print('tomllib/runtime-slot PASS', path.relative_to(ROOT))
left = BASE / '.agents/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md'
right = BASE / '.opencode/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md'
assert left.read_bytes() == right.read_bytes()
print('review mirrors PASS', hashlib.sha256(left.read_bytes()).hexdigest())
prompts = [BASE / relative for relative in changed if relative.startswith('templates/embedded-c-overlay/')
           for relative in [relative.removeprefix('templates/embedded-c-overlay/')]
           if '/spec/shared/' not in relative and '/scripts/tests/' not in relative and relative != 'TEMPLATE-CONTENTS.md']
pattern = re.compile(r'embedded\s+C|firmware\s+Specs|hardware\s+validation|public\s+headers|target\s+builds|ISR\s+boundedness|DMA\s+buffer\s+ownership|Flash\s+layout|fixed\s+hardware', re.I)
for path in prompts:
    assert not pattern.search(path.read_text(encoding='utf-8')), str(path)
    print('domain-neutral PASS', path.relative_to(ROOT))
agents = (BASE / 'AGENTS.md.template').read_text(encoding='utf-8')
official = agents.split('<!-- TRELLIS:START -->')[1].split('<!-- TRELLIS:END -->')[0]
assert not pattern.search(official)
allowed = [
    dict(path='AGENTS.md.template', location='project facts before TRELLIS:START', reason='embedded project examples retained'),
    dict(path='.trellis/spec/shared/{validation,hardware-contracts,repository-layout,index}.md', location='seeded facts', reason='embedded initial facts and examples retained'),
    dict(path='.trellis/scripts/common/task_context.py', location='line 51 .h extension', reason='source file extension recognizer, not a domain instruction'),
    dict(path='.opencode/agents/trellis-research.md', location='line 124 src/include/xxx.h', reason='example path, not a hardware/C verification command'),
    dict(path='.trellis/scripts/tests/', location='fixtures and historical negative anchors', reason='test evidence, not an injected domain instruction'),
]
(OUT / 'domain-allowed.json').write_text(json.dumps(allowed, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('AGENTS official block PASS; named allowed matches saved in domain-allowed.json')
