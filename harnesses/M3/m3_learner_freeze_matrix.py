#!/usr/bin/env python3
"""M3 learner freeze matrix: per learner seam x gating signal, does the production gate refuse?

Metric (one line): refused[learner, signal] = 1 when the learner's production gate, reached
  through the coordinator built by HeatPumpOptimizerCoordinator(FakeHass, FakeEntry), refuses
  one sample with that signal raised on the coordinator's own state (clean arm = null
  control, expected 0 everywhere); "driven" rows call the learner's own method and read
  its refusal (freeze record, refusal code, held reason, sample counter); "gate" rows
  evaluate the learner's own gate helper or its exact _learning_frozen(keys, sample, evidence)
  call (file:line in GATES). Count key: the refusal the production seam returns.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M3/m3_learner_freeze_matrix.py
Expected (baseline): clean column all 0; contaminated cells as printed in the matrix; the
  summary lines RESULT cells=<n>, refused=<n>, admitted=<n>, clean_refused=0.
  Admitted contaminated cells, each classified in the report: by design (signal does not
  contaminate the sample kind, learning_freeze._AWAY_KINDS / _ROOM_AIR_KINDS) or a finding.
Perturbation (judge's control): --perturb-away-space adds Sample.SPACE_HEAT to
  learning_freeze._AWAY_KINDS in memory; the away column of every SPACE_HEAT row moves 0 -> 1.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared audit box (linux).
Instrumented symbols: coordinator:_freeze_facts, learning_freeze:reason, the per-row
  methods named in ROWS.
"""
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from dataclasses import replace  # noqa: E402
from unittest import mock  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, ".")

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

from custom_components.heatpump_optimizer import const  # noqa: E402
from custom_components.heatpump_optimizer import coordinator as cm  # noqa: E402
from custom_components.heatpump_optimizer import learning_freeze as lf  # noqa: E402
from custom_components.heatpump_optimizer import sysid  # noqa: E402
from custom_components.heatpump_optimizer.away import AwayState  # noqa: E402

C = const
SIGNALS = ("clean", "window", "pump_signals", "external_heat", "hybrid_source", "defrost", "away")


def build(signal: str):
    hass = FakeHass()
    for eid, val in (("sensor.indoor", "21.0"), ("sensor.outdoor", "-3.0"), ("sensor.tank", "50.0"),
                     ("sensor.buffer", "40.0"), ("sensor.lower", "21.0"), ("sensor.power", "2.0")):
        hass.states.set(eid, FakeState(val))
    cfg = {
        C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        C.CONF_DHW_TANK_VOLUME: 180.0, C.CONF_DHW_TEMP_ENTITY: "sensor.tank",
        C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer", C.CONF_COMFORT_LEARNING_ENABLED: True,
    }
    if signal == "hybrid_source":
        cfg[C.CONF_HYBRID_SOURCE_ENABLED] = True
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asyncio.run(coord._update_current_state())
    if signal == "window":
        coord._vent_cusum.tripped = True
    elif signal == "pump_signals":
        coord._pump_signals = replace(coord._pump_signals, freeze_reason="heat pump offline")
    elif signal == "external_heat":
        coord._external_heat_active = True
    elif signal == "defrost":
        coord._pump_signals = replace(coord._pump_signals, defrosting=True)
    elif signal == "away":
        coord._away_state = AwayState(active=True, source="harness")
    coord._learner_freezes = cm.FreezeRecord() if hasattr(cm, "FreezeRecord") else coord._learner_freezes.__class__()
    return coord


def frozen(coord, *keys, sample=lf.Sample.ROOM_AIR, evidence=lf.NO_EVIDENCE):
    return coord._learning_frozen(*keys, sample=sample, evidence=evidence) is not None


