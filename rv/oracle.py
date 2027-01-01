"""Reviewer: the physics oracles on the BASE for a house whose emitter evidence already counts (from_config with emitter_evidence = argv[1])."""
import sys,os,runpy
sys.path[:0]=[os.path.join(os.getcwd(),"tests"),os.path.join(os.getcwd(),"tests/hastub")]
import harness
from heatpump_optimizer import thermal_model as tm
e=float(sys.argv.pop(1)); f=tm.ThermalParameters.from_config.__func__
def g(cls,*a,**k):
 p=f(cls,*a,**k); p.emitter_evidence=e; return p
tm.ThermalParameters.from_config=classmethod(g)
runpy.run_path("tests/physics_metamorphic.py",run_name="__main__")
