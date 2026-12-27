#!/usr/bin/env python3
"""R11-OWNER-COOLING-AUTORETURN: the mutation proof, one production predicate at a time.

Each mutant deletes or weakens one line of the cooling return
(``supply_hold.return_heating`` and its notices, ``supply_hold.supply_write``'s
order, ``pump_mode``'s write primitive and counterpart table, and the
coordinator's cycle call). It mutates a ``git archive`` copy of the tree at REF,
then runs ``tests/features_actuation.py``, the span's seam script. Printed per
mutant: KILLED with the failing check names, or SURVIVED. The baseline line
is the unmutated copy: 0 failing, or the run measures nothing. A mutant whose
text no longer matches exactly once exits 2 rather than run a vacuous mutant.

Command (repository root):
    python3 dev/audit/harnesses/r11_owner_cooling_autoreturn_mutants.py [REF]   # REF: HEAD
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile

P = "custom_components/heatpump_optimizer/"
SCRIPT = "tests/features_actuation.py"
SH, PM, CO = "supply_hold.py", "pump_mode.py", "coordinator.py"
CYCLE = ("        await supply_hold.cycle_pass(self.entry, pump_arbiter.state_for(self), self.arbiter_inputs(), "
         "self._pump_signals)  # before the read\n")
AFTER_READ = "        self._check_pump_mode_expired()\n"
M = [
 ("option guard", SH, "if not cfg.no_cooling_circuit or inp.mode", "if inp.mode"),
 ("Off guard", SH, "or inp.mode == MODE_OFF or inp.entry_released", "or inp.entry_released"),
 ("released guard", SH, "or inp.entry_released or not live.cooling", "or not live.cooling"),
 ("live-cooling guard", SH, "or not live.cooling:\n        return False", ":\n        return False"),
 ("writable-domain guard", SH, 'if entity.split(".", 1)[0] not in pump_mode.WRITABLE_DOMAINS or key is None', "if key is None"),
 ("no-heating-mode guard", SH, "or key is None \\", "or False \\"),
 ("cadence guard", SH, "or (last is not None and now - last < timedelta(minutes=RETRY_MINUTES)) or fault", "or fault"),
 ("fault consult", SH, " or fault_hold.consult(entry, inp, now):", ":"),
 ("notice echo-grace compare", SH, "now - last >= timedelta(seconds=ECHO_GRACE_S)", "now - last < timedelta(seconds=ECHO_GRACE_S)"),
 ("notice raise", SH, '        issues.set_issue(inp.hass, ISSUE_RETURN, True, placeholders={"mode": live.label})\n', ""),
 ("episode end clears the record", SH, "    if mode is None:\n        _end_return(held, inp)\n", ""),
 ("end clears the notice", SH, "        issues.clear_issue(inp.hass, ISSUE_RETURN)\n", "        pass\n"),
 ("cooling_asked on refusal with the option on", SH,
  "elif mode is not None and asks_heat and not held.cooling_asked:",
  "elif mode is not None and asks_heat and not held.cooling_asked"
  " and not EntryConfig.from_mapping(inp.config).no_cooling_circuit:"),
 ("ISSUE_COOLING suppressed with the option on", SH,
  "        if not EntryConfig.from_mapping(inp.config).no_cooling_circuit:\n", "        if True:\n"),
 ("gate return before its check", SH,
  "    await return_heating(entry, held, inp)\n    if note_cooling(held, inp, signals, on) is None and",
  "    if note_cooling(held, inp, signals, on) is None and"),
 ("cycle pass return", SH, "    await return_heating(entry, held, inp)\n    note_cooling(held, inp, signals)\n",
  "    note_cooling(held, inp, signals)\n"),
 ("counterpart order, Cooling", PM, "MODE_COOL: (MODE_HEAT, MODE_HEAT_DHW),", "MODE_COOL: (MODE_HEAT_DHW, MODE_HEAT),"),
 ("counterpart order, Cooling + DHW", PM, "MODE_COOL_DHW: (MODE_HEAT_DHW, MODE_HEAT),", "MODE_COOL_DHW: (MODE_HEAT, MODE_HEAT_DHW),"),
 ("heating_for offered filter", PM, "if option_for(state, h)), None)", "), None)"),
 ("write_mode refused answers False", PM, 'entity_id, err)\n        return False', 'entity_id, err)\n        return True'),
 ("write_mode not offered answers False", PM, "    if option is None:\n        return False", "    if option is None:\n        return True"),
 ("coordinator cycle call deleted", CO, CYCLE, ""),
 ("coordinator cycle call moved below the read", CO, CYCLE + "        # ``previous``", "        # ``previous``",
  AFTER_READ, AFTER_READ + CYCLE),
]


def run(copy: str) -> list[str]:
    proc = subprocess.run([sys.executable, SCRIPT], cwd=copy, capture_output=True, text=True,
                          env={**os.environ, "PYTHONPATH": "tests/hastub"})
    fails = [ln.strip()[len("FAIL"):].split("  [")[0].strip() for ln in proc.stdout.splitlines()
             if ln.strip().startswith("FAIL")]
    if proc.returncode and not fails:
        fails = ["CRASH " + ((proc.stdout + proc.stderr).strip().splitlines() or ["no output"])[-1]]
    return fails


def main(argv: list[str]) -> int:
    ref = argv[0] if argv else "HEAD"
    with tempfile.TemporaryDirectory() as copy:
        archive = subprocess.run(["git", "archive", ref, "custom_components", "tests"],
                                 capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", copy], input=archive, check=True)
        base = run(copy)
        print(f"BASELINE {len(base)} failing")
        for b in base:
            print(f"    - {b[:150]}")
        survived = 0
        for name, f, old, new, *more in M:
            path = os.path.join(copy, P + f)
            src = open(path, encoding="utf-8").read()
            edits = [(old, new), *zip(more[::2], more[1::2])]
            mutated = src
            for a, b in edits:
                if mutated.count(a) != 1:
                    print(f"STALE {name} ({f}): the mutant's text is not on this tree once")
                    return 2
                mutated = mutated.replace(a, b)
            open(path, "w", encoding="utf-8").write(mutated)
            try:
                fails = run(copy)
            finally:
                open(path, "w", encoding="utf-8").write(src)
            survived += not fails
            print(f"{'KILLED' if fails else 'SURVIVED'} {name} ({f}): {len(fails)} failing")
            for x in fails[:4]:
                print(f"    - {x[:150]}")
        print(f"RESULT mutants={len(M)}")
        print(f"RESULT survived={survived}")
    return 0 if survived == 0 and not base else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
