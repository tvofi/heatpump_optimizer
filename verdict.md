Fix review: merge e81ed47cff00104781c24c862937bb183da0fa96

bus-nonce: a9f35267b2d496d0a7ccbc8c547ce234
pending-ci: prelude, arch-score / arch-score, budget-raise-gate / budget-raise-gate

## Notes

- Note: stale-figure: the body's rule C list cites `coordinator.py:1093`, `:6637`, `:10833` and `:10835`. The two main merges in this delta added four import lines above them, so at this head they are lines 1097, 6641, 10837 and 10839. `vacuous_probe.py` therefore prints `C LINE-REVERT UNMEASURED` for all four (`ev/vacuous_probe.txt`). I ran each revert at this head with `mutant_run.py --spec ev/spec_c4.json` against `tests/features_model.py`. All four printed `KILLED`, and the null printed `SURVIVED NULL` (`ev/probe_c4.txt`). The figure in the body is stale, but every mutant it names is killed. Carry: dismissed: paperwork; the killing evidence is in this verdict's ev/

## Findings

- The previous verdict's root-cause-detectable note (the killed-unpinned `tests / mutation` red at `sysid.py:2173`/`:2174`) is repaired in this delta by the pin commit 8fbecea968. Whether `tests / mutation` is green at this head is for CI to show; this verdict gives no figure for it. Carry: dismissed: the pins landed; CI re-grades the lane at this head

## Evidence

- Round: 4, a later round over the reviewed head 4c14696d9d, scope delta. fix-review.md says a re-cut is owed from the fourth round. This round follows round 3's `merge` verdict, and its delta holds no fixer production change, only two main merges and the ci-autofix pins. I am stating the round count so the orchestrator can apply that rule. I do not block on it, because the role file's block classes cover code, tests and harness, and this is none of them. `review_carry.py` printed `FRESH-REVIEW` because of 8fbecea968 (`ev/review_carry.txt`).
- RESULT delta composition: three first-parent commits. 6ccb0d1375 merges main 12c3eaaa, 9d52df45f0 merges main 6ece58f6, and e81ed47cff merges 8fbecea968, which adds two mutation-ledger pin files and nothing else. Each merge's tree is byte-identical to `git merge-tree --write-tree` of its parents, so each one is git-resolved. The claim and ledger drivers printed `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` and `LEDGER-MERGE: resolved` for closures.json and structure_budgets.json (`ev/merges.txt`).
- RESULT production delta: everything in it comes from main. It overlaps this PR's files only in `coordinator.py` and the card. Main's coordinator changes are wood-fuel pricing and settlement keys, a fuel argument to `ForecastArrays.series`, an inlined event read, and a `not flow_setpoint_driven(config)` field on `draw_range.Span`. None of them reads or writes this PR's flow-meter or house-heat state (`_flow_bias`, `observe_water`, `heat_energy` cycle, `book_measured`). I found no non-obvious risk, so the scope stays the delta. I re-ran the PR's own checks on the merged tree anyway (below).
- RESULT pins: the reviewer re-ran both pinned mutants inline. `end >= start` (pin 08744b80) and `* 2 <` (pin 2bf601e8) each make `tests/features_model.py` print `1 of 157 ... FAILED`. The restored null passed all 157 (`ev/pins.txt`).
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/features_model.py`, with PYTHONPATH=tests/hastub:custom_components:tests, printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_fm.txt`). A first run without PYTHONPATH failed on every kernel with `No module named 'homeassistant'`; that was the environment, not the code.
- RESULT harnesses at the head, all rc=0: `r11_flow_meter_house_nsub` printed `RESULT 300 1 1.5 +0.0000 +0.0000 2 0 +0.0000`, `r11_owner_flow_meter_house` printed `RESULT R3 EDT house_only scale=1.0047 bias=+0.47`, and `r11_sysid_measured_heat` printed `RESULT mixed r=1.15 lo=-4.34 hi=-4.05` (`ev/h_*.txt`).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: FAIL -- 8 changed production file(s); rule A 0, B 0, C 4`. All four C lines are measured KILLED (see the Note).
- RESULT env_drift: `env_drift.py --all 6ece58f66e` printed `CLAIMED config_flow: 9 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`, EXIT=0 (`ev/env_drift.txt`).
- RESULT structure: `tests/structure.py` printed `STRUCTURE RATCHET PASSED` (`ev/structure.txt`). Against main, the budget raise is unchanged from earlier rounds. It merges on the owner's approving review (budget-raise-gate), outside this verdict.
- RESULT VERSION, the manifest and RELEASE_NOTES.md are untouched in the three-dot diff from 6ece58f66e (`ev/version.txt`, empty).
- RESULT merge: `git merge-tree --write-tree origin/main e81ed47cff` exits 0, and the head already contains origin/main 6ece58f66e (`ev/merge_tree.txt`).
- RESULT D12: the delta reaches no D12 axis beyond those enumerated in earlier rounds. Its only branch-own change is ledger pins.
- The live PR head, read over REST, is e81ed47cff00104781c24c862937bb183da0fa96, the head I measured.
- The coordinator's note says `governance / instrument-self-tests` and `tests/guard_pins.py` pass on main since #4209/#4210, so a red on either at this head would be this PR's. That checks-state is not yet readable: `merge_train.py classify` printed `WAIT e81ed47cff... pending: gate red: none` (rc 3) at every poll from 08:55Z to 09:26Z (`ev/classify.txt`). Its `pending:` names nothing because the `CI code` and `CI edit` runs at this head (sha b3d7dc0794 of the merge ref) were still queued at 09:27Z. The REST check-runs at 09:27Z show `prelude`, `arch-score` and `budget-raise-gate` queued, `tests` and `governance` skipped by a superseded prelude, and no red (`ev/check_runs.txt`). So this verdict returns with `pending-ci`. No test or governance check has run at this head, `tests / mutation` and `governance / instrument-self-tests` included.
- review_packet could not read the head over GraphQL (403 from this seat), so its `head-ready` refusal comes from an unreadable source. I read check state with `merge_train.py classify` and the REST check-runs (`ev/classify.txt`, `ev/check_runs.txt`).
- `ev/spec_c4.json` and the inline pin re-runs are the reviewer's own work. The packet names no finder's harness.
