"""A window written without a day selector before the first selector is dropped from the days that selector
does not name. The docs, the flat parser and the card read it as every day. Exit 1 on fault; --control
writes the same windows with the dayless one last. Run from the repository root with
PYTHONPATH=tests/hastub:tests:custom_components."""
import json, os, subprocess, sys
from datetime import datetime
from heatpump_optimizer import dhw_schedule as D
from heatpump_optimizer.thermal_model import ThermalParameters
from homeassistant.util import dt as dt_util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = ("weekend 09:00-10:00, 06:00-08:00" if "--control" in sys.argv
        else "06:00-08:00, weekend 09:00-10:00")
p = ThermalParameters.from_config({"dhw_tank_volume": 200, "dhw_schedule_enabled": True, "dhw_windows": spec})
monday = datetime(2026, 1, 19, 7, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE)
server = D.windows_in_force(p, None, monday)
card = json.loads(subprocess.run(["node", "-e",
    "const c=require(process.argv[1]+'/card_fns.js');console.log(JSON.stringify(c.windowsOnDay(process.argv[2],0)))",
    HERE, spec], capture_output=True, text=True, check=True).stdout)
w = D.parse_weekly_windows(spec)
print(f"spec={spec!r}\n  server Monday={server} card Monday={card} hot water due Mon 07:00={D.hour_in_windows(7.0, server)}")
print(f"  stored back to the editor as {D.format_weekly_windows(w)!r}")
sys.exit(int([tuple(x) for x in card] != list(server)))
