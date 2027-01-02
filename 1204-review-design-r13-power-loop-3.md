Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-design-r13-power-loop-3

Model: opus because it judges the level a running pump is told to hold.
Decision: whether the fixer of R13-SEAM-POWER-LOOP may start once its predecessors are merged.

Role: design reviewer (dev/governance/roles/design-review.md at origin/main), not a seat that read it before.
- Read refs/heads/design/r13-power-loop f118441ebad459581172ae2176ff6c3877ecd286: the delta since 828b056ad5 (the note's first list, *Changed since 05ec43724dbe*), with the spike on refs/heads/design/r13-power-loop-wip c15f954e13, RESULT.md on refs/heads/probe/pre-t-design-r13-power-loop-3 and the earlier reviews on refs/heads/probe/pre-t-review-design-r13-power-loop and refs/heads/probe/pre-t-par-e-power-loop. Settled parts are not read again.
- The blocking point was a plan on a held level that tells the running pump to speed up. Attack the three rules with the spike and houses of your own, above all those the designer did not run with a slow solve: a second heat source, one tank for both, two zones, a mixing valve, zone groups; an on/off pump; a frequency pump whose level is read late or not at all; solves of 60, 180 and 400 s; a hot-water charge, an off step and a fuse limit inside the solve.
- Compressor starts rise (12 to 16, 12 to 21, 20 to 25 a day in its closed loops). Why, in which houses, against main and against a solve that takes no time? Say whether this may ship as it is, by the rule that no kind of heating system may be worse off; if not, whether the cure is a line for the builder or another shape.
- At 400 s the rules gain nothing over round 2: does a simpler rule with one case fewer do as well? Name it only if you ran it.
- Null control: no lead time gives the former plans to the bit, in kinds of house the designer did not run.
- The seam with R13-CAPS-AND-FLOORS (design approved at a2e3bc40d3fd): a held level is read as the lowest level there, and its review's notes stand on refs/heads/probe/pre-t-review-design-r13-caps-and-floors-3. One owner for each rule?
- Result: RESULT.md on refs/heads/probe/pre-t-review-design-r13-power-loop-3, first line INCOMPLETE until `Design review: approve <40-hex>` or `Design review: revise <40-hex>` with the full head you read, at most 40 lines, each note with a Carry. A point that is a sentence or a line of code and changes no shape is a note for the builder, not a revise; a revise is for what would reach a home or cannot be built as written.
- Normal effort: no helpers, nothing speculative beyond this brief; long runs in the background and one wait for all of them. Push INCOMPLETE within ten minutes and work in progress at every finished step, with a STATE.md (done, next, ruled out) on your result ref. PROGRESS.log and heartbeat on your comms ref as the seat kit says. Server folders named in the refs you read are on a machine you cannot reach: take what you need from the refs or make it again.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path, no opinion on anything but code, tests and measurements. A question only the owner can answer: decide it by the standing rulings and write it under "Decided in the owner's place".


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-design-r13-power-loop-3`