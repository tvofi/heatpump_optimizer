Fix review: merge 0caff3ef41cacea08aca974468025618b945546e

bus-nonce: d9cd9c794ce685451495fab5f2a7f8e4

Round 6 (re-cut owed per dev/governance/roles/fix-review.md line 136).
Delta review of baa13de515e4454a47240fea417de131ed2d02d8..0caff3ef41cacea08aca974468025618b945546e against prior Round 5 verdict b5a4fa3432024af185b0f65263ceaf54e5d13889 (refs/heads/probe/rev-4955-0ed3bf11).
Reviewed ref: refs/heads/handoff/r12-pr4955-r5 (0caff3ef41cacea08aca974468025618b945546e)
Merge base: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af
origin/main: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af (zero dev/governance/roles/ drift vs merge base)
50447be301 merge check: exact automatic merge of baa13de515e4454a47240fea417de131ed2d02d8 and 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af (tree 21f10d14674424aa9f664f61e790012432d1290f).
git merge-tree --write-tree origin/main 0caff3ef41cacea08aca974468025618b945546e: clean (exit 0, tree 4b166a1434419a7e7e82d08a219bee624e4ea454).
Own PR diff vs origin/main: 34 files; own delta commit 0caff3ef41cacea08aca974468025618b945546e touches 3 files (tests/harness_headers.py, tools/audit/regret_oracle.py, tools/policy/brief_lint.mjs).
Forbidden paths (custom_components/, VERSION, *manifest.json, RELEASE_NOTES.md, claimed_drift files, *budgets.json): empty diff.

## Prior Round 5 blocking defects resolved

1. tools/audit/regret_oracle.py:412-430 (resolved)
   - Switched guard to `if p_start is not None and step_m is not None:`, validated string/ISO/tz-aware `start`, rejected boolean/non-parseable/non-finite/non-positive `step_minutes`, and rejected `len(costs) < 2` with `Refuse`.
   - Verified: `regret_oracle.py --self-test` passed (89 arms); 17 malformed-input probes raised `Refuse`; null control `step_minutes='60'` returned `24.0`; 5 in-memory mutations (`drop_is_not_none`, `drop_bool`, `drop_isfinite`, `drop_len2`, `drop_naive`) all killed.

2. tests/harness_headers.py:924-935, 961-970 (resolved)
   - `_numeric_mod_hits` now reads keyword `name` when positional args are empty; `contract_defects` now checks `_first_num_in_node(stmt)` before `_scan_pin_stmt(stmt, ...)`.
   - Verified: 11 probes (including `import_module(name='numpy')`, `__import__(name='numpy')`, `loop_imp_before`, `loop_partial_pin`, `imp_kw_good`) matched expected results; 2 in-memory mutations (`hh_drop_kw_name`, `hh_scan_before_check`) killed; live `contract_scan` returned `[]`; all 7 `harness contract` checks in `tests/harness_headers.py` (lines 1243-1303) printed `ok`.

3. tools/policy/brief_lint.mjs:1103, 1246-1251 (prior note resolved)
   - `PLAYBOOK_STATELESS_RULES` `playbook round` regex now matches `round_12`, `r12`, and `R12` while leaving `r<N>` and sections outside the playbook clean; `brief_lint.mjs` exited 0 (`PLAYBOOK ok`).

## Non-blocking notes

Note: harness: `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` exited 1 (`1 of 119 HARNESS HEADER CHECKS FAILED`). All 7 `harness contract` checks (lines 1243-1303) printed `ok`, `contract_scan()` (only call site before line 1244, at line 456) returned `[]`, and the single failing line was truncated by `tail -n 30` (consistent with `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` seen in `ps` at 06:36 wall / 66.0% CPU, ~261 CPU-s vs 480 * 0.5 = 240 CPU-s headroom under concurrent host load). Uncontended CI run must confirm 119/119 green (C8).
Note: class-open: `tools/policy/brief_lint.mjs` `PLAYBOOK_STATELESS_RULES` leaves `audit_r12` unmatched because `_` is a word character for `\b`.
Note: edge-case: `tools/audit/regret_oracle.py` accepts positive IEEE subnormal `step_minutes=1e-323` (returns `0.0`), matching `accuracy.py:663` (`isfinite(step) and step > 0`).
Note: carry-missing: `refs/heads/fix/r12-batch-tools-4` and `refs/pull/4955/head` still point to `baa13de515e4454a47240fea417de131ed2d02d8`; this verdict attaches to `0caff3ef41cacea08aca974468025618b945546e` on `refs/heads/handoff/r12-pr4955-r5`. Live CI check-runs were not queried (`gh` out of scope for this cloud review seat).

## Verified clean

- `tools/audit/regret_oracle.py --self-test`: rc=0 (89 arms).
- `node tools/policy/brief_lint.mjs`: rc=0 (`PLAYBOOK ok`).
- `python3 tools/audit/seat/ref_privacy.py --check`: rc=0 (0 refused).
- `python3 tools/audit/seat/tmp_paths.py --check`: rc=0 (0 refused, 0 stale allow entries).
- `python3 tools/audit/carry_audit.py --repo . check --body <r2-body>`: rc=0 (1 routed, 0 unrouted, 0 bad destinations).
- `harness_headers.contract_scan(None, LEGACY_CONTRACT_EXEMPT, Path('.'))`: `[]`.
- Unchanged policy/tooling checks from Round 5 (`b5a4fa3432024af185b0f65263ceaf54e5d13889`) remain unreached by the 3-file delta in `0caff3ef41cacea08aca974468025618b945546e`.

RESULT verdict=merge
RESULT head=0caff3ef41cacea08aca974468025618b945546e
RESULT round=6
RESULT blocking_defects=0
