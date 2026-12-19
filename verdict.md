Fix review: merge a342aedd3c5ca522d0705240b2f7b09865a7fe7c

bus-nonce: 72143a67844a043c3641ca03403583cb
pending-ci: gate

## Scope

Round 2 on #4349, a delta review (tvofi 2026-11-09). The prior verdict `probe/rev-4349-3550f2d7` was `blocked mutation-vacuous` at 5a0fe7e3878c032cd7d2303e776a7985feb8c1c1. This review covers `git diff 5a0fe7e3878c032cd7d2303e776a7985feb8c1c1 a342aedd3c5ca522d0705240b2f7b09865a7fe7c`, restricted to the PR's own files (21 paths, from merge base 3b50a93d).

Over those files, the delta has two parts:
- The repair commits 38a2fd7d05 and 148d90f96a. Together they touch only `tests/features_inputs.py` (+33) and `tests/features_surface.py` (+12), and change no production line (`ev/merge.txt`).
- Main's merge a342aedd. That merge brings in `coordinator.py` and `structure_budgets.json`, both from main.

No production delta widens the review.

## Evidence

- RESULT prior block re-run: I ran the prior reviewer's driver (`ev/mut.py`, unchanged; worktree at this head) over its 20 mutants. The result is 19 KILLED and 1 SURVIVED (`ev/mutants.txt`). Each of the 7 prior survivors is accounted for:
  - coefficient CLAMP_DROP: KILLED by "a negative-slope window folds the coefficient to 0.005 kW/K, a steep one to 2.0, never past either bound" (-0.024 against 0.005).
  - `COEFF_RANGE_KW_PER_K` lower bound dropped: KILLED by the same check.
  - tau inner CLAMP_DROP: KILLED by "decay-time target clamped to 48 h on slow cooling and to 0.25 h on fast cooling; tau never leaves the range" (14.4937 against 11.9).
  - `TAU_RANGE_H` upper bound to 1e6: KILLED by the same check.
  - `TAU_RANGE_H` lower bound to 1e-6: KILLED by the same check (9.50902 against 9.5125).
  - `process_plant.py` `all` -> `any`: KILLED by "#4244 part 2: two room-source slots, one lower and one upper, host the room heat source at the upper zone; both lower, the lower" (`b upper` reads `lower_zone`).
  - tau outer CLAMP_DROP: SURVIVED. It is equivalent; see the next item.
  - The 13 mutants killed in round 1 stay killed. The worktree is clean after the run.
- RESULT outer-clamp equivalence, verified with my own sweep (`ev/outer_clamp_sweep.py`, reviewer-built, output in `ev/outer_clamp_sweep.txt`):
  - The stored presets read masonry 10.0, stove 1.5, fireplace 0.5 and other-stored 4.0. All are inside `TAU_RANGE_H` (0.25, 48.0).
  - `tau_learned` requires the decay option to be empty, so the starting tau is the preset's `tau_h` or a learned `st.tau_h`.
  - A learned tau comes either from this fold or from `_restore_learned`. The restore drops 100 h and 0.1 h and keeps 12 h.
  - The only writers of `tau_h=` in `custom_components/` are `_fold_tau` and a carry of `prev.tau_h` (room_source.py:492, :520).
  - `TAU_ALPHA` is 0.05, so each step is a convex combination of two in-range values.
  - Over 200000 random reachable (tau0, x0>x1>=3 K, dt) samples, the outer clamp bound at 0.
  - Null control: from an unreachable start of 100 h the head gives 48.0 and the unclamped step gives 95.24, so the sweep does detect a binding clamp.
  - The body says no survivor_triage anchor exists for the line-519 call, because `mutation_table.py` draws CLAMP_DROP on the `_clamp` helper, not on the call. I did not re-run `--list` to confirm this.
- RESULT new checks fail for the stated reason: every kill above fails on the named new check, with the bound value in its detail. The repair adds tests only, so no pinned check can pass with the fix reverted beyond what round 1 measured.
- RESULT head checks (`ev/head_tests.txt`): `ALL 157 FEATURE CHECKS (inputs) PASSED` and `ALL 825 FEATURE CHECKS (surface) PASSED`, matching the body's 157 and 825.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT main merge carries nothing of its own: `git merge-tree --write-tree a342aedd^1 a342aedd^2` gives tree 6aaca89134e0, which equals the head's tree. The ledger driver resolved `tests/structure_budgets.json`, and its rows are the sum of both deltas (`ev/merge.txt`).
- RESULT merges with current main: `git merge-tree --write-tree origin/main a342aedd` exits 0 (origin/main 53aa12f88f57). The driver resolved `tests/closures.json` (LEDGER-MERGE). No conflict.
- RESULT roster carry: #4353 is merged (23590501, 2026-12-19T07:11Z, on origin/main).
  - It adds the room-source rows to `topology.py`'s setup slots, generated from `room_source.ENTITY_ROLES` (slots A and B x surface, power and flag).
  - It deletes all six `CONF_ROOM_SOURCE_{A,B}_{FLAG,POWER,SURFACE}_ENTITY: _ROOM_SIDE` rows from `tests/entities.py` `_UNPUBLISHED_ROLES`.
  - It adds the check "room-source roles are setup slots exactly when the model reads them".
  - The body's dismissal "delivered by #4353" holds. This was read by a scout subagent from the merge commit's diff.
- RESULT D12: the zones-axis row that was missing in round 1 (two slots, mixed lower and upper) is now in the body's matrix and tested. I found no other reachable row missing from the delta.
- RESULT CI:
  - `merge_train.py classify a342aedd... --pr 4349` printed `WAIT ... pending: gate red: none` on every poll at least 60 s apart, from 08:23 to 08:50 UTC (about 30 min), when I stopped polling (`ev/classify.log`). The packet's `required-red` for `gate` comes from its GraphQL read failing (HTTP 403). classify's REST read reports `gate` pending.
  - The cloud CI ref `ciproxy/4349-a342aedd` reads `VERDICT: PASS` at exactly this head (`ev/ciproxy_RESULT.md`): run.sh SCOPED 34 scripts rc 0 (stress alone, 859 s), 83 self-tests, structure, policy_lint, brief_lint and no-copies all rc 0. Per the owner ruling of 2026-12-16, I read that RESULT in place of the GitHub gate.
  - `owed-reds` printed 22 contexts (`ev/owed_reds.txt`). The live reds `budget-raise-gate`, `tests / mutation` and `tests / coverage-ratchet` are answered under the body's `## Red checks`. `tests / nightly-status` is outside the owed set.
- RESULT VERSION, the manifest version and the notes heading are not among the PR's paths.

## Notes

- Note: stale-figure: the `## Raise justification` absolute figures (16415->16416 and so on, against 88f91c73b8) are stale against the current merge base, but the +1 deltas still agree. Also, `## Head` repeats the e5e85b56 paragraph twice. Carry: dismissed: paperwork, the deltas agree and the raise is under mandate 7761231887

## Findings

none

## Friction

none
