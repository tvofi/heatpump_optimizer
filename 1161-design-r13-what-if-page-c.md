Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-what-if-page

Model: opus because a design binds its fixer and every group after it.
Decision: the design review of R13-WHAT-IF-PAGE, and then its fixer.

You are the designer (dev/governance/roles/designer.md at main) of the group R13-WHAT-IF-PAGE in tvofi/heatpump_optimizer.
- Your brief is the group's entry in dev/audit/rounds/round13/PLAN/PLAN.json, GROUPS.md and roster/wave-r13-groups.json on refs/heads/plan/r13 (approved by tvofi on 1 January 2027), with the carries of the live roster (refs/heads/handoff/audit-r13-roster). Its decision record in PLAN/ADRS.md binds you: fill it in, never reverse it. HOT-FILES.md gives the order on shared files.
- Base: what is being built below you, at its newest head, not main: `git ls-remote origin | grep -E "handoff-wip/r13-|design/r13-"`. Design on that shape and name what you need from it.
- The note on refs/heads/design/r13-what-if-page, at most two pages: the owner of each fact, the shape of the change, what is removed, the alternatives refused and why, the failing tests, the null control over every kind of house, what a home sees on updating, the order of commits. Measure what the design rests on with a prototype; no production code is handed over. No kind of heating system may be worse off; a house that does not use the feature stays byte for byte the same.
- A question only the owner can answer: decide it by the standing rulings (dev/programme/RULINGS.md) and write it in RESULT.md under "Decided in the owner's place", in plain words.
- RESULT.md on refs/heads/probe/pre-t-design-r13-what-if-page: first line INCOMPLETE until `Design done: <40-hex>`; then at most 30 lines.
- Push work in progress at every finished step to your branch's `-wip` twin, with a STATE.md on your result ref (done, next, ruled out). If either exists already, go on from it, never from scratch. Aim at a finished note by 01:45Z on 2 January, with open points named rather than an unfinished perfect one.
- PROGRESS.log and heartbeat on your comms ref as the seat kit says; long runs in the background, waits of at most five minutes. Facts about code, tests and tools only. No pull request, no comment on GitHub, no push to plan/r13 or the roster, no compiled file, no machine path.

For this group
- Another designer stopped at refs/heads/design/r13-what-if-page-wip (94acd0b98cc5) with its STATE.md on refs/heads/probe/pre-t-design-r13-what-if-page: go on from there. New input: the quick-solve design measures, on a Pi 4 and a full day, 0.3 to 5 s in homes with one or two zones and a tank of 200 l or more, 6 to 33 s with small tanks, 76 s in the heaviest; at most 0.6 % worse than the plan in most, and the cost shown can be off by more than the plan is because of heat left in the tank: show the figure that counts that heat. The page shows that it is calculating and that old figures are old, with the time expected for this house.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-what-if-page-c`