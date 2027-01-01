Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# study-single-source
Model: opus because it weighs policy texts and code against each other and proposes wording; no oracle exists.
Decision: whether tvofi changes a dimension brief, the architecture score, the architect's contract or the objective function so that two sources of one truth are found, planned away and kept from coming back.

You study and write. You change nothing on main, open no pull request and file no issue.

## The question (tvofi, 31 December)
"One more question, about the single sources of truth in general. Are the audit dimensions, architecture score, architects contract or the objective function clear enough on that we shouldnt have multiple sources of truth that can diverge? Have a seat study that"

A "source of truth" here is any fact, rule, figure, default, ranking, list or text that a user or the program relies on. The fault is two places that each decide it and can come to disagree. One place that decides and others that read it is fine. So is a copy that a check compares on every run: name the check.

## Read at origin/main, whole files
1. `dev/governance/dimensions/`: every brief except `DX0.md`, and the criteria files.
2. `dev/governance/roles/COMMON.md`, `architect-planner.md`, `plan-review.md`, `judge.md`, `verifier.md`, `fixer.md`, `fix-review.md`, `designer.md`.
3. The objective function: decisions 0015 and 0018 under `docs/decisions/`, `dev/audit/config/objective.json`.
4. The architecture score: `tools/audit/archscore/`, each scored metric.
5. `dev/audit/config/bugclasses.json`, `dev/programme/RULINGS.md`, `CLAUDE.md`, `tests/structure.py` and any duplicate or `no-copies` check in `tests/`.

## Answer, with file:line for each claim
1. For each of the four (dimensions, score, architect's contract, objective function): does a sentence or a metric demand one source? Quote it, and state its reach: copied code only, equal constants, or two different computations that answer one question. Say plainly where nothing does.
2. Would it have been found? Trace these real cases, and at least five more that you find yourself in the product across different areas (settings defaults, texts against code, card against Python, services against settings, docs against code):
   - four answers to "which sensor should be added next": `rank_sensor_gaps` and `rank_sensor_advisor` in `custom_components/heatpump_optimizer/topology.py`, `feedback_gaps` in `thermal_model.py`, and the words "recommended" typed into the setup texts;
   - the zone attributes the card reads and no Python file writes (`zones`, `zone_forecast`).
   For each case: which finder in which dimension is told to look for it, what that finder would count as evidence, whether the score moves when it is repaired and in which direction, whether the architect's contract makes the plan join the sources, and whether anything stops a third one next month. Verify each case at main yourself before you use it; drop one that does not hold.
3. Measure the score's direction where you can: on a scratch copy, join one real pair into one function and run the score before and after. Report the figures and the command. Null control: the same run with no change.
4. Is the rule itself single? Name every place that states it today and whether they agree.

## Then propose, few and small
- One home for the rule, with the exact sentence, and what each of the other places would say or stop saying. Prefer changing a sentence to adding one; the policy caps leave little room (`node tools/policy/policy_lint.mjs --budgets` prints them).
- For finders: what to enumerate, so that the search is complete and not a sample. State the command that lists the candidates, run it, and report how many it gives and how many of a random 20 are real.
- For the score: say whether a metric is worth it. A metric that can be satisfied by moving code is worse than none.
- What the round's finders already told to start tonight would miss without the change, and whether the architect can repair that afterwards from your list. The finders are not held for this study.
- For each proposal: what it costs a seat to read or run, what it would have caught, and the strongest reason against it.
"It is clear enough already" is a valid answer for any of the four, if your traced cases show it.

## Result
`RESULT.md`. Its first 25 lines are for a reader who does not know the code: a yes or no for each of the four with one sentence why, then the proposals in order of value. After that the evidence. List the real pairs you found in a table (what is decided, where, whether they disagree today, example), so that the architect can plan them. Write what you did not read or run. State no one's opinion; describe code, texts and measurements only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `single-source`