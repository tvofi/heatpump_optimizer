Fix review: blocked 6970293a036a9e8de71ef926ff6d6159e2f19929 typing-red: tests / typing (owed) is red at the head from this diff: supply_hold.return_heating uses cfg.heat_pump_mode_entity (str | None) unnarrowed in entity.split(...) and pump_mode.write_mode(inp.hass, entity, key)
bus-nonce: 81245f5a9711f33f20a97232b67b8c83

Round 1, full review (no prior reviewed head).

RESULT typing: job 143334604639 (run 46844621028, head 6970293a) prints `supply_hold.py 2`, `FAIL errors did not grow [recorded 0, measured 2 (+2)]`, `by_code[arg-type] +1`, `by_code[union-attr] +1`; `tests / typing` is in `merge_train.py owed-reds`. The two errors match supply_hold.py:253 (`entity.split` on `str | None`, union-attr) and :262 (`write_mode(..., entity, key)`, arg-type); `live.cooling` does not narrow `entity` for mypy. Runtime is safe (entity None gives state None, `live.cooling` False, early return), so the fix is a narrowing (`if not entity or ...` in the first guard), no behaviour change. Not re-run locally: no mypy 2.4.1 + homeassistant-stubs environment on this host; derivation is from the CI log plus reading the code.
RESULT mutation proof: `r11_owner_cooling_autoreturn_mutants.py HEAD` re-run here: BASELINE 0 failing, RESULT mutants=23, RESULT survived=0 (ev/mutants.txt). Harness is the fixer's own; no finder harness is named (owner-routed design group).
RESULT tests / mutation: red on ADDED UNPINNED sites only (19, matching the body's list); answered by mutation-autofix (ci-autofix.md).
RESULT budget-raise-gate: red pending an approving review; not ruled at a blocked head. Re-dispatch reviews the ci_budgets.json raise (60->62, 72->74) against `## Raise justification`.
RESULT gate: aggregate, `run(s) [46844621028] at this head are still being judged`.
Note: body-stale: `## Red checks` says the typing cause is not yet read and names closures/replay reds on 31a741bb; at this head closures and replay are green and typing is this diff's. Carry: dismissed: resolved by the fixer's body update with the typing fix
Note: root-cause-detectable: tests / typing: typing_ruler.py was the cheaper detector; it could not run on the fixer's host (`/opt/hpo/venv-ha` missing), so the red was first seen in CI. Carry: dismissed: answered in the fixed PR's `## Red checks`
