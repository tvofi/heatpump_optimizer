Fix review: merge 8690ae5b267fcf5f86483e542f31152b215b253b

bus-nonce: 7d34ca9a6230db899be9238f6ee647ee

## Scope

Round 1, full review (no prior verdict). The three-dot diff from merge base 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 is two files: one ledger pin `tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.RETURN_DEL.d7923b87.json` and the delivery row `dev/programme/delivery/4121.md`. No `custom_components/` or `www/` line changes, so no D12 axis is reached and the D12 matrix is n/a, as the body says. The roles dir is current: `git diff merge-base...origin/main -- dev/governance/roles/` is empty.

## Evidence

- RESULT mutation proof: I re-ran `PYTHONPATH=tests/hastub mutant_run.py --spec ev/spec.json --cmd 'python3 tests/typing_ruler.py'` at the head. It printed `SURVIVED NULL` and `KILLED hvac_action_return_del` (ev/mutant_run.txt). On the mutated archive, typing_ruler prints `climate.py 1`, `FAIL errors did not grow [recorded 0, measured 1 (+1)]` and `FAIL by_code[return] did not grow [recorded 0, measured 1 (+1)]` (ev/mutated_typing_ruler.txt). That is the reason the body states. The site is runtime-equivalent (`pass` falls through to None), the kill is the static missing-return check, and the body discloses this. The same disposition is already in the ledger for `native_current_temperature RETURN_DEL d7923b87`.
- RESULT the pin is earned: at the base, `mutation_table.py --list RETURN_DEL | grep heatpump_optimizer/climate.py | grep -c UNPINNED` reads 1, and at the head it reads 0. CONST and GUARD_OFF read 0 at both ends. Survivor rows and survivor_triage entries for climate.py read 0 at both ends (ev/figures.txt). Removing the pin restores the base reading of 1, so the movement comes from the pin.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT figures re-derived: `closure.py select --diff 004f30d3f5` prints `MODE: SCOPED -- 1 script(s) run, 39 scoped out.`, and `structure.py` prints `STRUCTURE RATCHET PASSED` (ev/scope_structure.txt). Every figure in the body matches.
- RESULT VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched (0 diff lines). No claim file is touched.
- RESULT merge: `git merge-tree --write-tree origin/main 8690ae5b…` exits 0, so it merges cleanly.
- RESULT CI: `merge_train.py classify 8690ae5b267fcf5f86483e542f31152b215b253b --pr 4121` exits 0 and prints `GREEN 8690ae5b267fcf5f86483e542f31152b215b253b pending: none red: none` (ev/classify.txt). The owed-reds set (tests / mutation, tests / typing, validate / validate-hacs) is all success at the head (ev/owed_red_checks.txt). There are no reds, so none is owed an answer.
- RESULT head: the live PR head is 8690ae5b267fcf5f86483e542f31152b215b253b, which is what I measured. The review_packet render refused only on a GraphQL head read, and classify read the head over REST.
- No finder's harness is named. This is a mutation-debt pin, and its harness is the mutation proof above.
