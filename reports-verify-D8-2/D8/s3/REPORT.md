# D8-s3, round 13: enabled by default, roles, and the matrix (D8.M4, D8.M5)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Two findings, 9 non-findings, three leads. All 1152 cells of `python3 tools/audit/enumerate.py d8-cells` examined for both steps; C1 and C2 examined; nothing unfinished.

## Method

Every platform's real `async_setup_entry` runs over 17 houses: the ordinary install, 12 features turned on one at a time (three valve modes, power meter, tariff, fuse, PV, frequency, heat curve, wood, probes, room list) and hybrid, duty, two-slab and no-hot-water houses. `m4_defaults.py` registers the entities at setup, then turns the feature on. It models Home Assistant's registry rule that an entry already present keeps its enabled state; that rule is a model here, not a run against Home Assistant itself. `m4_card_advisor.mjs` renders the shipped card's Advisor tab in the test DOM.

Two features showed no sensor with a value in these houses: PV (its summary is written by a solve, which these houses do not run) and compressor frequency (it needs a learned map). `hidden_with_value` therefore does not count their sensors.

## Findings

### D8-s3-01 (medium, bug): Defaults that follow an input open after registration, so the sensor stays off; the card says nothing to do

Nine sensors whose enabled default follows a configured input stay registry-disabled when that input is added in Options after setup, and for three of them the card reads the sensor without saying it is off: with a manual mixing valve the Advisor tab says there is nothing to do while a valve recommendation is waiting.

Home Assistant reads entity_registry_enabled_default only when an entity is first registered. The integration creates the sensors at setup, and nothing in it enables a registry entry later. The mixing-valve mode and the heat-curve topics are Options-only (the setup assistant excludes the valve mode explicitly), so _MixingValveGate and the heat-curve gates cannot be open at first registration in the normal flow. The probe gates open only if the probe was picked at setup. In the card, advisorRow returns null for a missing entity, and ADVISOR_OPT_IN offers an enable row for wood, fuse and frequency but not for the valve.

- Value: 3 sensors hidden with a value, read by the card, with no enable row; `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m4_defaults.py`
- Perturbation: --perturb: store the same features before first registration, as if setup had asked for them -> 0
- Property: When a feature or input is configured after setup, every sensor whose default follows it is either enabled in the registry or named to the user as switched off, and the card never reports nothing to do while such an advisor holds a recommendation.
- Fix scope: When an options change opens a gate, enable the entries still disabled by the integration (never one the user disabled), or name them to the user. Give the card's valve advisor the same enable row the other three have. The six static default-off sensors in hidden_with_value are documented as opt-in and are a separate choice.

### D8-s3-02 (low, hygiene): The gate check that no card-read sensor is off by default does not see the card's suffix reads

The check 'nothing the card addresses is disabled by default (#1335)' in tests/entities.py passes while the card reads six default-off sensors by suffix, none of which is in the set the check examines.

_card_ids collects ids spelled in full and the HEADLINE_SUFFIXES list. The card builds other ids at run time from ADVISOR_SUFFIXES, ADVISOR_OPT_IN and the history sources. The card's own comment relies on this check to refuse such a read.

- Value: 6 default-off sensors read by the card and unseen by the check; `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m5_gate_reads.py`
- Perturbation: --perturb: spell each suffix the card reads as a full id in the text handed to the check's parser -> 0
- Property: The set the check examines contains every entity the card can read, however the card builds the id; a default-off member is allowed only where the card names it to the user as off.
- Fix scope: Derive the check's set from every suffix literal that is a translation key, and allow a default-off read only where the card offers an enable row.

## Non-findings

- Each published temperature follows the sensor assigned to its role over two cycles with changed readings, the climate entity included. role_misrouted=0 of 16; swapping the room and tank sensors gives 8. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m4_roles.py`
- An empty role never publishes another sensor's reading as its own: its entity is unavailable or has no value. empty_role_unsaid=0 of 6. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m4_roles.py`
- A probe configured at setup has its sensor enabled at first registration. role_configured_but_default_off=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m4_roles.py`
- The entities the README lists for the first week, as card headline or as backing the card are all on by default. first_hour_default_off=0 of 6. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m4_defaults.py`
- A fresh install with hot water has no enabled entity that is unavailable without saying what it waits for. fresh_enabled_without_answer=0; fresh_default_off=20 of 84, the README's own figure. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m4_defaults.py`
- No default-off sensor holds a value on the ordinary install, except the documented duplicate Upper Floor Temperature. off_while_alive=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m5_matrix.py`
- Every cell's entity is built in one of 17 houses, its name and state labels resolve in its language, its states are options of the entity, and its attributes are published. cells_examined=1152, 0 violations in 6 classes; removing one Danish name gives 1. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m5_matrix.py`
- The matrix is deterministic and opens no network connection, so it can become a tests/ script. two runs gave byte-identical ledgers; default_unstable=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m5_matrix.py --ledger FILE`
- Two sensors swapped between roles inside their physical windows raise no input problem. This is the stated design: the windows refuse fault codes 'rather than judging the plant'. Not counted as a defect.. 1 comment; the swap arm of m4_roles.py moves 8 of 16 published values. `grep -n -B2 -A8 'Physical windows, degC' custom_components/heatpump_optimizer/const.py`

## Leads

- D8-s2, `custom_components/heatpump_optimizer/translations/sv.json`, entity.binary_sensor.mold_floor_breach.name: The Swedish (Mögelgolv), Norwegian (Gulvgrense) and German (Bodengrenze) names seem to translate 'floor' as the floor of a room, where a lower limit is meant; da and fi use a word for limit.
- D8-s2, `custom_components/heatpump_optimizer/translations/sv.json`, entity.sensor.wood_burn_advisor.name: 'Vedeldning, natt råd' splits a Swedish compound word and differs from the 'rådgivare' used for the other advisors.
- D6-s1, `README.md`, Valve Target Recommendation row: The row says a valve-less install gets no hidden sensor, but the sensor is created disabled there. Unlike the heat-curve rows, it does not say the sensor must be enabled by hand after the valve is configured in Options.

## Harnesses

- `dev/audit/rounds/round13/D8/s3/common.py`
- `dev/audit/rounds/round13/D8/s3/m4_defaults.py`
- `dev/audit/rounds/round13/D8/s3/m4_roles.py`
- `dev/audit/rounds/round13/D8/s3/m4_card_advisor.mjs`
- `dev/audit/rounds/round13/D8/s3/m5_matrix.py`
- `dev/audit/rounds/round13/D8/s3/m5_gate_reads.py`

`common.py` holds the shared builders and prints no result.

## Unfinished

None.

## Exposure

No earlier report was read. Comments in the tree that cite earlier audit ids were seen in `tests/entities.py`, `sensor.py` and `const.py`.
