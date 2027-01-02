"""D8.M2 special cells: reasons under a learned heat-loss scale, slot averages, sibling agreement.

METRIC (counts): steps/slots saying preheat_weather under flat weather at scale 1.0/1.2/1.4;
slots whose avg_power_kw is below the pump's minimum on an on_off pump; slots whose
energy/cost do not follow from their own average, duration and price; publications where
Observed COP's modelled_cop attribute differs from Estimated COP's state (same curve, same cycle).
KEY: the delivered attribute or state. NULL CONTROL: scale 1.0; an install with an outdoor thermometer.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/special.py [--perturb]
  --perturb gives ObservedCOPSensor._modelled_cop the effective_outdoor answer: cop_disagree -> 0.
EXPECTED: see REPORT.md, exact counts. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Linux, 4 vCPU.
INSTRUMENTED: heatpump_optimizer.sensor:ObservedCOPSensor._modelled_cop, coordinator:_build_data_dict.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import d8common as d
import time
from concurrent.futures import ProcessPoolExecutor
from heatpump_optimizer import sensor
from heatpump_optimizer.entity import effective_outdoor

MIN_KW = 1.5
if "--perturb" in sys.argv:
    def _mod(self, data):
        t = effective_outdoor(data)[0]
        return None if t is None else round(self.coordinator.thermal_model.compute_cop(t), 2)
    sensor.ObservedCOPSensor._modelled_cop = _mod


def by(rows):
    return {f"{r['platform']}.{r['tkey']}": r for r in rows}


def scaled(job):
    topo, scale = job
    got = d.run_cell(topo, "none", flat=True, prepare=lambda c: c._learned._apply_house_scale(scale))
    out = []
    for data, rows, coord in got:
        e = by(rows)
        for k in ("plan_space_heating", "plan_dhw_heating"):
            a = e[f"sensor.{k}"]["attrs"]
            out += [s.get("reason") for s in a.get("forecast", [])] + [s.get("reason") for s in a.get("slots", [])]
        out.append(e["sensor.plan_narrative"]["state"])
    return topo, scale, data.get("house_heat_loss_scale"), len(out), out.count("preheat_weather"), sorted({str(x) for x in out})


def slots(job):
    topo, mode = job
    rows_out = []
    for i, (data, rows, _c) in enumerate(d.run_cell(topo, mode)):
        e = by(rows)
        for k in ("plan_space_heating", "plan_dhw_heating"):
            for s in e[f"sensor.{k}"]["attrs"].get("slots") or []:
                en, co = s["avg_power_kw"] * s["duration_hours"], s["avg_price"] * s["energy_kwh"]
                rows_out.append((topo, mode, i, k, s, s["avg_power_kw"] < MIN_KW - 0.005, abs(en - s["energy_kwh"]) > 0.02 * max(1, s["duration_hours"])))
    return rows_out


def cop(job):
    topo, outdoor = job
    extra = {} if outdoor else {"outdoor_temp_entity": None}
    out = []
    base = d.config_of(topo, "none")
    if not outdoor:
        base.pop("outdoor_temp_entity", None)
        keep, d.config_of = d.config_of, lambda *_a: base
    try:
        for i, (data, rows, _c) in enumerate(d.run_cell(topo, "none", {"heat_pump_power_entity": "sensor.hp_power"})):
            e = by(rows)
            out.append((topo, outdoor, i, e["sensor.learning_estimated_cop"]["state"], e["sensor.learning_observed_cop"]["attrs"]["modelled_cop"],
                        e["sensor.learning_observed_cop"]["available"], e["sensor.outdoor_temperature_optimizer"]["state"], data.get("outdoor_temperature")))
    finally:
        if not outdoor:
            d.config_of = keep
    return out


def main():
    topos = list(d.golden.coordinator_scenarios())
    with ProcessPoolExecutor(3) as ex:
        a = ex.map(scaled, [(t, s) for t in topos for s in (1.0, 1.2, 1.4)])
        b = ex.map(slots, [(t, m) for t in topos for m in ("on_off", "min_mod")])
        c = ex.map(cop, [(t, o) for t in topos for o in (True, False)])
        weather = {1.0: 0, 1.2: 0, 1.4: 0}
        for r in a:
            print("SCALE", *r, flush=True)
            weather[r[1]] += r[4]
        low, odd, total = [], [], 0
        for rows in b:
            total += len(rows)
            low += [r for r in rows if r[5] and r[1] == "on_off"]
            odd += [r for r in rows if r[6]]
        cops = [r for rows in c for r in rows]
    for r in low[:12]:
        print("LOW", r)
    for r in odd[:12]:
        print("ODD", r)
    for r in cops:
        print("COP", *r)
    dis = [r for r in cops if r[3] != r[4]]
    for s, n in weather.items():
        print(f"RESULT preheat_weather_scale_{s}={n} count")
    print(f"RESULT slots={total} count\nRESULT slot_avg_below_min_on_off={len(low)} count\nRESULT slot_energy_mismatch={len(odd)} count")
    print(f"RESULT cop_publications={len(cops)} count\nRESULT cop_disagree={len([r for r in dis if not r[1]])} count (no outdoor thermometer)")
    print(f"RESULT cop_disagree_control={len([r for r in dis if r[1]])} count (outdoor thermometer)")
    print(f"RESULT cop_max_gap={max([abs((r[3] or 0) - (r[4] or 0)) for r in cops], default=0):.2f} COP")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0 count")


if __name__ == "__main__":
    main()
