Fix review: merge 4ae5f6d3f1676f85017347f9765e6c0ba5350634

bus-nonce: 6344fe97504e46ebf3797dbdf8ee5666
pending-ci: tests / closure-scope, tests / nightly-status, tests / mutation, governance / env-matrix, governance / policy-docs, tests / briefs, governance / instrument-self-tests

Round 3 of this PR's review. This is a delta round over the reviewed head 9a417e05fb8108cdf001e6837508061a9926b2b5. The PR head moved to 8d9c0cb2600bcdaba88037cbc1ca95cc83e439e3 (github-actions `ci: merge main`) during the review. `review_carry.py 4ae5f6d3f1 8d9c0cb260` prints `CARRY`, and the killing checks were re-run at 8d9c0cb260.

## Findings

- Follow-up: D12 row m7 (mapped role, cooling) is still not driven by a check. Round 1's structural verification at `pump_arbiter.py:1364` stands, because the PR's own production diff is byte-identical to round 2's. Carry: dismissed: structurally verified at pump_arbiter.py:1364, the flag path is m6's; carried over from rounds 1-2 unchanged

## Evidence

- Round-2 block 1 is resolved. Commit 39c42aa1b5 adds the row `"future start, short hot water"` to `tests/features_plan.py`: `("space", 11:58:00)` against `_rc_short` at 11:52:00 with `duty="dhw"`, expecting `dhw`. This is the check round 2 asked for.
  - Mutant: `duty_switch.py:662`, `utc_elapsed_seconds(now, since) < 0.0` changed to `< -1e9` (ev/mutant_M7.diff), on git-archive copies of each head.
  - At 4ae5f6d3f1 the head prints `ALL 217 FEATURE CHECKS (PLAN SEAM) PASSED` with rc=0. The mutant prints `1 of 217 FEATURE CHECKS (PLAN SEAM) FAILED` with rc=1, failing on the `#3529 m3/m8` check with `'future start, short hot water': 'space'`. That is the reason the fix gives (ev/features_plan_head.txt, ev/features_plan_M7.txt).
  - At 8d9c0cb260 the result is the same: head 217 passed with rc=0, mutant 1 of 217 failed with rc=1 (ev/features_plan_8d9c_*.txt).
  - Under `cloud-setup.sh --kernels`, the head is red on none of SkylakeX, Haswell, Sandybridge and Nehalem. The mutant is red on all four (ev/kernels_head.txt, ev/kernels_M7.txt).
- Round-2 block 2 is resolved. At 4ae5f6d3f1, `vacuous_probe.py` prints `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt). The body records the coordinator.py:6185/6190 line-revert PROOF.
- Delta: the PR's own diff under `custom_components/` is byte-identical between the two heads. I compared the `+`/`-` lines of each three-dot diff against its own merge base. The delta is tests only (features_plan.py, features.py), mutation-ledger pins and main merges, so the review is not widened.
- `tests/features.py` at 4ae5f6d3f1 on a git-archive copy prints `1 of 6461 FEATURE CHECKS FAILED`. The one failure is `and the path that proceeds still stamps a resolvable recorded_at (#363)` with `recorded_at = 'unknown'`. Its cause is that the copy has no `.git`, so the HEAD sha cannot be resolved. The diff does not cause it, and CI's checkout judges it (ev/features_head.txt). Carry: dismissed: evidence, not a finding
- `python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`. The `module_excess_loc` +5 raise is unchanged from earlier rounds, apart from being rebased by the ledger driver to 21557->21562. The body has a `## Raise justification` with its `Architecture score` line and mandate.
- The claim files (`tests/golden/claimed_drift.txt`, `tests/golden/config_flow.json`) are unchanged against round 2's own diff. My `env_drift.py --all` re-run hit my 220 s bound before finishing (ev/env_drift.txt), so it is not re-verified this round. Carry: dismissed: evidence, not a finding
- `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched (ev/version_untouched.txt is empty).
- `git merge-tree --write-tree origin/main` gives rc=0 at 4ae5f6d3f1 and rc=0 at 8d9c0cb260 (ev/merge_tree_8d9c.txt).
- CI: no check run was ever created at 4ae5f6d3f1. At 8d9c0cb260, `merge_train.py classify` printed `WAIT 8d9c0cb2600bcdaba88037cbc1ca95cc83e439e3 pending: gate red: none` throughout the poll (ev/classify_poll*.txt). `budget-raise-gate` is red by design until the approval of the raise, and the body's `## Red checks` answers it. Seven contexts are still queued and are listed in `pending-ci`.
- The review packet refused `head-ready` because its live-head read uses GraphQL, which this seat cannot reach. I read the head by REST (ev/HEAD.txt, ev/HEAD_live.txt).
- Seat comms: init ran, the heartbeat ran under Monitor, and ckpt and inbox ran. One command arrived: CMD 1 NOTE, saying the head moved to 8d9c0cb2 and the 4ae5f6d3 findings carry. Re-running at 8d9c0cb260 applied it.
