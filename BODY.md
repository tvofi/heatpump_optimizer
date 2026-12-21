Round 12 finder cut (`dev/audit/rounds/round12/finder-cut/`, 14 files) from `origin/handoff/r12-finder-cut` (`a2b25e3afff5e3646724ce343ce5a5693a086967`), merged with `origin/main` (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7`).

Implements the 2026-12-19 trim ruling, D12/D16 ledger format carried in prompts (owner ruling 2026-12-20), and `resplit.py` spreading D11.M4/M5 over three seats. Excludes `dev/audit/rounds/round12/finder-cut/README.md` in `dev/governance/config/corpus_excluded.json` and records the seven `dev/audit/rounds/round12/finder-cut/*.py` `inert_reads` of `tests/class_ratchet.py` and `tests/harness_headers.py` in `tests/closures.json`.

## Head

`b1eb64aed1c9e04e5d4f64077f828da668992393`

## Mutation proof

n/a: Round 12 finder-cut scripts and prompt cut under `dev/audit/rounds/round12/finder-cut/`, corpus exclusion entry in `dev/governance/config/corpus_excluded.json`, and `inert_reads` in `tests/closures.json`; zero production code touched.

## Null control

n/a: `dev/audit/` is on `tests/closure.py`'s `INERT` list; `node tools/policy/policy_lint.mjs` (0 errors across 58 policy files), `python3 tools/audit/seat/ref_privacy.py --check` (0 refused), `python3 tests/structure.py`, and `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` (476 checks) pass.

## Figures

none

## Red checks

- `governance / policy-docs` and `governance / env-matrix`: failed on pre-merge head `bc6238413507` with `[named-docs] dev/audit/rounds/round12/finder-cut/README.md` (named via `ratchet-budgets.md` without an entry in `dev/governance/config/corpus_excluded.json`). Cheaper detector: `node tools/policy/policy_lint.mjs` (standing cost ~90s, already wired in `prepr.sh`). Fixed by adding `dev/audit/rounds/round12/finder-cut/README.md` to `dev/governance/config/corpus_excluded.json`.
- `governance / instrument-self-tests`: failed on pre-merge head `bc6238413507` (pre-v11.0.0 base `b29766d502e0`) on `selftest-scope` (`AttributeError: module '__main__' has no attribute '_fold_worker'`). Cheaper detector: `python3 -I tools/ci/selftest_scope.py --self-test` (standing cost ~20s, already wired in `prepr.sh`). Fixed by merging `origin/main` (`8178ae9f363a`), which holds the `_fold_worker` fix (`185 checks, 0 failed`).
- `tests / closures` and `tests / closures-autofix`: `tests / closures` failed on `bc6238413507` with `INERT READS UNDER-APPROXIMATED` (`tests/class_ratchet.py` reading `dev/audit/rounds/round12/finder-cut/*.py`), and `tests / closures-autofix` exited `skip-still-fails` (`tests/entities.py` exited 1 against the pre-v11.0.0 base). Cheaper detector: `./tests/derive_closures.sh --single <script>` under Linux `strace` (~2m per script; `ci_predict.py` flags missing `inert_reads` only when the directory already holds a sibling in `inert_reads`, not for a new directory). Fixed by recording `tests/class_ratchet.py` and `tests/harness_headers.py` on Linux and merging the seven `dev/audit/rounds/round12/finder-cut/*.py` `inert_reads` into `tests/closures.json`.
- `tests / nightly-status`: failed on `bc6238413507` due to pre-existing `mutation-nightly` and `nightly-ha (floor)` failures on `origin/main` run `50715060230`, outside this branch. Cheaper detector: none (reads GitHub Actions nightly status on `main`).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
