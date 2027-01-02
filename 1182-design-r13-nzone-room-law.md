Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-nzone-room-law

Model: opus because one law for every room decides comfort and cost in every house with zones.
Decision: whether a fixer may build R13-NZONE-ROOM-LAW, the next link of the longest chain after the quick solve.

You are the designer (dev/governance/roles/designer.md at main) of the group R13-NZONE-ROOM-LAW in tvofi/heatpump_optimizer, at normal effort: no helpers, long runs in the background.
- Your brief: the group's entry in dev/audit/rounds/round13/PLAN/PLAN.json and GROUPS.md on refs/heads/plan/r13, its decision record in PLAN/ADRS.md (binds you: fill it in, never reverse it), and its roster entry with the carries (dev/programme/rosters/wave-r13-groups.json on refs/heads/handoff/audit-r13-roster).
- The approved per-room design it follows: refs/heads/design/r13-per-room-r5. The trial made for you: refs/heads/probe/pre-t-poc-r13-room-law (POC.md or RESULT.md; the newest). Read also, each has a finding that binds you: refs/heads/probe/pre-t-par-x2-rooms (the water model has no owner for an unvalved circuit's conductance: with the nameplate it is 2.8 to 12 times too large for radiators), refs/heads/design/r13-nzone-valve-houses (each plan also starts from the last plan's ceilings; the gain comes from reusing the whole last plan), refs/heads/design/r13-nzone-bare-valves (a house short of heat with one thick slab is worse than today), refs/heads/probe/pre-t-poc-r13-room-control, and the verdict on refs/heads/design-verdict/r13-quick-solve (measure quick against whole on your own kinds before you choose; until then whole).
- Ground: what is being built below you, at the newest heads: refs/heads/handoff-wip/ r13-emitter-known, r13-one-engine-end, r13-solve-record, r13-seam-speed (each with a -wip twin; the newer one), joined in r13-chain-trial.
- The note, at most two pages of text beside its tables: the owner of each fact; the shape of the change; what is removed; alternatives refused and why; the failing tests; the null control over every kind of house (a house without zone groups stays bit for bit the same); what a home sees on updating; the order of commits; what it needs from the groups beside it. Measure what it rests on with a prototype. No kind of heating system may be worse off (24 December).
- A question only the owner can answer: decide it by the standing rulings and write it under "Decided in the owner's place" in RESULT.md.
- Result: the note on refs/heads/design/r13-nzone-room-law (work in progress on its -wip twin), RESULT.md and STATE.md on refs/heads/probe/pre-t-design-r13-nzone-room-law, first line INCOMPLETE until `Design done: <40-hex>`. Push work in progress at every finished step; PROGRESS.log and heartbeat on your comms ref as the seat kit says. No pull request, no comment on GitHub, no push to plan or roster, no attribution line, no machine path, no opinion on anything but code and measurements.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-nzone-room-law`