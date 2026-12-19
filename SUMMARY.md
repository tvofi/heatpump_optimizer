STATUS: FINAL

# D6 slice 3 of 3: finder seat (R12 pre-intake)

Baseline: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`. All reads and harnesses ran in a detached worktree at that sha.
Slice: `scopes.json` D6 has a `seats` list. This seat owns the seats at 0-based index i with i mod 3 = 2: **D6-s3, D6-s6, D6-s9**.

| seat | cells |
|---|---|
| D6-s3 | `custom_components/heatpump_optimizer/translations/en.json`, `custom_components/heatpump_optimizer/*.py` |
| D6-s6 | `custom_components/heatpump_optimizer/translations/de.json` |
| D6-s9 | `custom_components/heatpump_optimizer/translations/da.json` |

## Coverage (step M1–M3, enumerator and closing check)

Enumerator, run from the tree root:
`python3 tools/audit/text_ledger.py --dim D6 --seat D6-<s> --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 units`

Closing check:
`python3 tools/audit/text_ledger.py --dim D6 --seat D6-<s> --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 --plant check ledger_D6-<s>.tsv`

| seat | universe | examined (rows) | claims | true | false | stale | unverifiable | unrowed | orphan | malformed | plant_refused |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D6-s3 | 5114 | 5114 | 3029 | 2938 | 56 | 5 | 30 | 0 | 0 | 0 | 1 |
| D6-s6 | 3232 | 3232 | 1685 | 1640 | 23 | 5 | 17 | 0 | 0 | 0 | 1 |
| D6-s9 | 3239 | 3239 | 1799 | 1758 | 19 | 5 | 17 | 0 | 0 | 0 | 1 |

Every unit was examined; none was sampled. `--plant` refused the planted sentence in each seat (`plant_refused=1`), which is the null control that a skipped unit would show.
- not_reached: 0 units.
- redispatched: none handed to this seat.

## Findings: 9 (`findings.jsonl`)

The D6 brief asks for one finding per file holding a false or stale row. Each finding lists its sub-facts.
- grid_fee.py is a code seam. Its finding (D6-k3-9) owns the "one rule per line" rows in en, de and da.json, so those rows are left out of the three text findings.
- Harnesses: `harnesses/run_file.sh <target> <baseline-tree>`. It runs each per-fact sub-harness (copied under `harnesses/tmp_c_*`) and prints `RESULT false_rows=<sum>`.
- `harnesses/xfact.py` counts a translation unit only when two things both hold: the unit's sentence is still present, and the code-side seam still contradicts it. So both a text fix and a code fix move it.

- **D6-k3-1** `custom_components/heatpump_optimizer/translations/en.json`: low, 13 sub-fact(s). Harness moves 18 -> 16 under its representative perturbation. Fix: say 'Used to read your electricity prices (quarter-hourly where Tibber publishes them)' in both tibber_token descriptions (and the matching strings.json/translations) ; state that the ceiling is a softer priced bound than the floor (half the quadratic weight, …
- **D6-k3-2** `custom_components/heatpump_optimizer/translations/de.json`: low, 5+ sub-fact(s). Harness moves 26 -> 21 under its representative perturbation. Fix: In de.json, refer to the option as 'Steuerung der Pumpenfunktion' and to the sensor as 'Räume: Temperaturspanne', using the labels that are already defined. ; Reword to say the maximum is a softer bound than the minimum (half the quadratic weight and no linear…
- **D6-k3-3** `custom_components/heatpump_optimizer/translations/da.json`: low, 2+ sub-fact(s). Harness moves 22 -> 20 under its representative perturbation. Fix: Quote "Underetage (modelleret)" in issues.lower_floor_modelled.description (or rename the card da label to match). ; State the range as 0.3 to 2 times the configured value (or change SOLAR_APERTURE_MIN to 1/3 if one third is intended).
- **D6-k3-4** `custom_components/heatpump_optimizer/topology.py`: low, 3 sub-fact(s). Harness moves 4 -> 2 under its representative perturbation. Fix: Print the 'modelled as heat into the heat-pump tank' caption only behind a throttling valve; on a no-valve install say the heat goes straight to the emitters (new string, translated). ; Reword the requirement (and its sv/de/fi/nb/da translations) to 'a wood-ta…
- **D6-k3-5** `custom_components/heatpump_optimizer/entry_config.py`: low, 1 sub-fact(s). Harness moves 2 -> 0 under its representative perturbation. Fix: rewrite the two _WIRING reasons: the solar source decides whether Open-Meteo fills in for a missing radiation reading; a dropped fuse defaults to 0 A, which disarms the fuse guard
- **D6-k3-6** `custom_components/heatpump_optimizer/sensor.py`: low, 1 sub-fact(s). Harness moves 2 -> 0 under its representative perturbation. Fix: state the month attributes only on accumulators with a _ledger_line (or give the totals a month figure)
- **D6-k3-7** `custom_components/heatpump_optimizer/climate.py`: low, 1 sub-fact(s). Harness moves 1 -> 0 under its representative perturbation. Fix: log after async_set_target_temperature returns
- **D6-k3-8** `custom_components/heatpump_optimizer/services.py`: low, 1 sub-fact(s). Harness moves 1 -> 0 under its representative perturbation. Fix: Drop 'or leave it empty to go back' from the services.py assistant_bad_format message (and the matching strings.json exceptions.assistant_bad_format text, a lead outside this chunk); keep the go-back wording only on the options-flow page.
- **D6-k3-9** `custom_components/heatpump_optimizer/grid_fee.py`: medium, 1 sub-fact(s). Harness moves 4 -> 0 under its representative perturbation. Fix: in parse_rules, split the spec on newlines (and ';') first and apply the digit-comma rule only within a line

## Non-findings

Every rowed claim with verdict `true` is a non-finding. Each carries its command and result in the ledgers.
- D6-s3: 2938 true claim rows; 2085 no-claim rows.
- D6-s6: 1640 true claim rows; 1547 no-claim rows.
- D6-s9: 1758 true claim rows; 1440 no-claim rows.

Measured near-misses, which held:
- Curve learning "at most six tenths of a degree per week" (`MAX_DOWN_PER_WEEK=0.5`): driving `CurveLearner` shows a worst-case 0.60 K in a 7-day window.
- The Modbus pre-fill register map and its scaling.
- The `presets.derive` figures at 100 m².
- All counts and limits stated in the strings: 12 suggestions, 32 rooms, 8 PV sensors, 200 fault episodes, the 7000/year heat-curve write quota, the 15 K / 75 °C supply clamp, the 90 / 30 min hot-water cap.
- Every number in de.json and da.json equals en.json at the same key.
- Every topology.py translation states the same fact as its English source.

## Gaps (named, with reason)

- **Unverifiable rows that remain.**
  - D6-s3 (21 en.json): 16 are facts outside the code. These are the developer.tibber.com links (HEAD returned 403 via the proxy), AI provider retention, cloud versus LAN integration behaviour, Luxtronik controller requirements and register numbers, an older release's behaviour, and the boiler's plumbing position. The others are "the only insight feature that changes plans" (no list of every insight feature) and the efficiency health watch at a common water temperature (not run).
  - D6-s3 (9 *.py): a band log "about +/-7-10%" (no code computes the 7 % edge); "full 24h+ trajectory" (span not checked); scenario_offer texts about an external repo's output (6); the optimizer "Buffer cap tightened" log (count semantics not run).
  - D6-s6 (17 de.json): device, market and physics facts the code does not decide (Luxtronik input 10107, register 601, GCHV alarms, Nord Pool 13:00, glazing g-values, 3-phase houses); the "Bis Version 5.1.7" history sentences; the comfort-weight 5/10/20 behaviour sentences.
  - D6-s9 (17 da.json): 8 privacy-flavoured sentences (DX0 territory, owner-only, not examined); 1 older-release sentence; 2 "only insight feature" sentences; 1 hybrid-source position; 5 broad capability statements.
- **Depth of true verdicts.** The true verdicts do not all rest on running the behaviour.
  - Driven functions or derived constants: numeric claims and the riskier behaviour claims.
  - Read deciding code lines (grep plus reading): about 150 behaviour claims on the en middle third; about 120 log and exception guards in the c_py_a modules; 105 de.json first-half rows (a check that a specific production line exists); and parts of the de.json second half ("mechanism exists": the option is read, the issue is raised, the error key is returned).
  - Adopted: 314 da.json rows take the executed check of the same-fact en.json sentence at the same key path.
  - A verifier may want to drive the riskier of these.
- **Cross-language alignment.** 38 rows were aligned after the per-chunk pass, so that each language-independent false or stale fact carries the same verdict in en, de and da (record in this seat's scratch, not shipped). Language-specific label errors were not propagated.
- **comfort_band_contradiction.** Its base description is never shown (`variant_key` always selects a variant). Only the sentence with `{problem}` is rowed stale. Sentences 1–4 of that dead text are rowed by the truth of their content.
- **comfort_weight "20 or more".** The field max is 20, so only "or more" is impossible. It is kept false, at low severity.
- **Ledgers.** `ledger_D6-s3.tsv`, `ledger_D6-s6.tsv` and `ledger_D6-s9.tsv` ship on this ref. Their `command` column cites scratch paths relative to the finder's worktree (`../tmp_c_*`); copies of those scripts are under `harnesses/`.

## Leads outside this slice (not findings, no harness)

- strings.json carries the same text as en.json for every en.json sub-fact: the bad-format text, aperture, outage, internal gains, wood price, comfort_band base, max-temperature pricing, two-tank, wood-furnace, comfort weight and Tibber. Owner: seat D6-s2 (strings.json).
- sv, fi and nb translations likely repeat the same language-independent facts. Owners: seats D6-s8, s10 and s11.
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:4761`: the da label "Underetage (modelleret)" is the other side of the da.json card-label sub-fact. Owner: seat D6-s4.
- Translation completeness (D5/D10 territory):
  - de and da omit the `room_source_a_factor` guidance values (1.0 / ~3.0).
  - de omits the two-zone sentence in `house_thermal_mass` and "Pre-filled from the chosen kind" on three `room_source_a_*` fields.

## Exposure

- This seat read only its cells plus the code that decides each claim.
- One sub-seat, while searching the tree for "5.1.7", hit files under `dev/audit/rounds/` by accident. It used nothing from them, and no earlier-round finding steered any row.
- One HEAD request (developer.tibber.com) got a 403 through the proxy; that row is unverifiable.

DX0 (security/privacy) matters found: 0.
