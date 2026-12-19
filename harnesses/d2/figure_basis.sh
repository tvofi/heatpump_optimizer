#!/bin/bash
# docs/how-it-works.md says "where a figure came from a measurement, it says so". For each measured figure listed
# below, takes its paragraph and checks it names a reproducible basis: a repository path to the scenario or harness
# that produced it. The comfort-weight table's Savings column is checked for the reference its percentages are
# against (baseline / thermostat / reference / against / relative to). The wood-reference figure is the null control.
# RESULT missing_basis=<figures without a basis>
ROOT=${1:-.}
cd "$ROOT" && python3 -I - <<'PY'
import re
text = open('docs/how-it-works.md').read()
paras = [' '.join(p.split()) for p in re.split(r'\n\s*\n', text)]
def para(anchor):
    for i, p in enumerate(paras):
        if anchor in p:
            return p, i
    return None, None
PATH = re.compile(r'\b(tests|dev|tools)/[\w./-]+\.(py|mjs|sh)\b')
figures = ['2.6–4.7 kWh', '28.55 SEK', 'about 5% of the two-zone winter bill', 'measured at roughly +34%']
missing = 0
for a in figures:
    p, _ = para(a)
    ok = bool(p and PATH.search(p))
    print(('ok     ' if ok else 'MISSING'), a)
    missing += (p is not None) and not ok
p, i = para('| 5 (default) | 19.4 °C | 53% |')
if p is not None:
    ctx = ' '.join(paras[max(0, i - 2): i + 2])
    ok = bool(re.search(r'baseline|thermostat|reference|against|relative to', ctx, re.I))
    print(('ok     ' if ok else 'MISSING'), 'comfort-weight table Savings reference')
    missing += not ok
p, _ = para('the pump drew between 0 and 4.5 % less')
print('null control (wood figure names its harness):', bool(p and PATH.search(p)))
print(f'RESULT missing_basis={missing}')
PY
