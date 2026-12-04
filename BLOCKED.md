# BLOCKED: r11-repair-3907 (PR #3907, R11-OUTSIDE-START-APPROACH), fire 3

Question: `python3 tests/mutation_table.py --pin-killed --base origin/main` cannot finish in this seat. The pull request's head is 8d25d2c5647be87de4c9fffc6fdec335222a9c1d, it has 47 new unpinned sites against 69c36b4448, and the container has 4 cores. Which should it be? (a) Hand off with the mutation red answered as the diff's own and left to `mutation-autofix`, which pins `custom_components/` sites on Linux CI. A fixer would then triage the survivors left in the bot's commit (ci-autofix.md: wait for the bot commit, do not duplicate). (b) Re-dispatch the pin drive to a seat with more cores, or without the 2-hour background ceiling. The seat recommends (a): every one of the 47 sites is under `custom_components/heatpump_optimizer/`, which is that lane's scope.

## Measured at 8d25d2c564 (merge-tree against origin/main: no conflict)

- Attempt 1: `--jobs 4`, unsharded. Stopped at 30 min by the tool's default background timeout. The baselines and the null control (`approach.py:32 NULL_COMMENT`, survived every driver) completed, and no mutant verdict was recorded.
- Attempt 2: `--jobs 4 --budget-minutes 115`. Lost about 30 min in to a container restart. No mutant verdict was recorded.
- Attempt 3: `--jobs 4 --shard 1/4`, 13 sites. Stopped at the 2-hour background ceiling. `tests/features.py` runs were live at 17 min each, and no mutant verdict was recorded. The ledger is unchanged (`git status` is clean).
- Nothing is committed beyond the PR head: there is no pin to keep and no survivor list to triage.
