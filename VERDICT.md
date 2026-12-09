Fix review: merge 5c03be994f5f2ea2ab89aa35541499ef17ab92b8

bus-nonce: 485a04f3d1f76bc9779a6c3868c95bf9

Round: 3 (round 1 blocked at 26e3493404; round 2 blocked at a7f26bbb2a, class-open on the `UnflaggedCharge` episode across the `async_learn_dynamics` freeze paths). This round reviews the delta. The PR's own delta is `4f9fde02d6..7e89848da6`: five commits that change `dhw_learning.py`, `tests/features_inputs.py` and four mutation-ledger rows. Head 5c03be994f merges 7e89848da6 and is tree-identical to it (`git diff --stat 7e89848da6 5c03be994f` is empty). The rest of the two-dot range is main's own history (#4106, selftest-absorb), which reached the branch through `4f9fde02d6 ci: merge main`. That production delta touches only lines this PR added to `UnflaggedCharge` and `DhwProfileLearner.async_learn_dynamics`/`_learn_fall`. I widened the review to exactly the already-reviewed path that `cleared=True` puts at risk: `_learn_fall`'s draw-freeze guard (`dhw_learning.py:673`), where a released fall now skips the `Sample.TANK_DRAW` freeze in force at release. Held falls were admitted under `readable = not occupied`, which asks the same freeze with `NO_EVIDENCE`. `Evidence(charge_open=False)` equals `NO_EVIDENCE` (`learning_freeze.py:94,99`), and a held fall is always unheated, so the bypass re-asks nothing that was not already asked.

## Findings

- Follow-up: the end call on the short-interval arm (`dt_h <= 0.02`) has no check of its own. As a hand mutant (`ev/mutant_shortdt.out`), calling `end()` only when `dt_h > DHW_COOLING_MAX_SAMPLE_HOURS` leaves `tests/features_inputs.py` at `ALL 55 FEATURE CHECKS (inputs) PASSED`. The body's `:634 CALL_DEL` is killed by `_uf_cut["gap@4"]`, but only the 7 h gap side of that branch is driven. Carry: dismissed: the arm is one branch and one call with the pinned gap side, its effect is a resample within 72 s, and no measured booking is at stake; the line itself is mutation-proven

## Notes

Note: stale-head: the body's `## Head` names 7e89848da6, but the PR head is 5c03be994f, a tree-identical merge of it (empty diff). Every figure taken at 7e89848da6 or 8d689d0c48 describes this tree. Carry: dismissed: paperwork, tree-identical head

## Evidence

- Head re-read over REST: `pulls/4173 .head.sha` = 5c03be994f5f2ea2ab89aa35541499ef17ab92b8 (`ev/head_reread.txt`), measured in a detached worktree at it.
- Roles current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- CI: `merge_train.py classify 5c03be994f... --pr 4173` -> `GREEN 5c03be994f5f2ea2ab89aa35541499ef17ab92b8 pending: none red: none`, rc 0 (`ev/classify.1.out`, `ev/classify.2.out`). `tests / nightly-status` reads failure in the packet's digest, but it is outside `merge_train.py owed-reds` and owes nothing.
- review_packet's `head-ready` refusal is classify's GraphQL 403 at render time. I read the head over REST and re-ran classify directly, and it returned GREEN.
- Merge: `git merge-tree --write-tree origin/main 5c03be994f...` rc 0 (`LEDGER-MERGE: resolved tests/closures.json`).
- Round-2 block resolved: `_uf_cut` drives the draw arm under a plant freeze at 3/4/5, an away freeze at 4 and a 7 h gap at 4, each against the unmetered learner (null control) and the 4 K draw equivalent. This is the block's clearance condition. `_uf_skip` pins the freeze or gap on the fall's own interval as unlearned, metered or not. `_uf_edges["frozen"]` now equals `dip_none` instead of the vacuous 0.0.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` at head: `ALL 55 FEATURE CHECKS (inputs) PASSED` (`ev/features_inputs.head.out`). It also passes under every kernel: `cloud-setup.sh --kernels` -> `ran SkylakeX Haswell Sandybridge Nehalem; red on none` (`ev/kernels.out`).
- Mutation (reviewer's hand driver, `ev/mutants.out`): all eight mutants are killed. They are: (1) delete the plant-freeze end; (2) delete the gap end; (3) delete the away `_learn_released(falls)`; (4) drop `cleared or`; (5) `_learn_released` without `cleared`; (6) `end()` returns `[]`; (7) `end()` at share 0; (8) gap arm keeps the episode. Each fails the `_uf_cut` check, which is the reason the fix states: the draw arm books the cut share or nothing instead of the unmetered booking. Mutants 3–5 also fail `_uf_edges`. The full production revert to 4f9fde02d6 fails the same two checks. The one survivor, the short-dt split, is under Findings.
- Vacuous probe (`proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (13 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.out`).
- Structure, `python3 tests/structure.py` at head on a clean tree: `class_excess_loc 16839 <= 16839`, `STRUCTURE RATCHET PASSED` (`ev/structure.out`). This matches the body. No `*_budgets.json` leaf rises, so no raise justification is owed.
- D12: the matrix adds the plant-freeze, away-inside-episode and sample-gap rows, each pinned in `_uf_cut`. The fix reads no new axis input. The rows marked unreached (buffer, valve, control surface, emitters, zones, cooling, combi) match the code path: only the tank thermometer, the presence freeze, the sample cadence and the counter reach it.
- Implausible-sample return: the body says it needs no end because `step`'s `SPAN_CLOSE_ALLOWANCE_H` releases at share 1. I accepted this from the code and did not run it.
- Untouched (three-dot): VERSION, manifest, RELEASE_NOTES, both claim files (`ev/untouched.out`, empty).
- Finder's harness (`m5_tankfall.py`) and companion: not re-run this round, because the body states them flat by design across this delta: neither drives a freeze or gap inside an episode. Heavy `tests / mutation` is cited from CI (green).
