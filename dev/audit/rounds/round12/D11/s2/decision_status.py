#!/usr/bin/env python3
# Purpose: staleness of dev/governance/decisions/* against the tree, where
#   policy_lint.mjs's `citations` class does not reach (decisions are outside the
#   --corpus-filter corpus). Three reads per decision file:
#   (1) status: frontmatter `status:`/`superseded-by:` and the `Status:` line;
#   (2) every backticked repo path in the file, resolved against `git ls-files`
#       directly or through tests/layout.json's retired/lifted move map; a line
#       that pins a commit or branch (`at commit`, `branch`, `archived`,
#       `not on main`, `at \`<sha>\``), or is followed by one, is history and skipped;
#   (3) a decision whose status is still `proposed` while it sits on main.
# Metric: RESULT unresolved_in_force = path tokens in decisions not superseded or
#   revoked that resolve neither directly nor via the move map (history lines
#   skipped); RESULT proposed_on_main = decisions whose Status line starts
#   `proposed`; RESULT fm_supersession_gap = frontmatter decisions whose status
#   note names a replacing decision (`ADR 000N states what replaced it`) while
#   superseded-by is empty.
# Command: python3 dev/audit/rounds/round12/D11/s2/decision_status.py
# Count key: tokens read from the decision text; existence from git ls-files.
# Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
# Expected at baseline: unresolved_in_force=14, proposed_on_main=1, fm_supersession_gap=0.
# Perturbations: re-creating the removed workflow
#   .github/workflows/budget-raise-gate-rerun.yml (0013's mechanism) lowers
#   unresolved_in_force by 1; deleting tools/pr/app_approve.sh (0017's live
#   path) raises it; 0018's Status line made `accepted` drops proposed_on_main to 0.
import glob
import json
import os
import re
import subprocess
import sys

T = set(subprocess.run(['git', 'ls-files'], capture_output=True, text=True, check=True).stdout.split())
T = {t for t in T if os.path.exists(t)}
D = set()
for t in T:
    p = t
    while '/' in p:
        p = p.rsplit('/', 1)[0]
        D.add(p)
L = json.load(open('tests/layout.json'))
MOVES = [(r['old'], r['new']) for r in L['retired'] + L['lifted'] if r.get('new')]
HIST = re.compile(r'at commit|on branch|branch `|archived|not on main|at `[0-9a-f]{7,}`|session-scratch')


def mapped(tok):
    t = tok
    for _ in range(3):
        best = None
        for o, n in MOVES:
            if t == o.rstrip('/') or t == o or (o.endswith('/') and t.startswith(o)):
                if best is None or len(o) > len(best[0]):
                    best = (o, n)
        if not best:
            break
        o, n = best
        t = n.rstrip('/') if t in (o, o.rstrip('/')) else n + t[len(o):]
    return t


def ok(tok):
    t = tok.rstrip('/')
    m = mapped(tok).rstrip('/')
    return t in T or t in D or m in T or m in D


def main():
    files = sorted(glob.glob('dev/governance/decisions/*.md'))
    unresolved, proposed, gap, checked = [], [], [], 0
    for f in files:
        text = open(f, encoding='utf-8').read()
        num = os.path.basename(f)[:4]
        fm = re.search(r'^status:\s*(\S+)', text, re.M)
        st = re.search(r'^Status:\s*([^\n]*)', text, re.M)
        status = (st[1] if st else (fm[1] if fm else '')).strip()
        sup = re.search(r'^superseded-by:\s*\[(.*)\]', text, re.M)
        dead = (fm and fm[1] == 'superseded') or status.lower().startswith(('revoked', 'superseded'))
        if status.lower().startswith('proposed'):
            proposed.append(num)
        if sup is not None and not re.findall(r'\d{4}', sup[1]) and re.search(r'ADR (\d{4}) states what replaced it', text):
            gap.append(num)
        print(f'DECISION {num} status={status[:70]!r} in_force={not dead}')
        if dead:
            continue
        lines = text.splitlines()
        for i, line in enumerate(lines, 1):
            nxt = lines[i] if i < len(lines) else ''
            if HIST.search(line) or HIST.search(nxt):
                continue
            for tok in re.findall(r'`([A-Za-z0-9_.\-/]+)`', line):
                if '/' not in tok or tok.startswith(('http', '-')):
                    continue
                if not (re.search(r'\.(md|py|mjs|js|sh|json|yml|yaml|txt)$', tok) or tok.endswith('/')):
                    continue
                checked += 1
                if not ok(tok):
                    unresolved.append(f'{f}:{i} `{tok}`')
    for u in unresolved:
        print('UNRESOLVED', u)
    print('PROPOSED', ' '.join(proposed))
    print('FM_GAP', ' '.join(gap))
    print(f'RESULT decisions={len(files)} count')
    print(f'RESULT paths_checked_in_force={checked} count')
    print(f'RESULT unresolved_in_force={len(unresolved)} count')
    print(f'RESULT proposed_on_main={len(proposed)} count')
    print(f'RESULT fm_supersession_gap={len(gap)} count')
    return 0


if __name__ == '__main__':
    sys.exit(main())
