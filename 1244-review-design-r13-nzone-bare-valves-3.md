Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-design-r13-nzone-bare-valves-3

Model: opus because a wrong limit here can freeze a room; on the critical path.
Decision: whether R13-NZONE-BARE-VALVES may be built.

Role: design reviewer (dev/governance/roles/design-review.md at origin/main). Design: refs/heads/design/r13-nzone-bare-valves-3 0a9239dd91cdf1a2a66cbe59af80e93491d1c706; its account: refs/heads/probe/pre-t-design-r13-nzone-bare-valves-3 RESULT.md; the earlier review: refs/heads/probe/pre-t-review-design-r13-nzone-bare-valves. The group's brief and carries: roster ref refs/heads/handoff/audit-r13-roster, dev/programme/rosters/wave-r13-groups.json.
The owner's ruling it must carry: a bare valve may be used with a clear warning; no more than 50 % of the radiators shut until it is proven; other valves down to 25 %; stricter limits in very cold weather are allowed.
- First and above all: the single failure. Home Assistant stops, the pump stays on its last order, a room has been lowered. Check the design's figures with a model run of your own (doors open and shut, -25, -15, -5, 0, 5 C outdoors; open-or-shut valve, linear and equal percentage valve at 25 %). State the smallest rule by which no room falls under 5 C in any of them, what of the yearly gain is left under it, and whether the design's own limit (-5 C) meets it.
- Is there a simpler way to end that failure than an outdoor limit: a hold that the valve itself drops, a last order that is always open, a release before a planned restart? Say what common valves and Home Assistant integrations really offer, and do not invent.
- Points 6 and 8 of its account: where the lower limit gains nothing or costs, should it apply at all? One rule for all houses is better than a table of cases.
- Null control: houses without bare valves the same to the last bit.
- One verdict line, then the blocking points, each with how it was measured.
- Result: RESULT.md (at most 25 lines) on refs/heads/probe/pre-t-review-design-r13-nzone-bare-valves-3, first line INCOMPLETE until `Design review: approve <40-hex>` or `Design review: revise <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Write each blocking point there the moment it stands.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to the branch under review, plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-nzone-bare-valves`