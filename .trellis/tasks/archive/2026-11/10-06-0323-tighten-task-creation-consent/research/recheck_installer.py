"""Recheck installer after removing this task's verified Hook cache artifacts."""
import json
import re
import subprocess
import sys
from build_validation_fixture import ROOT, RESEARCH, clean_env

command = [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py']
if '--adjudicate-only' in sys.argv:
    # Re-evaluate retained raw output; this does not rerun or change test results.
    output = (RESEARCH / 'final-installer-clean-cache.txt').read_text(encoding='utf-8')
    exit_code = json.loads((RESEARCH / 'final-installer-recheck.json').read_text(encoding='utf-8'))['exit_code']
else:
    syntax = subprocess.run([sys.executable, '-B', str(RESEARCH / 'compile_hook_syntax.py')],
                            cwd=ROOT, env=clean_env(), capture_output=True, text=True,
                            encoding='utf-8', timeout=60)
    (RESEARCH / 'final-hook-syntax.txt').write_text(syntax.stdout + syntax.stderr, encoding='utf-8')
    assert syntax.returncode == 0
    result = subprocess.run(command, cwd=ROOT, env=clean_env(), capture_output=True,
                            text=True, encoding='utf-8', timeout=600)
    output = result.stdout + result.stderr
    exit_code = result.returncode
    (RESEARCH / 'final-installer-clean-cache.txt').write_text(output, encoding='utf-8')
baseline_bytes = (RESEARCH / 'baseline-installer.txt').read_bytes()
baseline = baseline_bytes.decode('utf-8', errors='backslashreplace').replace('\r\n', '\n')
identities = lambda text: re.findall(r'^(?:FAIL|ERROR): ([^\r\n]+)', text, re.M)
old, new = identities(baseline), identities(output)
blocks = re.split(r'(?=^FAIL: |^ERROR: )', output, flags=re.M)[1:]
baseline_blocks = {identities(b)[0]: b.strip() for b in re.split(r'(?=^FAIL: |^ERROR: )', baseline, flags=re.M)[1:]}
reasons = []
for block in blocks:
    identity = identities(block)[0]
    # Distinguish live/manifest failures from an unchanged baseline assertion.
    manifest = 'manifest' in block and ('live' in block or 'canonical_sha256' in block)
    cache = '\u6a21\u677f\u76ee\u5f55\u5305\u542b Python \u7f13\u5b58' in block
    unchanged = block.replace('\r\n', '\n').strip() == baseline_blocks.get(identity)
    reasons.append({'failure': identity, 'manifest_drift': manifest, 'cache_rejection': cache,
                    'identical_baseline_block': unchanged})
row = {'command': command, 'exit_code': exit_code,
       'log': 'final-installer-clean-cache.txt',
       'failure_count': len(new), 'added_failures': sorted(set(new) - set(old)),
       'removed_failures': sorted(set(old) - set(new)), 'failure_reasons': reasons,
       'summary': re.findall(r'Ran \d+ tests[^\r\n]*|FAILED \([^\r\n]*|^OK[^\r\n]*', output, re.M),
       'raw_suite_result': 'pass' if exit_code == 0 else 'fail',
       'baseline_comparison_result': 'pass' if not set(new) - set(old) and all((r['manifest_drift'] or r['identical_baseline_block']) and not r['cache_rejection'] for r in reasons) else 'fail'}
(RESEARCH / 'final-installer-recheck.json').write_text(json.dumps(row, indent=2) + '\n', encoding='utf-8')
print(json.dumps(row, ensure_ascii=True), flush=True)
assert not row['added_failures']
assert row['baseline_comparison_result'] == 'pass'
