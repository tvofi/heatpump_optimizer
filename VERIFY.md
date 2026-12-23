# D6 round 12, seats s4 to s11: verification

Baseline 3b7bae2f, re-checked at main d61fb33c. 99 of 99 findings voted: {'weaken': 27, 'verify': 70, 'refute': 2}.

Signed by one verifier; the sentence-level work was split per seat and the lead ran the harnesses that decide the rows again. Harnesses are under
`harnesses/<seat>/`, one row per sentence in its `rows.tsv`. Run them from an export of the tree with the seat directories overlaid and
`PYTHONPATH=tests/hastub:tests:custom_components`.

## First: s6-01 and s6-02, both verified, high, both still true at main

- **s6-01, fuse guard.** One real coordinator cycle in each of 10 cells (five house loads, two outdoor temperatures, flat price). The plan
  falls more than 0.5 C under the comfort floor in 4 cells (0.53, 2.92, 5.50 and 2.97 C), and in none of them does any of 84 entities or any
  notice say so. With the guard off the lowest planned room is 19.37 C or more. Control: planting the number in one entity is seen in 4 of 4.
  Seen by the user today: only a falling number in the plan's room series. It needs a house load near the fuse, so it is rare.
- **s6-02, stale plan.** Whole coordinator cycles with a failing solver. One good plan writes +3 K; at 240 minutes all three output kinds are
  still at +3 K and nothing was written after 90 minutes. Mode Off restores all three. With both heat-curve consumers registered
  `stale=True`, all three are written back at 120 minutes. The supply set-point, compressor frequency, valve target and space circulation
  already do this; the heat curve is the exception.

## What differed

- **s8-02** needed full history (the harness prints 0 on a shallow clone, which is not a refutation). On full history: 3 of 41 counts wrong,
  #4207 in the wrong release, and the three change notes false at their own tags. Main's v11.0.2 repeats the miscount (5 stated, 6 merged).
- **s5** harness: `--corrected` removes the counted rows, so it reaches 0 whatever the tree says. It is not a perturbation. The votes rest on
  the verifier's own row checks. On a shallow clone the finder's count for two documents is lower (12 and 49 for 13 and 54).
- **s10** mixes two things: 47 sentences are false, 7 are true but miss a fact the English states, 13 do not hold.
- **s7-03 and s7-09** are refuted: without the API the merge enumerator does read the subject suffix (one pull request read from `x (#7)`), and
  the adoption gate is a 95 % interval half-width, which "confidence gate" fairly names. Both go to the judge.
- **s7-24**: the 12 claims it makes all hold. The seat's ledger marks 213 rows of that plan, and 127 of those are dated records that a fix must
  not rewrite. In the same way s5-12's six rejected rows are dated, marked as moved, or conditional.
- **s5-25** is fixed at main; so is one row of s4-01 (`process.pump_dhw_circulation`).
- **s6-04**: the plan does change, but as the charging model intends; only the help text is wrong, so low.
- **s11-05 and s6-09** are one fact. The write is opted into and described on the `no_cooling_circuit` field, so low.
- One ruling for one fact in every language. Not counted as false: a stated necessary condition; hot water served below the pump's start
  temperature during a sweep (a safety exception); "until recently" in `solve_failures` (true at the default interval); whole-day rounding.

- **s4-01**: 18 more groups of behaviour rows are medium or low (one is fixed at main), listed in its `behaviour_rows` in VERIFY.json. The card was
  driven in Node, not in a browser.

## Behaviour behind the language findings, by module

The translation findings repeat the same code facts. Fix each once.

