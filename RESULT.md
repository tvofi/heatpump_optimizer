partial: tests/entities.py ended rc=1 (6 of 3535 ENTITY CHECKS FAILED, pre-existing on base ac48ebb63f27); code and probe pushed.
Not done / red:
- tests/entities.py: rc=1, 6 of 3535 ENTITY CHECKS FAILED (4x tests/features.py 105364>105351 freeze, policy_lint template arm rc=1, release ZIP build step fails); none caused by README.md:1033.
- Other suite scripts (env_drift, structure, mutation_table, features*) not re-run after deleting the 1 sentence in README.md.
Code:
- Base: ac48ebb63f27a3b4b29eafe1f5cad791f16b171c (refs/heads/handoff-wip/r13-emitter-known-2)
- Commit: cfba701a852f7885f54ee2f053daa8bca3ed265f -> refs/heads/handoff-wip/r13-emitter-known-f1 (hpo-fixer <70032254+tvofi@users.noreply.github.com>)
- Edit: README.md:1033 deleted last sentence ("A loop that heats radiators has no such limit ..."); grep across README.md and docs/ found 0 other occurrences of that claim.
Checks at cfba701a852f7885f54ee2f053daa8bca3ed265f (burst Linux runner, nice -n 18, detached):
- env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests:tests/hastub:custom_components python3 tests/doc_claims.py -> rc=0 | ALL 493 checks PASSED | logs/doc_claims.log, logs/doc_claims.rc
- env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests:tests/hastub:custom_components python3 tests/entities.py -> rc=1 | 6 of 3535 ENTITY CHECKS FAILED | logs/entities.log, logs/entities.rc
Probe files: RESULT.md, BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g40 (machine path prefixes redacted in logs/).
