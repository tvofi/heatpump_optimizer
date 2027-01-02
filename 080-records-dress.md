Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# records-dress

Model: sonnet because the reviewer wrote out every repair and the script says itself whether it passed.
Decision: the closing records can be finished in minutes, not half an hour, once pull request 5034 merges.

tvofi/heatpump_optimizer, full history. finish.sh, NOTES-v12.md and objective-logs/ are at refs/heads/probe/pre-t-records-repair-2; the review with the repairs is refs/heads/probe/pre-t-review-records-v12-2. The records branch handoff-wip/r12-m4-ready is at db46806189b7c9aee82072e62ba317e05d62affb (the review's text notes H1, H2, R1, C1 to C4 are in it already; do not push to it).
1. finish.sh: S1, S2, S3 as the review writes them. NOTES-v12.md: T1. The notes' part mark for the disinfection hold is not needed: the measured answer is that no hold comes.
2. Dress rehearsal on a practice remote in a folder: main = 3e0d92eee2d3e2d8665155770758ea32dad70f1a plus a merge commit "Merge pull request #5034 from tvofi/fix/r12-last-repairs" of 6d1eb7ec38f99b513436f13b63d0e92009309a95. Set REHEARSED to the TREE id of that merge (its content is what counts; the real merge commit will have another id). Run ALL=1 finish.sh records --late 5031:4f332347cfb971b818a61a9c5ac0eb1744405e26 --batch 5033:3e0d92eee2d3e2d8665155770758ea32dad70f1a --last 5034:<practice merge> --records 5035, without --push. Then put its regret, operation and generality logs in objective-logs/ and run it once more without ALL, to show the short path and its minutes.
3. Then finish.sh tag on the practice remote after a practice merge of the records, with --parts speed,readme,notice: the notes without a mark left, printed in full in RESULT.md, and what the stamp's dry run still asks for.
4. If 5034's head moves, a message on your comms ref says so; repeat step 2 then.
RESULT.md on refs/heads/probe/pre-t-records-dress, first line INCOMPLETE until done, with finish.sh, NOTES-v12.md and objective-logs/ beside it; each check's rc. Nothing else is pushed; no pull request, no comment, no tag.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `records-dress`