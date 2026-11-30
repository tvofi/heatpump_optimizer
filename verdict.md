Fix review: merge 626da77909277eaff7d307dad81d644b6b166f63

bus-nonce: cbff0493faa4af370887566ae8929ed3
pending-ci: gate

## Round

This is a fresh review, not a delta round. `review_carry.py b3762bb01f 626da77909` prints `FRESH-REVIEW`: the PR's own diff has moved since the last `merge` verdict (the span moved to `tests/features_surface.py`, and the head resolves a `tests/features_surface.py` conflict at `e38c8a0e63`). Steps 1 to 16 were re-run in full at the head. Merge base: `908956ba3c` (origin/main).

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 626da77909` rc 0 at origin/main `908956ba3c`. The head is not behind main (`ev/merge_tree.txt`).
- RESULT mutation proof (step 1), from a worktree at the head with the driver `ev/mut_driver.py`. Each mutant was restored after its run. The NULL run of `tests/features_surface.py` exits 0 with `ALL 50 FEATURE CHECKS (surface) PASSED` (`ev/mutants.txt`, `ev/mutants_m3_m8_dirty.txt`):
  - M1 (`save_held`'s `log_held` changed back to `_LOGGER.debug`): KILLED, 3 D1-s3-05 checks fail.
  - M2 (unlatched `_LOGGER.error` arm): KILLED. M2b (latch keyed on the coordinator): KILLED. In both, the D1-s3-06 setup-retry check fails.
  - M3 (`_lbfgsb_restart`'s DEBUG line deleted): KILLED, the D1-s3-07 check and the census fail.
  - M4 (`handle_set_away` predicate changed to `if False:`): KILLED, D10-s1-01 fails.
  - M5 (`publish_config` edits the config in place): KILLED, D7-s2-03 and the ADR-003 stale-holder check fail.
  - M6 (`arbiter_inputs`' `opt_config=` deleted): KILLED, the ADR-003 stale-holder check fails.
  - M7 (`config_entry` annotation deleted): KILLED. `tests/doc_claims.py` prints `1 of 447 checks FAILED`.
  - M8 (strict-typing row put back to `done`): KILLED, FAIL "the manifest declares the tier the register supports cumulatively". The other FAIL lines in that run (a3/a4) are planted self-test output. They also print unmutated, and the unmutated run passes with `ALL 2823 ENTITY CHECKS PASSED` (`ev/entities_head_unmutated.txt`).
  - Reviewer's own extra mutant: `save_held` returns True on a failed save (this drops the dirty-mark signal). KILLED, 2 D1-s3-05 checks fail.
- RESULT finder's harnesses (step 2): run from `git archive dbdc1d95fef3 dev/audit/rounds/round11`, with sha1s equal to the body's. I ran each one myself at base `a8efe1d1c2a8` and at the head (`ev/harness_base.txt`, `ev/harness_head.txt`). Base → head:
  - `svc_set_away.py`: `acknowledged_unparseable` 6 → 0, `cleared_existing_return` 3 → 0, `control_accepted` 1 → 1 (the null control).
  - `m4_order_context.py`: `holder_torn_fields` 2 → 0.
  - `enum_m4.py` `ctx_inplace` rows: 2 → 0.
  - `platinum_rules.py`:
    - `untyped_requirements_under_done_row` 1 → 0;
    - `coordinator_untyped_config_entry` 1 → 0;
    - `coordinator_untyped_under_done_row` 1 → 0;
    - `untyped_requirements` 1 → 1 (null);
    - `entry_point_bare` 0 → 0.
  - `persist_seams.py` `persist_handlers`: 18 → 0.
  - `silent_broad.py --seams`: 34 → 19. The body says 20; see Notes.
  - The lifecycle injection (`excepts_inject.py` port) was not re-run. It is the fixer's scratch port, and I have not re-derived its figures.
- RESULT class (step 6): I checked all 19 `silent_broad` seams at the head (`ev/silent_broad_head_list.txt`) against the body's dispositions.
  - 17 are named in the body.
  - `off_restore.py:292 _land` is main's rename of `_restore_baseline` (37f1bc1928). It carries `sent, err` and reports through `log_held`.
  - `coordinator.py:1975 _reap_killed` is the cleanup arm the body names as R11-SEAM-cycle-solve's rewrite of `_run_in_process`'s two fault arms. It is in the body's secondary-cleanup row.
  - No seam is open.
  - D7-s2-03: `grep` finds no in-place `opt_config.<field> =` or `setattr` write under `custom_components/`. `coordinator.py:4066` is the one production `ArbiterInputs` builder, and it always passes `opt_config`.
- RESULT D10-s3-01 premise: `threadpoolctl` 3.8.0 is a single module with no `py.typed` in either venv.
- RESULT step 4/5: the three-dot diff touches neither claim file and no golden fixture. `VERSION`, the manifest `version` and `RELEASE_NOTES.md` are untouched. `manifest.json` changes only `quality_scale` platinum → gold, which is the finding's fix.
- RESULT ratchet: `tests/structure_budgets.json` moves only down (`class_excess_loc`, `max_class_loc`, `module_excess_loc`). `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. `tests/doc_claims.py` prints `ALL 447 checks PASSED` (`ev/structure_docclaims_head.txt`). The diff has no `*_budgets.json` raise at this head.
- RESULT merge resolution at `e38c8a0e63` (`tests/features_surface.py`): `git diff origin/main 626da77909 -- tests/features_surface.py` has 445 insertions and 0 deletions. Main's fault-record span is intact, and the merged script passes.
- RESULT carries (step 10): `R11-SEAM-cycle-reporting-p2` exists in `dev/programme/rosters/wave-r11-groups.json` on `origin/handoff/audit-r11-roster`. Its brief takes roster carries 0 to 6 and is stage `not-started`. `carry_audit` at the head: 7 routed, 0 unrouted.
- RESULT CI: `merge_train.py classify 626da779… --pr 3845` printed `WAIT … pending: gate red: none` on every poll from 08:24Z to the last one in `ev/classify.log`. No check at the head is failed or cancelled (`ev/checks_head.txt`). Owed-reds set: `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing`, `validate / validate-hacs`. None is red at this head.
- RESULT the previous blocked verdict (`2eaf6b1d29`, ci-red on `tests / fast (3.14, 2/4)`): that head is superseded. The red was main's, and it is re-graded on this head's runs.