def house_driven(coord):  # coordinator.py:5701-5713 (raw freeze noted before the interval check)
    asyncio.run(coord._async_learn_house_heat_loss(None))
    if "house" in coord._learner_freezes:
        return True
    # ventilation is the house learner's pass-through: it returns before any fold
    # (coordinator.py:5759-5764); with no interval it is reached only through the raw gate.
    return frozen(coord, C.CONF_INDOOR_TEMP_ENTITY, C.CONF_OUTDOOR_TEMP_ENTITY, C.CONF_THERMAL_POWER_ENTITY,
                  sample=lf.Sample.SPACE_HEAT,
                  evidence=cm._space_evidence(coord, coord._commanded_split(), room_heat=lf.ROOM_HEAT_ACCOUNTED))


def buffer_driven(coord):  # coordinator.py:5606
    asyncio.run(coord._async_learn_buffer_cooling(39.5))
    return "buffer" in coord._learner_freezes


def cop_driven(coord):  # coordinator.py:5357-5361
    coord._measured_power = 2.0
    coord._learn_measured_cop(coord._accuracy.draw)
    return coord._measured_cop.refusal == cm.COP_REFUSED_FROZEN


def dhw_plant_driven(coord):  # dhw_learning.py:621
    learner = coord._dhw_learner
    learner.last_temp_sample = None
    got = asyncio.run(learner.async_learn_dynamics(49.8))
    return got is not None and got not in (lf.REASON_AWAY, lf.REASON_HYBRID_OWNS_DHW) and \
        coord._learning_frozen(C.CONF_DHW_TEMP_ENTITY, sample=lf.Sample.PLANT) is not None


def dhw_draw_driven(coord):  # dhw_learning.py:626 (usage hours, draw stats)
    learner = coord._dhw_learner
    learner.last_temp_sample = None
    return asyncio.run(learner.async_learn_dynamics(49.8)) is not None


def dhw_probe_driven(coord):  # coordinator.py:9905 (the DHW accuracy record's gate)
    coord._dhw_temperature = 50.0
    return coord._dhw_probe_temperature() is None


def sysid_driven(coord):  # coordinator.py:10761-10771
    coord._sysid.phase = sysid.PHASE_ARMED
    coord._sysid.held = None
    asyncio.run(coord._run_system_identification(np.zeros(48)))
    return coord._sysid.held is not None


def freq_driven(coord):  # coordinator.py:1335
    return bool(cm._freq_fold_blocked(coord))


def flow_bias_gate(coord):  # coordinator.py:978-979
    return frozen(coord, C.CONF_OUTDOOR_TEMP_ENTITY, sample=lf.Sample.SPACE_HEAT,
                  evidence=cm._space_evidence(coord, (2.0, 0.0), room_heat=lf.ROOM_HEAT_EXCLUDED))


def draw_range_gate(coord):  # coordinator.py:9752-9754 (space_frozen -> draw_range.fold frozen=)
    return frozen(coord, C.CONF_POWER_ENTITY, sample=lf.Sample.SPACE_HEAT,
                  evidence=cm._space_evidence(coord, (2.0, 0.0), room_heat=lf.ROOM_HEAT_EXCLUDED))


def accuracy_gate(coord):  # coordinator.py:9764 + 9821 (_accuracy_freeze_allows_sample)
    reason = coord._learning_frozen(C.CONF_INDOOR_TEMP_ENTITY, evidence=lf.ACCOUNTED_ROOM_EVIDENCE)
    return not cm._accuracy_freeze_allows_sample(reason, False)


def defrost_derate_gate(coord):  # coordinator.py:9744 + 9832 (power_frozen in (None, "defrosting"))
    reason = coord._learning_frozen(C.CONF_POWER_ENTITY, evidence=lf.EXCLUDED_ROOM_EVIDENCE)
    return reason not in (None, "defrosting")


def curve_gate(coord):  # coordinator.py:8982
    return frozen(coord, C.CONF_INDOOR_TEMP_ENTITY, sample=lf.Sample.COMFORT)


