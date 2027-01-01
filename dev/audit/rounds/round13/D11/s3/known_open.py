#!/usr/bin/env python3
"""known_open.py: whether the two open D11 entries given to this seat still reproduce at the baseline.

METRIC: D11-s3-01: exit status of pre-edit.sh for a heading line added to RELEASE_NOTES.md off main, as Edit and as
  MultiEdit (2 = refused). D11-s3-03: exit status of `policy_lint.mjs --hooks` with pre-edit.sh replaced by `exit 0`.
RUN: python3 dev/audit/rounds/round13/D11/s3/known_open.py   (one scratch clone under $TMPDIR) ; exact.
INSTRUMENTED: .claude/hooks/pre-edit.sh, tools/policy/policy_lint.mjs --hooks.
"""
import json, os, subprocess, tempfile
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 6)); c = tempfile.mkdtemp() + '/c'
g = lambda *a: subprocess.run(['git', *a], cwd=c, check=True, capture_output=True)
subprocess.run(['git', 'clone', '-q', '--shared', '--no-checkout', R, c], check=True); g('checkout', '-q', '-b', 'fix/x', '9b111749abb52c7e075c7b6c1f5afe1ebb2d0894')
env = dict(os.environ, CLAUDE_PROJECT_DIR=c); f = c + '/RELEASE_NOTES.md'; first = open(f).read().split('\n')[0]; new = first + '\n\n## 99.0.0\n'
for tool, ti in (('Edit', dict(file_path=f, old_string=first, new_string=new)), ('MultiEdit', dict(file_path=f, edits=[dict(old_string=first, new_string=new)]))):
    r = subprocess.run(['bash', c + '/.claude/hooks/pre-edit.sh'], input=json.dumps(dict(tool_name=tool, tool_input=ti, cwd=c, hook_event_name='PreToolUse')), cwd=c, env=env, capture_output=True, text=True)
    print(f'RESULT pre_edit_{tool}_rc={r.returncode} exit', '|', r.stderr[:110].replace('\n', ' '))
for n, b in (('unedited', None), ('neutered', '#!/bin/bash\nexit 0\n')):
    if b: open(c + '/.claude/hooks/pre-edit.sh', 'w').write(b)
    r = subprocess.run(['node', 'tools/policy/policy_lint.mjs', '--hooks'], cwd=c, env=env, capture_output=True, text=True); print(f'RESULT hooks_{n}_rc={r.returncode} exit', '|', r.stdout.strip().split('\n')[-1][:150])
print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')
