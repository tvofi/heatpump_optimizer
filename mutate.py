"""Do the record's own checks see a wrong line? One copy of the tree a mutant, the record's part of tests/features_surface.py run in it.

python3 mutate.py <tree> <work folder> [--gate N] [name ...]   --gate: start a mutant only while the load is under N
"""
import ast, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

P = "custom_components/heatpump_optimizer/"
D, C, B, L, I, G = (P + n + ".py" for n in ("day_record", "coordinator", "debugger", "ledger", "__init__", "running_signal"))
MUTANTS = {
    # two weeks, and what a stop or a pause leaves
    "thirteen days": (D, "QUARTERS = 14 * 24", "QUARTERS = 13 * 24"),
    "a save in twelve hours": (D, "SAVE_EVERY = 6 *", "SAVE_EVERY = 12 *"),
    "a save in three hours": (D, "SAVE_EVERY = 6 *", "SAVE_EVERY = 3 *"),
    "held for four hours": (D, "HELD_MAX_S = 3 *", "HELD_MAX_S = 4 *"),
    # the ring
    "begin blanks nothing": (D, "                cells[q % QUARTERS] = NONE\n            self.cells[\"lap\"]", "                pass\n            self.cells[\"lap\"]"),
    "begin leaves it closed": (D, "            self.open.add(q)\n", ""),
    "begin blanks an open one": (D, "        if q not in self.open:\n            for cells", "        if True:\n            for cells"),
    "the lap not looked at": (D, "return self.cells[\"lap\"][q % QUARTERS] == q // QUARTERS", "return self.cells[\"lap\"][q % QUARTERS] != NONE"),
    "no bounds": (D, "if value is None or not lo <= (units := value * scale) <= hi:", "if value is None or (units := value * scale) != units:"),
    "a sum replaces": (D, "(held if add and held != NONE else 0)", "0"),
    "sum not clamped": (D, "max(lo, min(hi, round(units) + (held if add and held != NONE else 0)))", "round(units) + (held if add and held != NONE else 0)"),
    "stretches not summed": (D, "held[action] = held.get(action, 0.0) + seconds", "held[action] = seconds"),
    "the last of equals": (D, "return all(held[action] > s for", "return all(held[action] >= s for"),
    "codes without end": (D, "            if len(self.codes) > COLUMNS[\"mode\"][2]:\n                return None\n", ""),
    "a gap's quarters without end": (D, "    start = max(start, end - QUARTERS * STEP_S)\n", ""),
    "the run replaces": (D, "self.ring.put(\"on\", q, seconds * on, add=True)", "self.ring.put(\"on\", q, seconds * on)"),
    "an old reason stays": (D, "                self.ring.cells[name][q % QUARTERS] = NONE\n                self.ring.put(name, q, self.ring.code(code))", "                self.ring.put(name, q, self.ring.code(code))"),
    # the settlement
    "always measured": (D, "sample.actual_power_kw is not None, parts", "True, parts"),
    "a bad one met twice": (D, "self._settle(*self.settled.popleft())", "self._settle(*self.settled[0]); self.settled.popleft()"),
    "water for space": (D, "((\"space\", kwh * (1.0 - share)), (\"dhw\", kwh * share)", "((\"space\", kwh * share), (\"dhw\", kwh * (1.0 - share))"),
    "cost at the market's price": (D, "priced = SettledPart(when, piece.hours, piece.spot, piece.fee, None, (piece,)).priced()", "priced = SettledPart(when, piece.hours, piece.spot, 0.0, None, (piece,)).priced()"),
    "no price for what is sold": (D, "paid = drawn(priced, export_price, kw)[0]", "paid = drawn(priced, None, kw)[0]"),
    "the end a second late": (D, "- 1.0 for at, p, _ in pieces) // STEP_S)", "+ 1.0 for at, p, _ in pieces) // STEP_S)"),
    "no quarter left open": (D, "self.ring.open &= {end, int(self.run.at // STEP_S)}", "self.ring.open = set()"),
    "all quarters left open": (D, "        self.ring.open &= {end, int(self.run.at // STEP_S)}\n", ""),
    "only the last left open": (D, "self.ring.open &= {end, int(self.run.at // STEP_S)}", "self.ring.open &= {end}"),
    "only the pending change's left open": (D, "self.ring.open &= {end, int(self.run.at // STEP_S)}", "self.ring.open &= {int(self.run.at // STEP_S)}"),
    "slivers": (D, "round(at + piece.hours * 3600.0, 3)", "at + piece.hours * 3600.0"),
    "a pending change credited to now": (G, "return now if pending is None else pending[1], sig.tracker.settled", "return now, sig.tracker.settled"),
    "the pending class credited": (G, "return now if pending is None else pending[1], sig.tracker.settled", "return now if pending is None else pending[1], sig.tracker.settled if pending is None else pending[0]"),
    # what waits
    "a closed row written over": (D, "if q <= end and (q in self.ring.open or not self.ring.has(q)):", "if q <= end:"),
    "only open rows": (D, "if q <= end and (q in self.ring.open or not self.ring.has(q)):", "if q <= end and q in self.ring.open:"),
    "what came early is lost": (D, "            elif q == end + 1 or self.settled:\n                kept.append((q, write, seconds, value))\n", ""),
    "what came early stays for ever": (D, "            elif q == end + 1 or self.settled:\n", "            elif q > end:\n"),
    "the action's stretch not credited": (D, "        self.note_action(None, now)\n\n    def close", "\n    def close"),
    "a stop credits no run": (D, "        self.credit(now, run)\n", "        self.note_action(None, now)\n"),
    "a stop names no last quarter": (D, "        self.ring.last = int((now.timestamp() - 1.0) // STEP_S)\n", ""),
    "a stop writes nothing that waited": (D, "        self._take_waiting(self.ring.last)\n", ""),
    # the file
    "another quarter's tally": (D, "for action, s in held.items()] if q == ring.last else []", "for action, s in held.items()]"),
    "no tally in the file": (D, "        ring.tally = (ring.last, _tally(doc.get(\"tally\"), ring.codes))\n", ""),
    "a read row is closed": (D, "        ring.open = {ring.last}\n", ""),
    "a last that is true": (D, "if type(last) is int:", "if isinstance(last, int):"),
    "a last with no row": (D, "    if ring.has(ring.last):\n", "    if True:\n"),
    "a last below nought": (D, "ring.last = max(0, last)", "ring.last = last"),
    "old rows written": (D, "in ring.recent().cells.items()", "in ring.cells.items()"),
    "old rows read back": (D, "        ring = ring.recent()\n", ""),
    "one old row too many": (D, "> self.last - QUARTERS for", ">= self.last - QUARTERS for"),
    "one row too few": (D, "> self.last - QUARTERS for", "> self.last - QUARTERS + 1 for"),
    "written after a removal": (D, "if rec.loaded and not rec.removed and await", "if rec.loaded and await"),
    "the removal not marked": (D, "            record_of(coord).removed = True\n", "            pass\n"),
    "a late read writes over": (D, "    if not rec.loaded:  # an overlapping", "    if True:  # an overlapping"),
    "a save not remembered": (D, "        rec.saved_at = rec.ring.last\n", "        pass\n"),
    "a clock set back never saves": (D, "if not 0 <= rec.ring.last - rec.saved_at < SAVE_EVERY:", "if rec.ring.last - rec.saved_at >= SAVE_EVERY:"),
    "a stop saves nothing": (D, "running_signal.held_until(running_signal.signal_for(coord), now))\n        await _persist(rec)\n", "running_signal.held_until(running_signal.signal_for(coord), now))\n"),
    "a stop closes nothing": (D, "        hear(coord, DayRecord.close, now, running_signal.held_until(running_signal.signal_for(coord), now))\n", ""),
    "an unread file unsaid": (D, "        log_held(rec.store, \"load_the_day_record\", True, \"Could not read the day record, and no save is made until it reads: %s\", err)\n", ""),
    "a fault in the credit stops the step": (D, "    hear(coord, DayRecord.credit, now, running_signal.held_until(running_signal.signal_for(coord), now))\n    if not rec.loaded:", "    rec.credit(now, running_signal.held_until(running_signal.signal_for(coord), now))\n    if not rec.loaded:"),
    "no listener for the stop": (D, "        coord.entry.async_on_unload(coord.hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _stop))\n", ""),
    "the runs not heard": (D, "        running_signal.subscribe(running_signal.signal_for(coord), partial(hear, coord, DayRecord.note_run))\n", ""),
    "a fault reaches its teller": (D, "    except Exception as err:  # noqa: BLE001 - the record only listens", "    except ZeroDivisionError as err:  # noqa: BLE001 - the record only listens"),
    "a removal leaves the file": (D, "        await _new_record(hass, entry.entry_id).store.async_remove()\n", "        pass\n"),
    "a removal that fails raises": (D, "    except Exception as err:  # noqa: BLE001 - a removal goes through", "    except ZeroDivisionError as err:  # noqa: BLE001 - a removal goes through"),
    # those who tell it
    "no action told": (C, "        day_record.hear(self, day_record.DayRecord.note_action, action, dt_util.now())\n", ""),
    "no settlement told": (C, "        day_record.hear(self, day_record.DayRecord.note_settled, sample, parts, metered, pending.get(\"pv_export_price\"), _live_reader(self))\n", ""),
    "no step in the cycle": (C, "            await _best_effort_cycle_step(lambda: day_record.async_note_cycle(self, dt_util.now()), \"Day record skipped: %s\", hass=self.hass)\n", ""),
    "in the debug bundle": (B, "WITHHELD = frozenset({\"day_record\"})", "WITHHELD = frozenset()"),
    "a piece starts an hour late": (L, "spot, fee, scenario, surplus, when)))", "spot, fee, scenario, surplus, utc_shift(when, timedelta(hours=1)))))"),
    "not saved at an unload": (I, "for record in (\"room_record\", \"day_record\"):", "for record in (\"room_record\",):"),
    "not forgotten at a removal": (I, "    await (await _async_lazy(hass, \"day_record\")).async_forget(hass, entry)\n", ""),
}
PRELUDE = '''import asyncio as _asyncio, contextlib, json as _ss_json, sys
from datetime import datetime, timedelta, timezone
import harness
from harness import FakeState, Results
from homeassistant.util import dt as _ss_dt
from homeassistant.helpers import storage as _ss_storage
import heatpump_optimizer as _fl_integ
from heatpump_optimizer import store as _ss_store
R = Results("the day record")
'''


