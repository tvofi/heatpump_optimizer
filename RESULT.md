status: partial (design only; no production/golden edits; R13-CLEAR-FIRST-SETUP absent from roster; 32-zone byte budget unmeasured; native copy review owed)
bases: ROOM-LAW d54587cec616; NZONE-PUBLISH 29bf5b4a4d4c; design/r13-nzone-room-law 357080e8c3; roster 846b108c502c
target: refs/heads/probe/agy-nzone-form-design
files: NZONE_FORM_DESIGN.md, STRINGS_PLAN.tsv, RESULT.md, logs/receipt.txt
strings: 36 rows across 6 languages (en, sv, de, fi, nb, da); placeholder parity verified
steps: zone_groups (master off-switch + early override), zone_group (+zone_sensor_entity, control_mode monitor/climate, climate_entity, min_flow_share), zone_control_confirm (warning)
defects_found: flow_target_needs_two_zone checks two_zone_enabled instead of several_zones at config_flow.py:2462,3733 and modbus_prefill.py:252
defect_2: zone_answers.py / zone_flow.py lack sensor_entity field despite ZoneGroupSpec.sensor_entity (zone_groups.py:104)
buffer_note: thermal_model.buffer_is_store (317-328) is False on direct houses; confirm single has_buffer_tank predicate for min_flow_share gate
owner_ruling: 7 of 10 shadow days default (gain > 1 %, run finished, emitter confirmed, no-run != no-gain); override behind warning; safety limits unchanged
bindings: ZONE_CONTROL_MODES, MIN_FLOW_SHARE_BOUNDS in zone_groups.py; SHADOW_DAYS_* and ZONE_REFUSAL_REASONS in room_alloc.py; no services.yaml zone service exists
card: extend ZoneView (payload.py:1162 on 29bf5b4a4d4c) and render one status line in zoneFacts (card.js:7282)
verify_cmd: python3 verify_nzone_design.py
verify_rc: 0 (placeholders, 6 langs, line citations, hygiene all clean)
verify_log: logs/receipt.txt
