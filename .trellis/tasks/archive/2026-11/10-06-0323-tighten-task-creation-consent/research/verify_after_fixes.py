"""Run the approved checks once on the repaired template, retaining raw outputs."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
from build_validation_fixture import ROOT, RESEARCH, TPL, clean_env

commands = {
    'template': [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'templates/embedded-c-overlay/.trellis/scripts/tests', '-p', 'test_*.py'],
    'root': [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', '.trellis/scripts/tests', '-p', 'test_*.py'],
    'installer': [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py'],
    'consent': [sys.executable, '-B', str(RESEARCH / 'verify_consent.py')],
    'routing': [sys.executable, '-B', str(RESEARCH / 'verify_routing_hints.py')],
    'python': [sys.executable, '-B', str(RESEARCH / 'compile_hook_syntax.py')],
    'javascript': ['node', '--check', str(TPL / '.opencode/lib/session-utils.js')],
    'diff': ['git', 'diff', '--check'],
}

def run(item):
    name, command = item
    result = subprocess.run(command, cwd=ROOT, env=clean_env(), capture_output=True, text=True, encoding='utf-8', timeout=600)
    output = result.stdout + result.stderr
    log = RESEARCH / ('fixed-' + name + '.txt')
    log.write_text(output, encoding='utf-8', newline='\n')
    row = {'command': command, 'exit_code': result.returncode, 'log': log.name,
           'summary': re.findall(r'Ran \d+ tests[^\r\n]*|FAILED \([^\r\n]*|^OK[^\r\n]*', output, re.M)}
    if name in ('template', 'root', 'installer'):
        failures = lambda s: re.findall(r'^(?:FAIL|ERROR): (.+)$', s, re.M)
        # Historical process output contains legacy-code-page bytes; preserve
        # undecodable bytes visibly. Failure identity lines are ASCII.
        baseline = (RESEARCH / ('baseline-' + name + '.txt')).read_bytes().decode('utf-8', errors='backslashreplace').replace('\r\n', '\n')
        row.update(added_failures=sorted(set(failures(output))-set(failures(baseline))),
                   removed_failures=sorted(set(failures(baseline))-set(failures(output))),
                   failure_count=len(failures(output)))
    print(json.dumps({name: row}, ensure_ascii=True), flush=True)
    return name, row

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = dict(pool.map(run, commands.items()))
    whitelist = json.loads((RESEARCH / 'whitelist.json').read_text(encoding='utf-8'))
    results['template_hashes'] = {rel: hashlib.sha256((TPL/rel).read_bytes()).hexdigest() for rel in whitelist}
    (RESEARCH / 'fixed-check-results.json').write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
    assert all(not row.get('added_failures') for row in results.values() if isinstance(row, dict))
    assert all(results[n]['exit_code'] == 0 for n in commands if n != 'installer')
