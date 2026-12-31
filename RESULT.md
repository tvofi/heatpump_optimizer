INCOMPLETE

# rehearse-r13-finder-start

## Tree
origin/main 9fdad610b6 joined, in order, with docs/r13-start-evaluation 33e2da6871, policy/r13-finder-full-universe e588dfe3bf, fix/r13-step-speed d0384df20d, handoff-wip/r13-ha-deps-pr3 ad52e4eac4 (pr3b does not exist on origin). No conflict in any of the four merges. Joined tree object: 874e2d4c47ad99258aa24b31aa2ec8da3c31da7e.

## Step 1, Prepare (box B8's six isolated seats), 4 cores, 15 GiB
| part | result | seconds |
|---|---|---|
| export (git archive, current paths, --strip 13) | ok; 7010 earlier-round files removed, 486 kept | 8 |
| 6 worktrees (D13-s1..3, D15-s1..3), copy and strip | ok | 51 |
| check_scopes.py --round 13 | rc 1, see step 3 | 35 |
| drift warm, as the prompt writes it | **rc 1** | 0 |
| drift warm from a throwaway worktree one empty commit above the baseline | ok | 316 |

Failures:
1. The Prepare prompt's drift warm (`env_drift.py --all <baseline>` from the repository) is refused as SELF-COMPARISON when the repository's HEAD is the baseline. Remedy that worked: `git worktree add --detach ../warm <baseline>`, `git commit --allow-empty`, run the same command there.
2. `tools/audit/prepare_baseline.sh 13 <sha>` (the instrument's own path, not the workflow's) refuses with `PYTHON=python3` because it tests `-x "$PYTHON"`: PYTHON must be a full path.
