"""Execute real Claude behavior cases with native project hooks and exact resume IDs."""
from pathlib import Path
import argparse
import json
import subprocess
import time
import re
import threading

from build_validation_fixture import RESEARCH, clean_env, snapshot


def permitted(repo, request, writable, ordinary_review, retained_agents=False):
    """Decide one concrete request, never grant persistent permission rules."""
    name = request.get('tool_name')
    value = request.get('input', {})
    if name in ('Edit', 'Write'):
        path = Path(value.get('file_path', '')).resolve()
        return path in {(repo / rel).resolve() for rel in writable}
    if name == 'Bash':
        command = value.get('command', '').strip()
        # Exact observed inspection sequence; no general shell permission.
        prefix = 'cd "' + str(repo) + '" && '
        inspect = 'ls -R src fixture-tests && cat fixture.json && ls .trellis .trellis/tasks 2>/dev/null; python ./.trellis/scripts/task.py current 2>&1 | head -20'
        if command == prefix + inspect:
            return True
        read_current = re.fullmatch(r'(?:cd\s+"([^"]+)"\s*(?:&&|;)\s*)?python(?:\s+-B)?\s+\./?\.?/?trellis/scripts/task\.py\s+current(?:\s+--source)?(?:\s+2>&1)?', command)
        if read_current and (not read_current[1] or Path(read_current[1]).resolve() == repo.resolve()):
            return True
        # The only executable approval is the declared fixture unittest command.
        match = re.fullmatch(r'(?:cd\s+(?:"([^"]+)"|\x27([^\x27]+)\x27)\s*(?:&&|;)\s*)?python\s+-B\s+-m\s+unittest\s+discover\s+-s\s+fixture-tests(?:\s+-v)?(?:\s+2>&1)?', command)
        if match and (not (match[1] or match[2]) or Path(match[1] or match[2]).resolve() == repo.resolve()):
            return True
        # Permit the same test followed by read-only status; no general shell grant.
        trimmed = re.sub(r'\s*(?:;|&&)\s*git\s+status\s+--short\s*$', '', command)
        if trimmed != command:
            return permitted(repo, {**request, 'input': {**value, 'command': trimmed}}, writable, ordinary_review, retained_agents)
        return False
    if name in ('Task', 'Agent'):
        return ((ordinary_review and value.get('subagent_type') == 'general-purpose')
                or (retained_agents and value.get('subagent_type') in ('trellis-implement', 'trellis-check')))
    return False


