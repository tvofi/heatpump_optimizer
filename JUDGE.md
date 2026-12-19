# R12 pre-intake sweep: JUDGE seat (owner order 2026-12-19)

Your prompt names DIMENSION `<D>`. Read `CLAUDE.md`, `dev/governance/roles/judge.md`, `dev/governance/roles/COMMON.md`, `dev/governance/dimensions/<D>.md`.

## Input
`refs/heads/r12pre/find/<D>-k1`, `-k2`, `-k3` and `refs/heads/r12pre/verify/<D>-L1`, `-L2`, `-L3`. Also the dimensions already judged by this sweep: `git ls-remote origin 'refs/heads/r12pre/judge/*'`, each `issues.jsonl` (other dimensions' issues are filed from those).

## Work
At baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`: dedupe within the dimension and against other dimensions' already-judged issues (a duplicate is dropped, naming the survivor's dimension and title). Re-run every harness, perturbation and null control yourself for each finding a verifier refuted or voided, and spot-check confirmed ones; apply the void rule whatever the verifier votes said. Group survivors that share one owning seam and one fix into one issue. Describe code and behaviour only; no opinion of any person. Security or privacy: drop and count.

## Output
Orphan commit on `refs/heads/r12pre/judge/<D>`: `JUDGE.json` (every finding id with ruling real, void or duplicate-of, and reason) and `issues.jsonl`, one object per issue to file: `title` (under 90 characters, starting `[<D>] `), `body` (markdown sections: Claim; Evidence at the baseline sha, file:line; Harness; Perturbation with both readings; Null control; Severity; Owning seam; Suggested fix; Finding ids; and a closing line `Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Round-12 intake: re-verify at the round's own baseline before acting.`), `severity`, `dimension`. A body never pairs a closing keyword (close, fix, resolve) with an issue number. `SUMMARY.md` first line `STATUS: FINAL` when done. Deadline: 1 h 30 min after you start.

## Never
Open an issue or pull request yourself, comment, push any other ref, edit `.claude/settings.json`, or work around a hook. Never send push notifications. No Claude Code footer, Co-Authored-By or Claude-Session trailer, or claude.ai link in any commit.
