# D6.M2 catch-up, round 12: verifier's report

Input head `12b16f091076e5a72f3bdf32e3d9f4179a4f9893`, baseline `d8af6f3341834f62e33cd4fb592d1e2929ca4a17`, main `0bd38e01a5251f362eaae2743c6cb3df727f6787`.
**31 verified, 2 weakened, 0 refuted.** All 33 hold at main.

## What the judge should know first

- **D6-s5-82: the finder's lease check is void.** It gives `needs_lease` a script name where the function wants a scope file, so it answers `lease` for every script. The claim holds on my own number.
- **D6-s6-81 and D6-s6-82 are D6-s6-05 of this round; D6-s7-81 is D6-s7-25.** D6-s1-81, s1-90, s1-92, s2-84 and s7-82 are open issues #4439, #4522, #4367, #4444 and #4539; most of s1-89 is #4521.
- **D6-s4-81 is stronger than reported**: the default install already gets a recommendation that does not cover its heaviest draw.
- **D6-s2-83 is worse at main**: the finder's count is 14 there, 7 at the baseline.
- Weakened to low: D6-s1-93 and D6-s2-81.

## Method

Every finder harness was re-run on both trees, with and without `--perturb`. All values matched the report exactly, and every perturbation moved in the stated direction. At main only D6-s2-83 differs (14, and 7 when perturbed). I then measured each finding with `harness/verify.py` and `harness/verify_card.mjs`, which import none of the finder's code but share the repository's test builders. Both give the same RESULT values at main, apart from load and timing. The perturbations of D6-s1-91, s5-81 to s5-83, s6-83, s7-81 and s7-82 install the documented value or edit the compared text; they show that the harness reacts, not that a fix would work.

To run: copy `harness/` to `dev/audit/rounds/round12/D6/verify-catchup-m2/` in an export of either tree, then use the command in each header.

## Not measured my own way

The ceiling-probe length (s1-88), the non-admin hint (s1-96), three labels of s6-83, and every item the finder marks "by run.py only". The finder's 4 leads, 7 non-findings and coverage counts were not verified.

## Votes

### D6-s1-81: verify, medium

- Kind and owner: production, `custom_components/heatpump_optimizer/grid_fee.py`
- Finder's number, re-run: 4 -> 0
- My number: 12 of 42 (verify.py fee_rules)
- My metric: ordered pairs of 7 individually valid rules, one per line, that parse_rules refuses
- Attacks: Predicted the count from the mechanism (first rule ends in a digit, next begins with one): 12, exactly. ';' without a space fails the same 12. Null ', ': 0. Reachable: options page and stored text.
- Duplicates: same as #4439; also judged duplicate of it in this round's late D6 seats
- Still true at main: yes

Carry: #4439

### D6-s1-82: verify, medium

- Kind and owner: production, `custom_components/heatpump_optimizer/coordinator.py`
- Finder's number, re-run: 0.5 -> 1.0
- My number: 0.729 after 3 h (lag)
- My metric: effective displace after 3 h at a constant command, delivered over the documented closed form, 30 min interval
- Attacks: Several cycles instead of one: 0.729 at 30 min, 0.438 at 60 min, null 15 min 1.000. Reach: the Effective Displace sensor and its attributes are wrong; I did not find the solver reading it, so medium is the ceiling.
- Duplicates: none (R11 D16-s2-01 is a different mechanism)
- Still true at main: yes

Carry: R12-SEAM-actuation-step

### D6-s1-83: verify, medium

- Kind and owner: production, `custom_components/heatpump_optimizer/coordinator.py`
- Finder's number, re-run: 5 -> 0
- My number: 4 (snapshot); the finder's fifth is the hot-water approach, which shares the duty_switch store
- My metric: learned quantities a fresh coordinator lacks after applying a trained one's snapshot
- Attacks: Different definition: the snapshot goes through JSON onto a new coordinator. duty_switch and room_source have no payload key; cop_baseline_measured is in the payload and is not applied. Null: heat-loss scale carried.
- Duplicates: near #4444 (the reset, not the snapshot)
- Still true at main: yes

Carry: R12-SEAM-learners-admission

### D6-s1-84: verify, medium

