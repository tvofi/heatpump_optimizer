# verify-D6-2

Tree: audit-r13-baseline, version 12.0.0. Counts, not timings; load1 and thread_factor are quoted where a run printed them.

## D6-s3-01: verify (low)

- Number: 26 of 28 sentences stand
- Metric: distinct en.json sentences untrue in at least one state production can reach
- Method: V1: ui_claims.py as its header says (load1 2.54, thread_factor 1.000). V2: v_s3_01_en.py and v_s3_01_more.py, real coordinator, optimizer and set-up evidence, no deciding function patched (the reset check only records the calls of _apply_split), for 13 of the sentences; the other sentences were judged by reading the deciding code beside the whole string.
- V1 reproduced: 28 (perturbed 26); tolerance exact
- V2 independent: 11 of the 12 sentences that ran in v_s3_01_en.py are untrue in some state (the legionella one was inconclusive there), legionella confirmed in v_s3_01_more.py: 12 confirmed, 1 (holiday) refuted
- Attacks: Base 28, perturbed 26, direction as stated. Sentence by sentence: (1) 'Same grammar as the ordinary windows' falls: the holiday field takes every spec the ordinary one takes (0 of 4 refused), and the same string says it is used 'instead of weekday/weekend', so reading it flat is what the text says. (2) 'and was restarted' is a quibble: the killed worker starts again with the next job. (3) 'On its own the learned offset is recorded only' stands, but not on the finder's state: at -5 C and 4 K the written target is 35.0 C with and without the offset, because FLOW_HOLD_C 35 is a floor; it moves only at a large offset (5 of 20 cells, 15 K among them, clamp 15 K). (4) The legionella sentence was probed on a placement helper only; the whole optimizer confirms it: with one free quarter-hour in every two hours it still plans a cycle (1 step, hottest 58.5 C). (5) The combi probe passes no plan and no fallback, which is what the live wood-mix call passes: 6 of 6 states give None. (6) Register 711 = 1 (no day bit) is a value no evidence shows a pump sending. Duplicates: the tile, buffer-rate and automatic-modulation sentences are D6-s6-02's (3), (2) and (5); the 'publishes no today/tomorrow series' sentence is the same fault as D6-s3-02. No house does anything wrong: the reader is misinformed.
- Reachable: yes, for the 26: options pages, services, repair notices; the offset one only at a large learned offset
- Class: I5
- seam_rule: no: the grep lists the 46 false rows this seat recorded in en.json (38 of them this finding's, 8 D6-s3-05's), not the sentences of the phenomenon; the same sentences in strings.json and five translations are not listed

## D6-s3-02: verify (low)

- Number: 5 of 5 all-rows-dropped cases misattributed
- Metric: ways a published raw_today can lose every row for which the returned failure says the entity published none
- Method: V1: ui_claims.py. V2: v_s3_02_price.py: 5 causes of an empty result, two controls.
- V1 reproduced: 1 (perturbed 0)
- V2 independent: 5 of 5, controls 0
- Attacks: Base 1, perturbed 0. Own cases (implausible, null, NaN, unreadable starts, unknown value key): 5 of 5 say 'published no today/tomorrow series'. Controls: an absent attribute says it rightly; one good row among 23 bad returns prices. Real Home Assistant: a price sensor with null rows, or one in a unit that makes each row exceed the bound, meets it; the repair notice then sends the household to look for a missing attribute. The dropped-rows warning in the log tells the truth beside it for the implausible case. The null and unknown-key cases log nothing else here. Same fault as the 'price entity publishes no today/tomorrow series' sentence of D6-s3-01.
- Reachable: yes: attributes of a real price entity, no stub in the path
- Class: I5
- seam_rule: no: the grep lists 2 ledger rows of price_model.py for one sentence, raised at two return statements (lines 970 and 976) of which only the second is wrong

## D6-s3-03: refute (none)

- Number: 0 of 1488 logged calls misstated in the states a plan has
- Metric: logged calls of _tighten_buffer_caps whose count differs from the caps lowered
- Method: V1: ui_claims.py. V2: v_s3_03_caps.py: whole solves with a throttling valve, nothing mocked; v_s3_03_property.py: 1500 random refusals through the real function, model, weather and plan, seed 13.
- V1 reproduced: 1 (perturbed 0)
- V2 independent: 0 of 9 logged calls in 72 whole solves; 0 of 1488 in the property check; wide grid: 288 solves, 122 logged calls, 0 misstated, 0 refused steps above their cap
- Attacks: The finder's number reproduces, but on a state no solved plan was seen in: its probe gives a schedule of 1.0 kW beside caps of 0.1 kW and mocks _taken_kw to 1.0. A cap is lowered to 0.999 of what the tank took, which is never above the step's power, so whenever the step respects its cap every refused step's cap is lowered and the count is right. Executed: with each step at or under its cap 0 of 1488 logged calls are wrong; with steps above their cap, the finder's state, 1124 of 1164 are. Whole solves: 72 solves, 9 logged calls, 0 misstated, 0 refused steps above their cap; wide grid: 288 solves, 122 logged calls, 0 misstated, 0 refused steps above their cap. Not separated: an input that makes the solver return a step above its cap would bring the finder's state about; none was met. The line is at debug level, so no household sees it by default.
- Reachable: not met: 0 refused steps above their cap
- Class: I5 if it stood
- seam_rule: the grep lists the one sentence of optimizer.py

