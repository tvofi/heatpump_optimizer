Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-nzone-bare-valves-4

Model: opus because a wrong limit here can freeze a room; on the critical path.
Decision: whether R13-NZONE-BARE-VALVES may be built.

Role: designer (dev/governance/roles/designer.md at origin/main): the re-cut after three reviews. Start from refs/heads/design/r13-nzone-bare-valves-3 0a9239dd91cdf1a2a66cbe59af80e93491d1c706; the review to answer: refs/heads/probe/pre-t-review-design-r13-nzone-bare-valves-3 RESULT.md, one blocking point. Push to refs/heads/design/r13-nzone-bare-valves-3, fast-forward.
The limits, as the lead rules them now (the owner may still move the two numbers, so keep each in one named place):
- An open-or-shut valve that is not proven is lowered only when it is +5 C or warmer outdoors, by the reading and by the coldest hour of the forecast for the next 24 hours.
- A position valve or floor actuator goes down to 25 % only when it is +2 C or warmer by the same two; below that it never stands under 75 %.
- At most half of the radiators shut until the valves are proven, as ruled before.
- A valve that is proven to open by itself when orders stop (B6) is free of both limits, position valves too (item rbv-own-fallback).
- Without an outdoor reading and forecast: as if it were cold.
Write for the re-cut: the table of the coldest room under these limits, with the review's inner wall and door shut, in steady weather and with the weather turning 3, 7 and 14 days after the crash; the yearly gain left per kind of valve; the two warnings in plain words with those figures; the seam with the room law (`openings` in room_alloc.py). Cut what the new rule makes needless: one rule for all houses, shorter than round 3.
- Null control: houses without bare valves the same to the last bit. The note (two pages), never production code.
- Result: RESULT.md (at most 25 lines) on refs/heads/probe/pre-t-design-r13-nzone-bare-valves-4, first line INCOMPLETE until `Design ready: <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Write each blocking point there the moment it stands.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-nzone-bare-valves`