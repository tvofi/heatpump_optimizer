Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-gate-1b-2
Model: opus because it repairs a reviewed design whose answers decide what may merge.
Decision: whether step 1b of R13-GATE-writer-reviewer goes to its fixer.

You are the designer (`dev/governance/roles/designer.md`), second round. Start from the first note, `e9ebd5e29cb86f346ad2287b4f2987fbf4f24f22`, and its review, `RESULT.md` on `refs/heads/probe/pre-t-review-r13-gate-1b-design` (its harness lies beside it). Read both whole.

Answer each of the six blocking points and the notes a to g in the note itself. Settled for you by the orchestrator, under mandate 7995383668:
- Commits may show the seat's 12-character hash in the git name. It is a hash of a random session id; it names no person, and the page that explains it says so.
- Take the review's cut: while it only reports, no lines in `gate.py`, `merge_train.py` or `merge_pr.sh`; those three come with the second pull request, shown on stored cases.
- Take the review's text for the end of the reporting time (question 3) and its answer `helper` (question 4). Whether a review by a helper of the writer's session counts is the owner's, before the second pull request: list it as open, do not decide it.
- The base name for a local seat is not settled between `tvofi` and `hpo-fixer`: the design must work with either, `update_pr.sh` included, and test both.

Keep it small: a line or a row for each point where that is enough, no new mechanism. Run the 22 cases again plus the review's 15 sequences, and give the answers. Name what you did not run.

Push the note to `refs/heads/handoff-wip/r13-gate-1b-design-2` on top of the first one. `RESULT.md` on `refs/heads/probe/pre-t-design-r13-gate-1b-2`: first line INCOMPLETE until done, then `Design done: <40-hex>`; then a table with each point and where the note answers it. No production code, no pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `gate-1b-2`