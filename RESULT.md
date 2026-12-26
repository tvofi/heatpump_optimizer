# RESULT: ciproxy-c15speed-7d02d97e

head=7d02d97e931f057a7ad031c0afaaba842b19333f
target=7d02d97e931f057a7ad031c0afaaba842b19333f
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=85ff3af25581a6f113f35f0dc1d8be7b4cdf492a

arch_score rc=0 (1821 s, logs/000.log)

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: PART-PASS ciproxy-c15speed-7d02d97e, the plan lacks run.sh, structure, class_ratchet, policy_lint, no-copies, fold_ledger, @wave, @selftests

## Timings and comparison (added after the run)

- arch_score (tests/arch_score.py, whole): rc=0, wall 1821 s, 649 of 649 architecture score checks passed, 0 FAIL lines (log logs/000.log).
- Architecture score, tree 7d02d97e, tool of fa4cebec (the tools/audit/archscore folder swapped into a second checkout at 7d02d97e, the tree otherwise unchanged): `score.py --diff fa4cebec`: dS +0.0000 NULL, rc=0, wall 127 s.
- Architecture score, tree 7d02d97e, tool of 7d02d97e (the tree's own tool): `score.py --diff fa4cebec`: dS +0.0000 NULL, rc=0, wall 115 s.
- Caveat: the first score run's tree includes the fa4 tool folder in place of the 7d02 one, so the two trees differ in that folder only. Both runs read NULL.
