# D6-s10, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 4217 text units in 44 files: fi.json, docs/architecture.md and 42 Python files.

| verdict | units |
|---|---|
| true | 2279 |
| false | 46 |
| unverifiable | 83 |
| no claim | 1809 |

`text_ledger.py check --plant` exits 0 with `unrowed=0`.

## The tree is not the commit

`$HOME/audit-r13-baseline` differs from `9b111749ab` in five production files, one small edit each. Finding 04 lists them. I noticed only when I compared the export with git. One edit is in a text of this seat's cells, and my claim check had passed it as correct. Every probe was run on both trees. Two verdicts differ: that message, and one probe the stray `._` files stop from loading, whose verdict here is the commit's. Findings 01 to 03 hold on both trees.

## Part 2

A second session took up the 129 units part 1 left undecided and decided 46: 44 true, 2 false. 14 of the true ones rest on a published source, not on code. It re-ran nothing part 1 measured. `EXTRA.tsv` and `HISTORY.tsv` hold its rows, `probes/p2.py` its probes. `gil_probe.py` measured the event loop beside a solve (at most 9.7 ms late, 2.9 ms idle; provisional); its unit stays undecided, because whether that is felt on a slow machine could not be measured here.

## Method

1. `text_ledger.py units` gave the units. Each fi.json unit was paired with its key and its English text.
2. Helper sessions located the deciding code and wrote most of the probes in `probes/`. I ran every probe, and checked each reported contradiction against the code before keeping it. Most of the probes that hold were not reviewed line by line.
3. `make_ledger.py` joins probes to units. In the first pass (`b1` to `b6`) a probe was matched to the sentence of its text that shares most words with it, so a match can be wrong. From `s0` on, probes carry the unit id.
4. A code line that was read but not run decides only log strings (144 rows). I sampled 36 rows of that kind. The log-string rows held; about half of the fi.json rows did not decide their sentence, so every fi.json row of that kind was probed or classed again.
5. Sentences about what a plan does were decided by paired solves on the synthetic houses of `tests/golden.py` and `tests/profiles.py`, two profiles or more where the case allowed it. A direction shown there is not shown for every house.

## Findings

### D6-s10-01 (low) fi.json states 25 facts the code contradicts

25 facts stated in 30 text units of fi.json are false when the deciding production code is run. The sentences of findings 03 and 05 are counted here too.

