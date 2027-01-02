Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-seam-readings-final

Model: opus because a wrong row hides a real sensor.
Decision: whether R13-SEAM-READINGS merges; it can merge as soon as you approve and its join is green.

Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main), not a seat that read this group before.
- Head b53e86ae5ad57612961dc87b9ffd633e2525202d on refs/heads/handoff-wip/r13-seam-readings. Builder: RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-seam-readings. Group entry with findings and carries: refs/heads/handoff/audit-r13-roster, dev/programme/rosters/wave-r13-groups.json; design and verdict on the group's design and design-verdict refs where it has them.
- Earlier readings (git ls-remote origin 'refs/heads/probe/*seam-readings*'): each finding repaired or named; what they proved is not done again unless the code under it moved.
- Base: handoff-wip/r13-replay-home-wip, which merges first; judge the delta over it. Two reds belong to the base (doc_claims, three unpinned sites in replay_doc.py): confirm, do not count them.
- Every row of the sensor table both ways: a wrong or dead value is refused, and a real sensor in an unusual but true state (a slow reporter, a value that stays the same for a day, a cold cellar, a summer house, a unit in Fahrenheit or kWh) is still read. Ages over a restart. The valve target's six hours and the panels' 150 kW: who has a real house beyond them?
- The roster's late point (one owner of a zone's thermometer for the learners) is not built: is that named and carried? It meets handoff-wip/r13-zone-thermometers, which merges before: read both for one owner.
- The finders' harnesses at both ends; a mutant of your own per changed rule; a null control in kinds of house the builder did not run (zones, valves, groups, slab, combi and two tanks, cooling, no hot water): commands and stored data to the byte where nothing should move.
- Body against the change; every note ends with a Carry to a live group or `dismissed: <reason>`.
- Result: RESULT.md on refs/heads/probe/pre-t-review-r13-seam-readings-final, first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request-changes <40-hex>`, at most 45 lines; blocking findings first, each with the house, the figures at both ends and the lines. One more line: does this change what a home has or does (new or removed behaviour), or is it a repair only?
- Normal effort: no helpers, nothing speculative beyond this brief; long runs in the background and one wait for all of them. Push INCOMPLETE within ten minutes and work in progress at every finished step, with a STATE.md (done, next, ruled out) on your result ref. PROGRESS.log and heartbeat on your comms ref as the seat kit says. The builder's whole gate ran green: do not repeat it. Server folders named in the refs you read are on a machine you cannot reach.
- No pull request, no comment on GitHub, no push to the branch, plan/r13 or the roster, no attribution line, no machine path, no opinion on anything but code, tests and measurements. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply, never in a pushed file. A question only the owner can answer: decide it by the standing rulings and write it under "Decided in the owner's place".


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-seam-readings-final`