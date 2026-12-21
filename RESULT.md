# CI proxy replay: PR #4333 at 5bd8d397

VERDICT: PASS

head=5bd8d397842d095bf22fdb4a57b89703af808f35
target=HEAD
main=2b3ffd1e53519ba8ccba6e10b25552231516589b
merged-tree=b0d588e22cab330a31c9130349cc2f278aa9c621
run.sh rc=0 MODE: SCOPED -- 42 script(s) run, 2 scoped out.
selftests rc=0 84 of 84 selected steps rc=0 (first replay: 79 pass; the five waiters prepr, open-pr, pr-args, beatd, update-pr were re-run after the driver ran scope before launch, all rc=0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
class_ratchet rc=0 ok N-stale-step-actuation: seams=30 at its recorded 30
owed-reds rc=0

Notes:
- stress.py passed inside run.sh (616 s), so no stand-alone re-run was needed.
- run.sh's summary reports 44 passed and 1 scoped out, against its MODE line of 42 run and 2 scoped out; the counts disagree and the log is the source.
- run.sh's log contains FAIL lines that are fixture output (a3:roster, a3:orjson, a3:finite); rc decides.
- No nonzero rc, so no log tails are attached.
- Only the merge of origin/main into the PR head was tested; the PR branch itself was not changed or pushed.

METER started=2026-12-21T01:50:36Z finished=2026-12-21T03:12:36Z wall_s=4920 logs_bytes=4134536
