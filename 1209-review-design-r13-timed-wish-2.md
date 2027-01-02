Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-design-r13-timed-wish-2

Model: opus because four later features take this record as it is and it decides when heat comes back.
Decision: whether the fixer of R13-TIMED-WISH may start, and whether the notes of THERMOSTAT, PAUSE and HOT-WATER-WISH may be brought up to it.

Role: design reviewer (dev/governance/roles/design-review.md at origin/main), not a seat that read it before.
- Read refs/heads/design/r13-timed-wish 1bbc86ef015c27355adc8f8f985f67884c9c477e (design.md, replaces.md, spike/), with refs/heads/probe/pre-t-design-r13-timed-wish-2 and the earlier review on refs/heads/probe/pre-t-review-design-r13-timed-wish. Settled parts are not read again. The plan's decision: ADR-R13-003 in dev/audit/rounds/round13/PLAN/ADRS.md on plan/r13; the group's findings and carries: refs/heads/handoff/audit-r13-roster, dev/programme/rosters/wave-r13-groups.json.
- Attack with the prototype and your own houses: (1) one row per kind: are pause, a room's wish and hot water by a time really one row and a small reader each, or does something spread? (2) two people press the same kind at once, and two kinds that contradict each other: run it, the designer only reasoned; (3) a plan that was let go must not survive a reload: is the note's rule enough to build? (4) a price outage now gives pump mode and flow back at 120 minutes: which houses does that leave without heat, on a fixed price, with the power switch off, in frost? (5) a pause against Off by hand, over a restart, in a house without a room sensor; (6) update from v12.0.0 with holds stored, back to it, forward again.
- features_plan and features.py were not run to the end on the prototype: run what the change reaches. Nothing may change for a house where nobody pressed anything, in kinds of house the designer did not run.
- Structure: budgets over by 17, 18 and 1, and coord_footprint 2070 to 2094. Is the payment the note names real, or must the shape change?
- Result: RESULT.md on refs/heads/probe/pre-t-review-design-r13-timed-wish-2, first line INCOMPLETE until `Design review: approve <40-hex>` or `Design review: revise <40-hex>` with the full head you read, at most 40 lines, each note with a Carry. A point that is a sentence or a line of code and changes no shape is a note for the builder, not a revise; a revise is for what would reach a home or cannot be built as written.
- Normal effort: no helpers, nothing speculative beyond this brief; long runs in the background and one wait for all of them. Push INCOMPLETE within ten minutes and work in progress at every finished step, with a STATE.md (done, next, ruled out) on your result ref. PROGRESS.log and heartbeat on your comms ref as the seat kit says. Server folders named in the refs you read are on a machine you cannot reach: take what you need from the refs or make it again.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path, no opinion on anything but code, tests and measurements. A question only the owner can answer: decide it by the standing rulings and write it under "Decided in the owner's place".


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-design-r13-timed-wish-2`