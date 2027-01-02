Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-design-r13-nzone-valve-houses

Model: opus because it holds the pump's heat back in houses behind a mixing valve.
Decision: whether R13-NZONE-VALVE-HOUSES may be built.

Role: design reviewer (dev/governance/roles/design-review.md at origin/main). The note: design.md on refs/heads/design/r13-nzone-valve-houses at 1597c59d6340c1b3d0609e72dbee5e6aa82e6364; the designer's account: refs/heads/probe/pre-t-design-r13-nzone-valve-houses RESULT.md. Prototypes on design/r13-nzone-valve-houses-wip never merge: read them, do not judge their style.
- The note says itself that its gate does not open: one weather of 45 is worse than today. Judge two things. Is what would be built now (readings, a shadow, the gate shut) worth building before that is gone, and does it change nothing for a home? And is the cause of the one worse weather (equal rooms, +4.8) found or only bounded: say what would find it. Its predecessor R13-NZONE-ROOM-LAW stands at handoff-wip/r13-nzone-room-law 74b85c5292a3.
- Main has moved since the note: read its predecessors as they stand now (names on `after` in dev/programme/rosters/wave-r13-groups.json on refs/heads/handoff/audit-r13-roster; their branches are refs/heads/handoff-wip/<group in small letters>*, the newest). Name what no longer fits; a shift of lines alone is no point.
- One source of truth: each fact the design publishes, limits or labels has one owner that the others read. Every kind of house in the combination matrix: better, unchanged, or off there with the reason.
- At most five new measurements of your own, chosen where the note is weakest. Keep it to what changes the verdict.
- Result: RESULT.md (at most 30 lines) on refs/heads/probe/pre-t-review-design-r13-nzone-valve-houses, first line INCOMPLETE until `Design review: approve <40-hex>` or `Design review: revise <40-hex>`; each point says what would cure it. A point that the builder can take without a new round is a note, not a revise.
- Normal effort: no helpers, nothing beyond this brief; independent long runs side by side in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-nzone-valve-houses`