Automatic plans on/off for a power switch with no frequency entity whether or not a set-point is mapped (InstallCapability.can_duty_cycle), and for an entry still carrying clamp_planned_levels=True; a combi tank with only its hot water probe earns no fire credit: tank_levels gives no pump-side reading; a combi tank's hot water probe gives the fire no credit unless the store is layered and has a second probe; a refused layout shows this reason also while the availability reading is stale or manual control is on; a refused switch-on is tried twice per cycle (ON_ATTEMPTS_PER_BOOST), then not again until the next cycle; a target or comfort temperature above the maximum breaks no bound: the plan spends 0 of 97 steps outside the band; at weight 20 a cold spell with extreme prices still takes the room 3.4 K under comfort, as weight 5 does; on a combi tank a normal charge goes above the set-point where the tap temperature asks for it; on an ordinary tank the cycle is still planned in an isolated 15-minute gap; only a limited store is checked for the hold; on flat prices, with no expensive hour, the plan also sits well under the comfort temperatures; the building's structure does not enter the derived heat loss: area, era and foundation do (presets.derive); the capacity curve learns only from measured heat over measured power, never from an estimate; the forecast cap is max(current release, rated), so the rated output never bounds a stored source's peak; the measured ceiling replaces the fraction only for the user's silent windows; the pump's own silent schedule is capped by the configured fraction; this notice is raised only for data saved by a newer release, never after an upgrade; under Pump duty control the learned offset also moves the fallback flow set-point that is written, price lift off or on; with a throttling mixing valve set up the buffer loss is never learned; with no readable supply switch a cooling pump keeps cooling under channel all; without a throttling mixing valve, or with a bypassing circuit, the metered house heat is not used (valve_store.metered_step)

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py fi` gives 25 facts.
- Perturbation: --perturb: can_duty_cycle plans on/off only where a set-point is mapped too, as the compressor_modulation text says. Result: 24.
- Control: 2014 (fi.json units decided true by the same probes).
- Fix: Correct the sentences in fi.json; the same English sentences stand in strings.json and the other languages (leads).

### D6-s10-02 (low) docs/architecture.md states 19 facts the code contradicts

19 facts in 13 units of docs/architecture.md are false, among them that Tibber and Open-Meteo are reached through a Home Assistant entity or service.

The export gives 19 because the stray ._ files stop one probe from loading; a git archive of the commit gives 20. line 9: the core knows nothing about HA: every module outside the module-level importers imports with homeassistant blocked; line 9: the core knows nothing about HA: every module outside the module-level importers imports with homeassistant blocked; line 19: 48 facts hold, 2 contradict: architecture.md:22 the Tibber feed requested is hourly prices (first query does not ask for quarter-hour resolution); architecture.md:35 inputs.py, drawn in the 'imports homeassistant' glue box, imports homeassistant at module level; line 87: Open-Meteo is reached through a HA entity or service, not a direct HTTP request; line 91: open_meteo.py owns the network client: no other module opens a client session; line 105: snapshots reaches persistence through store.py (snapshots.py imports store); line 114: 173 facts hold, 5 contradict: architecture.md:168 room history saved every 6 h at a 120-minute interval; architecture.md:168 room history saved every 6 h at a 60-minute interval; architecture.md:277 while the fault holds, a circulation-pump command is not written; architecture.md:277 while the fault holds, a power-switch ON is not written; architecture.md:353 switch row names every switch a hybrid-source install constructs; line 389: no module outside the set loads homeassistant on import; line 397: every other module can be driven with no Home Assistant present; line 492: switch row names every entity the switch platform can construct; line 499: a missing path and an undeclared diagram node are both reported; line 517: electric meter with no measured heat reads not measurable, with a COP sensor too; line 521: the zone-group editor page, which edits the stored zone list, is built from the field registry

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py arch` gives 19 facts.
- Perturbation: --perturb: cop_observability asks for measured heat before it honours a COP sensor, as line 517 says. Result: 18.
- Control: 67 (architecture.md units decided true).
- Fix: Correct the sentences; add the hybrid switches to the switch row and make the entities.py row check construct a hybrid install.

### D6-s10-03 (medium) A combi tank earns no fire credit the wood-furnace help promises

In 5 of 6 combi-tank cells whose hot water probe reads, a burning fire books 0 kW of credit, while the help text says the combi hot water probe gives it.

The detector takes the pump-side temperature from tank_levels(...)[1]. For a combi store that second level exists only where the store is layered and has two probes, so the detector gets None and books nothing. The plan then buys electric heat the fire already supplies. Separate tanks with a buffer probe book 1.143 kW in the same rig.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py wood` gives 5 cells.
- Perturbation: --perturb: a combi store without a second level passes its hot water probe as the pump-side level. Result: 0.
- Control: 1.143 (kW: separate tanks with a buffer probe, same fire and demand).
- Fix: Pass the combi store's own reading as the pump-side level, or take the promise out of the text in every language.

### D6-s10-04 (medium) The export handed to the seat is not the baseline commit: five production files differ

comfort_band.py, defrost.py, dhw_draws.py, silent_mode.py and tank_memory.py in $HOME/audit-r13-baseline differ from commit 9b111749ab; the one in this seat's cells swaps two temperatures in the Finnish combi-store message.

Each of the five differs by one small edit and has a ._ AppleDouble file beside it that no commit holds: comfort_band.py:157 swaps {tap} and {needed}; defrost.py:351 drops f11 from a comparison; dhw_draws.py lacks a reset of _open_charge_kwh; silent_mode.py:84 reads the weekday of start_time, not of the step; tank_memory.py:233 drops store_temp_for_tap. The ._ files also stop tests/doc_claims.py and r12_d6_coordinator_claims.py from loading. NOT found by this seat's claim check: the tracing helper passed line 157 as correct. It came out of comparing the export with git. At the commit the message is right, so there is no product defect here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py note` gives 1 languages.
- Perturbation: --perturb puts the two places back (the same run at the commit also reads 0). Result: 0.
- Control: 0 (the commit itself).
- Fix: Check the export against the SHA before a seat starts; if the five edits are deliberate, treat this as their disclosure.

