Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-gate-three-v2

Model: opus because a wrong pass or a wrong refusal in this gate reaches every merge of round 13.
Decision: whether the design may be handed to builders (`Design review: approve <sha>` or `revise`).

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). You wrote none of it. Follow dev/governance/roles/design-review.md at main, on DESIGN.md at 9b571ad7d2 (refs/heads/design/r13-gate-three-v2) with spike/. First review: 01a00d444173 on refs/heads/probe/pre-t-review-r13-gate-three. Judge the nine points and what changed; read the rest where the change reaches it. No pull request, no production code. Your result ref is exactly refs/heads/probe/pre-t-review-r13-gate-three-v2; RESULT.md at its root, first line INCOMPLETE until done, then the verdict line.
1. Run attack2.py, mutants.py and the self-tests on the patched copies yourself. Then five sequences of your own that are in neither list; at least one with two pushes to main in between, one with a record signed for the same tree at another base, one with a run started again by hand.
2. RESULT.md says that with a full record and a green record run #5013 would pass. Was #5013 healthy? If not, the gate has a hole; name it.
3. "14 jobs at most": what does a normal pull request cost at GitHub with the record, against today? Is it still worth building if the box host has only four cores?
4. What is text only (V1 to V8, owed.py, sessions.py, give-way): which of these can fail open?
5. Writer and reviewer rows: can a seat that writes both under two session names get through? What does the design say about it, honestly?
6. Order of landing: is there a day on which both ways are open or none is?
7. What can go without a replay passing?
8. The six questions for the owner: for each, a recommendation with its cost in one sentence, in words a person can answer who has not read the note. Subjects marked private stay at three words.
Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-gate-three-v2`