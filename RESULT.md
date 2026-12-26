VERDICT: PASS

Job: ciproxy-deeplink-all-head0-r3 (probe ref 91734a95b6e8ea2793c83ff56759ca22881dfad8, README read)
head=d678adf52766be84630b83d237a4728b8d0cb50c
Command run: bash $P/dl_all.sh "$PWD" d678adf52766be84630b83d237a4728b8d0cb50c out-head0 0 (detached, 31 runs, four at a time)

Steps:
- setup: full history fetched, probe ref checked, README read: ok
- clean card (unmutated): rc 0, 2368 checks, not SETUP-REFUSED
- r10_deeplink_mutants self-test: 615 checks, 0 failed
- plants: 31 expected green 10
- workers 0-3: rc 0
- recorded 31

Kill records: 31 distinct lines in the four shards kills0.jsonl to kills3.jsonl (8, 8, 8, 7). kills.jsonl is a merged copy of those shards and is not counted again.

Not verified here: the driver's own exit code was not written to the console log. The log ends with "recorded 31", the last step of the run, so the run reached its end. This box judges nothing; the kill records are published as they are.

VERDICT: PASS
