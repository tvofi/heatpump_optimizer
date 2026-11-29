Fix review: blocked dc637424e0d6c79895abaed64019a74c8296e786 ci-red: pr-contract / pr-contract failed closed at this head (codescan_wait: codeql jobs not listed finished after 600 s), so gate is red; the code review found nothing to block

bus-nonce: 0cfdf62f5426d2f08bb77a436a94b974

## Block

- `merge_train.py classify dc637424e0d6c79895abaed64019a74c8296e786 --pr 3947` exited 4 (APPROVAL-OWED) at 12:43Z and on a second read. After the raise's approval landed (`budget-raise-gate / budget-raise-gate` id 141361847028 success), it exited 1 on four reads, the first untimed (after 13:28Z) and then 13:43:18Z, 13:44:25Z and 13:45:32Z: `RED dc637424e0d6c79895abaed64019a74c8296e786 pending: none red: gate` (ev/classify-log.txt).
- `gate` (id 141361817619) is red on `pr-contract / pr-contract` (job 141358024076), which is in the `owed-reds` set. Its log reads `FAIL closed: this run's codeql jobs were not listed finished after 600 s` in the `codescan_wait.py --pr 3947` step, 13:18:19Z to 13:28:19Z. The same job's later steps pass: preflight `clean`, `FIGURES: 15 resolved, 2 not verified, 0 refused`, `no version edit`, `CARRY-AUDIT: ... 0 unrouted, 0 bad destination(s)`. That run's codeql jobs (141357571346, 141357540936, 141357540282) concluded success.
- The red is CI timing, not this diff's code, tests or harness. The head nonetheless takes no merge verdict while it is red (C8). What is owed is a re-run of `pr-contract` at this head; the measurements below then stand for this head unchanged (C4).

Round: third verdict on this PR. The first was `Fix review: blocked 614cc5f1087f924b8dcdeae669be91d24e08adb0 tests-frozen` (verdict/3947 27640514e0, and probe/rev-3947-904295aa). The second was `Fix review: merge 43a1c3ac44a2d49157b705f4c3e567704f799fbc` with `pending-ci: gate` (probe/rev-3947-48160eba, 3f62e116cd). This head dc637424e0 is github-actions' `ci: merge main` of 04c40aaed4 onto 43a1c3ac44. `review_carry.py 43a1c3ac44 dc637424e0` prints `CARRY` (ev/review_carry.txt). I still re-measured the whole three-dot diff against the merge base 04c40aaed4 at this head, because the prior verdict never saw a green CI.

## Evidence

- Head reviewed: dc637424e0d6c79895abaed64019a74c8296e786 (ev/HEAD.txt). It is the live head of `fix/r11-arch-fabric-learner` (`git ls-remote`), with merge base 04c40aaed423bbfc946934a909a6b53792c9f226. `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Merges with main: `git merge-tree --write-tree origin/main dc637424e0` against origin/main b34a7a2386 exits 0. The only conflict is `LEDGER-MERGE: resolved tests/closures.json` (ev/merge_tree.txt).
- Delta since the second verdict's head: main's merge only. Main's production changes in it are in 14 files. Their one hunk in `coordinator.py` is `duty_switch.planner_fields(self, ctx._config)` at line 6087, outside the five methods this diff edits. `fabric_learning.py` and `price_model.py` are untouched by it, so step 12 widens nothing.
- CI before the approval: classify printed `APPROVAL-OWED dc637424e0d6c79895abaed64019a74c8296e786 1 budget raise(s), first tests/features_frozen_budgets.json: lines: 105810 -> 106175 (a cap went up): a raise is the owner's (0013): no decisive review by tvofi (id 70032254) on this pull request`. After the approval it reads RED (`## Block`).
- Production diff (three-dot, `-- custom_components`): `3 files changed, 360 insertions(+), 214 deletions(-)`, the same figure the body and the second verdict state.
- Mutation proof, re-run by me at this head in a separate worktree, each mutant restored after its run (ev/mutants.txt). All 14 were killed.
  - Ten `fabric_learning.py` mutants, each against the fabric block (`features_block.py '# -- fabric_learning: the fabric folds' '# -- \`_record_quiet_comfort_period\`'`): the alpha choice to `observed > rate`; the end gate `False`; `dt_h <` to `<=` the minimum; `list(profile)` to `profile`; the clip removed; the void zeroing `False`; `max(0, ...)` dropped; the anchor ratio dropped; `LEARNER_TRUST_REGION` 1.0; the scale-reset zeroing dropped. Each names its failing fabric check.
  - Two `coordinator.py` mutants against the whole `tests/features.py`. The first drops the samples write-back after `reanchor_learned` and fails "an inexpressible measurement resets, not clips onto a bound". The second applies `observed` for `rate` and gives rc=1. My driver's FAIL grep printed an `ok` line containing "FAILS" for that one, so its rc is the evidence.
  - Two `price_model.py` mutants against the whole `tests/features.py`: the fold's `if learned:` prune set to `False`, and `restore` unbounded (`{str(d) for d in days}`). Both give rc=1; the same FAIL-grep caveat applies, so their rc is the evidence.
  - Restored, the block reads `ALL 12 FEATURES BLOCK PASSED` and the whole script reads `ALL 6421 FEATURE CHECKS PASSED` (ev/fabric_block_head.txt, ev/features_head_tail.txt). The body's 6290 is the count at 598dc6269a, before later main merges added checks.
