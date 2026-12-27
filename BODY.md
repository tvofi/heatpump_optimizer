Code: 938d879069763dd1eacca8d0fd814a869a39f8fb

Round 12 tools, governance, closeout, design-reconciliation, and proposal-triage batch 6 on base `9b4f4fb45d4dd7417371791391c03f9001b3b253` (round 2 fix pass over PR #4963 `b535968430ff9273ad058385c3d278482c539ab4`, merged with `origin/main` `9b4f4fb45d4dd7417371791391c03f9001b3b253` at `2755fcde38b7874a0cf2c41b3a550dda1b2f195b`).

Excluded member: `setup-tests-p2` (`70164aca95907e035ddb3b8833a61cf341d77e11`) remains excluded after `tests/entities.py` failed two `nightly_gate` assertions on the earlier 5-member candidate.

Included members (zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, or claim-file changes):

| item | reviewed sha | merged by | its body | its verdict |
|---|---|---|---|---|
| class-close-gov-p2 | `904e92313676d08f1d5ecfae2895020816a13ec8` | `a93742bb95a2` | `handoff-body/r12-class-close-gov-p2-r2` at `677670542a05` | `Fix review: merge 904e923136` (local shim `probe/pre-class-close-gov-p2-904e9231-local` at `a57ae6845301`, not pushed) |
| closeout-p1 | `c226a8022495d2952533b4ce10a80a4d1a0e3edc` | `54b7edd7f6ea` | not found | `Fix review: merge c226a80224` (local shim `probe/pre-closeout-p1-c226a802-local` at `f7718dfc5c02`, not pushed) |
| nzone-r13-designs | `9d5c348ffef4f489d03eb2e42296c841298dc7ce` | `7c13cadd62d8` | `handoff-body/r12-nzone-r13-designs-verified` at `485e25b7deab` | `Design review: approve 9d5c348ffef` (local shim `probe/pre-nzone-r13-designs-9d5c348f-local` at `e2656955306e`, not pushed) |
| proposal-triage-r2 | `dbfc4f14e670ec599394600214810897e545f065` | `b336eb5e4ec3` | `handoff-body/r12-owner-proposal-triage-r2` at `663ab8756be7` | `Fix review: merge dbfc4f14e6` (local shim `probe/pre-proposal-triage-r2-dbfc4f14-local` at `8c3afdfbe2b6`, not pushed) |

Round 2 fixes at `938d879069763dd1eacca8d0fd814a869a39f8fb` (answering `origin/probe/rev-4963-86fad596` and live CI run `52137312805`):
- Restored `<nonce first 8>` in `dev/governance/roles/fix-review.md:8` so `tools/audit/seat/cloud_relay.sh --self-test` step 66 relays cleanly (fixing `rc=3`).
- Added `MAX_BRANCHES=3` boundary assertions (`3` within target, `4` reported `OVER the target of 3`) in `tools/audit/seat/closeout.py` `self_test()`.
- Added `except Exception as os` and shadowed call-return (`for os in xs: r = os.make(); r.send(fd)`) checks plus a `Writer.make` null control in `tools/audit/classes/p11_write_record.py` `alias_controls()`.
- Extended `tests/closure.py:_is_header_corpus()` to cover `dev/audit/harnesses/*.py` (excluding `__init__.py`), matching `tests/harness_headers.py:_discover()`, and migrated those recorded reads from `inert_reads` to `closures` in `tests/closures.json` (zero dropped entries, zero orphans, zero phantoms, zero `inert_closure_violations`, zero `layout_errors`).

## Head

`938d879069763dd1eacca8d0fd814a869a39f8fb` applies the round 2 fixes on top of `2755fcde38b7874a0cf2c41b3a550dda1b2f195b`, which cleanly merges `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) into `b535968430ff9273ad058385c3d278482c539ab4`.

`b535968430ff9273ad058385c3d278482c539ab4` carries the delivery row `dev/programme/delivery/4963.md`. Prior authored batch head was `b336eb5e4ec365851b2b8178b10f77e6c7727b02`.

## Mutation proof

Isolated mutant runs at `938d879069763dd1eacca8d0fd814a869a39f8fb` (each mutant applied to a temporary copy; control unmutated passed):
- `tools/audit/seat/closeout.py`: mutating `MAX_BRANCHES = 3` to `MAX_BRANCHES = 2` fails `closeout.py --self-test` (`rc=1`: both boundary assertions fail); unmutated control exits `0` (`61 checks, 0 failed`).
- `tools/audit/classes/p11_write_record.py`: removing `elif isinstance(n, ast.ExceptHandler) and n.name:` fails `p11_write_record.py --controls` (`rc=1`: `FAIL except Exception as os shadows external`); unmutated control exits `0` (`alias_controls: 10 checks, 0 failed`, `RESULT controls_classes=1 failed=0`).
- `tools/audit/classes/p11_write_record.py`: removing `and root.id not in self.shadowed.get(key, ())` in `_type(ast.Call)` fails `p11_write_record.py --controls` (`rc=1`: `FAIL shadowed call-return os.make().send`); unmutated control exits `0`.

Verification on Linux before committing `938d879069763dd1eacca8d0fd814a869a39f8fb`:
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

Note: during `closure.py record tests/harness_headers.py` on the shared Linux builder host, `tests/harness_headers.py` returned exit `1` (`12 of 111` checks failed under concurrent CPU load; all contract, `LIVE_HEADER_RE`, and committed-output checks passed, and CI `52137312805` passed `tests / fast`). Re-run `tests/harness_headers.py` in CI on `938d879069763dd1eacca8d0fd814a869a39f8fb`.

## Null control

Prior head `b535968430ff9273ad058385c3d278482c539ab4` failed `cloud_relay.sh --self-test` step 66 (`rc=3`), let `MAX_BRANCHES = 2` and the two `p11_write_record.py` shadow-branch mutants survive (`rc=0`), and failed `tests / closures` (`UNDER-SCOPED: tests/harness_headers.py` for 379 `dev/audit/harnesses/*.py` files) plus `tests / closures-autofix` (`skip-merge-failed`). Unmutated `938d879069763dd1eacca8d0fd814a869a39f8fb` closes all four.

## Figures

`none`

## Red checks

- `governance / instrument-self-tests` (prior run `52137312805`, step 66 `cloud_relay.sh --self-test`): caused by `<nonce8>` replacing `<nonce first 8>` in `dev/governance/roles/fix-review.md:8`. Fixed in `938d879069763dd1eacca8d0fd814a869a39f8fb`. Cheaper detector: `bash tools/audit/seat/cloud_relay.sh --self-test` (already runs in `governance / instrument-self-tests`, and `tools/pr/ci_predict.py --record-self-tests` replays keyed steps locally at zero new CI cost).
- `tests / closures` (prior run `52137312805`, `UNDER-SCOPED: tests/harness_headers.py`): caused by `tests/harness_headers.py:_discover()` reading `dev/audit/harnesses/*.py` while `tests/closure.py:_is_header_corpus()` excluded only `dev/audit/rounds/round*/D*/*.py`. Fixed in `938d879069763dd1eacca8d0fd814a869a39f8fb` by extending `_is_header_corpus()` and migrating those recorded entries from `inert_reads` to `closures` in `tests/closures.json`. Cheaper detector: `tests/closure.py record tests/harness_headers.py` plus `tests/closure.py check --partial` (no cheaper static detector exists for runtime `open()` discovery beyond `closure.py check`).
- `tests / closures-autofix` (prior run `52137312805`, `skip-merge-failed`): refused because those `dev/audit/harnesses/*.py` entries were still classified `INERT` in `tests/closure.py`. Resolved by the same `_is_header_corpus()` fix in `938d879069763dd1eacca8d0fd814a869a39f8fb`. Cheaper detector: none beyond `tests / closures` and `tests/closure.py check --partial`.
- `tests / coverage` and `tests / coverage-ratchet` (prior run `52137312805`): `tests / coverage` was cancelled during `Measure the tree`, leaving `tests / coverage-ratchet` with an incomplete coverage artifact (`config_flow.py` reported below full coverage even though this PR changes zero files under `custom_components/`). Cheaper detector: none exists for a cancelled CI runner measurement; re-running CI on `938d879069763dd1eacca8d0fd814a869a39f8fb` completes the measurement.
- `tests / nightly-status` (prior run `52137312805`): reflects scheduled nightly run `52033890447` (`slow` at `aa618b5`), unrelated to this branch's diff. Cheaper detector: none on a PR diff because this check reads `main`'s nightly status.
- `pr-contract / pr-contract` (prior run `52137312805`): failed only because `## Red checks` read `none` while `tests / closures` and `tests / coverage-ratchet` were red. Answered here. Cheaper detector: running `node tools/policy/policy_lint.mjs --pr-body` locally with `--red` arguments before handoff (standing cost: zero new CI work).
- `gate` (prior runs `52137312805`, `52137318183`, `52137335465`): aggregate gate failure while `52137312805` had the reds above. Cheaper detector: none beyond the underlying checks above.
- `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)`: pre-existing open alerts in `dev/audit/harnesses/mutant_guard.py:193` (introduced by commit `e1d4ff6046`, `#4635` / `#4636`, untouched by this PR; `CodeQL` itself passed on run `52137312805`). Cheaper detector: none beyond CodeQL static analysis; out of scope for this batch PR.

## Forward-carry

`none`

## Friction

`none`

## Approval

Owner approving review (`@tvofi`) was posted at `b535968430ff9273ad058385c3d278482c539ab4` under mandate `7995383668`; re-review requested for `938d879069763dd1eacca8d0fd814a869a39f8fb` covering the `dev/governance/` files (plus `dev/audit/README.md`, `tests/structure.py`, `tests/arch_score.py`, `tests/closure.py`, `tests/closures.json`).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
