"""Real PowerShell entry points against isolated synthetic release assets.

No production VERSION, objects or migrations are changed by these tests.
"""
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

from test_overlay_tools import ps_exe, run_ps

ROOT = Path(__file__).resolve().parents[1]
SEED = '.trellis/spec/shared/validation.md'
ADDED = '.opencode/.gitignore'
AGENT = '.trellis/agents/check.md'
TOML = '.codex/agents/trellis-check.toml'
START = '<!-- tf:slot project-rules START -->\n'
END = '<!-- tf:slot project-rules END -->\n'
DEFAULT = '<!-- 项目规则写在这里 -->\n'
USER = '中文规则  \r\n\t保留空白\n最后一行\r\n'.encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def agent(version, body=DEFAULT):
    return f'Official {version}\n\n' + START + body + END


class SyntheticOverlayTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='forge-synthetic-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.forge = self.tmp / 'forge'
        self.forge.mkdir()
        shutil.copytree(ROOT / 'tools', self.forge / 'tools')
        self.project = self.tmp / 'project'
        self.project.mkdir()
        subprocess.run(['git', 'init', '-q', str(self.project)], check=True)
        (self.project / '.trellis').mkdir()
        self.history = self.forge / 'history/embedded-c-overlay'
        (self.history / 'objects').mkdir(parents=True)
        self.steps = self.forge / 'migrations/embedded-c-overlay/structural'
        self.steps.mkdir(parents=True)
        for version in ('1.0', '9.0', '9.1', '9.2'):
            content = {
                'AGENTS.md.trellisforge-template': ('managed', 'PROJECT_NAME\n'),
                SEED: ('managed' if version in ('1.0', '9.0') else 'seeded', f'seed {version}\n'),
                AGENT: ('managed', agent(version)),
                TOML: ('managed', "developer_instructions = '''\n" + agent(version) + "'''\n"),
            }
            if version in ('9.1', '9.2'):
                content[ADDED] = ('seeded', f'cache-{version}/\n')
            self.save_version(version, content)
        self.save_step('1.0', '9.0', [])
        self.save_step('9.0', '9.1', [{'action': 'ownership', 'path': SEED, 'to': 'seeded'}])
        self.save_step('9.1', '9.2', [])
        self.publish('9.1')

    def save_version(self, version, content):
        files = []
        for path, (ownership, text) in content.items():
            data = text.encode('utf-8')
            sha = digest(data)
            (self.history / 'objects' / sha).write_bytes(data)
            files.append(dict(path=path, ownership=ownership, canonical_sha256=sha))
        dest = self.history / 'versions' / version / 'manifest.json'
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(dict(schema_version=1, overlay='embedded-c',
                                       trellisforge_version=version, files=files)), encoding='utf-8')

    def manifest(self, version):
        return json.loads((self.history / 'versions' / version / 'manifest.json').read_text())

    def bodies(self, version):
        return {e['path']: (e['ownership'], (self.history / 'objects' / e['canonical_sha256']).read_text(encoding='utf-8'))
                for e in self.manifest(version)['files']}

    def save_step(self, left, right, actions):
        (self.steps / f'{left}-to-{right}.json').write_text(json.dumps(dict(
            schema_version=1, from_version=left, to_version=right,
            receipt_transition='bootstrap-schema-1' if left == '1.0' else 'preserve-schema-1',
            actions=actions)), encoding='utf-8')

    def publish(self, version):
        (self.forge / 'VERSION').write_text(version)
        live = self.forge / 'templates/embedded-c-overlay'
        live.mkdir(parents=True, exist_ok=True)
        for path, (_, text) in self.bodies(version).items():
            dest = live / ('AGENTS.md.template' if path == 'AGENTS.md.trellisforge-template' else path)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(text.encode())

    def downstream(self, version='9.0'):
        files = []
        for e in self.manifest(version)['files']:
            data = (self.history / 'objects' / e['canonical_sha256']).read_bytes()
            data = data.replace(b'PROJECT_NAME', b'Example')
            p = self.project / e['path']
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            files.append(dict(path=e['path'], canonical_sha256=e['canonical_sha256'],
                              baseline_sha256=digest(data), installed_sha256=digest(data)))
        receipt = self.project / '.trellis/trellisforge.json'
        if version != '1.0':
            receipt.write_text(json.dumps(dict(schema_version=1, overlay='embedded-c',
                                              trellisforge_version=version, project_prefix='example',
                                              project_name='Example', files=files)), encoding='utf-8')

    def run_entry(self, name, *extra):
        return run_ps(self.forge / 'tools' / name, '-TargetRoot', self.project,
                      '-ProjectPrefix', 'example', '-ProjectName', 'Example', *extra)

    def upgrade(self, *extra):
        return self.run_entry('update-embedded-c-overlay.ps1', *extra)

    def assert_ok(self, proc):
        diagnostics = ''
        if proc.returncode:
            for report in (self.project / '.git/trellisforge-upgrade').glob('*/report.json'):
                diagnostics += report.read_text(encoding='utf-8')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr + diagnostics)

    def snapshot(self):
        return {p.relative_to(self.project).as_posix(): p.read_bytes()
                for p in self.project.rglob('*') if p.is_file() and '.git' not in p.relative_to(self.project).parts}

    def receipt_paths(self):
        return {e['path'] for e in json.loads((self.project / '.trellis/trellisforge.json').read_text())['files']}

    def test_handoff_clean_custom_missing_and_followup_delete(self):
        self.downstream()
        before = self.snapshot()
        self.assert_ok(self.upgrade())
        self.assertEqual(self.snapshot(), before)
        self.assert_ok(self.upgrade('-Apply'))
        self.assertEqual((self.project / SEED).read_text(), 'seed 9.1\n')
        (self.project / SEED).unlink()
        (self.project / ADDED).write_bytes(USER)
        self.publish('9.2')
        self.assert_ok(self.upgrade('-Apply'))
        self.assertFalse((self.project / SEED).exists())
        self.assertNotIn(SEED, self.receipt_paths())
        self.assertEqual((self.project / ADDED).read_bytes(), USER)
        before = self.snapshot()
        self.assert_ok(self.upgrade('-Apply'))
        self.assertEqual(self.snapshot(), before)

    def test_custom_seed_and_existing_first_add_never_written(self):
        self.downstream()
        for path in (SEED, ADDED):
            dest = self.project / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(USER)
        out = self.upgrade('-Apply')
        self.assert_ok(out)
        for path in (SEED, ADDED):
            self.assertEqual((self.project / path).read_bytes(), USER)
        manifests = list((self.project / '.git/trellisforge-backup').glob('*/backup-manifest.json'))
        backup = json.loads(manifests[-1].read_text(encoding='utf-8'))
        self.assertTrue({SEED, ADDED}.isdisjoint({e['path'] for e in backup['files']}))

    def test_missing_handoff_and_first_add_seeded(self):
        self.downstream()
        (self.project / SEED).unlink()
        self.assert_ok(self.upgrade('-Apply'))
        self.assertEqual((self.project / SEED).read_text(), 'seed 9.1\n')
        self.assertEqual((self.project / ADDED).read_text(), 'cache-9.1/\n')

    def test_all_kept_receipt_only_transition_has_no_file_writes(self):
        bodies = self.bodies('9.1')
        for path in (AGENT, TOML):
            bodies[path] = self.bodies('9.0')[path]
        self.save_version('9.1', bodies)
        self.publish('9.1')
        self.downstream()
        for path in (SEED, ADDED):
            dest = self.project / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(USER)
        before = self.snapshot()
        self.assert_ok(self.upgrade('-Apply'))
        after = self.snapshot()
        for path in before.keys() - {'.trellis/trellisforge.json'}:
            self.assertEqual(after[path], before[path])
        self.assertEqual(json.loads(after['.trellis/trellisforge.json'])['trellisforge_version'], '9.1')
        manifest = next((self.project / '.git/trellisforge-backup').glob('*/backup-manifest.json'))
        backup = json.loads(manifest.read_text(encoding='utf-8'))
        self.assertEqual(backup['files'], [])
        self.assertEqual(backup['added'], [])

    def test_multihop_uses_actual_source_seed_and_no_receipt_10(self):
        for version in ('9.0', '1.0'):
            with self.subTest(version=version):
                self.downstream(version)
                if version == '1.0':
                    (self.project / '.trellis/trellisforge.json').unlink(missing_ok=True)
                self.publish('9.2')
                self.assert_ok(self.upgrade('-Apply'))
                self.assertEqual((self.project / SEED).read_text(), 'seed 9.2\n')
                self.assertEqual((self.project / AGENT).read_text(encoding='utf-8'), agent('9.2'))

    def test_slots_preserve_original_bytes_and_toml_runtime(self):
        self.downstream()
        for path in (AGENT, TOML):
            p = self.project / path
            p.write_bytes(p.read_bytes().replace(DEFAULT.encode(), USER + b'Path C:\\test\\rules\n'))
        self.assert_ok(self.upgrade('-Apply'))
        for path in (AGENT, TOML):
            data = (self.project / path).read_bytes()
            body = re.search(rb'<!-- tf:slot project-rules START -->\r?\n(.*?)<!-- tf:slot project-rules END -->', data, re.S)[1]
            self.assertEqual(body, USER + b'Path C:\\test\\rules\n')
        prompt = tomllib.loads((self.project / TOML).read_text(encoding='utf-8'))['developer_instructions']
        self.assertIn('中文规则', prompt)
        self.assertIn(r'C:\test\rules', prompt)

    def test_first_slot_and_early_legal_slot(self):
        bodies = self.bodies('9.0')
        bodies[AGENT] = ('managed', 'Official 9.0\n\n')
        self.save_version('9.0', bodies)
        for early in (False, True):
            self.downstream()
            if early:
                (self.project / AGENT).write_bytes(agent('9.0', USER.decode()).encode())
            self.assert_ok(self.upgrade('-Apply'))
            data = (self.project / AGENT).read_bytes()
            self.assertIn(USER if early else DEFAULT.encode(), data)

    def test_slot_damage_and_shortcuts_zero_write(self):
        corrupt = [
            START + DEFAULT, START + START + DEFAULT + END + END,
            START + DEFAULT + END + START + DEFAULT + END,
            agent('9.0').replace('project-rules', 'unknown-name'),
            'Official 9.0\n',
            START.replace('-->', '') + DEFAULT + END,
        ]
        for mode in ('merge', 'canonical-equal', 'same-version'):
            self.publish('9.1')
            if mode == 'canonical-equal':
                bodies = self.bodies('9.1')
                bodies[AGENT] = self.bodies('9.0')[AGENT]
                self.save_version('9.1', bodies)
                self.publish('9.1')
            for text in corrupt:
                with self.subTest(mode=mode, text=text[:40]):
                    self.downstream('9.1' if mode == 'same-version' else '9.0')
                    (self.project / AGENT).write_text(text, encoding='utf-8')
                    before = self.snapshot()
                    self.assertNotEqual(self.upgrade('-Apply').returncode, 0)
                    self.assertEqual(self.snapshot(), before)

    def test_slot_removal_default_empty_custom_and_original_attachment(self):
        bodies = self.bodies('9.1')
        bodies[AGENT] = ('managed', 'Official 9.1\n\n')
        self.save_version('9.1', bodies)
        self.publish('9.1')
        for body in (DEFAULT.encode(), b'', USER, b' \n'):
            self.downstream()
            (self.project / AGENT).write_bytes(agent('9.0', body.decode()).encode())
            before = self.snapshot()
            result = self.upgrade('-Apply')
            if body in (DEFAULT.encode(), b''):
                self.assert_ok(result)
                self.assertNotIn(b'tf:slot', (self.project / AGENT).read_bytes())
            else:
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.snapshot(), before)
                reports = list((self.project / '.git/trellisforge-upgrade').glob('*/report.json'))
                report = json.loads(reports[-1].read_text(encoding='utf-8'))
                entry = next(e for e in report['paths'] if e['path'] == AGENT)
                self.assertEqual((reports[-1].parent / entry['original']).read_bytes(), before[AGENT])

    def test_toml_delimiter_and_control_character_fail_closed(self):
        for body in ("bad ''' closing\n", 'bad\x01 control\n'):
            self.downstream()
            (self.project / TOML).write_text("developer_instructions = '''\n" + agent('9.0', body) + "'''\n", encoding='utf-8')
            before = self.snapshot()
            self.assertNotEqual(self.upgrade('-Apply').returncode, 0)
            self.assertEqual(self.snapshot(), before)

    def test_ownership_invalid_missing_duplicate_reverse_and_rename(self):
        actions = [[], [{'action': 'ownership', 'path': SEED, 'to': 'managed'}],
                   [{'action': 'ownership', 'path': ADDED, 'to': 'seeded'}],
                   [{'action': 'ownership', 'path': '../escape', 'to': 'seeded'}],
                   [{'action': 'ownership', 'path': SEED, 'to': 'seeded'}] * 2,
                   [{'action': 'ownership', 'path': SEED, 'to': 'seeded'},
                    {'action': 'rename', 'path': SEED, 'to': 'other.md'}]]
        self.downstream()
        for value in actions:
            self.save_step('9.0', '9.1', value)
            before = self.snapshot()
            self.assertNotEqual(self.upgrade('-Apply').returncode, 0)
            self.assertEqual(self.snapshot(), before)
        self.downstream('9.1')
        bodies = self.bodies('9.2')
        bodies[SEED] = ('managed', 'retake\n')
        self.save_version('9.2', bodies)
        self.publish('9.2')
        before = self.snapshot()
        self.assertNotEqual(self.upgrade('-Apply').returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_seeded_intermediate_exit_and_reintroduction_fail_closed(self):
        initial_middle = self.bodies('9.1')
        for declared, ownership in ((False, 'seeded'), (True, 'managed'),
                                    (True, 'adoption-baseline'), (True, 'seeded')):
            with self.subTest(remove=declared, ownership=ownership):
                source = self.bodies('9.0')
                source[SEED] = ('seeded', 'seed 9.0\n')
                self.save_version('9.0', source)
                middle = dict(initial_middle)
                del middle[SEED]
                self.save_version('9.1', middle)
                self.save_step('9.0', '9.1', [{'action': 'remove', 'path': SEED}] if declared else [])
                destination = self.bodies('9.2')
                destination[SEED] = (ownership, 'retaken 9.2\n')
                self.save_version('9.2', destination)
                self.save_step('9.1', '9.2', [])
                self.publish('9.2')
                for deleted in (False, True):
                    self.downstream('9.0')
                    if deleted:
                        (self.project / SEED).unlink()
                    else:
                        (self.project / SEED).write_bytes(b'user owned\r\n')
                    before = self.snapshot()
                    result = self.upgrade('-Apply')
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('unsupported', result.stdout + result.stderr)
                    self.assertEqual(self.snapshot(), before)

    def test_seeded_explicit_exit_without_reintroduction_preserves_user_state(self):
        source = self.bodies('9.0')
        source[SEED] = ('seeded', 'seed 9.0\n')
        self.save_version('9.0', source)
        for version in ('9.1', '9.2'):
            content = self.bodies(version)
            del content[SEED]
            self.save_version(version, content)
        self.save_step('9.0', '9.1', [{'action': 'remove', 'path': SEED}])
        self.save_step('9.1', '9.2', [])
        self.publish('9.2')
        for deleted in (False, True):
            self.downstream('9.0')
            if deleted:
                (self.project / SEED).unlink()
            else:
                (self.project / SEED).write_bytes(b'user owned\r\n')
            self.assert_ok(self.upgrade('-Apply'))
            if deleted:
                self.assertFalse((self.project / SEED).exists())
            else:
                self.assertEqual((self.project / SEED).read_bytes(), b'user owned\r\n')

    def test_live_seed_drift_and_directory_fail_closed(self):
        self.downstream()
        seed = self.forge / 'templates/embedded-c-overlay' / SEED
        seed.write_text('drift\n')
        before = self.snapshot()
        self.assertNotEqual(self.upgrade('-Apply').returncode, 0)
        self.assertEqual(self.snapshot(), before)
        self.publish('9.1')
        (self.project / SEED).unlink()
        (self.project / SEED).mkdir()
        before = self.snapshot()
        self.assertNotEqual(self.upgrade('-Apply').returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_install_repeat_force_backup_and_byte_transaction_rollback(self):
        self.assert_ok(self.run_entry('install-embedded-c-overlay.ps1'))
        self.assertEqual((self.project / SEED).read_text(), 'seed 9.1\n')
        before = self.snapshot()
        self.assertNotEqual(self.run_entry('install-embedded-c-overlay.ps1').returncode, 0)
        self.assertEqual(self.snapshot(), before)
        (self.project / AGENT).write_bytes(USER)
        self.assert_ok(self.run_entry('install-embedded-c-overlay.ps1', '-Force'))
        backups = list((self.project / '.git/trellisforge-backup').glob('*/' + AGENT))
        self.assertTrue(any(p.read_bytes() == USER for p in backups))
        # Inject a failure only into the copied module's common writer, after
        # a raw byte payload has been written. Assert file/new-file/receipt rollback.
        module = self.forge / 'tools/lib/TrellisForgeOverlay.psm1'
        text = module.read_text(encoding='utf-8')
        text = text.replace('[System.IO.File]::WriteAllText($Path, $Content, (Get-OverlayUtf8NoBom))',
                            "if ($Path.EndsWith('injected.txt')) { throw 'injected failure' }; "
                            '[System.IO.File]::WriteAllText($Path, $Content, (Get-OverlayUtf8NoBom))')
        module.write_text(text, encoding='utf-8')
        script = self.tmp / 'rollback.ps1'
        script.write_text("$ErrorActionPreference = 'Stop'\n" + f"Import-Module '{module}' -Force\n"
                          "$writes = @(@{Relative='.trellis/agents/check.md'; Content=''; Bytes=[byte[]](65,13,10,66,10)}, "
                          "@{Relative='new-bytes.txt'; Content=''; Bytes=[byte[]](67)}, "
                          "@{Relative='injected.txt'; Content='fail'})\n"
                          f"Invoke-OverlayApply -TargetRoot '{self.project}' -Writes $writes -NewReceiptContent '{{}}'\n",
                          encoding='utf-8')
        before = self.snapshot()
        result = run_ps(script)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('injected failure', result.stdout + result.stderr)
        self.assertEqual(self.snapshot(), before)


if __name__ == '__main__':
    unittest.main()
