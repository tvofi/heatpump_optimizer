Non-production **Tools Batch 7** (`handoff/r12-pr4961-r2`) joins six independently reviewed tooling, test-barrier, and governance branches onto `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) — `R12-OWNER-FINDER-PAIRS` plus all five round-end `ACCEPT` proposals (`P849`, `P850`, `P851`, `P852`, `P869`) — plus fixup commit `184c6e583666` (`shell_hazard` / `agreement`) and round-2 merge/review-blocker commit `997caad5ed00` (20 files changed, `+2445/-285`).

Zero production files (`custom_components/**`), zero `VERSION` / manifest version / `RELEASE_NOTES.md` heading changes, zero `*_budgets.json` changes, and zero mutation-ledger changes (`LEDGER added=0 changed=0 deleted=0`).

| item | reviewed sha | merged by | its body | its verdict (local record, not pushed) |
|---|---|---|---|---|
| `R12-OWNER-FINDER-PAIRS` | `852b0860af7afb0b98c465f5e26a6f208baf2146` | `5e895489b1c4` | `handoff-body/r12-owner-finder-pairs-ready` at `446a95c2589d` (prior `handoff-body/r12-owner-finder-pairs` at `4ef05ac2acb4`) | `probe/pre-r12-owner-finder-pairs-852b0860-local` at `26281d026707` |
| `P849` | `bf85050d32ee851e5e23a13827e915ef8bf4cca6` | `70d59df307f7` | `handoff-body/r12-prop-p849-oversized-closure-hint` at `a6a6ef01d1b9` | `probe/pre-r12-prop-p849-oversized-closure-hint-bf85050d-local` at `2556033f4609` |
| `P850` | `0b8315cee29eb47490efd54e33a6e68f26553757` | `a2625f2f682b` | `handoff-body/r12-prop-p850-retire-absorb-review` at `cd7834615981` | `probe/pre-r12-prop-p850-retire-absorb-review-0b8315ce-local` at `2b766e66a19e` |
| `P851` | `53f5dd52b13ac2c79cd3afff362a1dcbadeea92f` | `ca3c938d5eca` | `handoff-body/r12-prop-p851-retire-chains` at `2cf7ddf27284` | `probe/pre-r12-prop-p851-retire-chains-53f5dd52-local` at `821ec7b7b240` |
| `P852` | `faadfcea0fef1fdf496188e91e23c165f307650c` | `796c02bc2134` | `handoff-body/r12-prop-p852-unit-scale-barrier` at `d89b71d3460f` | `probe/pre-r12-prop-p852-unit-scale-barrier-faadfcea-local` at `ca4a3e3e3926` |
| `P869` | `b011ed5ab80a240632c4eaf9847eb8c00b18bc29` | `9d5fea3d9eab` | `handoff-body/r12-prop-p869-untranslated-splice-barrier` at `0538e01954b7` | `probe/pre-r12-prop-p869-untranslated-splice-barrier-b011ed5a-local` at `a6a6ad1bc01f` |

Members:
- **`R12-OWNER-FINDER-PAIRS`** (`origin/handoff/r12-owner-finder-pairs-ready`, `852b0860af7afb0b98c465f5e26a6f208baf2146`): pairs independent finders per product area from round 13 (7 files: `.claude/workflows/audit-find.js`, `dev/audit/README.md`, `dev/audit/config/scopes.json`, `tools/audit/seat/INSTRUMENTS.md`, `tools/audit/seat/finder_overlap.py`, `tools/audit/seat/instruments/finder_overlap.py.md`, `tools/policy/check-wave-script.mjs`). Roster edge `after: [R12-OWNER-BUG-CAUSE]` is satisfied (`466c209d7bbad880f294b413228b90b6304adb7b` is an ancestor of `origin/main`). Prior published delta review: `probe/pre-owner-finder-pairs-f3f7484f-local` at `c488818bf063a294f76a10f7a563755f4367ed08`.
- **`P849`** (`origin/handoff/r12-prop-p849-oversized-closure-hint`, `bf85050d32ee851e5e23a13827e915ef8bf4cca6`): routes closure-remedy hints for scripts exceeding `gate_lock.LEASE_SECONDS` to CI `closures-autofix` (2 files: `tools/pr/ci_predict.py`, `tools/pr/prepr.sh`).
- **`P850`** (`origin/handoff/r12-prop-p850-retire-absorb-review`, `0b8315cee29eb47490efd54e33a6e68f26553757`): retires duplicate second review on table-only `handoff/selftest-absorb` PRs and surfaces `gh run download` failures (5 files: `dev/governance/roles/fix-review.md`, `tools/audit/seat/bus.sh`, `tools/audit/seat/instruments/bus.sh.md`, `tools/audit/seat/instruments/selftest_absorb.py.md`, `tools/audit/seat/selftest_absorb.py`).
- **`P851`** (`origin/handoff/r12-prop-p851-retire-chains`, `53f5dd52b13ac2c79cd3afff362a1dcbadeea92f`): adds fail-closed `confirm_posted_verdict()` in `merge_pr.sh` before approval and before `gh pr merge` (2 files: `tools/audit/seat/merge_pr.sh`, `tools/audit/seat/instruments/merge_pr.sh.md`).
- **`P852`** (`origin/handoff/r12-prop-p852-unit-scale-barrier`, `faadfcea0fef1fdf496188e91e23c165f307650c`): adds table-driven dynamic unit-scale normaliser barrier checks (`380 -> 392`) to `tests/features_inputs.py` and updates `N-missing-unit-scale` in `dev/audit/config/bugclasses.json` (2 files; clean `ledgermerge` with P869 on `bugclasses.json`).
- **`P869`** (`origin/handoff/r12-prop-p869-untranslated-splice-barrier`, `b011ed5ab80a240632c4eaf9847eb8c00b18bc29`): adds static JS splice barrier arms (`js-errmsg`, `js-errfield`) to `tests/card.mjs` and updates `N-untranslated-splice` in `dev/audit/config/bugclasses.json` (2 files).

Fixup commit (`184c6e583666dbe7eacb899b61deeff56807ab47`, 2 files, `+3/-3`):
- `tools/pr/prepr.sh:853`: replaced `printf '%s\n' "$out" | ...` early pipes in `closures_verdict` with bash 3.2-safe here-strings (`<<< "$out"`) to clear `shell_hazard.py` `early-pipe`.
- `tests/card.mjs:19845,19982`: replaced the two regex literals flagged as `UNREGISTERED` by `tools/policy/agreement.mjs` with `isIdStart`/`isIdPart` and `reEscape`'s character class.

Round-2 merge and review-blocker fixes (`997caad5ed002bdec3837a9d541d6f208213bf20`, resolving `origin/probe/rev-4961-2ed82ff4` at `4ce65744e6ac` and merging `origin/main` `9b4f4fb45d4d`):
- `conflict`: merged `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) and resolved both conflicts cleanly — `tools/audit/seat/bus.sh` keeps P850's `selftest_absorb_exempt` check alongside `origin/main`'s reworded P310 comment; `tools/audit/seat/selftest_absorb.py` keeps P850's `.github/workflows/selftest-absorb.yml` `land` wording with `origin/main`'s sentence polish.
- `code-defect` (`tests/card.mjs`, P869, `N-untranslated-splice`): replaced single-line alias regexes in `collectErrorAliases` with `readStmtSlice` + `stripFnBlocks` so multiline aliases, multiline parenthesised aliases, multiline ternary aliases, and same-line arrow-block aliases (`const f = () => { const msg = first.error; ... };`) resolve accurately; narrowed the `serviceFailureText` exemption to the single exact `return (err && err.message) || String(err);` statement (extra `err.message` splices inside `serviceFailureText` are caught); added implicit string coercion checks (`err + ""`, `"" + err`, `err +=`, `s += err`); and added regression/mutation controls (29 `js-errmsg`, 18 `js-errfield`, 18 null controls).
- `code-defect` (`tools/audit/seat/finder_overlap.py`, `R12-OWNER-FINDER-PAIRS`): enforced exact seat prefix, 2-digit tail, global uniqueness (intra-report duplicates and cross-pair collisions), and single-finder `01..70` range in `join_reports()`; added anchored `SEAT_FULL_RE` and dimension/seat consistency checks in `ledger_summary()`; updated `MUTANTS` targets; added self-tests for all 7 probes; and corrected `tools/audit/seat/instruments/finder_overlap.py.md` (`brief_order: "reversed"` is set automatically in `PAIR.json`, not via a CLI flag).
- `code-defect` (`tools/pr/ci_predict.py`, P849): updated `repairs()` via `_via_for()` so mixed local/oversized script sets route `UNDER-SCOPED INERT` / `SELF-TEST READS INERT` hints by the referenced `tests/*.py` script(s) instead of sending oversized scripts to `--single`; added 3 mixed-set self-tests; and moved the live null control from `tests/features_plan.py` (now `1890.8 s > 1800 s` lease on `origin/main`) to `tests/golden.py` (`0.8 s`).

Note on verdict refs: each `probe/pre-...-local` ref cited in the batch merge commits is a local-only `batch_build.py` record of the orchestrator-reported independent `Fix review: merge` (0 blockers) verdict; those local refs were not pushed to `origin`.

## Approval

Policy files touched by `origin/main...HEAD`:
- `dev/audit/README.md` (`R12-OWNER-FINDER-PAIRS`)
- `dev/governance/roles/fix-review.md` (`P850`; note open PR `#4955` also edits this file)

Covered by standing owner mandate `7995383668` (scope `all`, valid to `2027-01-15T06:14Z`).

## Head

`997caad5ed002bdec3837a9d541d6f208213bf20` (merges `origin/main` `9b4f4fb45d4dd7417371791391c03f9001b3b253` into `ebb706d1c79f25e6204b2a3e75eff7e6d839c3b1` and fixes all 4 blockers from `origin/probe/rev-4961-2ed82ff4`). Prior PR head `ebb706d1c79f25e6204b2a3e75eff7e6d839c3b1` carried delivery row `dev/programme/delivery/4961.md` over code head `184c6e583666dbe7eacb899b61deeff56807ab47`.

## Mutation proof

Each batch member's mutation proof lives in its own `handoff-body/*` ref listed above. Round-2 fixes at `997caad5ed002bdec3837a9d541d6f208213bf20` add and pass:
- `tests/card.mjs` extracted `R12-PROP-UNTRANSLATED-SPLICE-BARRIER` block: live card clean, `exemptServiceFailureText: false` flags fallback, extra `err.message` inside `serviceFailureText` caught, `js-errmsg` catches 29/29, `js-errfield` catches 18/18, null control passes 18/18 (`node --check tests/card.mjs`: `rc=0`).
- `tools/audit/seat/finder_overlap.py --self-test`: `finder_overlap self-test: ok (with mutants)` (incl. wrong prefix, intra-report dup, cross-pair collision, 3-digit tail, single out-of-range, ledger dimension mismatch, malformed seat suffix).
- `tools/audit/seat/selftest_absorb.py --self-test`: `selftest_absorb self-test: 124 checks, 0 failed`.
- `bash tools/audit/seat/merge_pr.sh --self-test`: `merge_pr self-test: 61 checks, 0 failed`.
- `tools/pr/ci_predict.py` `recorded_repair_self_test`: 21/21 `ok` (`rc=0`, incl. 3 new mixed INERT routing checks and live null control `tests/golden.py`). Note: full `ci_predict.py --self-test` ran all other arms green before the `tests/features_plan.py` -> `tests/golden.py` update (only those 2 live null-control lines failed prior to the switch).

## Null control

At `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`), none of the 6 member branches are ancestors of `origin/main` (`git diff --stat origin/main...HEAD`: 20 files changed, `+2445/-285`).

Checks run at `997caad5ed002bdec3837a9d541d6f208213bf20`:
- `git merge-tree --write-tree origin/main HEAD`: `22415acffe9783e396c5cc842717b9c9f27d9d43` (`rc=0`)
- `git diff --check`: `rc=0`
- `python3 -I tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 9b4f4fb45d4d (a data-file read is not seen)` (`rc=0`)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`rc=0`)
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (`rc=0`)
- `python3 tests/env_drift.py --claims-only`: `claims hygiene: origin/main ok` (`rc=0`)
- `python3 -I tools/audit/seat/shell_hazard.py --check --base origin/main`: `rc=0`
- `python3 -I tools/policy/agreement_py.py --run`: `RESULT divergent=0 unregistered=0 dead=0 refused=0 AGREEMENT ok` (`rc=0`; 29/29 restore files covered)
- `node tools/policy/check-wave-script.mjs`: `rc=0`
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok` (`rc=0`)
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s)` (`rc=0`)
- `node tools/policy/policy_lint.mjs --budgets`: passed (`rc=0`)
- `bash tools/audit/seat/bus.sh --self-test`: 313/314 passed (all P850 checks passed; 1 environment-specific `ref_privacy.py` `account-name` match on a pre-existing test fixture path)

## Figures

none

## Red checks

- `tests / coverage-ratchet`: pre-existing on `origin/main` (run `52129407018`: package coverage `90.74 % < 96.0 %`, `config_flow.py` `94.05 % < 100.0 %`, 70 modules `< 95.0 %`). PR #4961 touches zero `custom_components/**` files; no cheaper detector exists for a non-production tooling diff without running full coverage.
- `tests / nightly-status`: pre-existing on `origin/main` (non-required; slow nightly lane failed prior night; outside PR #4961's diff; no cheaper detector exists inside this PR).
- `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)`: pre-existing on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES`); PR #4961 does not modify `dev/audit/harnesses/mutant_guard.py`.
- Note on other non-success checks from run `52129407018` at prior head `ebb706d1`: `tests / coverage` (cancelled at 90 min timeout), `governance / instrument-self-tests` (cancelled at 45 min timeout), and `gate` (failed on `pr-contract / pr-contract` because `## Red checks` read `none`).

## Forward-carry

None.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
