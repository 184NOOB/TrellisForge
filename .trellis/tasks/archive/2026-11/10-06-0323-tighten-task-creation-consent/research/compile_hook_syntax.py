"""Compile changed Hooks without writing caches into the release template."""
from pathlib import Path
import py_compile

RESEARCH = Path(__file__).resolve().parent
ROOT = RESEARCH.parents[3]
TPL = ROOT / 'templates' / 'embedded-c-overlay'
OUTPUT = RESEARCH / 'hook-syntax-cache'
OUTPUT.mkdir(exist_ok=True)
for platform in ('.claude', '.codex'):
    for name in ('session-start', 'inject-workflow-state'):
        source = TPL / platform / 'hooks' / (name + '.py')
        target = OUTPUT / (platform[1:] + '-' + name + '.pyc')
        py_compile.compile(str(source), cfile=str(target), doraise=True)
print('PASS: four Hook files compiled; all output stays in task research')
