"""Runs f71/f76 with the two names the change removes put back: ROW as the mode's own hold."""
import sys,os,runpy
sys.path[:0]=[os.path.join(os.getcwd(),"tests"),os.path.join(os.getcwd(),"custom_components")]
import harness
from heatpump_optimizer import pump_arbiter as a, off_restore as o
if not hasattr(a,"ROW"): a.ROW=a.HOLD_KEYS["mode"]
if not hasattr(a,"OWN_VALUE_SLOTS"): a.OWN_VALUE_SLOTS=()
from heatpump_optimizer import fault_hold as fh
if not hasattr(fh,"_RELEASED_HOLDING"): fh._RELEASED_HOLDING=set()
f=sys.argv[1]; sys.argv=[f]; runpy.run_path(f,run_name="__main__")
