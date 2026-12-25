import json, re
from pathlib import Path
R = Path("A4/wt2"); P = "custom_components/heatpump_optimizer/"; O = Path("A4/exp/e2")
def src(f): return (R/P/f).read_text()
def between(f, start, end):
    t = src(f); a = t.index(start); b = t.index(end, a); return t[a:b]
def item(f, old, new):
    assert src(f).count(old) == 1, (f, old, src(f).count(old)); return {"file": P+f, "old": old, "new": new}
def sub(f, block, *pairs):
    new = block
    for a, b in pairs:
        assert new.count(a) == 1, (f, a, new.count(a)); new = new.replace(a, b)
    return item(f, block, new)
def save(i, data): (O/f"{i}.py-patch.json").write_text(json.dumps(data, indent=1))

be = between("store.py", "def _bound_epoch(", "class Domain(NamedTuple):")
str_arm = between("store.py", "    if isinstance(value, str):\n        # ``ABSURD``'s own width", "    if not isinstance(value, (int, float))")
save("b1", [sub("store.py", be, (str_arm, "")),
    item("store.py", '    "draw/map_rows/start_min": Domain("text", null=True, epoch_s=60.0),\n', "")])

ld = "                if self.bounded and _saved_back(_where(self), data, self.bounded):\n"
save("b2", [item("store.py", ld, "                if self.bounded:\n"),
    item("store.py", between("store.py", "def _saved_back(", "def quarantines("), "")])

save("b3", [item("store.py", between("store.py", "def _incomplete(", "def admitted("), ""),
    item("store.py", "    return (all(_declared(d, v, k) for _p, k, d, v in stored_fields(name, payload))\n            and not _incomplete(_tries().get(name, {}), payload))\n",
         "    return all(_declared(d, v, k) for _p, k, d, v in stored_fields(name, payload))\n")])

# b4: one finite check inside one helper the four conversions return through
helper = 'def _finite(value: float) -> float | None:\n    return value if math.isfinite(value) else None\n\n\ndef normalize_power_kw('
save("b4", [item("inputs.py", "def normalize_power_kw(", helper),
    item("inputs.py", "        return None\n    return value * factor\n\n\ndef normalize_flow_kg_s", "        return None\n    return _finite(value * factor)\n\n\ndef normalize_flow_kg_s"),
    item("inputs.py", "    return None if factor is None else value * factor\n", "    return None if factor is None else _finite(value * factor)\n"),
    item("inputs.py", "    offset, factor = spec\n    return (value + offset) * factor\n", "    offset, factor = spec\n    return _finite((value + offset) * factor)\n"),
    item("inputs.py", "        return None\n    return value * factor\n\n\ndef state_unit", "        return None\n    return _finite(value * factor)\n\n\ndef state_unit"),
    item("inputs.py", "        return value * per_kwh / 100.0\n", "        return _finite(value * per_kwh / 100.0)\n"),
    item("inputs.py", "    return value * per_kwh if major else None\n", "    return _finite(value * per_kwh) if major else None\n"),
    item("inputs.py", "    return converted if math.isfinite(converted) else None\n\n\ndef reading_price", "    return converted\n\n\ndef reading_price"),
    item("inputs.py", '        if not math.isfinite(converted):\n            raise ValueError(f"non-finite converted state {converted!r}")\n', ""),
    item("inputs.py", "        converted = normalize_power_kw(reading.value, state_unit(state))\n        if converted is None or not math.isfinite(converted):\n            reading.value = None\n            _set_problem(reading, \"unknown_unit\" if converted is None else \"not_numeric\")\n",
         "        converted = normalize_power_kw(reading.value, state_unit(state))\n        if converted is None:\n            reading.value = None\n            _set_problem(reading, \"unknown_unit\")\n"),
    item("inputs.py", '        if converted is None or not math.isfinite(converted) or converted < 0.0:\n            reading.value = None\n            problem = "unknown_unit" if converted is None else "not_numeric" if not math.isfinite(converted) else "implausible"\n',
         '        if converted is None or converted < 0.0:\n            reading.value = None\n            problem = "unknown_unit" if converted is None else "implausible"\n'),
])

save("b5", item("coordinator.py", "        if self._mode not in SOLVING_MODES or _interval_in_force(self) != ctx._config.optimization_interval:\n",
                "        if self._mode not in SOLVING_MODES:\n"))
b6 = between("coordinator.py", "            if not cop_curve_dhw and heat_energy.dhw_share(", "        return None\n    def _input_health_view")
save("b6", item("coordinator.py", b6, "            self._fold_capacity_envelope(float(observed_cop), heat_kw)\n"))
(O/"b6arm.json").write_text(json.dumps(item("coordinator.py", b6, "            if not cop_curve_dhw:\n                self._fold_capacity_envelope(float(observed_cop), heat_kw)\n")))

fr = between("worker_pipe.py", "    deadline = time.monotonic() + timeout_s\n    left_bytes", "    def readline()")
chk = between("worker_pipe.py", "        # Refused on the size asked for", "        chunks: list[bytes] = []")
save("b7", [sub("worker_pipe.py", fr, ("    left_bytes = REPLY_FRAME_MAX_BYTES\n", ""), ("        nonlocal left_bytes\n", ""), (chk, "")),
    item("worker_pipe.py", between("worker_pipe.py", "# The most the reply frame may carry", "\n\nclass ProcessWorkerUnavailable"), "")])

