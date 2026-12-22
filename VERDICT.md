Fix review: merge dd8d2a0d344cc47aacb67460e769218cd5138d3e
bus-nonce: 23dab1503014f05eb8061131939813e2

Round: 1

- RESULT live checks: 67/67 at `dd8d2a0d344cc47aacb67460e769218cd5138d3e` (41 success, 26 skipped, 0 non-ok); `## Red checks: none` verified.
- RESULT head check: PR head stayed at `dd8d2a0d344cc47aacb67460e769218cd5138d3e` (merge-base `8f5c0ca133fec21f4f7ea459807e50837826e8f3`, `origin/main` `c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00`); `git merge-tree --write-tree origin/main HEAD` exited `0` (`1027c87f85d7e284c44f45376d17615be7cdee1c`).
- RESULT role contracts: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT untouched protected files: `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, claim files, `policy_budgets.json`, and `policy_known_bad.json` are untouched.
- RESULT `python3 -I tools/audit/seat/loop_ledger.py --self-test`: rc `0`, `0 failed`, all `50` mutants killed (including all 8 new `MUTANTS` rows).
- RESULT direct mutant reverts (isolated copies, full `sys.path`): all 6 killed with exact named failures (`delete_require_recorded_exit`, `delete_unrecorded_filter`, `delete_empty_rosters_guard`, `delete_round_filter`, `delete_missing_round_guard`, `restrict_cross_round_names`).
- RESULT adversarial checks & null controls: `unrecorded()` matches pre-existing `_gap(owing, owed(g), names)` and preserves `CONVERGENCE_FIELDS` order; invalid vocabulary values (`found_by`, `owned_by`, `caused_by` string/extra key/self/missing rca/unknown group, `family`, `cm_kind`) are refused; 10 unrecorded groups emit 10 untruncated `REFUSED` lines naming `roster_edit.py set-field <group> <field> <value>`; clean and plain rosters exit `0`; missing `--dir`, empty dir, missing `--round`, `--round -1`, and `--round` without `--require-recorded` exit `2`; cross-round `caused_by.cause` resolves under `--round` filtering; carried group bad in r9 and fixed in r12 exits `0` for `--round 12` and `2` for `--round 9`/all.
- RESULT real rosters: `loop_ledger.py --dir dev/programme/rosters --require-recorded --round 11` exits `2` with `29` untruncated `loop_ledger: REFUSED round 11 ...` lines; `--roster-ref HEAD --require-recorded --round 11` exits `2` with `29` lines; report-only mode exits `0` with `0` `REFUSED` lines.
- RESULT policy & hygiene: `rules_sync.mjs --check` rc `0`; `policy_lint.mjs` rc `0` (`0` errors across `58` policy files); `policy_lint.mjs --budgets` rc `0` (`orchestrator.md` `291/295` lines, `4243/4251` tokens; corpus `72261`, cap `72706`); `postmerge.py --self-test --no-mutants` rc `0` (`55 checks, 0 failed`); `tmp_paths.py --check` rc `0` (`0 refused, 0 stale allow entries`); `ref_privacy.py --check` rc `0` (`0 refused`); `tests/structure.py` rc `0` (`STRUCTURE RATCHET PASSED`).
- RESULT `orchestrator.md` section 9 matches `loop_ledger.py` (`ESCAPE_FIELDS`, `HOTFIX_FIELDS`, `CM_FIELDS`) and `E12-N-CONVERGENCE-FIELDS` in `dev/audit/yardstick/round12/EVALUATION.json`; tightened handover rotation wording retains its obligation via `dev/audit/README.md` line 73 ("never mid-task or mid-merge").
- RESULT finder harness: none named in packet; `E12-N-CONVERGENCE-FIELDS` null control verified directly above.

Note: approval-required: touches policy (`dev/governance/roles/orchestrator.md`) and CODEOWNERS (`tools/audit/seat/loop_ledger.py`); owner `@tvofi` approving review is required before merge.
Note: scope: `main()` calls `close_refusal(rosters, a.round)` without passing `root=Path(a.repo)`, so `roster_lib.recorded` checks `dev/audit/rca/<rca>.md` and `bugclasses.json` against `_ROOT` (matches existing `reads()`/`_gap()` convention).
Note: legacy-data: `owed()` treats truthy non-list `g.get("rca")` (`88` bool entries in `wave-r9-groups.json`) as owing `CM_FIELDS`, matching existing `reads()` line 215; `wave-r10-groups.json` and `wave-r11-groups.json` have `0` bool `rca` entries.
Note: local-env: `tests/entities.py` skipped locally (`ModuleNotFoundError: No module named homeassistant`); covered by green CI checks at `dd8d2a0d344cc47aacb67460e769218cd5138d3e`.
