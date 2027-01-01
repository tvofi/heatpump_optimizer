Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-loops-end-6

Model: sonnet because each failing check names its lines and its own repair command.
Decision: pull request 5038 turns green and merges.

tvofi/heatpump_optimizer, full history with tags; dev/governance/roles/fixer.md at main. Head 62196b68ea9f35f3ca89038843bfca6455c3fc3f (branch fix/r13-loops-end, pull request 5038), reviewed `merge` in its own diff. GitHub's `governance / instrument-self-tests` (job 163963792445) is red on three things that this diff causes:
1. The throwaway-git check refuses raw clones at tools/audit/seat/hooks/liveness.py:533 and :781 and tools/audit/seat/merge_train.py:10040: `subprocess.run(["git", "clone", ...])`. Use the shared helper as the neighbouring sites do; no allow entry.
2. prepr.sh's self-test, 2 failed: "a tree with no raw repository build passes the raw-git check (null control)" and the line after it. See that 1 cures them.
3. `tools/ci/selftest_scope.py` static: the text of step `hooks-setup` changed since it was recorded: `python3 tools/ci/selftest_scope.py record --step hooks-setup` on Linux with strace. Read the recording: complete, not cut short. Any other step whose files you touch: the same.
Then: the self-tests of the touched files, all of the job's steps this diff selects, prepr.sh scoped. No other change; no test loosened. What `throwaway_git` prints at main and at the new head: 0 refused.
BODY.md: the pull request's current body with the new head, and under `## Red checks` `governance / instrument-self-tests` named and answered (would `prepr.sh` have shown it in seconds with its code steps on? say what you find, with the time).
Push to refs/heads/handoff-wip/r13-loops-end-6; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-loops-end-6, first line INCOMPLETE until done, then `Fix done: <head in 40>`. No pull request, no attribution lines.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-loops-end-6`