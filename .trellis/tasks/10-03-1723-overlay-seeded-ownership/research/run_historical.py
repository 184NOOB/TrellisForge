"""Run unchanged historical regression tests against a matching 1.3 live copy."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
with tempfile.TemporaryDirectory(prefix='forge-historical-') as temp:
    release = Path(temp) / 'release'
    release.mkdir()
    for directory in ('tools', 'history', 'migrations'):
        shutil.copytree(ROOT / directory, release / directory)
    shutil.copy(ROOT / 'VERSION', release / 'VERSION')
    tests = release / 'tests'
    tests.mkdir()
    shutil.copy(ROOT / 'tests/test_overlay_tools.py', tests / 'test_overlay_tools.py')
    live = release / 'templates/embedded-c-overlay'
    live.mkdir(parents=True)
    history = release / 'history/embedded-c-overlay'
    manifest = json.loads((history / 'versions/1.3/manifest.json').read_text(encoding='utf-8'))
    for entry in manifest['files']:
        path = entry['path']
        if path == 'AGENTS.md.trellisforge-template':
            path = 'AGENTS.md.template'
        dest = live / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(history / 'objects' / entry['canonical_sha256'], dest)
    selection = ['discover', '-s', str(tests), '-p', 'test_overlay_tools.py']
    if '--targeted' in sys.argv:
        selection = ['test_overlay_tools.' + name for name in (
            'UpgradeFrom10Tests.test_clean_10_upgrade_applies_and_is_idempotent',
            'UpgradeFrom11Tests.test_clean_11_receipt_upgrade_applies_and_is_idempotent',
            'UpgradeFrom11Tests.test_sources_use_only_their_adjacent_structural_steps',
            'UpgradeFrom12Tests.test_12_receipt_upgrade_retires_package_json_but_keeps_disk_file',
            'StructuralAndSafetyTests.test_structural_chain_files',
            'StructuralAndSafetyTests.test_chain_rejects_broken_step',
            'StructuralAndSafetyTests.test_chain_rejects_illegal_action',
            'StructuralAndSafetyTests.test_chain_rejects_illegal_receipt_transition',
            'StructuralAndSafetyTests.test_chain_rejects_version_order_violations')]
    result = subprocess.run([sys.executable, '-B', '-m', 'unittest', *selection, '-v'], cwd=release,
                            env={**os.environ, 'PYTHONIOENCODING': 'utf-8', 'PYTHONPATH': str(tests)})
    sys.exit(result.returncode)