def arm(f, old, new): return item(f, old, new)
b9 = [
 arm("coordinator.py", "priced[2], priced[3] if len(priced) > 3 else _EMPTY_FLOAT\n", "priced[2], priced[3]\n"),
 arm("coordinator.py", "    r = reader if reader is not None else entry_reader(hass, EntryConfig.from_mapping({}), now=dt_util.utcnow)\n    reading = r.read(CONF_DHW_INLET_ENTITY", "    r = reader\n    reading = r.read(CONF_DHW_INLET_ENTITY"),
 arm("coordinator.py", "        reader = reader if reader is not None else _live_reader(self)\n        # The probes alone", "        # The probes alone"),
 arm("coordinator.py", "        first = None if midnight is None else utc_shift(midnight, timedelta(minutes=step_offset * PLAN_STEP_MINUTES))\n        self._pv_surplus = (first, surplus)", "        first = utc_shift(midnight, timedelta(minutes=step_offset * PLAN_STEP_MINUTES))\n        self._pv_surplus = (first, surplus)"),
 arm("coordinator.py", "        live = reading_price(_live_reader(self).read(CONF_PV_EXPORT_PRICE_ENTITY)) if chosen else None\n", "        live = reading_price(_live_reader(self).read(CONF_PV_EXPORT_PRICE_ENTITY))\n"),
 arm("coordinator.py", "            fraction = part.hours / elapsed_hours if len(parts) > 1 else 1.0\n", "            fraction = part.hours / elapsed_hours\n"),
 arm("coordinator.py", "        snap = snapshot if snapshot is not None else _capture_whatif(self, horizon)\n        scratch_config", "        snap = snapshot\n        scratch_config"),
 arm("pump_arbiter.py", "    return (False, False) if coord is None else boost.blocks(boost.held_for(coord), now)\n", "    return boost.blocks(boost.held_for(coord), now)\n"),
 arm("pump_arbiter.py", '        return None if raw is None else parse_bool(raw)\n', '        return parse_bool(raw)\n'),
 arm("freq_control.py", "    r = reader if reader is not None else InputReader(\n        StateLookupHass(get_state),\n        {CONF_COMPRESSOR_FREQ_ENTITY: number_id},\n    )\n", "    r = reader\n"),
]
# the chosen-unused local of the pv arm goes with it
b9[4] = arm("coordinator.py", "        chosen = getattr(self, \"_ctx\", self)._config.pv_export_price_entity\n        live = reading_price(_live_reader(self).read(CONF_PV_EXPORT_PRICE_ENTITY)) if chosen else None\n",
            "        live = reading_price(_live_reader(self).read(CONF_PV_EXPORT_PRICE_ENTITY))\n")
save("b9", b9)

save("b10", [item("coordinator.py", between("coordinator.py", "def _longest_h(", "def _interval_in_force("), 
   "def _longest_h(coord: Any, floor: float = HOUSE_LOSS_MAX_SAMPLE_HOURS) -> float:\n    \"\"\"The longest gap that is still one cycle: the fixed limit.\"\"\"\n    return floor\n\n\n")])


S="store.py"
m1=[item(S, src(S)[src(S).index("#: Store keys whose owner's last load was cancelled"):src(S).index("_UNREAD: dict[str, str] = {}\n")+len("_UNREAD: dict[str, str] = {}\n")], ""),
    item(S, between(S, "def _unread_text(", "#: No writer stores a number this large"), "")]
load = between(S, "    async def async_load(self) -> _StorePayload | None:", "    async def async_peek(")
new = load
new = new.replace("                _UNREAD.pop(self._store_key, None)\n", "")
a = new.index("                log_held(self._issue_hass, f\"store_unread_{self._store_key}\", False)\n")
new = new.replace("                log_held(self._issue_hass, f\"store_unread_{self._store_key}\", False)\n", "")
a = new.index("            except NotImplementedError:"); b = new.index("            except _DOWNGRADE:")
assert b < a
new = new[:a]
m1.append(item(S, load, new + "\n"))
m1.append(item(S, between(S, "            if self._store_key in _UNREAD:  # said already", '            _LOGGER.debug("%s: a newer release'), ""))
m1.append(item(S, "        return self._store_key in _NEWER_ON_DISK or self._store_key in _UNREAD\n", "        return self._store_key in _NEWER_ON_DISK\n"))
m1.append(item(S, "        _UNREAD.pop(self._store_key, None)\n        await self.async_save(data)\n", "        await self.async_save(data)\n"))
save("m1", m1)
sj = between("worker_pipe.py", "    try:\n        fd = stream.fileno()", "def frame_reader(")
save("m2", [item("worker_pipe.py", sj, "    stream.write(job)\n    stream.flush()\n\n\n"),
    item("worker_pipe.py", "from os import write as _write_fd  # a pipe descriptor, no actuator: P11 joins an untyped ``.write`` by name\n", "")])
save("m3", item("coordinator.py", '            elif not covers_now(payload, dt_util.now(), dt_util.as_local):\n                self._tibber_fetch_failed(PriceFailure("Price feed covers no step at now"))\n', ""))