- Finder's harnesses, run by me at the merge base and at the head (ev/probe_*.txt, ev/m3_*.txt):
  - `probe_price_days.py`: `RESULT retained_keys_slope=2.00 keys/day` at the base and `0.00` at the head. `--null` reads `0.00` at both ends, so the harness moves only under the defect.
  - `m3_learner_freeze.py`: `RESULT contaminated_ingest=0 count` at both ends. It is flat by design, as the body states. Its companion is the mutation table above.
- Survivor triage: `r11_fabric_alpha_tie.py` reads `RESULT tie_max_ulps=1` and `RESULT nonties_differing=0` at the head (ev/alpha_tie_head.txt), as the triage file states. I checked the equivalence by reading the code. At observed == rate both arms give `(1-a)*rate + a*rate`. The harness is the fixer's, and the body discloses it as added there.
- The start-difference gate removed in `fold_buffer_cooling`: past `buffer_temp > previous_temp`, start_delta >= end_delta, so the end gate decides. With NaN inputs both versions fall through to the same comparisons. It is equivalent.
- Behaviour moves stated in the body:
  - `grep -n '_internal_gains_profile' custom_components/heatpump_optimizer/*.py` hits `coordinator.py` only. Each outward read copies (`list(...)` at 4259, rounded comprehensions at 4692 and 7807).
  - `grep -n "_price_learner.fold(" ...` gives one caller, `coordinator.py:8386`.
  - `HOUSE_LOSS_MAX_STEP` and the `BUFFER_COOLING_*` constants are read through `fabric_learning` only. The tree's other hits are `r10_dead_rate_limit.py`'s fallback and `const.py`'s unrelated `BUFFER_COOLING_RATE_*`.
- `r10_dead_rate_limit.py` at the head: `RESULT binds=0`, digest 3187402b35, as the body states (ev/r10_dead_rate_limit.txt).
- Architecture: `score.py --diff 04c40aaed4` at the head reads `Architecture score: dS +0.0270 IMPROVES`, `coord_footprint 2533 -> 2486`, the same fall of 47 the body reads against 258b090997 (2534 -> 2487) (ev/archscore.txt). `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`. The `structure_budgets.json` keys move only down: `class_excess_loc` -96, `max_class_loc` -96, `module_excess_loc` -170, `functions_cc_over_15` -1.
- Raise, `tests/features_frozen_budgets.json` `lines` 105810 -> 106175:
  - `git diff --numstat 04c40aaed4...HEAD -- tests/features.py` prints `368 3`. `tests/features.py` is 105810 lines at the base and 106175 at the head, so the raise is exactly this diff's net growth.
  - `features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))`. Null control: the manifest at 106174 reads `REFUSED (1 refusal(s))` (ev/features_freeze_*.txt).
  - Payments judged: 1 (seam scripts) is refused on the measured CI-budget and closure grounds. 2 would delete working tests that kill mutants, as the mutants above show. 3 routes around the seam rule. I found no payment that improves the code and nets the lines out.
  - The approval itself follows this verdict (mandate 6893738184). I did not read that mandate comment: this seat has no read of an issue comment by id. `budget-raise-gate`'s mandate check reads it when the approval lands.
- VERSION, the manifest version, RELEASE_NOTES.md and both claim files have an empty three-dot diff. The golden drift lane is cited from the body's scoped gate and CI, not re-run (fix-review step 11).
- Closing self-audit: `carry_audit.py check` over the body's `## Forward-carry` and `## Friction` sections and this verdict exits 0 (ev/carry_audit.txt). The packet's run over the full body reads `1 routed, 0 unrouted, 0 bad destination(s)`.

## Red checks

- `budget-raise-gate / budget-raise-gate`: it was red until the mandated approval landed, and is now success (141361847028). The body's `## Red checks` answers it.
- `pr-contract / pr-contract` (job 141358024076): `codescan_wait.py` failed closed after 600 s while that run's codeql jobs were still unfinished. All three later concluded success. The cause is CI scheduling, not this diff, and the body does not yet answer it.
- `gate` (141361817619): the required units' aggregate, red on `pr-contract`. It has no cause of its own.
- `tests / nightly-status` is red and is not in the `owed-reds` set, so it is not answered here.

## Notes

- Note: root-cause-unanswered: pr-contract: the body names no answer to this red, which arose after its last edit. The candidate is `codescan_wait.py`'s fixed 600 s window against codeql jobs that finished later. Carry: dismissed: CI timing outside the diff; the orchestrator re-runs the check
- Note: stale-head: the body's `## Head` names 43a1c3ac44 as the head. The live head is the bot's main merge dc637424e0, which `review_carry.py` carries. Carry: dismissed: paperwork; the train re-reads the head
- Note: figure-base: the body's score and raise figures are stated against 258b090997. At this head's merge base 04c40aaed4 they re-derive to the same dS +0.0270, a fall of 47, and +365. Carry: dismissed: figures re-derived at this head, no change owed

## Findings

none
