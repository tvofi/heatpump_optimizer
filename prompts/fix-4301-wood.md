# Fixer Assignment: PR #4301 (`R11-OUTSIDE-WOOD-MASONRY-HEATER`) Repair

Branch: `fix/r11-outside-wood-masonry-heater` (PR `#4301`, currently at `466644acbde6c7f872f357dd65c8fce6c68fcf79`, `DIRTY`).
Role contract: Read `dev/governance/roles/fixer.md` and `CLAUDE.md` before editing. You are in the **cloud** — NEVER run unscoped `tests/run.sh`, full `tests/replay.py`, or `tests/optimality.py`; NEVER push directly to a PR, only push `handoff/r11-outside-wood-masonry-heater` via `bus.sh` and report exact head SHA and test results.

## Failures to Repair on PR #4301
1. **Merge `origin/main` cleanly**: PR `#4301` is `DIRTY` behind `origin/main` (past `v10.4.10` and `#4303`; note `origin/main` also carries the `_fold_worker` fix for `governance / instrument-self-tests`). Merge `origin/main` into `fix/r11-outside-wood-masonry-heater` carefully preserving both parents' clauses and checking `tests/env_drift.py --claims-only origin/main`.
2. **Fix `node tests/card.mjs` (`UX-HEALTH A`, 6 failures in CI job `151936583850`)**:
   - Observed failures across all 6 languages (`en`, `sv`, `de`, `fi`, `nb`, `da`):
     `FAIL UX-HEALTH A: the card's <lang> input labels are the options flow's, marker stripped, and no others`
   - Any room-side masonry/stove heat source labels added/modified in `translations/*.json` / `strings.json` options flow must match the card's input labels (or card translation parity) cleanly. Run `node tests/card.mjs` locally until `0 FAILED`.
3. **Mutation pins & closures**:
   - Run `python3 tests/mutation_table.py --pin-killed --ref $(git merge-base origin/main HEAD)` so newly added killable sites are pinned cleanly (`## Unpinned sites` / `tests / mutation` failed at `466644acbd`).
   - Run `python3 tools/pr/ci_predict.py --base origin/main` and fix any closures/governance issues.
4. **Scoped Gate Verification**:
   - Run `node tests/card.mjs`, `python3 tools/ci/selftest_scope.py --ref $(git merge-base origin/main HEAD)`, `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`, and scoped `tools/audit/prepr.sh`.
   - Push to `refs/heads/handoff/r11-outside-wood-masonry-heater` via `bus.sh` and report new head SHA and test outputs.
