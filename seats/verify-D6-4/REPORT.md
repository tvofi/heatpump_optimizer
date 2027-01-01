# verify-D6-4: twelve D6 findings, round 13

Votes: 10 verify, 2 weaken, 0 refute, 0 unresolved.

`findings.py`, the harness that D6-s10-01, 02, 03 and 05 cite, is not in the tree. 01 and 02 were re-run through the same seat's `run_probes.py`; 03 and 05 were measured with my own harnesses only.

My harnesses are in `h/`, each with its command in the header; the finders' logs are in `v1/`. My own checks cover part of each long list of sentences, and each vote says how many.

## D6-s8-01: verify, low

- My number: 15 re-run; 7 of 7 checks of my own are false
- Metric: distinct sentences of sv.json that production or the file's own labels contradict
- Method: claims.py and claims.py --perturb as the header says; h/v2_facts.py, 7 checks of my own; the remaining sentences rest on the re-run alone
- Re-run (V1): 15, perturbed 14 (down by one, as stated)
- Independent (V2): 7 false of 7 tried: on/off without a set-point, combi fire credit, two-tank by bottom probe, fault words, legionella reset at 55 degC, two labels
- Attacks: Two of the 15 (usual COP, 60 degC against scale) rest on web figures the seat read as search summaries, not on code: leaving them out gives 13. 'A week away is the largest single saving' is refuted only over a horizon the sentence does not name: arguable. The two Optimerare aktiv sentences are one label. No sentence changes what the pump does. The modulation and combi fire sentences are also in D6-s9-01 and D6-s10-01. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes: the texts are shown by the options pages and notices of a real install; the checks use pure production functions
- Class: I5 (docs drift stale against the code); the finder's N-vocabulary-drift is about stage and size words in the roster tools and does not fit
- Seam rule enumerates: no: the rule lists sv.json alone; the finding itself says most of the statements stand in the English source too

## D6-s8-02: verify, low

- My number: 23 re-run; 8 of 8 checks of my own are false, 2 more seen in the pictures
- Metric: distinct sentences of docs/dashboard-card.md that the card source, a picture or real Home Assistant contradicts
- Method: claims.py and --perturb; h/v2_facts.py: label table, admin gate, service sent by Back to automatic, and the yaml example through the lovelace schema of the installed homeassistant 2026.12.4; the pill's branch order read in statusPill; plan-light.png and plan-why-light.png looked at
- Re-run (V1): 23, perturbed 22 (down by one)
- Independent (V2): 8 false of 8 tried (pill order, More advice heading, Undo, Press Enter label, debug row, pressed pill, buttons that reach Home Assistant, yaml example); by eye plan-light.png has no schedule editor and plan-why-light.png gives two reasons, no night run or tank times
- Attacks: Some of the 23 are small (Undo for Undo my changes; add for add or edit; drawn for administrators only), so the weight is less than the count says. The one that costs a reader something is the yaml example: real Home Assistant logs that mode was removed and reads resource_mode storage, so the card is not loaded. Leave-one-out: any one sentence dropped leaves 22. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes: checked in the shipped card source and, for the yaml, in real Home Assistant 2026.12.4
- Class: I5 (docs drift stale against the code); the finder's N-vocabulary-drift is about stage and size words in the roster tools and does not fit
- Seam rule enumerates: yes for this page

## D6-s8-03: verify, low

- My number: 30 black rects re-run; 41.6 % of pixels near black against 0.5 % for both siblings
- Metric: share of pixels darker than 40/255 when Chromium draws the picture the page embeds
- Method: picture_fill.mjs and --perturb; h/v2_pic.mjs, own screenshot and pixel count, and the renderer's own pattern run over the card
- Re-run (V1): 30, 0, 0; perturbed 0, 0, 0 (to zero, as stated); renderer_css_chars=0
- Independent (V2): 0.416 dark share, 0.005 when the style block is lent; renderer pattern matches 0 characters
- Attacks: Null control: the two sibling drawings, 0.5 %. Lending the sibling's style block brings the picture to 0.5 %. The renderer's pattern matches 0 characters of the card and falls back to an empty text. Only a reader of the page meets it; no effect on a house. D6-s8-02 counts the same picture once as a false description. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes: the committed svg is what the page shows in a browser
- Class: N-silent-zero (a failed match returns the same empty text as success)
- Seam rule enumerates: yes: the rule draws every drawing of the page; it does not look for other renderers with the same kind of pattern

## D6-s9-01: verify, low

