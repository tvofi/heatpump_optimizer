# verify-D6-1, audit round 13

Votes: {'verify': 9, 'unresolved': 1, 'weaken': 4, 'refute': 1}. Counts are exact; load1 0.8 to 2.0, thread_factor 1.0, no timing number is used.

Harnesses, each with its run line: `v_s1.py`, `v_plan_reach.py`, `v_fee.py`, `v_s2.py`, `v_night.py`, `v_figures.cjs`, `v_pictures.py` (with `pictures.tsv`), `draw.py`.

Not run: `release_prs.py`, `release_entry_version.py` (need the repository history); `probes_e.py backup_heater_type` (needs a file of another repository); the reversed redraw for D6-s2-10.

## D6-s1-01: verify, low

- value: 8 of the 9 statements contradicted when driven by the finder's two probe files (5+3); the ninth is the second learner row, one probe covers both
- metric_definition: README statements whose stated value differs from the value production delivers when driven
- method: V1: doc_probes.py and part2_probes.py, then cycle_above, six_more, disinfection_retry and quick_first perturbed. V2: v_s1.py (sweeps) on the disinfection target, the switch retry, the learner defaults and the two notices.
- reproduced: README 5 and 3, exact; perturbed 4, and 2, 2, 2: each moves down as stated
- independent_value: switch on after 0/1/2/3 refusals: update 1/2/never/never (2 calls at most); 6 of 24 set-point pairs write above the chosen temperature; 4 of 4 learner switches off; retired notice titles found 0 times in en.json
- attacks: Learners: all four switches are off by default, no default-on switch exists, and the paragraph has no hedge: stands. Disinfection target: false only where the charge limit is above the chosen temperature (6 of 24 pairs; 0 with limit at or under it), so it is conditional. Retry: a switch that refuses once is on at the second update, one that refuses twice is never on in 30 updates. Consequence: a reader is misinformed; nothing acts wrongly because of the text, so low is right. No thread or timing content (load1 0.8-2.0, thread_factor 1.0).
- reachable: yes: options defaults, options flow and the disinfection switch are ordinary paths; nothing depends on a stub
- class: I5
- seam_rule_enumerates: Nearly: it returns 10 rows, one more than the 9 claimed (the tenth is marked in the ledger as an already known open finding)

## D6-s1-02: verify, low

- value: 18 statements contradicted when driven (14+4)
- metric_definition: docs/configuration.md statements whose stated value differs from the value production delivers when driven
- method: V1: both probe files and the perturbations fee_bound, room_source_stale, capacity_off, hp_feeds_dhw, disinfection_retry_doc. V2: v_s1.py sweeps six of them through other entry points. Observe and the day bit were read in the code.
- reproduced: 14 and 4, exact; perturbed 13 and 3, 3, 3, 3: each moves down as stated
- independent_value: 6 of 6 statements re-driven are contradicted (fee limit, Automatic, room source age 360 min and none, solar split, potable litres, trace text)
- attacks: Fee limit: 20 currencies are not 10 (SEK and EUR are), so a default reader meets a true sentence. Automatic: a switch alone reads on/off, as a switch with set-point does. Solar: the upper share of the solar rise stays 0.6248 at every area ratio, and moves 0.33 to 0.89 under the separate fraction (control). Potable litres: the 12 h end state is identical at 0 and 300 litres. Observe: the power switch is written without any duty-mode test. The most consequential is that one: a user who picks Observe expecting no writes still has the pump switched. It stays low because that is the ordinary plan control and Observe concerns duty control.
- reachable: yes: settings a user can choose; no stub-only path found
- class: I5
- seam_rule_enumerates: No as written: the unescaped slash in docs/configuration ends the awk pattern, and the command stops with an error and 0 rows (rc 2). With the slash escaped the ledger holds the 18 rows

## D6-s1-03: unresolved, low

