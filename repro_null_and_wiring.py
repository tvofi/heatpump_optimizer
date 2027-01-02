"""Adversarial repro script: E3 ours leaks, zero-zone null control, coordinator wiring gaps, closures.

Run from worktree root:
    PYTHONPATH=tests/hastub:tests:custom_components python3 repro_null_and_wiring.py
"""
from __future__ import annotations

import ast
import json
import pathlib
from datetime import datetime

from harness import FakeHass, FakeState, UTC
from heatpump_optimizer import (
    pump_arbiter,
    room_actuation as ra,
    room_history,
    rooms,
    zone_groups as zg,
    zone_learning,
)
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

NOW = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)


def _group(gid: str, eid: str, share: float = 0.5, mode: str = "climate") -> zg.ZoneGroupSpec:
    return zg.ZoneGroupSpec(
        group_id=gid, label=gid, rooms=(eid,),
        thermal_mass_kwh_per_k=2.0, ua_share=0.05, emitter_share=share,
        actuation_slot=zg.ZoneActuationSlot(climate_entities=(eid,), control_mode=mode, min_flow_share=share),
    )


def main() -> None:
    print("=== REPRO: E3 'ours' LEAKS, NULL CONTROL, WIRING GAPS ===")

    # N1: zone_learning.group_identifiability_report completely bypasses room_history.ours!
    g1 = _group("r1", "climate.r1", 1.0)
    hist = room_history.History()
    per = None
    h = room_history.House(5.0, 30.0, 1.5, True)
    t_r = 20.0
    for step in range(180):
        calling = bool(step % 3 == 0)
        rd = [rooms.RoomReading("climate.r1", t_r, 21.0, calling, "heat")]
        per, _ = room_history.note(hist, per, 1_000_000 + step * 30, rd, h, controlled_entities={"climate.r1"})
        t_r += 0.3 if calling else -0.15
    room_history.note(hist, per, 1_000_000 + 180 * 30, [], h)
    rep_room = room_history.identifiability_report(hist)["rooms"]["climate.r1"]
    rep_grp = zone_learning.group_identifiability_report(hist, (g1,))["groups"]["r1"]
    print(f"[N1] All rows marked ours for climate.r1: room_report={rep_room}, group_report={rep_grp['verdict']}/pairs={rep_grp['pairs']} -> "
          f"{'DEFECT (group_identifiability_report bypasses ours!)' if rep_grp['pairs'] > 0 else 'OK'}")

    # N2: room_history.separability leaks ours-marked rows into correlations/collinearity!
    hist2 = room_history.History()
    per2 = None
    import random
    rng = random.Random(42)
    t1, t2 = 20.0, 20.0
    # 160 unmarked rows: r1 and r2 moderately correlated (r ~ 0.6 < 0.9, NOT collinear!)
    for step in range(160):
        c1 = bool(rng.random() < 0.5)
        c2 = c1 if rng.random() < 0.78 else (not c1)
        rd = [
            rooms.RoomReading("climate.r1", t1, 21.0, c1, "heat"),
            rooms.RoomReading("climate.r2", t2, 21.0, c2, "heat"),
        ]
        per2, _ = room_history.note(hist2, per2, 1_000_000 + step * 30, rd, h, controlled_entities=())
        t1 += (0.4 if c1 else -0.2) + rng.uniform(-0.02, 0.02)
        t2 += (0.4 if c2 else -0.2) + rng.uniform(-0.02, 0.02)
    # 450 marked ours rows: r1 and r2 move in lockstep (perfectly collinear under our command!)
    for step in range(160, 610):
        c = bool(step % 2 == 0)
        rd = [
            rooms.RoomReading("climate.r1", t1, 21.0, c, "heat"),
            rooms.RoomReading("climate.r2", t2, 21.0, c, "heat"),
        ]
        per2, _ = room_history.note(hist2, per2, 1_000_000 + step * 30, rd, h, controlled_entities={"climate.r1", "climate.r2"})
        t1 += 0.4 if c else -0.2
        t2 += 0.4 if c else -0.2
    room_history.note(hist2, per2, 1_000_000 + 610 * 30, [], h)
    # Compare unmarked-only report vs combined report with ours rows included
    hist2_only = room_history.History(
        times=hist2.times[:160],
        rooms={k: {f: v[:160] for f, v in cols.items()} for k, cols in hist2.rooms.items()},
        house={f: v[:160] for f, v in hist2.house.items()},
    )
    rep2_unmarked = room_history.identifiability_report(hist2_only)["rooms"]["climate.r1"]
    rep2 = room_history.identifiability_report(hist2)["rooms"]["climate.r1"]
    print(f"[N2] 160 unmarked (r<0.9) + 450 lockstep marked rows: unmarked_only={rep2_unmarked['code']}, "
          f"with_ours_marked={rep2} -> "
          f"{'DEFECT (ours rows leak into collinearity!)' if rep2_unmarked['code'] == 'separable' and rep2['code'] == 'collinear' else 'OK'}")

    # N3: Coordinator wiring gap audit (AST scan of custom_components/heatpump_optimizer/*.py)
    root = pathlib.Path("custom_components/heatpump_optimizer")
    called_attrs: set[str] = set()
    for py in sorted(root.glob("*.py")):
        if py.name == "room_actuation.py":
            continue
        tree = ast.parse(py.read_text())
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "room_actuation":
                called_attrs.add(n.attr)
    required = {
        "read_actuation_readings", "decide", "async_apply_commands", "set_shift_in_force",
        "note_thermostat_change", "diagnostics_view", "validate_slot_entities",
        "room_entry_reason", "house_entry_reason",
    }
    missing = sorted(required - called_attrs)
    print(f"[N3] room_actuation attrs referenced outside room_actuation.py: {sorted(called_attrs)}")
    print(f"[N3] Unwired entrypoints: {missing} -> {'DEFECT (production loop/listener unwired!)' if missing else 'OK'}")

    # N4: async_apply_commands publishes command=wish when status=="person" (no write sent)
    import asyncio
    from harness import FakeEntry
    class _Owner:
        pass
    async def _check_person_cmd():
        hass = FakeHass()
        hass.states.set("climate.r1", FakeState("heat", attributes={"temperature": 18.0, "min_temp": 10.0, "max_temp": 30.0}))
        entry = FakeEntry(entry_id="e_n4")
        owner = _Owner()
        rs = ra.RoomState("r1", "climate.r1", status="planned", found_c=21.0, command_c=22.0, written_device_c=22.0, before_c=21.0)
        rs.hydrate_standing()
        rd = ra.ActuationReading("r1", "climate.r1", 18.0, 20.0, True, True)
        d = ra.decide((g1,), {"r1": rd}, {"r1": rs}, {"r1": 22.0}, {"r1": (21.5, 24.0)}, NOW)
        await ra.async_apply_commands(hass, entry, owner, {"zone_groups": [g1]}, (g1,), d, {"r1": rd}, mode="auto", now=NOW)
        wm = dict(ra.wanted_map(owner))
        rr = [rooms.RoomReading("climate.r1", 20.0, 18.0, True, "heat", wanted_c=wm["climate.r1"][0], command_c=wm["climate.r1"][1])]
        pub = rooms.published(rr)["rooms"]["per_room"]["climate.r1"]
        print(f"[N4] status='person' (no write): wanted_map={wm}, published={pub} -> "
              f"{'NOTE (emits command=wish even though optimizer did not write)' if 'command' in pub else 'OK'}")
    asyncio.run(_check_person_cmd())

    # N5: Zero-zone null control (confirm clean paths)
    rr_zero = [rooms.RoomReading("climate.r1", 20.0, 21.0, True, "heat")]
    pub_zero = rooms.published(rr_zero)["rooms"]["per_room"]["climate.r1"]
    hist_zero = room_history.History()
    per_z, _ = room_history.note(hist_zero, None, 1_000_000, rr_zero, h)
    room_history.note(hist_zero, per_z, 1_000_030, [], h)
    doc_zero = room_history.stored(hist_zero)
    hass_z = FakeHass()
    hass_z.states.set("number.flow", FakeState("35.0", attributes={"min": 20.0, "max": 50.0, "step": 0.5, "unit_of_measurement": "°C"}))
    hass_z.states.set("sensor.ret", FakeState("30.0", unit="°C"))
    cfg_z = {"space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow", "heat_pump_return_temp_entity": "sensor.ret", "flow_heat_c": 50.0}
    tm = ThermalModel(ThermalParameters())
    st = ThermalState(outdoor_temperature=0.0, room_temperature=21.0)
    act = {"mode": "optimizing", "power": 2.0, "dhw_power": 0.0}
    a = pump_arbiter.ArbiterInputs(hass=hass_z, config=cfg_z, mode="auto", plan=None, plan_stale=False, entry_released=False, state=st, thermal=tm, params=tm.params, action=act, measured_power_kw=1.5, disinfecting=False)
    b = pump_arbiter.ArbiterInputs(**{**vars(a), "room_shift_c": 0.0, "power_loop_active": False})
    print(f"[N5] Zero-zone null control: command_in_pub={'command' in pub_zero}, ours_in_doc={'ours' in doc_zero}, "
          f"diag_none={ra.diagnostics_view(_Owner(), ()) is None}, flow_equal={pump_arbiter._flow_target(a, 'space', NOW) == pump_arbiter._flow_target(b, 'space', NOW)}")

    # N6: closures.json / closure.py registration gap
    closures_txt = pathlib.Path("tests/closures.json").read_text()
    closure_py_txt = pathlib.Path("tests/closure.py").read_text()
    print(f"[N6] room_actuation in closures.json={'room_actuation' in closures_txt}, in closure.py={'room_actuation' in closure_py_txt}; "
          f"nzone_actuation_checks in closures.json={'nzone_actuation_checks' in closures_txt} -> "
          f"{'DEFECT (new tracked files unclassified!)' if 'room_actuation' not in closures_txt and 'room_actuation' not in closure_py_txt else 'OK'}")


if __name__ == "__main__":
    main()
