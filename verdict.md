Fix review: blocked 27569ddf537a3a505e0ae95715ba1424b7803d94 ci-red: gate red at this head on tests / mutation, MUTATION TABLE REFUSED with 5 mutants not started for --budget-minutes

bus-nonce: 28ebeb97cbeb254aeb44f2b9a4d659fd
pending-ci: gate

## Block

`merge_train.py classify 27569ddf53 --pr 4014` still exits 3 after about 30 minutes of polling (22:56 to 23:27 UTC; the poll was re-armed once after a container restart): `WAIT 27569ddf537a3a505e0ae95715ba1424b7803d94 pending: gate red: none` (`ev/classify_poll.txt`). The required check `tests / mutation` has already completed as failure at this head (`ev/check_runs.txt`), so the gate cannot go green on this run.

The mutation job 144643843193 at this head prints `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 5 not started for --budget-minutes`, after its `tests/env_drift.py` baseline took 305 s (`ev/ci_mutation_tail.txt`). This is the same red that blocked 887e574133. C8 refuses `merge` while a required check is red. The PR's code is not the cause: the body's `## Red checks` names the lane's admission limit (`drive_pool` charging 11087 s per site against 7200 s), and the merges of main in this round do not change it. The block clears when the lane goes green at a head with this PR's diff, either after the instrument's admission fix lands on main and main is merged in, or after a re-run that the train or orchestrator decides. The code, tests and harness checks below pass.

## Evidence

Round: second review of #4014 (the delta round over the reviewed head 887e574133e4d53f24e42fbf95b7eb3ef7fadc9f). Scope: delta.

- RESULT head: 27569ddf537a3a505e0ae95715ba1424b7803d94 is the PR's live head (`ev/HEAD.txt`).
- RESULT delta: `git diff 887e574133 27569ddf53` comes from two `ci: merge main` commits. Compared with the mechanical merge of the reviewed head onto 23aeef5350 (`git merge-tree --write-tree 23aeef5350 887e574133` = e9a6125c16), the head differs in exactly one line: tests/structure_budgets.json `module_excess_loc` 21797 -> 21794, a ratchet-down. `tests/structure.py` at the head measures `module_excess_loc 21794 <= 21794`, `STRUCTURE RATCHET PASSED` (`ev/cheap_checks.txt`). The delta has no custom_components/ change of the branch's own, so the review scope is not widened. `review_carry.py 887e574133 27569ddf53` prints FRESH-REVIEW only because of this budget line.
- RESULT merge: `git merge-tree --write-tree origin/main 27569ddf53` (origin/main e648b60aae) exits 0, with `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` and `LEDGER-MERGE: resolved tests/closures.json` (`ev/cheap_checks.txt`).
- RESULT role contract: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- RESULT version: VERSION, the manifest and RELEASE_NOTES.md are untouched (the three-dot stat is empty).
- RESULT previous finding (mutation red): unresolved. The same five sites are NOT RUN at this head (job 144643843193). I hand-ran each at this head in a detached worktree and restored it (`ev/unstarted_sites.txt`, 0 dirty after). All five are KILLED: heat_energy.py:302 GUARD_OFF (TypeError), heat_energy.py:306 CMP_BOUND (ZeroDivisionError) and heat_energy.py:306 RETURN_DEL (`3 of 15 FEATURE CHECKS (inputs) FAILED`), all by tests/features_inputs.py; optimizer.py:6771 GUARD_OFF (`1 of 15 FEATURE CHECKS (inputs) FAILED`); optimizer.py:6776 GUARD_OFF (`1 of 424 GUARD PIN CHECKS FAILED`, tests/guard_pins.py). These agree with the body's manual `--budget-minutes 900` run and with the branch's `killed_by` rows.
- RESULT figures: I did not re-take the body's manual 900-minute lane run (`MUTATION TABLE PASSED`, 0 of 5 survivors). It is a heavy run and is cited, not re-run (step 11). The per-site kills above are what I verified.

## Red checks

Owed set: `merge_train.py owed-reds` (`ev/owed_reds.txt`). Live check-runs at this head: `ev/check_runs.txt`.

- `tests / mutation` (owed): red, and the block above. The body answers it in its `## Red checks` (instrument admission limit, owner R11-INSTR-mutation-proof). That answer describes earlier jobs 144322181839 and 144188252003; this head's job 144643843193 is the same refusal for the same cause.
- `budget-raise-gate / budget-raise-gate` and `gate` (owed): the body answers the raise as the approval step itself.
- `tests / closures` (owed): `UNDER-SCOPED: tests/features_inputs.py really reads 1 file(s) the committed closure does not list` (job 144649505164, `ev/other_reds.txt`). Closures-autofix is queued for it; it is answered by naming it (`ci-autofix.md`), and the repair is the bot commit.
- `tests / replay` (not owed): `FAIL synthetic-dhw-only.json: cycle_cost [1 offender(s): loop_cpu_ratio 0.1548 over its budget 0.1527]`, 1 of 204 (job 144649505174). This is the same fixture and cost check that the previous round recorded. Blocks nothing.
- `tests / nightly-status` (not owed): blocks nothing.

## Friction

- The session's stop hook repeatedly asked me to commit and push an untracked path named `.git\n/` in the checkout. I did not create it, and the brief allows a push only to the probe ref, so I left it alone. Carry: dismissed: environment artefact, not a finding about this PR
