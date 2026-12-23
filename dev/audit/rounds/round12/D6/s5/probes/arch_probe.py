"""Throwaway-package probes of tools/audit/archscore metrics; writes only a tempdir. usage: t.py layer|lit"""
import ast,sys,tempfile
from pathlib import Path
sys.path.insert(0,'tools/audit')
from archscore.metrics import layering, literal_clones, footprint, common as C
def mk(t,files):
    d=Path(t)/C.PKG_REL; d.mkdir(parents=True,exist_ok=True)
    for f,s in files.items(): (d/(f+'.py')).write_text(s)
    (d/'__init__.py').write_text(files.get('__init__',''))
def run(fn,files):
    with tempfile.TemporaryDirectory() as t:
        mk(t,files); C.reset_caches(); return fn(Path(t))
k=sys.argv[1]
if k=='layer':
    o="def _f():\n    pass\n"
    for n,a in [('from','from .o import _f\n'),('concat','from . import o as _o\ngetattr(_o,"_"+"f")\n'),
                ('vars','from . import o as _o\nvars(_o)["_f"]\n'),('alias','from . import o as _o\n_m=_o\n_m._f\n'),
                ('unpack','import importlib\n_MOD,_X=".o",1\nimportlib.import_module(_MOD,__package__)._f\n'),
                ('local','import importlib\ndef g():\n    _M=".o"\n    importlib.import_module(_M,__package__)._f\n')]:
        print(n, run(layering.measure,{'o':o,'s':a})['private_cross_module'],end='; ')
    r=run(layering.measure,{'s':'import scipy\nassert scipy\n'}); print('assert',r['unused_boundary_imports'])
if k=='dyn':
    r=run(layering.measure,{'o':'','s':'import importlib\ndef g(m):\n    importlib.import_module(f".{m}",__package__)\n'})
    print(r['details']['crossings'],'dynamic:computed' in str(r))
if k=='lit':
    base="def f(a=0,b=0,c=0): pass\n"
    def n(body): return run(literal_clones.measure,{'s':base+body})['value']
    print('same',n('x=f(1,24,1,2,3)\ny=f(1,24,1,2,3)\n'),
          'classattr',n('class H:\n    L=24\nx={"a":f(1,24,1),"b":1}\ny={"a":f(1,H.L,1),"b":1}\n'),
          'expr',n('x={"a":f(1,24,1),"b":1}\ny={"a":f(1,12*2,1),"b":1}\n'))
