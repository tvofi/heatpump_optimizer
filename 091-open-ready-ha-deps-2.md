Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# open-ready-ha-deps-2

Model: sonnet because the change is reviewed and approved; one number changes by the owner's word and its tests say whether it took.
Decision: the second Home Assistant pull request can open as soon as the first has merged.

tvofi/heatpump_optimizer, full history. Read CLAUDE.md, dev/governance/roles/fixer.md and .github/PULL_REQUEST_TEMPLATE.md at main. The reviewed head: fb51262cbed2f7413317d38fb6cb98457ffbe910 (refs/heads/handoff-wip/r13-ha-deps-pr2); its verdict: refs/heads/probe/pre-t-review-r13-ha-deps-4.
1. tvofi, 2026-12-31, asked how long an automatic Home Assistant update waits after a release, 6 hours or 24: 24. Change TRIPLE_ORIGIN_HOURS to 24 in tools/ci/ha_typing_bump.py, its self-test rows on both sides of the limit, and every text that states 6 (git grep: decision 0011, the workflow's comments). If the fallback of 24 hours then does the same as the first limit, remove what has become a second way to say one thing, only if that is a deletion; else leave it and say so.
2. Decision 0011 names the repository variable that switches automatic merging, in one line, if it does not yet.
3. Join with refs/heads/handoff-wip/r13-ha-deps-pr1-open if it exists, else with refs/heads/handoff-wip/r13-ha-deps-pr1 and origin/main, with the repository's merge drivers. Read the merged files back for both sides.
4. The tool's self-test, tests/entities.py, policy_lint with --budgets, structure.py, closure check, prepr.sh scoped.
5. BODY.md by the template (its base is the first change; ## Head with your sha; the exact steps of the trial run and what its output must show) and TITLE.txt. No attribution lines, no session link, no opinion.
6. The list of what differs from the reviewed head beyond main's and the first change's files: the reviewer gets only that.
Push the head to refs/heads/handoff-wip/r13-ha-deps-pr2-open; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-open-ready-ha-deps-2, first line INCOMPLETE until done, then `Ready: <head in 40>`. No pull request; the repository variable stays untouched.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `open-ready-ha-deps-2`