- Kind and owner: production, `docs/configuration.md`
- Finder's number, re-run: 9 -> 1
- My number: 0 actuators written (ha_stop_writes); unload on the same plant writes 7
- My metric: distinct actuators receiving a service call after a Home Assistant stop
- Attacks: Checked that the stub's stop is not the cause: in the released Home Assistant 2026.11.0 wheel, ConfigEntry.async_shutdown only cancels the setup retry, so a stop does not unload. The perturbation changes the harness's stop, not production, and proves only that a restore would be seen.
- Duplicates: none
- Still true at main: yes
- Note: Owner choice remains: restore on stop, or correct the pages. README.md:1310 already says the pump stays as last told.

Carry: R12-SEAM-actuation-release

### D6-s1-85: verify, low

- Kind and owner: production, `README.md`
- Finder's number, re-run: 10 -> 1
- My number: 8 (removal)
- My metric: distinct actuators written by unload plus removal in one scenario
- Attacks: One scenario instead of one per actuator, so mode select and disinfection switch are not moved in mine; 8 of the finder's 10 are independently confirmed, 5 of them not a heat curve.
- Duplicates: none
- Still true at main: yes

Carry: R12-TEXT-docs-mechanics

### D6-s1-86: verify, medium

- Kind and owner: production, `docs/how-it-works.md`
- Finder's number, re-run: 5.0 -> 3.68 kW
- My number: 16 steps over the ceiling, max 5.0 kW (fuse)
- My metric: plan steps above the entered 16 A single-phase ceiling with the guard at its default
- Attacks: Null, guard on: 0 steps, 3.68 kW. DEFAULT_FUSE_GUARD_ENABLED is False. Medium stands: configuration.md says 0 A keeps the guard dormant, which reads as if a value arms it.
- Duplicates: none
- Still true at main: yes

Carry: R12-TEXT-docs-mechanics

### D6-s1-87: verify, low

- Kind and owner: production, `docs/how-it-works.md`
- Finder's number, re-run: seven rows reproduced, each moved
- My number: how_fire 0 (2 and 2); how_floor 64 %; how_steps 4 at 60 min; how_starts 7 (one zone 5); how_sun 0 of 96 steps; how_price first above 3.0 at a 3.3x hour; how_window 4 of 9
- My metric: one per sentence, see the docstrings
- Attacks: Fire: other evidence (buffer tank), same 2 and 2. Floor: other minimum and draws, 64 % against 80 with no window. Steps: 60 min gives 4. Price: a one-hour peak of 5x already serves 3.17, so 9.47 needs an extreme day but the breach does not. Sensor: null without a forecast 96 of 96.
- Duplicates: the start-profile row is in #4371; the rest none
- Still true at main: yes

Carry: R12-TEXT-docs-mechanics

### D6-s1-88: verify, medium

- Kind and owner: production, `custom_components/heatpump_optimizer/coordinator.py`
- Finder's number, re-run: 1 / 3 / 5 -> 0 / 0 / 0
- My number: 95 min (interval_learner); 2 levels at 60 min, 1 at 120 min (interval_sweep)
- My metric: smallest tested interval with no house sample in 12 h; distinct power levels held
- Attacks: The finder shows only 120 min; the learner is dead from just above 90 min (7 samples at 90, 0 at 95, 100 and 120), so a quarter of the allowed range. Sweep with another band: 4 levels at 30 min, 2 at 60, 1 at 120. I did not re-measure the probe length my own way; the finder's rerun gives 5.
- Duplicates: none
- Still true at main: yes

Carry: R12-SEAM-learners-sysid

### D6-s1-89: verify, low

- Kind and owner: production, `docs/configuration.md`
- Finder's number, re-run: 54 -> 0; 30 -> 35
- My number: 42 (steps_rows); 32 under a 32 C ceiling (hold)
- My metric: rows whose exact label matches a field rendered as a box with step any; degC asked by the fallback hold
- Attacks: My matcher is stricter: 42 box, 16 slider, 18 rows not matched by exact label, so 42 to 60 and 54 lies inside. Hold driven through _flow_target: 32 under 32, 35 under 45, and 35 only when there is no curve, which happens at 0 of 81 outdoor temperatures.
- Duplicates: the 54 rows are #4521; the hold sentence is new
- Still true at main: yes
- Note: Add the hold sentence (line 789) to #4521's fix. The three lines named 'by run.py only' were not re-measured by me.

Carry: #4521

### D6-s1-90: verify, low

