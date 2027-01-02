"""The tank set-point the arbiter writes on idle and space steps while another source holds the tank at 52 C.

Command, once in each tree: PYTHONPATH=tests:tests/hastub python3 spike/idle.py
Metric: PumpCommand.dhw_setpoint, C, per duty, operating mode and supply switch. 50 or 55 arms the pump's own tank thermostat; 30 does not.
Null control: option off, and the source unavailable: the same rows in both trees.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "h17"))
import asyncio, rig
from ctx import CTX, DUTY, DUTY_ST
from heatpump_optimizer import hybrid_source, pump_arbiter
from homeassistant.util import dt as dt_util
O = {**DUTY, **CTX["hybrid"]["options"], "hybrid_source_availability_entity": "binary_sensor.avail"}
S = {**DUTY_ST, **CTX["hybrid"]["states"], "sensor.dhw": "52.0"}


def main():
    for owns, avail in ((True, "on"), (True, "off"), (False, "on")):
        for switch in (True, False):
            opts = dict(O)
            if not switch:
                opts.pop("heat_pump_switch_entity", None)
            for mode in ("Hot water", "Heating", "Heating + hot water"):
                st = {**S, "binary_sensor.avail": avail, "select.mode": mode}
                rig.FLOW_STATES = st
                res, e = asyncio.run(rig.save_option("building", "hybrid_source_owns_dhw", owns, rig.BASE_DATA, opts))
                h, c = rig.build_coord(e, st, flat=False)
                d = rig.run_cycles(c, 1)
                sel = h.states.get("select.mode")
                offered = (sel.attributes or {}).get("options") or []
                inp, now = c.arbiter_inputs(), dt_util.now()
                row = {k: pump_arbiter.desired(c, inp, k, now) for k in ("idle", "space", "dhw")}
                print(f"owns={owns} available={avail} switch={switch} mode={mode!r:22} offered={mode in offered} "
                      + "  ".join(f"{k}: mode={r.mode} tank={r.dhw_setpoint}" for k, r in row.items())
                      + f"  answer={getattr(hybrid_source.observed(c), 'hot_water', '-')}  plan_kwh={sum(x or 0 for x in d['horizon']['dhw_power'])/4:.2f}", flush=True)


if __name__ == "__main__":
    main()
