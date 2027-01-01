# D6-s6, round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Cells: `translations/de.json` and `docs/how-it-works.md`, steps M1, M2, M3.

## Exposure

Read: docs/how-it-works.md (my cell), the docs/ pages it links to for link checks, tests/stress.py, tests/rolling.py and tests/features.py where the page cites them. No earlier round report, issue, pull request or release note was read. The known-open ids are those the brief lists. Read-only helpers located and quoted code lines; the verdicts and measurements are mine.

## Coverage

| step | universe | examined | not reached |
|---|---|---|---|
| D6.M1 | 4460 | 4460 | 0 |
| D6.M2 | 4460 | 4457 | 3 |
| D6.M3 | 4460 | 4460 | 0 |

- D6.M1: LEDGER.tsv rows every unit; text_ledger.py check --plant exits 0 with unrowed=0, orphan=0, malformed=0. 2504 claim and 1956 no-claim rows. The redispatched items name files of other seats, apart from the how-it-works.md share of C197, which is rowed in full.
- D6.M2: 2504 claims: 2479 true, 22 false or stale, 3 unverifiable. A true row names an executed expression over the production modules, or the deciding code line the sentence was read against; only the false rows and the non-findings were measured by running the mechanism. Known open and near: D6-s1-87, D6-s6-10, D6-s6-13, D6-s6-83. C637 is re-examined here; C878 and C888 span files of other seats.
- D6.M3: rc 0; unrowed=0, plant_refused=1, planted_units=1. C911 names round 12 reports of other seats.

## Findings

### D6-s6-01: how-it-works.md describes five mechanisms the code does not have

docs/how-it-works.md states five mechanisms that production contradicts: (1) line 704, a stalled disinfection cycle "stays due": the next is due only after the whole interval (167.9 h), against 24 h after a shortfall; (2) lines 1473-1507, the experiment fit is a rate regression with a +-0.5 kW ridge and a two-column fallback: a finished experiment calls identify_slab (two-state fit, 0.1 kW prior, learned night gains) 3 of 3 times and the described fit never; (3) line 1583, the snapshot bias alarm uses the CUSUM: it counts days and makes 0 CUSUM updates; (4) line 926, the fuse advisor asks monthly: it asks again every 7 days, 4 times in 27 days; (5) line 1112, the recovery lead is capped at 24 hours: 1 h of margin is added after the cap, 25 h. A smaller one is in the ledger: line 568 says the tank is perturbed by one kWh, the script injects 0.05.

Mechanism: The code moved (two-state fit, weekly re-ask, day counter, margin after the cap, interval kept on a stall) and these sentences did not.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_false_rows.py how` gives 5; with `--perturb` 0. Each sub-harness prints its own control (no valve, a shortfall retry, the English title, no entered target, the seven other wirings), and --perturb gives 0.

Fix: Rewrite the five passages of docs/how-it-works.md to what the code does; whether the stall rule should instead change is the owner of legionella.py to decide.

Run the command, then each h_*.py the INFO line names for the single figures. It resembles the open D6-s1-87, whose seven sentences are not named in the brief; some of these may be among them.

### D6-s6-02: de.json states five behaviours the code does not have

translations/de.json states five behaviours that production contradicts: (1) the setup-check notice title says the house loses not as much heat as the answers say, and the same notice is raised when it loses 3.00x as much; (2) buffer_tank_temp_entity and buffer_cooling_rate say the cooling rate is learned once a buffer sensor is set: in all 3 throttling valve modes it never is; (3) price_tiles_enabled says a what-if tile is priced after every scheduled optimization: 8 of 12 solves take one; (4) mixing_valve_write_entity says the recommended target is written: with a target of 20 entered, 20 is written while the recommendation sensor says 23; (5) compressor_modulation says automatic counts as on/off only for a switch plus a set-point: a switch alone counts as on/off too.

Mechanism: Conditions the code tests (valve mode, power-cap turn, entered target, switch without set-point, direction of the deviation) are missing from the sentences. All but the first are equal in en.json; the title is wrong in German alone.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_false_rows.py de` gives 5; with `--perturb` 0. Each sub-harness prints its own control (no valve, a shortfall retry, the English title, no entered target, the seven other wirings), and --perturb gives 0.

Fix: Correct the five strings in de.json; the four shared with en.json belong in strings.json, en.json and the other languages in the same change.

Run the command, then each h_*.py the INFO line names for the single figures. It resembles the open D6-s6-13 and D6-s6-83, whose sentences are not named in the brief.

### False and stale rows

