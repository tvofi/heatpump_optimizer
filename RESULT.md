# ciproxy-d2-abl-null: D2 ablation `null` (stopped by orchestrator)

VERDICT: INCOMPLETE (stopped)

- head: ef950afdea4d1c50a7e363b10125bcf28af5304c (detached)
- probe ref fetched: probe/r12-d2-abl3 at 5b3849d4adf67e2b28244bf2f596b2a112cb62be
- command: `bash d2_late/run.sh abl python3 N 3 joint jointlate a15 a15rank` (run detached, one command, nothing beside it)
- python: 3.14.7; numpy: 2.5.5
- exit code: not recorded; the run was stopped by an orchestrator STOP before it finished, so no exit code exists
- output: d2_late/out/ as it stood at the stop (run.log, abl-joint.txt, nul-base.jsonl, nul-joint.jsonl, nul-jointlate.jsonl); the `jointlate` part is incomplete
- not done: the remaining ablation parts and the a15 / a15rank parts did not finish, so no PASS or FAIL can be stated for this run