- Kind and owner: production, `docs/heat-curve.md`
- Finder's number, re-run: 1 -> 0
- My number: 20 K above the documented minimum (off_displace)
- My metric: displace on the wire after auto to off, minus the configured minimum
- Attacks: Both topics driven: 0 is written to the set topic and a restore payload to the command topic, so line 228 is false too.
- Duplicates: same as #4522
- Still true at main: yes

Carry: #4522

### D6-s1-91: verify, low

- Kind and owner: production, `README.md`
- Finder's number, re-run: 2 -> 0
- My number: 2 (startup)
- My metric: README start-up states the two sensors do not show on the payload built before the first solve
- Attacks: Built the payload directly, not through the skipped solve. Action is 'unknown', steps 0. At main the action's native value is None, still not idle. The finder's perturbation installs the README's values, so it shows sensitivity only.
- Duplicates: none
- Still true at main: yes

Carry: R12-TEXT-docs-setup

### D6-s1-92: verify, low

- Kind and owner: production, `docs/setup.md`
- Finder's number, re-run: 4 -> 3
- My number: 4 (finish)
- My metric: entries of the live finish menu
- Attacks: Called the step itself. strings.json carries five, the fifth needing an AI Task entity.
- Duplicates: same as #4367
- Still true at main: yes

Carry: #4367

### D6-s1-93: weaken, low

- Kind and owner: production, `docs/dashboard-card.md`
- Finder's number, re-run: 2 -> 0
- My number: 2 of 5 modes switch the pump on (fallback); the pill reads Fallback in boost (verify_card.mjs: 1)
- My metric: modes with a turn_on over three cycles and no solve
- Attacks: The pill does show in that state, so the text is reachable and false. But the user chose boost or comfort and the pump does what that mode asks; nobody loses money or comfort by the sentence. Nulls auto, economy, off: 0.
- Duplicates: none
- Still true at main: yes

Carry: R12-TEXT-card

### D6-s1-94: verify, medium

- Kind and owner: production, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Finder's number, re-run: 3 -> 0
- My number: 2 of 2 (esc_not_prevented)
- My metric: keyboard-opened menus whose Escape arrives not prevented and closes the dialog
- Attacks: Other slots, other viewport: the event is never default-prevented, the dialog closes and focus is lost. Chromium only, as the finder says.
- Duplicates: none
- Still true at main: yes

Carry: R12-SEAM-card-visual

### D6-s1-95: verify, low

- Kind and owner: production, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Finder's number, re-run: 6 -> 1
- My number: 4 of 4 phone widths wrap, 5 to 8 rows (wrap_widths)
- My metric: phone widths 320, 360, 390, 414 whose enlarged legend wraps
- Attacks: The rule 'ha-card .legend-chips' matches 0 elements with the view open, so it never applies there.
- Duplicates: none
- Still true at main: yes

Carry: R12-SEAM-card-visual

### D6-s1-96: verify, low

- Kind and owner: production, `docs/dashboard-card.md`
- Finder's number, re-run: 26 / 1 / 1 -> 0
- My number: 26 of 46 (configure); silent-mode code absent (idle_reason)
- My metric: slots whose option page is not the one the box names, from the card's own table
- Attacks: Boxes spread over up to four pages, not three. The non-admin hint was only re-run through the finder's harness (admin null opens the picker), not measured my own way.
- Duplicates: none
- Still true at main: yes

Carry: R12-TEXT-card

### D6-s2-81: weaken, low

- Kind and owner: production, `custom_components/heatpump_optimizer/strings.json`
- Finder's number, re-run: 10 -> 0
- My number: 6 fields labelled EUR, 0 SEK, while the notice says SEK (currency_label)
- My metric: rendered money fields by label currency while the notice is raised
- Attacks: Fewer pages enabled than the finder, same direction. The same notice tells the user to enter the figures in the feed's currency, which is right; only the label sentence is false, so a user who follows it enters correct figures.
- Duplicates: near #4416 and #4753
- Still true at main: yes

Carry: R12-TEXT-product-strings

### D6-s2-82: verify, low

- Kind and owner: production, `custom_components/heatpump_optimizer/strings.json`
- Finder's number, re-run: 1 -> 0
- My number: 1 (lower_floor)
- My metric: no zone page carries the field
- Attacks: Read from both the strings and the option rows: only 'entities'.
- Duplicates: none
- Still true at main: yes

Carry: R12-TEXT-product-strings

### D6-s2-83: verify, low

