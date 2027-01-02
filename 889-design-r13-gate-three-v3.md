Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-gate-three-v3

Model: opus because a wrong pass or a wrong refusal in this gate reaches every merge of round 13.
Decision: the third and last version of the design for R13-GATE-writer-reviewer, R13-GATE-one-door and R13-GATE-test-box.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation, nothing merges before v12.0.0. Follow dev/governance/roles/designer.md at main. Never production code, no pull request.
Start from 9b571ad7d2 on refs/heads/design/r13-gate-three-v2 and its review f8c5af01d3 on refs/heads/probe/pre-t-review-r13-gate-three-v2 (RESULT.md, harness/). Your result ref is exactly refs/heads/design/r13-gate-three-v3; RESULT.md first line INCOMPLETE until done.
Decided by the dispatcher:
- Cut the note so that each group can be approved and built alone, in this order: (1) writer-reviewer, which needs no box and no record; (2) the smallest trial; (3) one timed full set; (4) one-door with test-box, only if the timing earns it.
- For group 1 answer the question that decides it: from its merge until the last one, which of the merges without a valid verdict in the list of the replays would it have refused by itself? Close the old way for that group at once: every merge asks for the rows, whichever way its tests ran.
- State what stands in until (4), in one paragraph: only GitHub's own `gate` lets a merge through; a stand-in run may inform, never replace. Say what that costs on the days of the replays, from the runs' real times.
- Repair points 1 to 5 of the review in the part for (4): base branch in the record; an empty list counts only where today's scoping agrees; numbered records, never replaced; the corrected cost; who repairs after a red record.
- Point 6: the limit in one sentence, the session taken from the dispatcher's list, a missing parent refuses.
- What the review's question 7 lists goes.
- S2a, S4b, S5 become self-test cases; all earlier ones stay.
The part for groups 1 and 2: one page and a half. The part for (4): one page. Then appendices.
Keys, tokens, admin rights, hosts: "question for the owner" and three words.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-gate-three-v3`