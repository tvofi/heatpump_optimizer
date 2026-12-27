Non-production **Tools Batch 7** (`handoff/r12-batch-tools-7`) joins six independently reviewed tooling, test-barrier, and governance branches cleanly onto `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`) — `R12-OWNER-FINDER-PAIRS` plus all five round-end `ACCEPT` proposals (`P849`, `P850`, `P851`, `P852`, `P869`) — plus one small fixup commit (`184c6e583666`) clearing `shell_hazard` and `agreement` findings from `prepr.sh` (19 files changed, `+2261/-285`).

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
- `tests/card.mjs:19845,19982`: replaced the two regex literals flagged as `UNREGISTERED` by `tools/policy/agreement.mjs` (restored from `origin/main` in `governance.yml`) with the file's existing `isIdStart`/`isIdPart` helpers (line 19845) and `reEscape`'s `[\\^$.*+?()[\]{}|]` character class from line 1951 (line 19982), keeping line count unchanged (`+0/-0`).

Note on verdict refs: each `probe/pre-...-local` ref cited in the merge commits is a local-only `batch_build.py` record of the orchestrator-reported independent `Fix review: merge` (0 blockers) verdict; those local refs were not pushed to `origin`.

## Approval

Policy files touched by `origin/main...HEAD`:
- `dev/audit/README.md` (`R12-OWNER-FINDER-PAIRS`)
- `dev/governance/roles/fix-review.md` (`P850`; note open PR `#4955` also edits this file)

Covered by standing owner mandate `7995383668` (scope `all`, valid to `2027-01-15T06:14Z`).

## Head

`184c6e583666dbe7eacb899b61deeff56807ab47` (base `5058e9d1086f91df5e33afec140ce3120f1197e2`)

## Mutation proof

Each member's mutation proof and failing-first evidence lives in its own `handoff-body/*` ref listed in the table above. Fixup commit `184c6e583666dbe7eacb899b61deeff56807ab47` clears three refusals that fired on `9d5fea3d9eab`: `shell_hazard.py --check --base origin/main` (`tools/pr/prepr.sh:853: early-pipe` -> rc `0`) and `tools/policy/agreement.mjs` (`unregistered=2` for `[.*+?^${}()|[\]\\]` and `[A-Za-z_$][\w$]*` in `tests/card.mjs` -> `unregistered=0`, `AGREEMENT ok`).

## Null control

At `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`), none of the 6 member branches are ancestors of `origin/main` (`git diff --stat origin/main...HEAD` reports 19 files changed, `+2261/-285`).

Checks run at `184c6e583666dbe7eacb899b61deeff56807ab47`:
- `python3 -I tools/audit/seat/shell_hazard.py --check --base origin/main`: `rc=0`
- `python3 -I tools/audit/seat/shell_hazard.py --check --all`: `rc=0`
- `/bin/bash -n tools/pr/prepr.sh`: `rc=0`
- `python3 -I tools/policy/agreement_py.py` + `node tools/policy/agreement.mjs`: `RESULT divergent=0 unregistered=0 dead=0 refused=0 AGREEMENT ok` (`rc=0`)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`rc=0`)
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source` (`rc=0`)
- `node tools/policy/policy_lint.mjs --budgets`: passed (`rc=0`; `always-loaded: ~3581/3849`, `corpus: ~71273/71988`, `role fixer ~6239/6352`, `role record ~7208/7905`, `role policy ~9935/10458`)
- `python3 -I tools/audit/seat/ref_privacy.py --check --base origin/main --head HEAD`: `1949 line(s) added since 5058e9d1086f judged, 0 refused` (`rc=0`)
- `git merge-tree --write-tree origin/main HEAD`: `17e06d2a222bf2fa44801b43c09bb34c86498590` (`rc=0`)

## Figures

none

## Red checks

none

## Forward-carry

None.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
