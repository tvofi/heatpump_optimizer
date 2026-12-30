Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model: opus because solver plant model and control
Decision: whether circulation part 1 and part 2, landed together as one head, make no supported install worse.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. OWNER group R12-OWNER-CIRCULATION-PLANNING, PART 2 (the plan knows that the water stands). Post your comms INIT line first; publish DONE with the head40 and end the session, no more signs of life.
RESUME from the refs, do not start over: refs/heads/handoff/r12-owner-circulation-planning is part 1 at ece754ae17f00b46d90f04029485a7a207012a14; build over it. Part 1's reviewed parts stay untouched; the same reviewer reads your delta.
DECIDED (coordinator, 25 December): part 1 and part 2 land together as one head. No row exception and no branch for single houses.
SCOPE: part 2 as in the approved design refs/heads/design/r12-owner-circulation-planning 07e77e493a04b59593598f55bbe3dc550628d269 (verdict on refs/heads/design-verdict/r12-owner-circulation-planning c44fe6bc30). One general mechanism in the plan's own model; no threshold or constant without a physical reason. Touch the solver as little as the design allows: batch D2 is being rebuilt there and lands first.
ORDER OF WORK: the short checks first, installs 661, 8, 655 and matrix row 7, three days, both valves, three draws (harness dev/audit/harnesses/r12_circulation_tank_stop.py). The wide three-day play of every case where the stop acts runs ONCE, on the head joined with batch D2's final head, never before; if D2's final head is not named yet, hand off with the short checks and say the wide play is owed. If part 2 does not clear install 661, return with the cause, not with a limit.

Publish refs/heads/handoff/r12-owner-circulation-planning and its body with tools/audit/seat/body_push.sh. Open and edit no pull request. No budget is raised without stopping and saying so. No policy file is changed without saying so in the body. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first; before prepr.sh, body_push.sh, review_packet.py or policy_lint.mjs --pr-body run once `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:boxlint.sh | bash` and follow the line it prints. No home paths or account names in anything pushed.

