#!/usr/bin/env python3
"""D6-s6 check: evaluates checks/a_numbers.txt (ids | expression) over the imported production modules.
Metric: count of expressions not true.  Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/run_checks.py
Expected (exact): bad 0. Perturbation: change any production constant named there; bad rises.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys,importlib,glob
sys.path[:0]=[os.getcwd(),'tests/hastub']
P='custom_components.heatpump_optimizer'
class NS(dict):
    def __missing__(s,k):
        m=importlib.import_module(P+'.'+k); s[k]=m; return m
import builtins; ns=NS(vars(builtins)); ns["__builtins__"]=builtins; bad=0
for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+'/checks/a_*.txt')):
    for l in open(f):
        if l.startswith('#') or '|' not in l: continue
        ids,e=l.rstrip('\n').split(' | ',1)
        try: r=eval(e,ns)
        except Exception as x: r=f'ERR {type(x).__name__}: {x}'
        if r is not True: bad+=1; print('NOT-TRUE',ids,r,e[:120])
print('bad',bad)