- My number: 29 + 4 re-run; 11 of 11 checks of my own are false
- Metric: distinct statements of da.json that production, or the file's own captions, contradict
- Method: probes.py, probes2.py, decide.py, decide2.py, each with --perturb; h/v2_facts.py, 11 checks of my own
- Re-run (V1): 29 and 4, each 0 under --perturb; mold_plan_below_floor_K 4.932, perturbed 0
- Independent (V2): 11 false of 11 tried: modulation, combi fire credit, four captions, remove for unload, write retries (2 calls in 10 updates), margin 0.2 for sigma 0.4 at trust 0.5, glazing, defaults
- Attacks: The title's 46 mixes strengths: some are fine readings (every time, exactly, Haever gulvet as a mistranslation), one sentence rests on outside fee figures. 33 are decided by a run. The defaults statement stands: 0.15 kW/K against 0.077 for post-2005 at 140 m2. Overlaps D6-s8-01 and D6-s10-01 on the shared English source. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes: options pages, notices and action errors of a real install; pure production functions
- Class: I5 (docs drift stale against the code)
- Seam rule enumerates: no: the rule reads the seat's own ledger for da.json (58 rows) and misses the English source and the other languages

## D6-s9-02: verify, low

- My number: 4 re-run; 4 of 4 checks of my own are false
- Metric: statements of docs/heat-curve.md that production contradicts
- Method: probes.py, probes2.py with --perturb; h/v2_facts.py: a real coordinator with the guard suppressing in off and in comfort, the learner fed 600 days, and the source for the dwell and the removal path
- Re-run (V1): 3 and 1 (4 facts), each 0 under --perturb
- Independent (V2): 4 false of 4: bias reaches -4.0 K whatever the range; off sends nothing; the dwell is read only in the plan write; removal calls the let-go restore
- Attacks: Checked that the off result is not an artefact of the finder's stand-in object: a full coordinator sends nothing in off and the displace minus 2 in comfort. Removal: async_remove_entry itself calls async_expire and async_let_go, and unload restores first. My dwell and removal checks read the code and do not run a removal; the finder's runs do. A reader expects the wrong thing, a house loses nothing. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes: async_remove_entry and async_unload_entry are Home Assistant's own hooks
- Class: I5 (docs drift stale against the code)
- Seam rule enumerates: yes for this page (4 rows); the finder names the README twin of the removal sentence itself

## D6-s9-03: verify, low

- My number: 8 re-run; 6 checks of my own cover all 8 sentences, 6 of 6 false
- Metric: statements of docs/automations.md that production, or the page's own example run in real Jinja, contradicts
- Method: probes.py with --perturb; h/v2_facts.py: a coordinator with a December to March tariff over all 12 months, and the page's template rendered by the jinja2 of the real Home Assistant environment
- Re-run (V1): 8, perturbed 0
- Independent (V2): 6 false of 6 checks (the headroom check covers 3 sentences): unavailable April to November, January 0.0 kW; price 1.0 reads 1.35 with VAT and surcharge; unit kW; quiet inputs fire nothing; the same key for a further release; the template fires again
- Attacks: The finder evaluates the template as Python; I rendered it in Jinja: False while the override is held, True when the sensor comes back from unavailable, so the repeat notification is real. The headroom sensor is unavailable in 8 of 12 months with that tariff and no fuse size: a charger automation built on it then gets no number, not a wrong one. Writing kW into an ampere entity (6 kW as 6 A) undercharges rather than overloads. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes: the template was run in the Jinja of the real Home Assistant environment; a restart or reload gives the unavailable state
- Class: I5 (docs drift stale against the code)
- Seam rule enumerates: no: the same condition stands in blueprints/automation/notify_on_manual_plan.yaml, which the rule does not list though the fix scope names it

## D6-s9-04: verify, low

- My number: 6 + 2 re-run; 6 of 6 checks of my own are false at the defaults
- Metric: statements of docs/index.html that do not hold on a new install or at all
- Method: probes.py, probes2.py with --perturb; h/v2_facts.py: the parsed configuration of an empty entry
- Re-run (V1): 6 and 2, each 0 under --perturb
- Independent (V2): 6 false of 6 tried: five learners default to off, contract_fixed_price defaults to 0 so two columns settle, not three
- Attacks: Four of the nine rows describe opt-in features without saying so and come true once those are set up: overstatement more than falsehood. 'Most of the saving' from hot-water windows, which stands twice, rests on six one-day plans of one house, and the finder says the other reading was not tested: the weakest rows; dropping both leaves 7. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes: EntryConfig.from_mapping({}) is what a new entry with no options parses to
- Class: I5 (docs drift stale against the code)
- Seam rule enumerates: yes for this page (9 rows)

## D6-s10-01: verify, low

