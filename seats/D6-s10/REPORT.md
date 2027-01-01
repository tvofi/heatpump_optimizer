# D6-s10, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 4217 text units in 44 files: fi.json, docs/architecture.md and 42 Python files.

| verdict | units |
|---|---|
| true | 2107 |
| false | 33 |
| unverifiable | 264 |
| no claim | 1813 |

`text_ledger.py check --plant` exits 0 with `unrowed=0`.

## The tree is not the commit

`$HOME/audit-r13-baseline` differs from `9b111749ab` in five production files, one small edit each. Finding 04 lists them. I noticed only when I compared the export with git. One edit is in a text of this seat's cells, and my claim check had passed it as correct. Every probe was run on both trees. Two verdicts differ: that message, and one probe the stray `._` files stop from loading, whose verdict here is the commit's. Findings 01 to 03 hold on both trees.

## Method

1. `text_ledger.py units` gave the units. Each fi.json unit was paired with its key and its English text.
2. Helper sessions located the deciding code and wrote most of the probes in `probes/`. I ran every probe, and checked each reported contradiction against the code before keeping it. Most of the probes that hold were not reviewed line by line.
3. `make_ledger.py` joins probes to units. In the first pass (`b1` to `b6`) a probe was matched to the sentence of its text that shares most words with it, so a match can be wrong. From `s0` on, probes carry the unit id.
4. A code line that was read but not run decides only log strings (144 rows). In a sample of 36 such rows about half of the fi.json ones did not decide their sentence, so no fi.json row rests on reading.

## Findings

### D6-s10-01 (low) fi.json states 17 facts the code contradicts

17 facts stated in 19 text units of fi.json are false when the deciding production code is run.

Automatic plans on/off for a power switch with no frequency entity whether or not a set-point is mapped (InstallCapability.can_duty_cycle), and for an entry still carrying clamp_planned_levels=True; a combi tank with only its hot water probe earns no fire credit: tank_levels gives no pump-side reading; a combi tank's hot water probe gives the fire no credit unless the store is layered and has a second probe; a refused layout shows this reason also while the availability reading is stale or manual control is on; a refused switch-on is tried twice per cycle (ON_ATTEMPTS_PER_BOOST), then not again until the next cycle; on an ordinary tank the cycle is still planned in an isolated 15-minute gap; only a limited store is checked for the hold; the building's structure does not enter the derived heat loss: area, era and foundation do (presets.derive); the forecast cap is max(current release, rated), so the rated output never bounds a stored source's peak; the measured ceiling replaces the fraction only for the user's silent windows; the pump's own silent schedule is capped by the configured fraction; this notice is raised only for data saved by a newer release, never after an upgrade; under Pump duty control the learned offset also moves the fallback flow set-point that is written, price lift off or on; with a throttling mixing valve set up the buffer loss is never learned; with no readable supply switch a cooling pump keeps cooling under channel all; without a throttling mixing valve, or with a bypassing circuit, the metered house heat is not used (valve_store.metered_step)

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py fi` gives 17 facts.
- Perturbation: --perturb: can_duty_cycle plans on/off only where a set-point is mapped too, as the compressor_modulation text says. Result: 16.
- Control: 1893 (fi.json units decided true by the same probes).
- Fix: Correct the sentences in fi.json; the same English sentences stand in strings.json and the other languages (leads).

### D6-s10-02 (low) docs/architecture.md states 19 facts the code contradicts

19 facts in 13 units of docs/architecture.md are false, among them that Tibber and Open-Meteo are reached through a Home Assistant entity or service.

The export gives 19 because the stray ._ files stop one probe from loading; a git archive of the commit gives 20. line 9: the core knows nothing about HA: every module outside the module-level importers imports with homeassistant blocked; line 9: the core knows nothing about HA: every module outside the module-level importers imports with homeassistant blocked; line 19: 48 facts hold, 2 contradict: architecture.md:22 the Tibber feed requested is hourly prices (first query does not ask for quarter-hour resolution); architecture.md:35 inputs.py, drawn in the 'imports homeassistant' glue box, imports homeassistant at module level; line 87: Open-Meteo is reached through a HA entity or service, not a direct HTTP request; line 91: open_meteo.py owns the network client: no other module opens a client session; line 105: snapshots reaches persistence through store.py (snapshots.py imports store); line 114: 173 facts hold, 5 contradict: architecture.md:168 room history saved every 6 h at a 120-minute interval; architecture.md:168 room history saved every 6 h at a 60-minute interval; architecture.md:277 while the fault holds, a circulation-pump command is not written; architecture.md:277 while the fault holds, a power-switch ON is not written; architecture.md:353 switch row names every switch a hybrid-source install constructs; line 389: no module outside the set loads homeassistant on import; line 397: every other module can be driven with no Home Assistant present; line 492: switch row names every entity the switch platform can construct; line 499: a missing path and an undeclared diagram node are both reported; line 517: electric meter with no measured heat reads not measurable, with a COP sensor too; line 521: the zone-group editor page, which edits the stored zone list, is built from the field registry

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py arch` gives 19 facts.
- Perturbation: --perturb: cop_observability asks for measured heat before it honours a COP sensor, as line 517 says. Result: 18.
- Control: 60 (architecture.md units decided true).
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

