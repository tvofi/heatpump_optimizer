"""worker.py <mode> <shard> <shards>, cwd = a tree. One JSON line per (case, arm).

Arms set optimizer.DESCENT_HINGE_KW (the name each tree imports):
  soft  the shipped width        none  None: hard hinge AND the plan's own top-k rule (the check's "hard" arm)
  tiny  1e-9 kW: hard hinge in effect, the descent's top-k kept        wide  ten times the shipped width
Modes: sweep (every sweep_combinations scenario), jitter (the red scenario, 1 + 20 price + 20 start variants),
houses (40 random houses under a capacity tariff), more (120 further ones), bindjit, scale (20 whole-curve price factors).
"""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import stress as S
import numpy as np
O = S.optimizer_module
NAME = "DESCENT_HINGE_KW" if hasattr(O, "DESCENT_HINGE_KW") else "_DESCENT_HINGE_KW"
SHIPPED = getattr(O, NAME)
ARMS = {"soft": SHIPPED, "none": None, "tiny": 1e-9, "wide": 10 * SHIPPED}
mode, shard, shards = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
combos = [dict(c) for c in S.sweep_combinations()]
RED = next(c for c in combos if c["label"] == "shoulder/tariff+pv+cycle")
prices0, Opt0 = S.prices, S.HeatPumpOptimizer
START = dict(room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
             dhw_temperature=50.0, buffer_tank_temperature=40.0)
cases = []  # label, spec, price factor or None, tariff overrides
if mode == "sweep":
    for c in combos:
        cases.append((c.pop("label"), c, None, {}))
elif mode == "jitter":
    red = {k: v for k, v in RED.items() if k != "label"}
    cases.append(("base", red, None, {}))
    for i in range(20):
        cases.append((f"price{i}", red, 1 + np.random.default_rng(100 + i).uniform(-1e-3, 1e-3, 96), {}))
    for i in range(20):
        r = np.random.default_rng(200 + i)
        cases.append((f"start{i}", dict(red, state={k: v + float(r.uniform(-.01, .01)) for k, v in START.items()}), None, {}))
elif mode == "bindjit":  # the sweep's distinct scenarios where the hinge binds, 10 price + 10 start variants each
    for lab in ("shoulder/tariff+cycle", "winter/tariff+cycle"):
        spec = {k: v for k, v in next(c for c in combos if c["label"] == lab).items() if k != "label"}
        for i in range(10):
            cases.append((f"{lab}#price{i}", spec, 1 + np.random.default_rng(100 + i).uniform(-1e-3, 1e-3, 96), {}))
            r = np.random.default_rng(200 + i)
            cases.append((f"{lab}#start{i}", dict(spec, state={k: v + float(r.uniform(-.01, .01)) for k, v in START.items()}), None, {}))
elif mode == "scale":  # the red scenario, the whole price curve times one factor: the flat blocks stay tied
    red = {k: v for k, v in RED.items() if k != "label"}
    for i in range(20):
        cases.append((f"scale{i}", red, float(1 + np.random.default_rng(300 + i).uniform(-1e-3, 1e-3)), {}))
else:  # houses: 0-39; more: 40-159
    for i in (range(40, 160) if mode == "more" else range(40)):
        r = np.random.default_rng(1000 + i); u = lambda a, b: float(r.uniform(a, b))
        two = bool(r.random() < .6); room = u(20, 22)
        cfg = dict(heat_pump_max_power=u(4, 9), dhw_tank_volume=u(150, 400), dhw_daily_consumption=u(100, 300),
                   buffer_tank_volume=u(50, 500), window_area=u(8, 30))
        if two:
            cfg.update(upper_floor_thermal_mass=u(2, 6), lower_floor_thermal_mass=u(2, 8), upper_floor_heat_loss=u(.05, .16),
                       lower_floor_heat_loss=u(.05, .16), inter_zone_heat_transfer=u(.2, 1.), radiator_power_fraction=u(.2, .7))
        st = dict(room_temperature=room, upper_floor_temperature=room, lower_floor_temperature=room,
                  slab_temperature=room + u(0, 3), dhw_temperature=u(46, 54), buffer_tank_temperature=u(32, 45))
        spec = dict(season=str(r.choice(["winter", "shoulder"])), two_zone=two, dhw=bool(r.random() < .85), tariff=True,
                    pv=bool(r.random() < .5), cycling=float(r.choice([0., 1.])), config=cfg, state=st)
        if not two:
            spec["building"] = str(r.choice(list(S.BUILDINGS)))
        cases.append((f"house{i}", spec, None, dict(peak_price_per_kw=u(8, 60), peak_threshold_kw=u(2, 5), baseline_load_kw=u(.3, 2.))))
arms = sys.argv[4].split(",") if len(sys.argv) > 4 else list(ARMS)
for label, spec, factor, tariff in cases[shard::shards]:
    S.prices = prices0 if factor is None else (lambda *a, _f=factor: prices0(*a) * _f)
    def make(model, cfg, _t=tariff):
        for k, v in _t.items(): setattr(cfg, k, v)
        return Opt0(model, cfg)
    S.HeatPumpOptimizer = make
    for arm in arms:
        setattr(O, NAME, ARMS[arm]); t = time.process_time()
        try:
            run = S.build_case(**spec)
            row = dict(evals=int(run["solver_evals"]), steps=int(run["solver_simulate_steps"]), obj=float(run["result"].objective_value))
        except Exception as e:
            row = dict(error=repr(e)[:200])
        finally:
            setattr(O, NAME, SHIPPED)
        print(json.dumps(dict(mode=mode, label=label, arm=arm, tariff=bool(spec.get("tariff")), cpu=round(time.process_time() - t, 2), **row)), flush=True)
