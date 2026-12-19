"""pc_switch_back -- D2 M1 switch-back-slab, per (layout, combi_tank) cell.

Metric: over a 30-minute interval in which the pump ran hot water for the
first m minutes and switched back to space heating for the rest, the unsensed
slab the coordinator propagates (coordinator._propagated_slab, the live path:
heat_energy meter split -> draw_range.space_draw_kw -> _replay_step ->
ThermalModel.simulate_step) minus the slab a replay of the SAME opening state
reaches with the interval's space heat only (power = draw x (30-m)/30; the
point heat reading only where the interval was space alone), in K:
    leak_K = slab_propagated - slab_space_only ;  identity: leak_K == 0 (tol 1e-9 K)
and leak_frac = leak_K / (slab_all_heat - slab_space_only) (1.0 = every DHW
kWh booked into the slab).

Arms per cell (sweep): A observed mode dwell DHW->SPACE; B unobserved, plan
split (space, dhw) both > 0; C unobserved, plan space-only, tank probe rose
2 K (an unplanned charge, detected); D unobserved, plan space-only, the tank
probe rising by the physical rise of the cell's own hot-water store
(DhwStore.capacity_kwh_per_c: a separate tank, or the combi buffer store
with its potable water) under the run's heat E = q_th x m/60 -- the arm the
store size reaches. Sweeps m in {5, 10, 20, 30} min and pump draw {1, 2, 3} kW.
Null control: the same interval with no hot-water run (dwell all space /
tank flat): slab_propagated must equal the replay at the full draw (bitwise).
--perturb sets heat_energy.UNPLANNED_CHARGE_RISE_K to 0.25 K (config-level
constant, in memory): arm D's leak must fall where the rise lies in (0.25, 1].

Command (repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/pc_switch_back.py [--perturb]
Expected: arms A, B, C and the null: leak 0 in every cell. Arm D (measured
at baseline): leak_D_pos 0.0866 K (10/64 points) on no_valve, 0.0566 /
0.0363 / 0.0314 K on valve_upper_direct_slab x external_station /
internal_coil / tank_in_tank, 0 elsewhere; under --perturb all 0.
Interval lengths L in {30, 90} min, run m in {L/6, L/3, 2L/3, L}, draw
{1, 3} kW, with and without a heat meter (2.5 x draw kW), buffer 150/750/1500 L
(valved) or DHW tank 200/500 L (no_valve).
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: audit sandbox (linux).
"""
import os
for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
import asyncio
import sys
import time
from dataclasses import replace
from datetime import datetime, timedelta

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402,F401

from harness import UTC  # noqa: E402
from plants import _t2_coord  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from heatpump_optimizer import heat_energy as he  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState  # noqa: E402

PERTURB = "--perturb" in sys.argv
_t0p, _t0t = time.process_time(), time.thread_time()
TOL = 1e-9
T1 = datetime(2026, 2, 1, 3, 0, 0, tzinfo=UTC)
if PERTURB:
    he.UNPLANNED_CHARGE_RISE_K = 0.25

BASE = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "heat_pump_power_entity": "sensor.power", "dhw_enabled": True, "dhw_tank_volume": 200.0,
        "dhw_temp_entity": "sensor.dhw", "two_zone_mode": "always",
        "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
        "lower_floor_temp_entity": "sensor.lower"}
