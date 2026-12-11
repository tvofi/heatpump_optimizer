Fix review: merge 381e25c576ce7464eea61e22bcebd11911d0e500

bus-nonce: 56e244d9fb21f8d541e512a2cad84648
pending-ci: gate

## Scope

Round 3. This is a later round over the reviewed head e0def7fccd666fa549b066abbc02eef549bf3751 (fix-review.md step 12). The head moved only by merges of origin/main. `review_carry.py e0def7fccd 381e25c576` prints `FRESH-REVIEW` because 11c99c9baa is not the automatic merge of its parents (ev/review_carry.txt). So this round reviews that merge's resolution. The PR's own three-dot diff (`git diff $(git merge-base origin/main H)...H`, base 436c55a491 at the reviewed head and 9fcab2c0e8 at this head) touches the same 30 files in both. A per-file comparison of the two patches (ev/own_diff_delta.txt) differs only in 4 files:
- `docs/automations.md`: context lines, from main's newer receipt row.
- `tests/closures.json`: context lines, from main's neighbouring entries.
- `tests/golden/claimed_drift.txt`: the stamp-comment context, v10.2.4 -> v10.3.1.
- `tests/structure_budgets.json`: each metric the PR moves moves by the same amount from main's re-recorded values: `class_excess_loc` -7, `max_class_loc` -7, `module_excess_loc` -6.

No `custom_components/` hunk of the PR's own diff changed, so nothing widens the review.

## Evidence

- RESULT previous verdict at e0def7fccd: `merge`, with one note (figure-stale) and no block. Nothing is left to resolve.
- RESULT own-diff delta: no production hunk moved (ev/own_diff_delta.txt). The structure deltas are unchanged in size, and `tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (ev/head_checks.txt).
- RESULT at head (ev/head_checks.txt):
  - `tests/config_flow_steps.py`: `ALL 823 checks PASSED`
  - `tests/features_actuation.py`: `ALL 134 FEATURE CHECKS (ACTUATION SEAM) PASSED`
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED`
- RESULT finder's harness `dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py` gives the same output at both ends and across 3 runs at the head (ev/finder_harness_head_x3.txt, ev/finder_harness_reviewed.txt): `effect_nolever=0`, `effect_ecl=3`, `effect_number=1`, `effect_dhw=1`, `suppressing_published_with_no_effect=0`. The previous verdict quoted `effect_dhw=2`. At e0def7fccd itself the harness prints `effect_dhw=1` today, so that difference does not come from this delta. Either value is non-zero, so the harness's RESULT metric holds.
- RESULT vacuous probe (round note) at this head: `VACUOUS-PROBE: FAIL -- ... rule A 0, B 0, C 3 (3 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt). The probe does not parse the body's answers at its `Vacuous probe (round note) at 11c99c9baa` paragraph, which records each of the three as KILLED with its null. I re-ran all three from `--spec-out` (ev/vp_spec.json) with `mutant_run.py --root <head worktree> --spec`:
  - `KILLED coordinator.py:3935:LINE_REVERT` by `tests/features_actuation.py`, `SURVIVED NULL` (ev/mutant_coord3935.txt)
  - `KILLED config_flow.py:1928:LINE_REVERT` and `KILLED config_flow.py:1929:LINE_REVERT` by `tests/config_flow_steps.py`, `SURVIVED NULL` (ev/mutant_cf1928_1929.txt)

  The finding is settled; no mutation-vacuous block is owed.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 381e25c576` rc 0 (ev/merge_tree.txt).
- RESULT VERSION, manifest and RELEASE_NOTES.md: the three-dot diff over them is empty.
- RESULT head: the PR API reports head 381e25c576ce7464eea61e22bcebd11911d0e500, and the body's `## Head` names it.
- RESULT classify: `merge_train.py classify 381e25c576 --pr 4155` polled every ~75 s from 08:14 to 08:46 UTC, each time rc 3 `WAIT 381e25c576ce7464eea61e22bcebd11911d0e500 pending: gate red: none` (ev/classify_log.txt). Nothing is red. `pending-ci: gate` is above, for the relay to post once CI is green at this head. The owed-reds set is in ev/owed.txt.
- Not re-derived: `env_drift.py --all`, the archscore dS and the structure record figures. The claim-file delta is the stamp comment only; I cite CI's `tests` and `arch-score` lanes.

## Findings

- Note: instrument-parse: `vacuous_probe.py` (proto/vacuous-probe) reports rule C UNMEASURED for three line reverts that the body records as KILLED in prose (`config_flow.py:1928:LINE_REVERT`... `KILLED`). My re-run confirms they are killed (Evidence). Carry: dismissed: a parse limit of an out-of-tree prototype probe, no defect in this PR

## Friction

- `review_packet.py` reports `classify unreadable` (GraphQL is unavailable in cloud sessions), while `merge_train.py classify` reads the head. `mutant_run.py --spec` from a worktree copies the main checkout unless `--root` is given; my first run refused `old text occurs 0 times`. Carry: dismissed: known cloud-session instrument noise and a seat invocation slip, no change owed by this PR
