"""mutlist.py: each clause of the cure taken out by hand, the cut checks run on it (tree mut)."""
import os, shutil, subprocess, sys
W = "."; P = "custom_components/heatpump_optimizer/"
PA, CO, PM, LL, FC = P + "pump_arbiter.py", P + "coordinator.py", P + "pump_mode.py", P + "log_latch.py", P + "freq_control.py"
TWO = 'return single.get(books, ""), shown or serves, serves'
ASK = 'if step and {pump, serves} - {"", step} and not holds(coord.entry, "arbiter_write:mode"):'
LAST = "return hz if step == duty else self.last_due.get(duty)"
M = [
 ("the served duty first", PA, TWO, 'return single.get(books, ""), serves or shown, serves'),
 ("shown only", PA, TWO, 'return single.get(books, ""), shown, serves'),
 ("no pass first", PA, ASK, "if False:"),
 ("no pass for the one served", PA, 'if step and {pump, serves} - {"", step}', 'if step and {pump} - {"", step}'),
 ("a pass though the call fails", PA, ' and not holds(coord.entry, "arbiter_write:mode"):', ":"),
 ("always a pass", PA, 'if step and {pump, serves} - {"", step} and not holds(', "if not holds("),
 ("no lead of the switch-on", PA, "        await _lead_mode(coord, True)\n        await apply(coord)\n", "        await apply(coord)\n"),
 ("the duties before the pass", PA, "    step, pump, _serves = _duties(coord, split, signals)\n    kw =", "    kw ="),
 ("never told apart", PA, "return kw, pump or step, step or pump", "return kw, step or pump, step or pump"),
 ("no cure in served_kw", PA, "return 0.0 if barred(coord, split, signals) else _served_split_kw(", "return _served_split_kw("),
 ("never barred", PA, "return (step or pump) != (pump or step)", "return False"),
 ("no retry", CO, "return barred  # True", "return False  # True"),
 ("always owed", CO, "return barred  # True", "return True  # True"),
 ("no retry within the limit", CO, "return barred or target != self._freq_watchdog.commanded", "return target != self._freq_watchdog.commanded"),
 ("no retry after the same value", CO, "                return barred\n", "                return False\n"),
 ("no retry after a write", CO, "target, entity_id)\n        return barred\n", "target, entity_id)\n        return False\n"),
 ("no look each minute", PA, " or held.step_pending or wiring.kept():", " or held.step_pending:"),
 ("no look in a sweep", PA, "(cuts or late and step_gate(replace(inp, action={}), now))", "cuts"),
 ("a look on an old plan", PA, "(cuts or late and step_gate(replace(inp, action={}), now))", "(cuts or late)"),
 ("every minute of a sweep", PA, "(cuts or late and step_gate(", "(cuts or step_gate("),
 ("no retry in a sweep", PA, "held.step_pending or wiring.kept()\n    run", "wiring.kept()\n    run"),
 ("a sweep cut away", PA, "if run is not None and cuts and held.step_cut", "if run is not None and held.step_cut"),
 ("a look on observe too", CO, "lambda: self._freq_mode() == FREQ_MODE_CONTROL\n            and pump_arbiter.barred(", "lambda: pump_arbiter.barred("),
 ("no value kept", FC, "            self.last_due[step] = hz\n", "            pass\n"),
 ("kept by the pump's duty", FC, "            self.last_due[step] = hz\n", "            self.last_due[duty] = hz\n"),
 ("no correction", FC, LAST, "return hz if step == duty else None"),
 ("the step's all the same", FC, LAST, "return hz"),
 ("frost clause", PA, "served = None if held.frost_holding else _leased(", "served = _leased("),
 ("frost lets all through", PA, "if not _controls(booked) or held.step_cut", "if not _controls(booked) or held.frost_holding or held.step_cut"),
 ("step_cut clause", PA, " or held.step_cut not in (None, plan_step_start(now)):", ":"),
 ("step_cut None", PA, "held.step_cut not in (None, plan_step_start(now))", "held.step_cut != plan_step_start(now)"),
 ("controls clause", PA, "if not _controls(booked) or held.step_cut not", "if held.step_cut not"),
 ("live held", PA, "inp, copy.copy(held), _served(", "inp, held, _served("),
 ("live rec", PA, "now, copy.copy(rec)), now)", "now, rec), now)"),
 ("dropped run", PA, "split[1] if inp is booked else 0.0\n    books", "split[1]\n    books"),
 ("swapped", PA, "{(True, False): pump_mode.MODE_HEAT, (False, True): pump_mode.MODE_DHW}", "{(True, False): pump_mode.MODE_DHW, (False, True): pump_mode.MODE_HEAT}"),
 ("no floor", PA, 'floor, dhw = getattr(inp.plan, "duty_floor_kw", None), ', "floor, dhw = None, "),
 ("rec dropped in _served", PA, "_share(coord, inp, duty, now, rec), now)", "_share(coord, inp, duty, now), now)"),
 ("rec dropped in _share", PA, "rec or duty_switch.record_for(coord), inp.plan, i", "duty_switch.record_for(coord), inp.plan, i"),
 ("not strict", PA, "signals, strict=True)", "signals)"),
 ("both counted as one", PA, "(key if key and key in single.values()", "(key if key or key in single.values()"),
 ("no last reading", PM, 'return live if live.known else getattr(signals, "mode", live)', "return live"),
 ("always the last reading", PM, 'return live if live.known else getattr(signals, "mode", live)', 'return getattr(signals, "mode", live)'),
 ("strict for a declared word", PM, "strict=strict and not declares_current_option(state))\n    return live", "strict=strict)\n    return live"),
]
T = W + "/mut"
env = {**os.environ, "PYTHONPATH": f"{T}/tests:{T}/tests/hastub:{T}/custom_components", "PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}


def run():
    g = subprocess.run([sys.executable, W + "/out/cut_mut.py"], cwd=T, env=env, capture_output=True, text=True, timeout=900)
    return g.returncode, [l.strip()[:70] for l in g.stdout.splitlines() if "FAIL " in l], g.stderr.strip().splitlines()[-1:]


shutil.copy(W + "/out/cut.py", W + "/out/cut_mut.py")
shutil.rmtree(T + "/tests"); shutil.copytree(W + "/new/tests", T + "/tests")
SRC = {f: open(f"{W}/new/{f}").read() for f in (PA, CO, PM, LL, FC)}
for f, s in SRC.items():
    open(f"{T}/{f}", "w").write(s)
print("control", run(), flush=True)
for name, f, a, b in M:
    if sys.argv[1:] and name not in sys.argv[1:]:
        continue
    s = SRC[f]
    if s.count(a) != 1:
        print(f"{name:28s} NOT APPLIED {s.count(a)}", flush=True)
        continue
    open(f"{T}/{f}", "w").write(s.replace(a, b))
    rc, fails, err = run()
    print(f"{name:28s} {'killed' if rc else 'SURVIVED'} {len(fails)} {fails} {err if rc and not fails else ''}", flush=True)
    open(f"{T}/{f}", "w").write(s)
