Fix review: merge 1becd12853fab29a3861abaa8b0d94a049e9e6c0

bus-nonce: 4eff9c62d4b08f3aee3802ba923c07c6
pending-ci: gate

Round 1 for this PR (first review at any head).

## Evidence

- Policy current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` printed nothing.
- Head measured: 1becd12853fab29a3861abaa8b0d94a049e9e6c0 (PR head per REST at review time); merge base 3fe682eb283976047bcb9c9900f2a87886bb389a. `git merge-tree --write-tree origin/main <head>` exit 0: merges cleanly.
- RESULT step1 mutation proof (18 new kills): own spec of the 17 `Pinned by` ledger rows plus the second CMP_BOUND site of `_prefill_fits` (ev/spec18.json; `_same_setting` RETURN_DEL disambiguated to the function's final `return False`), `mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py'`: head 18 KILLED, NULL SURVIVED (ev/mutant_run_spec18_head.log); base 3fe682eb 18 SURVIVED, NULL SURVIVED (ev/mutant_run_spec18_base.log). Each new check is red on its mutant and absent before. Reproduces the body.
- RESULT step1 pre-existing kills: the 12 of the 16 `Recorded by` rows whose `old` line is unique in config_flow.py: 12 KILLED by tests/config_flow_steps.py at head, NULL SURVIVED (ev/mutant_run_recorded12_head.log). The 4 with a non-unique `old` text (device_prefill GUARD_OFF cd75ae1c, dhw GUARD_OFF b75e92ec, zones RETURN_DEL 9019b387, _clear_absent RETURN_DEL 0ff10d02) were not re-run by me; I rely on CI's `tests / mutation` lane for them.
- RESULT entities.py replacement check: head `tests/entities.py` ALL 2947 ENTITY CHECKS PASSED, rc 0 (ev/entities_head_tail.log). Mutant `_clear_absent` writes no None for a cleared `_STORED` slot (ev/spec_entities_mutant.json, applied by hand in a git-archive copy): 17 of 2947 failed, rc 1, among them 9 `<pump key> can be cleared again once set` FAILs (ev/entities_clear_absent_mutant.log), so the rewritten check is not vacuous; the deleted `_ENTITIES_PUMP_KEYS` view has no reader outside `dev/archive/` (git grep at head).
- RESULT round-note vacuous probe: `vacuous_probe.py --head <head> --base <merge base>`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (the only production change is a deletion, drawing no added-line mutant).
- RESULT config_flow_steps at head: ALL 792 checks PASSED (ev/config_flow_steps_head.log). Kernels: `cloud-setup.sh --kernels python3 tests/config_flow_steps.py`: ran SkylakeX Haswell Sandybridge Nehalem; red on none (ev/kernels_config_flow_steps.log).
- RESULT step14 structure: `tests/structure.py` at head: class_excess_loc 16978, module_excess_loc 21552, ratchet passed (ev/structure_head.log); at merge base 3fe682eb: 16983 and 21557. The -5 on each is earned by the five deleted lines of `_ENTITIES_PUMP_KEYS`; restoring them restores the base figure. The 33 ledger rows are earned by the kills above.
- Step 4 claims: the diff touches no golden and neither claim file; the production change deletes a class attribute no fingerprint reads.
- Step 5: `VERSION`, manifest and RELEASE_NOTES.md untouched (`git diff --stat` empty over them).
- Step 6 D12: the one production change deletes an unread class attribute and reaches no D12 axis; I agree with the body. One-seam class: the enumeration of the file's unpinned sites is the body's rule (base 35 -> head 0), and every pinned anchor is a ledger row in the diff.
- Step 8 figures: the body's `class_excess_loc 16985 -> 16980` / `module_excess_loc 21559 -> 21554` were measured against a5dbe3d3 before the main merge; at this head against its merge base they read 16983 -> 16978 and 21557 -> 21552 (same -5 delta, committed budgets match the head). The "35 -> 0" and "551 -> 516" unpinned-site counts I did not re-derive; 33 ledger rows + 1 deleted site = 34 anchors plus the second `_prefill_fits` comparison site is consistent with 35. Not a block (paperwork, C5).
- Step 11 reds: at review, the only red check run on the head is `tests / nightly-status`, not in the `merge_train.py owed-reds` set: neither owed nor a block. `merge_train.py classify 1becd128... --pr 4233` polled ~37 min at >=60 s intervals (21:31-22:08 UTC), last line `WAIT 1becd12853fab29a3861abaa8b0d94a049e9e6c0 pending: gate red: none`; returned with `pending-ci: gate`. The heavy lanes (gate, mutation table) are CI's to cite, not re-run here.
- Step 10: body states no forward-carry; none owed by this review.
- Steps 15/16: no added production line; no actuator write path touched.
