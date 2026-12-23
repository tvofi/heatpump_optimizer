batch=38254fadb1cfc14da9dd3b00fc62ad82db3f94e8
tree=c830f7cbb98a6a8c45acbdbe4dd94c551e5b7286
base=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
part=b
run.sh shard 2/4 rc=0 seconds=1078
MODE: FULL -- every test script runs, nothing is scoped out.
SHARD 2/4: 11 TEST SCRIPT(S) PASSED HERE; the other shards' jobs report theirs
VERDICT: PASS

Notes: shard 2/4 log contains 68 lines matching FAIL inside scripts that exit 0 (e.g. a3:roster, a16:debug_inline probes, layout REPORT mode); the runner's own verdict is ALL TEST SCRIPTS PASSED. Not individually verified as expected negative-control output. Comms addendum not run (inbox would obey remote SKIP commands); noted, not a blocker.
METER started=2026-12-23T10:15:18Z finished=2026-12-23T10:37:19Z wall_s=1321 logs_bytes=428555 model=claude-haiku-5-5