- Kind and owner: production, `custom_components/heatpump_optimizer/strings.json`
- Finder's number, re-run: 7 -> 0; 14 at main
- My number: 7 (factory)
- My metric: kept non-entity keys of the MQTT, solar-source and pre-fill families the text does not name
- Attacks: At main it is worse: seven more kept keys (room source kinds and zones, combi tank flag and type, buffer volume), of which the combi and buffer ones may be read as 'hot water tank'.
- Duplicates: near #4772 and #4443
- Still true at main: yes

Carry: R12-TEXT-product-strings

### D6-s2-84: verify, medium

- Kind and owner: production, `custom_components/heatpump_optimizer/coordinator.py`
- Finder's number, re-run: 2 -> 0
- My number: 1 (room_reset)
- My metric: learned stores a coordinator owns that the reset does not list
- Attacks: Structural instead of a service call: room_source is in neither _FACTORY_VOID nor _restored_stores.
- Duplicates: same as #4444; open pull request #4843 covers reset scope
- Still true at main: yes

Carry: #4444

### D6-s2-85: verify, low

- Kind and owner: production, `custom_components/heatpump_optimizer/strings.json`
- Finder's number, re-run: 2 -> 0
- My number: 0 hours of an empty band in either case (comfort_band)
- My metric: hours of the day whose band cannot be satisfied
- Attacks: Asked the band itself rather than a solve: 0 of 24 for both mistakes, control minimum above maximum 24 of 24.
- Duplicates: none
- Still true at main: yes

Carry: R12-TEXT-product-strings

### D6-s2-86: verify, low