OWNER ORDER, 25 December, binding for every design, fix and review of a product feature: every feature must behave correctly in any supported combination of install. Give a COMBINATION MATRIX taken from the code and the forms (zones, emitter kinds, valves, stores, heat sources, actuators, heating and cooling, each optional sensor), a test per row or the named reason that row stays as today, and the NULL CONTROL (byte-identical without the feature's inputs). Design review and fix review BLOCK when a supported combination is served wrongly or is missing from the matrix.
Correction, stricter and binding: A feature must never negatively affect ANY setup in the combination matrix of heating installs (dimension D12), always, for every feature. Compare before and after per row of the D12 matrix (check_scopes.py --population, enumerate.py d12-cells --pairs, tests/generality_matrix.py), in an independent plant: hours under the minimum, overshoot, cost with the store's end heat priced, starts, hot water. No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today.
OWNER DECISION, 25 December, completes the no-setup-worse rule (binding): "Worse is judged by one number per row in the independent plant: the bill plus the comfort terms with the product's own weights, the stores' end heat priced by what it costs to make again. A row is worse when it rises beyond the null control's noise. More comfort at a higher cost is better when the extra cost is less than what that comfort is priced at. Missed hot water or a broken hard limit is never bought with money."
Before the handoff run tests/mutation_table.py on your head merged with its base: every production site you add or edit is pinned or triaged there, with fast checks written in your group's own test script (pattern: tests/features_cycle.py on refs/heads/handoff-wip/r12-batch-c-work, commit 38f1c4ed). The body gives the unpinned count before and after. Reason: two batches arrived with hundreds of open sites and each cost hours at the end. Before the handoff also run the freeze check of tests/entities.py ('tests/features.py keeps the freeze': each new test span stands in the script that is its home, and there are no copies of bindings of features.py or plants.py), beside tests/structure.py and tests/mutation_table.py. A batch fell on it at its last head.

Owner, 2026-12-25: "When you do optimizations like this, be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension." In practice: no gate, threshold or branch that exists because one test row failed; a limit comes from physics, a user setting or a measured budget; one judgement of a plan, not one per arm; the handoff lists every rule and constant it adds with its reason and what happens without it, and the architecture score before and after. Review blocks on a special case without a general reason.

THE BLOCKING VERDICT ON PART 1, in full (refs/heads/probe/pre-owner-circulation-planning-ece754ae-local 4e758935):

Fix review: blocked ece754ae17f00b46d90f04029485a7a207012a14 row-worse: over three days the stop leaves install 661 with more hot water missed in every draw, and makes matrix row 7 dearer behind a 3-way valve
pending-ci: gate

First fix review of Part 1. Judged: its own diff, `4a44a6f34277cbe03b5208247b718418bf136c6e...ece754ae17f00b46d90f04029485a7a207012a14`. The code does what the approved design says and I found no fault in it. What blocks is the owner's rule that no supported row may get worse. The handoff itself reports three such cases and asks for a ruling. I replayed them and they hold, they reach further than the handoff says, and there is a fourth install.

## Blocking

1. **Rows that get worse over three days.** Harness: `dev/audit/harnesses/r12_circulation_tank_stop.py`, the fixer's, with `d12_no_worse/rows.json` at 80b110546be2e613db59dfa0233fe80ed6cfb04c. Options: `--hours 72 --rules today,stop,today@1,stop@1,today@2,stop@2`. Each install was played from start tanks of 50 and 65 °C, behind a 3-way and a 4-way valve, in three draws.

   Hot water missed, hours in three days, today to stop, by draw:

   | Install | 50 °C, 3-way | 50 °C, 4-way | 65 °C, 3-way | 65 °C, 4-way |
   |---|---|---|---|---|
   | 661 | 1.70 to 1.95; 1.72 to 1.97; 1.72 to 1.97 | 1.47 to 1.62; 1.48 to 1.88; 1.47 to 1.88 | 1.80 to 2.22; 1.82 to 2.23; 1.80 to 2.22 | 1.73 to 1.62; 1.75 to 1.62; 1.75 to 1.62 |
   | 8 | 2.90 to 2.98 in all three | 2.98 to 3.25; 2.55 to 2.82; 2.98 to 3.25 | 3.02 to 3.00 in all three | 3.27 to 2.98; 2.93 to 2.93; 3.27 to 2.98 |
   | 655 | 0.95 to 0.95; 0.87 to 0.87; 0.83 to 0.83 | 0.88 to 0.88; 0.87 to 0.98; 0.83 to 0.97 | 0.92 to 1.15; 0.98 to 0.98; 0.98 to 0.98 | 0.75 to 0.85; 0.93 to 0.98; 0.98 to 1.03 |

   - **Install 661 is the firm one.** It is worse in three of its four cells in every draw, by up to 25 minutes where the handoff says 15. Summed over the four cells it goes from about 6.7 h to 7.4, 7.7 and 7.7 h. Today's own figure moves by at most 0.02 h between draws, so this is not noise.
   - **Install 8** is worse behind both valves from 50 °C, by 5 and 16 minutes. From 65 °C it is level or better. Its 4-way figure for today moves by up to 0.43 h between draws, so only the two 50 °C cells, equal in each paired draw, count.
   - **Install 655 is not in the handoff.** It came from my own sample, chosen by position before any result was seen. It is over the harness's limit in 5 of 12 pairs and never better by more than 0.01 h. Its noise is of the same size, so it supports the finding and does not carry it.
   - **Matrix row 7** rises behind the 3-way valve by 5.9 on 376 from 50 °C, and by 6.7 on 626 from 65 °C, in all three draws. The null control moves it by at most 0.3. The bill is the same; the time over the band costs more. The handoff names only the first. Behind the 4-way valve it is better by 19 and 135, so the sum over its four cells falls.

   The money number of installs 661, 8 and 655 falls, often by a lot. The owner's decision of 25 December says that missed hot water is never bought with money, so that does not settle it.

   **One day is too short to clear a row.** A day's play credits the heat held in the tank at what it costs to make again. In a warm spell that heat meets another warm day, and nothing in the solver knows that the pump stands. The one-day run cannot show either effect, so its 0 worse of 988 does not answer the three-day cases.

   To clear it: land Part 2, which tells the plan that the water stands, together with Part 1; or get tvofi's own ruling that the one-day run decides. In either case play every case where the stop acts for three days; 103 of about 269 have been played by the fixer and 22 more rows, one cell each, by me. A branch for these rows would break the owner's note on special cases, and the fixer was right not to add one.
   Carry: R12-OWNER-CIRCULATION-PLANNING

## Never stopping below 0 °C outdoors

- **Frost safety: sound.** The stop ends at once under 0 °C, and also when the outdoor reading is lost. With no outdoor entity it uses the forecast, and with no forecast row it does not stop. Today's rule keeps its own 0 °C limit beside it. Mutants that drop the limit, or the lost reading, both turn the suite red.
- **Cost: none that I could measure.** I replayed 34 one-day cases with the limit removed from both rules. That is 19 taken by position from the three colder climates (start tank 65 °C) and 15 with a wood furnace (start tank 80 °C). The pump stood no minute longer and no number moved. In freezing weather no room in these plays reached the top of its band, so nothing was there to stop for. A freezing, sunny house with a fire into the buffer was not played.

## What was checked and holds

| Item | Result |
|---|---|
| Mutants | 13 of 13 red in `tests/features_actuation.py`: coldest zone, start at the top, frost limit, lost outdoor reading, fire line, combi store, 30 minute wait, return inside the plan, forgotten stop, write in flight, run at Home Assistant's stop, the stop applied, the fault hold |
| Suites at the head | `features_actuation` 418 and `features_model` 669 checks pass; `structure.py` passes, no row raised |
| Null control | a price moved by a millionth: 12 three-day pairs, all the same, largest rise 0.136 on numbers up to 329000 |
| New three-day sample | 22 rows from the two summer climates, one cell each: 17 act, 7 better, 15 the same, 0 worse on the number, 1 with more hot water missed (655) |
| Combination matrix | 247 of 1116 rows reach the stop, as the handoff says. Every other install goes past `tank_between` to today's answer; combi stores and zone groups are named and stay as today |
| Release of the refusal | the stop ends by itself: any zone at the day's target, the rails, a lost reading, 24 hours. No person is needed |
| Special cases | no branch for a single row. Each constant has a reason from physics, wear or a user setting |
| Protected files | `VERSION`, manifest version, notes, golden files and both claim files are untouched |

## Notes

- Note: body-missing: `handoff-body/r12-owner-circulation-planning` does not exist. I read the body on `handoff-wip/r12-owner-circulation-planning-body`, which the body lint refused: a raised cap in batch D's `tests/features_frozen_budgets.json` without a justification section, a carry file and a carry group that are not in the tree, and an unticked licence box.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: body-figure: the body gives 15 minutes for install 661 and one worse cell for matrix row 7. See the blocking item for what the four cells give.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: harness-duplicate: the harness defines `measured` twice with the same text. One should go.
  Carry: R12-OWNER-CIRCULATION-PLANNING

## Not checked

The full one-day run of 988 pairs, which I did not repeat; the architecture score of +0.0035; `golden`, `env_drift` and `entities`; the mutation table; the red history of the commits, which is not read in a box. The plant is the fixer's harness, not a second one of my own. The freezing variant and the mutant driver are mine and are not committed.

RESULT three-day named cases: 36 pairs, 6 worse on the number, 15 with more hot water missed
RESULT three-day install 655: 12 pairs, 0 worse on the number, 5 with more hot water missed
RESULT three-day new sample: 22 pairs, 0 worse on the number, 1 with more hot water missed
RESULT 0 °C limit removed: 34 cases, 0 changed
RESULT mutants: 13 of 13 red

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-owner-circulation-planning-p2`