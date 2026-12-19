"""D6 harness: plan sentence 'Measured on this tree: ... the card five, and none of them stress.py;
optimizer.py and coordinator.py select sixteen and do.' vs tests/closure.py select at the tree.
Run from the worktree root:  PYTHONPATH=tests/hastub python3 <this>
Metric: number of the sentence's checkable assertions (card count, card selects no stress.py,
optimizer.py count, optimizer.py selects stress.py, coordinator.py count, coordinator.py selects
stress.py) that tests/closure.py select --json contradicts.
Key: the 'run' list closure.py's select (production of the gate scope) returns.
Null control: the assertions that hold (optimizer.py selects stress.py; card selects no stress.py) read ok."""
import re, json, subprocess, os
W = {'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'sixteen':16}
doc = ' '.join(open('dev/programme/plan-2026-09-open-issues.md', encoding='utf-8').read().split())
m = re.search(r'Measured on this tree: a test file selects (\w+) script, the card (\w+), and none of them `stress\.py`; `optimizer\.py` and `coordinator\.py` select (\w+) and (do|do not)\.', doc)
card_n, prod_n, prod_stress = W[m.group(2)], W[m.group(3)], m.group(4) == 'do'
def sel(f):
    out = subprocess.run(['python3', 'tests/closure.py', 'select', '--json', '--files', f], capture_output=True, text=True,
                         env={**os.environ, 'PYTHONPATH': 'tests/hastub'}).stdout
    return json.loads(out)['run']
P = 'custom_components/heatpump_optimizer/'
card, opt, coo = sel(P + 'www/heatpump-optimizer-card.js'), sel(P + 'optimizer.py'), sel(P + 'coordinator.py')
checks = [('card count', card_n, len(card)), ('card selects no stress.py', True, 'tests/stress.py' not in card),
          ('optimizer.py count', prod_n, len(opt)), ('optimizer.py selects stress.py', prod_stress, 'tests/stress.py' in opt),
          ('coordinator.py count', prod_n, len(coo)), ('coordinator.py selects stress.py', prod_stress, 'tests/stress.py' in coo)]
# Second sentence (L2268-2270): 'docs/ is on tests/closure.py's INERT list, so a generator there needs no
# closure entry and editing one selects no gate script.' Checked on each generator under docs/img/.
m2 = re.search(r"so a generator there needs no closure entry and editing one selects (no|a) gate script", doc)
gens = sorted(os.path.join(r, f) for r, _, fs in os.walk('docs/img') for f in fs if f.endswith(('.py', '.mjs')))
for g in gens:
    checks.append((f'{g} selects no gate script', m2.group(1) == 'no', len(sel(g)) == 0))
bad = 0
for name, said, got in checks:
    ok = said == got; bad += not ok
    print(f"{'ok  ' if ok else 'FALSE'} {name}: plan says {said}, closure.py select gives {got}")
print(f'RESULT mismatches={bad}')
