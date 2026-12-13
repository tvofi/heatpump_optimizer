Fix review: merge 55c2b999210c6e5c7514430437d7500db94a48fd

bus-nonce: d89e505499e2f0b02cd7830871c81011
pending-ci: gate

## Scope

This is round 8 of this PR's review, a later round over the reviewed head 77f775cd3ad36dfb972ec800d9b328f9b0fb6fbc with scope `delta` (packet `## Review scope`, fix-review.md step 12). The delta is d02d7b9ca9, a hand merge of origin/main 2c6ade6f92 (#4252, #4179), and 55c2b99921, a no-ff merge of d02d7b9ca9. The two commits have the same tree, 840ff0ee8a. The only lines that are not main's are the docs/configuration.md conflict resolution, tests/closures.json (both new harness paths kept) and tests/structure_budgets.json (ev/resolution_cc.diff).

Main's production changes in the delta are coordinator.py, fabric_learning.py, optimizer.py and runs.py. None of their added or removed lines names `peak_guard`, `power_guard`, `has_lever`, `GuardState`, `grid_connection` or `suppress`: the count is 0. The peak guard's levers are hot-water suppression and the curve nudge. Neither feeds `power_caps_extra`, the input that #4179's on/off cap change reads. So nothing widens the scope.

## Evidence

- RESULT resolution of docs/configuration.md. Against main 2c6ade6f92, the head differs in exactly one line, the "Live peak guard" row (ev/head_vs_main_configuration_md.diff). That row is byte-identical to the reviewed head 77f775cd. Main's "Keep the plan under the main fuse" and "Power kept in silent mode" rows, from #4179, are kept verbatim.
- RESULT the peak guard row is true at this head. power_guard.py:61 `has_lever` returns `dhw_enabled_from_config(config) or any(config.get(key) for key in CURVE_SURFACE_KEYS)`. `CURVE_SURFACE_KEYS` holds the two ECL110 topics and the heat-curve displace entity (ev/has_lever.txt). config_flow.py:1905 and 1906 gate both guard rows `when=power_guard.has_lever`. This matches "offered only where at least one of the two exists" and "an ECL110 topic or a heat-curve entity".
- RESULT the fuse-cap row is true at this head. #4179's optimizer.py turns a cap under a clamped pump's floor into an Off step: `runs.off_under_floor(...)` feeds `off_steps`, and `new_cap = 0.0` under the floor. This matches "keeps the pump off at those steps and reports the shortfall".
- RESULT `tests/doc_claims.py` at the head prints `ALL 473 checks PASSED` (ev/doc_claims_tail.txt).
- RESULT `tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (ev/structure.txt). Each recorded value equals the measured value: `class_excess_loc 16804 <= 16804`, `max_class_loc 7522 <= 7522`, `module_excess_loc 21524 <= 21524`. Each value moved down from both parents, so this records no raise. `recorded_at` f5c94d305a is a commit.
- RESULT `git merge-tree --write-tree origin/main 55c2b999` prints a tree with rc 0 (ev/merge_tree.txt).
- RESULT VERSION, the manifest version and the RELEASE_NOTES.md heading are untouched: the three-dot diff is 0 bytes (ev/version_untouched.txt).
- RESULT golden lane: I could not run `tests/golden.py --only config_flow` locally. venv-ci lacks homeassistant, and venv-ha lacks scipy. The golden and replay lanes are cited from CI (see the CI line). The delta moves no golden fixture and neither claim file.
- RESULT previous findings: the round-7 verdict at 77f775cd carried no open finding. This delta breaks none of its RESULTs: no line under custom_components/ that is this PR's own changed. Carry: dismissed: evidence, not a finding
- RESULT head: the PR API reports head 55c2b999210c6e5c7514430437d7500db94a48fd, `mergeable_state: blocked`, which means pending checks or review, not dirty (ev/HEAD.txt).
- RESULT CI at the head is still pending. `merge_train.py classify 55c2b999 --pr 4155` printed `WAIT 55c2b999210c6e5c7514430437d7500db94a48fd pending: gate red: none` (rc 3) at every poll from 07:40 to 08:10 UTC (ev/classify.log). The check-runs API at 08:10 (ev/check_runs.txt) reads:
  - `tests / closures`, `tests / coverage` and `tests / mutation` in progress;
  - `gate` (the roll-up) failure;
  - `tests / replay` failure, as at the reviewed head. It is outside `merge_train.py owed-reds`, so it is owed no answer and blocks nothing;
  - every other context success or skipped.

  I return with `pending-ci: gate` after the brief's ~30-minute bound. Carry: dismissed: evidence, not a finding

## Friction

- Friction: `review_packet.py` refuses `head-ready ... classify unreadable` because GraphQL is unavailable in cloud sessions. `merge_train.py classify` reads over REST and was used instead. Carry: dismissed: known cloud-session instrument noise, recorded in earlier rounds; no change owed by this PR