### D6-s10-05 (medium) The comfort-weight help promises a near-thermostat at 20; the plan dips 3.4 K under comfort

At comfort weight 20, the maximum, the plan for a cold spell with extreme prices lets the room fall 3.42 K under the comfort temperature, the same as at weight 5, while the help says 20 behaves almost like an ordinary thermostat.

The comfort pull (optimizer._COMFORT_PULL, 0.025) is small beside the price term, so raising the weight to its maximum changes nothing on extreme prices. The dip is also there without a price reason: on flat prices the default weight dips 3.61 K and weight 20 2.13 K, although the temperature help says the plan drifts from comfort only to avoid expensive hours. The pump can hold the room: with a stronger pull the same case dips 0.82 K. The room stays above its minimum throughout. One synthetic house (tests/profiles.py), start at target.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py comfort` gives 3.42 K.
- Perturbation: --perturb: _COMFORT_PULL fifty times stronger. Result: 0.82.
- Control: 0.83 (K: weight 20, flat prices, shoulder weather).
- Fix: Say what 20 does, or scale the pull so that the maximum weight holds the room as the text says; the owner decides which.

### D6-s10-06 (low) docs/architecture.md overstates what doc_claims.py and the architecture score read

Four wrong counts planted in docs/architecture.md (99 sensors, 99 switches, 99 actions, ninety-nine services) all pass the count scan of tests/doc_claims.py, which line 497 says scans every count of a tree-measurable set.

prose_count_census reads only digit counts in the fixed shapes of _PROSE_COUNT_SHAPES, so sensors, switches, actions and number words go unread; '99 services' is refused. Running the whole script on a commit checkout with the page's 'eight actions' changed to nine, or with '99 sensors and 99 actions' added, also exits 0. Second sentence, lines 503-506: a decomposition of the optimizer 'reads NULL'. python3 dev/audit/rounds/round13/D6/s10/optimizer_move.py OUTDIR moves 55 self-contained functions (844 lines) out of optimizer.py and the score reads dS -1.0, WORSENS, because layer_violations and private_cross_module count every module; moving only the 21 functions that name no other package module reads 0, NULL. Separate from finding 02 because both harnesses need a git checkout of the commit: in the export the ._ files stop doc_claims.py from loading.

- Command: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D6/s10/count_scan.py` gives 4 counts.
- Perturbation: --perturb: the scan also reads '<n> actions' as the service count. Result: 3.
- Control: 0 missed when '99 services' is planted.
- Fix: Name the counts doc_claims.py reads, and say that package-wide metrics can move on an optimizer split; or widen the scan.

## Set aside

A probe disagreed, but only on one reading of the wording. These units are unverifiable in the ledger.

- `translations/fi.json#00fc6b8926`: the product names compressor frequency apart from "set-points"; wording
- `translations/fi.json#00fc6b8926.1`: the product names compressor frequency apart from "set-points"; wording
- `translations/fi.json#7c65e5b20e`: unavailable/unknown are availability markers; wording
- `translations/fi.json#b6bf7ad398`: the Finnish text names the settings group the page is in
- `translations/fi.json#d693561dde`: the entry_id field's own help says omitted means all
- `translations/fi.json#fbd7298ded`: true of what the factor is learned from; a COP sensor alone also needs a power or heat meter, which the form enforces
- `translations/fi.json#75452f913d`: the set-point unit's own help states the 5 K shift of a Return temperature
- `translations/fi.json#28f47baddf`: the price scale can be read as the size of the penalty, not as prices under which the floor holds
- `translations/fi.json#9faa630411`: true below the 12 K limit the same text states
- `translations/fi.json#fb1064e657`: a superlative ("most effective knob"); by plan cost over the full sliders price_weight moves the plan more
- `translations/fi.json#fb1064e657.1`: a superlative ("most effective knob"); by plan cost over the full sliders price_weight moves the plan more
- `translations/fi.json#fb1064e657.2`: a superlative ("most effective knob"); by plan cost over the full sliders price_weight moves the plan more
- architecture.md: "84 entities" (default install), "monthly fuse what-if" (asked weekly, per-month figure), "a degree held" (one tile caps power), zone_learning.py listed twice, "every drift detector". Their probes were removed.

