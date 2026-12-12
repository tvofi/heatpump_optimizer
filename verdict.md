Fix review: merge 51669eaf448320ac2b3045b97542e509b46f8484

bus-nonce: 3995dc720755114183ff3aed91ea1a22
pending-ci: gate

## Evidence

This is round 3. Its scope is the delta over the reviewed head `3f044b78e28332816243c7b46658d9b416c179ae`, which got a `merge` verdict. I worked from a detached worktree at `51669eaf448320ac2b3045b97542e509b46f8484`, whose merge base is `cd983524fb`.

- RESULT head moved: the live PR head, read through REST, is `b98d39066e5d5d8939d553988859eba0cc071b5b` (`ci: merge main`). `review_carry.py 51669eaf b98d3906` prints `CARRY`: 0 of 1 branch-only commits are non-merge (ev/review_carry.txt). So this verdict carries by `app_approve.sh --carry`. `review_packet.py render` refused `moved-head` for the same reason, and refused `head-ready` because its classify reads through GraphQL (HTTP 403 in this session).
- RESULT delta: `51669eaf` merges code head `e55be8e4` onto `3f044b78`. `e55be8e4` is a main merge (`36163b9e`) plus one docstring split. I compared the PR's own three-dot diff at the old head with the one at the new head (ev/own_diff_delta.txt). Two things changed. First, the `translation_key` parameter and `translation_key or issue_id` line that this PR added to `issues.set_issue` are now on main, byte-identical, so they have left the PR's own diff; only the unioned docstring is left. Second, the three structure-budget numbers were rebased.
- RESULT no widening: the production delta is a docstring in `custom_components/heatpump_optimizer/issues.py`. At the head, `set_issue` reads `"translation_key": translation_key or issue_id`, which is semantically what was reviewed. No reviewed function is at a non-obvious risk, so the scope does not widen.
- RESULT mutation proof (step 1, ev/mutants.txt, `tests/features_actuation.py` at this head): `text_key` without `.lower()` gives 7 of 137 failed. `text_key` replaced by `pass` gives 9 of 137 failed, which matches the pin's `failed=9`. Reverting `supply_hold` `ISSUE_COOLING`'s key to the bare id gives 3 failed, and the same for `ISSUE_RETURN` gives 3. Reverting the coordinator's `pump_mode_unreadable_<text_key>` key to the bare key gives 3. Dropping the `FULL_CAPABILITY` fallback gives 1. Main's `set_issue` line ignoring `translation_key` gives 6. Every mutant is killed.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (2 line revert(s), 0 hand-owed)` (ev/vp.txt).
- RESULT head: `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` prints `ALL 137 FEATURE CHECKS (ACTUATION SEAM) PASSED` (ev/fa.txt). `python3 tests/doc_claims.py` prints `ALL 473 checks PASSED` (ev/doc_claims.txt), confirming the body's figure for the docstring split.
- RESULT kernels: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_actuation.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT class rule (step 6): the body's `git grep -nE "(mode|live|last_good|capability)\.label\b"` returns 10 lines at the head (ev/class_rule.txt). All are log or debug strings, alias folding, diagnostics or sysid reasons. None is a repair placeholder. The main merges add no new placeholder reader.
- RESULT ratchet (step 14): `tests/structure.py` prints `ok class_excess_loc 16839 <= 16839`, `ok max_class_loc 7552 <= 7552`, `ok module_excess_loc 21571 <= 21571` and `STRUCTURE RATCHET PASSED` (ev/structure.txt). That is main's 16845/7558/21577 less the same -6 earned in rounds 1 and 2, and the measured values equal the recorded ones. This re-derives the body's figures.
- RESULT steps 4/5: `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files are untouched across `cd983524fb...51669eaf` (ev/untouched.txt).
- RESULT step 13: `git merge-tree --write-tree origin/main 51669eaf` exits 0 against origin/main `ec99a2d6cf`. `LEDGER-MERGE` resolved `tests/structure_budgets.json` and `tests/closures.json` (ev/merge_tree.txt).
- RESULT step 7: the body's `## Head` names `51669eaf448320ac2b3045b97542e509b46f8484`, and its merge and resolution account matches the tree.
- RESULT previous findings: the round-1 out-of-scope finding (`services.py` layout label, routed to #3798) and the D12 note are unchanged by this delta and stay routed as before.
- RESULT CI: from 22:52Z to 23:20Z, every run of `merge_train.py classify` at `51669eaf` and at `b98d3906` printed `WAIT ... pending: gate red: none` (ev/classify.log). `51669eaf` has 0 check runs because they were superseded by the main merge, so its CI comes from `b98d3906`. At 23:20Z on `b98d3906`, these were in progress: `tests / closures`, `tests / coverage`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)` and `tests / mutation` (ev/checks_b98d.txt). `tests / replay` is red, but it is not in the `merge_train.py owed-reds` set (ev/owed.txt, 22 names), so it is owed no `## Red checks` answer and blocks nothing. The body already records the same replay CPU-budget red at an earlier head.

## Friction

- Friction: review-packet: `review_packet.py render` reads classify through GraphQL, which returns HTTP 403 in a cloud session, so the packet always refuses `head-ready`. The standalone `merge_train.py classify` works. Carry: dismissed: session capability, already recorded in round 2's verdict
- Friction: seat-comms: the heartbeat loop `seat_comms.sh loop 600` hit the background runner's 30-minute default limit and stopped near the end of the CI wait. Carry: dismissed: harness limit of this session, not a property of the PR
