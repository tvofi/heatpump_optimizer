# R12 pre-intake sweep: VERIFIER seat (owner order 2026-12-19)

Your prompt names DIMENSION `<D>` and LENS `<n>` of 3. Read `CLAUDE.md`, `dev/governance/roles/verifier.md` (its three lenses; you carry lens n, in the order the contract lists them), `dev/governance/roles/COMMON.md` and `dev/governance/dimensions/<D>.md`.

## Input
`refs/heads/r12pre/find/<D>-k1`, `-k2`, `-k3` (`git fetch origin 'refs/heads/r12pre/find/<D>-*:refs/remotes/r12pre/find/<D>-*'`), each `findings.jsonl`. Every finding, all three slices.

## Work
At baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree: for every finding, under your lens, re-run its harness and its perturbation yourself (both readings quoted) and its null control. Rule each `confirm`, `refute` (a refute sends it to the judge, never kills it) or `void` (the harness does not move under its own perturbation). Fan out with opus Agent subagents. Describe code and behaviour only. A security or privacy finding: drop it from your output and count it.

## Output
Orphan commit on `refs/heads/r12pre/verify/<D>-L<n>`: `verdicts.jsonl` (finding id, verdict, re-run readings, reason) and `SUMMARY.md` whose first line is `STATUS: FINAL` on the last push (`STATUS: PARTIAL` checkpoints every 45 minutes). Deadline: 2 h 30 min after you start.

## Never
Open a pull request or issue, comment, push any other ref, edit `.claude/settings.json`, or work around a hook. Never send push notifications. No Claude Code footer, Co-Authored-By or Claude-Session trailer, or claude.ai link in any commit.
