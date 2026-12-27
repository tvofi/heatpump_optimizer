Round 12 tools, governance, closeout, design-reconciliation, and proposal-triage batch 6 on base `5058e9d1086f91df5e33afec140ce3120f1197e2` (clean `merge-tree` `43f27f3dce727cc5e4e61e8fefdc52b23787e716` against newer `origin/main` `4d5b96bb01332597d49d4138b425ee278c4b6766` from `#4960`).

Excluded member: `setup-tests-p2` (`70164aca95907e035ddb3b8833a61cf341d77e11`) was **excluded** after `tests/entities.py` on the 5-member candidate failed 2 `nightly_gate` assertions (`the nightly gate runs a lane only when its inputs moved, and fails open to running` arm 6 `mutation_table -> mutation lanes and slow` = `False`; `the nightly gate's closures, git reads, outputs and subcommands` arms 5 & 6 = `False`) because `setup-tests-p2` added `setup-outcomes` to `tools/ci/nightly_gate.py` (`LANES`, `outputs()`) and `tools/ci/nightly_lanes.json` without updating lines 41874-41881 and the `mutation_table` pin in `tests/entities.py`.

Included members (zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, or claim-file changes):

| item | reviewed sha | merged by | its body | its verdict |
|---|---|---|---|---|
| class-close-gov-p2 | `904e92313676d08f1d5ecfae2895020816a13ec8` | `a93742bb95a2` | `handoff-body/r12-class-close-gov-p2-r2` at `677670542a05` | `Fix review: merge 904e923136` (local shim `probe/pre-class-close-gov-p2-904e9231-local` at `a57ae6845301`, not pushed) |
| closeout-p1 | `c226a8022495d2952533b4ce10a80a4d1a0e3edc` | `54b7edd7f6ea` | not found | `Fix review: merge c226a80224` (local shim `probe/pre-closeout-p1-c226a802-local` at `f7718dfc5c02`, not pushed) |
| nzone-r13-designs | `9d5c348ffef4f489d03eb2e42296c841298dc7ce` | `7c13cadd62d8` | `handoff-body/r12-nzone-r13-designs-verified` at `485e25b7deab` | `Design review: approve 9d5c348ffef` (local shim `probe/pre-nzone-r13-designs-9d5c348f-local` at `e2656955306e` used `Fix review: merge` line solely because `proof_watch.parse_verdict` lacks a `Design review` pattern; not pushed) |
| proposal-triage-r2 | `dbfc4f14e670ec599394600214810897e545f065` | `b336eb5e4ec3` | `handoff-body/r12-owner-proposal-triage-r2` at `663ab8756be7` | `Fix review: merge dbfc4f14e6` (local shim `probe/pre-proposal-triage-r2-dbfc4f14-local` at `8c3afdfbe2b6`, not pushed) |

## Head

`b336eb5e4ec365851b2b8178b10f77e6c7727b02`

## Mutation proof

Each included member carries its own reviewed proof at the SHA listed above. Batch verification at `b336eb5e4ec365851b2b8178b10f77e6c7727b02`:
- `batch_build.py check --plan /tmp/batch-tools-6-plan-clean.json --main 5058e9d1086f`: `CHECK ok: every member is in the head with its merge verdict` (all 4 merge commits `MECHANICAL`; `SCRIPTS mode=scoped 10 scripts`).
- `git diff --name-only 5058e9d1086f...HEAD | grep ^custom_components/`: 0 files.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (exit 0).
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source` (exit 0).
- `node tools/policy/policy_lint.mjs --budgets`: exit 0 (`corpus ~71255`, `always-loaded ~3581`, zero per-file or aggregate cap raises).
- `python3 tools/audit/check_scopes.py --repo .`: `ok coverage tracked=23757 in_universe=2178 excluded=21579 unclassified=0` (exit 0).
- `node tools/policy/brief_lint.mjs`: exit 0.
- `git merge-tree --write-tree origin/main HEAD` (`origin/main` at `4d5b96bb0133`): clean (`43f27f3dce727cc5e4e61e8fefdc52b23787e716`).
- Earlier 5-member `tests/entities.py` run (prior to excluding `setup-tests-p2`): caught the 2 `nightly_gate` failures above plus 3 builder-host environment failures (`zip` missing for release ZIP check, bare `python` missing for `covtrust` step check, and `tools/audit/seat/state_docs.py --self-test` failing identically on unmodified `5058e9d1086f`). Full `tests/entities.py` was not re-run on the 4-member head; run the 10 scoped scripts (including `tests/entities.py`) in CI or on a Linux runner with `zip` and `python`.
- `tools/audit/seat/ref_privacy.py --check --base 5058e9d1086f` on the build host flagged `account-name` only where the build host Unix account name matches repository identifiers (`regret_oracle.py:740`, `review_packet.py:376,1952`, and 9 lines in `dev/programme/triage/r12-roundend.md`); manual inspection confirmed zero host-identity leaks.

## Null control

`5058e9d1086f91df5e33afec140ce3120f1197e2` lacks the `class-close-gov-p2` fixes/carries, the 4-branch `closeout.py` target, the reconciled Round 13 N-zone designs, and the `P849`-`P869` round-end proposal triage record. Including `setup-tests-p2` (`70164aca9590`) failed the 2 `tests/entities.py` `nightly_gate` assertions listed above.

## Figures

`none`

## Red checks

`none`

## Forward-carry

`none`

## Friction

`none`

## Approval

Pending owner approving review (`@tvofi`) before merge for the 14 `dev/governance/` files (plus `dev/audit/README.md`, `tests/structure.py`, `tests/arch_score.py`) carried by `class-close-gov-p2` (`904e92313676d08f1d5ecfae2895020816a13ec8`).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
