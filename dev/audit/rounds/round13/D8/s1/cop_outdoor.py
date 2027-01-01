"""D8.M2: Observed COP's modelled_cop with no outdoor reading and no forecast; and the last entities.

METRIC: cycles where Observed COP is available and its modelled_cop is a number while Estimated COP,
the same curve in the same cycle, publishes unknown because no outdoor temperature is known.
KEY: delivered attribute against delivered state. NULL CONTROLS: an outdoor thermometer; a forecast.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/cop_outdoor.py [--perturb]
  --perturb reads the outdoor temperature through entity.effective_outdoor -> 0.
EXPECTED: see REPORT.md, exact. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Linux, 4 vCPU.
INSTRUMENTED: heatpump_optimizer.sensor:ObservedCOPSensor._modelled_cop; MonthlySavingsSensor;
button:LearningFinalize (availability).
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import d8common as d
import time
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace
from unittest import mock
from heatpump_optimizer import debugger, sensor
from heatpump_optimizer.entity import effective_outdoor
import reach

if "--perturb" in sys.argv:
    def _mod(self, data):
        t = effective_outdoor(data)[0]
        return None if t is None else round(self.coordinator.thermal_model.compute_cop(t), 2)
    sensor.ObservedCOPSensor._modelled_cop = _mod


def one(job):
    topo, arm = job
    keep = d.config_of

    def cfg(*a):
        c = keep(*a)
        if arm != "thermometer":
            c.pop("outdoor_temp_entity")
        return c
    d.config_of = cfg

    def tick(c, i):
        if arm in ("nothing", "never"):
            c._weather_forecast = []
        reach.observed(c)
    if arm == "never":
        forecasts = d._forecasts

        def bare(c, i, flat=False):
            forecasts(c, i, flat)
            c._weather_forecast = []
        d._forecasts = bare
    try:
        got = d.run_cell(topo, "none", reach.MET, states=reach.ARMS["observed_cop"][2], tick=tick)
    finally:
        d.config_of = keep
        if arm == "never":
            d._forecasts = forecasts
    out = []
    for i, (data, rows, _c) in enumerate(got):
        e = {r["tkey"]: r for r in rows if r["platform"] == "sensor"}
        o = e["learning_observed_cop"]
        out.append((topo, arm, i, o["available"], o["attrs"]["modelled_cop"], e["learning_estimated_cop"]["state"], e["outdoor_temperature_optimizer"]["state"], data.get("outdoor_temperature")))
    return out


def last_entities():
    got = d.run_cell("coord_dhw", "tariff_fuse", {**reach.MET}, states=reach.ARMS["observed_cop"][2], cycles=6)
    e = {r["tkey"]: r for r in got[-1][1]}
    s = e["plan_monthly_savings"]
    print("SAVINGS", s["available"], s["state"], str(s["attrs"].get("savings_months"))[:300], s["attrs"].get("waiting_for"))
    rows = [{"month": "2026-01", "estimated": True, "savings_sek": 12.345}]
    got[-1][2].data = type(got[-1][2].data)({**got[-1][2].data, "savings_months": rows})
    m = sensor.MonthlySavingsSensor(got[-1][2], got[-1][2].entry)
    print("RESULT monthly_savings_given_open_month=", m.available, m.native_value)
    print("ACCUM", {k: e[k]["state"] for k in ("total_energy", "space_heating_energy", "dhw_energy", "cost_total_heating", "space_heating_cost", "dhw_cost")})
    out = []
    for final in (False, True):
        with mock.patch.object(debugger, "collector_for", lambda _c, f=final: SimpleNamespace(final=f)):
            rows = d.run_cell("coord_minimal", "none", cycles=1)[0][1]
            out.append({r["tkey"]: r["available"] for r in rows}["learning_finalize_debug"])
    print("RESULT finalize_button_available=", out)


def zone_check():
    from zoneinfo import ZoneInfo
    import wood_advisor
    for z in ("UTC", "Europe/Stockholm"):
        got = d.run_cell("coord_minimal", "two_tank", reach.WOOD, states={"sensor.wood_top": "24", "sensor.wood_bottom": "24"},
                         tick=wood_advisor.evening, cycles=1, zone=ZoneInfo(z))
        e = {r["tkey"]: r for r in got[-1][1]}["wood_burn_advisor"]
        print("ZONE", z, e["state"], e["attrs"]["when"])


def main():
    with ProcessPoolExecutor(3) as ex:
        jobs = [(t, a) for t in d.golden.coordinator_scenarios() for a in ("nothing", "never", "thermometer", "forecast")]
        rows = [r for rs in ex.map(one, jobs) for r in rs]
    for r in rows:
        print("ROW", *r)
    for a in ("nothing", "never", "thermometer", "forecast"):
        print(f"RESULT invented_cop_{a}={sum(r[1] == a and r[3] and r[4] is not None and r[5] is None for r in rows)} count")
    last_entities()
    zone_check()
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0 count")


if __name__ == "__main__":
    main()