- Kind and owner: production, `custom_components/heatpump_optimizer/strings.json`
- Finder's number, re-run: 2 / 22 -> 0 / 30
- My number: 20 K over at full power; gate 15 to 29 C for tanks of 10 to 24 C (flow_hint)
- My metric: degC above inlet plus lift at full power; gate written by tank temperature
- Attacks: Another hysteresis (5 K): the gate is below 30 for every tank under 25 C. buffer_cooling_rate was not re-measured by me.
- Duplicates: none (R11 D16-s1-02 caused the gate's change)
- Still true at main: yes

Carry: R12-TEXT-product-strings

### D6-s2-87: verify, medium

- Kind and owner: production, `custom_components/heatpump_optimizer/services.yaml`
- Finder's number, re-run: 100 -> 9
- My number: 1 (wood): service text says SEK, options page renders EUR/m3
- My metric: the two texts for one setting disagree on a EUR feed
- Attacks: The perturbation's rate is assumed, but the contradiction needs no rate. What-if only: nothing is actuated or stored.
- Duplicates: near #4416
- Still true at main: yes

Carry: R12-SEAM-money-tariff

### D6-s4-81: verify, medium

- Kind and owner: production, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Finder's number, re-run: 9 of 12 -> 0
- My number: 3 of 5 tank sizes, and the shipped default (setpoint)
- My metric: tanks of 150 to 500 L, everything else default, whose recommendation is flagged as not covering
- Attacks: The finder's grid is harsh, so I used defaults: the untouched default install itself is recommended 60 C with covers_heaviest_window false. The card never reads the flag.
- Duplicates: none
- Still true at main: yes
- Note: Stronger than reported: it is true on the default configuration.

Carry: R12-SEAM-card-data

### D6-s4-82: verify, low

- Kind and owner: production, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- Finder's number, re-run: 100 / 1.1 -> 0 / 1.0
- My number: score 100 with a COP sensor only; ratio up to 1.136 at a 0.25 loss (grade)
- My metric: machine score without a heat reading; published heat price over price divided by COP
- Attacks: Over 36 heating steps the ratio runs 1.017 to 1.136, never 1.
- Duplicates: near #4706
- Still true at main: yes

Carry: R12-TEXT-card

### D6-s5-81: verify, low

- Kind and owner: gate, `tests/README.md`
- Finder's number, re-run: 8 -> 0
- My number: 8 re-derived (dev_docs): 5, 9, 38 and 24 scripts against 3, 5, 14 and 4; no frontend.py; 57 fixtures and 50 scenarios; a light push is scoped; browser stands down
- My metric: statements contradicted by closure.select, the fixture directory and prelude
- Attacks: The perturbation edits the tools' output to the page's numbers, so it shows only sensitivity; my counts do not use it.
- Duplicates: partly #4540 (fixture counts, pull requests only)
- Still true at main: yes

Carry: R12-TEXT-tests-readme

### D6-s5-82: verify, low

- Kind and owner: process, `dev/governance/roles/orchestrator.md`
- Finder's number, re-run: 1 / 2 -> 0 / 0, but the lease part of the harness is void
- My number: harness_headers.py: lease; open_meteo.py: none (dev_docs)
- My metric: gate_lock.needs_lease given a scope file holding the script's name
- Attacks: DEFECT IN THE HARNESS: needs_lease takes the path of a scope file. The finder passes the script's name, which cannot be read, so the function fails closed and answers 'lease' for every script, open_meteo.py included. Its number would not have changed had the claim been false, and its perturbation replaces the function. With a real scope file the claim still holds, so I verify on my number only.
- Duplicates: the 0010 path is #4539
- Still true at main: yes
- Note: A judge re-running the finder's harness must not count its lease rows.

Carry: R12-TEXT-dev-docs

### D6-s5-83: verify, low

- Kind and owner: process, `dev/README.md`
- Finder's number, re-run: 1 / 14 -> 0 / 0
- My number: no workflow has a refresh job; 14 of 140 seat files without a self-test (dev_docs)
- My metric: jobs parsed from every workflow; seat .py and .sh files with neither 'self-test' nor 'selftest'
- Attacks: Searched all workflows, not only ci.yml. 'Without' means the word is absent; files that mention it were not run.
- Duplicates: none
- Still true at main: yes

Carry: R12-TEXT-dev-docs

### D6-s6-81: verify, medium

- Kind and owner: production, `custom_components/heatpump_optimizer/optimizer.py`
- Finder's number, re-run: 24 -> 0
- My number: 20 (preheat)
- My metric: steps tagged in a wind burst at constant temperature
- Attacks: The tagged steps are exactly the 20 windy ones; a 15 K drop in calm weather tags 0; the function has no temperature parameter.
- Duplicates: same as D6-s6-05 of this round (judged verified, medium)
- Still true at main: yes
- Note: Merge into D6-s6-05.

Carry: R12-N-event-misattribution

### D6-s6-82: verify, low

- Kind and owner: production, `custom_components/heatpump_optimizer/optimizer.py`
- Finder's number, re-run: 2000 -> 0
- My number: 4.57 (solar): 23.25 kWh reported, 5.09 covered
- My metric: reported over covered energy, 3 kW heating under a solar day peaking at 1 kW
- Attacks: The 2000 is a threshold extreme. A plausible small array gives 4.57; the finder's golden scenarios give 1.009. Null, surplus above the heating power: 1.0.
- Duplicates: same as D6-s6-05 of this round
- Still true at main: yes
- Note: Merge into D6-s6-05.

Carry: R12-N-event-misattribution

### D6-s6-83: verify, low

- Kind and owner: production, `custom_components/heatpump_optimizer/translations/de.json`
- Finder's number, re-run: 18 / 17 -> 0 / 0
- My number: 18 (translations); 14 leaves for the four labels I tested
- My metric: leaves without the constraint, by my own word list; leaves not printing that language's label verbatim
- Attacks: I read 14 of the 18 leaves in full: the constraint is absent. They omit, they do not state anything false, as the verifier of D6-s9-01 also held. My 14 names equal the finder's 17 less the three labels I did not test. The perturbation edits the compared text.
- Duplicates: the de names overlap #4532
- Still true at main: yes

Carry: R12-TEXT-product-strings

### D6-s7-81: verify, low

- Kind and owner: process, `docs/CONTRIBUTING.md`
- Finder's number, re-run: 1 -> 0
- My number: 3 of 3 legs skipped on a docs push (dev_docs)
- My metric: CodeQL legs prelude.outputs plans for a push to main
- Attacks: Null, a product push: 3 of 3 analysed.
- Duplicates: same as D6-s7-25 of this round
- Still true at main: yes
- Note: Merge into D6-s7-25.

Carry: R12-TEXT-dev-docs

### D6-s7-82: verify, low

- Kind and owner: process, `dev/governance/roles/fixer.md`
- Finder's number, re-run: 1 -> 0
- My number: 1 citation; docs/decisions does not exist, the record is under dev/governance/decisions (dev_docs)
- My metric: citations of the missing directory in fixer.md
- Attacks: The four further items marked 'by run.py only' were not re-measured by me.
- Duplicates: same as #4539
- Still true at main: yes

Carry: #4539
