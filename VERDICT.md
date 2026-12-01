Fix review: blocked a50853997451d11cb45a0a7c6f556b1c683a5cc4 introduced-red: governance / instrument-self-tests, D5 seat s7 (tests/features.py) holds 4513 units over ledger.max_units 4500

bus-nonce: 52c84198a20747832166f868c9014c89

## Block

`merge_train.py classify a50853997451d11cb45a0a7c6f556b1c683a5cc4 --pr 3872` exits 1: `RED ... pending: gate red: none introduced: 2`, naming `INTRODUCED Show a planted owner-only canary reaching no public path of the audit pipeline` and `INTRODUCED Show the self-tests outside tools/audit/seat/ refusing their own fixtures` (`ev/classify_final.txt`). defect-root-cause.md: an introduced `instrument-self-tests` red at the head is the pull request's finding, a block.

Both steps have one cause, which this seat reproduced at both ends with worktrees of the merge base `19a1d2835f` (origin/main) and the head:
- `dev/audit/config/scopes.json` D5 gives seat `s7` exactly `tests/features.py`, with `ledger.max_units` 4500 (`_rule`: a seat that grows past it is re-cut, never sampled).
- `text_ledger.py --dim D5 units tests/features.py | wc -l` reads 4478 at main and 4513 at the head. This PR's growth of `tests/features.py` (106893 -> 107494 lines) adds 35 comment units and crosses the cap (`ev/d5_units.txt`).
- `tools/audit/check_scopes.py --repo .` exits clean at main. At the head it prints `FAIL D5 ... over ledger.max_units 4500: s7 holds 4513 units` (`ev/check_scopes_live_*.txt`).
- `check_scopes.py --self-test` exits 0 at main and 1 at the head. The failing arms are the live-scope null controls: `null control: the live D5 and D6 pass the cap and the line`, `the default verdict passes the live scopes` and `the default invocation exits 0 on the live scopes` (`ev/check_scopes_selftest_wt_*.txt`, CI job 142382727861).
- `dev/audit/harnesses/owner_only_channel.py` reads `RESULT arms=48 failed=0` at main and `failed=1` at the head. The failing arm is `SCOPES null`, which runs `check_scopes.py` over the live table with a planted dimension, so the live D5 failure fails it (`ev/owner_only_channel_wt_*.txt`).

The repair is the fixer's: re-cut D5's `s7` in `scopes.json`, as its `_rule` prescribes, or bring the file's D5 units under the cap. Then re-run both self-tests at the new head.

## Scope

This is a later round over the reviewed head `71e3f1eb58`, whose verdict (`probe/rev-3872-1424396c`) was `merge` with no findings. `review_carry.py 71e3f1eb58 a508539974` prints `FRESH-REVIEW` because `0cd2d6a5da` is not the automatic merge of its parents. So this round is the delta (fix-review.md step 12): the `0cd2d6a5da` resolution (#3897), `4a057c4d71` (fault hold over #3897's boundary dedup), `53d9474505` (structure re-record), `f8fe1f7376` (fixtures), and the automatic merges `c5ab93321a` and `a508539974` (ledger driver only). The production delta is `heat_curve.publish` returning a bool, the new `heat_curve.already_sent`, and the coordinator recording `_ecl110_last_payload` only on a send. It reaches only `async_publish_ecl110_command` and the `ecl110_last_payload` diagnostics row. Both were read, and the review was not widened further.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main a508539974` rc=0, with origin/main at `19a1d2835f`, which is the merge base (`ev/merge_tree.txt`).
- RESULT merge resolution `0cd2d6a5da` (`git show --remerge-diff`): `_command_frequency` is main's multi-line guard with `delivers_to` and the bool return, plus `fault_hold.held(self.entry)`. `pump_arbiter.py` imports the union of `arbiter_record` and `fault_hold`. The `docs/architecture.md` list names both. Each matches the body.
- RESULT own mutants on the delta against `tests/features_plan.py` (`ev/own_mutants.py`, `ev/own_mutants.log`), baseline `ALL 84 ... PASSED`:
  - KILLED: the dedup without `command.get("displace")`, `publish` returning True under the hold, recording the payload unconditionally, and never deduplicating (the last also kills #3897's dedup check).
  - SURVIVED: dropping `already_sent`'s supply conjunct (`command.get("heat_pump_on") == bool(heat_pump_on)`), under `features_plan.py` and `features.py` alike. The `features.py` runs from a `git archive` copy carry one environment failure, `recorded_at = 'unknown'`, at baseline as well. The same deletion of #3897's `last_on == bool(heat_pump_on)` survives both drivers at main `19a1d2835f` (`ev/own_mutants_main.py`), so the gap predates this PR (see `## Findings`).
- RESULT body figures re-derived: the sibling-site census (`git grep` of the body's pattern over `custom_components/heatpump_optimizer/*.py`) reads 23 lines at `f8fe1f7376` and at the head, and 24 at `1b54813c29`, as stated. `coordinator.py` is 11161 -> 11160 lines across `4a057c4d71`, and `53d9474505` lowers `class_excess_loc`, `max_class_loc` and `module_excess_loc` by one each. `python3 tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED`.
- RESULT version: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched three-dot. `tests/golden/` adds only the `config_flow` claim line and fixture leaves.
- The required red `tests / mutation` (`ev/mutation_job_142382727876_tail.txt`) reads `MUTATION TABLE REFUSED -- 1268 unpinned ... 5 of them added by this diff`. The five sites are `coordinator.py:7446` BOOLOP and GUARD_OFF, `heat_curve.py:221` BOOLOP and RETURN_DEL, and `heat_curve.py:314` RETURN_DEL, all from `4a057c4d71`. `tests / mutation-pins (1)`, the autofix job, was still in progress at the last read (ci-autofix.md: wait for the bot commit). The body's `## Red checks` does not name this red yet.
- `budget-raise-gate` is red, as it was at the previous head: it waits on the owner's approval of the `tests/features_frozen_budgets.json` raise. `tests / closures`, `tests / coverage` and `tests / replay` were still in progress at the last read (`ev/check_runs.txt`, `ev/classify.log`).
- The review packet rendered with `REFUSE introduced-red: unreadable` while `instrument-self-tests` was still running. The live classify above settles it.

## Findings

- Residual: `heat_curve.already_sent`'s supply conjunct (`command.get("heat_pump_on") == bool(heat_pump_on)`) is killed by no driver. Its deletion survives `tests/features_plan.py` and `tests/features.py` at the head, and #3897's equivalent `last_on == bool(heat_pump_on)` survives both at main `19a1d2835f`. Control: the same harness kills the displace conjunct, so the harness is live (`ev/own_mutants.log`). Carry: dismissed: pre-existing on main from #3897's two-term dedup and not introduced by this PR; the line's disposition belongs to the mutation lane's pin or survivor triage on `heat_curve.py:221` BOOLOP, which `tests / mutation` already names as an added unpinned site of this diff
