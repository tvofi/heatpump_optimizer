head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
doc_claims rc=0 seconds=405
structure rc=0 seconds=185
harness_headers rc=0 seconds=210
env_drift rc=0 seconds=127
golden rc=0 seconds=341
card rc=0 seconds=256
card_drift rc=0 seconds=6
arch_score_head rc=0 seconds=131

NOTE: card and card_drift first ran with rc=1 in 0 seconds: FAIL line 'plan payload ... not found -- run tests/plan_view.py first'.
They were re-run after tests/plan_view.py (rc=0, payload written under the temp root). Both red-then-green runs are in this record; the first runs' logs are not kept.
tests/plan_view.py itself: rc=0 (log: logs/plan_view.log).
The card run took longer than 220 s in the foreground and was re-run detached; the detached run is the one recorded.

## FAIL lines
doc_claims: 'FAIL' occurrences are planted self-test lines (names such as 'no FAIL line' and 'ok' rows), not failures; excluded.
card / card_drift: no FAIL line in the re-run logs.

VERDICT: PASS
