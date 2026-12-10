Fix review: merge 40eb3de48c7a767ae3e8344c9848829a5c6f4852

bus-nonce: 2e68c51f68641448badf687ec3b46d58

Round: second verdict on #4153. This is a delta round over the reviewed head 0f48fb0c84f0c540ab4cfe0c9b7ede44f6c85403 (packet `## Review scope: delta`). `review_carry.py 0f48fb0c 40eb3de4` prints FRESH-REVIEW because 5cfbcfc145 is a hand-resolved merge, not an automatic one. The head now combines #4152 (R11-MUTPIN-repairs) with this PR.

## Evidence

- RESULT head: measured 40eb3de48c7a767ae3e8344c9848829a5c6f4852 in a detached worktree. It is the PR's live head (REST `pulls/4153` `.head.sha`). See `ev/HEAD.txt`.
- RESULT production delta: none. The production diff over merge base 44bcd60824 is still the one line in coordinator.py's `_contract_comparison` that the previous verdict reviewed and found behaviour-identical. `custom_components/` has no other change, and `www/` and `tests/golden/` have none. See `ev/untouched.txt`. The scope is therefore not widened.
- RESULT the PR's own diff, head vs. previous head (diff of the two three-dot diffs). It adds:
  - (a) #4152's `tests/features_surface.py` section, its ledger row `repairs.py DhwSetpointRepairFlow.async_step_confirm BOOLOP e2b4d39d` and `dev/programme/delivery/4152.md`;
  - (b) `tests/closures.json`, the closure the autofix re-recorded for features_surface.py's new stub import;
  - (c) commit 153c4c855c, which ports two guard_pins pins across main's semantic moves.
  Nothing else in the own diff changed.
- RESULT 153c4c855c's premise was re-derived: at origin/main 44bcd60824, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` raises `KeyError: 'Buffer tank: 35 L'`, so main's own script is broken. At the head it prints `ALL 601 GUARD PIN CHECKS PASSED` (`ev/guard_pins_head.txt`).
- RESULT mutation proof (step 1), with each delta mutant applied to a git-archive copy of the head (`ev/delta_mutants.txt`). Both NULL controls survive:
  - features_surface: `ALL 616 FEATURE CHECKS (surface) PASSED`.
  - guard_pins: `ALL 601 GUARD PIN CHECKS PASSED`.
  - repairs.py:50 BOOLOP (`entity_id or value`) is KILLED by the new features_surface check, for the reason the row states: `TypeError: float() ... NoneType`.
  - coordinator.py:9985 `_file_lead_predictions` (`0 <= idx`) is KILLED by `8a040c32 the room lead index bounds`.
  - coordinator.py:9985 (`idx <= len`) is KILLED by the same check (and by d915157f).
  - topology.py:924 `if valve:` GUARD_OFF is KILLED by `a throttling valve is named with its mode and its slots`, so the re-keyed topology pin still reads its site.
  - The `_MpcHost` / `_config` host change is a test fixture, not a weakening: both CMP_BOUND mutants still fail the check.
- RESULT vacuous probe (round note) at the head over base 44bcd60824 prints `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT merge: `git merge-tree --write-tree origin/main <head>` gives rc 0 with no conflict (`ev/merge_tree.txt`). origin/main is 44bcd60824, which is the head's merge base.
- RESULT steps 4/5: `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files are untouched in the three-dot diff. No moved fixture, because production is behaviour-identical. `env_drift.py --all` timed out on this host (`ev/env_drift.txt`), so the replay evidence is CI's green `tests / replay` at this head.
- RESULT kernels: see `ev/kernels_guard_pins.txt` (`cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/guard_pins.py`). It printed `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, and every kernel ran `ALL 601 GUARD PIN CHECKS PASSED`.
- RESULT previous verdict's findings: one paperwork Note (a ledger row count). It is carried by the body's history and is not a code finding. No other finding was open.
- RESULT D12: the production delta is empty. The prior verdict's matrix stands, and no axis is newly reached.
- RESULT step 14: the delta's moved numbers are the #4152 ledger row (earned by the kill above) and the closures.json line (the measured under-scope, recorded by the bot in `ci: re-record closures` 70d5d55c86). No budget moved: `tests / ci-ratchet` is skipped at this head, and the body quotes `STRUCTURE RATCHET PASSED` at 153c4c855c.
- RESULT owed reds: the `owed-reds` set holds `gate`, `tests / mutation`, `tests / typing`, `validate / validate-hacs` and the others listed in `ev/owed_reds.txt`. At this head, `tests / nightly-status` is red but not owed, and the body answers it anyway. `tests / closures` (red at #4152's 8529578769) is answered in `## Red checks` by naming UNDER-SCOPED (ci-autofix.md).
- RESULT CI: the code run 48434205819's `gate` (job 148819565572) concluded success. The edit run 48434209025's `gate` (job 148779547531) concluded failure, its log printing only `FAIL run(s) [48434205819] at this head are still being judged; their gate decides` (`ev/gate_148779547531_tail.txt`). That is gate.py's deferral to the lower run, not a test red. On my first read, classify printed `RED ... red: gate`. Later polls printed `WAIT ... pending: gate` from 01:43Z to 01:50Z. The final poll printed `01:51:47 rc=1 RED 40eb3de48c7a767ae3e8344c9848829a5c6f4852 pending: none red: gate`, and the same two gate jobs stand: 148819565572 success and 148779547531 failure, with no re-run (`ev/classify_poll.txt`, `ev/check_runs.txt`). So the head reads RED only because `latest_runs` keeps the worst gate per suite, and the red suite is the deferring edit run. Every other required check is green, and no test is red. My code verdict is merge. The relay will refuse to post it while that gate stays red (C8). The remedy is outside this diff: re-run the failed jobs of run 48434209025, whose gate then reads the code run's green. Once that gate is green at this same head, this verdict attaches unchanged.

## Notes

- Note: root-cause-unrecorded: gate. The `gate` red at job 148779547531 is the edit run's deferral to the code run 48434205819, whose own gate is green. No cheaper detector exists for a CI-scheduling deferral, and the body does not name it under `## Red checks`. Carry: dismissed: CI orchestration deferral, not a defect of this diff; re-run by the orchestrator
