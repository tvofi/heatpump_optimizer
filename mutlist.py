"""mutlist.py: each clause of the cure taken out by hand, the cut checks run on it (tree mut)."""
import os, shutil, subprocess, sys
W = os.getcwd()  # the folder that holds the trees; P = "custom_components/heatpump_optimizer/"
PA, CO, PM, LL = P + "pump_arbiter.py", P + "coordinator.py", P + "pump_mode.py", P + "log_latch.py"
BOTH = 'return books in (other.get(_mode_for(inp, served) or ""), other.get(shown.key or ""))'
M = [
 ("served only", PA, BOTH, 'return books == other.get(_mode_for(inp, served) or "")'),
 ("shown only", PA, BOTH, 'return books == other.get(shown.key or "")'),
 ("no pass first", PA, 'if barred(coord, split, signals) and not holds(coord.entry, "arbiter_write:mode"):', "if False:"),
 ("a pass though the call fails", PA, ' and not holds(coord.entry, "arbiter_write:mode"):', ":"),
 ("no lead of the switch-on", PA, "        await _lead_mode(coord, True)\n        await apply(coord)\n", "        await apply(coord)\n"),
 ("always a pass", PA, 'if barred(coord, split, signals) and not holds(', "if not holds("),
 ("lead_kw without the bar", PA, "        await apply(coord)\n    return served_kw(coord, split, signals)", "        await apply(coord)\n    return _served_split_kw(duty_switch.record_for(coord), boost.held_for(coord), coord.arbiter_inputs(), split, dt_util.now())"),
 ("no cure in served_kw", PA, "return 0.0 if barred(coord, split, signals) else _served_split_kw(", "return _served_split_kw("),
 ("no retry", CO, "return pump_arbiter.barred(self, split, self._pump_signals)  # True", "return False  # True"),
 ("always owed", CO, "return pump_arbiter.barred(self, split, self._pump_signals)  # True", "return True  # True"),
 ("frost clause", PA, "served = None if held.frost_holding else _leased(", "served = _leased("),
 ("frost lets all through", PA, "if not _controls(booked) or held.step_cut", "if not _controls(booked) or held.frost_holding or held.step_cut"),
 ("step_cut clause", PA, " or held.step_cut not in (None, plan_step_start(now)):", ":"),
 ("step_cut None", PA, "held.step_cut not in (None, plan_step_start(now))", "held.step_cut != plan_step_start(now)"),
 ("controls clause", PA, "if not _controls(booked) or held.step_cut not", "if held.step_cut not"),
 ("live held", PA, "inp, copy.copy(held), _served(", "inp, held, _served("),
 ("live rec", PA, "now, copy.copy(rec)), now)", "now, rec), now)"),
 ("dropped run", PA, "split[1] if inp is booked else 0.0\n    books", "split[1]\n    books"),
 ("shared step let through", PA, "return books in (", 'return step_duty(inp.plan, now) != "both" and books in ('),
 ("swapped", PA, "{pump_mode.MODE_DHW: (True, False), pump_mode.MODE_HEAT: (False, True)}", "{pump_mode.MODE_DHW: (False, True), pump_mode.MODE_HEAT: (True, False)}"),
 ("no floor", PA, 'floor, dhw = getattr(inp.plan, "duty_floor_kw", None), ', "floor, dhw = None, "),
 ("rec dropped in _served", PA, "_share(coord, inp, duty, now, rec), now)", "_share(coord, inp, duty, now), now)"),
 ("rec dropped in _share", PA, "rec or duty_switch.record_for(coord), inp.plan, i", "duty_switch.record_for(coord), inp.plan, i"),
 ("not strict", PA, "signals, strict=True)", "signals)"),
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
SRC = {f: open(f"{W}/new/{f}").read() for f in (PA, CO, PM, LL)}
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