## Notes

- Note: stale-body: `## Raise justification` and the `budget-raise-gate` red-check line describe a `tests/ci_budgets.json` raise (58→60, 70→72). The three-dot diff at this head raises nothing, because main already carries 60/72 and `tests/features_surface.py` (R11-OWNER-FAULT-TEXT). Carry: dismissed: paperwork on this PR's body, no later stage reads it
- Note: stale-body: `## Head` does not describe `e38c8a0e63`'s `tests/features_surface.py` conflict resolution. I verified it above as a pure insertion over main's file. Carry: dismissed: paperwork, verified in this verdict's Evidence
- Note: figure: the body quotes `ALL 12 SURFACE SEAM CHECKS PASSED`, but the head prints `ALL 50 FEATURE CHECKS (surface) PASSED` with main's span merged in. It quotes `silent_broad` 20 at the head, which reads 19 (main's renames); `doc_claims` 443/445, which reads 447; and `features.py` `ALL 6336`, which I did not re-run. Carry: dismissed: snapshot figures moved by main's merges, re-derived here
- Note: stale-body: the D1-s3-06 bullet says the update latch is held "on `hass`". The code keys it on `coord.entry` (`coordinator.py` `_fail_update_held`), as the body's own `## Figures` states. Carry: dismissed: paperwork, the code and its M2b check agree
- Note: release-notes: the D10-s3-01 bullet owes one release-notes line, that the manifest's quality scale is gold until `threadpoolctl` is typed. It is for the stamp seat, which writes notes from merged PR bodies. Carry: dismissed: owned by the stamp after merge, stated in the merged body that stamp.py reads

## Findings

none