- My number: 24 re-run through run_probes.py, the 25th measured by my own harness; 4 of 4 checks of my own are false
- Metric: facts stated in fi.json that production contradicts
- Method: findings.py, which the finding cites, is not in the tree; the same seat's probe files run through run_probes.py with its perturbation, and h/v2_facts.py, h/v2_comfort.py
- Re-run (V1): 24 contradicted in fi.json, and 1 error for the missing findings.py; perturbed: b3.py 2 to 1 (down by one)
- Independent (V2): 4 false of 4 tried (modulation, combi fire credit, structure leaves the loss at 0.112 for all four answers, 0 steps outside the band with a 24 degC target), plus a weight-20 plan dip of 3.47 K
- Attacks: The cited harness cannot be run. 25 counts facts, and some are one statement more than once: modulation twice, the combi fire credit twice, the legionella gap twice, the frozen reason twice, the band notice four times, so nearer 18 distinct statements. The flat-price row rests on a 0.5 K limit the seat chose, but the dip there is over 1 K in every flat cell I ran. The weight-20 row is weaker than stated, see D6-s10-05. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes: options pages and notices of a real install; pure production functions
- Class: I5 (docs drift stale against the code); the finder's N-vocabulary-drift is about stage and size words in the roster tools and does not fit
- Seam rule enumerates: no: the rule lists fi.json alone (30 rows); the finding itself says the same sentences stand in strings.json and the other languages

## D6-s10-02: verify, low

- My number: 19 re-run through run_probes.py; 6 of 6 checks of my own are false
- Metric: facts stated in docs/architecture.md that the tree contradicts
- Method: findings.py is not in the tree; the same probes through run_probes.py with its perturbation; h/v2_facts.py: every module imported in its own process with homeassistant blocked, the files that open a client session, the syntax tree of snapshots.py
- Re-run (V1): 19 distinct facts; perturbed: b6.py 18 to 17 (down by one)
- Independent (V2): 6 false of 6 tried: 1 of 109 modules needs Home Assistant; 3 files open client sessions; direct HTTP to Open-Meteo; snapshots.py imports no store; a COP sensor without measured heat reads sensor; the switch row leaves out the hybrid switches
- Attacks: One module carries 4 of the 19: setpoint_check, the only one of 109 modules without a module-level import that fails with Home Assistant blocked; without it 15 are left. Only developers read the page. The wiring probe ends in an error in this export because of a stray ._ file, as the finding says. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes, as facts about the source tree; nothing runs in a house
- Class: I5 (docs drift stale against the code); the finder's N-vocabulary-drift is about stage and size words in the roster tools and does not fit
- Seam rule enumerates: yes for this page (15 rows)

## D6-s10-03: weaken, low

- My number: 5 of 6 combi cells earn 0 kW; the lost credit is worth 0.08 to 1.30 kWh of electricity a plan
- Metric: combi cells (kind x probes, hot-water probe reading, throttling valve) where a real coordinator with a burning fire forecasts no free heat
- Method: findings.py is not in the tree, so the cited command cannot be run; h/v2_wood.py drives HeatPumpOptimizerCoordinator._update_current_state through three cycles, with the finder's perturbation; h/v2_wood_cost.py prices the lost forecast
- Re-run (V1): not by the cited command (findings.py missing); the same 6 cells in my rig give 5
- Independent (V2): 5 of 6; 0 of 6 when the hot-water probe is passed as the pump side (to zero, as stated)
- Attacks: What the house does wrong: with a wood furnace, a combi tank and the detection option on, it plans as if no fire burned. What it costs: the forecast it loses is 2.11 kWh of heat; a 24 h plan then buys 1.00, 1.30 and 0.08 kWh more (1.16, 2.36 and -0.12 SEK) in three weathers. What limits it: the forecast reaches two hours only, and each cycle plans again from the probes' new readings; the missing credit makes the plan heat more, not less, so comfort is not at risk. Opt-in and a particular layout, hence low and not medium. A layered tank with both probes gets its credit; on a uniform or tank-in-tank store the second probe is left unread by design. Null control: separate tanks with a buffer probe earn 1.875 kW in my rig; the finder's 1.143 kW is another fire and demand. The sentence itself is also in D6-s8-01, D6-s9-01 and D6-s10-01. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes: the production coordinator path, called every update; the stub only supplies states
- Class: N-dead-input (the probe is accepted and shown, the detector never gets it)
- Seam rule enumerates: not as written: the command does not exist in the tree; my grid of 5 store kinds x 3 probe sets x 2 valve modes does enumerate it

## D6-s10-05: weaken, low