def own_checks(tree):
    """The record's part of the suite file, from its first import to the end."""
    text = open(os.path.join(tree, "tests/features_surface.py")).read()
    return PRELUDE + text[text.index("\n", text.index("# --- R13-DAY-RECORD")):]


def run(tree, script):
    env = {**os.environ, "PYTHONPATH": f"{tree}/tests:{tree}/tests/hastub", "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    try:
        done = subprocess.run(["nice", "-n", "5", sys.executable, script], cwd=tree, env=env, capture_output=True, text=True, timeout=400)
    except subprocess.TimeoutExpired:
        return ["timed out"]
    out = done.stdout + done.stderr
    bad = [line.strip()[:150] for line in out.splitlines() if re.match(r"\s*(\[?FAIL|not ok|x )", line)]
    if not bad and done.returncode:
        bad = ["raised: " + out.strip().splitlines()[-1][:150]]
    return bad


def one(job):
    tree, work, name, gate = job
    while gate and os.getloadavg()[0] >= gate:
        time.sleep(20)
    path, old, new = MUTANTS.get(name, (None, None, None))
    copy = os.path.join(work, re.sub(r"\W+", "_", name))
    shutil.rmtree(copy, ignore_errors=True)
    os.makedirs(copy)
    subprocess.run(["cp", "-al", f"{tree}/tests", f"{copy}/tests"], check=True)
    subprocess.run(["cp", "-a", f"{tree}/custom_components", f"{copy}/custom_components"], check=True)
    if path:
        text = open(f"{copy}/{path}").read()
        if text.count(old) != 1:
            shutil.rmtree(copy, ignore_errors=True)
            return name, None, f"its line stands {text.count(old)} times"
        text = text.replace(old, new)
        ast.parse(text)
        open(f"{copy}/{path}", "w").write(text)
    script = f"{copy}/own_checks.py"
    open(script, "w").write(own_checks(tree))
    bad = run(copy, script)
    shutil.rmtree(copy, ignore_errors=True)
    return name, bad, ""


if __name__ == "__main__":
    args = sys.argv[1:]
    gate = 0
    if "--gate" in args:
        i = args.index("--gate")
        gate = float(args[i + 1])
        del args[i:i + 2]
    tree, work, *names = args
    os.makedirs(work, exist_ok=True)
    jobs = [(os.path.abspath(tree), os.path.abspath(work), n, gate) for n in (names or ["no change", *MUTANTS])]
    with ThreadPoolExecutor(2) as pool:
        for name, bad, why in pool.map(one, jobs):
            print(f"{name}: " + (why if bad is None else "no check sees it" if not bad else f"seen by {len(bad)}: {bad[0]}"), flush=True)
