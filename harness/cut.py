import sys; sys.path[:0]=["tests/hastub","tests","custom_components"]
import asyncio as _asyncio
from dataclasses import replace as _dh_replace
from datetime import datetime, timedelta, timezone; from unittest import mock as _lim_mock
UTC=timezone.utc
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as _dh_dt
from heatpump_optimizer import away as _dh_away, thermal_model as _lim_tm
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _DhCoord
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
class R:
    bad=n=0
    @classmethod
    def check(c,name,ok,detail=""):
        c.n+=1
        if not ok: c.bad+=1; print("FAIL",name[:95])
s=open("tests/features_dhw.py").read(); a=s.index("# The tank's own reheat before a stated return (#4749)"); b=s.index("sys.exit(R.close",a)
exec(compile(s[a:b],"block","exec")); print("checks",R.n); sys.exit(R.bad>0)
