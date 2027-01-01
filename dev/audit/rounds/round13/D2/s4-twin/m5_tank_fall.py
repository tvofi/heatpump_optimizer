#!/usr/bin/env python3
"""D2.M5 tank-fall-after-charge harness: external_station, internal_coil, tank_in_tank.

Metric: booked draw energy (kWh), standby cooling rate (C/h), usage hours, and
dropped/mis-gated events under ``DhwProfileLearner.async_learn_dynamics``
across the three combi tank constructions (``external_station``,
``internal_coil``, ``tank_in_tank``), exercising:
  (a) flagged charge-start dip followed by unheated recovery (settle window),
  (b) deferred ``due`` usage samples when ``Sample.TANK_DRAW`` becomes occupied,
  (c) unflagged charge-start dip with counter heat (``UnflaggedCharge``) and
      closing-interval ``since`` freeze mismatch,
  (d) ``dhw_probe_isolated`` gating on ``combi_store`` vs legacy
      ``dhw_combi_tank_enabled`` / ``store_as_two_tanks``.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s4-twin/m5_tank_fall.py [--perturb]
Expected (pure dip refilled by charge): booked draw == 0.0 kWh, no deferred usage dropped.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import resource
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

from homeassistant.util import dt as dt_util

from heatpump_optimizer import const
from heatpump_optimizer import dhw_learning as dl
from heatpump_optimizer.heat_energy import HeatStep
from heatpump_optimizer.dhw_learning import ChargeSettle, DhwProfileLearner
from heatpump_optimizer.learning_freeze import Evidence, Sample
from heatpump_optimizer.thermal_model import ThermalParameters, dhw_probe_isolated, store_as_two_tanks


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


class _Clock:
    def __init__(self, start: datetime) -> None:
        self.t = start

    def now(self) -> datetime:
        return self.t

    def advance(self, minutes: float) -> datetime:
        self.t = self.t + timedelta(minutes=minutes)
        return self.t


def _make_params(combi_type: str, *, use_combi_store: bool = False) -> ThermalParameters:
    cfg: dict[str, object] = {
        const.CONF_MIXING_VALVE_MODE: "manual",
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw_temp",
        const.CONF_DHW_TANK_VOLUME: 200.0,
        const.CONF_BUFFER_TANK_VOLUME: 200.0,
        const.CONF_DHW_COMBI_TANK_ENABLED: True,
        const.CONF_DHW_COMBI_TANK_TYPE: combi_type,
        const.CONF_DHW_WINDOWS: "07:00-09:00,18:00-21:00",
    }
    if use_combi_store:
        cfg = store_as_two_tanks(cfg)
    return ThermalParameters.from_config(cfg)


class _FakeStore:
    def __init__(self, *args: object, **kwargs: object) -> None:
        self.data: dict[str, object] | None = None

    async def async_load(self) -> dict[str, object] | None:
        return self.data

    async def async_save(self, data: dict[str, object]) -> None:
        self.data = data

    async def async_wait_for_read(self) -> None:
        return None

    async def async_save_if_changed(self, data: dict[str, object]) -> None:
        self.data = data


def _make_learner(
    params: ThermalParameters,
    *,
    heating_box: list[bool],
    plant_frozen: list[str | None],
    draw_frozen: list[str | None],
    seen_sinces: list[tuple[Sample, datetime | None, Evidence | None]] | None = None,
) -> tuple[DhwProfileLearner, list[tuple[int, float]]]:
    usage_calls: list[tuple[int, float]] = []

    def _frozen(entity: str, *, sample: Sample = Sample.PLANT, evidence: Evidence | None = None, since: datetime | None = None) -> str | None:
        if seen_sinces is not None:
            seen_sinces.append((sample, since, evidence))
        if sample == Sample.PLANT:
            return plant_frozen[0]
        if sample == Sample.TANK_DRAW:
            return draw_frozen[0]
        return None

    with mock.patch.object(dl, "QuarantiningStore", _FakeStore):
        learner = DhwProfileLearner(
            hass=None,  # type: ignore[arg-type]
            entry_id="audit_m5",
            params=lambda: params,
            publish=lambda **kw: None,
            frozen=_frozen,
            heating_active=lambda: heating_box[0],
            external_heat_active=lambda: False,
            tank_entity="sensor.dhw_temp",
        )
    orig_usage = learner.async_learn_usage

    async def _tap_usage(prev: float, drop: float, dt_h: float, hour: int, heated: bool, *, weekend: bool = False) -> None:
        usage_calls.append((hour, drop))
        await orig_usage(prev, drop, dt_h, hour, heated, weekend=weekend)

    learner.async_learn_usage = _tap_usage  # type: ignore[method-assign]
    return learner, usage_calls


def _booked_draw_kwh(lrn: DhwProfileLearner) -> tuple[float, int]:
    st = lrn.draw_stats
    all_vals = [x for vals in st.reservoirs.values() for x in vals]
    return sum(all_vals) + st._open_kwh, len(all_vals) + (1 if st._open_label else 0)


async def _run_scenarios(combi_type: str, perturb: bool) -> None:
    p_legacy = _make_params(combi_type, use_combi_store=False)
    p_migrated = _make_params(combi_type, use_combi_store=True)
    iso_leg = dhw_probe_isolated(p_legacy)
    iso_mig = dhw_probe_isolated(p_migrated)
    preset_eps = const.COMBI_TANK_PRESETS[combi_type].effectiveness
    print(
        f"RESULT {combi_type}_isolated_legacy={int(iso_leg)} flag\n"
        f"RESULT {combi_type}_isolated_migrated={int(iso_mig)} flag\n"
        f"RESULT {combi_type}_one_store_migrated={int(p_migrated.one_store)} flag\n"
        f"RESULT {combi_type}_eps_preset={preset_eps:.4f} ratio\n"
        f"RESULT {combi_type}_eps_migrated={p_migrated.dhw_effectiveness:.4f} ratio\n"
        f"RESULT {combi_type}_cap_legacy_kwh_c={p_legacy.dhw_store.capacity_kwh_per_c:.4f} kwh_c\n"
        f"RESULT {combi_type}_cap_migrated_kwh_c={p_migrated.dhw_store.capacity_kwh_per_c:.4f} kwh_c"
    )

    # Scenario A: flagged charge-start dip inside demand window (07:00-09:00) followed by recovery inside settle window
    clk = _Clock(datetime(2026, 1, 15, 7, 15, tzinfo=timezone.utc))
    heating = [False]
    pf: list[str | None] = [None]
    df: list[str | None] = [None]
    lrn, _ = _make_learner(p_legacy, heating_box=heating, plant_frozen=pf, draw_frozen=df)
    with mock.patch.object(dt_util, "now", side_effect=clk.now):
        await lrn.async_learn_dynamics(55.0)
        heating[0] = True
        clk.advance(15)
        await lrn.async_learn_dynamics(53.0)  # dip of 2K on charge start (ends heated)
        heating[0] = False
        clk.advance(15)
        await lrn.async_learn_dynamics(52.0)  # still dipping (started heated, ends unheated)
        clk.advance(15)
        await lrn.async_learn_dynamics(54.5)  # settle recovery +2.5 K
        clk.advance(60)
        await lrn.async_learn_dynamics(54.4)  # close settle window
    tot_a, n_a = _booked_draw_kwh(lrn)
    print(
        f"RESULT {combi_type}_scenA_booked_kwh={tot_a:.4f} kwh\n"
        f"RESULT {combi_type}_scenA_open_kwh={lrn.draw_stats._open_kwh:.4f} kwh\n"
        f"RESULT {combi_type}_scenA_n_samples={n_a} count\n"
        f"RESULT {combi_type}_scenA_standby_rate={lrn.standby.rate:.4f} c_h"
    )

    # Scenario A2: dip occurs on interval that STARTED heated and ENDED unheated, recovery on quiet interval AFTER settle
    clk_a2 = _Clock(datetime(2026, 1, 15, 7, 15, tzinfo=timezone.utc))
    heating_a2 = [False]
    pf_a2: list[str | None] = [None]
    df_a2: list[str | None] = [None]
    lrn_a2, _ = _make_learner(p_legacy, heating_box=heating_a2, plant_frozen=pf_a2, draw_frozen=df_a2)
    with mock.patch.object(dt_util, "now", side_effect=clk_a2.now):
        await lrn_a2.async_learn_dynamics(55.0)
        heating_a2[0] = True
        clk_a2.advance(15)
        await lrn_a2.async_learn_dynamics(55.5)
        heating_a2[0] = False
        clk_a2.advance(15)
        await lrn_a2.async_learn_dynamics(53.0)  # dip of 2.5 K on heated->unheated
        clk_a2.advance(15)
        await lrn_a2.async_learn_dynamics(52.5)  # extra settle dip of 0.5 K
        clk_a2.advance(15)
        await lrn_a2.async_learn_dynamics(55.5)  # recovers +3.0 K
        clk_a2.advance(60)
        await lrn_a2.async_learn_dynamics(55.4)  # close settle
    tot_a2, _ = _booked_draw_kwh(lrn_a2)
    print(
        f"RESULT {combi_type}_scenA2_booked_kwh={tot_a2:.4f} kwh\n"
        f"RESULT {combi_type}_scenA2_open_charge_kwh={lrn_a2.draw_stats._open_charge_kwh:.4f} kwh"
    )

    # Scenario B: deferred `due` usage observations dropped when closing interval is occupied-frozen
    clk_b = _Clock(datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc))
    heating_b = [False]
    pf_b: list[str | None] = [None]
    df_b: list[str | None] = [None]
    lrn_b, calls_b = _make_learner(p_legacy, heating_box=heating_b, plant_frozen=pf_b, draw_frozen=df_b)
    with mock.patch.object(dt_util, "now", side_effect=clk_b.now):
        await lrn_b.async_learn_dynamics(55.0)
        heating_b[0] = True
        clk_b.advance(15)
        await lrn_b.async_learn_dynamics(56.0)
        heating_b[0] = False
        clk_b.advance(15)
        await lrn_b.async_learn_dynamics(58.0)  # ends heated
        # Settle interval 1: NOT occupied; drops 1.5 K -> deferred into charge_settle.pending
        clk_b.advance(15)
        await lrn_b.async_learn_dynamics(56.5)
        pending_before = len(lrn_b.charge_settle.pending)
        calls_before_close = len(calls_b)
        # Now owner leaves (occupied=away) right on the closing quiet interval (unless perturbed)
        df_b[0] = None if perturb else "away"
        clk_b.advance(90)
        await lrn_b.async_learn_dynamics(56.2)
        pending_after = len(lrn_b.charge_settle.pending)
        calls_after_close = len(calls_b)
        cs_open_after = lrn_b.charge_settle.open
    print(
        f"RESULT {combi_type}_scenB_pending_before={pending_before} count\n"
        f"RESULT {combi_type}_scenB_pending_after={pending_after} count\n"
        f"RESULT {combi_type}_scenB_due_replayed={calls_after_close - calls_before_close} count\n"
        f"RESULT {combi_type}_scenB_open_after={int(cs_open_after)} flag"
    )

    # Scenario C: Unflagged charge dip with HeatStep inside demand window, closing interval passes closing `since`
    clk_c = _Clock(datetime(2026, 1, 15, 7, 15, tzinfo=timezone.utc))
    heating_c = [False]
    pf_c: list[str | None] = [None]
    df_c: list[str | None] = [None]
    seen_c: list[tuple[Sample, datetime | None, Evidence | None]] = []
    lrn_c, calls_c = _make_learner(p_legacy, heating_box=heating_c, plant_frozen=pf_c, draw_frozen=df_c, seen_sinces=seen_c)
    q_val = 999.0 if perturb else 0.1
    t_open_fall: datetime | None = None
    with mock.patch.object(dt_util, "now", side_effect=clk_c.now):
        await lrn_c.async_learn_dynamics(55.0)
        t_open_fall = clk_c.now()
        clk_c.advance(15)
        h1 = HeatStep(dhw_kwh=0.5, dhw_max_kwh=0.5, hours=0.25, quantum=q_val)
        await lrn_c.async_learn_dynamics(53.0, heat=h1)
        t_close_prev = clk_c.now()
        clk_c.advance(15)
        h2 = HeatStep(dhw_kwh=0.0, dhw_max_kwh=0.0, hours=0.25, quantum=q_val)
        await lrn_c.async_learn_dynamics(55.5, heat=h2)
    draw_since_seen = [s for smp, s, ev in seen_c if smp == Sample.TANK_DRAW and ev is not None]
    last_draw_since = draw_since_seen[-1] if draw_since_seen else None
    since_matches_close = (last_draw_since == t_close_prev) if last_draw_since is not None else False
    since_matches_open = (last_draw_since == t_open_fall) if last_draw_since is not None else False
    tot_c, _ = _booked_draw_kwh(lrn_c)
    print(
        f"RESULT {combi_type}_scenC_usage_calls={len(calls_c)} count\n"
        f"RESULT {combi_type}_scenC_draw_kwh={tot_c:.4f} kwh\n"
        f"RESULT {combi_type}_scenC_since_is_closing_not_held={int(since_matches_close and not since_matches_open)} flag"
    )

    # Scenario C2: opening interval was TANK_DRAW-frozen, closing interval is clear -> wrong `since` admits frozen draw
    clk_c2 = _Clock(datetime(2026, 1, 15, 7, 15, tzinfo=timezone.utc))
    heating_c2 = [False]
    pf_c2: list[str | None] = [None]
    df_c2: list[str | None] = [None]
    lrn_c2, _ = _make_learner(p_legacy, heating_box=heating_c2, plant_frozen=pf_c2, draw_frozen=df_c2)
    t_open_c2 = clk_c2.now()

    def _frozen_c2(entity: str, *, sample: Sample = Sample.PLANT, evidence: Evidence | None = None, since: datetime | None = None) -> str | None:
        if (
            clk_c2.now() > t_open_c2 + timedelta(minutes=15)
            and sample == Sample.TANK_DRAW
            and since is not None
            and since <= t_open_c2
        ):
            return "away_during_open_fall"
        return None

    lrn_c2._frozen = _frozen_c2  # type: ignore[method-assign]
    orig_lf = lrn_c2._learn_fall

    async def _lf_fixed(fall: dl.Held, heated: bool = False, settling: bool = False, *, charge: bool = False, recovered_k: float = 0.0, cleared: bool = False, since: datetime | None = None) -> None:
        fixed_since = fall.now - timedelta(hours=fall.dt_h)
        await orig_lf(fall, heated, settling, charge=charge, recovered_k=recovered_k, cleared=cleared, since=fixed_since)

    # Perturb Scenario C2 specifically by passing fall's own opening time as `since`
    lf_cm = mock.patch.object(lrn_c2, "_learn_fall", _lf_fixed) if perturb else mock.patch.dict(os.environ, {})
    with lf_cm, mock.patch.object(dt_util, "now", side_effect=clk_c2.now):
        await lrn_c2.async_learn_dynamics(55.0)
        # Opening interval 07:15->07:30 is NOT flagged occupied at call time (df_c2=None),
        # only the historical freeze window records `since <= t_open_c2` (e.g. door/away retroactively).
        clk_c2.advance(15)
        h1_c2 = HeatStep(dhw_kwh=0.5, dhw_max_kwh=0.5, hours=0.25, quantum=0.1)
        # Release happens on clear closing interval 07:30->07:45
        await lrn_c2.async_learn_dynamics(53.0, heat=h1_c2)
        clk_c2.advance(15)
        h2_c2 = HeatStep(dhw_kwh=0.0, dhw_max_kwh=0.0, hours=0.25, quantum=0.1)
        await lrn_c2.async_learn_dynamics(55.5, heat=h2_c2)
    tot_c2, _ = _booked_draw_kwh(lrn_c2)
    print(f"RESULT {combi_type}_scenC2_frozen_open_admitted_kwh={tot_c2:.4f} kwh")

    # Scenario D: Check raw ChargeSettle.advance behavior
    cs = ChargeSettle()
    t0 = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
    cs.classify(t0 + timedelta(minutes=15), True, False)
    cs.advance(True, False, [55.0, -1.0, 0.25, 10, False])
    cs.classify(t0 + timedelta(minutes=30), False, True)
    cs.advance(True, False, [56.0, -1.0, 0.25, 10, False])
    h_i, s_i = cs.classify(t0 + timedelta(minutes=45), False, False)
    cs.advance(h_i, s_i, [57.0, 2.0, 0.25, 10, False])
    h_i2, s_i2 = cs.classify(t0 + timedelta(minutes=60), False, False)
    rec, _ = cs.advance(h_i2, s_i2, [55.0, -3.0, 0.25, 10, False])
    print(f"RESULT {combi_type}_scenD_recovered_k={rec:.4f} K")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_wall0 = time.monotonic()
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _swapins()

    print(f"RESULT perturb={int(args.perturb)} flag")
    for combi_type in ("external_station", "internal_coil", "tank_in_tank"):
        asyncio.run(_run_scenarios(combi_type, args.perturb))

    t_cpu = time.process_time() - t_cpu0
    t_thr = time.thread_time() - t_thr0
    t_wall = time.monotonic() - t_wall0
    load1 = os.getloadavg()[0]
    swapins = max(0, _swapins() - swap0)
    print(f"RESULT wall_s={t_wall:.3f} s")
    print(f"RESULT thread_factor={t_cpu / max(t_thr, 1e-9):.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT maxrss_kb={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} kb")


if __name__ == "__main__":
    main()
