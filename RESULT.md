VERDICT: PART-PASS
head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
job=ciproxy-d1m-clos-b (closures part b of batch D1, record-only, Linux strace)
golden_ref=2a8916addd914e0c37f925dba6213fc30d3e0ad0 (HEAD^1 of head, as the closures job sets it)
host_probe rc=0 (logs/run.log)
tests/features.py rc=0 seconds=1206
tests/features_plan.py rc=0 seconds=796
derive_closures.sh --scripts-from scripts.txt --record-only: rc=0 (tests/closures.json left untouched)
Recordings: closures-out/ (features.py.json, features_plan.py.json, plus raw .out)
Logs: logs/run.log
Note: seconds are wall time from the start of each record line to its done line in run.log.
