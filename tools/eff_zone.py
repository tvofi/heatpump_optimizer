"""Effect harness for zone_learning: does the coordinator recover a 3-group house's loss ratios?

Command (from the tree to measure):
    cd <tree> && PYTHONPATH=tests/hastub python3 <this file>
Env: CYCLES (default 672, 30 min each), ROWS (comma list), DIAG=1 (hold reasons).

Production, driven every cycle: HeatPumpOptimizerCoordinator._update_current_state
(reads, room record, zone_learning.observe, _async_learn_interval: carry,
_async_learn_splits, _async_learn_house_heat_loss) and
room_record.async_note_and_refresh with group_identifiability_report.
Instrumented/replaced: the clock (frozen, stepped), entity states (FakeHass),
_current_action (the elapsed interval's true mean draw, so no solver runs),
coordinator._await_off_loop (run inline, no worker process), and the report is
refreshed every 12th cycle instead of every changed ring.
Truth: ThermalModel.simulate_step in 10-min steps at the true ratios, level
1.15 x configured, heat only to groups whose thermostat calls (its own split,
not zone_learning.replay_params).

Metrics (mean over 3 noise seeds, 0.05 K sensor noise; SPREAD is max-min):
  ratio_err   mean |learned - true| ratio over groups 2 and 3 (group 1 is the reference)
  level_err   |learned house UA - true house UA| / true
  pred_rmse_k RMSE of group air temperatures 6 h ahead over 4 held-out days, the model
              with the learned parameters against truth, noise-free, restarted every 6 h
  samples     learner sample counts: house level, group 2, group 3
  unlearned_* the same figures for the configured model (nothing learned)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import asyncio, logging, math, sys
from collections import Counter
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from multiprocessing import get_context

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as ha_dt  # noqa: E402
from heatpump_optimizer import coordinator as cm, room_record, rooms, zone_learning, zone_groups  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState  # noqa: E402

CYCLES = int(os.environ.get("CYCLES", "672"))
EVAL = 192  # held-out cycles
T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
LEVEL = 1.15
TRUE = (1.0, 1.4, 0.7)
NOISE = 0.05
ROWS = {
    "base": {}, "one_never_calls_part": {"away": True}, "throttling_valve": {"valve": True},
    "sensor_g2_half": {"drop": True}, "power_meter_half": {"nopower": True},
    "two_call_together": {"together": True}, "null_all_1": {"true": (1.0, 1.0, 1.0)},
}


async def _inline(_hass, fn, *args):
    return fn(*args)


cm._await_off_loop = _inline


def outdoor(i):
    d = i / 48.0
    return -4.0 + 4.0 * math.sin(2 * math.pi * (d - 0.375)) + 6.0 * math.sin(2 * math.pi * d / 6.3) + 2.0 * math.sin(2 * math.pi * d / 2.1)


def setpoint(row, g, hour, day):
    start, stop = ((5, 11), (11, 17), (16, 23))[g]
    if row.get("away") and g == 2 and (day % 4) >= 2:
        return 14.0
    return 22.0 if start <= hour < stop else 20.0


def coordinator(row):
    groups = tuple(zone_groups.ZoneGroupSpec(
        f"g{i}", f"Group {i}", rooms=(f"climate.r{i}",), sensor_entity=f"sensor.g{i}",
        adjacency=((f"g{i + 1}", 0.03),) if i < 2 else ()) for i in range(3))
    data = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.g0",
            "outdoor_temp_entity": "sensor.outdoor", "heat_loss_coefficient": 0.2,
            "heat_pump_power_entity": "sensor.power", "room_temperature_entities": [f"climate.r{i}" for i in range(3)],
            "zone_groups": zone_groups.serialize_zone_groups(groups)}
    if row.get("valve"):
        data |= {"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_tank_temp_entity": "sensor.buffer"}
    return cm.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=data, entry_id="eff_zone"))


def step(model_params, state, power, out, calls, valve, dt, hour):
    """One plant step: heat only to the calling groups; none calling closes the emitters."""
    p = model_params
    shares = [g.emitter_share * c for g, c in zip(p.zone_groups, calls)]
    if sum(shares) > 0:
        opened = sum(shares) / sum(g.emitter_share for g in p.zone_groups)
        p = replace(p, zone_groups=tuple(replace(g, emitter_share=s) for g, s in zip(p.zone_groups, shares)),
                    emitter_design_delta_t=p.emitter_design_delta_t / (opened if valve else 1.0))
    elif valve:
        p = replace(p, emitter_design_delta_t=1e9)
    return ThermalModel(p).simulate_step(state, power, out, dt_hours=dt, hour_of_day=hour, solar_radiation=0.0)


async def drive(name, seed):
    row, truth_ratios = ROWS[name], ROWS[name].get("true", TRUE)
    rng = np.random.default_rng(seed)
    coord = coordinator(row)
    valve = bool(row.get("valve"))
    start_params = None
    state = ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                         slab_temperature=25.0, buffer_tank_temperature=40.0, outdoor_temperature=outdoor(0),
                         zone_temperatures=(21.0, 21.0, 21.0))
    calls = [False, False, False]
    drawn, held, records, truth = 0.0, Counter(), [], None
    for i in range(CYCLES + EVAL):
        now = T0 + timedelta(minutes=30 * i)
        ha_dt.freeze(now)
        out = outdoor(i)
        if i < CYCLES:
            def put(entity, value, unit="°C", **attrs):
                coord.hass.states.set(entity, FakeState(value, unit=unit, last_updated=now, attributes=attrs or None))
            air = state.zone_temperatures
            for g in range(3):
                reading = air[g] + NOISE * rng.standard_normal()
                dropped = row.get("drop") and g == 1 and (i // 12) % 2
                put(f"sensor.g{g}", "unavailable" if dropped else f"{reading:.3f}")
                coord.hass.states.set(f"climate.r{g}", FakeState("heat", last_updated=now, attributes={
                    "current_temperature": round(float(reading), 3), "temperature": 21.0,
                    "hvac_action": "heating" if calls[g] else "idle"}))
            put("sensor.outdoor", f"{out:.3f}")
            put("sensor.buffer", f"{state.buffer_tank_temperature:.3f}")
            gone = row.get("nopower") and (i // 12) % 2
            put("sensor.power", "unavailable" if gone else f"{drawn:.4f}", unit="kW")
        # Thermostats and pump for the coming interval, the plant in 10-minute steps.
        used, sub = 0.0, []
        interval_calls = None
        for k in range(3):
            when = now + timedelta(minutes=10 * k)
            hour, day = when.hour + when.minute / 60.0, (when - T0).days
            if k == 0:
                for g in range(3):
                    sp = setpoint(row, g, hour, day)
                    t = state.zone_temperatures[g]
                    calls[g] = True if t < sp - 0.2 else False if t > sp + 0.2 else calls[g]
                if row.get("together"):
                    calls[2] = calls[1]
                interval_calls = tuple(calls)
            power = min(4.0, max(1.2, 0.11 * (20.0 - out))) * (0.4 + 0.2 * sum(calls)) if any(calls) else 0.0
            sub.append((tuple(calls), power, out, hour))
            used += power / 3.0
        if i < CYCLES:
            # What the cycle reads: calling as of now, the draw of the interval just ended.
            for g in range(3):
                coord.hass.states.get(f"climate.r{g}").attributes["hvac_action"] = "heating" if interval_calls[g] else "idle"
            coord.adopt_action({"power": drawn})
            await coord._update_current_state()
            await room_record.async_note_cycle(coord, now, rooms.readings_of(coord), room_record.House(
                out, None, coord._measured_power, drawn > 0.0))
            if i % 12 == 0:
                async def report(history):
                    return zone_learning.group_identifiability_report(history, coord._thermal_params.zone_groups)
                await room_record.async_refresh_report(coord, report)
            held.update(zone_learning.watch_of(coord, coord._thermal_params).held.values())
            if start_params is None:
                start_params = coord._thermal_params
                truth = replace(start_params, zone_loss_ratios=truth_ratios, house_heat_loss_scale=LEVEL)
        else:
            records.append((state, sub))
        for c, power, o, hour in sub:
            state = step(truth, state, power, o, c, valve, 1.0 / 6.0, hour)
        drawn = used

    def rmse(params):
        errors = []
        for i0 in range(0, EVAL - 11, 12):
            model_state = records[i0][0]
            for j in range(i0, i0 + 12):
                for c, power, o, hour in records[j][1]:
                    model_state = step(params, model_state, power, o, c, valve, 1.0 / 6.0, hour)
                seen = records[j + 1][0] if j + 1 < len(records) else None
                if seen is not None:
                    errors += [a - b for a, b in zip(model_state.zone_temperatures, seen.zone_temperatures)]
        return float(np.sqrt(np.mean(np.square(errors))))

    learned = coord._thermal_params
    true_ua = LEVEL * sum(truth.zone_heat_losses)
    ratios = learned.zone_loss_ratios

    def figures(p, r):
        return (float(np.mean([abs(a - b) for a, b in zip(r[1:], truth_ratios[1:])])),
                abs(p.house_heat_loss_scale * sum(p.zone_heat_losses) / true_ua - 1.0), rmse(p))

    samples = (coord._house_heat_loss_samples, coord._splits["g1"].samples, coord._splits["g2"].samples)
    ha_dt.freeze(None)
    return (figures(learned, ratios), figures(start_params, (1.0, 1.0, 1.0)), samples, ratios,
            learned.house_heat_loss_scale, held)


def one(job):
    return asyncio.run(drive(*job))


def main():
    names = [n for n in os.environ.get("ROWS", ",".join(ROWS)).split(",") if n]
    jobs = [(n, s) for n in names for s in (1, 2, 3)]
    with get_context("fork").Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        results = pool.map(one, jobs, chunksize=1)
    for k, name in enumerate(names):
        runs = results[3 * k:3 * k + 3]
        v = np.array([r[0] for r in runs])
        mean, spread = v.mean(axis=0), np.ptp(v, axis=0)
        base = runs[0][1]
        samples = "/".join(str(int(round(float(np.mean([r[2][i] for r in runs]))))) for i in range(3))
        print(f"RESULT {name} ratio_err={mean[0]:.3f} level_err={mean[1]:.3f} pred_rmse_k={mean[2]:.3f} samples={samples}")
        print(f"  SPREAD {name} ratio_err={spread[0]:.3f} level_err={spread[1]:.3f} pred_rmse_k={spread[2]:.3f} "
              f"ratios_seed1={tuple(round(x, 2) for x in runs[0][3])} scale_seed1={runs[0][4]:.3f} "
              f"unlearned_ratio_err={base[0]:.3f} unlearned_level_err={base[1]:.3f} unlearned_pred_rmse_k={base[2]:.3f}")
        if os.environ.get("DIAG"):
            print("  DIAG", name, dict(runs[0][5]))


if __name__ == "__main__":
    main()
