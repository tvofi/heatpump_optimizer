Fix review: blocked e5de5d12c3283141fcb76b7f41ee3cbf0a1ba87d inherited-red: classify --pr reads RED with two INTRODUCED governance / instrument-self-tests steps (owner_only_channel.py SCOPES null; check_scopes.py --self-test D1/D2), both red identically at the merge base 2c2d7a2dc3 and at origin/main 44bcd60824; the PR's own diff is unchanged from the merge-verdicted e9128ab0 and clean on every check of its own

bus-nonce: 297c7c15581847da19e62fc92d91473d

Round 2 (delta over the reviewed head e9128ab0f54144eb885c043f127c4cbab397cef6).

## Block

- `merge_train.py classify e5de5d12c3283141fcb76b7f41ee3cbf0a1ba87d --pr 4148` exited 1: `RED e5de5d12c3283141fcb76b7f41ee3cbf0a1ba87d pending: gate red: none introduced: 2`, `INTRODUCED Show a planted owner-only canary reaching no public path of the audit pipeline`, `INTRODUCED Show the self-tests outside tools/audit/seat/ refusing their own fixtures` (ev/classify.txt, ev/classify.log; job 148759593160 steps #25 and #57, log ev/instrument_self_tests.log). A head still red takes no merge verdict (card C8), so this verdict cannot be `merge`.
- Both reds are main's, not this PR's: `python3 -I dev/audit/harnesses/owner_only_channel.py` prints `RESULT arms=48 failed=1` / `OWNER-ONLY CHANNEL BROKEN: SCOPES null: ...`, rc 1, at the head, at the merge base 2c2d7a2dc317 and at origin/main 44bcd608243a (ev/owner_only_{head,base,main}.log); `python3 -I tools/audit/check_scopes.py --self-test --repo .` prints `FAIL D1 mode=cells ...`, `FAIL D2 mode=cells ...`, `SELF-TEST FAILED`, rc 1, at all three (ev/check_scopes_{head,base,main}.log). The PR's own diff touches neither instrument nor anything under dev/audit/ but its D12 survey harness. classify reads them INTRODUCED because main's newest completed run carrying that job (48427343312 at 2c2d7a2dc3, job 148746096466) was cancelled, step #25 cancelled and #57 skipped, so it had no main result to subtract. Once main's two self-tests are repaired (or the train's classify reads them as inherited), this head's own diff carries the round-1 `merge` unchanged; nothing in this PR needs a change.

## Findings

- main's `governance / instrument-self-tests` is red at origin/main 44bcd608243a on two steps: `owner_only_channel.py` (SCOPES null arm: the planned owner_only shape with an empty file universe passes check_scopes) and `check_scopes.py --self-test` (D1, D2 cells arms), reproduced locally at 2c2d7a2dc317 and 44bcd608243a; every PR whose scope selects these steps reads RED/INTRODUCED until main is fixed. Carry: dismissed: main's own red, the orchestrator's main repair by nightly/main-red duty (defect-root-cause.md), not a finding of this PR's diff; reported here so the relay sees it
- Residual (round 1, unchanged): the clamp mutant `min(max_temp, <old formula>)` still survives tests/features_plan.py's R11-D17 span (not re-run this round; production code byte-identical). Carry: dismissed: carried from round 1, the body's own rejected alternative which still satisfies the documented max_temperature limit

## Evidence

- RESULT head: REST `pulls/4148` head.sha is e5de5d12c3283141fcb76b7f41ee3cbf0a1ba87d, the head measured in a detached worktree (ev/HEAD.txt).
- RESULT scope: `review_carry.py e9128ab0 e5de5d12` prints FRESH-REVIEW (cea34b58 resolves tests/golden/claimed_drift.txt other than the union, ev/review_carry.txt), so this is a delta round. The PR's own diff at each head against its merge base (ev/own_r.diff, ev/own_h.diff) differs only in: the claim-file hunk context (same three `valve_storage_*` claim lines, now under main's `claims-for: 10.2.5` and main's `coord_*` claims, nothing removed); `tests/structure_budgets.json` `class_excess_loc` 16929 -> 16928 and `module_excess_loc` 21479 -> 21478 (each -1 against the new base) and `recorded_at`. optimizer.py, tests/features_plan.py, the D12 harness, closures.json and the delivery row are byte-identical.
- RESULT widen: main's production delta e9128ab0..e5de5d12 (18 files under custom_components/, from the main merges) names none of `_zone_setpoints`, `lower_setpoint(s)`, `_power_fraction` or the zone setpoint attributes; no widening is owed.
- RESULT structure: `python3 tests/structure.py` at the head rc 0, `ok class_excess_loc 16928 <= 16928`, `ok module_excess_loc 21478 <= 21478` (ev/structure_head.log); the -1s are earned by the 3-line -> 1-line `lower.append(upper[-1])` change (+1 docstring line), a downward move only.
- RESULT claims: head VERSION 10.2.5 and claimed_drift `# claims-for: 10.2.5` agree; `git diff <base>...head -- VERSION manifest.json RELEASE_NOTES.md` is empty.
- RESULT mutation at the head: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` `ALL 165 FEATURE CHECKS (PLAN SEAM) PASSED`; reverting the line to the old `span + 1.0` formula: `1 of 165 ... FAILED` on the R11-D17 span (lower max 24.0/26.0 above max 23/25) (ev/mut_revert.log); line deleted: `ValueError: max() iterable argument is empty` (ev/mut_delete.log).
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` against base 2c2d7a2dc317 (ev/vacuous_probe.txt).
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.log).
- RESULT merge: `git merge-tree --write-tree origin/main e5de5d12` exit 0 (ev/merge_tree.txt).
- D12 matrix: unchanged from round 1 (production and test code byte-identical); not re-derived this round.
- Not re-derived: the body's env_drift / closure-select figures at fad035b061e0 (cite CI's gate, still pending at classify's last read).
