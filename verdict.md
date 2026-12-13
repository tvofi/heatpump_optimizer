Fix review: merge 77f775cd3ad36dfb972ec800d9b328f9b0fb6fbc

bus-nonce: 31282dabb48a8bc5199febb626f1c3a3
pending-ci: gate

## Scope

This is round 7 of this PR's review. It is a later round over the reviewed head 2513cf10b13a8fd16e749a99a72d9acb2912690e with scope `delta` (packet `## Review scope`, fix-review.md step 12). `review_carry.py 2513cf10b1 77f775cd3a` prints `FRESH-REVIEW`: c3ae6725c0 is not the automatic merge of its parents. It hand-resolves the claim file and adds the test and golden changes that answer the previous block. The delta is c3ae6725c0 (merges origin/main cf026a6036), 8d4577ded2 (merges c3ae6725c0) and 77f775cd3a (an automatic merge of origin/main f5c94d305a, #4265).

I compared the PR's own lines, each head against its own merge base (0670a3b6a6 and f5c94d305a), in ev/own_lines_compare.txt. They differ in four places:
- the added `"guard lever"` `_PREDICATE_PAIRS` row in `tests/config_flow_steps.py`;
- the `config_flow` claim line, restated for this diff;
- the `find_setting` options leaf in `tests/golden/config_flow.json`;
- `tests/structure_budgets.json`, re-based onto main's values with the same movement (`class_excess_loc` -7, `module_excess_loc` -6).

No line under `custom_components/` differs. Main's production changes in the delta (#4265: `__init__.py`, `off_restore.py`, `pump_arbiter.py`) touch no peak-guard, `power_guard`, `has_lever`, `GuardState` or `grid_connection` line, so nothing widens the scope.

## Evidence

- RESULT previous block (main-conflict, `has_lever` unflipped and the `config_flow` fixture stale): resolved.
  - At the head, `tests/config_flow_steps.py` prints `ALL 876 checks PASSED`, including `ok the pairs flip every when-predicate the registry carries (none unflipped)` (ev/head_config_flow_steps.txt).
  - `tests/golden.py --only config_flow` prints `ALL 1 GOLDEN SCENARIOS UNCHANGED` (ev/head_golden_config_flow.txt).
- RESULT null control on the new test row: with the `"guard lever"` pair deleted, `config_flow_steps.py` prints `1 of 876 checks FAILED`, namely `FAIL the pairs flip every when-predicate ... [unflipped 1 of 9]` (ev/null_drop_guard_lever_pair.txt). The file was restored.
- RESULT mutation, `has_lever` changed to `return True`. The mutant was restored after both runs.
  - `config_flow_steps.py` prints `3 of 876 checks FAILED`: the guard rows on lever-less arms, the `guard lever` pair moving nothing in the index, text and find views, and the census (ev/mutant_has_lever_true_cfs.txt).
  - `golden.py --only config_flow` exits 1 (ev/mutant_has_lever_true_golden.txt).
- RESULT line reverts at config_flow.py:1905 and 1906 (`when=power_guard.has_lever` dropped from each guard row): each makes `config_flow_steps.py` print `1 of 876 checks FAILED` on `the peak guard's rows render only where the guard has a lever` (ev/revert_cf_1905.txt, ev/revert_cf_1906.txt). This matches the body's `KILLED config_flow.py:1905/1906:LINE_REVERT`.
- RESULT `tests/features_actuation.py` at the head prints `ALL 204 FEATURE CHECKS (ACTUATION SEAM) PASSED` (ev/head_features_actuation.txt). The ledger's seven `killed_by` pins name this script.
- RESULT the body's golden figure, re-derived by a leaf-by-leaf parse of main's and the head's `tests/golden/config_flow.json` (my own script; ev/golden_leaf_compare.txt):
  - 12 leaves are present on main only, all the two `grid_connection` guard rows' fields;
  - 0 leaves are present on the head only;
  - 1 leaf changed, `find_setting.setting.config.options`, whose option set differs by exactly `grid_connection/peak_guard_enabled` and `grid_connection/peak_guard_margin_kw`.

  This matches the body.
- RESULT claim file: `claims-for: 10.4.4` equals VERSION 10.4.4. The single `config_flow` claim describes this branch's diff against its merge base f5c94d305a, which already contains #4244's move. The file's header rules say a claim describes exactly one diff and must differ from the baseline's, so dropping #4244's line is correct. The previous verdict's suggestion of a combined line is superseded by those rules.
- RESULT `env_drift.py --all` at the head against origin/main: `CLAIMED config_flow: 3 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56`, rc 0 (ev/env_drift_all.txt). Every moved fixture is claimed and every claim moved.
- RESULT `git merge-tree --write-tree origin/main 77f775cd3a` (origin/main f5c94d305a) prints tree 4f337c710b, rc 0 (ev/merge_tree.txt). The head contains origin/main.
- RESULT VERSION, manifest version and RELEASE_NOTES.md heading: the three-dot diff is empty (ev/version_untouched.txt, 0 bytes).
- RESULT `tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (ev/structure.txt).
- RESULT D12: the delta reaches no new axis. The added pair covers the lever-less arm (hot water off, no curve sink), the row the previous block named.
- RESULT head: the PR API reports head 77f775cd3ad36dfb972ec800d9b328f9b0fb6fbc with `mergeable_state: blocked`, i.e. pending checks or review, not dirty (ev/HEAD.txt). The body's `## Head` names this head.
- RESULT CI at the head, still pending. `merge_train.py classify 77f775cd3a --pr 4155` printed `WAIT 77f775cd3ad36dfb972ec800d9b328f9b0fb6fbc pending: gate red: none` (rc 3) at every poll from 06:44 to 07:16 UTC (ev/classify.log). The check-runs API at 07:16 (ev/check_runs.txt) reads:
  - `tests / closures`, `tests / coverage` and `tests / mutation` in progress;
  - `gate` (the roll-up) failure;
  - `tests / replay` failure, outside `merge_train.py owed-reds`, so owed no answer and no block;
  - every other context success or skipped.

  I returned with `pending-ci: gate` after the brief's ~30-minute bound. Carry: dismissed: evidence, not a finding

## Friction

- Friction: `review_packet.py` refuses `head-ready ... classify unreadable`, because GraphQL is unavailable in cloud sessions. `merge_train.py classify` reads over REST and was used instead. Carry: dismissed: known cloud-session instrument noise, recorded in earlier rounds; no change owed by this PR
- Friction: the round note's `vacuous_probe.py` at the head prints `rule C 2` (`config_flow.py:1905`/`1906 LINE-REVERT UNMEASURED`), although the body's `## Head` proof records `KILLED config_flow.py:1905:LINE_REVERT` and `KILLED config_flow.py:1906:LINE_REVERT` at those same lines. The probe does not parse that form. I ran both reverts myself and both are killed (see Evidence), so this is not a `mutation-vacuous` block. Carry: dismissed: probe parse miss on an answered line, measured killed here; the probe is a round-note overlay outside this PR
