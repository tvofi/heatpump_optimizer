"""The reviewer's own mutants of the changed rules: tests/features_actuation.py is run once up to the section of this
change, then forked per mutant; each fork swaps one function's code and runs the section. Run from the tree's root.
mutants.py <log folder> [parallel]"""
import os, sys, types, time
sys.path[:0] = [os.path.join(os.getcwd(), "tests")]
OUT, PAR = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2
sys.argv = ["tests/features_actuation.py"]
PKG = "custom_components/heatpump_optimizer/"
M = [  # name, file, old, new
 ("null", "off_restore.py", "", ""),
 ("rename-while-old-stands", "off_restore.py", "or hass.states.get(hold.entity_id) is not None:", "or False:"),
 ("rename-ignores-registry", "off_restore.py", "return now == hold.registry_id if now and hold.registry_id else _shows", "return False if now and hold.registry_id else _shows"),
 ("rename-registry-any", "off_restore.py", "return now == hold.registry_id if now", "return True if now"),
 ("follow-keeps-old-registry-id", "off_restore.py", "hold.registry_id, moved = _registry_id(hass, hold.entity_id), True", "moved = True"),
 ("cycle-does-not-follow", "off_restore.py", "    if held.left and _follow(hass, held, config):\n        await _save(held)\n    if off:", "    if off:"),
 ("cycle-not-held-by-fault", "off_restore.py", "    if fault_hold.held(entry):\n        return 0\n", ""),
 ("cycle-forgets-not-ours", "off_restore.py", "only = _not_ours(held, config) | {k", "only = {k"),
 ("owe-no-issue", "off_restore.py", "    if now - hold.owed_since < OWED_FOR:\n        return False\n", "    return False\n"),
 ("owe-ends-held-too", "off_restore.py", "    return held.armed.get(key) is not hold\n", "    return True\n"),
 ("back-to-ignored", "off_restore.py", "    if restorer.back_to is not None and (now", "    if False and (now"),
 ("leave-fixed-same-entity", "off_restore.py", "owed = hold.before is not None and not (hold.fixed and hold.entity_id == restorer.entity_id)", "owed = hold.before is not None"),
 ("unload-timer-not-stopped", "off_restore.py", "still=lambda: held.later is mine)", "still=lambda: True)"),
 ("unload-no-second-timer", "off_restore.py", "            _end_grace(held)\n            _later()", "            _end_grace(held)"),
 ("doubt-not-saved", "off_restore.py", "    if was is not None and was == hold.before:\n        await _save(held)", "    pass"),
 ("landed-not-saved", "off_restore.py", "        hold.written = value\n        await _save(held)", "        hold.written = value"),
 ("remove-forgets-left", "off_restore.py", " or (held.left and reason == REMOVE)", ""),
 ("supply-blocked-in-cooling", "pump_arbiter.py", "return reason == off_restore.COOLING and coord is not None and", "return False and"),
 ("row-fault-not-waited", "pump_arbiter.py", "    if reason != off_restore.OFF and fault_hold.stands(entry, hass, config):\n        return True\n", ""),
 ("row-off-waits-for-fault", "pump_arbiter.py", "    if reason != off_restore.OFF and fault_hold.stands", "    if fault_hold.stands"),
 ("row-not-waiting-for-power", "pump_arbiter.py", "and _supply_reads(hass, config) is False", "and False"),
 ("silent-ours-without-windows", "pump_arbiter.py", "ours=duty_mode(config) == DUTY_CONTROL and (not silent or bool(", "ours=duty_mode(config) == DUTY_CONTROL and (True or bool("),
 ("slot-restored-any-entity", "pump_arbiter.py", "or _slot_entity((inp := coord.arbiter_inputs()).config, slot) != entity:", "or (inp := coord.arbiter_inputs()) is None:"),
 ("recorded-any-entity", "pump_arbiter.py", "if held is not None and named(", "if held is not None and (True or named)("),
 ("space-edit-after-raise", "pump_arbiter.py", "                held.space_before = None  # a call", "                pass  # a call"),
 ("everyday-with-disinfection", "pump_arbiter.py", "return dhw_step_target_c(inp.params, False, ", "return dhw_step_target_c(inp.params, inp.disinfecting, "),
 ("standdown-not-returned", "coordinator.py", "    if coord._freq_fallback and not fault_hold.held(coord.entry):", "    if False:"),
 ("standdown-into-a-fault", "coordinator.py", "    if coord._freq_fallback and not fault_hold.held(coord.entry):", "    if coord._freq_fallback:"),
 ("watchdog-under-a-fault", "coordinator.py", " and not fault_hold.held(self.entry)\n            )\n            if self._freq_watchdog", "\n            )\n            if self._freq_watchdog"),
 ("disinfection-withdrawn", "disinfection.py", '        if not await self._write(entity_id, "turn_on"):\n            return False', '        if not await self._write(entity_id, "turn_on"):\n            self.owned.remove(entity_id)\n            return False'),
 ("fault-not-read-unloaded", "fault_hold.py", "    return held(entry) or cfg.fault_hold and", "    return held(entry) or False and"),
 ("migrated-sensor-mode", "hold_migration.py", 'return entity if entity and entity.partition(".")[0] not in ("sensor", "binary_sensor") else None', "return entity or None"),
 ("migrated-mode-not-rested", "hold_migration.py", 'return {"mode": pump_mode.MODE_HEAT_DHW if offered else None,', 'return {"mode": None,'),
 ("migrated-own-silent-lost", "hold_migration.py", "| {slot: value for slot, value in before.items() if writable(slot, value)}", ""),
]