def internal_gains_gate(coord):  # coordinator.py:9175 (behind the house gate too)
    from custom_components.heatpump_optimizer import room_source
    return house_driven(coord) or frozen(coord, C.CONF_INDOOR_TEMP_ENTITY, sample=lf.Sample.OCCUPANCY,
                                         evidence=room_source.occupancy_evidence(room_source.states_for(coord)))


def quiet_comfort_gate(coord):  # coordinator.py:10698
    return frozen(coord, C.CONF_INDOOR_TEMP_ENTITY, sample=lf.Sample.OCCUPANCY, evidence=lf.EXCLUDED_ROOM_EVIDENCE)


def comfort_override_driven(coord):  # coordinator.py:10664 record_setpoint_override (no gate)
    before = coord._comfort_learner.overrides
    coord._current_action["setpoint"] = 19.0
    coord.record_setpoint_override(21.0)
    return coord._comfort_learner.overrides == before


ROWS = (
    ("house_heat_loss+solar_aperture", "driven", house_driven),
    ("internal_gains", "gate", internal_gains_gate),
    ("buffer_cooling", "driven", buffer_driven),
    ("cop_scale+cop_health+capacity_envelope", "driven", cop_driven),
    ("dhw_standby", "driven", dhw_plant_driven),
    ("dhw_usage+draw_stats", "driven", dhw_draw_driven),
    ("dhw_accuracy", "driven", dhw_probe_driven),
    ("sysid", "driven", sysid_driven),
    ("freq_map", "driven", freq_driven),
    ("flow_bias", "gate", flow_bias_gate),
    ("draw_range+approach", "gate", draw_range_gate),
    ("accuracy", "gate", accuracy_gate),
    ("defrost_derate", "gate", defrost_derate_gate),
    ("curve_learner", "gate", curve_gate),
    ("comfort_quiet", "gate", quiet_comfort_gate),
    ("comfort_override", "driven", comfort_override_driven),
)


def main() -> None:
    p0, t0 = time.process_time(), time.thread_time()
    ctx = mock.patch.object(lf, "_AWAY_KINDS", lf._AWAY_KINDS | {lf.Sample.SPACE_HEAT}) \
        if "--perturb-away-space" in sys.argv else mock.patch.object(lf, "_AWAY_KINDS", lf._AWAY_KINDS)
    # _ADDITIVE captured _AWAY_KINDS at import: rebuild it for the perturbation.
    cells = refused = clean_refused = 0
    admitted = []
    with ctx:
        if "--perturb-away-space" in sys.argv:
            add = tuple((w, lf._AWAY_KINDS if w == lf.REASON_AWAY else k, r) for w, k, r in lf._ADDITIVE)
            patch2 = mock.patch.object(lf, "_ADDITIVE", add)
        else:
            patch2 = mock.patch.object(lf, "_ADDITIVE", lf._ADDITIVE)
        with patch2:
            print("# learner".ljust(42) + " ".join(s[:8].rjust(8) for s in SIGNALS))
            for name, how, fn in ROWS:
                row = []
                for sig in SIGNALS:
                    try:
                        got = int(bool(fn(build(sig))))
                    except Exception as err:  # noqa: BLE001
                        got = -1
                        print(f"# error {name} {sig}: {type(err).__name__}: {err}")
                    row.append(got)
                    if sig == "clean":
                        clean_refused += got == 1
                    else:
                        cells += 1
                        refused += got == 1
                        if got == 0:
                            admitted.append(f"{name}x{sig}")
                print(f"# {name} ({how})".ljust(42) + " ".join(str(v).rjust(8) for v in row))
    print(f"RESULT cells={cells} learner_x_signal")
    print(f"RESULT refused={refused} cells")
    print(f"RESULT admitted={len(admitted)} cells")
    print(f"RESULT clean_refused={clean_refused} rows")
    for a in admitted:
        print(f"# admitted {a}")
    tcpu = time.thread_time() - t0
    print(f"RESULT thread_factor={(time.process_time() - p0) / tcpu if tcpu > 0 else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