| unit | line | what the code does |
|---|---|---|
| `de.json#49266734ff` | 0 | Not with a throttling mixing valve: in all 3 throttling modes the rate is never learned |
| `de.json#49266734ff.1` | 0 | Not with a throttling mixing valve: in all 3 throttling modes the rate is never learned |
| `de.json#49266734ff.2` | 0 | Not with a throttling mixing valve: in all 3 throttling modes the rate is never learned |
| `de.json#cd9f67d06a` | 0 | It writes the entered room target (20) while the recommendation sensor says 23 |
| `de.json#654607e925` | 0 | 8 of 12 scheduled solves take a tile: the power-cap turn takes none within six hours |
| `de.json#54c37c7f94` | 0 | A power switch alone, with no set-point and no frequency entity, also counts as on/off |
| `de.json#654607e925.1` | 0 | 8 of 12 scheduled solves take a tile: the power-cap turn takes none within six hours |
| `de.json#12407d9d11` | 0 | The same question is raised when the learned loss is above the answers (3.00x), where the house loses more |
| `de.json#0dd797d047` | 0 | Not with a throttling mixing valve: in all 3 throttling modes the rate is never learned |
| `how-it-works.md#9f0a52c9e2` | 568 | The figure script injects 0.05 kWh, not one, and scales the difference to one kWh |
| `how-it-works.md#a2a54ed90a` | 704 | After a stall the next cycle is due only after the whole interval (167.9 h), not at once |
| `how-it-works.md#cd14d6585c` | 926 | The fuse advisor asks again every 7 days |
| `how-it-works.md#11dfa95c54` | 1112 | The estimate is capped at 24 h, then a 1 h margin is added: 25 h |
| `how-it-works.md#935aacc505` | 1473 | Production fits with identify_slab: a two-state fit, 0.1 kW intercept prior, learned night gains; this fit is never entered |
| `how-it-works.md#16c39a8205` | 1482 | Stale: this is about the rate regression, which no finished experiment enters (identify_slab runs 3 of 3 times) |
| `how-it-works.md#a26ab5f423` | 1482 | Stale: this is about the rate regression, which no finished experiment enters (identify_slab runs 3 of 3 times) |
| `how-it-works.md#8b376373aa` | 1482 | Stale: this is about the rate regression, which no finished experiment enters (identify_slab runs 3 of 3 times) |
| `how-it-works.md#8c0eef230a` | 1489 | Production fits with identify_slab: a two-state fit, 0.1 kW intercept prior, learned night gains; this fit is never entered |
| `how-it-works.md#2a276fcdc9` | 1489 | Production fits with identify_slab: a two-state fit, 0.1 kW intercept prior, learned night gains; this fit is never entered |
| `how-it-works.md#b5a741ba18` | 1489 | Production fits with identify_slab: a two-state fit, 0.1 kW intercept prior, learned night gains; this fit is never entered |
| `how-it-works.md#c4708c2f88` | 1497 | Production fits with identify_slab: a two-state fit, 0.1 kW intercept prior, learned night gains; this fit is never entered |
| `how-it-works.md#f83a1b5d21` | 1583 | The snapshot alarm counts consecutive days out of band (observe_bias); it does not use the CUSUM |

## Non-findings

- The defaults, limits, ranges, units and formula constants both files print equal the production values. 131 expressions true, 0 false. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/run_checks.py`)
- The rule sentences with a located deciding line still have that line in production code. 336 anchors found, 0 missing. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/run_anchors.py dev/audit/rounds/round13/D6/s6/checks/b_how.txt dev/audit/rounds/round13/D6/s6/checks/m_de.txt`)
- The comfort-pull paragraph: twice the pull costs about 18 % of the bill for about 0.32 K. 23.28 against 28.32 SEK (17.8 %), mean +0.30 K; the page says 28.55 SEK and 0.32 K, within solver rounding. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_docs_figures.py`)
- The comfort-weight table of the docs page holds within the tolerance tests/stress.py allows. weight 5: 19.44 C and 52.2 % (page 19.4 and 53 %); weight 40: 20.39 C and 46.6 %. (`tests/stress.py comfort-weight scenario, weights 5 and 40`)
- With a fire the plan did not foresee, the pump draws 0 to 4.5 % less than planned in the simulated house. 0.01 to 3.70 % over nine one-day fires; 0.00 % without a fire. (`PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D6/s6/h_wood_response.py`)
- The commanded-valve hold plans nothing at flat prices. 0 scheduled targets, cost equal with and without the hold; at its own prices the hold is worth 0.52 SEK of objective. (`golden scenario valve_storage_smart_write with its prices replaced by their mean`)
- A hot-water kWh delivered 24 h ahead keeps about 75 % in a 300 L tank. 2.88 C per kWh, 75 % left after 24 h (page 2.87). (`one-kWh perturbation of the simulated 300 L tank`)
- In two-zone mode a floor's slab cap comes from that floor alone. 22.65 C, unchanged by the upper floor loss or the coupling; 26.06 C when its own loss changes. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_docs_figures.py`)
- Keys and placeholders of de.json equal those of en.json. 0 differences. (`set comparison of every key and every {placeholder}`)
- Links and anchors of docs/how-it-works.md resolve at the baseline. 0 broken. (`git cat-file and heading slug check at the baseline`)

## Not reached and unfinished

- 3 claim units stay unverifiable, each with the obstacle tried in LEDGER.tsv: past measurements whose inputs are not in the tree.
- Most true rows of behavioural sentences rest on reading the located code line, not on running the mechanism; for a few of them the named line is the nearest gate, not the whole rule.

- how-it-works.md lines 100-199: 1 claim units; obstacle: Historical measurement of earlier validation scenarios; the sentence itself says no script reproduces it, and the scenarios are not in the tree (b5625c708e; all in LEDGER.tsv)
- how-it-works.md lines 1400-1499: 1 claim units; obstacle: The note stands in sysid.py (v4.0.5 review, about +34 %); the sentence itself says no script reproduces the measurement (c3714fe54a; all in LEDGER.tsv)
- how-it-works.md lines 400-499: 1 claim units; obstacle: Tried: on golden scenario valve_storage_smart_write the hold is worth 0.52 SEK of objective, and at flat prices none is planned (that half holds); the price curve the 1-2 SEK figure names is not in the tree (8537df4818; all in LEDGER.tsv)

## Leads

- D6-s3: `custom_components/heatpump_optimizer/translations/en.json`, buffer_tank_temp_entity, buffer_cooling_rate, price_tiles_enabled, mixing_valve_write_entity, compressor_modulation: The English strings carry the same four contradictions as de.json (D6-s6-02, items 2 to 5); not measured against en.json.
- unknown: `custom_components/heatpump_optimizer/legionella.py`, stall handling of the next due time: After a stalled cycle the next one waits the whole interval, while a shortfall retries after 24 h; the docs page promises a retry. Which one is intended was not judged.
