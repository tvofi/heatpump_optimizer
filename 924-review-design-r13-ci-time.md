Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-design-r13-ci-time

Model: opus because it judges a redesign of the tests that every merge rests on.
Decision: `Design review: approve <sha>` or `Design review: revise <sha>` for the owner's CI group of round 13.

You are an independent design reviewer (dev/governance/roles/design-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history, base dfbf802919. The design: e106dec9ee973d45130f1377c1eb36107a27108c on refs/heads/probe/pre-t-design-r13-ci-time, with its harness/.
The owner's order: "It should aim for safely reducing the median CI time by 30-50%, by for example scopeing both which scripts run and which parts of scripts run, sharding, ideally dynamic sharding, eliminating waiting time, among other improvements. Both github, cloud and standin ci in scope." Dynamic sharding means: CI rebalances itself by moving blocks between shards as test scripts grow.
1. Safety first: for each part, can a check be lost without a red? Try it: a new check in no block, a block whose inputs are measured too small, a statement linked to the wrong lane, a table of seconds that is old or missing, a lane that never starts, one that ends early with rc 0. Run the slicing trial on a third script yourself and compare every check line with the whole run.
2. The figures: run its analysis again on the kept data, and on ten runs of your own choice. Is the replay's 31 % and 45 % what a head would really see, with setup and queue?
3. Does the rebalancing work by itself, without a person re-recording numbers; what happens in the first run after a script grew by ten minutes, or a new script came?
4. Simplicity: which part gives least for its lines? Could a simpler cut reach 30 %? Name what you would drop.
5. The order of the parts, what each touches, and which of round 13's other groups (the gate, one closing date, loops) it collides with.
RESULT.md on refs/heads/probe/pre-t-review-design-r13-ci-time, first line INCOMPLETE until done, then the verdict line. Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-design-r13-ci-time`