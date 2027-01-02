Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-saving-house

Model: opus because the monthly saving is the figure a household judges the program by.
Decision: whether a new group, R13-SAVING-HOUSE, may be built for v12.1 or v12.2.

You are the designer (dev/governance/roles/designer.md at main) of a new group, R13-SAVING-HOUSE, in tvofi/heatpump_optimizer. No roster entry exists yet; this brief is it. The rule of 24 December binds: no kind of heating system may be worse off.
- The fault, in v12.0.0 and on main: the month's saving compares the bill with a house run as a plain thermostat, and that house is set back to the target temperature at every new plan (optimizer.py, about line 5876). Measured: a July house with open windows is shown 78 SEK a month too much beside a bill of 52; a winter house with the default schedule 270 to 460 SEK a month too little (the morning's heating-up after a cooler night is never booked); a thermostat house in a sunny spring is credited 35 of 134 SEK in ten days for nothing. Evidence: refs/heads/probe/pre-t-review-r13-honest-saving 7478b7642d (H2.md, RESULT.md) and refs/heads/probe/pre-t-par-c-honest-saving (RESULT.md).
- What is wanted: the thermostat's house is carried on from cycle to cycle with its own room and tank temperature, as a real house would be, and restarted only when there is a stated reason (first start, a long gap, a changed house). Say what it is stored in, who owns it, what happens over a restart, a gap in the data, a changed setting, away, a pause and a boost, in one zone, in zones, with every kind of tank.
- It follows R13-HONEST-SAVING (refs/heads/handoff-wip/r13-honest-saving and -wip), which owns the parts table of the saving, and R13-SEAM-OBJECTIVE (refs/heads/design/r13-seam-objective); ledger.REFERENCE_BASIS moves with the meaning of the figure. What a home sees on the day it updates: a month half in one way and half in the other must not be added up in silence.
- Proof in the design: a plain thermostat run against itself saves nothing (within a stated small figure) over a winter, a spring and a summer month, on every kind of house; the three cases above come right; a house that truly saves is credited the same as by an independent simulation.
- Note on refs/heads/design/r13-saving-house (work in progress on its -wip twin), at most two pages beside its tables: owner of each fact, shape, what is removed, alternatives refused and why, failing tests, null control, order of commits, size. RESULT.md on refs/heads/probe/pre-t-design-r13-saving-house, first line INCOMPLETE until `Design done: <40-hex>`, with the text of the issue the lead files for the fault (facts and figures only).
- Normal effort: no helpers, nothing speculative beyond this brief; long runs in the background and one wait for all of them. Push INCOMPLETE within ten minutes and work in progress at every finished step, with a STATE.md (done, next, ruled out) on your result ref. PROGRESS.log and heartbeat on your comms ref as the seat kit says. Paths under /srv in the refs you read are on a machine you cannot reach: take what you need from the refs or make it again.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path, no opinion on anything but code, tests and measurements. A question only the owner can answer: decide it by the standing rulings and write it under "Decided in the owner's place".


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-saving-house`