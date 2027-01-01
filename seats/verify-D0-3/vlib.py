"""Shared by this verifier's harnesses: cell builder, own closed loop. Run from the tree under test's root,
PYTHONPATH=tests/hastub."""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys, time
for _p in ("tests/hastub", "tests", "custom_components"):
    sys.path.insert(0, os.path.abspath(_p))
from datetime import datetime, timedelta
import numpy as np
from profiles import DT, house, prices, weather, solve_inputs
from heatpump_optimizer import optimizer as om
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
START = datetime(2026, 1, 15)
PLANT = {"plain": {}, "valve-storage": dict(mixing_valve_mode="smart_write", mixing_valve_write_entity="number.valve",
         buffer_tank_volume=500.0, mixing_valve_target=21.0),
         "manual-valve-buffer": dict(mixing_valve_mode="manual", buffer_tank_volume=500.0, mixing_valve_target=21.0)}

class Cell:
    def __init__(s, price, wx, plant="plain", dhw=False, horizon=24, days=2, price_fn=None):
        cfg = house(two_zone=False, dhw=dhw, **PLANT[plant]); s.cfg = cfg
        p = ThermalParameters.from_config(cfg); p.dhw_enabled = dhw
        s.model = ThermalModel(p); s.dhw = dhw
        s.opt = om.HeatPumpOptimizer(s.model, om.OptimizationConfig(horizon_hours=horizon, time_step_minutes=15,
            target_temp=cfg["target_temperature"], min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
        s.H = int(horizon / DT); s.T = int(days * 24 / DT); span = s.T + s.H + 200
        tile = lambda a: np.tile(np.asarray(a, float), int(np.ceil(span / len(a))))[:span]
        pr = np.asarray(prices(price, START), float)
        s.price = tile(pr if price_fn is None else price_fn(pr))
        s.out, s.wind, s.rain, s.sun = (tile(a) for a in weather(wx, START))
        t = cfg["target_temperature"]
        s.s0 = ThermalState(room_temperature=t, slab_temperature=t + 1, outdoor_temperature=float(s.out[0]),
            upper_floor_temperature=t, lower_floor_temperature=t, dhw_temperature=52.0,
            dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
    def inputs(s, state, k):
        q = slice(k, k + s.H)
        return solve_inputs(initial_state=state, prices=s.price[q], outdoor_temps=s.out[q], wind_speeds=s.wind[q],
            precipitation=s.rain[q], solar_radiation=s.sun[q], start_time=START + timedelta(hours=k * DT))
    def wx(s, a, b):
        return WeatherSeries(outdoor_temps=s.out[a:b], wind_speeds=s.wind[a:b], precipitation=s.rain[a:b], solar_radiation=s.sun[a:b])
    def step(s, st, sp, dp, k):
        if s.dhw:
            r = s.model.simulate_trajectory_with_dhw(initial_state=st, space_power_schedule=np.array([sp]),
                dhw_power_schedule=np.array([dp]), weather=s.wx(k, k + 1), step_hours=np.array([(k * DT) % 24.0]), dt_hours=DT)
            tank, buf = float(r[4][-1]), st.buffer_tank_temperature
            try: buf = float(s._buf(r, st))
            except Exception: pass
        else:
            r = s.model.simulate_trajectory(st, np.array([sp]), s.wx(k, k + 1), dt_hours=DT)
            tank, buf = st.dhw_temperature, float(r[4][-1])
        leg = 0.0 if tank >= s.model.params.dhw_legionella_temp - 1 else (st.dhw_hours_since_legionella or 0) + DT
        return ThermalState(room_temperature=float(r[0][-1]), slab_temperature=float(r[1][-1]), outdoor_temperature=float(s.out[k]),
            upper_floor_temperature=float(r[2][-1]), lower_floor_temperature=float(r[3][-1]), dhw_temperature=tank,
            buffer_tank_temperature=buf, dhw_hours_since_legionella=leg)
    def _buf(s, r, st): return r[5][-1]
    def loop(s, replan_h=0.5, state=None, k0=0, steps=None):
        """(space, dhw, states) executed."""
        st, every, plan = state or s.s0, max(1, int(round(replan_h / DT))), None
        sp, dp, states = [], [], [st]
        for i in range(steps or s.T):
            if i % every == 0: plan = s.opt.optimize(inputs=s.inputs(st, k0 + i))
            o = i % every
            sp.append(float(plan.power_schedule[o])); dp.append(float(plan.dhw_power_schedule[o]) if s.dhw and plan.dhw_power_schedule is not None and len(plan.dhw_power_schedule) else 0.0)
            st = s.step(st, sp[-1], dp[-1], k0 + i); states.append(st)
        return np.array(sp), np.array(dp), states
    def bill(s, p, k0=0): return float(np.sum(p * s.price[k0:k0 + len(p)]) * DT)

class Meter:
    def __init__(s): s.p, s.t = time.process_time(), time.thread_time()
    def report(s, tf=None):
        print(f"RESULT thread_factor={tf if tf else (time.process_time()-s.p)/max(1e-9,time.thread_time()-s.t):.4f} ratio")
        print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
        sw=[l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin')]
        print(f"RESULT swapins={sw[0] if sw else 0} count")
