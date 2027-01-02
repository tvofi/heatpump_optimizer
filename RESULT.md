# G13 result (R13-RECORDS-ONE-READER, addition of 2 January)

Not done / incomplete:
- E13-ROLE-CLAUSES: code-defect left mapped to null (no numbered step in fix-review.md; policy edit outside card paths).
- Checks incomplete at 600s command limit under load 7-9 on 4 cores: tests/doc_claims.py (rc -1), tests/entities.py (rc -1, 0 FAIL in first 1909 lines).
- Not re-run whole after fixing 4 selftest needles/guards: round_metrics.py --self-test with mutants (101/105 in pass 1, 4/4 re-run killed, --no-mutants ok).

Done (atop 8f3e2766fc2307bee9cf8b0bd7a1b2dcde7e3348 -> d5187ce13fdac9e5298fd7ee0fb5ba6a6e3e113f):
1. E13-ROLE-CLAUSES bb04ec79dfc0e7b5a1e8db775a3ce300fc46c1bf (review_strength 161/0, check-wave-script 385/0)
2. E13-MERGE-GROUP-LINK a959ed9cb4e3b4dfddd7faf7de2375045dbcaa58 (batch_build 160/0, round_metrics --no-mutants ok)
3. E13-ROUND-METRICS-CLOSED 7814c6e1efad7606b34641ffd908d5db3f0a2dcb (round_metrics 101+4/105 mutants, --no-mutants ok)
4. E13-GATE-RED-CAUSE d5187ce13fdac9e5298fd7ee0fb5ba6a6e3e113f (gate 183/0, loop_ledger 0 failed / 80 mutants)

Checks:
- structure.py rc=0: STRUCTURE RATCHET PASSED
- selftest_wiring.py --check rc=0: selftest_wiring: 0 index gap(s)
- tmp_paths.py --check rc=0: tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 4a56951fdb79
- _ow_two_owners (inline): []; ci.yml gate pin check (inline): True
- tools/pr/app_comment.sh: untouched. tests/run.sh, replay.py, stress.py: not run.
