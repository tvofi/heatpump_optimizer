"""Adversarial repro script: restart hydration, crash mid-write, C5/C11 restore, off_restore.

Run from worktree root:
    PYTHONPATH=tests/hastub:tests:custom_components python3 repro_restart.py
"""
from __future__ import annotations

import asyncio
import json
from datetime import datetime
from unittest import mock

from harness import FakeEntry, FakeHass, FakeState, UTC
from heatpump_optimizer import off_restore, room_actuation as ra, zone_groups as zg
from heatpump_optimizer.write_record import Sent

NOW = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)


def _group(gid: str, eid: str, share: float = 1.0) -> zg.ZoneGroupSpec:
    return zg.ZoneGroupSpec(
        group_id=gid, label=gid, rooms=(eid,),
        thermal_mass_kwh_per_k=2.0, ua_share=0.05, emitter_share=share,
        actuation_slot=zg.ZoneActuationSlot(climate_entities=(eid,), control_mode="climate", min_flow_share=share),
    )


def _reading(gid: str, eid: str, reported_c: float | None, air_c: float | None = 20.0, **kw) -> ra.ActuationReading:
    d = dict(
        group_id=gid, entity_id=eid, reported_c=reported_c, air_c=air_c,
        air_fresh=True, answers=True, hvac_mode="heat", off=False, delivers=True,
        step_k=0.5, therm_min_c=10.0, therm_max_c=30.0,
    )
    d.update(kw)
    return ra.ActuationReading(**d)


class _Owner:
    pass


