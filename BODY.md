Non-production **Tools Batch 7** (`handoff/r12-pr4961-r3`) joins six independently reviewed tooling, test-barrier, and governance branches onto `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) — `R12-OWNER-FINDER-PAIRS` plus all five round-end `ACCEPT` proposals (`P849`, `P850`, `P851`, `P852`, `P869`) — plus fixup commit `184c6e583666` (`shell_hazard` / `agreement`), round-2 merge/review-blocker commit `997caad5ed00`, and round-3 comment-ratchet fixup `da37f29ad5f1` (20 files changed, `+2445/-285`).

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

Round-3 comment-ratchet fix (`da37f29ad5f17535992497dca0c6caa3f8b1d758`, 1 file, `+2/-2`):
- `tests/card.mjs:19797-19801`: split the 43-word `Disclosed bounds:` comment sentence into three sentences (24, 6, and 18 words; `comment_ratchet.py`: `long_units_base=1914`, `long_units_head=1914`, `code_changed_files=0`, `line_shifted_hunks=0`).

Note on verdict refs: each `probe/pre-...-local` ref cited in the batch merge commits is a local-only `batch_build.py` record of the orchestrator-reported independent `Fix review: merge` (0 blockers) verdict; those local refs were not pushed to `origin`.

## Approval

Policy files touched by `origin/main...HEAD`:
- `dev/audit/README.md` (`R12-OWNER-FINDER-PAIRS`)
- `dev/governance/roles/fix-review.md` (`P850`; note open PR `#4955` also edits this file)

Covered by standing owner mandate `7995383668` (scope `all`, valid to `2027-01-15T06:14Z`).

## Head

`da37f29ad5f17535992497dca0c6caa3f8b1d758` (comment-only split at `tests/card.mjs:19797-19801` over `997caad5ed002bdec3837a9d541d6f208213bf20`, which merged `origin/main` `9b4f4fb45d4dd7417371791391c03f9001b3b253` into `ebb706d1c79f25e6204b2a3e75eff7e6d839c3b1` and fixed all 4 blockers from `origin/probe/rev-4961-2ed82ff4`). Prior PR head `ebb706d1c79f25e6204b2a3e75eff7e6d839c3b1` carried delivery row `dev/programme/delivery/4961.md` over code head `184c6e583666dbe7eacb899b61deeff56807ab47`.

## Mutation proof

Each batch member's mutation proof lives in its own `handoff-body/*` ref listed above. Round-2 fixes at `997caad5ed002bdec3837a9d541d6f208213bf20` and round-3 comment split at `da37f29ad5f17535992497dca0c6caa3f8b1d758` add and pass:
- `tests/card.mjs` (`python3 tests/plan_view.py && node tests/card.mjs`): `ALL CARD CHECKS PASSED` (`rc=0`; live card clean, `exemptServiceFailureText: false` flags fallback, extra `err.message` inside `serviceFailureText` caught, `js-errmsg` catches 29/29, `js-errfield` catches 18/18, null control passes 18/18).
- `tools/audit/seat/finder_overlap.py --self-test`: `finder_overlap self-test: ok (with mutants)` (incl. wrong prefix, intra-report dup, cross-pair collision, 3-digit tail, single out-of-range, ledger dimension mismatch, malformed seat suffix).
- `tools/audit/seat/selftest_absorb.py --self-test`: `selftest_absorb self-test: 124 checks, 0 failed`.
- `bash tools/audit/seat/merge_pr.sh --self-test`: `merge_pr self-test: 61 checks, 0 failed`.
- `tools/pr/ci_predict.py` `recorded_repair_self_test`: 21/21 `ok` (`rc=0`, incl. 3 new mixed INERT routing checks and live null control `tests/golden.py`). Note: full `ci_predict.py --self-test` ran all other arms green before the `tests/features_plan.py` -> `tests/golden.py` update (only those 2 live null-control lines failed prior to the switch).

## Null control

At `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`), none of the 6 member branches are ancestors of `origin/main` (`git diff --stat $(git merge-base origin/main HEAD)...HEAD`: 20 files changed, `+2445/-285`).