## Non-findings

- Every other fact probed in fi.json, docs/architecture.md and the 42 Python files holds: 2259 facts hold (`run_probes.py over probes/*.py (dev/audit/rounds/round13/D6/s10/PROBES.tsv)`)
- The numbers fi.json states (limits, defaults, cadences) equal the production values: 64 hold, 0 contradict (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py dev/audit/rounds/round13/D6/s10/probes/b0.py`)
- curve_learning_enabled: at most six tenths of a degree a week, though the constant reads 0.5 per week: largest rolling 7-day drop 0.600 K over 60 days: holds (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py dev/audit/rounds/round13/D6/s10/probes/b4.py`)
- The valve-write refusal names exactly the domains the valve slot takes: 1 hold (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py dev/audit/rounds/round13/D6/s10/probes/b7.py`)
- Fields whose help opens with "Valinnainen" are optional in the page registry: 47 hold (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py dev/audit/rounds/round13/D6/s10/probes/b8.py`)
- No placeholder of fi.json differs from en.json: 0 of 2378 keys (`placeholder multiset per key, fi against en`)
- The probes give the same verdicts at the commit and in the export, but for the swapped message: 2 verdicts differ: the swapped message, and one probe of tests/doc_claims.py that the ._ files stop from loading (`run_probes.py over every probe file in both trees, outputs compared`)

- Release-history sentences hold (part 2): the 5.1.7 slider, the version floors, Home Assistant's requires_python and section(), the drifted objectives: 15 units hold, 0 contradict; 7 contradict under --perturb (`python3 dev/audit/rounds/round13/D6/s10/history_checks.py REPO WHEELDIR`)
- 15 fi.json sentences decided by a twin probe or a new drive hold (part 2): 15 hold, 0 contradict (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py dev/audit/rounds/round13/D6/s10/probes/p2.py`)

## Not finished

- 83 units stay undecided, each with its obstacle in LEDGER.tsv: 61 where no code in the tree decides them (physics, law, markets, other products); web searches were run for the main measurable ones and settled 14 units; 15 open to interpretation; 7 where a drive reached only half the sentence offline.
- A probe that holds can cover less than its whole sentence, above all in `b1` to `b6`.
- Redispatched items: M1 9 examined, 198 not reached; M2 84 examined, 619 not reached; M3 0 examined, 1 not reached. Nearly all of the rest name files outside these cells. 9 name fi.json sentences that no longer exist at this baseline: C405, C430, C449, C483, C485, C489, C500, C513, C515.
- Finding 01 may overlap the known open D6-s10-01, whose 67 texts the brief does not list.

## Lead added in part 2

- `grid_fee.py` `SWEDEN_CATALOG`: The row ellevio_villa_effekt_2026 offers a capacity charge that, by Swedish news reports (SVT, Vi Bilagare), Ellevio removed from 1 June 2026 and the regulator no longer requires. Not measured here.

## Exposure

docs/architecture.md was read as an audited text. The task lists known open findings. Part 2 read this seat's own part 1 report and the git history, and ran web searches on outside facts. No other earlier report, ledger or register was opened.

## Token row

`token_ledger.py publish-cloud`: token_ledger: published 30 cloud row(s) and yield counts for h-8c9b941d522ae9b4 to refs/heads/cloud-telemetry 8187a887912fdd4e995603bf2865c6d0bcd7b16c
Part 2: token_ledger: published 4 cloud row(s) and yield counts for h-3d67212542e2c92d to refs/heads/cloud-telemetry 647757b9ca06bbea6933e231acd6e5a2954d03a5