async def main() -> None:
    print("=== REPRO: RESTART & RESTORE ===")

    # R1: standing.kept lost across restart -> person turning thermostat back to before_c reads as "owed"!
    st = ra.RoomState("r1", "climate.r1", status="planned", found_c=20.0, command_c=22.0, written_device_c=22.0, before_c=20.0)
    st.hydrate_standing()
    st.standing.kept = True
    st.standing.written_at = NOW.timestamp() - 600.0
    before_restart = ra.classify_reading(st.standing, _reading("r1", "climate.r1", 20.0), NOW.timestamp())
    reloaded = ra.RoomState.from_dict(json.loads(json.dumps(st.as_dict())))
    assert reloaded is not None
    after_restart = ra.classify_reading(reloaded.standing, _reading("r1", "climate.r1", 20.0), NOW.timestamp())
    print(f"[R1] Turn back to before_c=20.0 after kept=True: before_restart={before_restart}, after_restart={after_restart} -> "
          f"{'DEFECT (C6 violated across restart!)' if (before_restart == 'person' and after_restart == 'owed') else 'OK'}")

    # R2: standing.written_at lost across restart -> R1 echo window broken across restart!
    st2 = ra.RoomState("r1", "climate.r1", status="planned", found_c=20.0, command_c=22.3, written_device_c=22.3, before_c=20.0)
    st2.hydrate_standing()
    st2.standing.written_at = NOW.timestamp() - 10.0
    v_before = ra.classify_reading(st2.standing, _reading("r1", "climate.r1", 21.0), NOW.timestamp())
    rel2 = ra.RoomState.from_dict(json.loads(json.dumps(st2.as_dict())))
    assert rel2 is not None
    v_after = ra.classify_reading(rel2.standing, _reading("r1", "climate.r1", 21.0), NOW.timestamp())
    print(f"[R2] Clamped echo 21.0 within 10s of write 22.3: before_restart={v_before}, after_restart={v_after} -> "
          f"{'DEFECT (R1 broken across restart!)' if (v_before == 'ours' and v_after == 'person') else 'OK'}")

    # R3: standing.gone lost across restart -> R2 lost!
    st3 = ra.RoomState("r1", "climate.r1", status="planned", found_c=20.0, command_c=22.0, written_device_c=22.0, before_c=20.0)
    st3.hydrate_standing()
    st3.standing.gone = True
    rel3 = ra.RoomState.from_dict(json.loads(json.dumps(st3.as_dict())))
    assert rel3 is not None
    print(f"[R3] standing.gone persisted across restart: before={st3.standing.gone}, after={rel3.standing.gone} -> "
          f"{'DEFECT (R2 gone flag dropped!)' if not rel3.standing.gone else 'OK'}")

    # R4: async_apply_commands clears st.owed=False on Sent.LANDED before read-back (C5)
    hass = FakeHass()
    hass.states.set("climate.r1", FakeState("heat", attributes={"temperature": 21.5, "min_temp": 10.0, "max_temp": 30.0, "target_temp_step": 0.5}))
    calls = []
    async def _noop_call(domain, service, data, blocking=False):
        calls.append(data)
    hass.services.async_call = _noop_call
    entry = FakeEntry(entry_id="e_r4")
    owner = _Owner()
    g1 = _group("r1", "climate.r1", 1.0)
    rd = _reading("r1", "climate.r1", 21.5, 20.0)
    d = ra.decide((g1,), {"r1": rd}, {}, {"r1": 23.0}, {"r1": (21.5, 24.0)}, NOW)
    assert d.states["r1"].owed is True
    n = await ra.async_apply_commands(hass, entry, owner, {"zone_groups": [g1]}, (g1,), d, {"r1": rd}, mode="auto", now=NOW)
    print(f"[R4] After Sent.LANDED (thermostat still reads 21.5, not 23.0): sent={n}, st.owed={d.states['r1'].owed} -> "
          f"{'DEFECT (C5 owed cleared before read-back!)' if not d.states['r1'].owed else 'OK'}")

    # R5: async_apply_commands arms off_restore with room-scale found_c (ignores offset_k) + adds refused arm to wanted/ours
    hass5 = FakeHass()
    hass5.states.set("climate.r1", FakeState("heat", attributes={"temperature": 23.0, "min_temp": 10.0, "max_temp": 30.0, "target_temp_step": 0.5}))
    restored_vals = []
    async def _cap_call(domain, service, data, blocking=False):
        restored_vals.append(float(data["temperature"]))
    hass5.services.async_call = _cap_call
    entry5 = FakeEntry(entry_id="e_r5")
    owner5 = _Owner()
    rd5 = _reading("r1", "climate.r1", 23.0, 20.0, offset_k=2.0)  # room found_c=21.0, device=23.0
    d5 = ra.decide((g1,), {"r1": rd5}, {}, {"r1": 22.0}, {"r1": (20.0, 24.0)}, NOW)
    await ra.async_apply_commands(hass5, entry5, owner5, {"zone_groups": [g1]}, (g1,), d5, {"r1": rd5}, mode="auto", now=NOW)
    hold5 = await off_restore.async_armed_entry(hass5, entry5, ra.hold_key("r1"))
    restored_vals.clear()
    await off_restore.async_restore(hass5, entry5, {"zone_groups": [g1]}, off_restore.OFF)
    print(f"[R5] offset_k=2.0 (device found=23.0, room found=21.0): hold.before={hold5.before if hold5 else None}, "
          f"restore wrote={restored_vals} -> "
          f"{'DEFECT (off_restore armed/restores room-scale instead of device-scale!)' if restored_vals == [21.0] else 'OK'}")

    # R6: decide() sets status="watching" immediately on restore; failed restore is NEVER retried, and echo reads as "person"
    st6 = ra.RoomState("r1", "climate.r1", status="planned", found_c=20.0, command_c=22.0, written_device_c=22.0, before_c=20.0)
    st6.hydrate_standing()
    d6_1 = ra.decide((g1,), {"r1": _reading("r1", "climate.r1", 22.0, 20.0)}, {"r1": st6}, {"r1": 22.0}, {"r1": (20.0, 24.0)}, NOW, house_allowed=False, house_reason="stale_plan")
    d6_2 = ra.decide((g1,), {"r1": _reading("r1", "climate.r1", 22.0, 20.0)}, d6_1.states, {"r1": 22.0}, {"r1": (20.0, 24.0)}, NOW, house_allowed=False, house_reason="stale_plan")
    d6_resume = ra.decide((g1,), {"r1": _reading("r1", "climate.r1", 20.0, 20.0)}, d6_1.states, {"r1": 22.0}, {"r1": (20.0, 24.0)}, NOW, house_allowed=True)
    print(f"[R6a] Restore failed (still 22.0): cycle1 cmds={[c.kind for c in d6_1.commands]} status={d6_1.states['r1'].status}, "
          f"cycle2 cmds={[c.kind for c in d6_2.commands]} -> "
          f"{'DEFECT (failed restore never retried!)' if not d6_2.commands else 'OK'}")
    print(f"[R6b] Restore succeeded (reads 20.0), control resumes: status={d6_resume.states['r1'].status}, wish={d6_resume.states['r1'].wish} -> "
          f"{'DEFECT (restore echo misread as person!)' if d6_resume.states['r1'].status == 'person' else 'OK'}")

    # R7: refused off_restore.async_arm still marks entity in wanted_map & controlled_entities
    entry7 = FakeEntry(entry_id="e_r7")
    owner7 = _Owner()
    d7 = ra.decide((g1,), {"r1": _reading("r1", "climate.r1", 23.0, 22.0)}, {}, {"r1": 21.5}, {"r1": (21.5, 24.0)}, NOW)
    with mock.patch.object(off_restore, "async_arm", return_value=False):
        n7 = await ra.async_apply_commands(hass, entry7, owner7, {"zone_groups": [g1]}, (g1,), d7, {"r1": _reading("r1", "climate.r1", 23.0, 22.0)}, mode="auto", now=NOW)
    print(f"[R7] Refused async_arm: sent={n7}, controlled_entities={ra.controlled_entities(owner7)}, wanted_map={dict(ra.wanted_map(owner7))} -> "
          f"{'DEFECT (unwritten room marked controlled!)' if ra.controlled_entities(owner7) else 'OK'}")

    # R8: off_restore.async_restore family_batch ignores still() between concurrent tasks
    hass8 = FakeHass()
    g_a, g_b = _group("za", "climate.za", 0.5), _group("zb", "climate.zb", 0.5)
    for e in ("climate.za", "climate.zb"):
        hass8.states.set(e, FakeState("heat", attributes={"temperature": 22.0, "min_temp": 10.0, "max_temp": 30.0, "target_temp_step": 0.5}))
    sent8 = []
    async def _slow_call(domain, service, data, blocking=False):
        sent8.append(data["entity_id"])
        await asyncio.sleep(0.02)
    hass8.services.async_call = _slow_call
    entry8 = FakeEntry(entry_id="e_r8")
    cfg8 = {"zone_groups": [g_a, g_b]}
    for gid in ("za", "zb"):
        await off_restore.async_arm(hass8, entry8, cfg8, ra.hold_key(gid))
        await off_restore.landed(entry8, ra.hold_key(gid), 23.0)
    still_calls = 0
    def _still_once() -> bool:
        nonlocal still_calls
        still_calls += 1
        return still_calls == 1
    await off_restore.async_restore(hass8, entry8, cfg8, off_restore.REMOVE, still=_still_once)
    print(f"[R8] off_restore family_batch with still()=False after 1st check: sent={sent8}, still_calls={still_calls} -> "
          f"{'NOTE (gather dispatches whole family at once, no per-item still() check)' if len(sent8) > 1 else 'OK'}")

    # R9: crash after pre-send save (written_device_c=None) where write DID land at device (or user turned wheel)
    crashed = ra.RoomState("r1", "climate.r1", status="planned", found_c=20.0, command_c=23.0, written_device_c=None, before_c=20.0)
    reloaded9 = ra.RoomState.from_dict(json.loads(json.dumps(crashed.as_dict())))
    assert reloaded9 is not None
    v9 = ra.classify_reading(reloaded9.standing, _reading("r1", "climate.r1", 18.0), NOW.timestamp())
    print(f"[R9] Crash after save-ahead (written_device_c=None), person turns to 18.0: verdict={v9} -> "
          f"{'NOTE (standing.asked not persisted; wheel turn after crash cannot be told from none)' if v9 == 'none' else 'OK'}")

    # R10: async_apply_commands does not refuse write when st.found_c is None
    hass10 = FakeHass()
    hass10.states.set("climate.r1", FakeState("heat", attributes={"temperature": 22.0, "min_temp": 10.0, "max_temp": 30.0, "target_temp_step": 0.5}))
    sent10 = []
    async def _cap10(domain, service, data, blocking=False):
        sent10.append(data)
    hass10.services.async_call = _cap10
    entry10 = FakeEntry(entry_id="e_r10")
    owner10 = _Owner()
    rd10 = _reading("r1", "climate.r1", 22.0, 20.0)
    d10 = ra.decide((g1,), {"r1": rd10}, {}, {"r1": 23.0}, {"r1": (21.5, 24.0)}, NOW)
    d10.states["r1"].found_c = None  # simulate missing found_c
    n10 = await ra.async_apply_commands(hass10, entry10, owner10, {"zone_groups": [g1]}, (g1,), d10, {"r1": rd10}, mode="auto", now=NOW)
    print(f"[R10] async_apply_commands with st.found_c=None: sent={n10}, calls={len(sent10)} -> "
          f"{'DEFECT (falls back to baseline_of instead of refusing missing found_c)' if n10 > 0 else 'OK'}")


if __name__ == "__main__":
    asyncio.run(main())
