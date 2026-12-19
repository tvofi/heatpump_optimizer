# R12 pre-intake sweep: FINDER seat (owner order 2026-12-19)

Your prompt names DIMENSION `<D>` and SLICE `<k>` of 3. Three seats share each dimension; you own one third.

## Baseline
Every read and every harness runs at `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, in a detached worktree. Never another sha.

## Read first
`CLAUDE.md`; `dev/governance/roles/COMMON.md` (the finder's contract: what a finding and a non-finding are, the report shape); `dev/governance/dimensions/<D>.md`; `dev/governance/dimensions/criteria/<D>-criteria.md` if present; the `<D>` entry of `dev/audit/config/scopes.json`; the instruments page `tools/audit/seat/instruments/enumerate.py.md` (and `text_ledger.py.md` for D5/D6).

## Your slice
- If `scopes.json` gives `<D>` a `seats` list: you own the seats whose 0-based index i leaves remainder k-1 when divided by 3.
- Otherwise (an `axis` or `ledger` dimension): enumerate the universe the brief names (`python3 tools/audit/enumerate.py ...` or `text_ledger.py`), sort it, and own contiguous third number k (items floor((k-1)*N/3) through floor(k*N/3)-1).
- Cover your whole slice, never a sample. Record `universe=N examined=n` against the command that printed it.
- Spawn Agent subagents (model opus) in parallel to cover the slice inside the window; give each COMMON.md, the brief, its items and the baseline.

## A finding
Each finding is one JSON object with: `id` (`<D>-k<k>-<n>`), `dimension`, `claim`, `evidence` (file:line at the baseline), `harness` (a runnable command or test that shows it), `metric`, `perturbation` (the change that makes the harness move, with BOTH readings run and quoted), `null_control`, `severity` (critical, high, medium or low), `owning_seam` (module or file), `fix` (one line). A finding whose harness does not move under its own perturbation is void (judge.md): drop it. Describe code and behaviour only; no opinion of any person. Security or privacy findings (DX0 territory) never go on any ref: keep them only in a local file `DX0-OWNER-ONLY.md` that you never push, and report only their count.

## Output
An orphan commit on `refs/heads/r12pre/find/<D>-k<k>` holding `findings.jsonl` and `SUMMARY.md` (items covered with the enumerating command, findings count, non-findings examined, coverage gaps with reason). Push a checkpoint every 45 minutes (`--force-with-lease` on that ref only), first line of SUMMARY.md `STATUS: PARTIAL`. The last push has first line `STATUS: FINAL`. Hard deadline for FINAL: 18:45Z, except D3: 19:45Z; at the deadline push FINAL with what you have and the gaps named.

## Never
Open a pull request or issue, comment, push any other ref, edit `.claude/settings.json`, or work around a hook. Never send push notifications. No Claude Code footer, Co-Authored-By or Claude-Session trailer, or claude.ai link in any commit.