def codes(ns_or_cls, prefix=""):
    for name, v in list(vars(ns_or_cls).items()):
        f = getattr(v, "__wrapped__", v)
        if isinstance(f, types.FunctionType): yield prefix + name, f
        elif isinstance(v, type) and v.__module__ == getattr(ns_or_cls, "__name__", None): yield from codes(v, prefix + name + ".")


def swap(file, old, new):
    import importlib
    mod = importlib.import_module("heatpump_optimizer." + file[:-3])
    src = open(PKG + file).read()
    assert src.count(old) >= 1, "not found"
    assert src.count(old) == 1, f"{src.count(old)} matches"
    def tree(code, at=""):
        for c in code.co_consts:
            if isinstance(c, types.CodeType):
                yield at + c.co_name, c; yield from tree(c, at + c.co_name + ".")
    a = dict(tree(compile(src, file, "exec"))); b = dict(tree(compile(src.replace(old, new), file, "exec")))
    live = dict(codes(mod)); n = []
    for name, f in live.items():
        if name in a and name in b and (a[name].co_code, a[name].co_consts.__repr__(), a[name].co_names) != (b[name].co_code, b[name].co_consts.__repr__(), b[name].co_names) :
            inner = [x for x in live if x.startswith(name + ".")]
            f.__code__ = b[name]; n.append(name)
    assert n, "nothing swapped"
    return n


src = open("tests/features_actuation.py").read()
cut = src.index('R.section("R13-SEAM-HOLD-LEDGER')
g = {"__name__": "__main__", "__file__": os.path.abspath("tests/features_actuation.py")}
t = time.time()
exec(compile(src[:cut], "tests/features_actuation.py", "exec"), g)
print(f"prefix {time.time() - t:.0f} s", flush=True)
rest = compile("\n" * src[:cut].count("\n") + src[cut:], "tests/features_actuation.py", "exec")
running, todo = {}, list(M)
def reap():
    pid, _ = os.wait(); name, start = running.pop(pid)
    log = open(f"{OUT}/mut-{name}.txt", errors="replace").read()
    bad = [l[7:130].strip() for l in log.splitlines() if l.startswith("  FAIL")]
    print(f"MUTANT {name}: {'KILLED by ' + str(len(bad)) + ': ' + bad[0] if bad else ('BROKEN ' + log[-200:] if 'SWAP-ERROR' in log or 'Traceback (most recent call last):' in log[-3000:] and 'AssertionError' in log[-400:] else 'survives')} ({time.time() - start:.0f} s)", flush=True)
while todo or running:
    while todo and len(running) < PAR:
        name, file, old, new = todo.pop(0)
        sys.stdout.flush(); pid = os.fork()
        if pid == 0:
            fd = os.open(f"{OUT}/mut-{name}.txt", os.O_WRONLY | os.O_CREAT | os.O_TRUNC); os.dup2(fd, 1); os.dup2(fd, 2)
            try:
                if name != "null": print("swapped", swap(file, old, new))
            except BaseException as e:
                print("SWAP-ERROR", e, flush=True); os._exit(3)
            try: exec(rest, g)
            except BaseException as e: print("END", repr(e)[:200])
            sys.stdout.flush(); os._exit(0)
        running[pid] = (name, time.time())
    reap()
print("DONE", flush=True)
