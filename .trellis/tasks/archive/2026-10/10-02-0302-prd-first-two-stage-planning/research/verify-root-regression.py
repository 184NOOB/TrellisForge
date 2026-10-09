"""Verify unchanged root sources and classify the observed unrelated suite error."""
from pathlib import Path
import hashlib
import json

task = Path(__file__).resolve().parents[1]
root = task.parents[2]
baseline = json.loads((task/'research/source-baseline.json').read_text(encoding='utf-8'))
changed = []
for name, digest in baseline.items():
    path = root/name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        changed.append(name)
assert len(changed) == 8 and all(n.startswith('templates/embedded-c-overlay/') for n in changed), changed
log = (task/'research/root-tests.log').read_text(encoding='utf-8')
assert 'Ran 271 tests' in log and 'FAILED (errors=1)' in log
assert log.count('\nERROR: ') == 1
assert 'test_template_contents_registers_new_tests' in log
assert "FileNotFoundError" in log and 'TEMPLATE-CONTENTS.md' in log
assert not (root/'TEMPLATE-CONTENTS.md').exists()
assert (root/'templates/embedded-c-overlay/TEMPLATE-CONTENTS.md').is_file()
print('Root suite: FAIL (271 tests, one unrelated missing root TEMPLATE-CONTENTS.md error).')
print('Root regression classification: PASS; every tracked root source unchanged since pre-edit baseline.')
print('This does not claim a passing root suite or a completed pre-edit baseline test run.')
