"""D6 harness: the plan's stated count of its ordering principles vs the numbered list it introduces.
Run from the worktree root:  python3 <this>
Metric: |stated principles - numbered top-level items in '## Why this order'| (0 = true).
Null control: the same kind of stated-count-vs-enumerated-list check on L1320 ('The seven
[policy] recurring friction: issues ... (#1069, ...)'), which reads 0."""
import re
W = {'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10}
t = open('dev/programme/plan-2026-09-open-issues.md', encoding='utf-8').read()
sec = t.split('## Why this order', 1)[1].split('\n## ', 1)[0]
stated = W[re.search(r'(\w+) principles decide it', sec).group(1).lower()]
items = re.findall(r'^(\d+)\. \*\*', sec, re.M)
print(f'stated={stated} numbered_items={len(items)} ({",".join(items)})')
fr = ' '.join(t.split('## Open friction issues', 1)[1].split('\n\n', 2)[1].split())
m = re.search(r'The (\w+) `\[policy\] recurring friction:` issues .*?\(([^)]*)\)', fr)
n_ctrl = len(re.findall(r'#\d+', m.group(2)))
print(f'null control: friction issues stated={W[m.group(1)]} listed={n_ctrl} diff={abs(W[m.group(1)] - n_ctrl)}')
print(f'RESULT count_diff={abs(stated - len(items))}')
