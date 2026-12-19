# D4-k2 seat C — non-findings and coverage (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674)

Harnesses (both in `/home/user/wt/dev/audit/rounds/r12pre/D4-k2/C/`):

- BP: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/C/blueprints.py`
- CARD: `T=$(mktemp -d); export HPO_PLANDATA=$T/plandata.json; PYTHONPATH=tests/hastub python3 tests/plan_view.py >/dev/null && node dev/audit/rounds/r12pre/D4-k2/C/card_config.mjs`

Machine readings (shared box, counts only): load1 0.07–0.12, thread_factor 1.000, swapins 0.

## Cell 1: blueprints, checks that held

| check | command | number |
|---|---|---|
| Inputs per blueprint | BP | charge_ev 4, economy_mode 5, notifications 8, notify_on_manual_plan 2, notify_wood 7; total 26 |
| I3: every input has a name | BP | inputs_missing_name=0 |
| I3: every input has a description | BP | inputs_missing_description=0 |
| I3: a default wherever one is safe | BP | inputs_no_default_safe=0. The 3 inputs without a default are charger_switch (switch), notify_entity (notify) and notify_device (mobile_app device). The integration has no safe value for any of them. |
| Entity defaults resolve to an entity the real `async_setup_entry` registers (84 entities on coord_all_features + wood + main fuse) | BP | entity_default_unknown=0, entity_default_domain_mismatch=0 (4 defaults) |
| Attributes a blueprint reads exist on the default entity's real `extra_state_attributes` (manual_override, cheaper_windows, lighting_start, lighting_end) | BP | attr_refs_unknown=0 |
| Event types the notifications blueprint triggers on are in `notifier.EVENT_DATA` | BP | event_types_unknown=0 (5 events) |
| `data.<key>` read per branch is in that event's EVENT_DATA | BP | event_data_keys_unknown=0 |
| `heatpump_optimizer.set_mode` exists; blueprint select options equal services.yaml `mode` options | BP | service_unknown=0, select_options_mismatch=0 |
| Harness self-test (not a finding): a bogus default, a bogus attribute, a bogus event key and a bogus mode option in a temp copy (`--bp-dir`) | BP --bp-dir | entity_default_unknown 0→1, attr_refs_unknown 0→1, event_data_keys_unknown 0→1, select_options_mismatch 0→2 |
| Comfort `cause` values the blueprint branches on (idle_fuse, idle_other_channel, idle_solar, idle_dearer, idle_coasting) are payload reason codes | grep `REASON_IDLE_` in payload.py | 5/5 present (payload.py:83-87) |
| Wood window items carry `start`/`end` ISO strings, which the template reads | wood_fuel.py:607-614 | holds |
| Input grouping (I1): related inputs are adjacent in every file. The 5 event toggles sit together, then quiet start/end. Replan toggle, then follow-up time. | BP | inputs_in_sections=0. No HA input sections are used. With at most 8 inputs and adjacency holding, I1 passes. Not a finding. |
| Number ranges: kW 0–63 step 0.1 with unit; price 0–10 step 0.01 | BP | number_inputs_without_unit=2 (economy_mode price_high, price_back_down). Their unit is the user's currency/kWh, which a selector cannot know, and both descriptions state it. Held, not a finding. |

Limits: there is no HA runtime, so trigger firing, template rendering and the mobile_app service-name derivation (`notify.mobile_app_{{device_attr(name)|slugify}}`) are inferred, not executed. HA cannot validate across inputs, so the start/stop and price high/low hysteresis inputs cannot be held ordered. Each description warns about this. Not measured.

## Cell 2: card configuration side, checks that held

| check | command | number |
|---|---|---|
| Wrong-typed values of the 10 validated keys are refused with a message quoting the key | CARD | malformed_rejected_named=13, malformed_rejected_unnamed=0 |
| cfg_* errors exist and are translated in all 6 dictionaries (en sv de fi nb da), quoting their key | CARD | cfg_error_probes=72, cfg_error_untranslated=0, cfg_error_unquoted=0 |
| F3 naming: hours names its range (1–168), booleans name true/false, entity ids name the expected type | CARD (en strings at card.js:896-916) | holds |
| Editor labels resolve in all 6 languages (no raw `editor.*`/`series.*` key, no English fallback) | CARD | editor_label_raw_keys=0, editor_label_english_fallback=0 over 23 fields × 6 languages |
| Editor round trip: the config the editor emits after each of 13 single-field edits passes setConfig | CARD | editor_roundtrip_rejects=0 of 13 |
| getStubConfig passes setConfig | CARD | stub_ok=1 |
| An empty house (preview) shows the diagnostic naming `space_entity` | CARD | stub_preview_names_key=1 |
| No console error across all probes | CARD | console_errors=0 |
| Editor offers every documented option (docs/dashboard-card.md:1184-1197 table vs `_onValueChanged` key list + series) | enumerator below | 11/11 |
| Editor plan pickers are filtered to `integration: heatpump_optimizer, domain: sensor` | card.js:20165 | holds (but see D4-k2-C1: 62 offered, 3 valid) |

Observed, not a finding: unknown (typo) top-level keys are accepted silently (typo_keys_accepted_silently=4 of 4). The HA core cards' setConfig also tolerates unknown keys, and no criterion requires their refusal.

Not examined (out of the M2 cell): plotted states, `getCardSize`, and the absence of `getGridOptions` for sections-view sizing. That last one is a layout lead for the step-1 seat, with no harness.

## Coverage

| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| C1 blueprint files | `ls blueprints/automation/*.yaml` | 5 | 5 | 0 |
| C1 blueprint inputs | `python3 -c "import yaml,glob;L=type('L',(yaml.SafeLoader,),{});L.add_constructor('!input',lambda l,n:None);[print(f.split('/')[-1]+':'+k) for f in sorted(glob.glob('blueprints/automation/*.yaml')) for k in yaml.load(open(f),L)['blueprint']['input']]"` | 26 | 26 | 0 |
| C2 card config keys | `{ awk '/^    for \(const key of \[$/{f=1;next} f&&/\]\) \{/{exit} f' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js \| grep -oE '"[a-z_]+"' \| tr -d '"'; echo series; }` | 11 | 11 (type probes on all 11; editor field and round trip on all 11; error strings on the 10 validated) | 0 |
| C2 editor fields (incl. 12 series toggles) | CARD `editor_fields` | 23 | 23 | 0 |
| C2 languages | `grep -oE '^  [a-z]{2}: \{' heatpump-optimizer-card.js` | 6 | 6 | 0 |

redispatched: none handed over.

exposure: read `docs/dashboard-card.md` (lines 1119-1300, the card's configuration section) to compare documented options against accepted ones.

Note on the shared worktree: during the P3 perturbation run, `git diff --stat` also listed `custom_components/heatpump_optimizer/translations/en.json`, which this seat never touched. The file was clean again at the next status check, so presumably another seat perturbing in the same tree at that moment. The baseline re-run straight after matched the baseline readings exactly.

DX0 count: 0
