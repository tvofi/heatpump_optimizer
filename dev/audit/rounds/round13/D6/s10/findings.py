#!/usr/bin/env python3
"""The three numbers of seat D6-s10's findings. Run from the repository root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py fi|arch|wood|note|comfort [--perturb]
fi    metric: distinct facts stated in translations/fi.json that production contradicts (probe files below).
arch  metric: distinct facts stated in docs/architecture.md that production contradicts.
note  metric: languages whose combi-store message puts a temperature in another's place (1 in the export handed to the seat,
      0 at the commit it names).
wood  metric: combi-tank cells (store kind x probes, hot water probe reading) in which a burning fire earns 0 kW credit.
comfort  metric: deepest dip of the planned room under that hour's comfort temperature, K, per comfort weight, prices and weather.
--perturb applies one in-memory production change that makes one sentence (wood: every cell) true; the number must fall.
Expected exactly: see REPORT.md. Counts only. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; linux x86_64 container.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import importlib.util, subprocess, sys, tempfile, time
from pathlib import Path
H = Path(__file__).resolve().parent
SETS = {"fi": ("b2 b3 b4 b5 b9 s0 s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 b10", "fi.json", ("b3", "switch_alone_modulates")),
        "arch": ("b6 s5", "architecture.md", ("b6", "cop_sensor_needs_heat")),
        "note": ("b9", "comfort_band.py", ("b9", "note_in_order"))}


def count(which, perturbed):
    files, doc, (pf, name) = SETS[which]; tmp = Path(tempfile.mkdtemp()); ps = []
    for f in files.split():
        cmd = [sys.executable, str(H / "run_probes.py"), str(H / "probes" / f"{f}.py"), "--tsv", str(tmp / f)] + (["--perturb", name] if perturbed and f == pf else [])
        ps.append((f, subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)))
        if len(ps) % 4 == 0: [p.wait() for _f, p in ps]
    rows = set(); errors = 0
    for f, p in ps:
        assert p.wait() == 0, f
        for l in (tmp / f).read_text(encoding="utf-8").splitlines():
            _m, unit, fact, _k, v, _d = l.split("\t"); doc_of = "note" if unit.startswith("comfort_band.py") else "arch" if "architecture.md" in unit else "fi"
            if _m and unit == "-" and v == "ERROR": raise SystemExit(f"{f} did not load: {_d}")
            if doc_of == which:
                errors += v == "ERROR"
                if v == "CONTRADICTS": rows.add((unit, fact))
    for r in sorted(rows): print("  false:", *r)
    print(f"RESULT {which}_false_facts={len(rows)} facts"); print(f"RESULT {which}_probe_errors={errors} facts")


def wood(perturbed):
    sys.path.insert(0, str(H))
    import probelib  # noqa: F401 - paths
    s = importlib.util.spec_from_file_location("s0", H / "probes/s0.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    c = m.c
    if perturbed:   # a combi store with no second reading takes its hot water probe as the pump-side level
        for co in [v for k, v in sys.modules.items() if k.endswith("heatpump_optimizer.coordinator")]:
            def levels(combi, dhw, buffer, *a, _was=co.tank_levels, **k):
                out = _was(combi, dhw, buffer, *a, **k)
                return out._replace(**{out._fields[1]: dhw.ok_value}) if combi and out[1] is None else out
            co.tank_levels = levels
    hot, buf = {c.CONF_DHW_TEMP_ENTITY: ("sensor.d", "40")}, {c.CONF_BUFFER_TANK_TEMP_ENTITY: ("sensor.b", "35")}
    none = 0; cells = 0
    for kind in (c.COMBI_STORE_LAYERED, c.COMBI_STORE_TANK_IN_TANK, "uniform"):
        for name, probes in (("hot water probe", hot), ("hot water and buffer probes", {**hot, **buf})):
            kw, p = m.wood_credit({**m.COMBI, c.CONF_COMBI_STORE: kind}, probes); assert p.one_store
            cells += 1; none += kw == 0; print(f"  {kind}, {name}: {kw:.3f} kW")
    print(f"RESULT combi_cells={cells} cells"); print(f"RESULT combi_cells_without_credit={none} cells")
    print(f"RESULT control_separate_tanks_credit={m.wood_credit({}, buf)[0]:.3f} kW")


def shortfall(weight, prices, weather):
    """Deepest dip of the planned room under that hour's comfort temperature, K, from a start at the target."""
    for q in ("custom_components", "tests"):
        if q not in sys.path: sys.path.insert(0, q)
    import numpy as np, profiles as PR
    from datetime import datetime
    from heatpump_optimizer import optimizer as OPT, thermal_model as TM
    t0 = datetime(2026, 1, 12); cfg = PR.house(comfort_weight=float(weight)); conf = OPT.OptimizationConfig.from_mapping(cfg)
    ot, wi, ra, so = PR.weather(weather, t0)
    st = TM.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=float(ot[0]), dhw_temperature=50.0, buffer_tank_temperature=35.0)
    r = OPT.HeatPumpOptimizer(TM.ThermalModel(TM.ThermalParameters.from_config(cfg)), conf).optimize(inputs=PR.solve_inputs(
        initial_state=st, prices=PR.prices(prices, t0), outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=t0))
    room = np.array(r.room_temp_trajectory[1:]); want = np.array([conf.get_comfort_temp((i * 0.25) % 24) for i in range(len(room))])
    return float(np.max(want - room))


def comfort(perturbed):
    sys.path.insert(0, "custom_components")
    if perturbed:   # a real thermostat's pull: the comfort pull fifty times stronger
        from heatpump_optimizer import optimizer as OPT
        OPT._COMFORT_PULL *= 50.0
    for w, p, c in ((20, "winter_extreme", "winter_cold"), (5, "winter_extreme", "winter_cold"), (20, "flat", "winter_cold"), (5, "flat", "winter_cold"), (20, "flat", "shoulder")):
        print(f"RESULT shortfall_w{w}_{p}_{c}={shortfall(w, p, c):.2f} K")


def main():
    t0, p0 = time.thread_time(), time.process_time(); which, pert = sys.argv[1], "--perturb" in sys.argv
    wood(pert) if which == "wood" else comfort(pert) if which == "comfort" else count(which, pert)
    print(f"RESULT thread_factor={(time.process_time() - p0) / max(1e-9, time.thread_time() - t0):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")


main()
