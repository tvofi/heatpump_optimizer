import json, pathlib
W = pathlib.Path("A4/wt")
P = "custom_components/heatpump_optimizer/"
A = P + "pump_arbiter.py"
src = (W / A).read_text()
def block(start, end, text=None):
    """exact slice of the file from `start` up to (not including) `end`"""
    t = text or src
    i = t.index(start); return t[i:t.index(end, i)]
def E(f, old, new): return {"file": f, "old": old, "new": new}
items = {}
items["a1"] = [E(A, 'planned = None if duty in ("dhw", "idle") and _lapsed(inp, held, now) else duty  # a lapsed lease is the baseline', 'planned = duty')]
items["a2"] = [E(A, "    _send_again(held, inp, settled, now)\n", ""), E(A, block("def _send_again(", "def _edited("), "")]
items["a3"] = [E(A, "            _note_taken(held, slot, value)\n", ""), E(A, block("def _note_taken(", "def _send_again("), ""),
    E(A, "held.space_before, held.space_waking = reading if settled else None, not settled", "held.space_before = reading if settled else None")]
items["a4"] = [E(A, """    reading = pump_mode.capability(getattr(_slot_state(inp, "mode"), "state", None))
    space_off, dhw_off = _blocks(coord, now)
    charges = row.mode is not None or dhw_off or bool (supply_on(inp) and reading.known and reading.dhw)
    if charges and _disinfecting(inp, "space") == "space":
        row = replace(row, dhw_setpoint=_bounded(inp, "dhw_setpoint", _dhw_gate_c(inp), rounding="down"))
""", "    space_off, _dhw_off = _blocks(coord, now)\n")]
items["a5"] = [E(A, """    gated = duty == "idle" and getattr(inp.params, "dhw_enabled", False) and _blocks(coord, now) == (True, False)
    return _mode_for(inp, "dhw" if gated else duty)""", "    return _mode_for(inp, duty)")]
items["a6"] = [E(A, """    if duty == "space" and inp.mode == MODE_COMFORT:
        duty = None  # comfort has no plan step to map: a hot-water pin leaves its hold (#4452)
""", "")]
items["a6alt"] = items["a6"] + [E(P + "manual_plan.py", """    if a.get("dhw_reason") == REASON_MANUAL:
        return "space"
    return""", """    if a.get("dhw_reason") == REASON_MANUAL and mode == MODE_BOOST:
        return "space"
    return""")]
items["a7"] = [E(A, block("def recut_late(", "def cycle_supply("), ""),
    E(P + "coordinator.py", "        pump_arbiter.recut_late(held, self.arbiter_inputs, self._cut_action, dt_util.now())\n", "")]
D = (W / (P + "duty_switch.py")).read_text()
items["a8"] = [E(A, "late_min=_TICK.total_seconds() / 60.0)", "late_min=0.0)")]
items["a9"] = [E(P + "entry_tasks.py", '    return bool(_ABANDONED) and asyncio.current_task() in _ABANDONED', '    return False'),
    E(P + "entry_tasks.py", "        _ABANDONED.update(left)\n", "")]
items["a10"] = [E(P + "off_restore.py", "keys = before.keys() | held.writing.keys()  # a write in flight may not have armed yet", "keys = before.keys()")]
items["a11"] = [E(A, 'return _leased(inp, held, "space", now)', 'return "space"')]
O = (W / (P + "off_restore.py")).read_text()
items["n1"] = [E(P + "off_restore.py", block("    held = await _armed_record(hass, entry)\n    done = asyncio.Event()", "async def in_flight(", O), "    yield\n\n\n")]
items["n2"] = [E(A, """    configured = EntryConfig.from_mapping(inp.config).heat_pump_switch_entity
    return not configured or supply_settled(supply_switch(inp), supply_on(inp), now)""", "    return True")]
items["n3"] = [E(P + "entry_tasks.py", "        await landed\n        if self._ended:", "        asyncio.ensure_future(landed)\n        if self._ended:")]
items["p1"] = [E(A, """        return None
    experiment = _experiment_kw(inp)
""", """        return None
    if getattr(inp.params, "dhw_enabled", False) and inp.mode == MODE_ECONOMY:
        return _planned_duty(coord, replace(inp, mode=MODE_AUTO), now)
    experiment = _experiment_kw(inp)
""")]
for k, v in items.items():
    pathlib.Path(f"{k}.py-patch.json").write_text(json.dumps(v[0] if len(v) == 1 else v, indent=1))
