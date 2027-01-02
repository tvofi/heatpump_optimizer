Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-gate-1b-design
Model: opus because a wrong pass or a wrong refusal in this gate reaches every merge of the round.
Decision: whether step 1b of R13-GATE-writer-reviewer may be handed to a builder.

You wrote none of it. Follow `dev/governance/roles/design-review.md` at main on DESIGN.md at `e9ebd5e29cb86f346ad2287b4f2987fbf4f24f22` (`refs/heads/design/r13-gate-1b`); the designer's result is `refs/heads/probe/pre-t-design-r13-gate-1b` (`8d474c3d62`). The approved whole is `refs/heads/design/r13-gate-three-v3`; its review is `refs/heads/probe/pre-t-review-r13-gate-three-v3`. No production code, no pull request.

Work under the assumption that commits may show the seat's 12-character hash in the git name; the owner has not answered that yet.
1. Run the spike and its 22 cases; add at least four sequences of your own (a stacked cherry-pick by a dispatcher, a repair by the reviewer, a bot commit, a merge of main).
2. Can a session read its own hash wrongly, share it with another, or take another's? What does a seat see that has none, and what must it do then?
3. The note says it reports only at first and names when that ends. Is the end measurable, and who ends it?
4. A session that starts the fixer and the reviewer as two helpers gives both one hash, so an honest independent review reads as "same". The Mac's local seats work that way. Name the smallest honest repair, or say why the report is right.
5. Which merge path does not ask? Search the tree.
6. What can go? The group is judged on whether it prevents a merge whose writer reviewed itself, not on its size.

`RESULT.md` on `refs/heads/probe/pre-t-review-r13-gate-1b-design`, first line INCOMPLETE until done, then `Design review: approve <40-hex>` or `Design review: revise <40-hex>`; then the blocking points, the notes with their `Carry:` markers, and the commands. State what you did not run. Push nothing else, open no pull request, write no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `gate-1b-design`