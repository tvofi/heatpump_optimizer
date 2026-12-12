Fix review: merge 3f044b78e28332816243c7b46658d9b416c179ae

bus-nonce: 78b7954f95dd21b63255fa51cd18dba7
pending-ci: gate

## Evidence

Round 2. The scope is the delta over the reviewed head `e1e359971dca4502198777e611257c41e485d533`, whose verdict was `merge`. I worked from a detached worktree at `3f044b78e28332816243c7b46658d9b416c179ae`. The merge base is `06ec32cd4e`, which is also origin/main.

- RESULT carry: `review_carry.py e1e35997 3f044b78` prints `FRESH-REVIEW`. The reason it gives is that `tests/closures.json` at the head is not the reviewed head merged onto main. The delta has three bot commits (`83a73d6c ci: pin killed mutants`, `d69241ac ci: re-record closures`, `99e5d5d4 ci: merge main`) and two main merges by tvofi (`69847c23`, `3f044b78`).
- RESULT own diff: I compared the three-dot diff at the old head with the one at the new head, leaving out `tests/closures.json` and `tests/mutation_ledger/`. They differ only in blob ids, hunk offsets and the rebased budget numbers in `tests/structure_budgets.json`. The production, catalogue and test text is identical. The PR's own diff adds two files, both earned:
  - `tests/closures.json`: the five non-en catalogues (`da`, `de`, `fi`, `nb`, `sv`) are added to `tests/features_actuation.py`'s closure. The census reads them through `harness.SHIPPED_CATALOGUES`, as the `UNDER-SCOPED` red and its `## Red checks` answer say.
  - the `ModeCapability.text_key RETURN_DEL` pin (`killed_by tests/features_actuation.py`).
- RESULT no widening: the delta adds no production line to this PR's own diff. Main's merged changes reach the catalogue files at lines shifted by 2, and the PR's keys are unchanged, so there is no `custom_components/` risk that CI would miss and the scope does not widen.
- RESULT head: `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` prints `ALL 137 FEATURE CHECKS (ACTUATION SEAM) PASSED` (ev/head_features_actuation.txt).
- RESULT kernels: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_actuation.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT mutation proof (step 1) at this head (ev/mutants.txt): `text_key` without `.lower()` gives `7 of 137 ... FAILED`; `text_key` replaced by `pass` gives `9 of 137 ... FAILED`, which matches the pin's `failed=9`. The other sites' mutants are carried from round 1, because their lines are textually unchanged.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT class rule (step 6): the body's `git grep -nE "(mode|live|last_good|capability)\.label\b"` returns 10 lines at the head, the same text as at e1e35997 (ev/class_rule.txt). The main merges add no new reader of `ModeCapability.label`.
- RESULT ratchet (step 14): `tests/structure.py` at the head prints `class_excess_loc 16849 <= 16849`, `max_class_loc 7562 <= 7562`, `module_excess_loc 21576 <= 21576` and `STRUCTURE RATCHET PASSED` (ev/structure.txt). The budget diff against the base is again -6 on `class_excess_loc` and `module_excess_loc` (16855 to 16849 and 21582 to 21576), the same as round 1's earned -6. The body's figures 16941/16947 were taken at the older base `edae5184`; only the -6 re-derives at this base.
- RESULT steps 4/5: `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files are untouched across the three-dot range (ev/untouched.txt).
- RESULT step 13: `git merge-tree --write-tree origin/main 3f044b78` exits 0; origin/main is `06ec32cd4e` (ev/merge_tree.txt).
- RESULT step 7: the body's head section names `3f044b78e28332816243c7b46658d9b416c179ae` and describes both merges. The live PR head read through the REST API is `3f044b78e28332816243c7b46658d9b416c179ae`.
- RESULT previous findings: the round-1 out-of-scope finding (`services.py` layout label, Carry: #3798) and the D12 note are unchanged by the delta and stay routed as before.
- RESULT CI wait: I polled `merge_train.py classify 3f044b78 --pr 4247` from 17:54 to 18:26Z. Every run printed `WAIT 3f044b78e28332816243c7b46658d9b416c179ae pending: gate red: none` (ev/classify.log). At 18:26Z, 17 of 21 check runs were still queued or in progress and none was red (ev/checks_final.txt). I took the owed-reds set (ev/owed_reds.txt), but no red exists at this head to answer.

## Friction

- Friction: review-packet: `review_packet.py render` refused `head-ready`, because classify inside it reads through GraphQL (HTTP 403 in this session). The standalone `merge_train.py classify` works and is what I waited on. Carry: dismissed: session capability, not a property of the PR