- My number: plan dip 3.47 K at weight 20, but 2.47 K once the plan is renewed hourly, against 3.30 K at weight 5 and 2.16 K for an on/off thermostat
- Metric: deepest fall of the room under the step's comfort temperature, in one plan and in 24 hourly re-solves on the same model
- Method: findings.py is not in the tree; h/v2_comfort.py, one plan over weight, price, weather, start and zones beside an on/off thermostat of the same house; h/v2_loop.py, receding horizon
- Re-run (V1): not by the cited command (findings.py missing); my single plan gives 3.47 K against the finder's 3.42, perturbed 0.78 against 0.82 (down, as stated)
- Independent (V2): 2.47 K in the loop at weight 20, 3.30 K at weight 5; thermostat 2.16 K
- Attacks: The single plan reproduces: on extreme prices weights 1 to 20 all dip 3.47 K, and a 50 times stronger pull gives 0.78 K. Two attacks reduce it. First, the house never runs one plan to its end: replanned hourly, weight 20 gives 2.47 K (extreme), 1.38 K (typical) and 2.45 K (flat) against 3.30, 2.74 and 3.93 K at weight 5, so 'the same as at weight 5' is not what a household gets. Second, an on/off thermostat in this slab house itself dips 2.16 K in that cold spell, so about 0.3 K of the 2.47 K is the plan's. The help still promises too much on a single plan; the coldest room in the loop is 18.5 degC and the minimum of 17 holds: low. One synthetic house, and a loop whose house is the model itself. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes: HeatPumpOptimizer.optimize with shipped constants, solved again at each interval in a real install
- Class: I5 (docs drift stale against the code); no comfort class fits
- Seam rule enumerates: not as written: the cited command is missing; my grid of 4 weights x 5 price and weather cells covers the property for one house

## D6-s10-06: verify, low

- My number: 4 of 4 wrong counts pass the scan; 0 new failures in the whole script
- Metric: wrong counts of tree-measured sets appended to docs/architecture.md for which the whole of tests/doc_claims.py prints no FAIL line beyond the two the unplanted copy prints
- Method: count_scan.py and optimizer_move.py with their perturbations, in a git checkout of the tree without the ._ files; h/v2_plant.sh, the whole script run on planted pages
- Re-run (V1): 4 missed, perturbed 3 (down by one); optimizer split dS -1.0, 0 when restricted
- Independent (V2): 0 failures beyond the unplanted copy's 2 for 99 sensors, 99 switches, 99 actions and for ninety-nine services; 1 new failure for the control, 99 services (documented=99 measured=18)
- Attacks: Null control: '99 services' must be refused. My unplanted copy already fails 2 of 493 checks, for reasons of the copy (an archive file the export lacks; no merge base for the comment ratchet), so I compare failing checks and not exit codes; the finder's 'exits 0' could not be seen here. The change the suite misses is in docs/architecture.md, not in production code; the gap is in tests/doc_claims.py (_PROSE_COUNT_SHAPES), and the sentence that overstates it is the finding. Second half: moving 55 functions out of optimizer.py reads dS -1.0 WORSENS, moving 21 self-contained ones reads 0 NULL, so 'reads NULL' holds for some splits only. Developers alone meet it: a stale count stays unseen. Taken at load1 1.6 to 12.9, thread_factor 1.00 to 1.03; counts and temperatures, no timing.
- Reachable: yes, as a check run on the repository; nothing runs in a house
- Class: I5 (docs drift stale against the code); the scan itself is near N-structure-blind
- Seam rule enumerates: no: the rule lists every false row of the page (15), not the instruments the page describes

## Miss rate: 30 rows marked true, drawn at random (seed 13) from each ledger

`rows.py sample` draws them. Helpers located the deciding code and I judged each sentence against it; five doubtful rows were settled by a run or by reading the code again (`h/v2_sample.py`, `h/v2_price_weight.py`).

| seat | false or unsupported | rows |
|---|---|---|
| D6-s8 | 0 of 30 | none |
| D6-s9 | 0 of 30 | none |
| D6-s10 | 1 of 30 (3 %) | translations/fi.json#feb814a129 |

Lead, not a finding: fi.json#feb814a129 says every text other than OK, normal or an idle word is stored as a fault code. `fault_log` also takes none, no fault, heating, running and active as no fault. D6-s8 marks the Swedish twin (2a4e479187) false, so the two seats disagree on one statement.

Rows that looked doubtful and held:

- s8 `6dd7871c3b.2`: a higher price weight moves heat to cheaper hours and widens the room's swing. Swing 1.34, 2.02 and 2.46 K at weights 0.2, 1 and 3; in the shoulder profile it hardly moves.
- s9 `05d9ac4fdd`: the reset keeps the topology, and the same description lists what is kept.
- s9 `35908ea61c.1`: the page shows the prompt it sends; the user's own notes are added, and the sentence names them.
- s9 `2ffa72db6e`: the displace is whole entity steps from the baseline; the entity's range can still clip it.

Not checked against code, because none decides them: s8 `5e8f2eab38` (names of Home Assistant's own dashboard buttons), s8 `aa083d8318.1` (what the GCHV registers report), s9 `4d6e2e2381.1` and s9 `00c5d067cd` (outside manuals and project history). For these I took the seats' recorded sources.
