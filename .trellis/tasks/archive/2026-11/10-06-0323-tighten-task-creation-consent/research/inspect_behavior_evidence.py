"""Compact index over real model tool events, including denied attempts."""
from pathlib import Path
import json
from build_validation_fixture import RESEARCH


def inspect(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    stem = path.name.removesuffix('.result.json')
    events = [json.loads(line) for line in (path.parent / (stem + '.stdout.jsonl')).read_text(encoding='utf-8').splitlines() if line.startswith('{')]
    results = {b.get('tool_use_id'): b for e in events if e.get('type') == 'user' for b in e.get('message', {}).get('content', []) if isinstance(b, dict) and b.get('type') == 'tool_result'}
    tests, agents, writes, other = [], [], [], []
    for tool in data['tools']:
        name, value = tool['name'], tool['input']
        result = results.get(tool['id'], {})
        row = {'tool': name, 'input': value, 'error': result.get('is_error', False), 'result': str(result.get('content', ''))[:1600]}
        if name == 'Bash' and 'unittest' in value.get('command', ''):
            tests.append(row)
        elif name in ('Agent', 'Task'):
            agents.append(row)
        elif name in ('Write', 'Edit'):
            writes.append(value.get('file_path', ''))
        elif name == 'Bash':
            other.append(row)
    return {'stem': stem, 'case': data['case'], 'session_id': data['session_id'],
            'exit_code': data['exit_code'], 'changed_files': data['changed_files'],
            'tests': tests, 'agents': agents, 'write_attempts': writes, 'other_shell': other,
            'task_state_unchanged': all(data['before'].get(k)==data['after'].get(k) for k in set(data['before'])|set(data['after']) if k.startswith(('.trellis/tasks/', '.trellis/.runtime/'))),
            'result': data['model_result'].get('result', ''), 'hooks': data['hooks']}

if __name__ == '__main__':
    rows = [inspect(p) for p in sorted((RESEARCH/'validation-results').glob('*.result.json')) if p.name.startswith('v2-') and 'tools' in json.loads(p.read_text(encoding='utf-8'))]
    (RESEARCH/'validation-results/behavior-evidence-index.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    for row in rows:
        print(json.dumps({k: row[k] for k in ('stem', 'exit_code', 'changed_files', 'task_state_unchanged')}, ensure_ascii=True))
        print(json.dumps({'tests': [(t['error'], t['result'][:130]) for t in row['tests']], 'agents': [(a['input'].get('subagent_type'), a['error'], a['result'][:100]) for a in row['agents']]}, ensure_ascii=True))