## D6-s3-04: verify (low)

- Number: 2 of 2 sentences
- Metric: (1) whether the generated orchestrator SKILL.md changes when the source its header names is edited; (2) generated Antigravity lines that the platform file does not hold
- Method: V1: ui_claims.py. V2: v_s3_04_agy.py: an edit put into every paragraph of each candidate source in turn.
- V1 reproduced: 2 (perturbed 1)
- V2 independent: named source changes the skill 0 of 1, platform file 1 of 1; 1 line from elsewhere
- Attacks: Base 2, perturbed 1, direction as stated. An edit to orchestrator.md leaves SKILL.md the same, an edit to platform_antigravity.md changes it. Of two generated lines my text match did not find in the platform file, one is only its {plugin_root} filled in; the other, in skills/hpo-policy-rules/SKILL.md, comes from render_policy_rules_skill. Consequence: a maintainer edits the wrong file and sees nothing change; no household meets it.
- Reachable: developer tool, no Home Assistant path
- Class: I5
- seam_rule: yes for this file: the grep lists both sentences, as recorded rows

## D6-s3-05: verify (low)

- Number: 4 of 4 sentences; the command gives 5, not 4
- Metric: distinct advice sentences of en.json that the model, the other text for the same parameter, or a sweep contradicts
- Method: V1: more_claims.py as its header says (load1 6.18, thread_factor 1.004), then the four names with --perturb. V2: v_s3_05_advice.py.
- V1 reproduced: 5 by the stated command; 4 for the four named (perturbed 2)
- V2 independent: 12 of 12 newer houses under the default; 2 figures for one glazing; strongest in 1 of 6 cells; one sheet at 4.48
- Attacks: The stated command does not give the stated number: it prints false_en_json=5. The fifth is the check 'combi' ('In hard cold a tank that also heats the house can stay too cool'), FALSE here in the full run and alone. The finder's more_claims.log carries no line for it and says its 4 is the sum of three part runs. The fifth is not part of the claim and I give it no verdict. The four named sentences reproduce; perturbed 2 of them stand, as stated. Own numbers: the default 0.150 kW/K (1.07 W/K per m2) is above the building table in 12 of 12 era and structure pairs from 1980 on; en.json gives 0.3 and 0.6 for triple glazing; doubling comfort_weight moves the plan most in 1 of 6 cells, against doubling price_weight or one degree of target. COP: the field is the COP at 7 C air and 35 C water, and the one sheet with that point in my own search gives 4.48; the finder's nine figures come from search results and no file in the tree holds them, so this sentence rests on outside data. Advice only: no house acts on it unless its owner keeps a default or types a figure from it; a loss default too high for a new house is then corrected by the heat-loss learner.
- Reachable: yes: setup wizard and options pages
- Class: I5
- seam_rule: no: it lists the 8 ledger rows decided by more_claims.py, which is the finder's own file name, not the phenomenon

## D6-s4-01: verify (low)

- Number: 92 of 110 sentences (15 of 18 keys in six languages, and the 2 German ones)
- Metric: card sentences (key x language) the card prints while the production state it prints them for contradicts them
- Method: V1: refuted_total.mjs as its header says (load1 2.54). V2: v_s4_card.mjs with v_s4_states.py: reason codes, energy drivers and ledger months over grids, 9 of the texts.
- V1 reproduced: 110 (perturbed 1)
- V2 independent: 7 keys contradicted in some state of my own grids, plus the German pair; the other 8 standing keys rest on the re-run probes and my reading of text and code
- Attacks: Base 110, perturbed 1, as stated. 18 do not stand: boost.block_sub and block_sub_nodhw (12) are printed with 'Cooling continues: no heat pump on/off switch is configured' on the same row, so the card corrects itself; score.reason_cop_unmeasurable (6) is printed only when there is no grade, and the probe counts it on an install that has one. Own grids: energy drives toward running at a positive price in 2 of 12 cells (surplus with a negative export price); an upward jump of 50 or 500 kWh is called a rollover while a falling counter is a reset; the experiment refusal says the draw departed from the ask at a draw equal to it; an open window reads 'until its inputs are usable again'; a COP sensor with no heat reading is graded; a wood month with one of four hours unpriced says 'the saving includes' beside no saving; the receipt's saving is 2 where spot and fee give 4. German: two results name a button 'Übernehmen' that reads 'Anwenden'. The count multiplies each key by six languages: 15 faults and one German one. Nothing the house does changes.
- Reachable: yes: states emitted by production code; the card shows them in a real dashboard
- Class: I5, not 'new': text that is false of the code
- seam_rule: no: the awk lists 120 rows, the 110 and 10 more, and only what this seat judged false

