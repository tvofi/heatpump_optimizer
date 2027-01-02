Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# check-r13-unshipped-51
Model: opus because only reading the changed code tells whether main holds the same behaviour in another form.
Decision: whether each of 51 old handoff branches is only history, or holds product work that the round 13 architect must plan.

Round 12's branches are being turned into tags: a branch `refs/heads/X` is found as `refs/tags/archive/X` (a second tip as `refs/tags/archive/X.<sha12>`). Nothing is lost by it. You read; you change nothing and open nothing.

The list is `UNSHIPPED.txt` on `probe/pre-t-r12-branch-lists` (`5d8b257614`): 51 `handoff/*` tips whose patch under `custom_components/` is not on main by patch-id and would still change main or conflict with it. It is a list of candidates, not of faults.

For each tip:
1. What does its own diff against its merge base with main do to the product, in one line.
2. Is that behaviour on main at `origin/main`? Search the symbols, the texts and the tests it adds. Name the commit or pull request that brought it, or the later round of the same topic that replaced it.
3. Verdict: `shipped` (where), `replaced` (by what), `refused` (where that is written), or `lost` (main lacks it and nothing says it was dropped).
4. For `lost`: is it still right and useful at main today? Show it: the test that the branch adds, run against main, or the lines read. Give the text of a carry (what is missing, the control, the evidence, the tag), one file each under `texts/`, with the live group on `refs/heads/handoff/audit-r13-roster` that should take it; `R13-INTAKE-R12-RESIDUE` if none fits. Look first whether that group or another already holds it.

Work by topic: rounds of one topic (`-r2`, `-p3`) belong together, and only the last one matters unless it dropped something. Controls: take three tips you call `shipped` and show that main fails their test when the shipped lines are taken out.

An item that concerns security or private data: give its id alone in `RESULT.md` under "for the owner", no description.

`RESULT.md` starts with the counts per verdict in one line, then the `lost` ones in plain words, then the table of all 51. State what you did not run.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `unshipped`