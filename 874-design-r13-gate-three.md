Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-gate-three

Model: opus because a wrong refusal in this gate stops every merge.
Decision: the one design the groups R13-GATE-one-door, R13-GATE-test-box and R13-GATE-writer-reviewer are built from.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation: nothing here merges before v12.0.0 is tagged. No pull request; push to your own result ref only. Publish a checkpoint after each part; the first line of RESULT.md is INCOMPLETE until you are done. Follow dev/governance/roles/designer.md at main; the note goes on refs/heads/design/r13-gate-three. Never production code.

The three share one record and one gate.
1. One door. GitHub's required `gate` (tools/ci/gate.py, taken from the base) accepts a valid stand-in record for a check that is waiting, was cancelled for lack of runners or hit GitHub's time limit, never for one that ended red. No record, an incomplete one or an API error is red. It replaces tools/audit/seat/agy_cloud_admin_merge.py with its page, parse_ci_receipt in head_ready.py, and the stand-in lane in merge_train.py. A test script that ends without its end mark counts as crashed, its own result, and can never be waived by name (tests/run.sh now guesses that from a missing summary line).
2. Test box. A service computes the scripts owed from the base commit (what `gate` owes, less what is green at this head; if it cannot, everything), runs them, writes logs and signs. Record: pull request, full head, base, tested merge tree, machine, versions; per script the command, return code, start, seconds, end mark, counts, log and its hash. Anything missing makes it invalid. A record from a cloud seat is not valid by itself: the service draws one owed script after the record is fixed, runs it, compares, and signs only then. A production change always owes stress.py, features_plan.py and features_model.py. After a move of the head a record carries only if the pull request's own diff is unchanged and no new file on main reaches the scripts it covers.
3. Writer is not reviewer. The push tool records which session pushed each commit, the dispatcher which session reviews which head; unknown writer is a refusal, at dispatch and again in `gate`. A main merge with an unchanged own diff still carries.
Not replaceable by a record: recorded solver values, HACS and Home Assistant validation, pr-contract, budget-raise-gate, policy-docs, codeql.

The note must answer: how a waiting run gives way to a gate-only run (`gate` waits for other runs at the same head, and cancelling a run cancels its `gate`); one small runner for the gate when GitHub is full; the record's exact format; the order in which the three land; what is deleted.
Replays, to be named one by one with the expected answer: must be refused #5013, #5022, #5024, #5026, #4994 (records) and #4967, #4962, #4958, #5017, #5019, #5016, #5021 (writer as reviewer); must pass #4975's evidence in the new format, a pull request with GitHub's checks only, #5023, #5026 and #5027 for the reviewer rule. The evidence is on the refs probe/ci-*, ciproxy/* and verdict/*. Each part first runs beside the old way over the last 20 healthy merges.
Describe the design. Where a question touches keys, tokens, admin rights or ways round the present gate, write only "question for the owner" and its topic in three words; no detail on any ref.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-gate-three`