"""Summarize retained real test outputs; refresh only the final AGENTS consumers."""
import hashlib
import json
import re
import subprocess
import sys
from build_validation_fixture import ROOT, RESEARCH, TPL, clean_env

results = {}
for name in ('template', 'root', 'installer'):
    output = (RESEARCH/f'fixed-{name}.txt').read_text(encoding='utf-8')
    baseline = (RESEARCH/f'baseline-{name}.txt').read_bytes().decode('utf-8', errors='backslashreplace').replace('\r\n', '\n')
    failures = lambda s: re.findall(r'^(?:FAIL|ERROR): (.+)$', s, re.M)
    added = sorted(set(failures(output))-set(failures(baseline)))
    assert not added
    results[name] = {'log': f'fixed-{name}.txt', 'result': 'fail' if failures(output) else 'pass',
                     'failure_count': len(failures(output)), 'added_failures': added,
                     'summary': re.findall(r'Ran \d+ tests[^\r\n]*|FAILED \([^\r\n]*|^OK[^\r\n]*', output, re.M)}
    assert results[name]['summary']

# Preserve the polluted historical run, but prefer the verified clean rerun.
recheck = RESEARCH / 'final-installer-recheck.json'
if recheck.exists():
    clean_installer = json.loads(recheck.read_text(encoding='utf-8'))
    assert clean_installer['baseline_comparison_result'] == 'pass'
    results['installer-before-cache-cleanup'] = results['installer']
    results['installer'] = dict(clean_installer, result=clean_installer['raw_suite_result'])

# Only AGENTS wording changed after these checks. Run its affected contract
# suite and V0 again; unchanged Hook/JS execution evidence remains valid.
for name, argv in [
    ('final-template', [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'templates/embedded-c-overlay/.trellis/scripts/tests', '-p', 'test_*.py']),
    ('final-consent', [sys.executable, '-B', str(RESEARCH/'verify_consent.py')]),
    ('final-research-syntax', [sys.executable, '-m', 'py_compile', *[str(p) for p in RESEARCH.glob('*.py')]]),
    ('final-diff', ['git', 'diff', '--check'])]:
    proc = subprocess.run(argv, cwd=ROOT, env=clean_env(), capture_output=True, text=True, encoding='utf-8', timeout=180)
    (RESEARCH/(name+'.txt')).write_text(proc.stdout+proc.stderr, encoding='utf-8', newline='\n')
    results[name] = {'command': argv, 'exit_code': proc.returncode, 'result': 'pass' if proc.returncode == 0 else 'fail', 'log': name+'.txt'}
    assert proc.returncode == 0, (name, proc.stderr)

routing = json.loads((RESEARCH/'validation-results/routing-results.json').read_text(encoding='utf-8'))
assert all(c['result']=='pass' for c in routing['checks'])
results['V1'] = {'cases': routing['case_count'], 'checks': len(routing['checks']), 'result': 'pass', 'log': 'fixed-routing.txt',
                 'scope': 'Hook/JS and workflow unchanged since this actual carrier run; final AGENTS-only clarification checked by V0, template tests and native M5.'}
results['syntax'] = {'result': 'pass', 'logs': ['fixed-python.txt', 'fixed-javascript.txt', 'fixed-diff.txt'], 'source': 'verify_after_fixes.py real command outputs (exit 0); aggregation failed only on legacy baseline log decoding, repaired without rerunning unaffected checks.'}
if recheck.exists():
    results['syntax']['logs'][0] = 'final-hook-syntax.txt'
    results['syntax']['source'] += ' Final review found default py_compile polluted template caches; compile_hook_syntax.py now writes only task-local outputs, and installer was rechecked after verified cleanup.'
paths = json.loads((RESEARCH/'whitelist.json').read_text(encoding='utf-8'))
results['template_hashes'] = {p: hashlib.sha256((TPL/p).read_bytes()).hexdigest() for p in paths}
(RESEARCH/'fixed-check-results.json').write_text(json.dumps(results, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
print(json.dumps({k: {x:y for x,y in v.items() if x in ('result','summary','failure_count','added_failures','cases','checks')} for k,v in results.items() if k!='template_hashes'}, ensure_ascii=True))
