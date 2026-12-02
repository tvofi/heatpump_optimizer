R11-OWNER-FAULT-HOLD, carries-open part (group's first PR #3872 merged at `e384d25687`). The fault slot's help on the initial-setup page and the slot's row in configuration.md's Optional sensors table named only the learning freeze, though a fault entity configured there brings the install under the fault hold (on by default). Both now name the hold and its 10 minutes, and the check that pinned only the two pre-fill pages and two named rows now enumerates the class by rule.

## Summary

- `tests/doc_claims.py` `check_prefill_fault_hold`: the text set is now every `heat_pump_fault_entity` help in `strings.json` and each shipped catalogue on a page that does not carry the `fault_hold` option itself (`_fault_slot_helps`), and every `| Fault alarm |` row of `docs/configuration.md`. Excluded by the rule, and why: `options.entities_pump`, whose Fault hold option sits directly under the slot and whose own help states the hold. Preconditions asserted: both pre-fill pages must be among the helps reached, and at least 3 Fault alarm rows must be read, so a walk reaching nothing refuses.
- Text: `config.user_sensors` and its `sections.plant` help in `strings.json`, `translations/en.json`, `sv.json`, `de.json` append the pre-fill pages' own hold sentence, worded the same way in each language. The Optional sensors Fault alarm row appends the sentence and link the pre-fill and telemetry rows already carry.

Alternatives: adding the hold sentence to `entities_pump` too would repeat the help of the option directly below it, so it is excluded by rule rather than edited. Extending the two-key list by hand would pin these instances and miss the next page that gains the slot.

## Head

`e65bed2a896be789832b9e5d6fb064568e14da16`, two commits on origin/main `9ad238f10823b13f1b240be891499732e53b0713` (the merge base), measured 2026-12-02 UTC: `9baa4b33bc` the failing pin, `e65bed2a89` the text.

## Mutation proof

Each mutant was run as `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` and then restored:

- The failing pin at `9baa4b33bc` (text not yet changed): `FAIL every fault-slot help without the option beside it, and every Fault alarm row, names Fault hold and its 10 minutes [strings.json:config.user_sensors: lacks 'Fault hold' or '10 minutes'; strings.json:config.user_sensors.sections.plant: ...; translations/de.json:config.user_sensors: lacks 'Störungspause' or '10 Minuten'; ...]`, 1 of 449 FAILED.
- M1, the docs row reverted to its merge-base text: the same check FAILs, `configuration.md: '| Fault alarm | none | On while the pump' lacks *Fault hold* or 10 minutes`.
- M2, `translations/sv.json` reverted: the same check FAILs, `translations/sv.json:config.user_sensors: lacks 'Felpaus' or '10 minuter'`.
- M3, the predicate's `and not page_has_option` deleted: the same check FAILs, `strings.json:options.entities_pump: lacks 'Fault hold' ...`. The exclusion is load-bearing, and `entities_pump` is unedited.
- M4, the walk emptied (`walk(...)` replaced by `pass`): both checks FAIL, `pre-fill fault help not reached` and the null control `0 helps, 3 rows`.

## Null control

The unmodified head: `ALL 449 checks PASSED`. The check's own null reads the same texts against a hold one minute longer (`minutes + 1`) and requires every enumerated help and row to be found (`helps + rows`). A check that read nothing, or matched the figure anywhere, would not equal that sum.

## Figures

- Gate scope: `D=$(mktemp -d); python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"; cat "$D/scope.txt"` prints `MODE: SCOPED`. Its `scope.run` was run by `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) PYTHONPATH=tests/hastub ./tests/run.sh` under a `tests/gate_lock.py` lease. 11 of the 13 scripts ran ok, `tests/doc_claims.py` included. `tests/golden.py` was skipped by `run.sh` itself (lane manifest `#skip`), so CI is its authority. Two scripts failed locally:
  - `node tests/card.mjs` aborted with `FATAL ERROR: ... JavaScript heap out of memory` after its checks had passed up to that point. Re-run at the same head as `NODE_OPTIONS=--max-old-space-size=8192 node tests/card.mjs`: rc=0, `ALL CARD CHECKS PASSED`. That is node's default heap on this machine, not the diff.
  - `python3 tests/entities.py`: `1 of 2848 ENTITY CHECKS FAILED`, the check "a measured script's late-writing descendant is waited for, not recorded as nodata". It is a wall-clock wait on a planted late coverage writer (`_coverage_revalidation(late=True)`), and it ran on a machine shared with other seats' gates. The diff touches neither the coverage stage nor `tests/entities.py`. CI's `tests / fast` is its authority.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (out of scope by closure; run before the push per `fixer.md` step 5).
## Red checks

none

## Carries

- 892028cb / b9c2dda5 (FAULT-TEXT's text): **built**. The pre-fill pages, the pre-fill table row and the Heat pump telemetry row were built by #3872, with `check_prefill_fault_hold` as their control. This PR builds the residue the carry's own control finds once it is applied by rule: the setup page's two helps per catalogue and the Optional sensors row.
- 411606ae, 05701723, 346bf281, b41faa3f, 6497127d (the pin "the fault hold wins with a young leg latched"): on main, built by #3872 as `tests/features_plan.py`'s T2x check (`_ml_t2x`, with null controls for no fault and a fault clearing at 00:05). Carry: dismissed: already on main (`git grep -n "_ml_t2x" origin/main -- tests/features_plan.py`).
- 0846c1b4, b30b5660, 021db87b (fault-over-frost composition): on main. `coordinator._write_supply` runs `fault_hold.gate(..., frost_hold.gate(..., supply_hold.hold_supply(...)))`. `early_cutoff.on_room_event` consults `fault_hold.consult` before the frost arm, and `duty_ledger.step_verdict` decides `device-fault` before `frost-hold`. `pump_arbiter._arbitrate` returns on `_fault_stands` before any frost row, and each gate logs its own held OFF (`frost_hold.gate`, `fault_hold.gate`). They are pinned by `tests/features.py`'s checks "fault over frost in _write_supply", "with a frost hold too, the fault is consulted first", "device-fault is decided before every other verdict" and "a frost hold under the fault writes no hold row". Carry: dismissed: already on main.
- 2bd12689 (from R11-OUTSIDE-DUTY-LEDGER-KEPT): half on main. `device-fault` is first in `step_verdict`, and `faulted` passes into `duty_ledger.observe`. The rest names `duty_ledger.WRITE_REASONS` and `supply_hold.gated`, which do not exist at the merge base (`git grep -n "WRITE_REASONS\|def gated" origin/main -- custom_components` prints nothing). That group is not started, so it merges second and adds the fault stage when it creates them. Carry: R11-OUTSIDE-DUTY-LEDGER-KEPT
- The setup-page and `entities_pump` fault-slot helps name the learning freeze but not the duty-switch void that the pre-fill help and the Optional sensors row state. This PR does not verify or add that claim. Carry: dismissed: FAULT-TEXT's claim, outside the hold; reported to the orchestrator for the D5/D6 text pass

## Forward-carry

none

## Friction

- base_fresh: unclear: the brief names `python3 tools/audit/seat/base_fresh.py`, and no such file exists in the seat's checkout; `git fetch origin main` was used. Carry: dismissed: the brief offers the fetch as the alternative