- value: 1 of 9 statements measured as contradicted; 1 more is inconsistent with the tree; 7 not measured
- metric_definition: RELEASE_NOTES.md sentences contradicted by the tree itself
- method: V1: only the fee_gap probe and its perturbation were run. release_prs.py and release_entry_version.py read merge commits and tags of a full clone; my task forbids comparing with the repository history, I asked the orchestrator and had no answer, so they were NOT run. V2: v_fee.py.
- reproduced: fee_gap 1, perturbed 0; release_prs.py and release_entry_version.py not run (history)
- independent_value: finite plan fees with the entity unreadable: 4 of 4 steps in each of 3 states; published fee None
- attacks: The headline number of the finding (6) rests on a harness I did not run, so I neither confirm nor refute it. Line 326: with the fee entity absent, unavailable or text, 4 of 4 steps still get a finite fee (the fixed part), so a price is formed and the sentence is false. Line 389 names entry versions 1.2 to 1.3 while the tree declares 7.4, which makes a 1.x pair implausible but does not prove 7.2 to 7.3. Consequence: a wrong line in a change log, low.
- reachable: yes for line 326 (an unavailable price sensor is ordinary); the other lines describe development history
- class: I5
- seam_rule_enumerates: Yes: it returns the 9 rows claimed

## D6-s1-04: weaken, low

- value: 33 groups refused, 32 accepted
- metric_definition: largest number of zone groups zone_answers accepts
- method: V1: doc_probes.py, and --perturb group_cap. V2: v_s1.py tries 1 to 40 groups.
- reproduced: 1, perturbed 0
- independent_value: largest accepted count 32
- attacks: The number reproduces. The sentence is not a promise of no limit: it says a house can have as many as it needs, in a paragraph that starts "Split a house into a few zone groups". No ordinary house needs a 33rd group, so no reader meets the contradiction. I keep it as a wording note at most; the register has nothing below low.
- reachable: only by a user who defines 33 groups
- class: I5
- seam_rule_enumerates: Yes: 1 row

## D6-s1-05: refute, low

- value: plan change 0.000 in cost, energy and room temperature for one zone without a valve
- metric_definition: change of the optimizer's plan when the tank's cooling rate goes from 0 to 1, no mixing valve, one zone and two
- method: V1: doc_probes.py, and --perturb zones_only. V2: v_plan_reach.py runs coordinator, solve record and HeatPumpOptimizer.optimize, the path a house gets.
- reproduced: 1, perturbed 0
- independent_value: one zone: +0.000 cost, +0.000 kWh, +0.000 K, no buffer trajectory; two zones: buffer end 41.37 to 29.53 C
- attacks: The finder calls ThermalModel.simulate_trajectory directly, where the loss is the same with one zone and two (11.654 K; I see the same in v_s1.py). In the plan, the buffer is carried only where mixing_valve.buffer_modelled(two_zone, mode) holds: two zones, or a throttling valve. With one zone and no valve the plan has no buffer trajectory at all, and the loss changes nothing. With two zones and no valve the buffer ends at 29.5 instead of 41.4 C and the plan moves (+0.003 in cost, +0.005 kWh). Control: one zone WITH a valve moves by +0.667, so the harness can see an effect, and the sentence is shown only for the layout without a valve. The sentence is therefore right about what is modelled for the house. Following the proposed fix would put a false statement on the page.
- reachable: the finder's number is reached only by calling the model kernel directly; the production plan does not reach it
- class: I5 would be the class if it stood
- seam_rule_enumerates: No as written: same unescaped slash, awk stops with an error and 0 rows; the ledger holds 11 rows of one sentence

## D6-s2-01: weaken, low

- value: 2 switch-on writes in 10 updates; a switch refusing twice is never on in 30 updates
- metric_definition: update at which the disinfection switch is on, when the service refuses the first n calls
- method: V1: disinfection_retries, all four probe files (292 RESULT lines, equal to the recorded ones) and the perturbation. V2: v_s1.py (refusals), v_s2.py texts. V3: I read all 92 sentences against the stated truth.
- reproduced: 2, perturbed 10: moves up as stated
- independent_value: never on after 2 refusals (2 calls in 30 updates); 0 short labels read "House and heating system"; no setting names an internal-gains value
- attacks: The disinfection part stands. NOT run: probes_e.py backup_heater_type needs controls.yaml of another repository that is not on this box, so "value 5 is Boiler only" is unconfirmed; nothing in the tree carries that label. The count of 92 mixes kinds: by my reading about 27 of the 92 are true in the ordinary case and fail only in a corner, or are wording or label taste (for example the example that parses, "most effective knob", a label "Active", three the finder marks minor), and several facts are counted two to four times. About 65 are plain contradictions; that split is a reading, not a measurement. Medium is not earned: the house does nothing wrong because of any text. The worst case is a user who trusts that a refused disinfection start heals itself, and the next cycle tries again. The settings with no effect or a wrong code path belong to the code dimensions.
- reachable: yes: shown in options, notices and actions
- class: I5
- seam_rule_enumerates: No. The rule is the same for all ten s2 findings and returns all 180 false or stale rows of the ledger; 150 of them are this file's (92 distinct sentences)

