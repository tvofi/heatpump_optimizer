Fix review: merge 2980dbab35146b27dfcccd3ab1094c1d4dd424ab

bus-nonce: 5f3461e33ae9772e4dead373cc433059
pending-ci: gate

## Evidence

- Round 1, full review against merge base e6591256e96d350973bd435bed1cd99465754a54; PR head read via REST equals 2980dbab35146b27dfcccd3ab1094c1d4dd424ab.
- Diff: .github/workflows/dependency-graph.yml swaps job order, submit now needs: check with if: ${{ !cancelled() }} so it runs on push/dispatch (check skipped) and on schedule after check (red or green); tools/pr/depgraph.py adds schedule_submits and two self-test rows; delivery row. No custom_components/ or www/ change, so the D12 matrix is not reached.
- Mutation proof re-run (ev/mutants.txt): the body's three hand mutants reproduce; additionally if-deleted and success() mutants (which would stop push-event submits, since check is skipped on push) are killed via the null-control row.
- Figures re-derived by REST (ev/checks.txt): startup_failure runs at 084d325e, queued Dependabot graph job 47899532684, the four red scheduled runs and last green 47758498926, last push submit 46365688786 on 3bc15979; lock-touching pushes since 11-25 are 084d325e and 3bc15979.
- Scope SCOPED 2 scripts at e6591256 (body quotes it at 9fcab2c0, the pre-merge base; same count). vacuous_probe PASS; env_drift clean; VERSION, manifest and notes heading untouched; merge-tree with origin/main exits 0.
- CI: classify at 2980dbab35146b27dfcccd3ab1094c1d4dd424ab printed WAIT (pending: gate, red: none) for 30 min of polling (ev/classify.txt). tests / nightly-status is red but outside the owed-reds set. The live SBOM STALE null control is the body's figure, not re-taken here (needs the dependency-graph read the body cites).

## Findings

- The schedule trigger itself is unpinned: commenting out the schedule: cron lines leaves depgraph --self-test green, so the daily submit rests on a line the self-test does not read. The line is pre-existing and outside the diff's changed lines. Carry: dismissed: pre-existing unchanged line, not a mutant this diff owes
- The !cancelled() and success() mutants are killed only because the null-control's string replace no-ops on them, not by a predicate on the if: expression. Carry: dismissed: killed either way; detector shape is adequate for a hotfix
