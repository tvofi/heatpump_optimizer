Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# poc-r13-join-python

Model: opus because a trial that reads the plan wrong costs its builder days.
Decision: how the designer or builder of the minor release v12.1 (trial merge, Python side) starts, and whether its place in the plan stands.

You make a small trial (proof of concept) for the group the minor release v12.1 (trial merge, Python side) in tvofi/heatpump_optimizer, which cannot be built yet, so that its designer or builder later starts from answers and not from questions.
- The group: its entry in dev/audit/rounds/round13/PLAN/ (PLAN.json, GROUPS.md, ADRS.md) on refs/heads/plan/r13, and its roster entry with the carries on refs/heads/handoff/audit-r13-roster.
- First list the questions that decide the group: which could overturn the plan or its approved design, which a measurement can settle today, which only when the code below it stands. Work on the first two kinds only, dearest first. What would have to be done again when the branches below move is not worth doing: leave it.
- Trial code is throwaway and never handed over as production code. Stack it on the newest heads of what the group needs (`git ls-remote origin | grep -E "handoff-wip/r13-|design/r13-"`); name each head you stood on.
- Every answer carries its measurement, its control, the heads it holds for, and what would make it wrong later. "The approved design does not fit what has been built since" is the most valuable answer there is: say where, and the smallest change.
- Result on refs/heads/probe/pre-t-poc-r13-join-python: RESULT.md, at most two pages for the reader who takes the group up (questions, answers, what is left to ask, the first failing tests to write, traps), first line INCOMPLETE until `PoC done`; STATE.md; the scripts beside it if they can be run again.
- Push as you go; aim to be done by 01:45Z on 2 January. Heartbeat on your comms ref as the seat kit says; long runs in the background. No pull request, no comment on GitHub, no push to plan or roster, no machine path, no opinion on anything but code and measurements.

Your trial
Merge, in HOT-FILES.md order, the newest heads of every Python branch of waves 0 and 1 under way into one throwaway tree on top of refs/heads/handoff-wip/r13-repairs-joined: comfort money, COP learner, learn evidence, learner laws, solve inputs, solve record, step kernel, one engine end, speed, hot-water step, sysid one fit, write door, hold ledger, readings, feeds, lifecycle, notices, message path, number door, entities, day record, emitter known. (git ls-remote names them: handoff-wip/r13-*.) Questions: which pairs conflict in text and how each resolves with both meanings kept (write the resolution down, file and lines); which join cleanly and are wrong together (two owners of one fact, a renamed helper, a store both migrate, a gate both narrow): run the houses that meet both; do the store migrations chain from v12.0.0 and from the repairs-joined head, in this order and in one update; which budgets the sum breaks though each branch passes. Pass what a builder must change now to that builder's inbox as the seat kit says.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `poc-r13-join-python`