Checks run at `da37f29ad5f17535992497dca0c6caa3f8b1d758` (and unchanged-code checks from `997caad5ed002bdec3837a9d541d6f208213bf20`):
- `python3 tests/comment_ratchet.py`: `RESULT base=9b4f4fb45d4d files=262 long_units_base=1914 long_units_head=1914`, `comment_ratchet: OK` (`rc=0`)
- `python3 tests/comment_ratchet.py --text-only 997caad5ed002bdec3837a9d541d6f208213bf20`: `RESULT code_changed_files=0 line_shifted_hunks=0` (`rc=0`)
- `python3 tests/doc_claims.py`: `ALL 486 checks PASSED` (`rc=0`)
- `python3 tests/plan_view.py && node tests/card.mjs`: `ALL CARD CHECKS PASSED` (`rc=0`)
- `git merge-tree --write-tree origin/main HEAD`: clean (`rc=0`)
- `python3 -I tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 9b4f4fb45d4d (a data-file read is not seen)` (`rc=0`)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`rc=0`)
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `0 refused` (`rc=0`)
- Unchanged from `997caad5ed002bdec3837a9d541d6f208213bf20`: `python3 tests/closure.py no-copies` (`rc=0`), `python3 tests/env_drift.py --claims-only` (`rc=0`), `python3 -I tools/audit/seat/shell_hazard.py --check --base origin/main` (`rc=0`), `python3 -I tools/policy/agreement_py.py --run` (`rc=0`, 29/29 restore files covered), `node tools/policy/check-wave-script.mjs` (`rc=0`), `node tools/policy/rules_sync.mjs --check` (`rc=0`), `node tools/policy/policy_lint.mjs` (`TOTAL: 0 error(s)`, `rc=0`), `node tools/policy/policy_lint.mjs --budgets` (`rc=0`), `bash tools/audit/seat/bus.sh --self-test` (313/314 passed; 1 host-account fixture match).

## Figures

none

## Red checks

- `tests / fast (3.14, 2/4)` (at `997caad5ed002bdec3837a9d541d6f208213bf20`, run `52166022143`): `tests/doc_claims.py` (`check_comment_length` -> `tests/comment_ratchet.py`) refused `tests/card.mjs:19797` (`long units 0 -> 1`, `scope total: long units 1914 -> 1915`) because the round-2 `Disclosed bounds:` comment joined two clauses with a semicolon (`;`), forming a 43-word sentence (`> 40` words). Fixed at `da37f29ad5f17535992497dca0c6caa3f8b1d758` by splitting that comment into three sentences (24, 6, and 18 words; `long_units_head=1914 <= long_units_base=1914`). Process root cause (`defect-root-cause.md`): state **(b)** (*the process existed and was not followed*) — `fixer.md` step 5 / `tools/pr/prepr.sh`'s scoped gate runs `tests/doc_claims.py`, and standalone `python3 tests/comment_ratchet.py` already runs locally in `~48 s` (vs `~240 s` CI shard), whereas the round-2 fixer ran `ci_predict.py` and extracted `tests/card.mjs` checks without `prepr.sh`, `doc_claims.py`, or `comment_ratchet.py`. Cost test for adding a new standing `comment_ratchet` arm to `ci_predict.py`: `~1.0 s/call x ~150 calls/release-cycle = ~150 s/cycle` standing wall-clock (plus machinery-merge induced cost per `defect-root-cause.md`) vs `~240 s x ~1/cycle = ~240 s/cycle` when `prepr.sh` is bypassed (`defect-root-cause.md` L8 tallies machinery friction via `policy_lint.mjs --stats` at round end); no new standing hook is added in this PR (`comment_ratchet.py`, `doc_claims.py`, and `card.mjs` all ran locally before push).
- `tests / coverage-ratchet` (at `ebb706d1c79f25e6204b2a3e75eff7e6d839c3b1`, run `52129407018`; cleared at `997caad5ed00` after merging `origin/main` `9b4f4fb45d4d`): pre-existing on `origin/main` prior to `9b4f4fb45d4d` (`package coverage 90.74 % < 96.0 %`, `config_flow.py 94.05 % < 100.0 %`, 70 modules `< 95.0 %`). PR #4961 touches zero `custom_components/**` files; process state **(d)** (base branch carried an unratcheted floor before `9b4f4fb45d4d`); no cheaper local detector exists for a non-production tooling diff without running full coverage (`0 s` standing countermeasure: none built).
- `tests / nightly-status` (at `ebb706d1c79f` and `997caad5ed00`): non-required reporter grading `main` (`defect-root-cause.md` Enforcement; PR #4961 adds only its own `dev/programme/delivery/4961.md` and edits none of `nightly-status`'s existing `REPORTER_INPUTS`). Cause is `main`'s prior slow nightly lane outside PR #4961's diff; no cheaper detector exists inside this PR.
- `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)`: pre-existing open CodeQL alerts on `refs/heads/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES`), repeated on `refs/pull/4961/merge`. PR #4961 does not modify `dev/audit/harnesses/mutant_guard.py`; CodeQL itself is the cheapest detector for `py/redos` (`0 s` standing countermeasure: none built here).
- Other historical runs on earlier commits (`1da6328ce76f`, `ebb706d1c79f`): `tests / coverage` and `governance / instrument-self-tests` were `cancelled` at `ebb706d1c79f` (both `SUCCESS` at `997caad5ed00`); `pr-contract / pr-contract` and `gate` failed at `ebb706d1c79f` when `## Red checks` read `none` (`pr-contract` skipped at `997caad5ed00` only because `tests / fast (3.14, 2/4)` failed upstream).

## Forward-carry

None.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
