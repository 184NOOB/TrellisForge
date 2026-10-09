"""Independent review probes using the task's synthetic release fixture."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tests'))
from test_overlay_ownership_slots import SyntheticOverlayTests, SEED, AGENT


def run_case(kind):
    case = SyntheticOverlayTests()
    case.setUp()
    try:
        source = case.bodies('9.0')
        source[SEED] = ('seeded', 'seed 9.0\n')
        case.save_version('9.0', source)
        middle = case.bodies('9.1')
        del middle[SEED]
        case.save_version('9.1', middle)
        case.save_step('9.0', '9.1', [] if kind == 'undeclared-exit' else
                       [{'action': 'remove', 'path': SEED}])
        destination = case.bodies('9.2')
        if kind == 'retake':
            destination[SEED] = ('managed', 'retaken 9.2\n')
        case.save_version('9.2', destination)
        case.downstream('9.0')
        case.publish('9.2')
        before = case.snapshot()
        result = case.upgrade('-Apply')
        print(kind, 'exit=', result.returncode, 'seed=', (case.project / SEED).read_text(),
              'unchanged=', case.snapshot() == before)
        print(result.stdout)
        print(result.stderr)
    finally:
        case.doCleanups()


if __name__ == '__main__':
    for kind in ('undeclared-exit', 'retake'):
        run_case(kind)
