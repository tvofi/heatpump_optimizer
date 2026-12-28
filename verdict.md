Fix review: blocked 7473c797ea7e6ae6ae50b4d11a461b37458074a0 code-defect: prepr.sh self-test uses oversized tests/features_plan.py (1890.8 s > 1800 s lease), plus validation gaps in finder_overlap.py and lexical bypasses in tests/card.mjs

bus-nonce: 2c1f87455076432eb754b19094849da9

Round: 2 (PR #4961, Tools Batch 7: R12-OWNER-FINDER-PAIRS + P849/P850/P851/P852/P869).
Head measured: `7473c797ea7e6ae6ae50b4d11a461b37458074a0` (merge-base `555db4e38bb400f5d30012912511ef78b0aa6c05` against `origin/main` `b1664ef07e3fa44f15db86339a46a1a063e71bfd`; live `refs/heads/main` moved to `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` during review).
Role-contract diff (`merge-base...origin/main -- dev/governance/roles/`): empty.
Untouched check: `VERSION`, `RELEASE_NOTES.md`, `*_budgets.json`, `custom_components/**`, `tests/closures.json`, `tests/mutation_ledger/**`, and `tests/golden/**` are untouched in the 3-dot diff (20 files changed).
Merge check: `git merge-tree --write-tree b1664ef07e3fa44f15db86339a46a1a063e71bfd HEAD` -> `c84c88b227afbbe0f533fd9b986975027d028156` (`rc=0`); against live `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` -> `8e4ddef1df948b5e7452a6caf6968acfb07fb5e2` (`rc=0`). Round-1 `conflict` blocker is resolved.

## Blocking findings

- `code-defect` (`tools/pr/prepr.sh`, P849): `tools/pr/prepr.sh:3424,3447-3453` uses `tests/features_plan.py` as the `fast` (`<= LEASE_SECONDS`) null control and `mixed` fixture in `prepr.sh --self-test`, asserting `derive_closures.sh --single tests/features_plan.py` and no `wait for CI`. At `7473c797ea`, `tests/closures_recorded/tests/features_plan.py.json` records `seconds = 1890.8` (> `gate_lock.LEASE_SECONDS = 1800`). Commit `997caad5ed` updated `tools/pr/ci_predict.py`'s live null control from `tests/features_plan.py` to `tests/golden.py` (`0.8 s`), but did not update `tools/pr/prepr.sh`. Direct execution of `closures_verdict` (`tools/pr/prepr.sh:838-856`) against `tests/closures.json`:
  - `fast`: `UNDER-SCOPED: tests/features_plan.py really reads 1 file(s) the committed closure does not list: -- wait for CI \`closures-autofix\` for tests/features_plan.py (1891 s) (exceeds 1800 s gate lease)` (fails lines 3447 and 3448).
  - `mixed`: `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: -- wait for CI \`closures-autofix\` for tests/entities.py (4065 s), tests/features_plan.py (1891 s) (exceeds 1800 s gate lease)` (fails line 3451).
  Replace `tests/features_plan.py` in `tools/pr/prepr.sh:3424,3447-3453` with a script under `LEASE_SECONDS` such as `tests/golden.py` (`0.8 s`).
  Carry: #4961

- `code-defect` (`tools/audit/seat/finder_overlap.py`, `R12-OWNER-FINDER-PAIRS`): all round-1 `join_reports()` and `ledger_summary()` probes now refuse as expected (`wrong prefix`, `intra dup`, `cross pair collision`, `3-digit tail`, `single oor`, `dim D0 seat D5-s1`, `dim D0 seat D0-s1-extra`), and three validation gaps remain in the same paths:
  - `ledger_summary()` (`tools/audit/seat/finder_overlap.py:426-432`): when `dimension` is non-empty and outside `ADMITTED_DIM_RE` / `"DX0"` (probe `{dimension: "D99", seat: "D0-s1", tokens: "1000"}`), the `else` branch ignores `raw_dim` and sets `dim = m.group(1)` (`"D0"`), returning `tokens without pairing: 2500 (product 2000, single 500)` / `tokens with pairing: 4500` instead of `unread`.
  - `ledger_summary()` (`tools/audit/seat/finder_overlap.py:458-466`): does not verify that `s_name`'s seat key belongs to `scopes[dim]["seats"]` (probe `{dimension: "D0", seat: "D0-s99", tokens: "1000"}` yielded `2500 / 4500` instead of `unread`). Negative `tokens` (`"-100"`) yielded `tokens without pairing: 300 (product -200, single 500)`.
  - `_finding_num()` (`tools/audit/seat/finder_overlap.py:238,241`): uses `\d{2}` without `re.ASCII`, so `"D0-s1-\u0660\u0661"` passes `join_reports()` (`ok=True`), whereas `.claude/workflows/audit-find.js:530,563` uses JS `/^\d{2}$/` (ASCII `[0-9]{2}` only).
  Carry: #4961

- `code-defect` (`tests/card.mjs`, P869, `N-untranslated-splice`): all round-1 examples are fixed (`multiline alias simple`, `arrow block alias same-line`, extra `err.message` / `String(err)` / duplicate fallback inside `serviceFailureText`, `err + ""`, `"" + err`, `out += err`, template concat). Remaining straight-line lexical bypasses outside `Disclosed bounds` (`tests/card.mjs:19797-19801`) while `dev/audit/config/bugclasses.json:7893` marks `N-untranslated-splice` `status: "barriered"` (`trigger.barriered_any: true`):
  - `tests/card.mjs:20260`: `destMsgRe` still uses `([^;\n]*)`, so `const { message } =\n  err;\nreturn message;` returns `errmsg=[] errfield=[]`.
  - `tests/card.mjs:20249,20254`: `coerceRhsRe` and `coerceLhsRe` miss parenthesised coercion (`return (err) + "";` and `return "" + (err);` return `errmsg=[] errfield=[]`).
  - `tests/card.mjs:20099,20116`: `STMT_START_RE` terminates `readStmtSlice` at `\n  tmp =`, so `const msg =\n  tmp = first.error;\nreturn L("errors.x", { err: msg });` returns `errmsg=[] errfield=[]`.
  - Inside `serviceFailureText` itself, `if (text) return text + err;` returns `errmsg=[] errfield=[]`.
  Carry: #4961

## Non-blocking notes

Note: docs-mismatch: `dev/audit/config/bugclasses.json:7891-7892` still cites `tests/card.mjs:19768-20297` (at `7473c797ea` the block spans lines `19787-20408`) and says `serviceFailureText keeps one (err && err.message) || String(err) fallback` instead of the exact `return (err && err.message) || String(err);` statement enforced at `tests/card.mjs:20193`.
Carry: dismissed: line-pin and wording drift in bugclasses.json beside PR #4961

Note: wording-mismatch: `tools/audit/seat/selftest_absorb.py:100` `NO_ARTIFACT` regex still omits `"no artifact matches any of the names or patterns provided"` (fails loud as `artifact download failed`; safe direction).
Carry: dismissed: fail-loud phrasing mismatch in selftest_absorb

Note: conservative-hint: `tools/pr/ci_predict.py:1850-1866` `_via_for()` scans the full INERT line past the prefix for `tests/[A-Za-z0-9_./-]+\.py`, so an oversized script's message citing a local script path (e.g. `UNDER-SCOPED INERT tests/big.py: read tests/a.py`) names both routes rather than only `closures-autofix`.
Carry: dismissed: conservative wording in mixed-set INERT hint

Note: timeout-partial: full `tools/pr/ci_predict.py --self-test` and full `tools/audit/seat/bus.sh --self-test` hit the 10-minute background command limit under shared VM CPU load; `ci_predict.recorded_repair_self_test` (`21/21`), `mut_secs_ge_lease`, `mut_via_for`, `bus.sh`'s `selftest_absorb_exempt` direct matrix (`24/24`), and `bus.sh`'s self-test output through `CARRY 0` all passed.
Carry: dismissed: targeted checks and mutants completed for every changed section

Note: ledger-extrapolation: carried from round 1 (`tools/audit/seat/finder_overlap.py:456-468` treats `D0-s1` and `D0-s1-twin` as distinct passes when extrapolating `dim_total`).
Carry: dismissed: intentional pass-mean extrapolation formula in ledger_summary

Note: policy-diff: `dev/governance/roles/fix-review.md` deletes the `P-R11-SELFTEST-ABSORB` bullet (backed by `.github/workflows/selftest-absorb.yml` lines 5, 12, 81, 126); `dev/audit/README.md` records round-13+ paired finders (body cites mandate `7995383668`).
Carry: dismissed: policy edits covered by disclosed mandate reference

## Checks and mutation proofs run at 7473c797ea7e6ae6ae50b4d11a461b37458074a0

- `node tools/policy/policy_lint.mjs --budgets`: exit `0` (`always-loaded: ~3595/3849`, `corpus: ~71156/71988`, `role fixer ~6247/6352`, `role record ~7128/7905`, `role policy ~9858/10458`).
- `node tools/policy/brief_lint.mjs`: exit `0` (`TOTAL: 0 error(s) across 43 file(s)`).
- `python3 tests/structure.py`: exit `0` (`STRUCTURE RATCHET PASSED`).
- `python3 tests/closure.py no-copies`: exit `0` (`closure: no test file defines a symbol production also defines`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: exit `0` (`ALL 658 GUARD PIN CHECKS PASSED`; bare `python3` without `tests/hastub` fails `ModuleNotFoundError: No module named 'homeassistant'`).
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: exit `0` (`184 self-testing, 184 wired, 0 unwired`, `5 control(s) that need a run line, 0 without one`, `0 index gap(s)`).
- `git merge-tree --write-tree b1664ef07e3fa44f15db86339a46a1a063e71bfd HEAD`: exit `0` (`c84c88b227afbbe0f533fd9b986975027d028156`); live `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`: exit `0` (`8e4ddef1df948b5e7452a6caf6968acfb07fb5e2`).
- `python3 -I tools/audit/seat/shell_hazard.py --check --base origin/main`: exit `0`.
- `node tools/policy/rules_sync.mjs --check`: exit `0` (`RULES-SYNC ok`).
- `node tools/policy/policy_lint.mjs`: exit `0` (`TOTAL: 0 error(s) across 58 policy file(s)`).
- `python3 -I tools/audit/seat/ref_privacy.py --check --base origin/main --head HEAD`: exit `0` (`2114 line(s) added since 555db4e38bb4 judged, 0 refused`).
- `python3 -I tools/audit/check_scopes.py --repo .`: exit `0` (`seats=81`, `unclassified=0`, `0 harness(es)`).
- `python3 -I tools/audit/fold_ledger.py check`: exit `0` (`88 classes, 1232 instances, 0 violation(s)`).
- `python3 -I tools/policy/agreement_py.py --run`: exit `0` (`RESULT divergent=0 unregistered=0 dead=0 refused=0 AGREEMENT ok`, `29/29` restore files covered).
- `node tools/policy/check-wave-script.mjs`: exit `0` (`339 passed, 0 failed`).
- `python3 -I tools/audit/seat/finder_overlap.py --self-test`: exit `0` (`finder_overlap self-test: ok (with mutants)`, 33 mutants killed).
- `python3 -I tools/audit/seat/selftest_absorb.py --self-test`: exit `0` (`124 checks, 0 failed`).
- `bash tools/audit/seat/merge_pr.sh --self-test`: exit `0` (`61 checks, 0 failed`); isolated `mut:posted_merge` killed (`rc=1`, `61 checks, 1 failed: merged deadbeef`).
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: exit `0` (`ALL 392 FEATURE CHECKS (inputs) PASSED`); isolated P852 mutants `price_div100` (`rc=1`, `2 of 12 FAILED`) and `power_factor` (`rc=1`, `1 of 12 FAILED`) killed.
- `ci_predict.recorded_repair_self_test`: exit `0` (`21/21 ok`); isolated mutants `mut_secs_ge_lease` (`rc=2`, `2 failed`) and `mut_via_for` (`rc=2`, `2 failed`) killed.
- `bus.sh` `selftest_absorb_exempt` direct matrix: `24 cases, 0 failed`.
- `tests/card.mjs` extracted P869 barrier block (`19802-20408`): `ok=9 fails=0`; isolated mutants `disable_fbRe_exact`, `disable_coerceRhs`, `disable_coerceLhs`, `disable_readStmtSlice`, and `disable_stripFnBlocks` all killed.

RESULT verdict=blocked
RESULT primary_class=code-defect
RESULT blocking_findings=3
RESULT notes=6
RESULT head=7473c797ea7e6ae6ae50b4d11a461b37458074a0
RESULT origin_main=0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af
RESULT merge_tree_rc=0