| behaviour | module | severity | seen in |
|---|---|---|---|
| cap breach of the comfort floor is published nowhere | `optimizer.py`, `sensor.py`, `issues.py` | high | s6-01, s10-01, s11-14 |
| stale plan leaves the heat curve displaced | `heat_curve.py` | high | s6-02 |
| a monthly cost range with mixed signs is shown as one direction ("3-18 more" for 3 more to 18 less) or as no change | card `WhatIfPanel.summary` | high | s4-01 |
| the plan's cost prices PV surplus at the import price (45.97 shown, 4.60 planned, in the measured case) | `coordinator.py`, `narrative.py` | high on PV installs | s4-01 |
| an edited grid-fee rule is overwritten by the chosen product at the next save | `config_flow.py` `_apply_dso_catalog` | medium | s6-13, s9-01, s11-14 |
| fee rules one per line refused when a line starts with an hour | `grid_fee.py` `parse_rules` | medium | s8-03, s11-03, s6-06 |
| notices that "clear by themselves" stay after a reload | `coordinator.py`, `legionella.py`, `supply_hold.py`, `pump_arbiter.py` | medium | s6-03, s11-01, s8-01, s10-01 |
| the disinfection repair writes the entity's maximum, says the target, and clears | `setpoint_check.py`, `repairs.py` | medium | s6-07 |
| the narrative credits solar and coming cold the plan does not contain | `narrative.py`, `optimizer.py` | medium | s6-05 |
| one-zone curve uses the two-zone floor losses | `thermal_model.py` | medium | s11-02 |
| hot-water windows saved over an off window | `services.py` | medium | s11-06 |
| the silent-mode ceiling follows the live draw | `quiet_windows.py` | medium | s11-07, s8-01 |
| a missing tank minimum is shown as 0.0 C | card `WhatIfPanel.summary` | medium | s4-01 |
| the lower floor's learned percentage leaves out the house scale | card `healthModelHtml` | medium | s4-01 |
| Economy raises a 14 C minimum to 15 | `away.py` | medium | s10-01, s11-14 |
| a cleared option field keeps its old value | `config_flow.py` | medium | s9-01 |
| the start hold writes under the controller's low limit | `pump_arbiter.py` | medium | s10-01, s8-01, s6-13 |
| a cold listed room does not hold the circulation pump on | `pump_schedule.py` | medium | s6-13 |
| a learned-values reset keeps the room-source learning | `coordinator.py` | medium | s10-01 |
| a settings reset drops the fault text entities | `entry_config.py` | low | s6-13, s9-01 |
| away recovery buys at the peak price while cheap hours before the return stay unused; small, as recovery starts late | `away.py` | low | s11-14 |
| refusals that name the wrong cause | `services.py` | low | s11-09 |
| the disinfection switch state is on no entity | `sensor.py` | low | s6-12, s10-01 |

Overlap that is partial, so not marked `duplicate_of`: the five language findings s4-01, s8-01, s9-01, s10-01 and s11-14 (with s6-13) share
many English source sentences; s6-06's fee-rule rows are s8-03; s10-01 row 38 and s11-14's cap row are s6-01.

## Votes

Sentences: how many of the grouped sentences are indeed false.

