Fix review: merge 0ca241ced89172ebcc63c8bd5a617029537236d7

bus-nonce: 642f9d843c0b35ed44b6d10d3aebf63d

Round: fifth verdict on this PR. The fourth was at this same head: `Fix review: blocked 0ca241ced89172ebcc63c8bd5a617029537236d7 ci-red` (comment 7262858433), and it found nothing to block in the code. Its block was the inherited `tests / fast (3.14, 2/4)` red. The owner's rule restated in this dispatch (tvofi 2026-11-29) settles that block: a red with a known cause unrelated to the PR, named in the body's `## Red checks`, does not block review or merge. The body now names it (`## Red checks`, third bullet, #3974), and I reproduced its cause below. The head has not moved (`git ls-remote` prints 0ca241ced8 for `fix/r11-arch-fabric-learner`), so I re-measured the full three-dot diff against merge base 14c2dbc9fb.

## Evidence

- Head reviewed: 0ca241ced89172ebcc63c8bd5a617029537236d7 (ev/HEAD.txt). Merge base: 14c2dbc9fb0451a71100fbf8ee16cf9c4015fdf4. `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Merges with main: `git merge-tree --write-tree origin/main 0ca241ced8` exits 0 against origin/main da9dee363d (ev/merge_tree.txt).
- CI on this head. `merge_train.py classify 0ca241ced8 --pr 3947` printed `WAIT ... pending: gate red: none` (rc 3) at the first read. It then printed `RED 0ca241ced89172ebcc63c8bd5a617029537236d7 pending: none red: gate` (rc 1) twice, the last at 22:13:12Z (ev/classify_*.txt). In the check-runs API every check at this head has completed. All are success or skipped except three:
  - `gate` (141509069626, 141509052906, 141508672902): the aggregate.
  - `tests / fast (3.14, 2/4)` (141509069169).
  - `tests / nightly-status`, which is not in `owed-reds`.
- Cause of the fast 2/4 red, reproduced. I ran `HPO_FAST_SHARD=2/4 PYTHONPATH=tests/hastub python3 tests/entities.py` at the head and again at the merge base 14c2dbc9fb. Both read `1 of 2821 ENTITY CHECKS FAILED`, and the failing check is the same one: "RUN_PART=fast skips the arch pair by name and RUN_PART=arch runs only it; dropping the fast skip is refused (U5, null control)", `FAIL arch: only the pair runs ... rc=0 ran []`. The sorted sets of `FAIL` lines from the two runs are identical (ev/entities_shard2_*_failset.txt, ev/ent_*_summary.txt). The prior round passed the same harness without the variable, so the variable is the trigger. That is the HPO_FAST_SHARD leak the body names, and main's base carries it.
- Production equivalence, read by hand at this head (`fabric_learning.py`, `coordinator.py`, `price_model.py`):
  - The moved folds keep their operands and order.
  - The buffer fold's dropped start-difference gate is unreachable: past `buffer_temp > previous_temp` the start difference is at least the end difference.
  - The gains fold copies the list it is handed (`list(profile)`).
  - `_newest_days` is the single bound for the fold, restore and payload.
  - `fabric_learning.py` imports no `homeassistant`.
- Test relocation: the 12 `fabric:` checks are now in `tests/features_surface.py` and the 6 `#3795` checks in `tests/features_plan.py`. `tests/features.py` contains none of them (grep count 0). At the head, `tests/features_surface.py` reads `ALL 38 FEATURE CHECKS (surface) PASSED` (26 at the base) and `tests/features_plan.py` reads `ALL 34 FEATURE CHECKS (PLAN SEAM) PASSED` (28 at the base).
- Mutation proof, re-run by me at this head (ev/mutants_fabric_price.txt, driver ev/mut.py). Each mutant ran in a separate worktree against the seam script holding its checks, and the file was restored afterwards (`git status` clean). All 16 were KILLED (rc 1), and the comment-only null mutant SURVIVED (rc 0).
  - `fabric_learning.py`, against `tests/features_surface.py`:
    - `dt_h <` -> `<=`.
    - Old rate returned.
    - `BUFFER_COOLING_ALPHA_UP` 0.03.
    - `list(profile)` -> `profile`.
    - Gains clip dropped.
    - `HOUSE_LOSS_ALPHA` 0.04.
    - Trust region 1.0.
    - Void zeroing `False`.
    - `max(0, ...)` dropped.
    - Anchor two-zone branch `False`.
    - Anchor rounding to 3 places.
    - Scale-reset zeroing dropped.
  - `price_model.py`, against `tests/features_plan.py`:
    - `_newest_days` as the identity.
    - The fold's prune `False`.
    - `restore` unbounded.
    - `DAYS_SEEN_RETENTION` 89.
- Coordinator mutants against the whole `tests/features.py` (ev/mutants_coord.txt, driver ev/mutc.py):
  - C1, `_apply_buffer_cooling_rate(rate)` dropped: KILLED, 4 FAIL lines, first "buffer cooling learner: a sample a true hour on across the fold is accepted".
  - C2, the re-anchor counter write-back dropped: KILLED, 7 FAIL lines, first "an inexpressible measurement resets, not clips onto a bound".
  - Both restored, worktree clean.
- Finder's probe `probe_price_days.py`: `retained_keys_slope=2.00 keys/day` at 14c2dbc9fb and `0.00` at the head. `--null` at the head reads `0.00`. So the probe moves only under the defect.
- `m3_learner_freeze.py` is flat by design, as the body states. I did not re-run it this round; the third verdict ran it at both ends (`contaminated_ingest=0`). Its companion, the mutation table above, moves.
- Survivor triage: `r11_fabric_alpha_tie.py` reads `RESULT tie_max_ulps=1` and `RESULT nonties_differing=0` at the head, as the triage states. This harness is the fixer's, and the body discloses it as added there.
- `r10_dead_rate_limit.py` at the head: `RESULT binds=0` over `points=181440`.
- Architecture: `score.py --diff 14c2dbc9fb` at the head prints `Architecture score: dS +0.0270 IMPROVES`, `coord_footprint 2533 -> 2486`, a fall of 47 (ev/archscore_diff.txt).
- `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. The three-dot `tests/structure_budgets.json` moves only down: `class_excess_loc` 17187->17091, `functions_cc_over_15` 26->25, `max_class_loc` 7754->7658, `module_excess_loc` 21590->21420.
- Freeze: three-dot, `tests/features_frozen_budgets.json` `lines` goes 105814 -> 105813, a fall, not a raise. `tests/features.py` has 105813 lines. `features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))`. No `*_budgets.json` key rises in the three-dot diff, so step 14's raise judgement has nothing to judge at this head. `budget-raise-gate` is success.
- VERSION, the manifest version, RELEASE_NOTES.md, `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` have an empty three-dot diff. The golden drift lane is cited from CI (`tests / fast` shards 1, 3 and 4 success) and not re-run.
- Heavy runs cited, not re-run: `tests / mutation`, `tests / closures`, `tests / coverage`, `tests / replay`, `arch-score` and `governance / instrument-self-tests` are success at this head.
- Closing self-audit: `carry_audit.py check` over this verdict exits 0 (ev/carry_audit.txt). `carry_audit.py pr 3947` over the body and comments reads `3 routed, 0 unrouted, 0 bad destination(s)`.

## Red checks

- `gate` and `tests / fast (3.14, 2/4)`: inherited from main (the HPO_FAST_SHARD leak in the run_part harness, hotfix #3974), and reproduced identically at the merge base above. The body's `## Red checks` names it. Under the owner's rule this red does not block. This branch owes no root-cause answer for it.
- `tests / nightly-status`: red, not in `owed-reds`, so it is not answered here.

## Notes

- Note: stale-body: the body's `## Raise justification`, the `--record` sentence in `## Head` and Carry 1 of `## Forward-carry` describe a freeze raise of 105810 -> 106175 and a port still owed. At this head the port is done: merge 4efe24afd2 moved the checks to `tests/features_surface.py` and `tests/features_plan.py`, and the cap falls by one. The body does not describe that resolution. Carry: dismissed: paperwork in this PR's own body; no stage's work changes
- Note: red-figure: the body says shard 2/4 `tests/entities.py` reads `a3:roster`, `a3:orjson` and `a3:finite` FAIL lines. Those lines are printed inside checks that pass (their mutant controls), at the base and at the head alike. The one failing check is the U5 run_part check named above. Carry: dismissed: the red's cause and attribution stand as the body states; only its quoted line is imprecise
- Note: round-five: by fix-review's round rule a re-cut is owed from the fourth round. No round blocked on this diff's code: the blocks were the tests freeze (resolved by the port), a CI timing red and main's inherited red. Whether a re-cut is owed is the orchestrator's ruling. Carry: dismissed: the orchestrator's ruling at merge, not a stage's brief

## Findings

none
