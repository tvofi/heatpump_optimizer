"""Reviewer: energy oracle on the base with both floors answered and evidence 1: does the bent circuit with a second source close? """
import sys,os,runpy
sys.path[:0]=[os.path.join(os.getcwd(),"tests"),os.path.join(os.getcwd(),"tests/hastub")]
import harness
from heatpump_optimizer import thermal_model as tm
f=tm.ThermalParameters.from_config.__func__
def g(cls,*a,**k):
 p=f(cls,*a,**k)
 if p.two_zone_enabled: p.upper_floor_emitter="radiators"; p.lower_floor_emitter="floor"
 p.emitter_evidence=1.0; return p
tm.ThermalParameters.from_config=classmethod(g)
runpy.run_path("tests/physics_metamorphic.py",run_name="__main__")
