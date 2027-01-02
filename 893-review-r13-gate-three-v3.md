Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-gate-three-v3

Model: opus because a wrong pass or a wrong refusal in this gate reaches every merge of round 13.
Decision: which of the four steps may be handed to builders. Give one verdict line per step: `Design review: approve <sha> step N` or `revise step N`. This is the third version: a step that is not approved is cut again by the dispatcher, the others go on.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). You wrote none of it. Follow dev/governance/roles/design-review.md at main, on DESIGN.md at 1e94f8dacc (refs/heads/design/r13-gate-three-v3). Earlier review: f8c5af01d3 on refs/heads/probe/pre-t-review-r13-gate-three-v2. Judge its six points and what is new. No production code, no pull request. Your result ref is exactly refs/heads/probe/pre-t-review-r13-gate-three-v3; RESULT.md at its root, first line INCOMPLETE until done.
1. Run the models and spikes; add three sequences of your own to sessions_model.py and record_model.py.
2. Step 1 in daily work: a fixer that hands over in the middle; a dispatcher that stacks finished patches of other seats by cherry-pick (new commit ids, no own work); a join of two reviewed heads with a hand-made conflict; the bots that push; a seat of another vendor whose session the dispatcher cannot see. Which of these healthy cases would be refused, how often did they happen on 29 and 30 December, and what must a seat do then?
3. The dispatcher's list: can a dispatcher learn the session of a cloud seat at all today? If not, name the smallest honest replacement.
4. Which merge call is left that does not ask? Search the tree for every way to merge, the owner's own included.
5. Who can edit ledger/sessions, and what does a wrong or lost row cost?
6. The claim "7 of 7": check it for two of the seven from origin alone; say what is assumed.
7. What can go?
Then the questions for the owner in plain words: one sentence each, the recommendation, what it costs him. Subjects that touch keys or access stay at their short name.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-gate-three-v3`