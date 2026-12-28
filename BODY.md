Batch U (`handoff/r12-batch-u`): joins two reviewed Round 12 handoffs (`R12-TEXT-comments-tests` via `origin/handoff/r12-batch-tools-5` @ `bfbaa7e6a2f` and `R12-OWNER-INSTALL-REPLAY` via `origin/handoff/r12-owner-install-replay` @ `58a1c10d0c0`) on top of `origin/main` (`b1664ef07e3fa44f15db86339a46a1a063e71bfd`), and wires `tools/replay/install_replay.py --self-test` into `.github/workflows/governance.yml` (`instrument-self-tests`).

`git diff --name-only origin/main...HEAD` touches 9 files (0 files under `custom_components/`, `hacs.json`, `README.md`, or `LICENSE`; 1 workflow edit under `.github/workflows/governance.yml`).

## Summary

1. **`R12-TEXT-comments-tests`** (`origin/handoff/r12-batch-tools-5` @ `bfbaa7e6a2f`, merged at `37e70fccbca`): aligns `tests/README.md` with the scoped gate, closures, and harnesses (`#4540` refs) and tightens `tests/coverage_ratchet.py` docstrings (`long_units_base=1911` -> `long_units_head=1910`). Per commit `9ca063928a5`, the 10 overlapping files of `R12-TEXT-comments-tests` and `R12-TEXT-card` are deferred to the post-merge tail.
2. **`R12-OWNER-INSTALL-REPLAY`** (`origin/handoff/r12-owner-install-replay` @ `58a1c10d0c0`, merged at `7a257068613`): adds `tools/replay/install_replay.py` (646 lines) to replay every registered install in `dev/audit/config/bundles.json` (`described` and `bundles` with explicit `unread` allowlist) against a previous release through `tests/replay.py`'s `run_fixture`, wires its self-test into `tests/closure.py` (`replay_reach`), classifies it in `tests/closures.json`, and pins the register and refusal checks in `tests/entities.py`.

Changed files (`git diff --name-only origin/main...HEAD`, 9 total, 0 production/doc-root files):
- `.github/workflows/governance.yml`
- `dev/audit/config/bundles.json`
- `tests/README.md`
- `tests/closure.py`
- `tests/closures.json`
- `tests/coverage_ratchet.py`
- `tests/entities.py`
- `tests/replay.py`
- `tools/replay/install_replay.py`

No `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` file is modified.

Related to #4384, #4393, #4394, #4395 (swept in `Batch W`).

(`R12-OWNER-INSTALL-REPLAY` has `issues: []` in `dev/programme/rosters/wave-r12-groups.json`.)

## Head

`7c9ae7afaf3bc661f01b89d1915ca935c6c47334`

Merge-base with `origin/main`: `b1664ef07e3fa44f15db86339a46a1a063e71bfd`.

Two `--no-ff` merges plus `origin/main` merge and self-test wiring:
- `37e70fccbca` (`origin/handoff/r12-batch-tools-5` @ `bfbaa7e6a2f`)
- `7a257068613` (`origin/handoff/r12-owner-install-replay` @ `58a1c10d0c0`)
- `c221b4859f4` (merge `origin/main` @ `b1664ef07e3`)
- `7c9ae7afaf3` (`ci: wire install_replay.py --self-test into governance instrument-self-tests`)

## Approval

Covered by standing owner mandate `7995383668` on `#3394` (scope `all`, valid to `2027-01-15T06:14Z`).
- `R12-OWNER-INSTALL-REPLAY` (`58a1c10d0c0`): `Fix review: merge` at `c69f83c11bd`.
- `R12-TEXT-comments-tests` (`bfbaa7e6a2f`): comment/docstring alignment only (`tests/README.md`, `tests/coverage_ratchet.py`), zero production files.

## Mutation proof

Local verification at `7c9ae7afaf3bc661f01b89d1915ca935c6c47334`:
- `python3 -I tools/audit/seat/selftest_wiring.py --check` -> `selftest_wiring: 185 self-testing, 185 wired, 0 unwired`
- `python3 -I tools/replay/install_replay.py --self-test` -> `ALL 18 install replay checks PASSED` (exercises negative refusal paths: wrongly stored wrapped house refused, misspelt key refused, solved value mismatch refused, wrongly stored wrapped bundle refused with non-zero exit, misspelt bundle key refused, unlisted unread key in bundle refused, identical houses marked suspect, no-effect day named).
- `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies` -> `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tests/comment_ratchet.py` -> `RESULT base=267af13547f9 files=262 long_units_base=1911 long_units_head=1910` / `comment_ratchet: OK`.

## Null control

- `python3 tools/replay/install_replay.py --self-test` explicitly asserts `ok   null: a tree against itself moves nothing`, `ok   a read bundle runs and moves nothing against itself`, and `ok   two differing houses are not`.
- `tests/comment_ratchet.py` compares against merge-base `267af13547f9` (`long_units_base=1911` -> `long_units_head=1910`, strictly non-increasing).

## Figures

none

## Red checks

none

## Forward-carry

- `R12-TEXT-card` and the 10 overlapping files of `R12-TEXT-comments-tests` remain deferred to the post-merge tail per commit `9ca063928a5`. Carry: `R12-TEXT-comments-tests`
- Note on `tests/closures.json` (`04c022a629e`): `tools/replay/install_replay.py` was entered into `tests/entities.py`'s closure by hand because Darwin `--single` exited 1 under the recorder; CI's Linux `closures` job re-records on `main`. Carry: `R12-OWNER-INSTALL-REPLAY`

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