## D6-s2-02: weaken, low

- value: 58.0 percent dark
- metric_definition: percent of pixels with luminance under 40 in a browser screenshot of the figure shown 800 px wide through an img element
- method: V1: black_figure.cjs, and --fix. V2: v_figures.cjs over every tracked SVG, drawn the way a page embeds it.
- reproduced: 58.1, with --fix 0.0
- independent_value: 58.0, siblings 0.6 and 0.6; with the style block 0.6
- attacks: Stands: among the light figures this one alone is dark (its two siblings are at 0.6; the other dark ones are dark by design), and with the sibling's style block it falls to 0.6. An inline view with the card's styles would hide it, but docs/dashboard-card.md embeds the file as an image. Severity: one unreadable diagram on one page, with a full description in its alternative text; no one sets a house wrongly by it. Low, not medium.
- reachable: yes: the page is part of the published documentation
- class: none fits; nearest I5
- seam_rule_enumerates: No. The rule is the same for all ten s2 findings and returns all 180 false or stale rows of the ledger; 1 of them is this file

## D6-s2-03: verify, low

- value: 3 of 6 quoted setup pictures stale; 10 files in all
- metric_definition: sentences transcribed from a picture that are absent, normalised, from the texts the integration ships
- method: V1: stale_setup_screens, stale_other_pictures, stale_screenshot. V2: the six pictures were transcribed without sight of the sources (130 lines, pictures.tsv) and looked up by v_pictures.py; I read 07 and the how-it-works picture (PNG and a drawn SVG) myself.
- reproduced: 3, perturbed 0
- independent_value: 4 of 6 setup and option pictures hold sentences that are gone; 4 of 4 how-it-works files show the old price text
- attacks: 02, 04, 06 and 07 each show sentences that are gone (3, 3, 5 and 2; in 06 three of the five are only filled-in placeholders, so 2). My lookup finds none gone in 08 and in options-hot-water-by-day: for those the fault is one reworded line under a tank and one sentence the page has since gained, as the finder says; minor. The four how-it-works pictures read "Tibber + learned prior" and the generator now writes "Tibber or price entity". 07 tells a reader that the maximum is as firm as the minimum, which is no longer so; the page itself shows the right text when the user fills it in.
- reachable: yes: README and docs/setup.md embed them
- class: I5
- seam_rule_enumerates: No. The rule is the same for all ten s2 findings and returns all 180 false or stale rows of the ledger; 10 of them are these files

## D6-s2-04: verify, medium

- value: 11.8 kW offered, 4.8 kW free
- metric_definition: house loads (2 to 12 kW, pump 2 kW) at which the sensor without a house meter is at or above the blueprint's start line (5 kW) while the true room is under its stop line (2 kW)
- method: V1: headroom probe, perturbation included. V2: v_s2.py sweeps house load and fuse size.
- reproduced: 11.8, with a 9 kW house meter 4.8
- independent_value: start offered although under the stop line: 3, 1 and 0 of 11 loads at 16, 20 and 25 A; overstatement up to 10.0 kW
- attacks: What the house does wrong: with a main fuse set and no house meter, the charger is started while the rest of the house already uses the fuse, and it does not stop, because the sensor keeps reporting only the pump. How often: 3 of 11 loads at 16 A, 1 of 11 at 20 A, 0 at 25 A under this strict line; the room is overstated by everything else the house draws at every load. What stops it: the sensor is disabled by default, docs/automations.md says that without a whole-house meter it sees only the pump, and an attribute names the source; the blueprint, which is what the user imports, mentions none of it (0 matches) and its condition does not read the attribute. The end is a blown main fuse, not a fire, so medium and not high. The off-season half reproduces (available 0, in season 1).
- reachable: yes: needs a main fuse setting, the sensor enabled and no house meter; the code path is the coordinator's own
- class: I5
- seam_rule_enumerates: No. The rule is the same for all ten s2 findings and returns all 180 false or stale rows of the ledger; 2 of them are this file