## Set aside

A probe disagreed, but only on one reading of the wording. These units are unverifiable in the ledger.

- `translations/fi.json#00fc6b8926`: the product names compressor frequency apart from "set-points"; wording
- `translations/fi.json#00fc6b8926.1`: the product names compressor frequency apart from "set-points"; wording
- `translations/fi.json#7c65e5b20e`: unavailable/unknown are availability markers; wording
- `translations/fi.json#b6bf7ad398`: the Finnish text names the settings group the page is in
- `translations/fi.json#d693561dde`: the entry_id field's own help says omitted means all
- `docs/architecture.md#f467fbba3d`: tests/entities.py may catch what doc_claims.py passes; not separated
- `translations/fi.json#fbd7298ded`: true of what the factor is learned from; a COP sensor alone also needs a power or heat meter, which the form enforces
- `translations/fi.json#75452f913d`: the set-point unit's own help states the 5 K shift of a Return temperature
- architecture.md: "84 entities" (default install), "monthly fuse what-if" (asked weekly, per-month figure), "a degree held" (one tile caps power), zone_learning.py listed twice, "every drift detector". Their probes were removed.

## Non-findings

- Every other fact probed in fi.json, docs/architecture.md and the 42 Python files holds: 2137 facts hold (`run_probes.py over probes/*.py (dev/audit/rounds/round13/D6/s10/PROBES.tsv)`)
- The numbers fi.json states (limits, defaults, cadences) equal the production values: 64 hold, 0 contradict (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py dev/audit/rounds/round13/D6/s10/probes/b0.py`)
- curve_learning_enabled: at most six tenths of a degree a week, though the constant reads 0.5 per week: largest rolling 7-day drop 0.600 K over 60 days: holds (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py dev/audit/rounds/round13/D6/s10/probes/b4.py`)
- The valve-write refusal names exactly the domains the valve slot takes: 1 hold (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py dev/audit/rounds/round13/D6/s10/probes/b7.py`)
- Fields whose help opens with "Valinnainen" are optional in the page registry: 47 hold (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py dev/audit/rounds/round13/D6/s10/probes/b8.py`)
- No placeholder of fi.json differs from en.json: 0 of 2378 keys (`placeholder multiset per key, fi against en`)
- The probes give the same verdicts at the commit and in the export, but for the swapped message: 2 verdicts differ: the swapped message, and one probe of tests/doc_claims.py that the ._ files stop from loading (`run_probes.py over every probe file in both trees, outputs compared`)

## Not finished

- 264 units have no deciding check. The ledger gives the reason per unit: a full solve or a live Home Assistant is needed, or no code decides the fact.
- A probe that holds can cover less than its whole sentence, above all in `b1` to `b6`.
- Redispatched items: M1 9 examined, 198 not reached; M2 46 examined, 657 not reached; M3 0 examined, 1 not reached. Nearly all of the rest name files outside these cells. 9 name fi.json sentences that no longer exist at this baseline: C405, C430, C449, C483, C485, C489, C500, C513, C515.
- Finding 01 may overlap the known open D6-s10-01, whose 67 texts the brief does not list.

## Exposure

docs/architecture.md was read as an audited text. The task lists known open findings. No earlier report, ledger or register was opened.

## Token row

`token_ledger.py publish-cloud`: token_ledger: published 30 cloud row(s) and yield counts for h-8c9b941d522ae9b4 to refs/heads/cloud-telemetry 8187a887912fdd4e995603bf2865c6d0bcd7b16c
