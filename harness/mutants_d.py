"""The reviewer's own mutants of the changed rules: tests/features_actuation.py is run once up to the section of this
change, then forked per mutant; each fork swaps one function's code and runs the section. Run from the tree's root.
mutants.py <log folder> [parallel]"""
import os, sys, types, time
sys.path[:0] = [os.path.join(os.getcwd(), "tests")]
OUT, PAR = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2
sys.argv = ["tests/features_actuation.py"]
PKG = "custom_components/heatpump_optimizer/"
M = [
 ("null", "off_restore.py", "", ""),
 ("rename-while-old-stands", "off_restore.py", "or hass.states.get(hold.entity_id) is not None:", "or False:"),
 ("follow-keeps-old-registry-id", "off_restore.py", "hold.registry_id, moved = _registry_id(hass, hold.entity_id), True", "moved = True"),
 ("unload-no-second-timer", "off_restore.py", "            _end_grace(held)\n            _later()", "            _end_grace(held)"),
 ("remove-forgets-left", "off_restore.py", " or (held.left and reason == REMOVE)", ""),
 ("row-off-waits-for-fault", "pump_arbiter.py", "    if reason != off_restore.OFF and fault_hold.stands", "    if fault_hold.stands"),
 ("slot-restored-any-entity", "pump_arbiter.py", "or _slot_entity((inp := coord.arbiter_inputs()).config, slot) != entity:", "or (inp := coord.arbiter_inputs()) is None:"),
 ("everyday-with-disinfection", "pump_arbiter.py", "return dhw_step_target_c(inp.params, False, ", "return dhw_step_target_c(inp.params, inp.disinfecting, "),
 ("identify-never", "off_restore.py", "        hold.registry_id = _registry_id(hass, hold.entity_id)\n    return any", "        pass\n    return any"),
 ("identify-not-left", "off_restore.py", "for hold in (*held.armed.values(), *(hold for _key, hold in held.left)) if hold.registry_id is None]", "for hold in held.armed.values() if hold.registry_id is None]"),
 ("identify-not-saved", "off_restore.py", "if _identify(hass, held) or older:", "if (_identify(hass, held), older)[1]:"),
 ("unknown-never-renamed", "off_restore.py", "return not (now or hold.registry_id) if hold.written is None", "return False if hold.written is None"),
 ("unknown-always-renamed", "off_restore.py", "return not (now or hold.registry_id) if hold.written is None", "return True if hold.written is None"),
 ("unknown-half-registry", "off_restore.py", "return not (now or hold.registry_id) if", "return not now if"),
 ("unknown-half-registry-2", "off_restore.py", "return not (now or hold.registry_id) if", "return not hold.registry_id if"),
 ("hung-not-last", "off_restore.py", "key=lambda k: k in held.writing):", "key=lambda k: 0):"),
 ("hung-first", "off_restore.py", "key=lambda k: k in held.writing):", "key=lambda k: k not in held.writing):"),
 ("fault-does-not-hold-the-cycle", "off_restore.py", "    if fault_hold.held(entry):\n        return 0\n", ""),
 ("standdown-faulted-ignored", "coordinator.py", "    if coord._freq_fallback and not faulted:", "    if coord._freq_fallback:"),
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