## D6-s2-05: verify, low

- value: 1 receipt and 1 alert that contradict themselves
- metric_definition: producible receipts naming a saving they do not state; room temperatures at which one alert says both below the minimum and above the floor
- method: V1: notification_texts with jinja2 (control 0). V2: v_s2.py receipt renders every combination the ledger can produce, without the finder's patch of saving_includes_wood; v_night.py drives idle_codes and _comfort over a temperature grid.
- reproduced: 1, control 0; alert 1
- independent_value: 2 of 8 producible receipts; 6 temperatures at night, 0 by day
- attacks: I tried to show that the alert cannot occur, since coasting needs the room 0.15 K above the floor. It can: at night the plan holds 0.5 K under the minimum while the alert compares with the day minimum, so 18.70 to 18.95 C gives both statements (6 grid points; 0 with the day floor). ledger.py states no saving exactly where it writes not_counted, so the wood sentence can never be right. The other four statements were reproduced only as far as the finder's probes go (no entry_id filter: 0). Consequence: a confusing message.
- reachable: yes: a wood house with no wood price gets it monthly; the night alert needs the plan to coast under the day minimum
- class: I5; the night alert is nearer P2 (one floor decided twice)
- seam_rule_enumerates: No. The rule is the same for all ten s2 findings and returns all 180 false or stale rows of the ledger; 6 of them are this file

## D6-s2-06: verify, low

- value: 2 notifications across one reload
- metric_definition: notifications for one override held across n reloads, and for a replacement with the same expiry
- method: V1: probe_blueprints.py and --fix, with jinja2 and pyyaml added. V2: v_s2.py replay, my own state sequences through the blueprint's conditions.
- reproduced: 2, with --fix 1; same expiry 1 (no second message)
- independent_value: 1, 2, 3 and 4 messages at 0, 1, 2 and 3 reloads; 0 messages for a replacement with the same expiry
- attacks: Home Assistant itself is not installed here, so the trigger is replayed by its documented rule (the attribute differs). The override is stored and restored, so it does survive a reload, which makes the repeat real. A replacement with the same expiry needs an explicit equal expiry: the default is 20 h from the call, so that half is rare. The repeat is one extra message per restart.
- reachable: yes: any restart while a manual plan is pinned
- class: I5; nearest mechanism N-restart
- seam_rule_enumerates: No. The rule is the same for all ten s2 findings and returns all 180 false or stale rows of the ledger; 2 of them are this file

## D6-s2-07: verify, low

- value: 3 follow-ups in one day
- metric_definition: follow-ups per day over 2000 simulated days of 24 replans with a drifting window; follow-ups for a window that was announced, gone and back
- method: V1: probe_blueprints.py and --fix. V2: v_s2.py replay.
- reproduced: 3, with --fix 1; reappearing window 1, and still 1 with --fix
- independent_value: 0 to 8 follow-ups a day; 1 for a window seen, gone and back
- attacks: The input text says "send one more notification when a replan brings a cheaper window", which can be read as one per replan, and the blueprint's own description says "a follow-up"; on that reading the count of three is as written. What stands on any reading: a window already announced is announced again after one plan without it, against "a window already announced sends nothing". The drift in my simulation is invented, so its distribution shows that several follow-ups are possible, not how often a house gets them.
- reachable: yes: each needs a new window that does not overlap the previous plan
- class: I5
- seam_rule_enumerates: No. The rule is the same for all ten s2 findings and returns all 180 false or stale rows of the ledger; 3 of them are this file

## D6-s2-08: verify, low

- value: 3 of 3 prices outside the form accepted by the action
- metric_definition: currencies in which the options page allows a wood price above the action form's 10000
- method: V1: service_wood_price, perturbation included. V2: v_s2.py price over the currency table.
- reproduced: 3, perturbed 0
- independent_value: 20 currencies allow more on the options page than in the form; SEK and EUR equal
- attacks: In SEK and EUR the options page stops at 10000 too, so most users never meet it. In 20 currencies with large units the form is below the ordinary price (HUF 30000 is accepted by the action). The YAML mode of the action still takes it, so nothing is blocked outright. A price of 0 is a corner. The head comment about translations is a comment for developers; I did not measure it, since it concerns Home Assistant.
- reachable: yes: the action form in Home Assistant
- class: P8 (a currency resolved differently on two surfaces)
- seam_rule_enumerates: No. The rule is the same for all ten s2 findings and returns all 180 false or stale rows of the ledger; 2 of them are this file

