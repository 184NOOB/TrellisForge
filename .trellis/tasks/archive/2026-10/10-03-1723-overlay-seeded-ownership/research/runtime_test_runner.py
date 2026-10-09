"""Windows sandbox fixture ACL adapter; never changes product code/assertions.

Python >=3.12 honors mkdir(mode=0700) on Windows. Under this restricted token
that ACL denies subsequent operations on tempfile fixtures. In this one test
process, tempfile alone inherits the ACL of a dedicated task-local directory.
All non-tempfile calls and paths outside that directory remain unchanged.
"""
import os
import sys
import tempfile
import unittest
import shutil
import subprocess
from pathlib import Path

TASK_RESEARCH = Path(__file__).resolve().parent
TEMP_ROOT = TASK_RESEARCH / 'runtime-test-temp'
TEMP_ROOT.mkdir(exist_ok=True)
REAL_OS = tempfile._os


class TempfileOS:
    def __getattr__(self, name):
        return getattr(REAL_OS, name)

    def mkdir(self, path, mode=0o777, *, dir_fd=None):
        absolute = Path(os.fsdecode(path)).resolve()
        if mode == 0o700 and absolute.is_relative_to(TEMP_ROOT.resolve()):
            mode = 0o777
        if dir_fd is None:
            return REAL_OS.mkdir(path, mode)
        return REAL_OS.mkdir(path, mode, dir_fd=dir_fd)


tempfile._os = TempfileOS()
tempfile.tempdir = str(TEMP_ROOT)
os.environ['TEMP'] = str(TEMP_ROOT)
os.environ['TMP'] = str(TEMP_ROOT)
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PATH'] = str(Path(sys.executable).parent) + os.pathsep + os.environ['PATH']
with tempfile.TemporaryDirectory(prefix='acl-probe-') as probe:
    child = Path(probe) / 'child'
    child.mkdir()
    (child / 'probe.txt').write_text('ACL adapter verified', encoding='utf-8')
assert not Path(probe).exists()
print('Environment-only tempfile ACL probe: PASS', flush=True)
if len(sys.argv) == 1:
    sys.exit(0)
start = Path(sys.argv[1]).resolve()
if '--copy' in sys.argv:
    # Some unchanged tests explicitly create fixtures under their repo root.
    # Use a byte-identical tracked source copy under the dedicated TEMP_ROOT;
    # do not relax the adapter's path boundary or alter those tests.
    root = TASK_RESEARCH.parents[3]
    source_repo = start.parents[2]
    copied = Path(tempfile.mkdtemp(prefix='s-'))
    tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=root).decode('utf-8').split('\0')
    count = 0
    for relative in filter(None, tracked):
        source = root / relative
        if not source.is_relative_to(source_repo):
            continue
        within = source.relative_to(source_repo)
        if source_repo == root and within.parts[0] in ('templates', 'history', 'migrations', 'docs', 'tests'):
            continue
        if within.parts[:2] in (('.trellis', 'tasks'), ('.trellis', 'workspace'), ('.trellis', '.runtime')):
            continue
        if not source.is_file():
            continue
        dest = copied / within
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
        assert source.read_bytes() == dest.read_bytes()
        count += 1
    if source_repo == root:
        # The installed project's shared ignore file exists but is Git-ignored;
        # copy its real bytes too. Never fabricate TEMPLATE-CONTENTS.md at root.
        actual_ignore = root / '.opencode/.gitignore'
        if actual_ignore.is_file():
            target_ignore = copied / '.opencode/.gitignore'
            target_ignore.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(actual_ignore, target_ignore)
            assert actual_ignore.read_bytes() == target_ignore.read_bytes()
            count += 1
    start = copied / start.relative_to(source_repo)
    print(f'Byte-identical tracked source copy: PASS ({count} files)', flush=True)
sys.path.insert(0, str(start))
pattern = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 'test_*.py'
suite = unittest.defaultTestLoader.discover(str(start), pattern=pattern)
result = unittest.TextTestRunner(verbosity=2).run(suite)
if '--copy' in sys.argv:
    shutil.rmtree(copied)
sys.exit(0 if result.wasSuccessful() else 1)
