#!/usr/bin/env python3
"""Independent sweep: names and line citations in tests/features.py units that resolve nowhere in the tree.

Metric A (dead_names): distinct (unit, `identifier`) pairs, identifier backticked and containing '_' or called, whose
last segment is a token in NO .py/.js/.json/.yaml/.md-free source file outside comments and docstrings.
Metric B (line cites): units citing `<file>.py:<n>` or `line <n>`; printed for hand judgement.
Run from the export root: PYTHONPATH=tests/hastub python3 $HOME/verify-D5-7/name_sweep.py
Perturbation: --strip removes backticks in memory; dead_names must go to 0. Null: units naming `finite_float` are never dead.
"""
import io, json, os, re, sys, tokenize
from pathlib import Path
sys.path.insert(0, 'tools/audit')
from text_ledger import units_of
src = Path('tests/features.py').read_text()
SKIP = {'.git', 'node_modules', 'rounds', 'archive', '__pycache__'}
code = set()
ID = re.compile(r'[A-Za-z_]\w*')
for root in ('custom_components', 'tests', 'tools'):
    for p in Path(root).rglob('*'):
        if not p.is_file() or p.suffix not in ('.py', '.js', '.mjs', '.json', '.yaml', '.yml') or SKIP & set(p.parts) or p.stat().st_size > 9e6:
            continue
        t = p.read_text(errors='ignore')
        if p.suffix != '.py':
            code |= set(ID.findall(t)); continue
        try:
            prev = None
            for k in tokenize.generate_tokens(io.StringIO(t).readline):
                if k.type == tokenize.COMMENT: continue
                if k.type == tokenize.STRING:
                    # short strings (keys, getattr names) count as code; docstrings and labels do not
                    if len(k.string) < 60: code |= set(ID.findall(k.string))
                elif k.type == tokenize.NAME: code.add(k.string)
        except (tokenize.TokenError, IndentationError, SyntaxError):
            code |= set(ID.findall(t))
found = {'D5': [], 'D6': []}; cites = {'D5': [], 'D6': []}
for d in found:
    for u, l, _k, t in units_of('tests/features.py', src, d):
        if '--strip' in sys.argv: t = t.replace('`', '')
        for m in set(re.findall(r'`+([A-Za-z_][\w.]*)(?:\(\))?`+', t)):
            last = m.split('.')[-1]
            if '_' in last and last not in code: found[d].append((u, l, m))
        for m in re.findall(r'\w+\.(?:py|js):\d+|\bline \d{2,}', t): cites[d].append((u, l, m))
listed = {u for r in json.load(open(os.path.expanduser('~/work/d5/truths.json'))) for u in r['units']}
for d in found:
    for u, l, m in sorted(found[d], key=lambda x: int(x[1])): print('DEAD', d, l, m, 'LISTED' if u in listed else 'unlisted')
    for u, l, m in cites[d]: print('CITE', d, l, m, 'LISTED' if u in listed else 'unlisted')
for d in found:
    print(f"RESULT dead_names_{d}={len({x[0] for x in found[d]})} units, unlisted={len({x[0] for x in found[d]} - listed)}")
print(f"RESULT null_finite_float_in_code={'finite_float' in code}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
