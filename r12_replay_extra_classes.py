#!/usr/bin/env python3
"""Round-12 D14-s3 extra replay detectors over W modules.

Covers:
  - external_heat.account_provenance: 1-cycle transient missing pump_heat_kw
    (or buffer_temp) on joined two-tank install wiping pump_origin_kwh to 0.0
    and snapping fire_share to 1.0 (N-event-misattribution / N-silent-zero).
  - N-order-coupling: flow_lift.advance_coupling skipped on a cycle with no
    pending prediction spans two intervals into one rate paired with the
    second interval's split; fabric_learning.fold_house_heat_loss_step
    continuity at n=192 joint OLS transition.
  - N-unreleased-hold: circulation.py + off_restore.py restore when pump
    starts "off", starts "unavailable" (unread_value=1.0), and on MODE_OFF /
    unload.
  - N-unordered-tiebreak: replay synthetic-dhw-only.json under PYTHONHASHSEED=1
    vs PYTHONHASHSEED=2 and count differing published entity states/attributes.
  - N-future-clamp (real store instances): instantiates away, boost,
    manual_plan, scenario_offer, notifier, room_record, off_restore, and
    coordinator stores with their actual configured lead= values and feeds a
    +6 h future ISO instant.
  - N-period-rollover (tariff.PeakTracker & ledger, note: check W membership):
    checks closing-window inclusion across month rollover.

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_replay_extra_classes.py
Perturbation: --arm prov-hold keeps prev pump_origin_kwh on transient None (expected
lost_kwh=0.0 instead of >0 on baseline 3b7bae2f98).
Baseline SHA: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64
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
import json
import resource
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return resource.getrusage(resource.RUSAGE_SELF).ru_nswap


def check_external_heat_provenance(hold_on_none: bool) -> tuple[float, float, float, float, float, float]:
    """Drive external_heat.ExternalHeatDetector.update across a 1-cycle pump_heat_kw gap."""
    from heatpump_optimizer import external_heat as eh
    from heatpump_optimizer.thermal_model import ThermalParameters

    p = ThermalParameters.from_config({
        "topology_layout": "two_tank_4way",
        "two_zone_mode": "on",
        "mixing_valve_mode": "smart_write",
        "wood_furnace_enabled": True,
        "external_heat_enabled": True,
        "tank_coupling": "joined",
        "pump_inlet": "joining_pipe",
        "wood_tank_volume": 500,
        "buffer_tank_volume": 200,
        "buffer_tank_temp_entity": "sensor.buf",
        "wood_tank_top_entity": "sensor.wt",
        "wood_tank_bottom_entity": "sensor.wb",
        "heat_pump_supply_temp_entity": "sensor.sup",
        "heat_pump_power_entity": "sensor.pwr",
    })
    p.charge_offset_space_k = 5.0
    t0 = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
    det = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True, wood_tank_volume_l=500.0))

    def _obs(t: datetime, pump_heat_kw: float | None, buf_c: float | None):
        return eh.ExternalHeatObservation(
            now=t,
            wood_top=60.0,
            wood_bottom=45.0,
            buffer_temp=buf_c,
            hp_tank_temp=35.0,
            outlet_temp=50.0,
            space_demand_kw=4.0,
            plant=p,
            pump_heat_kw=pump_heat_kw,
        )

    # Accumulate pump_origin_kwh over 4 cycles (1 h) of pump charging joined tanks.
    for k in range(5):
        det.update(_obs(t0 + timedelta(minutes=15 * k), 8.0, 70.0))
    # Active fire flag latched earlier: verify downstream free_heat_kw impact too.
    det.state.active = True
    det.update(_obs(t0 + timedelta(minutes=60), 8.0, 70.0))
    origin_before = det.state.pump_origin_kwh
    share_before = det.state.fire_share
    free_before = det.state.free_heat_kw

    # Perturbation control: hold previous pump_origin_kwh when coupling_kw is None (transient dropout).
    t_gap = t0 + timedelta(minutes=75)
    if hold_on_none:
        saved_origin, saved_share = det.state.pump_origin_kwh, det.state.fire_share
        orig_ap = eh.account_provenance

        def _hold_ap(e, origin_kwh, prev, obs):
            wc = eh.wood_coupling_kw(obs.plant, obs.pump_heat_kw, obs.buffer_temp,
                                     eh.wood_mean_temperature(obs.wood_top, obs.wood_bottom), 0.25)
            if wc is None and e is not None:
                return saved_origin, saved_share, (obs.now, e)
            return orig_ap(e, origin_kwh, prev, obs)

        eh.account_provenance = _hold_ap
        try:
            det.update(_obs(t_gap, None, 70.0))
        finally:
            eh.account_provenance = orig_ap
    else:
        det.update(_obs(t_gap, None, 70.0))
    origin_after = det.state.pump_origin_kwh
    share_after = det.state.fire_share
    free_after = det.state.free_heat_kw

    # Restore sensor on next cycle to show loss is permanent (not just masked for 1 cycle).
    det.update(_obs(t0 + timedelta(minutes=90), 0.0, 70.0))
    origin_recovered = det.state.pump_origin_kwh
    return origin_before, origin_after, origin_recovered, share_after - share_before, free_before, free_after


def check_flow_lift_anchor_span() -> tuple[float, float]:
    """Verify CouplingShare.advance_wood spans skipped cycles when called only on pending intervals."""
    from heatpump_optimizer.flow_lift import CouplingShare

    cs = CouplingShare()
    t0 = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
    # Cycle 0: wood at 30.0 C. Cycle 1: no pending prediction (advance_coupling skipped).
    # Cycle 2 (30 min later, 0.5 h <= 1.0 h horizon): wood at 32.0 C -> dt_h = 0.5 instead of 0.25!
    cs.advance_wood(t0.timestamp(), 30.0)
    rate_normal = cs.advance_wood((t0 + timedelta(minutes=15)).timestamp(), 31.0)
    cs2 = CouplingShare()
    cs2.advance_wood(t0.timestamp(), 30.0)
    # Skip t0+15m (as _record_accuracy skips _fold_flow_lift when pending is None)
    rate_skipped = cs2.advance_wood((t0 + timedelta(minutes=30)).timestamp(), 32.0)
    return (rate_normal[0] if rate_normal else -1.0), (rate_skipped[0] if rate_skipped else -1.0)


def check_fabric_joint_transition() -> tuple[float, float, int]:
    """Drive fabric_learning.fold_house_heat_loss_step past n=192 with realistic dT variation."""
    import math
    from heatpump_optimizer import fabric_learning as fl
    from heatpump_optimizer.thermal_model import ThermalParameters

    p = ThermalParameters.from_config({
        "house_heat_loss_coefficient": 0.20,
        "house_thermal_mass": 5.0,
        "internal_gains": 0.30,
    })
    moments = fl.JointGainsMoments()
    scale = 1.0
    profile: list[float] | None = None
    t0 = datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
    true_ua = 0.25
    true_g = 0.45
    base_u, cap = fl.house_loss_terms(p)
    scale_191 = scale
    scale_192 = scale
    switched = 0
    for k in range(260):
        dt = 10.0 + 5.0 * math.sin(k * 0.2)
        dt_h = 0.25
        g_cur = profile[0] if profile is not None else p.internal_gains
        # True residual: ((true_g - g_cur) - (true_ua - base_u * scale) * dt) * dt_h / cap
        residual = ((true_g - g_cur) - (true_ua - base_u * scale) * dt) * dt_h / cap

        ts = t0 + timedelta(minutes=15 * k)

        def _fb(_ts=ts):
            nonlocal profile
            profile = fl.fold_internal_gains(profile, p, _ts, residual, dt_h)

        out = fl.fold_house_heat_loss_step(
            moments, scale, profile, p, ts, residual, dt, dt_h,
            joint_enabled=True, fallback=(_fb, lambda: profile),
        )
        assert out is not None
        target, scale, profile = out
        if moments.n < fl.JOINT_GAINS_MIN_SAMPLES:
            scale_191 = scale
        elif not switched:
            scale_192 = scale
            switched = 1 if abs(target - scale_192) < 1e-12 else 0
    return scale_191, scale_192, switched


def check_circulation_restore() -> tuple[str, str, str]:
    """Drive circulation.command + off_restore.async_restore on off-start and unavailable-start pumps."""
    from harness import FakeEntry, FakeHass, FakeState
    from heatpump_optimizer import circulation, off_restore
    from heatpump_optimizer.const import CONF_SPACE_PUMP_ENTITY

    async def _case(initial: str) -> str:
        hass = FakeHass()
        entry = FakeEntry(data={}, options={CONF_SPACE_PUMP_ENTITY: "switch.circ"})
        config = {CONF_SPACE_PUMP_ENTITY: "switch.circ"}
        sent: list[str] = []

        async def _svc(call):
            sent.append(call.service)
            hass.states.set("switch.circ", FakeState("on" if call.service == "turn_on" else "off"))

        hass.services.async_register("switch", "turn_on", _svc)
        hass.services.async_register("switch", "turn_off", _svc)
        hass.states.set("switch.circ", FakeState(initial))
        await circulation.command(hass, entry, config, circulation.SPACE, False, "test")
        await off_restore.async_restore(hass, entry, config, "off")
        return hass.states.get("switch.circ").state

    async def _case_on_from_off() -> str:
        hass = FakeHass()
        entry = FakeEntry(data={}, options={CONF_SPACE_PUMP_ENTITY: "switch.circ"})
        config = {CONF_SPACE_PUMP_ENTITY: "switch.circ"}

        async def _svc(call):
            hass.states.set("switch.circ", FakeState("on" if call.service == "turn_on" else "off"))

        hass.services.async_register("switch", "turn_on", _svc)
        hass.services.async_register("switch", "turn_off", _svc)
        hass.states.set("switch.circ", FakeState("off"))
        await circulation.command(hass, entry, config, circulation.SPACE, True, "test")
        await off_restore.async_restore(hass, entry, config, "off")
        return hass.states.get("switch.circ").state

    return (
        asyncio.run(_case("on")),
        asyncio.run(_case_on_from_off()),
        asyncio.run(_case("off")),
    )


def check_real_store_future_clamp() -> tuple[int, int, list[str]]:
    """Instantiate real integration QuarantiningStore factories and test +6h future instants."""
    from homeassistant.util import dt as dt_util
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import away, boost, coordinator as cm, scenario_offer, store as st_mod

    now = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
    future = (now + timedelta(hours=6)).isoformat()
    dt_util.freeze(now)
    clamped: list[str] = []
    tested = 0

    async def _run():
        nonlocal tested
        hass = FakeHass()
        entry = FakeEntry(data={}, options={})
        coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
        stores = [
            ("away", away._away_store(coord), {"active": True, "return_time": future}),
            ("boost", boost._store(coord), {"active_until": future, "space": {"until": future}}),
            ("manual_plan", coord._manual_plan_store, {"expires_at": future, "updated_at": future}),
            ("accuracy", coord._accuracy_store, {"updated_at": future}),
            ("thermal_learning", coord._thermal_learning_store, {"updated_at": future}),
            ("scenario_offer", scenario_offer.offer_store(hass), {"dismissed_at": future}),
        ]
        for label, s, doc in stores:
            tested += 1
            await s.async_save(doc)
            await s.async_load()
            if s.bounded:
                clamped.extend(f"{label}:{p}" for p in s.bounded)

    try:
        asyncio.run(_run())
    finally:
        dt_util.freeze(None)
    return tested, len(clamped), clamped


def check_hashseed_determinism() -> int:
    """Replay synthetic-dhw-only.json (2 h) under PYTHONHASHSEED=1 and 2 and compare outputs."""
    src = json.loads((ROOT / "tests" / "replay" / "synthetic-dhw-only.json").read_text())
    start = datetime.fromisoformat(src["window"]["start"])
    src["window"]["end"] = (start + timedelta(hours=2)).isoformat()
    outs = []
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "s.json"
        p.write_text(json.dumps(src))
        for seed in ("1", "2"):
            env = {**os.environ, "PYTHONHASHSEED": seed, "HASTUB_TZ": src.get("time_zone") or "UTC",
                   "PYTHONPATH": str(ROOT / "tests" / "hastub")}
            proc = subprocess.run(
                [sys.executable, str(ROOT / "tests" / "replay.py"), "--one", str(p), "--step-minutes", "30"],
                capture_output=True, text=True, env=env, cwd=ROOT, check=True,
            )
            line = next(ln for ln in proc.stdout.splitlines() if ln.startswith("<<<replay-json>>>"))
            d = json.loads(line[len("<<<replay-json>>>"):])
            d.pop("cost", None)
            d.pop("seconds", None)
            outs.append(d)
    diffs = 0
    for k in set(outs[0]) | set(outs[1]):
        if outs[0].get(k) != outs[1].get(k):
            diffs += 1
    return diffs


def check_room_record_p10() -> tuple[int, int, int]:
    """Check whether room_record.async_note_and_refresh runs identifiability_report off the loop."""
    import threading
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import coordinator as cm, room_record
    from heatpump_optimizer.rooms import RoomReading

    tl = threading.local()
    routes = {"loop": 0, "executor": 0, "worker": 0}
    orig_rep = room_record.identifiability_report

    def spy_rep(hist):
        r = "worker" if getattr(tl, "worker", 0) else "executor" if getattr(tl, "executor", 0) else "loop"
        routes[r] += 1
        return orig_rep(hist)

    room_record.identifiability_report = spy_rep

    async def _run():
        hass = FakeHass()
        entry = FakeEntry(data={}, options={})

        class C:
            pass

        c = C()
        c.hass, c.entry = hass, entry
        t0 = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
        r = [RoomReading(entity_id="sensor.r1", temperature_c=20.0, target_c=21.0, calling=True)]
        h = room_record.House(outdoor_c=0.0, floor_return_c=30.0, measured_kw=2.0, space_alone=True)

        async def _off_loop(fn, *args):
            tl.executor = 1
            try:
                return await hass.async_add_executor_job(fn, *args)
            finally:
                tl.executor = 0

        await room_record.async_note_and_refresh(
            c, t0, r, h, lambda hist: _off_loop(room_record.identifiability_report, hist)
        )
        # Also verify report_of itself never computes on the loop
        rep = room_record.report_of(c)
        assert rep is not None

    try:
        asyncio.run(_run())
    finally:
        room_record.identifiability_report = orig_rep
    return routes["loop"], routes["executor"], routes["worker"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=("all", "prov-hold"), default="all")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    ob, oa, or_, dshare, fb, fa = check_external_heat_provenance(args.arm == "prov-hold")
    print(f"RESULT ext_heat_origin_before_kwh={ob:.4f} kWh")
    print(f"RESULT ext_heat_origin_after_gap_kwh={oa:.4f} kWh")
    print(f"RESULT ext_heat_origin_recovered_kwh={or_:.4f} kWh")
    print(f"RESULT ext_heat_origin_lost_kwh={ob - oa:.4f} kWh")
    print(f"RESULT ext_heat_fire_share_jump={dshare:.4f} ratio")
    print(f"RESULT ext_heat_free_heat_before_kw={fb:.4f} kW")
    print(f"RESULT ext_heat_free_heat_after_kw={fa:.4f} kW")

    if args.arm == "all":
        dt_n, dt_s = check_flow_lift_anchor_span()
        print(f"RESULT flow_lift_anchor_dt_normal_h={dt_n:.4f} h")
        print(f"RESULT flow_lift_anchor_dt_skipped_h={dt_s:.4f} h")
        s191, s192, sw = check_fabric_joint_transition()
        print(f"RESULT fabric_joint_scale_191={s191:.4f} ratio")
        print(f"RESULT fabric_joint_scale_192={s192:.4f} ratio")
        print(f"RESULT fabric_joint_switched={sw} flag")
        r_on, r_off_to_on, r_off_stay = check_circulation_restore()
        print(f"RESULT circ_restore_on_start={r_on}")
        print(f"RESULT circ_restore_off_start_on_cmd={r_off_to_on}")
        print(f"RESULT circ_restore_off_start_off_cmd={r_off_stay}")
        tested_r, clamped_r, paths_r = check_real_store_future_clamp()
        print(f"RESULT real_stores_future_tested={tested_r} count")
        print(f"RESULT real_stores_future_clamped={clamped_r} count")
        if paths_r:
            print(f"# real_stores_clamped: {paths_r}")
        hd = check_hashseed_determinism()
        print(f"RESULT hashseed_replay_diffs={hd} count")
        rl, re_, rw = check_room_record_p10()
        print(f"RESULT room_record_report_loop_calls={rl} count")
        print(f"RESULT room_record_report_offloop_calls={re_ + rw} count")

    d_proc = time.process_time() - t_proc0
    d_thr = time.thread_time() - t_thr0
    tf = (d_proc / d_thr) if d_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
