The selftest-absorb job (`.github/workflows/selftest-absorb.yml`): main's push runs measured self-test reads `tools/ci/selftest_closures.json` misses, and this pull request commits them -- 9 read(s) added to 9 step(s), absorbed from run(s) 50831460609,50785971875,50746004033,50666023282,50597314433,50528977635 by `35d80020869ff8543ff4c72ab2cec64ce7e6c795`'s parent (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7`)'s `selftest_scope.py absorb`. Round 2 merges `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`, PR #4806), which supplies the `tests/card_drift.mjs` `maxBuffer: 64 << 20` fix for the `v11.0.0` `heatpump-optimizer-card.js` size crossing Node's 1 MiB `execFileSync` default. The three-dot diff against `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`) remains `tools/ci/selftest_closures.json` alone (+9 lines, 0 deletions).

Note for automerge: `tools/audit/seat/selftest_absorb.py`'s `verify` and `automerge_refusals` accept only a single-parent commit authored by `hpo-author[bot]` on `handoff/selftest-absorb` whose message names `--at <parent>` and `--run <ids>` and whose `HEAD^..HEAD` diff is `tools/ci/selftest_closures.json` alone. This merge commit satisfies the fixer repair path and keeps `git diff origin/main...HEAD` table-only, but will not satisfy `selftest_absorb.py`'s automerge guard; regenerating via `selftest-absorb.yml` on `main` after CI finishes at `954510d617df987f472eaa025d18f43b611bc9a9` produces an automerge-eligible commit.

## Head

`3828ae963541c866b3d569bc3bba47fbf9e77727` (clean merge of `origin/main` `954510d617df987f472eaa025d18f43b611bc9a9` into `35d80020869ff8543ff4c72ab2cec64ce7e6c795`, measured 2026-12-21T20:43Z)

## Mutation proof

n/a: generated data only in `origin/main...HEAD` -- the one changed file is `tools/ci/selftest_closures.json`, written by `selftest_scope.py absorb`; no code is changed on this branch relative to `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`).

## Null control

n/a: no quantified claim added beyond the reproduced failure and post-merge check below. Before merging `origin/main`, `execFileSync("git", ["show", "8178ae9f363ace2c6a66a59ee2322d0c08012cb7:custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"], ...)` with Node `v22.23.5`'s default `maxBuffer` (1 MiB) failed with `ERR ENOBUFS spawnSync git ENOBUFS` on the 1,114,050-byte blob; after merging `954510d617df987f472eaa025d18f43b611bc9a9`, `node tests/card_drift.mjs origin/main` passes all 50 states identically.

## Figures

- card blob size at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `git cat-file -s 8178ae9f363ace2c6a66a59ee2322d0c08012cb7:custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` -> `1114050` bytes (exceeds Node `execFileSync` default `maxBuffer` of `1048576` bytes; at `f7c25200b3` it was `1037030` bytes)
- three-dot diff against `origin/main`: `git diff --stat origin/main...3828ae963541c866b3d569bc3bba47fbf9e77727` -> `tools/ci/selftest_closures.json | 9 +++++++++` (1 file, 9 insertions)
- failing check re-run after merging `origin/main`: `PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card_drift.mjs origin/main` -> `card_drift: origin/main = 954510d617df, tree = 3828ae963541, 50 states` / `card_drift: identical in all 50 states` (exit 0)
- closure scope check: `python3 tests/closure.py select --diff 954510d617df987f472eaa025d18f43b611bc9a9` -> `MODE: FULL` (`tools/ci/selftest_closures.json` changes the gate itself)
- original single-parent commit verification command (applies to `35d80020869ff8543ff4c72ab2cec64ce7e6c795`, not the merge commit): `python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head 35d80020869ff8543ff4c72ab2cec64ce7e6c795`

## Red checks

- `tests / fast (3.14, 4/4)` (run `50855768263`, job `157007996161`): 15 of 16 scripts passed; `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` exited 1 printing `FAIL: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (8178ae9f363a) has no custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Cause: at `v11.0.0` (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7`), `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` reached `1114050` bytes, exceeding Node's 1 MiB `execFileSync` default `maxBuffer`; `showAt()` in `tests/card_drift.mjs` caught `ENOBUFS` and returned `null`, masking the buffer overflow as a missing file. Cheaper detector: `node tests/card_drift.mjs` itself detects it in ~2 s once the card crosses 1 MiB; PR #4806 (`954510d617df987f472eaa025d18f43b611bc9a9`) raised `showAt()`'s `maxBuffer` to `64 << 20` on `main` (standing cost: zero; matching `tests/card_browser.mjs`). Fixed here by merging `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`); `node tests/card_drift.mjs origin/main` passes locally in all 50 states.
- `tests / nightly-status` (run `50855768263`, job `157008052433`, non-required): reports dispatched nightly run `50715060230` (`2026-12-21T02:33:15+00:00`, head `924c213`) failed on `mutation-ledger-plan`, `mutation-nightly`, and `nightly-ha (floor)`. Unrelated to this `tools/ci/selftest_closures.json`-only branch; cleared by a green `nightly.yml` dispatch on `main`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
