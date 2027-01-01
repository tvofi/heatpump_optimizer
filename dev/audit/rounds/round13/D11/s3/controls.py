#!/usr/bin/env python3
"""controls.py: which positive control reaches each program of inventory.py.

METRIC: per program, `own` = its own self-test command (or none), `readers` = the CI self-test steps whose
  committed trace (tools/ci/selftest_closures.json) opened it, `gate` = the gate scripts whose measured
  closure (tests/closures.json) holds it. RUN: $HOME/venv-ci/bin/python3 <this> ; EXPECTED: exact counts.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inventory as inv


def own(p):
    t = inv.read(p); run = {'.py': 'python3', '.sh': 'bash'}.get(os.path.splitext(p)[1], 'node')
    wf = inv.run_text()
    m = re.search(r'\b(?:python3|bash|sh|node)( -I)? ' + re.escape(p) + r' (--self-test(?: --\w[\w-]* \S+)*|self-test)', wf)
    pre = ['env', 'PYTHONPATH=tests/hastub'] if p.startswith('tests/') else []
    if m: return (pre + [run] + (['-I'] if m.group(1) else []) + [p] + m.group(2).split())
    m = re.search(r"['\"](--self-test|self-test|--selftest|selftest)['\"]", t) or re.search(r'^\s*(--self-test|self-test)\)', t, re.M) or re.search(r'=\s*(--self-test)\b', t)
    if p.startswith('tests/') and not re.search(r'''(argv[^\n]{0,20}|args|cmd) == \[?["']-{0,2}self-?test|add_argument\("--self-test|add_parser\("self-?test|"--self-test" in argv|includes\(.--self-test''', t): m = None
    if m: return pre + [run] + (['-I'] if run == 'python3' and not pre else []) + [p, m.group(1)]
    if re.search(r'mutants|_selftest', p) and p in wf: return [run, p]
    return None


def table():
    steps = inv.governance_steps()
    c = json.loads(inv.read('tests/closures.json'))
    sc = c.get('closures') or c.get('scripts') or c
    gate = {k: (v if isinstance(v, list) else v.get('files', [])) for k, v in sc.items() if isinstance(v, (list, dict)) and k.endswith(('.py', '.mjs', '.sh'))}
    out = {}
    for k, p in inv.inventory():
        if k == 'workflow-job': continue
        out[p] = dict(kind=k, own=own(p), readers=sorted(i for i, (r, f) in steps.items() if p in f or p in r),
                      gate=sorted(g for g, f in gate.items() if p in f and g != p), sites=len(inv.sites(p)))
    return out


if __name__ == '__main__':
    T = table()
    for p, r in T.items():
        print(r['kind'], p, 'sites=%d' % r['sites'], 'own=' + (' '.join(r['own']) if r['own'] else '-'), 'readers=' + ','.join(r['readers'][:6]) + (f'+{len(r["readers"])-6}' if len(r['readers']) > 6 else ''), 'gate=' + ','.join(r['gate']))