| finding | vote | severity | sentences | at main | kind | duplicate of | title |
|---|---|---|---|---|---|---|---|
| D6-s4-01 | weaken | medium | 102 of 107 | partly | both |  | 107 card texts state something the code or the options page contradicts |
| D6-s5-01 | verify | low | 10 of 10 | yes | text |  | .claude/skills/steward/SKILL.md: 10 sentences the tree contradicts |
| D6-s5-02 | weaken | low | 1 of 2 | yes | text |  | .claude/workflows/web-fragments.md: 2 sentences the tree contradicts |
| D6-s5-03 | weaken | low | 5 of 6 | yes | text |  | CLAUDE.md: 6 sentences the tree contradicts |
| D6-s5-04 | verify | low | 8 of 8 | yes | both |  | dev/README.md: 8 sentences the tree contradicts |
| D6-s5-05 | verify | low | 13 of 13 | yes | text |  | dev/audit/README.md: 13 sentences the tree contradicts |
| D6-s5-06 | weaken | low | 6 of 7 | yes | both |  | dev/governance/rules/brief-citations.md: 7 sentences the tree contradicts |
| D6-s5-07 | verify | low | 3 of 3 | yes | text |  | dev/governance/rules/ci-autofix.md: 3 sentences the tree contradicts |
| D6-s5-08 | verify | low | 1 of 1 | yes | text |  | dev/governance/rules/claim-files.md: 1 sentence the tree contradicts |
| D6-s5-09 | verify | low | 2 of 2 | yes | text |  | dev/governance/rules/defect-root-cause.md: 2 sentences the tree contradicts |
| D6-s5-10 | verify | low | 2 of 2 | yes | text |  | dev/governance/rules/gate-scoping.md: 2 sentences the tree contradicts |
| D6-s5-11 | verify | low | 1 of 1 | yes | text |  | dev/governance/rules/ratchet-budgets.md: 1 sentence the tree contradicts |
| D6-s5-12 | weaken | low | 48 of 54 | yes | both |  | dev/programme/HANDOVER.md: 54 sentences the tree contradicts |
| D6-s5-13 | verify | low | 1 of 1 | yes | text |  | dev/programme/RULINGS.md: 1 sentence the tree contradicts |
| D6-s5-14 | weaken | low | 12 of 16 | yes | text |  | tests/README.md: 16 sentences the tree contradicts |
| D6-s5-15 | weaken | low | 7 of 9 | yes | text |  | tools/audit/archscore/ABOUT.md: 9 sentences the tree contradicts |
| D6-s5-16 | verify | low | 5 of 5 | yes | text |  | tools/audit/seat/INSTRUMENTS.md: 5 sentences the tree contradicts |
| D6-s5-17 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/app_push.sh.md: 1 sentence the tree contradicts |
| D6-s5-18 | verify | low | 2 of 2 | yes | both |  | tools/audit/seat/instruments/beat_jobs.py.md: 2 sentences the tree contradicts |
| D6-s5-19 | weaken | low | 1 of 2 | yes | text |  | tools/audit/seat/instruments/body_push.sh.md: 2 sentences the tree contradicts |
| D6-s5-20 | verify | low | 4 of 4 | yes | text |  | tools/audit/seat/instruments/bus.sh.md: 4 sentences the tree contradicts |
| D6-s5-21 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/ci_probe.py.md: 1 sentence the tree contradicts |
| D6-s5-22 | verify | low | 2 of 2 | yes | text |  | tools/audit/seat/instruments/cloud_dispatch.py.md: 2 sentences the tree contradicts |
| D6-s5-23 | weaken | low | 8 of 9 | yes | both |  | tools/audit/seat/instruments/cloud_relay.sh.md: 9 sentences the tree contradicts |
| D6-s5-24 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/delivery_row.sh.md: 1 sentence the tree contradicts |
| D6-s5-25 | verify | low | 1 of 1 | no | text |  | tools/audit/seat/instruments/head_ready.py.md: 1 sentence the tree contradicts |
| D6-s5-26 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/hooks_setup.py.md: 1 sentence the tree contradicts |
| D6-s5-27 | weaken | low | 8 of 9 | yes | text |  | tools/audit/seat/instruments/merge_train.py.md: 9 sentences the tree contradicts |
| D6-s5-28 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/mutant_run.py.md: 1 sentence the tree contradicts |
| D6-s5-29 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/orchestrator_tick.py.md: 1 sentence the tree contradicts |
| D6-s5-30 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/owner_only.py.md: 1 sentence the tree contradicts |
| D6-s5-31 | verify | low | 2 of 2 | yes | text |  | tools/audit/seat/instruments/plan_page.py.md: 2 sentences the tree contradicts |
| D6-s5-32 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/probe_bridge.py.md: 1 sentence the tree contradicts |
| D6-s5-33 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/regret_oracle.py.md: 1 sentence the tree contradicts |
| D6-s5-34 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/review_carry.py.md: 1 sentence the tree contradicts |
| D6-s5-35 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/review_packet.py.md: 1 sentence the tree contradicts |
| D6-s5-36 | verify | low | 2 of 2 | yes | text |  | tools/audit/seat/instruments/roster_lib.py.md: 2 sentences the tree contradicts |
| D6-s5-37 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/scorecard.py.md: 1 sentence the tree contradicts |
| D6-s5-38 | verify | low | 1 of 1 | yes | text |  | tools/audit/seat/instruments/toolchain.py.md: 1 sentence the tree contradicts |
| D6-s5-39 | weaken | low | 5 of 6 | yes | text |  | tools/audit/seat/sweep_template.md: 6 sentences the tree contradicts |
| D6-s6-01 | verify | high | 1 of 1 | yes | both |  | Fuse guard plans the house below its comfort floor and no entity says so, though the text promises it |
| D6-s6-02 | verify | high | 1 of 1 | yes | both |  | A stale plan leaves the heat curve displaced; the text says the pump is back on its own curve |
| D6-s6-03 | verify | medium | 22 of 22 | yes | behaviour |  | Repair notices that say they clear by themselves stay after the reload that fixing the cause needs |
| D6-s6-04 | weaken | low | 1 of 1 | yes | text |  | Assigning the supply temperature sensor changes the hot-water plan; the text says it only records |
| D6-s6-05 | verify | medium | 12 of 12 | yes | behaviour |  | Plan narrative names solar cover and coming cold the plan does not contain |
| D6-s6-06 | weaken | medium | 5 of 7 | yes | both |  | Texts give steps that turn a feature on, or a rule syntax, that the code then refuses |
| D6-s6-07 | verify | medium | 2 of 2 | yes | both |  | The hot-water set-point repair says it writes 60 °C and writes the entity maximum, then clears |
| D6-s6-08 | verify | low | 3 of 3 | yes | text |  | Texts state one-minute and five-minute retries that follow the 30-minute cycle on many installs |
| D6-s6-09 | verify | low | 3 of 3 | yes | text | D6-s11-05 | Duty Off and Observe texts say the mode is never written; it is with No cooling circuit on |
| D6-s6-10 | weaken | low | 6 of 7 | yes | text |  | German texts send the user to controls and sensors under names no label has |
| D6-s6-11 | weaken | low | 3 of 7 | yes | text |  | Narrative renders the comfort floor as the physical floor in Swedish, Norwegian, Danish and Finnish |
| D6-s6-12 | verify | low | 1 of 1 | yes | both |  | The disinfection switch state the text places on the hot-water sensor is on no entity |
| D6-s6-13 | weaken | low | 37 of 45 | yes | both |  | Other German UI sentences the code refutes (ledger) |
| D6-s6-14 | verify | low | 20 of 21 | yes | text |  | Log, error and settings strings that state a cause or consequence the code path does not have |
| D6-s7-01 | verify | low | 1 of 1 | yes | text |  | D0.md: 1 claim the tree contradicts |
| D6-s7-02 | weaken | low | 1 of 2 | yes | text |  | D1.md: 1 claim the tree contradicts |
| D6-s7-03 | refute | low | 0 of 1 | not applicable (refuted) | text |  | D11.md: 1 claim the tree contradicts |
| D6-s7-04 | verify | low | 2 of 2 | yes | text |  | D12.md: 2 claims the tree contradicts |
| D6-s7-05 | verify | low | 5 of 5 | yes | text |  | D13.md: 5 claims the tree contradicts |
| D6-s7-06 | verify | low | 1 of 1 | yes | text |  | D14.md: 1 claim the tree contradicts |
| D6-s7-07 | verify | low | 1 of 1 | yes | text |  | D15.md: 1 claim the tree contradicts |
| D6-s7-08 | verify | low | 1 of 1 | yes | text |  | D17.md: 1 claim the tree contradicts |
| D6-s7-09 | refute | low | 0 of 1 | not applicable (refuted) | text |  | D2.md: 1 claim the tree contradicts |
| D6-s7-10 | verify | low | 3 of 3 | yes | text |  | D3.md: 2 claims the tree contradicts |
| D6-s7-11 | verify | low | 1 of 1 | yes | text |  | D4.md: 1 claim the tree contradicts |
| D6-s7-12 | verify | low | 2 of 2 | yes | text |  | D5.md: 2 claims the tree contradicts |
| D6-s7-13 | verify | low | 1 of 1 | yes | text |  | D6.md: 1 claim the tree contradicts |
| D6-s7-14 | weaken | low | 2 of 3 | yes | text |  | D7.md: 3 claims the tree contradicts |
| D6-s7-15 | verify | low | 1 of 1 | yes | text |  | D8.md: 1 claim the tree contradicts |
| D6-s7-16 | verify | low | 4 of 4 | yes | text |  | D9.md: 2 claims the tree contradicts |
| D6-s7-17 | verify | low | 1 of 1 | yes | text |  | D10-criteria.md: 1 claim the tree contradicts |
| D6-s7-18 | verify | low | 5 of 5 | yes | text |  | COMMON.md: 5 claims the tree contradicts |
| D6-s7-19 | verify | low | 1 of 1 | yes | text |  | designer.md: 1 claim the tree contradicts |
| D6-s7-20 | verify | low | 1 of 1 | yes | text |  | fix-review.md: 1 claim the tree contradicts |
| D6-s7-21 | weaken | low | 3 of 4 | yes | text |  | fixer.md: 4 claims the tree contradicts |
| D6-s7-22 | verify | low | 9 of 9 | yes | text |  | orchestrator.md: 9 claims the tree contradicts |
| D6-s7-23 | verify | low | 1 of 1 | yes | text |  | standing.md: 1 claim the tree contradicts |
| D6-s7-24 | verify | low | 12 of 12 | yes | text |  | plan-2026-09-open-issues.md: 12 claims the tree contradicts |
| D6-s7-25 | verify | low | 2 of 2 | yes | text |  | CONTRIBUTING.md: 2 claims the tree contradicts |
| D6-s8-01 | weaken | medium | 40 of 46 | yes | both |  | sv.json: 46 distinct sentences say something the code does not do |
| D6-s8-02 | verify | low | 7 of 7 | yes | text |  | RELEASE_NOTES.md: wrong merge counts, one PR in the wrong release, false change notes |
| D6-s8-03 | verify | medium | 1 of 1 | yes | behaviour |  | Fee rules typed one per line, as the help says, are refused when a line starts with an hour |
| D6-s9-01 | weaken | medium | 52 of 57 | yes | both |  | da.json: 57 stated facts contradict the code, 21 of them shown by driving production |
| D6-s9-02 | weaken | low | 8 of 9 | yes | text |  | docs/index.html: 9 stated facts contradict the code, 6 of them shown by driving production |
| D6-s10-01 | weaken | medium | 54 of 67 | yes | both |  | fi.json carries 67 texts that production contradicts or that lost facts the English states |
| D6-s11-01 | verify | medium | 20 of 20 | yes | behaviour | D6-s6-03 | Five repair notices that say they clear by themselves stay up after the entry reloads |
| D6-s11-02 | verify | medium | 6 of 6 | yes | behaviour |  | A one-zone plant's weather curve is computed from the 'only for two-zone systems' floor losses |
| D6-s11-03 | verify | medium | 1 of 1 | yes | behaviour | D6-s8-03 | Two transfer-fee rules on two lines are refused when the second starts with its hours |
| D6-s11-04 | verify | low | 2 of 2 | yes | behaviour |  | The layout refusals put English label and requirement text into the Norwegian message |
| D6-s11-05 | weaken | low | 5 of 5 | yes | text |  | Pump duty control Off and Observe 'never write' the operating mode, but it is rewritten |
| D6-s11-06 | verify | medium | 3 of 3 | yes | behaviour |  | Hot-water windows can be saved over a stored off window that the text says cannot overlap |
| D6-s11-07 | weaken | medium | 6 of 8 | yes | both |  | The silent-mode texts state a ceiling the plan does not use |
| D6-s11-08 | verify | low | 6 of 6 | yes | text |  | Six setup-wizard field texts describe a Modbus register route the wizard does not have |
| D6-s11-09 | weaken | low | 5 of 5 | yes | behaviour |  | Five service refusals name a cause that did not occur |
| D6-s11-10 | verify | low | 5 of 5 | yes | both |  | System-identification texts misstate hold cause, level length, levels held and probe hours |
| D6-s11-11 | verify | low | 1 of 1 | yes | text |  | An unreadable hot-water window warns of 'always-available hot water' while limited windows are planned |
| D6-s11-12 | verify | low | 6 of 6 | yes | text |  | Six stored-field reasons in store.py describe a repair the loader does not make |
| D6-s11-13 | verify | low | 6 of 6 | yes | text |  | The setup overview heads a combi install's hot water 'Hot water tank' |
| D6-s11-14 | weaken | medium | 57 of 70 | yes | both |  | Fifty-four further statements in nb.json do not hold when the code is driven |
