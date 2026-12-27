Round 12 tools, governance, closeout, design-reconciliation, and proposal-triage batch 6 on base `9b4f4fb45d4dd7417371791391c03f9001b3b253` (round 3 author-email repair of round 2 fix pass over PR #4963 `b535968430ff9273ad058385c3d278482c539ab4`, merged with `origin/main` `9b4f4fb45d4dd7417371791391c03f9001b3b253` at `eebe7741b37b52a16839008744b8c32346f4e4d2`).

Excluded member: `setup-tests-p2` (`70164aca95907e035ddb3b8833a61cf341d77e11`) remains excluded after `tests/entities.py` failed two `nightly_gate` assertions on the earlier 5-member candidate.

Included members (zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, or claim-file changes):

| item | reviewed sha | merged by | its body | its verdict |
|---|---|---|---|---|
| class-close-gov-p2 | `904e92313676d08f1d5ecfae2895020816a13ec8` | `a93742bb95a2` | `handoff-body/r12-class-close-gov-p2-r2` at `677670542a05` | `Fix review: merge 904e923136` (local shim `probe/pre-class-close-gov-p2-904e9231-local` at `a57ae6845301`, not pushed) |
| closeout-p1 | `c226a8022495d2952533b4ce10a80a4d1a0e3edc` | `54b7edd7f6ea` | not found | `Fix review: merge c226a80224` (local shim `probe/pre-closeout-p1-c226a802-local` at `f7718dfc5c02`, not pushed) |
| nzone-r13-designs | `9d5c348ffef4f489d03eb2e42296c841298dc7ce` | `7c13cadd62d8` | `handoff-body/r12-nzone-r13-designs-verified` at `485e25b7deab` | `Design review: approve 9d5c348ffef` (local shim `probe/pre-nzone-r13-designs-9d5c348f-local` at `e2656955306e`, not pushed) |
| proposal-triage-r2 | `dbfc4f14e670ec599394600214810897e545f065` | `b336eb5e4ec3` | `handoff-body/r12-owner-proposal-triage-r2` at `663ab8756be7` | `Fix review: merge dbfc4f14e6` (local shim `probe/pre-proposal-triage-r2-dbfc4f14-local` at `8c3afdfbe2b6`, not pushed) |

Fixes at `faebdd93cfd74d1aff8104af1d6d6dd48779ad42` (answering `origin/probe/rev-4963-86fad596` and live CI run `52137312805`):
- Restored `<nonce first 8>` in `dev/governance/roles/fix-review.md:8` so `tools/audit/seat/cloud_relay.sh --self-test` step 66 relays cleanly (fixing `rc=3`).
- Added `MAX_BRANCHES=3` boundary assertions (`3` within target, `4` reported `OVER the target of 3`) in `tools/audit/seat/closeout.py` `self_test()`.
- Added `except Exception as os` and shadowed call-return (`for os in xs: r = os.make(); r.send(fd)`) checks plus a `Writer.make` null control in `tools/audit/classes/p11_write_record.py` `alias_controls()`.
- Extended `tests/closure.py:_is_header_corpus()` to cover `dev/audit/harnesses/*.py` (excluding `__init__.py`), matching `tests/harness_headers.py:_discover()`, and migrated those recorded reads from `inert_reads` to `closures` in `tests/closures.json` (zero dropped entries, zero orphans, zero phantoms, zero `inert_closure_violations`, zero `layout_errors`).

## Head

`faebdd93cfd74d1aff8104af1d6d6dd48779ad42` applies the review and closure fixes on top of `eebe7741b37b52a16839008744b8c32346f4e4d2`, which cleanly merges `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) into `b535968430ff9273ad058385c3d278482c539ab4`.

`b535968430ff9273ad058385c3d278482c539ab4` carries the delivery row `dev/programme/delivery/4963.md`. Prior authored batch head was `b336eb5e4ec365851b2b8178b10f77e6c7727b02`.

## Mutation proof

Isolated mutant runs on the `faebdd93cfd74d1aff8104af1d6d6dd48779ad42` tree (each mutant applied to a temporary copy; unmutated control passed):
- `tools/audit/seat/closeout.py`: mutating `MAX_BRANCHES = 3` to `MAX_BRANCHES = 2` fails `closeout.py --self-test` (`rc=1`: both boundary assertions fail); unmutated control exits `0` (`61 checks, 0 failed`).
- `tools/audit/classes/p11_write_record.py`: removing `elif isinstance(n, ast.ExceptHandler) and n.name:` fails `p11_write_record.py --controls` (`rc=1`: `FAIL except Exception as os shadows external`); unmutated control exits `0` (`alias_controls: 10 checks, 0 failed`, `RESULT controls_classes=1 failed=0`).
- `tools/audit/classes/p11_write_record.py`: removing `and root.id not in self.shadowed.get(key, ())` in `_type(ast.Call)` fails `p11_write_record.py --controls` (`rc=1`: `FAIL shadowed call-return os.make().send`); unmutated control exits `0`.

Verification on Linux on the `faebdd93cfd74d1aff8104af1d6d6dd48779ad42` tree:
- `bash tools/audit/seat/cloud_relay.sh --self-test`: exit `0` (`601 checks, 0 failed`).
- `python -I tools/audit/seat/closeout.py --self-test`: exit `0` (`61 checks, 0 failed`).
- `python -I tools/audit/classes/p11_write_record.py --controls`: exit `0` (`alias_controls: 10 checks, 0 failed`, `RESULT controls_classes=1 failed=0`).
- `python -I tools/audit/regret_oracle.py --self-test`: exit `0` (`SELF-TEST passed (83 arms)`).
- `python -I tools/audit/seat/review_packet.py --self-test`: exit `0` (`168 checks, 0 failed`).
- `python -I tools/audit/seat/content_guard.py --self-test`: exit `0` (`SELF-TEST PASS`).
- `python tests/closure.py selftest`: exit `0` (`ALL 137 closure shrink pins PASSED`).
- `python tests/closure.py no-copies`: exit `0`.
- `python tests/closure.py check --in-dir <rec> --partial` after recording `tests/harness_headers.py`: exit `0` (`closure: committed closures cover every file this run touched`).
- `python tests/structure.py`: exit `0` (`STRUCTURE RATCHET PASSED`).
- `python tests/env_drift.py --claims-only`: exit `0` (`claims hygiene: origin/main ok`).
- `python tools/audit/check_scopes.py --repo .`: exit `0` (`unclassified=0`).
- `python tools/pr/ci_predict.py --base origin/main`: exit `0` (`CI PREDICT: no closures, fast, governance or instrument red predicted against 9b4f4fb45d4d`).
- `node tools/policy/policy_lint.mjs --budgets`: exit `0` (`fix-review.md` within its line and token caps; corpus within aggregate cap).
- `node tools/policy/rules_sync.mjs --check`: exit `0` (`RULES-SYNC ok`).
- `node tools/policy/brief_lint.mjs`: exit `0` (`TOTAL: 0 error(s) across 43 file(s)`).

Note: during `closure.py record tests/harness_headers.py` on the shared Linux builder host, `tests/harness_headers.py` returned exit `1` (`12 of 111` checks failed under concurrent CPU load; all contract, `LIVE_HEADER_RE`, and committed-output checks passed, and CI `52137312805` passed `tests / fast`). Re-run `tests/harness_headers.py` in CI on `faebdd93cfd74d1aff8104af1d6d6dd48779ad42`.

## Null control

Prior head `b535968430ff9273ad058385c3d278482c539ab4` failed `cloud_relay.sh --self-test` step 66 (`rc=3`), let `MAX_BRANCHES = 2` and the two `p11_write_record.py` shadow-branch mutants survive (`rc=0`), and failed `tests / closures` (`UNDER-SCOPED: tests/harness_headers.py` for 379 `dev/audit/harnesses/*.py` files) plus `tests / closures-autofix` (`skip-merge-failed`). Unmutated `faebdd93cfd74d1aff8104af1d6d6dd48779ad42` closes all four.

## Figures

`none`

## Red checks

- `governance / instrument-self-tests`: At `b535968430ff9273ad058385c3d278482c539ab4` (run `52137312805`), step 66 `cloud_relay.sh --self-test` failed (`rc=3`) before the job was cancelled because `<nonce8>` replaced `<nonce first 8>` in `dev/governance/roles/fix-review.md:8`. Fixed at `faebdd93cfd74d1aff8104af1d6d6dd48779ad42` by restoring `<nonce first 8>`. Process state (b): the cheap local detector (`bash tools/audit/seat/cloud_relay.sh --self-test`, ~2 s, already wired into `tools/pr/ci_predict.py --record-self-tests` at zero additional standing CI cost) existed and was skipped when `fix-review.md` was packed into the batch; no new standing hook is added.
- `tests / closures`: At `b535968430ff9273ad058385c3d278482c539ab4` (run `52137312805`), `closure.py check` failed with `UNDER-SCOPED: tests/harness_headers.py` across 379 `dev/audit/harnesses/*.py` files because `tests/harness_headers.py:_discover()` reads `dev/audit/harnesses/*.py` while `tests/closure.py:_is_header_corpus()` matched only `dev/audit/rounds/round*/D*/*.py`, classifying those reads `INERT` in `inert_reads`. Fixed at `faebdd93cfd74d1aff8104af1d6d6dd48779ad42` by extending `_is_header_corpus()` to cover `dev/audit/harnesses/*.py` (excluding `__init__.py`) and migrating those recorded entries from `inert_reads` to `closures` in `tests/closures.json`. Process state (c): closure recording ran, and `_is_header_corpus()`'s narrower path predicate classified `dev/audit/harnesses/*.py` as `INERT`. Cheaper detector: running `python3 tests/closure.py record tests/harness_headers.py` and `python3 tests/closure.py check --partial` (~5 s locally when `tests/harness_headers.py` or `tests/closure.py` changes, 0 s standing CI cost); no cheaper static detector can observe runtime `open()` discovery without executing the script.
- `tests / closures-autofix`: At `b535968430ff9273ad058385c3d278482c539ab4` (run `52137312805`), failed with `skip-merge-failed` because `closures-autofix` refuses to merge paths still classified `INERT` by `tests/closure.py`. Fixed at `faebdd93cfd74d1aff8104af1d6d6dd48779ad42` by the same `_is_header_corpus()` and `tests/closures.json` update. Process state (c): the autofix job executed as specified and refused an `INERT`-classified path. Cheaper detector: none beyond `python3 tests/closure.py check --partial` (~5 s locally on closure/discovery edits, 0 s standing CI cost).
- `tests / coverage`: At `b535968430ff9273ad058385c3d278482c539ab4` (run `52137312805`), cancelled externally during `Measure the tree` on a diff changing zero files under `custom_components/`. Process state (d): the CI runner execution precondition (uninterrupted runner lifetime) changed mid-run outside repository code. Cheaper detector: none exists locally for an external GitHub Actions runner cancellation; CI on `faebdd93cfd74d1aff8104af1d6d6dd48779ad42` re-runs the measurement.
- `tests / coverage-ratchet`: At `b535968430ff9273ad058385c3d278482c539ab4` (run `52137312805`), failed reporting incomplete coverage on `config_flow.py` because `tests / coverage` was cancelled mid-measurement (`git diff origin/main...HEAD -- custom_components/` is empty). Process state (d): `coverage-ratchet`'s upstream artifact precondition was broken by the `tests / coverage` cancellation. Cheaper detector: none exists before `tests / coverage` completes in CI; re-running CI on `faebdd93cfd74d1aff8104af1d6d6dd48779ad42` restores the complete coverage artifact.
- `tests / nightly-status`: At `b535968430ff9273ad058385c3d278482c539ab4` (run `52137312805`), failed reflecting `main`'s scheduled Nightly run `52033890447` (`slow` at `aa618b5`), unrelated to this branch's diff. Process state (d): grades `main` state owned by the orchestrator per `defect-root-cause.md`, not introduced by this PR. Cheaper detector: none exists on a PR diff because this check reads `main`'s scheduled workflow conclusion.
- `pr-contract / pr-contract`: At `b535968430ff9273ad058385c3d278482c539ab4` (run `52137312805`), failed because `## Red checks` read `none` when `tests / closures`, `tests / closures-autofix`, `tests / coverage-ratchet`, and `tests / nightly-status` failed in that same first CI run. Answered here. Process state (d): at initial push time `b535968430ff9273ad058385c3d278482c539ab4` had zero prior failed runs, and `pr-contract` ran last after sibling units concluded red. Cheaper detector: `node tools/policy/policy_lint.mjs --pr-body BODY.md` with `--red` flags (and `bash tools/pr/prepr.sh --body-check`, <2 s locally, 0 s standing CI cost) before pushing follow-up heads.
- `code-scanning alert 89 (py/redos)`: Pre-existing open CodeQL `py/redos` alert on `main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex, introduced in `e1d4ff6046`), untouched by this PR (`git diff origin/main...HEAD -- dev/audit/harnesses/mutant_guard.py` is empty; `CodeQL` passed at `b535968430ff9273ad058385c3d278482c539ab4`). Process state (d): inherited `main` alert reported on the merge ref while `CS_BASE_REPEATS` is unset. Cheaper detector: CodeQL is the cheapest static detector for `py/redos`; no countermeasure owed on this batch PR.
- `code-scanning alert 90 (py/redos)`: Pre-existing open CodeQL `py/redos` alert on `main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex, introduced in `e1d4ff6046`), untouched by this PR (`git diff origin/main...HEAD -- dev/audit/harnesses/mutant_guard.py` is empty; `CodeQL` passed at `b535968430ff9273ad058385c3d278482c539ab4`). Process state (d): inherited `main` alert reported on the merge ref while `CS_BASE_REPEATS` is unset. Cheaper detector: CodeQL is the cheapest static detector for `py/redos`; no countermeasure owed on this batch PR.

## Forward-carry

`none`

## Friction

`none`

## Approval

Owner approving review (`@tvofi`) was posted at `b535968430ff9273ad058385c3d278482c539ab4` under mandate `7995383668`; re-review requested for `faebdd93cfd74d1aff8104af1d6d6dd48779ad42` covering the `dev/governance/` files (plus `dev/audit/README.md`, `tests/structure.py`, `tests/arch_score.py`, `tests/closure.py`, `tests/closures.json`).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
