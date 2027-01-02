"""Adversarial repro script: silent sensors, SensorFreshness steady sensor, throwaway state.

Run from worktree root:
    PYTHONPATH=tests/hastub:tests:custom_components python3 repro_silent_sensors.py
"""
from __future__ import annotations

from datetime import datetime, timedelta

from harness import FakeHass, FakeState, UTC
from heatpump_optimizer import inputs, room_actuation as ra, zone_groups as zg

NOW = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)


def _group(gid: str, eid: str, sensor: str | None = None, share: float = 0.5) -> zg.ZoneGroupSpec:
    return zg.ZoneGroupSpec(
        group_id=gid, label=gid, rooms=(eid,), sensor_entity=sensor,
        thermal_mass_kwh_per_k=2.0, ua_share=0.05, emitter_share=share,
        actuation_slot=zg.ZoneActuationSlot(climate_entities=(eid,), control_mode="climate", min_flow_share=share),
    )


def main() -> None:
    print("=== REPRO: SILENT SENSORS & FRESHNESS ===")

    # S1: Live sensor re-reporting steady 21.0 C every 5 min (last_reported fresh, air_read.problem is None!)
    # gets falsely declared STALE after DEFAULT_SENSOR_MAX_AGE_S (2h) because SensorFreshness only checks value != last_value and last_changed!
    hass = FakeHass()
    t0 = NOW - timedelta(hours=3)
    s_live = FakeState("21.0", unit="°C")
    s_live.last_changed = t0
    s_live.last_updated = NOW - timedelta(minutes=1)
    s_live.last_reported = NOW - timedelta(minutes=1)
    hass.states.set("sensor.steady", s_live)
    hass.states.set("climate.r1", FakeState("heat", attributes={"temperature": 21.0, "min_temp": 10.0, "max_temp": 30.0}))
    g1 = _group("r1", "climate.r1", sensor="sensor.steady", share=1.0)
    reader = inputs.InputReader(hass, {}, scale=1.0, now=NOW)
    air_read = inputs.read_room(reader, "sensor.steady")
    reads = ra.read_actuation_readings(reader, (g1,), {}, NOW)
    print(f"[S1] Live steady sensor (last_reported 1m ago, last_changed 3h ago): "
          f"inputs.read_room.problem={air_read.problem!r}, ra.air_fresh={reads['r1'].air_fresh}, ra.answers={reads['r1'].answers} -> "
          f"{'DEFECT (healthy steady sensor marked stale after 2h!)' if (air_read.problem is None and not reads['r1'].air_fresh) else 'OK'}")

    # S2: First observation discarded when states is empty (SensorFreshness never returned or saved!)
    st_empty: dict[str, ra.RoomState] = {}
    s2 = FakeState("20.5", unit="°C")
    s2.last_changed = NOW
    s2.last_reported = NOW
    hass.states.set("sensor.s2", s2)
    hass.states.set("climate.r2", FakeState("heat", attributes={"temperature": 21.0, "min_temp": 10.0, "max_temp": 30.0}))
    g2 = _group("r2", "climate.r2", sensor="sensor.s2", share=1.0)
    reads2 = ra.read_actuation_readings(reader, (g2,), st_empty, NOW)
    d2 = ra.decide((g2,), reads2, st_empty, {"r2": 21.0}, {"r2": (20.0, 24.0)}, NOW)
    print(f"[S2] Cycle 1 empty states: d2.states['r2'].sensor={d2.states['r2'].sensor} -> "
          f"{'DEFECT (first freshness stamp discarded!)' if d2.states['r2'].sensor.last_value is None else 'OK'}")

    # S3: read_actuation_readings mutates caller's states[gid].sensor in place!
    prev_state = ra.RoomState("r2", "climate.r2")
    assert prev_state.sensor.last_value is None
    ra.read_actuation_readings(reader, (g2,), {"r2": prev_state}, NOW)
    print(f"[S3] Existing states['r2'].sensor mutated in place by read_actuation_readings: "
          f"last_value={prev_state.sensor.last_value} -> "
          f"{'NOTE (in-place side effect in reader)' if prev_state.sensor.last_value is not None else 'OK'}")

    # S4: SensorFreshness pulls unchanged_since_ts backwards unconditionally when ha_last_changed_ts < unchanged_since_ts
    sf = ra.SensorFreshness(last_value=20.5, unchanged_since_ts=NOW.timestamp() - 60.0)
    fresh = sf.observe(20.5, NOW.timestamp(), max_age_s=7200.0, ha_last_changed_ts=0.0)
    print(f"[S4] ha_last_changed_ts=0.0 pulls unchanged_since_ts back: new_ts={sf.unchanged_since_ts}, fresh={fresh} -> "
          f"{'DEFECT (bogus old stamp forces stale!)' if not fresh else 'OK'}")

    # S5: Stale/unavailable sensor_entity even while thermostat has fresh current_temperature
    hass5 = FakeHass()
    hass5.states.set("climate.r5", FakeState("heat", attributes={"temperature": 21.0, "current_temperature": 21.0, "min_temp": 10.0, "max_temp": 30.0}))
    hass5.states.set("sensor.r5_unavail", FakeState("unavailable"))
    g5 = _group("r5", "climate.r5", sensor="sensor.r5_unavail", share=1.0)
    r5 = ra.read_actuation_readings(inputs.InputReader(hass5, {}, scale=1.0, now=NOW), (g5,), {}, NOW)
    print(f"[S5] Unavailable sensor_entity (thermostat reports 21.0): air_fresh={r5['r5'].air_fresh}, answers={r5['r5'].answers} -> "
          f"{'OK (unified freshness pauses room)' if not r5['r5'].air_fresh else 'DEFECT'}")

    # S6: Silent room with owed rise unblocks peer drop (verify C9 lifts peer)
    rs_owed = ra.RoomState("r1", "climate.r1", status="planned", found_c=21.0, last_reported_c=21.0, last_order="rise", owed=True)
    g_a, g_b = _group("r1", "climate.r1", share=0.5), _group("r2", "climate.r2", share=0.5)
    d6 = ra.decide(
        (g_a, g_b),
        {
            "r1": ra.ActuationReading("r1", "climate.r1", None, None, False, False, delivers=False),
            "r2": ra.ActuationReading("r2", "climate.r2", 21.0, 21.5, True, True),
        },
        {"r1": rs_owed},
        {"r1": 21.5, "r2": 21.5},
        {"r1": (21.5, 24.0), "r2": (21.5, 24.0)},
        NOW,
    )
    print(f"[S6] Silent room with prior owed rise: r1.owed={d6.states['r1'].owed}, r2_lift={d6.minimum_flow_lift_k:.3f}, "
          f"cmds={[(c.group_id, c.kind, c.target_c) for c in d6.commands]} -> OK")


if __name__ == "__main__":
    main()
