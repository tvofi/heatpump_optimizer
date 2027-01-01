Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# open-ready-ha-deps-1

Model: sonnet because the change is reviewed and approved; this joins it with main and writes its body, both checked by tools.
Decision: the pull request opens at your head.

tvofi/heatpump_optimizer, full history, every head and tag. v12.0.0 is tagged at d04c3bef186f3f4df0bc8d4eead12773a32b869c and round 13 is open. Read CLAUDE.md, dev/governance/roles/fixer.md and .github/PULL_REQUEST_TEMPLATE.md at main.
The reviewed head: b1b9164b92287970e9893061f45876520b3d63c3 (the first pull request of the Home Assistant dependency change, the tests side). Its verdict: refs/heads/probe/pre-t-review-r13-ha-deps-4 and -3, RESULT.md.
1. Merge origin/main into it once, with the repository's merge drivers installed (python3 tests/env_drift.py --install-merge-driver). Read the merged files back for both sides' clauses. Change nothing else; where main has made a part of the change wrong or superfluous, stop and say so.
2. The scripts the diff can reach (scoped gate), policy_lint with --budgets, structure.py, brief_lint, and prepr.sh scoped: what is red at main too is named as such.
3. BODY.md by the template: what it does in plain words, ## Head with your sha, evidence with commands, ## Red checks empty but ready, each note of the verdict with a Carry line. The second pull request (refs/heads/handoff-wip/r13-ha-deps-pr2) stands on this one: name it as following. Title in TITLE.txt, a conventional prefix, no version number. No attribution lines, no session link, no opinion.
4. The list of what differs from the reviewed head beyond main's own files (git range-diff or the branch's own diff before and after): the reviewer gets only that.
Push the head to refs/heads/handoff-wip/r13-ha-deps-pr1-open. RESULT.md, BODY.md and TITLE.txt on refs/heads/probe/pre-t-open-ready-ha-deps-1, first line INCOMPLETE until done, then `Ready: <head in 40>`. No pull request, no comment.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `open-ready-ha-deps-1`