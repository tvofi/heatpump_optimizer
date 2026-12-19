# A04 (seat D5-s4) summary

Files: sensor.py, sysid.py, pump_arbiter.py, store.py, services.py (custom_components/heatpump_optimizer/), baseline 20d2f3a9.

- units=815 rowed=815 (`text_ledger.py --dim D5 check`: unrowed=0 orphan=0 malformed=0; `--plant`: plant_refused=1)
- verdicts: claims=784, true=774, false=6, stale=3, unverifiable=1; no-claim=31 (section banners, one-word labels, pragmas)
- findings: 9 (4 C1/C2, 5 C5), all low, all hygiene. File: A04/findings.jsonl. Harnesses: harness/A04/.

## Findings
- A04-1 sysid.py C1: arm docstring says the gate refuses slow-slab plants (it arms them: slow_slab_plant_armed=1); drift-prior comment says 0.08 C over the window (fit window 5 h gives 0.10 C). Also ledger-false: identify() ridge comment "weight equal to a quarter of the samples" (code: prior_rel = s_noise/prior_sd).
- A04-2 services.py C1: "One of two services that write to the config entry" (3 do); "hot-water canonicalisation above" (it is below, line 1242).
- A04-3 pump_arbiter.py C1: _leased docstring omits the below-plan condition (outlived stretch, warm house returns 'dhw').
- A04-4 store.py C2: module docstring names ``apply_cooling_rate`` (defined nowhere in production) and "~11 Store reads" (23 constructions).
- A04-5..9 C5: >40-word sentences: sensor 30, sysid 50, pump_arbiter 32, store 10, services 10.

Every perturbation was run in a private worktree (A04/pt, removed at the end), both readings quoted in the finding.

## Ledger rows marked stale or unverifiable (not filed as findings)
- services.py module docstring: "Moved verbatim ... bodies byte-identical" is history no longer true (the 18-service count holds: null_registered=18).
- sensor.py MixedHotWaterSensor docstring: the historical "270 litres and 33.8 shower minutes" for the 55 C default; this tree's defaults give 300 L / 37.5 min (`dhw_mixed_litres(ThermalParameters(),55,40)`=300.0, tank 200 L, 8 L/min). Past-tense history, C4-type.
- sysid.py slab_mode_one_state_identifiability: "every shipped preset's tau_fast is 0.9-3.7 h" names no enumerable preset set (unverifiable).

## Non-findings (checked, held)
- services.py "eighteen services": AST count of registrations = 18; "Ten actions ... admin": 10 async_register_admin_service calls.
- store.py: `_poisoned` on (True,'NaN','Infinity','1e300',nan,1e15,1e15-1,'abc') -> [F,T,T,T,T,T,F,F] as its docstring says; `_sanitize` drops a poisoned key and nulls inf; epoch-ms 1.8e12 < ABSURD 1e15; "timedelta.max is ~270 times as long" = 273.8; "1.2 * 1.5 is 1.7999999999999998" (VENT_CUSUM_THRESHOLD_C 1.2, STAT_CAP_FACTOR 1.5) evaluated true; "eight weeks" = RING_SIZE 8 x 7 days; Arm 5 / Arm 6 exist in tests/finite_boundary.py; hacs.json floor 2025.6.0 matches store.py, services.py and sensor.py's floor claims.
- sensor.py: ThermalState defaults 55/40/22/21 C (thermal_model.py:2035-2047) as both mixins say; 96 plan points (24 h horizon / 15 min); "(lifetime)" names present in translations; four stat_kind headline sensors; HEAT_PUMP_ACTION_STATES in const.py.
- sysid.py: _excursion_weight(0.8)=1.0, (0)=0.3 as documented; UA bar log(1.10); _slab_refusal bands equal the comment at 789-798 (UA 0.01-5, tau 0.1-200); defaults slab 5.0 / 0.8 as _sizing_model says; 5 sweep levels; SIZING_NOISE_HEADROOM 0.15 = 3 x 0.05.
- pump_arbiter.py: gate 25 C flow / 20 C return (25-5); switch_supply callers = early_cutoff + write_supply (coordinator._write_supply); VERDICTS hold delivered/device-fault; 30-min cycle default.
- Identifier resolution: c2.py resolved 1130 backticked identifiers/roles/paths across the 815 units; 4 checker misses were verified present (an entity id, a HA service name, a dev/ harness path x2).

## Method and honesty note
All five files were read in full and each unit judged against the code it sits on. Executed checks: the four C1/C2 harnesses, the C5 harness, the identifier resolver (c2.py, lenient: any occurrence in production/tests/tools counts, which is why it missed apply_cooling_rate; the store harness checks definitions), and the spot evaluations listed above. The 774 "true" rows are true by reading plus identifier resolution, not each by an individual executed behaviour check; that is the coverage gap of this seat.

## Coverage gaps
- not_reached: none (815/815 rowed and read).
- Thin: behaviour claims inside long module docstrings (pump_arbiter.py:1-141, sysid.py class docstrings) were checked by reading against the named functions, not by driving each sentence.

## Exposure
While grepping the baseline for ``apply_cooling_rate`` the output included text from dev/audit/rounds/round11 (a D1-s2-01 mechanism about store.py `_poisoned`/NaN) and a round-3 D11 PR body. Not used as a lead; the current `_poisoned` handles NaN (checked above).

## for D6
No docs were read; nothing to hand over.