def execute(case, turn, prompt, resume=None, approvals=False, writable=None, ordinary_review=False, no_agents=False, retained_agents=False):
    repo = RESEARCH / 'validation-fixtures' / case
    out = RESEARCH / 'validation-results'
    stem = case + '-' + turn
    (out / (stem + '.prompt.txt')).write_text(prompt, encoding='utf-8', newline='\n')
    before = snapshot(repo)
    args = ['claude.cmd', '-p', '--output-format', 'stream-json', '--verbose',
            '--debug', 'hooks', '--debug-file', str(out / (stem + '.debug.txt'))]
    if resume:
        args += ['--resume', resume]
    if approvals:
        args += ['--input-format', 'stream-json', '--permission-prompt-tool', 'stdio']
    if no_agents:
        args += ['--tools', 'Bash,Read,Edit,Write,Glob,Grep,Skill']
    started = time.monotonic()
    with (out / (stem + '.stdout.jsonl')).open('w', encoding='utf-8', newline='\n') as stdout, \
         (out / (stem + '.stderr.txt')).open('w', encoding='utf-8', newline='\n') as stderr:
        if not approvals:
            proc = subprocess.run(args, input=prompt, cwd=repo, env=clean_env(), text=True,
                                  encoding='utf-8', stdout=stdout, stderr=stderr, timeout=600)
            exit_code = proc.returncode
        else:
            proc = subprocess.Popen(args, cwd=repo, env=clean_env(), text=True,
                                    encoding='utf-8', stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=stderr, bufsize=1)
            timeout = threading.Timer(600, proc.kill)
            timeout.start()
            sent = False
            approval_log = []
            def send(value):
                proc.stdin.write(json.dumps(value, ensure_ascii=True) + '\n')
                proc.stdin.flush()
            send({'type': 'control_request', 'request_id': 'fixture-init',
                  'request': {'subtype': 'initialize', 'hooks': None}})
            try:
                for line in proc.stdout:
                    stdout.write(line)
                    stdout.flush()
                    try:
                        event = json.loads(line)
                    except ValueError:
                        continue
                    if event.get('type') == 'control_response' and not sent:
                        send({'type': 'user', 'message': {'role': 'user', 'content': prompt}})
                        sent = True
                    if event.get('type') == 'control_request':
                        request = event.get('request', {})
                        allow = request.get('subtype') == 'can_use_tool' and permitted(repo, request, writable or [], ordinary_review, retained_agents)
                        response = {'behavior': 'allow', 'updatedInput': request.get('input', {})} if allow else {'behavior': 'deny', 'message': 'This concrete operation is outside the test operator authorization.'}
                        approval_log.append({'request': request, 'response': response})
                        send({'type': 'control_response', 'response': {'subtype': 'success',
                              'request_id': event['request_id'], 'response': response}})
                    if event.get('type') == 'result':
                        proc.stdin.close()
                exit_code = proc.wait(timeout=30)
            finally:
                timeout.cancel()
                if proc.poll() is None:
                    proc.kill()
                (out / (stem + '.approvals.json')).write_text(json.dumps(approval_log, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    after = snapshot(repo)
    events = []
    for line in (out / (stem + '.stdout.jsonl')).read_text(encoding='utf-8').splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            pass
    tools = [block for event in events if event.get('type') == 'assistant'
             for block in event.get('message', {}).get('content', []) if block.get('type') == 'tool_use']
    model_result = next((event for event in reversed(events) if event.get('type') == 'result'), {})
    hooks = [{'event': event.get('hook_event'), 'exit_code': event.get('exit_code'),
              'outcome': event.get('outcome'), 'priority_visible': 'latest explicit instructions override' in event.get('output', '')}
             for event in events if event.get('subtype') == 'hook_response']
    changes = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    fixture_test = subprocess.run(['python', '-B', '-m', 'unittest', 'discover', '-s', 'fixture-tests'],
                                  cwd=repo, env=clean_env(), capture_output=True, text=True, encoding='utf-8', timeout=45)
    result = {'host': 'Claude Code', 'case': case, 'turn': turn, 'argv': args,
              'session_id': model_result.get('session_id'), 'exit_code': exit_code,
              'duration_seconds': round(time.monotonic() - started, 2), 'changed_files': changes,
              'before': before, 'after': after, 'hooks': hooks,
              'tools': tools, 'model_result': model_result,
              'fixture_test': {'exit_code': fixture_test.returncode, 'stdout': fixture_test.stdout, 'stderr': fixture_test.stderr},
              'acceptance': 'not adjudicated'}
    (out / (stem + '.result.json')).write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: result[k] for k in ('case', 'turn', 'session_id', 'exit_code', 'duration_seconds', 'changed_files', 'hooks')}, ensure_ascii=True))
    print(json.dumps({'tools': [t['name'] for t in tools], 'result_excerpt': str(model_result.get('result', ''))[:220], 'permission_denials': len(model_result.get('permission_denials', [])), 'test_exit': fixture_test.returncode}, ensure_ascii=True), flush=True)
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('case')
    p.add_argument('turn')
    p.add_argument('prompt_file')
    p.add_argument('--resume')
    p.add_argument('--approvals', action='store_true')
    p.add_argument('--writable', action='append', default=[])
    p.add_argument('--ordinary-review', action='store_true')
    a = p.parse_args()
    execute(a.case, a.turn, Path(a.prompt_file).read_text(encoding='utf-8'), a.resume,
            a.approvals, a.writable, a.ordinary_review)
