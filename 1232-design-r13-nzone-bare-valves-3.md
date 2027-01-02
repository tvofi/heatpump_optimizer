Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-nzone-bare-valves-3

Model: opus because the rules decide whether a room can freeze after a crash.
Decision: whether the design of R13-NZONE-BARE-VALVES stands with the owner's limits of 2 January.

Role: designer (dev/governance/roles/designer.md at origin/main). Only the change below; the rest of the note stands.
- Start at design/r13-nzone-bare-valves fe6d9c1fa2f0 (dev/audit/rounds/round13/DESIGN/r13-nzone-bare-valves/design.md and its spike/). The first review is probe/pre-t-review-design-r13-nzone-bare-valves 8020af479a6e.
- The owner's ruling, 2 January 2027, on "an open/shut valve stays open until a monthly test proves that it opens by itself; other valves never go below 75 %": "No, instead you may implement with the clear warning, and that no more than 50% of the radiators may be closed until it is proven. Other valves may go down to 25%." And on limiting how many rooms may be lowered at once: "Cold rooms: yes, 50% in very cold weather".
- So: (a) an open-or-shut valve may be shut before it is proven, after the person has accepted the clear warning; never more than half of the house's radiators shut until they are proven; (b) a valve that takes a position may go down to 25 %; (c) in very cold weather at most half of the rooms are lowered at once. Settle and measure: what "very cold" is (a limit from the house's own figures if one rule does it, else a fixed one with its reason); how half is counted in a house with an odd number, with two radiators in a room, with one room, with slab loops, with proven and unproven valves side by side; which rooms are opened first when the limit is met; what the monthly proof still buys.
- Run again at the new limits, in the spike: the failure table (Home Assistant crashes, battery dies, pump left on its last order, at -25 C and at -5 C), the flow sum (B4), the gain in money and comfort against the 75 % note, and the kinds of valve curve: at 25 % an equal percentage valve named linear gives almost nothing. Say in plain figures how cold the coldest room gets in each failure, alone and with half the rooms lowered.
- The warning text (section "In short" and the setup texts) says exactly those figures in plain words, and never promises what the limits do not hold.
- Where the ruling makes a room fall below 5 C in a single failure, do not soften the ruling: put it first in RESULT.md as one line "for the owner" with the figure and the smallest limit that would prevent it.
- Generality (decision of 24 December): null control, a home without bare valves plans the same to the byte; a house that is worse than today is named with its figure.
- Result: the changed note on refs/heads/design/r13-nzone-bare-valves-3, and RESULT.md on refs/heads/probe/pre-t-design-r13-nzone-bare-valves-3, first line INCOMPLETE until `Design ready: <40-hex>`; at most 30 lines. Commits: hpo-fixer, mail 70032254+tvofi@users.noreply.github.com.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-nzone-bare-valves`