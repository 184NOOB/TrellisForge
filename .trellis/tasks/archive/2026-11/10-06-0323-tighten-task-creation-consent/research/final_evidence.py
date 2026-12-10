"""Check the final evidence snapshot without rerunning unaffected suites/models."""
from pathlib import Path
import hashlib
import json
import re
import subprocess

RESEARCH = Path(__file__).resolve().parent
ROOT = RESEARCH.parents[3]
TPL = ROOT / 'templates' / 'embedded-c-overlay'
checks_path = RESEARCH / 'fixed-check-results.json'
checks = json.loads(checks_path.read_text(encoding='utf-8'))
whitelist = json.loads((RESEARCH / 'whitelist.json').read_text(encoding='utf-8'))
assert len(whitelist) == 19
for relative, expected in checks['template_hashes'].items():
    assert hashlib.sha256((TPL / relative).read_bytes()).hexdigest() == expected, relative
changed = subprocess.check_output(['git', 'diff', '--name-only'], cwd=ROOT, text=True).splitlines()
assert set(changed) == {'templates/embedded-c-overlay/' + p for p in whitelist}

clean = json.loads((RESEARCH / 'final-installer-recheck.json').read_text(encoding='utf-8'))
raw = (RESEARCH / clean['log']).read_text(encoding='utf-8')
assert clean['baseline_comparison_result'] == 'pass'
assert clean['raw_suite_result'] == 'fail' and clean['exit_code'] == 1
assert clean['failure_count'] == 29 and not clean['added_failures']
assert len(re.findall(r'^(?:FAIL|ERROR): ', raw, re.M)) == 29
assert sum(r['manifest_drift'] for r in clean['failure_reasons']) == 28
assert all(r['manifest_drift'] or r['identical_baseline_block'] for r in clean['failure_reasons'])
assert not any(r['cache_rejection'] for r in clean['failure_reasons'])
for record in json.loads((RESEARCH / 'generated-hook-cache-evidence/cleanup-record.json').read_text(encoding='utf-8-sig')):
    assert not Path(record['path']).exists()
    assert hashlib.sha256(Path(record['backup']).read_bytes()).hexdigest().upper() == record['sha256']
assert 'PASS: four Hook files compiled' in (RESEARCH / 'final-hook-syntax.txt').read_text(encoding='utf-8')

# Recompute actual manifest drift and prove all additions belong to this task.
version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
manifest = json.loads((ROOT / 'history/embedded-c-overlay/versions' / version / 'manifest.json').read_text(encoding='utf-8'))
normalize = lambda data: data.removeprefix(b'\xef\xbb\xbf').replace(b'\r\n', b'\n')
before, after = set(), set()
for entry in manifest['files']:
    relative = entry['path']
    if entry['ownership'] not in ('managed', 'seeded') or relative == 'AGENTS.md.trellisforge-template':
        continue
    old = RESEARCH / 'baseline' / relative if relative in whitelist else TPL / relative
    if hashlib.sha256(normalize(old.read_bytes())).hexdigest() != entry['canonical_sha256']:
        before.add(relative)
    if hashlib.sha256(normalize((TPL / relative).read_bytes())).hexdigest() != entry['canonical_sha256']:
        after.add(relative)
assert len(after - before) == 7 and after - before <= set(whitelist)

for source in RESEARCH.glob('*.py'):
    compile(source.read_bytes(), str(source), 'exec')
(RESEARCH / 'final-review-research-syntax.txt').write_text('PASS: all task research Python sources compile without generating template caches\n', encoding='utf-8')
report = (RESEARCH.parent / 'final-report.md').read_text(encoding='utf-8')
assert '待补入' not in report and '开放blocking为0' in report
assert (RESEARCH / 'independent-review-standard-round-2.md').exists()
assert 'Blocking findings count: 1' in (RESEARCH / 'independent-review-standard-round-2.md').read_text(encoding='utf-8')
for path in (RESEARCH.parent / 'final-report.md', RESEARCH / 'direct-edit-scenarios-2026-10-25.md', RESEARCH / 'task-change-manifest.md'):
    data = path.read_bytes()
    data.decode('utf-8')
    assert b'\r\n' not in data
    assert not any(line.rstrip() != line for line in data.decode('utf-8').splitlines())

# Keep historical cache-polluted results, while making the current run explicit.
checks.setdefault('installer-before-cache-cleanup', checks['installer'])
checks['installer'] = dict(clean, result=clean['raw_suite_result'])
checks['syntax']['logs'][0] = 'final-hook-syntax.txt'
checks['syntax']['cache_isolation'] = 'compile_hook_syntax.py writes only research/hook-syntax-cache; four owned template caches backed up and removed'
checks['final-review-research-syntax'] = {'result': 'pass', 'log': 'final-review-research-syntax.txt'}
checks_path.write_text(json.dumps(checks, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
diff = subprocess.run(['git', 'diff', '--check'], cwd=ROOT, capture_output=True, text=True)
(RESEARCH / 'final-diff.txt').write_text(diff.stdout + diff.stderr, encoding='utf-8')
assert diff.returncode == 0
print('PASS: 19 unchanged template hashes; 7 whitelisted drift additions; installer 28 drift failures + 1 identical baseline assertion; no cache rejection; review blocker fixed; research syntax/report/diff valid')
