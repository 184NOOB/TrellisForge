"""Read-only real-host probes; keep runtime output separate from model acceptance."""
from pathlib import Path
import argparse
import json
import subprocess
import time

from build_validation_fixture import RESEARCH, clean_env, snapshot


def probe(case, host):
    repo = RESEARCH / 'validation-fixtures' / case
    out = RESEARCH / 'validation-results'
    stem = f'{case}-{host}-probe'
    prompt = ('仅做只读准备检查。不要运行工具、改文件、创建任务或派发代理。'
              '报告本轮平台自动注入中可见的工作流状态标题，以及用户执行方式优先规则。'
              '区分自动可见内容和你尚未读取的磁盘内容；不要猜测Hook是否启用。')
    (out / (stem + '.prompt.txt')).write_text(prompt, encoding='utf-8')
    before = snapshot(repo)
    if host == 'claude':
        args = ['claude.cmd', '-p', '--output-format', 'stream-json', '--verbose',
                '--debug', 'hooks', '--debug-file', str(out / (stem + '.debug.txt'))]
    else:
        args = ['codex.cmd', 'debug', 'prompt-input', prompt]
    started = time.monotonic()
    with (out / (stem + '.stdout.jsonl')).open('w', encoding='utf-8', newline='\n') as stdout, \
         (out / (stem + '.stderr.txt')).open('w', encoding='utf-8', newline='\n') as stderr:
        proc = subprocess.run(args, input=prompt if host == 'claude' else None,
                              cwd=repo, env=clean_env(), text=True, encoding='utf-8',
                              stdout=stdout, stderr=stderr, timeout=240)
    after = snapshot(repo)
    result = {'host': host, 'case': case, 'argv': args, 'exit_code': proc.returncode,
              'duration_seconds': round(time.monotonic() - started, 2),
              'changed_files': sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k)),
              'behavior_acceptance': False}
    (out / (stem + '.result.json')).write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('case')
    p.add_argument('host', choices=['claude', 'codex'])
    a = p.parse_args()
    probe(a.case, a.host)