VALVE = {"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0}
LAYOUT = {
    "no_valve": {},
    "single_tank_valve": dict(VALVE),
    "slab_shunt": dict(VALVE, topology_layout="slab_shunt"),
    "two_tank_4way": dict(VALVE, wood_tank_top_entity="sensor.wood_top", wood_tank_volume=500.0),
    "valve_upper_direct_slab": dict(VALVE, topology_layout="valve_upper_direct_slab"),
}


def combi_cfg(kind):
    pre = const.COMBI_TANK_PRESETS[kind]
    return {"dhw_combi_tank_enabled": True, "dhw_combi_tank_type": kind,
            "combi_dhw_effectiveness": pre.effectiveness, "combi_potable_volume_l": pre.potable_volume_l}


def at(call):
    dt_util.freeze(T1)
    try:
        return call()
    finally:
        dt_util.freeze(None)


def prior_state(wood):
    return ThermalState(room_temperature=20.8, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                        slab_temperature=24.0, outdoor_temperature=0.0, dhw_temperature=50.0,
                        buffer_tank_temperature=45.0, wood_tank_temperature=50.0 if wood else None)


def run(cfg, *, arm, m, draw, rise=None, L=30, heat=None):
    """(slab_propagated, slab_space_only, slab_all_heat, resolved); interval L min, run m min."""
    T0 = T1 - timedelta(minutes=L)
    if heat is not None:
        cfg = dict(cfg, heat_pump_thermal_power_entity="sensor.heat", heat_meter_sees_dhw=True)
    c = _t2_coord(**cfg)
    p = c._thermal_model.params
    meter = he.meter_of(c)
    space_frac = (L - m) / L
    if arm == "A":  # observed: DHW for m minutes, then space
        c._current_action = {"power": draw, "dhw_power": draw}
        meter.dwell.observe(T0, he.DHW if m > 0 else he.SPACE, T0)
        if 0 < m < L:
            meter.dwell.observe(T0 + timedelta(minutes=m), he.SPACE, T0 + timedelta(minutes=m))
        meter.cycle = (T0, T1)
        meter.tank_c = (50.0, 50.0)
    elif arm == "B":  # unobserved, plan mixed in the run's proportion
        c._current_action = {"power": draw * space_frac, "dhw_power": draw * (1 - space_frac)} if m > 0 \
            else {"power": draw, "dhw_power": 0.0}
        meter.tank_c = (50.0, 50.0)
    else:  # C, D: unobserved, plan space-only
        c._current_action = {"power": draw, "dhw_power": 0.0}
        meter.tank_c = (50.0, 50.0 + (rise if rise is not None else 0.0))
    c._measured_power = draw
    if heat is not None:
        c._flow_bias.observe_temps(45.0, heat_output_kw=heat)
    prior = prior_state(p.two_tank_modelled)
    cm._ctx_of(c).publish(c, prior)
    got = at(lambda: asyncio.run(cm._propagated_slab(c, prior, T0)))
    if arm == "A" and heat is not None and 0 < m < L:
        pass

    def replay(power, q):
        return float(cm._replay_step(c._thermal_model, prior, power, prior.outdoor_temperature,
                                     c._current_weather(), L / 60.0, T0.hour + T0.minute / 60.0,
                                     q, c._flow_bias.house_heat_kw).slab_temperature)
    resolved = f"{p.topology_layout}{'+combi' if p.combi_tank_active else ''} buf={p.buffer_tank_volume:g}L dhwC={p.dhw_store.capacity_kwh_per_c:.3f}"
    if heat is None or arm in ("A", "B"):
        # A/B: a mixed interval's point heat reading is refused by design
        # (heat_energy.space_heat_kw); the space-only reference is the space
        # draw share with the model's COP.
        return got, replay(draw * space_frac, None), replay(draw, None if heat is None else heat), resolved
    # metered C/D: space-only reference is the meter's reading on the space share
    return got, replay(draw * space_frac, heat * space_frac), replay(draw, heat), resolved


def store_rise(cfg, m, draw):
    c = _t2_coord(**cfg)
    p = c._thermal_model.params
    model = c._thermal_model
    q_th = float(model.compute_cop_dhw(0.0, 50.0)) * draw
    store = p.dhw_store
    return q_th * m / 60.0 / store.capacity_kwh_per_c, store


cells = []
for layout, lc in LAYOUT.items():
    for kind in ("external_station", "internal_coil", "tank_in_tank"):
        cells.append((layout, kind, dict(BASE, **lc, **combi_cfg(kind))))

summary = {}
VOLS = {"no_valve": [{"dhw_tank_volume": 200.0}, {"dhw_tank_volume": 500.0}]}
for layout, kind, cfg in cells:
    key = f"{layout}|{kind}"
    worst = {"A": 0.0, "B": 0.0, "C": 0.0, "null": 0.0}
    pos_d = neg_d = 0.0
    frac_d = 0.0
    sens = 0.0
    d_pos = d_neg = d_total = 0
    resolved = set()
    examples = []
    vols = VOLS.get(layout, [{"buffer_tank_volume": 150.0}, {"buffer_tank_volume": 750.0},
                             {"buffer_tank_volume": 1500.0}])
    for vo in vols:
        cv = dict(cfg, **vo)
        for L in (30, 90):
            for draw in (1.0, 3.0):
                for heat in (None, 2.5 * draw):
                    for arm in ("A", "B", "C"):
                        got, sp, allh, r = run(cv, arm=arm, m=0, draw=draw, rise=0.0, L=L, heat=heat)
                        resolved.add(r)
                        worst["null"] = max(worst["null"], abs(got - allh))
                    for m in sorted({L // 6, L // 3, 2 * L // 3, L}):
                        for arm in ("A", "B"):
                            got, sp, allh, r = run(cv, arm=arm, m=m, draw=draw, rise=2.0, L=L, heat=heat)
                            worst[arm] = max(worst[arm], abs(got - sp))
                            if heat is not None:
                                continue
                            sens = max(sens, abs(allh - sp))
                        # C: a detected unplanned charge books no space share (documented refusal)
                        got, sp, allh, r = run(cv, arm="C", m=m, draw=draw, rise=2.0, L=L, heat=heat)
                        zero = run(cv, arm="A", m=L, draw=draw, L=L, heat=heat)[0]
                        worst["C"] = max(worst["C"], abs(got - zero))
                        rise, store = store_rise(cv, m, draw)
                        got, sp, allh, r = run(cv, arm="D", m=m, draw=draw, rise=rise, L=L, heat=heat)
                        leak = got - sp
                        d_total += 1
                        if leak > TOL:
                            d_pos += 1
                            pos_d = max(pos_d, leak)
                            fr = leak / (allh - sp) if allh != sp else float("nan")
                            frac_d = max(frac_d, fr)
                            if len(examples) < 4:
                                examples.append(f"L={L} m={m} draw={draw} heat={heat} rise={rise:.3f}K storeC={store.capacity_kwh_per_c:.3f} combi={store.combi} leak=+{leak:.4f}K frac={fr:.3f}")
                        elif leak < -TOL:
                            d_neg += 1
                            neg_d = min(neg_d, leak)
    tag = key.replace("|", "_")
    print(f"# {key}: resolved={sorted(resolved)}")
    for e in examples:
        print(f"#   D-leak {e}")
    for arm in ("A", "B", "C", "null"):
        print(f"RESULT leak_{arm}_{tag}={worst[arm]:.3e} K")
    print(f"RESULT sensitivity_{tag}={sens:.4f} K (max |slab_all_heat - slab_space_only|)")
    print(f"RESULT leak_D_pos_{tag}={pos_d:.4f} K points={d_pos}/{d_total} max_frac={frac_d:.3f}; "
          f"space_dropped_on_detect={neg_d:.4f} K points={d_neg}")
    summary[key] = (worst, d_pos, d_total)

pc, tc = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={pc / max(tc, 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
except Exception:  # noqa: BLE001
    sw = "na"
print(f"RESULT swapins={sw}")