## D6-s2-09: weaken, low

- value: 37.6 C with a 1 kW pump; 45.3 C with a sized pump at any price
- metric_definition: lowest planned tank temperature inside the 17-22 frame (minimum 45 C) with an 8 kW pump while the price rises 1, 5 and 50 times before and in the frame
- method: V1: soft_floors. V2: v_s2.py floors: price spike and pump size.
- reproduced: 37.6, with 9 kW 45.0
- independent_value: 45.31 at 1, 5 and 50 times the price; 44.96 to 45.29 for 1 to 5 kW in a milder case
- attacks: The number reproduces, in a house the pump cannot heat (1 kW at -15 C: the room falls to 8 C). That is a limit of the machine, which no plan can promise away. Where the pump can do it, the minimum holds at 45.31 C even at 50 times the price, so the price never buys a breach. A 1 kW pump in a mild case still gives 45.28. "Subject to comfort floor" in the README picture is the usual word in an optimisation sketch. What is left is that "guaranteed" has no "if the pump can".
- reachable: only with a pump too small for the load
- class: I5
- seam_rule_enumerates: No. The rule is the same for all ten s2 findings and returns all 180 false or stale rows of the ledger; 2 of them are these files

## D6-s2-10: verify, low

- value: solar painted on top of the price at every shared point
- metric_definition: points of the drawn chart where both areas are painted, by which one is on top; records of 40 days per lead bucket after which the band narrows somewhere
- method: V1: solar_paint_order, band_width_by_lead and its perturbation. V2: v_figures.cjs (elementsFromPoint in Chromium), v_s2.py band. I did not redraw the figure with the reversed card: the finder's perturbation of the first half was not run.
- reproduced: 1; band 2.0 K at 1 h and 0.4 K at 24 h, 4 narrowing steps, 0 with the running maximum
- independent_value: 5056 of 5056 points; 48 of 50 and 10 of 50 records
- attacks: Solar is on top at 5056 of 5056 shared points, but its area is 10 percent opaque, so a reader sees both curves and is hardly misled. Band: with an equal error at every lead it narrows somewhere in 48 of 50 random records, and even with an error that grows with lead in 10 of 50, so "widens with lead time" describes the usual trend and not a property. Two captions, no consequence beyond that.
- reachable: yes: docs pictures
- class: I5
- seam_rule_enumerates: No. The rule is the same for all ten s2 findings and returns all 180 false or stale rows of the ledger; 2 of them are this file

## Miss rate of the `true` rows (30 drawn per ledger, seed 13, `draw.py`)

How: helpers found each sentence and the code that decides it; I judged each row on those lines. Rows: `draw-s1.tsv`, `draw-s2.tsv`.

- **D6-s1: 0 of 30 false; 6 of 30 not decidable here.** The six are release notes that only the repository history decides, which I did not open: 8f1c8e6fbb, 4ec5d38ab9.8, 3cd6b0a13e, 1ce6fe35ce, 091f3ab3ff, 9e7c2b505b.6. So the rate is 0 of the 24 I could decide.
- **D6-s2: 0 of 30 false in the ordinary case; 1 of 30 false in a corner.**
  - Corner: strings.json#31b0cbba89, "It is placed in the cheapest hour before each deadline". Where the tank cannot reach the temperature before the deadline, or off windows cover the whole stretch, `dhw_planner.py` (505-528) and `dhw_charges.py` (226-240) place it after the deadline or at the first step. By the measure this finder used for other sentences it would count as false.
  - pages.json#16a6f3ae6a, a page digest, was re-run: `HPO_PAGES_OUT=<dir> node tests/card_browser.mjs` passed, and the live page gives the same value (tile-light and tile-dark).

## Leads (not findings)

- strings.json#31b0cbba89, as above.
- Grid fee entity: `_fee_series` and `_current_grid_fee` took a reading of 999 as it was (`v_fee.py`), while RELEASE_NOTES line 326 speaks of a value out of range. I did not trace whether a check before them refuses it.
