Fix review: merge 21c80816983c3bb8d9ab6a9845fb5c4e6810174f

bus-nonce: 7a1492df5ec930cda95a57b6bf757609

## Scope

Round 1, full review (no earlier reviewed head). The diff from merge base fadeb8cda1 to the head has 4 files, all tests or record: `tests/features_surface.py` (+37), the BOOLOP killed_by ledger row, `tests/closures.json` (+1: `tests/hastub/homeassistant/components/repairs.py` in features_surface's closure), and `dev/programme/delivery/4152.md`. No `custom_components/` or `www/` line changes. That means no D12 axis is reached, `--kernels` is not owed, no golden or claim file moves, and VERSION, the manifest version and the RELEASE_NOTES heading are untouched.

## Evidence

- RESULT mutation proof, head 21c8081698: `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <BOOLOP_e2b4d39d, `and`->`or` at repairs.py:50> --cmd "python3 tests/features_surface.py"` prints `SURVIVED NULL` and `KILLED BOOLOP_e2b4d39d` (ev/mutant_head.txt).
- RESULT mutation proof, merge base fadeb8cda1 (no check): `SURVIVED NULL` and `SURVIVED BOOLOP_e2b4d39d` (ev/mutant_base.txt). The mutant is killed with the change and survives without it.
- RESULT kill reason: with the mutant applied by hand at the head, the new check FAILs and both no-value rows read `TypeError: float() argument must be a string or a real number, not 'NoneType'`. The with-a-value control row still writes `number.set_value` 55 once. This is the reason the body states (ev/mutant_failure_line.txt). Unmutated head: `ALL 576 FEATURE CHECKS (surface) PASSED` (ev/features_surface_head.txt). The body's 515 is labelled at 3c1dca75b9; the later main merges add checks.
- RESULT no production change, so no "passes with the fix reverted" case applies. The check pins behaviour that already exists at the base, and the base run of the unmutated script is the SURVIVED NULL above.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT figures re-derived with the body's enumerator: unpinned repairs.py sites, base BOOLOP 1 and every other operator 0; head every operator 0. Survivor rows `grep -c` read 1 at both ends (ev/unpinned_counts.txt). Kill rate 1/1 confirmed.
- RESULT step 14: the closures.json entry is earned by the change. Importing `heatpump_optimizer.repairs` under `tests/hastub` loads `tests/hastub/homeassistant/components/repairs.py`, and the new section's top-level import is the only new edge. The ledger row's `killed_by: tests/features_surface.py` is earned by the KILLED run above.
- RESULT class (step 6): the scope is every UNPINNED repairs.py row over the seven ratcheted operators, and the rule returns 1 at the base and 0 at the head. The entity arm cannot separate the mutant (the body explains why: `write_setpoint` on domain `None` makes no call), so the value arm is the right seam.
- RESULT `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tests/closure.py select --diff fadeb8cda1`: `MODE: SCOPED -- 3 script(s) run, 37 scoped out` (ev/structure.txt, ev/closure_select.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 21c8081698` rc=0, no conflict.
- RESULT CI: `merge_train.py classify 21c8081698 --pr 4152` prints `GREEN 21c80816983c3bb8d9ab6a9845fb5c4e6810174f pending: none red: none` (ev/classify.txt). The live check-runs list (ev/check_runs.txt) has one non-green run, `tests / nightly-status` failure. It is not in the `owed-reds` set (ev/owed_reds.txt), so no answer is owed and it blocks nothing. The body still answers it as inherited from main's Nightly slow lane.
- RESULT step 11: `tests / closures` went red on a branch commit and was answered in the body (UNDER-SCOPED, repaired by the closures autofix, which `ci-autofix.md` lets the body answer by naming it). The cheaper detector is named (`ci_predict.py` `under-scoped`, state (c)) with a measured perturbation. The trigger is answered.
- RESULT the `tests / mutation` lane draws no mutant on this diff (no production line changed). The kill rests on the targeted mutant_run above, not on that lane.

## Findings

- Note: body-figure: the body says this PR "rewrites the row's `killed_by`" from `tests/typing_ruler.py`, but the merge base has no BOOLOP e2b4d39d killed_by ledger file (only the GUARD_OFF row, and the BOOLOP row is UNPINNED in `mutation_table.py --list`). The diff creates the row rather than rewriting it. This is paperwork and nothing a check reads depends on it. Carry: dismissed: wording only; the ledger file at the head is correct and the kill is re-measured above
- Follow-up: `tools/pr/ci_predict.py` `under-scoped` misses a new import edge in two ways, measured in the body's `## Red checks`: (1) `top_imports` does not resolve the `from heatpump_optimizer import X` alias, and (2) `executed_new_imports` drops reached `tests/hastub/` stubs. This seat did not re-measure it. No live round-11 roster group owns `ci_predict.py` (every group naming it is `stage: done`), so the root-cause seat the body names has no in-tree destination. Carry: dismissed: no receivable destination from a reviewer seat; the measurement and its control are recorded in PR #4152's body for the orchestrator's root-cause seat to route

## Friction

- review_packet's `head-ready` refused because `classify` read the live head over GraphQL, which this cloud session refuses (HTTP 403). The background `classify` re-run then returned GREEN. Carry: dismissed: environment limit already handled by the brief's classify loop; the packet was still written