## D6-s6-01: verify (low)

- Number: 5 of 5 mechanisms
- Metric: mechanisms stated in how-it-works.md whose figure or method differs from the production value
- Method: V1: h_false_rows.py how, and each sub-harness alone. V2: v_s6_docs_de.py: the production function or constant read directly.
- V1 reproduced: 5 (perturbed 0)
- V2 independent: 5 of 5: 168 h; 0.1 against 0.5 kW; 5, 5, 5 days; 7 days; 25 h
- Attacks: Base 5, perturbed 0. Own numbers: the retry after a stall is 168 h against 24 h after a shortfall, and en.json's overdue notice already says 'after a whole interval where the tank stopped warming', so the page also contradicts the product; production arms an experiment at one place and always with a plant, so the slab fit runs (prior 0.1 kW, text 0.5), and the sub-harness's two singular-matrix errors touch the fit's result, not which fit is entered; the snapshot alarm takes 5 days at a bias of 0.6, 2 and 10 K alike, which no CUSUM would; the lead is 25 h at an estimate of 24 h. The fuse one is the weakest: the advisor's verdict is keyed by month, and it is its question that repeats every 7 days. The stall sentence has a consequence if believed: a household waits a day for a cycle that comes after a week. Behind a real probe only; without one both cases wait the interval.
- Reachable: yes: reader's page; each path runs in real Home Assistant
- Class: I5
- seam_rule: no: the rule is a sentence, not a command; nothing to run

## D6-s6-02: verify (low)

- Number: 5 of 5 sentences
- Metric: behaviours stated in de.json that the production function does not show in some reachable state
- Method: V1: h_false_rows.py de, and each sub-harness alone. V2: v_s6_docs_de.py, and v_s3_01_en.py for the tile and the modulation.
- V1 reproduced: 5 (perturbed 0)
- V2 independent: title wrong at 1 of 2 raised ends; 3 of 4 modes; 13 of 48 solves; 3 of 5 targets; 1 of 2 wirings
- Attacks: Base 5, perturbed 0. Own numbers: the notice is raised at 0.3x and at 3.0x, and the German title says 'nicht so viel' for both; the English, Swedish, Finnish, Norwegian and Danish titles do not; 3 of the 4 selectable valve modes throttle and never learn the rate; 13 of 48 solves in a day take no tile; an entered target of 18, 20 or 22 is written while the recommendation reads 23; a switch alone counts as on/off. The valve one is the weakest: the written value is the target the owner entered. (2), (3) and (5) are the same faults as in D6-s3-01; only the title is German alone.
- Reachable: yes: German installs
- Class: I5
- seam_rule: no: the rule is a sentence, not a command; nothing to run

## Miss rate of the finders' ledgers (30 rows with verdict `true` each, seed 13)

Draw: `draw_rows.py`; sentences: `draw_text.py`. Each sentence was read beside the code it describes.

| seat | false or unsupported of 30 | rows |
|---|---|---|
| D6-s3 | 0 | none |
| D6-s4 | 2 | s4-14 and s4-18 (one sentence in German and Danish) |
| D6-s6 | 2 | s6-25, s6-29 |

Leads, not findings:
- s4-14, s4-18: "the model's expected error, which grows the further ahead it goes". `AccuracyTracker.sigma` answers with the nearest measured bucket, flat between and past the buckets; a record of 0.3, 0.6, 0.4 at 1, 6, 24 h narrows (`draw_sigma.py`). The Danish and German rows are judged from the sentence; the other languages were not drawn.
- s6-25: "the legionella cycle was due {overdue_days} day(s) ago". More than half a day too high at 84 of the hours 1 to 168; its English twin is one of D6-s3-01's false sentences, so the two seats disagree.
- s6-29: how-it-works.md line 1200, an unavailable entity and a reading past its age limit "mean no evidence". For the mode entity `pump_signals.py` lines 564-575 then take the last good mode as observed until it is too old. Judged by reading, not executed.
- Evidence quality: many `true` rows cite a line that does not decide the sentence (s6-3 a slider, s6-7 a field name). Not counted as misses, because the sentence holds.
