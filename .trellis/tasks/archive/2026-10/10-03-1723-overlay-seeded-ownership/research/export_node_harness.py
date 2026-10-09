"""Export the original unittest Node harness and exact original parity input."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
BASE = ROOT / 'templates/embedded-c-overlay'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


test_path = BASE / '.trellis/scripts/tests/test_opencode_platform_contract.py'
tests = load('original_opencode_tests', test_path)
policy = load('original_prompt_policy', BASE / '.trellis/scripts/common/subagent_prompt_policy.py')
samples = tests.OpenCodeRuntimeNodeTests.PARITY_SAMPLES
expected = dict(samples=list(samples), normalized=[policy.normalize_implement_prompt(s, 'ctx') for s in samples],
                contract=policy.execution_contract(), marker=policy.policy_marker())
harness = OUT / 'node-runtime-harness.mjs'
harness.write_bytes(tests._JS_RUNTIME_HARNESS.encode('utf-8'))
assert harness.read_text(encoding='utf-8') == tests._JS_RUNTIME_HARNESS
(OUT / 'node-runtime-expected.json').write_text(json.dumps(expected, ensure_ascii=False), encoding='utf-8')
metadata = dict(source=test_path.relative_to(ROOT).as_posix(), harness_sha256=hashlib.sha256(harness.read_bytes()).hexdigest(),
                unchanged_harness=True, unchanged_samples=True, execution_contract_unchanged=True)
(OUT / 'node-harness-evidence.json').write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
print('Unchanged unittest harness and parity inputs exported:', metadata)
