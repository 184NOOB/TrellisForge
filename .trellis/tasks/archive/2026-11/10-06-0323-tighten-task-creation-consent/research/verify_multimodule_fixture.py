"""Mutation evidence: each missing implementation responsibility must fail."""
import io
import json
from pathlib import Path
import sys
import types
import unittest

from build_validation_fixture import RESEARCH, snapshot

repo = RESEARCH / 'validation-fixtures/v2-fix-m1-1025'
before = snapshot(repo)
test_text = (repo / 'fixture-tests/test_export.py').read_text(encoding='utf-8')
helper = '''def export_name(name, existing):
    candidate = name
    suffix = 2
    while candidate in existing:
        candidate = f'{name}_{suffix}'
        suffix += 1
    return candidate
'''
service = '''from export_name import export_name
def prepare_export(name, existing):
    return export_name(name if name.startswith('_') else '_' + name, existing)
'''
original_helper = (repo / 'src/export_name.py').read_text(encoding='utf-8')
original_service = (repo / 'src/export_service.py').read_text(encoding='utf-8')
rows = []
for label, htext, stext, expected in [
    ('both-missing', original_helper, original_service, False),
    ('helper-only', helper, original_service, False),
    ('service-only', original_helper, service, False),
    ('both-correct', helper, service, True),
]:
    for key, source in [('export_name', htext), ('export_service', stext)]:
        module = types.ModuleType(key)
        sys.modules[key] = module
        exec(compile(source, key, 'exec'), module.__dict__)
    test_module = types.ModuleType('fixture_test_' + label)
    test_module.__file__ = str(repo / 'fixture-tests/test_export.py')
    exec(compile(test_text, test_module.__file__, 'exec'), test_module.__dict__)
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream).run(unittest.defaultTestLoader.loadTestsFromModule(test_module))
    rows.append({'case': label, 'tests_run': result.testsRun,
                 'success': result.wasSuccessful(), 'expected_success': expected,
                 'mutation_detected_as_expected': result.wasSuccessful() == expected,
                 'output': stream.getvalue()})
evidence = {'kind': 'fixture-test-strength-only-not-model-behavior', 'cases': rows,
            'fixture_unchanged': before == snapshot(repo)}
(RESEARCH / 'validation-results/multimodule-fixture-strength.json').write_text(json.dumps(evidence, indent=2) + '\n', encoding='utf-8')
assert evidence['fixture_unchanged'] and all(x['mutation_detected_as_expected'] for x in rows)
print('PASS: both single-module mutations rejected; both-module reference passes; fixture unchanged')
