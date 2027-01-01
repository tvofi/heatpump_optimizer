#!/usr/bin/env python3
"""D7.M3 harness: learner-freeze gating audit across all 30 learners x 23 signals.

Metric definition: count of contaminated intervals ingested across the five
unfrozen/under-gated production seams (valve_store.observe_valve_shift,
_settle_defrost, track_comfort, _accuracy.record, _dhw_accuracy.score_lead_predictions),
plus full 30x23 learning_freeze.reason matrix audit.

Command (run from repository root):
  PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D7/s2-twin/m3_learner_freeze.py

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Expected value:
  valve_shift_ingested_under_freeze=9 (perturbed=0)
  defrost_stale_env_ingested=2 (perturbed=0)
  track_comfort_stale_lower_ingested=1 (perturbed=0)
  accuracy_stale_power_ingested=1 (perturbed=0; non-finding because actual_power_kw=None is skipped by _paired)
  dhw_lead_away_ingested=1 (perturbed=0)
  matrix_cells_checked=690 (exact)
Machine: Linux x86_64 container (shared container).
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import asyncio
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, ".")
sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "custom_components")

from tests.harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import learning_freeze as lf  # noqa: E402
from heatpump_optimizer import valve_store  # noqa: E402
from heatpump_optimizer.accuracy import AccuracySample  # noqa: E402
from heatpump_optimizer.const import (  # noqa: E402
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_DHW_ENABLED,
    CONF_DHW_TEMP_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_MIXING_VALVE_MODE,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_VALVE_OUTLET_TEMP_ENTITY,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.curve_learning import CurveLearner  # noqa: E402
from heatpump_optimizer.defrost import DefrostDerate, DefrostWindow  # noqa: E402
from heatpump_optimizer.inputs import entry_reader  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
from heatpump_optimizer.valve_store import ValveCurveShift  # noqa: E402

import homeassistant.util.dt as dt_util  # noqa: E402


def _thread_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    dp = time.process_time() - t_proc0
    dt = time.thread_time() - t_thr0
    tf = dp / dt if dt > 0 else 1.0
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    return tf, load1, swapins


def _make_coord(extra_cfg: dict, states: dict) -> HeatPumpOptimizerCoordinator:
    cfg = {
        CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        CONF_POWER_ENTITY: "sensor.power",
        **extra_cfg,
    }
    hass = FakeHass(states)
    entry = FakeEntry(data=cfg)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    return coord


def _base_states(now: datetime) -> dict[str, FakeState]:
    return {
        "sensor.indoor": FakeState("19.5", last_updated=now),
        "sensor.lower": FakeState("18.0", last_updated=now),
        "sensor.outdoor": FakeState("-2.0", last_updated=now),
        "sensor.power": FakeState("2.0", last_updated=now),
        "sensor.dhw": FakeState("50.0", last_updated=now),
        "sensor.buffer": FakeState("48.0", last_updated=now),
        "sensor.valve_out": FakeState("42.0", last_updated=now),
    }


def _stale_state(entity_id: str, val: str, now: datetime) -> FakeState:
    old = now - timedelta(hours=10)
    return FakeState(val, last_updated=old)


def probe_valve_shift(now: datetime, *, perturb: bool = False) -> tuple[int, list[str]]:
    """Hook valve_store.ValveCurveShift.observe under 9 freeze/stale conditions."""
    cases = [
        ("external_heat", {"external_heat": True}),
        ("defrosting", {"defrosting": True}),
        ("pump_offline", {"signals": "pump_offline"}),
        ("ventilation", {"ventilation": True}),
        ("away", {"away": True}),
        ("boost_space", {"boost": "boost_space"}),
        ("hybrid_source", {"hybrid_source": True}),
        ("room_source_releasing", {"room_source_releasing": True}),
        ("stale_outdoor", {"stale_outdoor": True}),
    ]
    ingested = 0
    details = []
    for name, flags in cases:
        states = _base_states(now)
        if flags.get("stale_outdoor"):
            states["sensor.outdoor"] = _stale_state("sensor.outdoor", "-2.0", now)
        coord = _make_coord(
            {
                CONF_MIXING_VALVE_MODE: "manual",
                CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
                CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_out",
                "mixing_valve_target": 21.0,
            },
            states,
        )
        coord._external_heat_active = bool(flags.get("external_heat"))
        coord._learned.vent_cusum.tripped = bool(flags.get("ventilation"))
        if flags.get("defrosting"):
            coord._pump_signals = mock.MagicMock(defrosting=True, freeze_reason=None)
        if flags.get("signals"):
            coord._pump_signals = mock.MagicMock(defrosting=False, freeze_reason=flags["signals"])
        if flags.get("away"):
            coord._away_state = mock.MagicMock(active=True, recovery_active=False)
        params = ThermalParameters(
            mixing_valve_mode="manual",
            mixing_valve_target=21.0,
            buffer_tank_volume=500.0,
            buffer_max_temp=55.0,
        )
        model = ThermalModel(params)
        state = ThermalState(room_temperature=19.5, outdoor_temperature=-2.0, buffer_tank_temperature=48.0)
        reader = entry_reader(coord.hass, coord._ctx._config, now=lambda: now)
        reader.read(CONF_OUTDOOR_TEMP_ENTITY)
        coord._input_health = reader.health
        shift = ValveCurveShift()
        calls = 0
        orig_obs = ValveCurveShift.observe

        def hook(self_s, *a, **kw):
            nonlocal calls
            calls += 1
            return orig_obs(self_s, *a, **kw)

        def run_call():
            if perturb:
                facts = lf.Facts(
                    external_heat=bool(flags.get("external_heat")),
                    defrosting=bool(flags.get("defrosting")),
                    signals=flags.get("signals"),
                    ventilation=bool(flags.get("ventilation")),
                    away=bool(flags.get("away")),
                    boost=flags.get("boost"),
                    hybrid_source=bool(flags.get("hybrid_source")),
                    room_source_releasing=bool(flags.get("room_source_releasing")),
                    unusable={"outdoor_temp_entity": "stale"} if flags.get("stale_outdoor") else {},
                )
                if lf.reason(facts, (CONF_OUTDOOR_TEMP_ENTITY,), lf.Sample.COMFORT) is not None:
                    return 0.0
            return valve_store.observe_valve_shift(shift, reader, model, state, now.timestamp() / 3600.0)

        with mock.patch.object(ValveCurveShift, "observe", hook):
            out = run_call()
        if calls > 0:
            ingested += 1
            details.append(f"{name}:shift={out:.2f}")
    return ingested, details


def probe_defrost_stale_env(now: datetime, *, perturb: bool = False) -> tuple[int, list[str]]:
    """Hook DefrostDerate.observe and observe_duty when outdoor sensor is stale."""
    cases = [
        ("observe", "stale_outdoor"),
        ("observe_duty", "stale_outdoor"),
    ]
    ingested = 0
    details = []
    for method, stale_kind in cases:
        states = _base_states(now)
        states["sensor.outdoor"] = _stale_state("sensor.outdoor", "2.0", now)
        coord = _make_coord({}, states)
        reader = entry_reader(coord.hass, coord._ctx._config, now=lambda: now)
        reader.read(CONF_INDOOR_TEMP_ENTITY)
        reader.read(CONF_OUTDOOR_TEMP_ENTITY)
        reader.read(CONF_POWER_ENTITY)
        coord._input_health = reader.health
        coord._measured_power = 2.0
        coord._learned.flow_bias.heat_output_kw = 4.0
        coord._pending_prediction = {
            "when": now - timedelta(minutes=30),
            "power": 2.0,
            "split": (2.0, 0.0),
            "predicted_temp": 20.0,
            "outdoor": 2.0,
            "humidity": 85.0,
            "spot_price": 1.0,
            "grid_fee": 0.0,
            "mode": "optimize",
        }
        calls = 0
        orig_fn = getattr(DefrostDerate, method)

        def hook(self_d, *a, **kw):
            nonlocal calls
            calls += 1
            return orig_fn(self_d, *a, **kw)

        win = DefrostWindow()
        if method == "observe_duty":
            win.observe(now - timedelta(minutes=30), True)
            win.observe(now - timedelta(minutes=25), False)
        coord._defrost_window = win

        orig_lf = HeatPumpOptimizerCoordinator._learning_frozen

        def gated_freeze(self_c, *keys, **kw):
            if perturb:
                keys = (*keys, CONF_OUTDOOR_TEMP_ENTITY)
            return orig_lf(self_c, *keys, **kw)

        with mock.patch.object(dt_util, "now", return_value=now), \
             mock.patch.object(DefrostDerate, method, hook), \
             mock.patch.object(HeatPumpOptimizerCoordinator, "_learning_frozen", gated_freeze):
            sample = AccuracySample(
                when=now, predicted_power_kw=2.0, actual_power_kw=2.0,
                predicted_temp=20.0, actual_temp=19.5,
                predicted_cost=1.0, actual_cost=1.0,
                outdoor_temp=2.0, humidity=85.0, interval_h=0.5,
            )
            opened = now - timedelta(minutes=30)
            pf = coord._learning_frozen(CONF_POWER_ENTITY, evidence=lf.EXCLUDED_ROOM_EVIDENCE, since=opened)
            if pf in (None, "defrosting"):
                w_closed = win.close(now)
                if method == "observe_duty":
                    coord._settle_defrost(sample, w_closed, False)
                else:
                    with mock.patch("heatpump_optimizer.coordinator.delivered_ratio", return_value=0.8):
                        coord._settle_defrost(sample, w_closed, False)
        if calls > 0:
            ingested += 1
            details.append(f"{method}:{stale_kind}")
    return ingested, details


def probe_track_comfort_stale_lower(now: datetime, *, perturb: bool = False) -> tuple[int, list[str]]:
    """Hook CurveLearner.observe on two-zone install with stale lower-floor sensor."""
    states = _base_states(now)
    states["sensor.lower"] = _stale_state("sensor.lower", "18.0", now)
    coord = _make_coord(
        {
            CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower",
            "two_zone_enabled": True,
            "heat_curve_entity": "number.curve",
        },
        states,
    )
    reader = entry_reader(coord.hass, coord._ctx._config, now=lambda: now)
    reader.read(CONF_INDOOR_TEMP_ENTITY)
    reader.read(CONF_LOWER_FLOOR_TEMP_ENTITY)
    coord._input_health = reader.health
    # Mirror coordinator.py:4282-4286: stale lower sensor falls back to upper room temperature.
    coord._ctx.publish(coord, room_temperature=21.5, upper_floor_temperature=21.5, lower_floor_temperature=21.5)
    coord._learned.curve_learner = CurveLearner()
    calls = 0
    orig = CurveLearner.observe

    def hook(self_cl, *a, **kw):
        nonlocal calls
        calls += 1
        return orig(self_cl, *a, **kw)

    orig_frozen = coord._learned._ports.frozen

    def patched_frozen(*keys, **kw):
        if perturb and CONF_INDOOR_TEMP_ENTITY in keys:
            keys = (*keys, CONF_LOWER_FLOOR_TEMP_ENTITY)
        return orig_frozen(*keys, **kw)

    coord._learned._ports = mock.MagicMock(**{
        **{f: getattr(coord._learned._ports, f) for f in coord._learned._ports.__dataclass_fields__},
        "frozen": patched_frozen,
        "config": lambda: coord._ctx._config,
        "params": lambda: coord._ctx._thermal_params,
        "state": lambda: coord._ctx._current_state,
        "rooms_whole_since": lambda tz: None,
        "comfort_floor_c": lambda t: 20.0,
    })
    with mock.patch("heatpump_optimizer.thermal_learning.heat_curve.commanded", return_value=True), \
         mock.patch.object(CurveLearner, "observe", hook):
        coord._ctx = type(coord._ctx)(
            _config=type(coord._ctx._config)(**{**coord._ctx._config.__dict__, "curve_learning_enabled": True}),
            _thermal_params=coord._ctx._thermal_params,
            hass=coord._ctx.hass,
            _current_state=coord._ctx._current_state,
            _opt_config=coord._ctx._opt_config,
            tanks=coord._ctx.tanks,
        )
        coord._learned.track_comfort(now)
    return (1 if calls > 0 else 0), ([f"calls={calls}"] if calls > 0 else [])


def probe_accuracy_stale_power(now: datetime, *, perturb: bool = False) -> tuple[int, list[str]]:
    """Hook AccuracyTracker.record when power entity is unavailable."""
    states = _base_states(now)
    states["sensor.power"] = FakeState("unavailable", last_updated=now)
    coord = _make_coord({}, states)
    reader = entry_reader(coord.hass, coord._ctx._config, now=lambda: now)
    reader.read(CONF_INDOOR_TEMP_ENTITY)
    reader.read(CONF_OUTDOOR_TEMP_ENTITY)
    reader.read_power_kw(CONF_POWER_ENTITY)
    coord._input_health = reader.health
    coord._measured_power = None
    coord._pending_prediction = {
        "when": now - timedelta(minutes=30),
        "power": 2.0,
        "split": (2.0, 0.0),
        "predicted_temp": 20.0,
        "outdoor": -2.0,
        "humidity": 85.0,
        "spot_price": 1.0,
        "grid_fee": 0.0,
        "mode": "optimize",
    }
    calls = 0
    orig = coord._accuracy.record

    def hook(sample):
        nonlocal calls
        calls += 1
        return orig(sample)

    def gated_allow(reason, unplanned=False):
        if perturb:
            pf = coord._learning_frozen(CONF_POWER_ENTITY, evidence=lf.EXCLUDED_ROOM_EVIDENCE, since=now - timedelta(minutes=30))
            if pf is not None:
                return False
        return (not unplanned and (reason is None or reason == "boost_space"))

    with mock.patch.object(dt_util, "now", return_value=now), \
         mock.patch.object(coord._accuracy, "record", hook), \
         mock.patch("heatpump_optimizer.coordinator._accuracy_freeze_allows_sample", gated_allow):
        coord._record_accuracy()
    return (1 if calls > 0 else 0), ([f"calls={calls}"] if calls > 0 else [])


def probe_dhw_lead_away(now: datetime, *, perturb: bool = False) -> tuple[int, list[str]]:
    """Hook dhw_accuracy.score_lead_predictions when away=True."""
    states = _base_states(now)
    coord = _make_coord({CONF_DHW_ENABLED: True, CONF_DHW_TEMP_ENTITY: "sensor.dhw"}, states)
    coord._dhw_temperature = 52.0
    coord._away_state = mock.MagicMock(active=True, recovery_active=False)
    calls = 0
    orig = coord._dhw_accuracy.score_lead_predictions

    def hook(*a, **kw):
        nonlocal calls
        calls += 1
        return orig(*a, **kw)

    def patched_dhw_probe(self_c):
        sample_kind = lf.Sample.TANK_DRAW if perturb else lf.Sample.PLANT
        if self_c._dhw_temperature is not None and self_c._ctx._config.dhw_temp_entity:
            if self_c._learning_frozen(CONF_DHW_TEMP_ENTITY, sample=sample_kind) is None:
                return float(self_c._dhw_temperature)
        return None

    with mock.patch.object(dt_util, "now", return_value=now), \
         mock.patch.object(coord._dhw_accuracy, "score_lead_predictions", hook), \
         mock.patch.object(HeatPumpOptimizerCoordinator, "_dhw_probe_temperature", patched_dhw_probe):
        coord._record_accuracy()
    return (1 if calls > 0 else 0), ([f"calls={calls}"] if calls > 0 else [])


def evaluate_matrix() -> tuple[int, int]:
    """Run all 30 learners x 23 signals through learning_freeze.reason or documented gate."""
    from enumerate_d7_s2 import M3_LEARNERS, M3_SIGNALS  # noqa: E402

    # Mapping each learner to the Sample kind and keys its production code passes (or None if ungated).
    specs: dict[str, tuple[lf.Sample | None, tuple[str, ...], str]] = {
        "thermal_learning.py:ThermalLearning._async_learn_house": (lf.Sample.SPACE_HEAT, (CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, "thermal_power_entity"), lf.ROOM_HEAT_ACCOUNTED),
        "thermal_learning.py:ThermalLearning._async_learn_splits": (lf.Sample.SPACE_HEAT, (CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY, "thermal_power_entity"), lf.ROOM_HEAT_ACCOUNTED),
        "thermal_learning.py:ThermalLearning._fold_aperture": (lf.Sample.SPACE_HEAT, ("solar_radiation_entity",), lf.ROOM_HEAT_ACCOUNTED),
        "thermal_learning.py:ThermalLearning._fold_gains": (lf.Sample.OCCUPANCY, (CONF_INDOOR_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "thermal_learning.py:ThermalLearning._fold_cop": (lf.Sample.METERED_SPACE_HEAT, (CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, "thermal_power_entity", "cop_entity"), lf.ROOM_HEAT_EXCLUDED),
        "thermal_learning.py:ThermalLearning._observe_cop_health": (lf.Sample.METERED_SPACE_HEAT, (CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY), lf.ROOM_HEAT_EXCLUDED),
        "thermal_learning.py:ThermalLearning._fold_capacity": (lf.Sample.METERED_SPACE_HEAT, (CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY), lf.ROOM_HEAT_EXCLUDED),
        "thermal_learning.py:ThermalLearning.async_learn_buffer": (lf.Sample.STORE, (CONF_BUFFER_TANK_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "thermal_learning.py:ThermalLearning.fold_flow_lift[bias]": (lf.Sample.SPACE_HEAT, (CONF_OUTDOOR_TEMP_ENTITY,), lf.ROOM_HEAT_EXCLUDED),
        "thermal_learning.py:ThermalLearning.fold_flow_lift[charge_offset]": (lf.Sample.STORE, (CONF_BUFFER_TANK_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "thermal_learning.py:ThermalLearning.fold_flow_lift[coupling_share]": (lf.Sample.STORE, (CONF_BUFFER_TANK_TEMP_ENTITY, CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY), lf.ROOM_HEAT_UNSEEN),
        "thermal_learning.py:ThermalLearning._async_learn_emitters[day]": (lf.Sample.SPACE_HEAT, (CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY), lf.ROOM_HEAT_ACCOUNTED),
        "thermal_learning.py:ThermalLearning._async_learn_emitters[store]": (lf.Sample.STORE, (CONF_BUFFER_TANK_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "thermal_learning.py:ThermalLearning.track_comfort": (lf.Sample.COMFORT, (CONF_INDOOR_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "thermal_learning.py:ThermalLearning.observe_valve_shift": (None, (), lf.ROOM_HEAT_UNSEEN),
        "thermal_learning.py:ThermalLearning._async_learn_span": (lf.Sample.SPACE_HEAT, (CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY), lf.ROOM_HEAT_ACCOUNTED),
        "dhw_learning.py:DhwProfileLearner.standby.async_learn": (lf.Sample.PLANT, (CONF_DHW_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "dhw_learning.py:DhwProfileLearner.async_learn_usage": (lf.Sample.TANK_DRAW, (CONF_DHW_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "dhw_learning.py:DhwProfileLearner.async_fold_draw_stats": (lf.Sample.TANK_DRAW, (CONF_DHW_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "dhw_learning.py:DhwProfileLearner.unflagged.step": (lf.Sample.TANK_DRAW, (CONF_DHW_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy[accuracy.record]": (lf.Sample.ROOM_AIR, (CONF_INDOOR_TEMP_ENTITY,), lf.ROOM_HEAT_ACCOUNTED),
        "coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy[accuracy.score_lead_predictions]": (lf.Sample.ROOM_AIR, (CONF_INDOOR_TEMP_ENTITY,), lf.ROOM_HEAT_ACCOUNTED),
        "coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy[dhw_accuracy.score_lead_predictions]": (lf.Sample.PLANT, (CONF_DHW_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "coordinator.py:HeatPumpOptimizerCoordinator._settle_defrost[observe]": (lf.Sample.DELIVERED_RATIO, (CONF_POWER_ENTITY,), lf.ROOM_HEAT_EXCLUDED),
        "coordinator.py:HeatPumpOptimizerCoordinator._settle_defrost[observe_duty]": (lf.Sample.ROOM_AIR, (CONF_POWER_ENTITY,), lf.ROOM_HEAT_EXCLUDED),
        "coordinator.py:HeatPumpOptimizerCoordinator._observe_frequency[freq_map.observe]": (lf.Sample.METERED_SPACE_HEAT, (CONF_POWER_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy[draw_range.fold]": (lf.Sample.SPACE_HEAT, (CONF_POWER_ENTITY,), lf.ROOM_HEAT_EXCLUDED),
        "coordinator.py:HeatPumpOptimizerCoordinator.record_setpoint_override": (lf.Sample.COMFORT, (CONF_INDOOR_TEMP_ENTITY,), lf.ROOM_HEAT_UNSEEN),
        "coordinator.py:HeatPumpOptimizerCoordinator._record_quiet_comfort_period": (lf.Sample.OCCUPANCY, (CONF_INDOOR_TEMP_ENTITY,), lf.ROOM_HEAT_EXCLUDED),
        "coordinator.py:HeatPumpOptimizerCoordinator._run_system_identification": (lf.Sample.SPACE_HEAT, (CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY), lf.ROOM_HEAT_UNSEEN),
    }
    sig_map = {
        "ventilation": (lf.Facts(ventilation=True), lf.Evidence()),
        "space_pump_still": (lf.Facts(space_pump=lf.PUMP_STILL), lf.Evidence()),
        "space_pump_mixed": (lf.Facts(space_pump=lf.PUMP_MIXED), lf.Evidence()),
        "external_heat": (lf.Facts(external_heat=True), lf.Evidence()),
        "defrosting": (lf.Facts(defrosting=True), lf.Evidence()),
        "away": (lf.Facts(away=True), lf.Evidence()),
        "away_recovery": (lf.Facts(away_recovery=True), lf.Evidence()),
        "pump_offline": (lf.Facts(signals="pump_offline"), lf.Evidence()),
        "boost_space": (lf.Facts(boost="boost_space"), lf.Evidence()),
        "hybrid_source": (lf.Facts(hybrid_source=True), lf.Evidence()),
        "hybrid_store_charge": (lf.Facts(hybrid_store_charge=True), lf.Evidence()),
        "hybrid_owns_dhw": (lf.Facts(hybrid_owns_dhw=True), lf.Evidence()),
        "room_source_releasing": (lf.Facts(room_source_releasing=True), lf.Evidence()),
        "room_source_unknown": (lf.Facts(room_source_unknown=True), lf.Evidence()),
        "unplanned_charge": (lf.Facts(), lf.Evidence(unplanned_charge=True)),
        "stale_indoor": (lf.Facts(unusable={CONF_INDOOR_TEMP_ENTITY: "stale"}), lf.Evidence()),
        "stale_lower_floor": (lf.Facts(unusable={CONF_LOWER_FLOOR_TEMP_ENTITY: "stale"}), lf.Evidence()),
        "stale_outdoor": (lf.Facts(unusable={CONF_OUTDOOR_TEMP_ENTITY: "stale"}), lf.Evidence()),
        "stale_thermal_power": (lf.Facts(unusable={"thermal_power_entity": "stale"}), lf.Evidence()),
        "stale_power": (lf.Facts(unusable={CONF_POWER_ENTITY: "stale"}), lf.Evidence()),
        "stale_dhw_temp": (lf.Facts(unusable={CONF_DHW_TEMP_ENTITY: "stale"}), lf.Evidence()),
        "stale_buffer_temp": (lf.Facts(unusable={CONF_BUFFER_TANK_TEMP_ENTITY: "stale"}), lf.Evidence()),
        "stale_solar": (lf.Facts(unusable={"solar_radiation_entity": "stale"}), lf.Evidence()),
    }
    checked = 0
    admitted = 0
    for learner in M3_LEARNERS:
        sample, keys, rh = specs[learner]
        for sig in M3_SIGNALS:
            facts, ev = sig_map[sig]
            ev2 = lf.Evidence(unplanned_charge=ev.unplanned_charge, room_heat=rh)
            why = None if sample is None else lf.reason(facts, keys, sample, ev2)
            checked += 1
            if why is None:
                admitted += 1
    return checked, admitted


def main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)

    v_base, v_det = probe_valve_shift(now, perturb=False)
    v_pert, _ = probe_valve_shift(now, perturb=True)
    print(f"DETAIL valve_shift={v_det}")

    d_base, d_det = probe_defrost_stale_env(now, perturb=False)
    d_pert, _ = probe_defrost_stale_env(now, perturb=True)
    print(f"DETAIL defrost_stale={d_det}")

    c_base, c_det = probe_track_comfort_stale_lower(now, perturb=False)
    c_pert, _ = probe_track_comfort_stale_lower(now, perturb=True)
    print(f"DETAIL track_comfort={c_det}")

    a_base, a_det = probe_accuracy_stale_power(now, perturb=False)
    a_pert, _ = probe_accuracy_stale_power(now, perturb=True)
    print(f"DETAIL accuracy_stale_power={a_det}")

    w_base, w_det = probe_dhw_lead_away(now, perturb=False)
    w_pert, _ = probe_dhw_lead_away(now, perturb=True)
    print(f"DETAIL dhw_lead_away={w_det}")

    checked, admitted = evaluate_matrix()
    tf, load1, swapins = _thread_stats(t_proc0, t_thr0)

    print(f"RESULT valve_shift_ingested_under_freeze={v_base} count")
    print(f"RESULT valve_shift_ingested_perturbed={v_pert} count")
    print(f"RESULT defrost_stale_env_ingested={d_base} count")
    print(f"RESULT defrost_stale_env_perturbed={d_pert} count")
    print(f"RESULT track_comfort_stale_lower_ingested={c_base} count")
    print(f"RESULT track_comfort_stale_lower_perturbed={c_pert} count")
    print(f"RESULT accuracy_stale_power_ingested={a_base} count")
    print(f"RESULT accuracy_stale_power_perturbed={a_pert} count")
    print(f"RESULT dhw_lead_away_ingested={w_base} count")
    print(f"RESULT dhw_lead_away_perturbed={w_pert} count")
    print(f"RESULT matrix_cells_checked={checked} count")
    print(f"RESULT matrix_cells_admitted={admitted} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    raise SystemExit(main())
