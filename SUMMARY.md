STATUS: FINAL

# R12 pre-intake finder: D8, slice 2 of 3

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. `dev/audit/config/scopes.json`
gives D8 a `seats` map (s1, s2, s3); slice 2 owns index 1 = **s2**, files `**`, step **M3**
(the brief's method 3: ordering and naming). M1/M2/M4/M5 belong to the other slices and were not measured.

## Items covered

- d8-cells universe: `python3 tools/audit/enumerate.py d8-cells` -> **universe=1110 examined=1110**
  (185 strings.json entity facets x 6 translation files). Each cell checked for presence, placeholder
  set equal to strings.json, and a translated name identical to English. 6 cells
  (`climate.heat_pump_optimizer attr=preset_mode`, all languages) carry no text in strings.json either:
  a state-only attribute block, counted `cells_no_en_text`, not a gap.
- Constructed entity set: 7 cells = `tests/golden.py:coordinator_scenarios()` (6) + `coord_max`
  (all_features + DHW, two-zone, grid fee, a room list, pump duty control, hybrid source), every platform
  through its real `async_setup_entry`: 84 entities per golden cell, 91 in coord_max; 6 languages each;
  all entities and the enabled-by-default subset (`--enabled`).
- Whole-tree strings.json vs every translation file (2095 leaves): key parity and placeholder parity.
- Two-entry configuration: 84 + 84 entities.

Harness commands (from the baseline root): `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round12/D8/k2/m3.py [--enabled]`
and `.../two_entries.py`; copies are under `harness/` in this ref.

## Findings: 2 (findings.jsonl)

- D8-k2-1 (low): sensor and switch `hybrid_source` share the display name "Second Heat Source" in all 6 languages.
- D8-k2-2 (low): a second entry's 84 entities carry friendly names identical to the first's and request the same entity_ids (fixed device name; documented, consequence for multi-entry not).

DX0-territory findings: 0.

## Non-findings examined (baseline readings of m3.py)

- family_split_{en,sv,de,fi,nb,da} = 0 in every cell, all and enabled-only (declared families: overrides else lead token, >=2 constructed members, language collation as tests/entities.py). Counter moves: renaming sensor.learning_observed_cop to "Observed..." gives family_split_en=7 (one per cell).
- id_family_split = 0 (entity_id sort, per platform, every family).
- dup_entity_id = 0; untranslated = 0 (every constructed translation key has a name in strings.json and all 6 files).
- dup_name per platform = 0; dup_state_text = 0 (no two states / attribute states / attribute names of one entity rendered alike, any language).
- option_untranslated = 0, state_orphan = 0 (sensor `options` vs strings.json states, constructed set).
- cells_missing = 0, cells_placeholder_mismatch = 0, cells_name_same_as_en = 0 over the 1110 d8-cells.
- Whole tree: translations missing 0 / extra 0 / placeholder mismatch 0 for da, de, fi, nb, sv; en.json identical to strings.json (0 differing leaves).
- Card ids: all 6 full entity ids the card spells exist in the constructed set; HEADLINE_SUFFIXES (4) resolve to the Plan family; `_space_heating_plan`/`_dhw_heating_plan` are legacy fallbacks beside the current `_plan_*` ids.
- Climate preset states: auto/economy translated by the integration, comfort/boost left to HA core (climate.py:76-82 states so).

## Leads (outside M3, no harness)

- D4/D12 seat, `www/heatpump-optimizer-card.js` id-suffix discovery: with D8-k2-2's second entry, HA registers that entry's ids with a `_2` suffix; whether the card can address the second entry was not measured.

## Coverage gaps

None within M3. Time cut nothing. Steps M1, M2, M4, M5 are other slices' cells, not_reached by design.
