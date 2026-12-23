"""Reviewer's probe: supply switch of an accepted domain (switch, input_boolean, climate), base vs head.
hold_supply(value=False), switch in STATE for 2 min (< MIN_RUN), plan mode auto: None = held (min run kept)."""
import sys, inspect
from datetime import timedelta
from types import SimpleNamespace as N
sys.path.insert(0, "custom_components"); sys.path.insert(0, "tests")
import harness  # noqa
from heatpump_optimizer import supply_hold as s, pump_arbiter as a, setup_slots
from heatpump_optimizer.entry_config import EntryConfig
from homeassistant.util import dt as d
print("accepted domains", setup_slots.ASSIGNABLE_KEYS["heat_pump_switch_entity"], "MIN_RUN", s.MIN_RUN, "MIN_PAUSE", s.MIN_PAUSE)
now = d.utcnow(); lost = 0
for ent, states in (("switch.hp", ("on", "off")), ("climate.hp", ("heat", "cool", "auto", "heat_cool", "dry", "fan_only", "off"))):
    for st in states:
        sw = N(state=st, last_changed=now - timedelta(minutes=2), attributes={})
        cfg = EntryConfig.from_mapping({"heat_pump_switch_entity": ent})
        inp = N(config=cfg, hass=N(states=N(get=lambda e: sw)), mode="auto", action={}, plan=None)
        held = N(supply_held=False, held_until=None, space_before=1)
        out = s.hold_supply(held, lambda: inp, N(active=lambda *x: False), False, now)
        if st != "off" and out is not None: lost += 1
        print(f"{ent:11} {st:10} hold_supply(OFF)={'HELD' if out is None else out} switch_reads_on={s.switch_reads_on(inp)} pump_off={a._pump_off(inp, held)}")
print(f"RESULT min_run_lost={lost} states")
