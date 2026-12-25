Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.


---
You are an investigator of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/COMMON.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi.

# Investigation: the AI assistant and the best configuration for each install

Model: opus because it weighs product design, data quality and privacy together.
Decision: which improvements of the assistant tvofi wants built, in which order.
Investigation only. No production code, no pull request, no roster group.

## The owner's order (tvofi, 2026-12-25, verbatim)

"I want an investigation of the AI assistant functionality, so that it makes
full use of all useful available data to enable the user to set an optimal
configuration for their install, in general, absolutely not only tied to combi
tanks"

Two ideas the orchestrator offered before (an AI answer to the tank question; a
check of the tank type from sensor history) are on hold at his word. Weigh them
as two candidates among all others, with no head start.

## What was read at main 659aa761a9d8 (check it, do not trust it)

- assistant.py, assistant_flow.py, quick_setup.py, the config flow, and the
  services export_tuning_brief and suggest_settings.
- First-time setup: the assistant gets the quick setup questions and an optional
  free text about the house, nothing from Home Assistant.
- Existing install: it gets the settings of the catalogue, yes/no per assigned
  sensor role, the plan's totals, learned figures and the last diagnosis. It may
  not change the plant's shape, comfort or hot-water temperatures. At most 12
  suggestions, a brief of at most 8 kB, a prompt of at most 12 kB.
- Sensor history is read in two other places only: scenario savings
  (scenario_offer.py) and the diagnosis (debugger.py).

## Questions

1. Inventory of every setting and every setup choice, enumerated from the
   registry and the flow, never by hand: what data could tell the right value,
   whether the assistant sees that data today, and whether it may propose the
   setting. The table is complete or it says what is missing.
2. Inventory of the data that exists: Home Assistant's recorder and long-term
   statistics of assigned sensors; entities not assigned yet (device class, unit,
   device, area, name); device information; weather and prices; the
   integration's own learned values, plan against outcome, missed comfort,
   refusals, warnings and repairs; the user's own words. For each: how long it
   is kept, how good it is, what it costs to read on a Raspberry Pi class
   machine.
3. Which settings matter. Rank them by what a wrong value costs in money and
   comfort on the D12 combination matrix (a sensitivity run through from_config,
   with a null spread). Effort goes to what matters, not to what is easy.
4. Who should decide what. For each setting that matters: can plain arithmetic on
   history settle it (then no AI is needed), can the learners already do it, does
   it need a language model (free text, odd combinations, explaining), or can
   only the user know? The simplest means wins.
5. Detection of wrong setups: swapped or misplaced sensors, wrong unit or sign, a
   sensor that never moves, limits the pump never reaches, a shape that the
   history contradicts. Today shape changes are refused in an existing install:
   say whether that should stay, and what a safe way to propose one would be.
6. When it helps: at first setup, after some days of data, after a season, when
   something changes. Does the user have to ask, or does the program offer? No
   nagging.
7. Proof. How would we know that a suggestion is better? Name the test: a
   suggestion is played through the planner on the install's own recent days
   before it is shown, with the expected gain and its uncertainty. A suggestion
   must never make any supported combination worse.
8. Privacy. What leaves the house, to whom, and what never does. Derived figures
   before raw series, no entity names, places or habits. A local model and no
   model at all must both be useful. State what consent each step needs.
9. Limits today: brief size, number of suggestions, the 60-second limit, one
   single question and answer. Which of them stop a good result, shown by an
   example?
10. What others do: Home Assistant's own AI Task and comparable products, only
    where it settles a choice; name the source.

## Method

- Try the present assistant honestly: at least eight synthetic installs across
  the D12 matrix (floor heating and radiators, one and two zones, buffer, combi,
  separate tank, wood, sun, on/off and modulating pump), three of them set up
  wrongly on purpose. You answer the brief yourself as the assistant would, from
  the brief alone, and record what could not be known from it. Then the same with
  the data you propose to add. The difference is the result of this study.
- Synthetic houses only. No real install's data is given to you; say where a test
  on a real install is needed, and it is done on the owner's own machine.
- Findings that are faults of today's version (a wrong text, a suggestion that
  cannot be applied) are listed apart, each with a reproduction.
- Simple and general: no special case per brand, tank or house. Each proposal
  states what it adds, what it removes, and its cost in the architecture score.

## Result

Ref audit/r12-assistant-study, file REPORT.md, at most four pages, plus the two
inventories as tables and the scripts:
- the answer in ten lines;
- up to eight proposals ranked by benefit against cost, each with the evidence,
  the setups it helps, the setups it must not touch, its privacy step, its size
  (S/M/L) and what it depends on;
- what should not be built, and why;
- the questions only tvofi can answer, with a recommendation each.
A second opus seat reads it against the code before it goes to tvofi.

Base: main 659aa761a9d82437857193287e2270798c9fe431. Post your comms INIT line first; publish to refs/heads/audit/r12-assistant-study. No pull request, no other push. No home paths or account names. Then end.

Comms topic `audit-r12-assistant-study`


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `audit-r12-assistant-study`