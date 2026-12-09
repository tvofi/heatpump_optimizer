Fix review: merge 39b8026443271b569dc1e2ae2bd12d6cf793aad4

bus-nonce: 6ca03920fe3f65a2b8a9c71757e971ff

This is the seventh fix-review verdict on #4067. The previous verdict, a merge at 900316db8982, counted itself round 3 of its cycle. Scope is the delta over that head (the packet's `## Review scope: delta`). `review_carry.py 900316db8982 39b8026443` prints `FRESH-REVIEW` (`ev/review_carry.txt`): main's #4106 moved the `_Horizon` build into `ForecastArrays.series()`, so the PR's coordinator line was hand-resolved onto the new call. Head measured: 39b8026443271b569dc1e2ae2bd12d6cf793aad4, the live head per the REST pulls API (`ev/HEAD.txt`).

## Notes

- Note: stale-head: the body's `## Head` names 58ad8fb508 as the head. The live head is 39b8026443, a later `ci: merge main` on top of it. Carry: dismissed: paperwork on this PR's body; the verdict names the head measured

## Findings

- Instrument friction, repeated from the previous two rounds: `review_packet.py render` again printed `REFUSE head-ready ... classify unreadable (rc 2): REFUSE head: could not read #4067's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions`. In the same session, a direct `merge_train.py classify 39b8026443 --pr 4067` read the head and printed GREEN with rc 0 (`ev/classify.txt`). Carry: dismissed: instrument friction recorded for the orchestrator's round-end friction count; the direct classify read the head

## Evidence

- RESULT delta of the PR's own diff (`ev/own_diff_delta.txt`). This compares the three-dot diff at 900316db8982 (base f6ac703681) with the one at 39b8026443 (base c9ec8f16b5). Index and hunk-header lines are ignored. Four things differ:
  - `coordinator.py`. The base line is now `forecast=horizon.series(self._external_heat_forecast(n))`. The PR changes it to pass `{WOOD_SOURCE: wood_fuel_sek_per_kwh(ctx._config)}`. `ForecastArrays.series()` gains the optional `fuel_sek_per_kwh` parameter (default `None`) and passes it to `ForecastSeries`. At the reviewed head, the same mapping was a keyword of the inline `ForecastSeries(...)` it replaces.
  - `tests/features_surface.py`. Section order and one blank line change around main's newer sections. No check of this PR changes.
  - `tests/golden/claimed_drift.txt`. Only the context moves: main's v10.2.3 stamp emptied the list. The PR's one `coord_all_features` claim is unchanged.
  - `tests/structure_budgets.json`. The `max_class_loc` raise is gone. The remaining raises keep their sizes (+45 and +38) and move only their bases.
- RESULT production widening. Path: `custom_components/heatpump_optimizer/coordinator.py`, `ForecastArrays.series()` and its two callers. Risk: the resolution could drop the firewood price from the live solve. It could also hand the price to the what-if solve, which is differenced against the live plan. CI would not single out either case.
  - At the reviewed head, only one `fuel_sek_per_kwh=` site existed, the live solve (coordinator.py:6165). The what-if `ForecastSeries(` at :11052 passed none.
  - At this head, the live solve passes the mapping (:6187). The what-if `horizon.series(...)` at :11064 passes none, so it gets the `None` default.
  - The resolution therefore keeps the reviewed behaviour at both call sites.
- RESULT rule C (vacuous probe, `ev/vacuous_probe.txt`). It printed two lines, both `LINE-REVERT UNMEASURED`: `coordinator.py:6187`, the resolved forecast line, and `coordinator.py:9895`, the `wood_settlement` line, which was 9886 in the body and 9884 last round. The reviewer ran both reverts with `mutant_run.py --spec ev/vp_spec_coord.json --cmd "bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py'"` and got `SURVIVED NULL`, `KILLED coordinator.py:6187:LINE_REVERT` and `KILLED coordinator.py:9895:LINE_REVERT` (`ev/vp_coord_mutant_run.txt`). Both mutants are killed, so no mutation-vacuous block applies. The rule A count is 0 and the rule B count is 0.
- RESULT kernels. `cloud-setup.sh --kernels bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py && PYTHONPATH=tests/hastub python3 tests/features_plan.py'` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`. Each kernel printed `ALL 590 FEATURE CHECKS (surface) PASSED` and `ALL 168 FEATURE CHECKS (PLAN SEAM) PASSED` (`ev/kernels.txt`).
- RESULT harness. This is the group's own harness; as earlier rounds recorded, no separate finder's harness exists for this owner-ruling group. `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py` at the head printed `RESULT summary: 0 failed []`, rc 0. Every `removed` arm reads `ok`, including `null_no_record` with `label ABSENT` (`ev/harness_head.txt`).
- RESULT claims. `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all c9ec8f16b572` printed `CLAIMED coord_all_features: 2 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`, rc 0 (`ev/env_drift.txt`). The one claim moved, and nothing unclaimed moved.
- RESULT structure. `tests/structure.py` printed `STRUCTURE RATCHET PASSED`, rc 0: `class_excess_loc 16975 <= 16975`, `max_class_loc 7589 <= 7589` and `module_excess_loc 21521 <= 21521` (`ev/structure.txt`). Against the merge base the raises are 16930 -> 16975 and 21483 -> 21521. `max_class_loc` is no longer raised (`ev/budgets_claims_diff.txt`). The delta adds no production line beyond the resolution, so it creates no new raise payment.
- VERSION, the manifest, `RELEASE_NOTES.md` and `card_claimed_drift.txt` have no three-dot diff (`ev/version.txt` is empty).
- `git merge-tree --write-tree origin/main 39b8026443` against origin/main 0f62c9d2cc74 exited 0. It printed `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge_tree.txt`).
- `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract read is current.
- CI. `merge_train.py classify 39b8026443 --pr 4067` printed `GREEN 39b8026443271b569dc1e2ae2bd12d6cf793aad4 pending: none red: none`, rc 0 (`ev/classify.txt`). The live check runs (`ev/check_runs.txt`) have these reds:
  - `tests / nightly-status`, which is not in the owed-reds set (`ev/owed_reds.txt`).
  - An earlier `budget-raise-gate / budget-raise-gate` run (147967698680, failure, 2026-12-08T08:54Z). Two later runs succeeded (147967719457 and 147964121359). The body's `## Red checks` answers that check: it is red by design until the raise approval.
- Previous verdict's findings. Its notes were vacuous-probe-line-shift and stale-head, both paperwork. The line shift recurs here and is measured above. Its one finding was instrument friction, which recurs and is carried as dismissed above.
- D12: the delta is a main-merge resolution with no new behaviour, so it reaches no new axis. The matrix stands as reviewed at 900316db8982.
