Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-nzone-bare-valves

Model: opus because it will close radiators in rooms people live in, with limits that protect against frost.
Decision: whether R13-NZONE-BARE-VALVES is built as approved, ready for its final review.

Role: fixer (dev/governance/roles/fixer.md at origin/main), critical path, stacked prework. Base: refs/heads/handoff-wip/r13-nzone-room-law b868bcf9760e39277469836d94acd20fa51f7f03 (its review runs now: keep your commits apart so that its repairs merge under you). Push to refs/heads/handoff-wip/r13-nzone-bare-valves.
- Design approved: 3285ed1a4c65599915e46b0265ed339fcda7f661 on refs/heads/design/r13-nzone-bare-valves-3; the review and its notes: refs/heads/probe/pre-t-review-design-r13-nzone-bare-valves-4. Build that, with these limits, decided by the owner: "no more than 50% of the radiators may be closed until it is proven. Other valves may go down to 25%"; in very cold weather at most half of the rooms lowered at once; row B of the design review: an open-or-shut valve that is not proven to open by itself is lowered only from +5 C outdoors, a position valve goes under 75 % only from +2 C, both by the coldest hour of the next 7 days, and a shorter forecast counts as cold; a very clear warning and disclaimer before a person turns it on; room control needs 7 of 10 good days, and the person may turn it on earlier after a warning, which lifts no safety limit.
- The writes themselves belong to R13-NZONE-ACTUATION, which is not built: build the limits, the proof of a valve, the warnings and the judgement as pure functions with their place to be called; write to no valve. What you need from ACTUATION: name it in the result.
- Failing tests first: each limit has one that is red when the limit is taken out, at the boundary on both sides; Home Assistant stopping for 12 hours with valves lowered is one of them. Null control: no house without bare valves moves.
- Whole runs: on the test bench later; you run what your change reaches. BODY.md, TITLE.txt, RESULT.md (at most 25 lines, first line `Fix done: <40-hex>` or INCOMPLETE) on refs/heads/probe/pre-t-fix-r13-nzone-bare-valves.
- Normal effort: no helpers, nothing beyond this brief; independent long runs side by side in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-nzone-bare-valves`