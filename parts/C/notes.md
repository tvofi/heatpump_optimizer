universe=931 examined=931

Seat D6-s1, part C. Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. The units are RELEASE_NOTES.md (596), docs/heat-curve.md (139) and docs/setup.md (196).
Each unit's verdict is in /tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partC/rows.tsv. The counts are: 11 false (findings F1-F5, in findings.jsonl order), 121 headings (not claims), 304 doc units read and found to hold or to carry no falsifiable fact, and 495 RELEASE_NOTES units read as historical claims, checked against their tag where cheap (listed below).
The harnesses are in /tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partC/h/. Run them from a worktree root with PYTHONPATH=tests/hastub. Perturbations were run in /home/user/wt-C, which was reset after each one.

## Non-findings: claims checked that held

### docs/setup.md
- The links and anchors all resolve: 37 relative links across the three pages, including README#installation, #quick-start--the-first-30-minutes, #changing-settings-after-setup, the configuration.md anchors, the img/setup/*.png files and the in-page TOC anchors. `python3 h/links.py` gives `RESULT links_ok=37 broken=0`.
- Screen 1 matches config_flow._user_credentials_fields and en.json config.step.user: the fields and labels; the price-source options 'Tibber' and 'Price entity (Nord Pool or similar)'; Tibber as the default source; the weather entity as vol.Required; scenario_savings_enabled offered only on a fresh setup, going to async_step_scenario_savings next (scenario_offer.after_user_step); and 'Entity names use the fixed device name, Heat Pump Optimizer' (coordinator.device_info name=).
- The Tibber check: validate_tibber_token returns invalid_auth only for 401/403 or an errors payload, and cannot_connect for everything else (config_flow.py:410-439). The raw_today/raw_tomorrow attributes are read in price_model.py:864.
- Screen 2 has three sections, indoor/solar/plant, named 'Room temperatures', 'Solar forecast' and 'Heat pump and tanks' (en.json sections; config_flow._USER_SENSORS_GROUPS).
- The finish_setup menu offers at most five entries. Quick setup and both AI entries appear only while CONF_BUILDING_STRUCTURE is not yet in the data, and the AI Task entry only when assistant_flow.ai_task_available (config_flow.py:2958-2963). The labels match en.json.
- The AI assistant: the format is hpo-suggest/1 (assistant.py:39); the prompt-plus-brief cap is 12288 B ('12 kB'); 12288/3 is about 4.1k tokens, so 'at least 8k' is consistent. The setup catalogue holds only the quick-setup questions, so no comfort or hot-water temperatures are offered (assistant.py:711-742). AI_TASK_TIMEOUT_SECONDS=60 is 'a 60-second limit'.
- Every route ends on setup_overview: finish_now goes to setup_overview, and weather_sensitivity goes to setup_overview.
- Options menu: setup_overview and then quick_setup sit under 'System overview & setup', so Quick setup is the second page of the first group. 'AI setup assistant' is under the same menu. settings_index.pages_of(_MENU_NODES) gives 29 leaf pages, matching '29 options pages'.
- The five quick-setup questions and their defaults match quick_setup.SHIPPED_ANSWERS (off/off/on/off/off). Buffer 'yes' gives QUICK_SETUP_BUFFER_VOLUME=500.0, DEFAULT_BUFFER_TANK_VOLUME=35.0, and the store gate needs a throttling valve. The wood-buffer two-tank gate is throttling plus two_zone plus a probe (thermal_model.topology_layout). The questionnaire has six questions (en.json quick_setup data). On one wood probe, doc_claims' existing check passes the 5 °C and 'bottom alone gives no estimate' claims.
- The device pre-fill: an empty pick declines and goes to finish_setup; a device that fills too few roles is refused with prefill_device_unreadable; DEFAULT_PREFILL_OFFER=False ('off by default'); Quick setup enters device_prefill directly. Each of the doc's six table keys can be suggested (null control of F4).
- The temperature page has seven fields (en.json config.step.temperature). The wizard order is temperature, then the building menu (questionnaire or raw thermal values), then building_extras ('Your heat pump'), dhw, weather_sensitivity and setup_overview.
- 'Heat-curve control and compressor frequency control are not asked during setup': there is no config-flow step for either.
- Supported-installs table: tests/doc_claims.py already pins it as the generator's output. I did not re-derive it.

### docs/heat-curve.md
- Options table: the defaults and ranges match const.py:1729-1756 and config_flow.py:1821-1836. QoS is 1 (0-2), retain off, displace min -20 (-30..0), max +20 (0..30), tau 1.5 h (0.25-6). The offset band is 3 K (0.5-5). Persistent: band 3 K (0.5-5), 12 writes a day (0-48), dwell 60 min (15-360). The topics are empty with no default. The labels quoted ('Heat-curve offset entity', 'What the entity is', 'Largest offset written to the entity', 'Largest displacement of a stored parameter', 'Least time between writes to a stored parameter', 'Most writes a day to a stored parameter') match en.json options.step.heat_curve. The page title 'Heat curve control' sits under the 'Heating system & building' menu.
- 'All eleven settings': the page has 8 MQTT/range rows plus entity, kind and offset band, which is 11. The 3 persistent rows are conditional (when=_heat_curve_persistent), and the page says so in the persistent section. Held.
- heat_pump_on is (space+dhw) > MIN_RUNNING_DRAW_KW=0.1 (thermal_model.py:1221-1245). The displace mapping (optimizer._power_to_displace_schedule) normalises between d_min and d_max; the wind/rain/solar bias applies for the first 8 h; there is a sub-zero nudge of min(2, 0.08·|T|); and a first-order lag uses alpha=dt/tau.
- The learned bias is applied before the clamp and the round (coordinator.py:7487-7494), and curve_learning clamps it to [-4, 0] ('may only cool'). Comfort is min(4.0, max), boost is max (coordinator.py:4180-4187). The peak guard uses PEAK_GUARD_DISPLACE_NUDGE_C=2.0.
- The status payload parse accepts displace, command.displace, effective_displace, or a bare number (coordinator.py:545-575).
- Sensors 'Heat-Curve Displace' and 'Heat-Curve Effective Displace' match en.json; both are diagnostic and gated on the topic or entity slots (sensor.py:68-75, 1447-1490). The effective-displace attributes carry command_topic and state_topic.
- The offset entity: range_excludes_zero applies at save (config_flow.py:2342) and at each write; the units are K/°C/none at 1.0 and °F at 1.8 (heat_curve.py:75-79); HELD_GRACE_S=90; the loop cap is int(2·1440/interval), which is 96 at DEFAULT_OPTIMIZATION_INTERVAL=30.
- Persistent: writes_today+2 > budget is refused, so 0 and 1 both write nothing; the dwell is in minutes. The MQTT restorer publishes displace 0, with retain as configured (also pinned in tests/features.py:44656-44700).
- Luxtronik arithmetic, recomputed: E/F 30/22 at 8.25 °C gives 27.12, and at 6.5 °C gives 27.59. Raising F from 22 to 23 adds 1.15, 1.25 and 1.35 K at -10, 6 and 15 °C. 12·365·15=65,700, which is 66 % of 100k. 7000/365 is about 19.

### RELEASE_NOTES.md (historical claims checked at their tag where cheap)
- Merge counts and PR lists: 39 sections state 'N merges since vX'. 37 match git first-parent PR merges, and every PR merged in each range is named (`h/rn_merges.py`). The 2 that do not are F5.
- v10.1.17: 16 services, of which 8 are registered admin and the 8 named stay open (git show v10.1.17:services.yaml and services.py). hacs.json homeassistant=2025.6.0 at v10.1.17.
- v10.1.16: set_boost 15-480 min (boost.BOOST_MIN=15 min, BOOST_MAX_HOURS=8 at the tag).
- v10.1.15: fault_hold defaults to True; FAULT_HOLD_AFTER=10 min at the tag; the pump_fault_hold repair exists at the baseline.
- v10.1.12: the away_invalid_return_time translation exists at the tag; quality_scale is gold with strict-typing todo at the tag.
- v10.1.17: no_cooling_circuit defaults off and is offered only with a mode entity; RETRY_MINUTES=5.0.
- v10.4.5: UNLOAD_GRACE_S=300 ('five minutes').
- v10.3.1: fi/nb/da each lack 0 strings.json keys at the tag.
- v10.4.17: '#4324 leaf setup page ids unchanged': the options steps at v10.4.16 vs v10.4.17 lose only 'advanced' (a menu) and gain only menu_* steps.
- Labels and entities named in the notes exist in the baseline en.json or the card: 'Only plan hot water for set times', 'Heat pump performance map (COP)', 'The map's values include defrost', 'No cooling circuit', 'Duty under way', 'Pump Duty Step', 'Second Heat Source', 'Second Heat Source Manual Control', 'DHW Heating Cost (next 24 h)', 'DHW Cost (lifetime)', 'DHW Energy (lifetime)', and the card's 'Home Assistant is starting...' and 'Calculating the first plan...'.
- I grepped all 98 backticked identifiers in RELEASE_NOTES (option keys, attributes, files, services) across the tree. All resolve. The one apparent miss, `heatpump_optimizer.set_boost`, exists as the set_boost service.

## Leads (outside the cells, no harness)
- custom_components/heatpump_optimizer/quick_setup.py module docstring: 'The full initial wizard is eleven pages'. Owner: D6 part 3 (comments). Not counted here.
- docs/heat-curve.md#a9e85125aa ('Every source of the displace reaches it unchanged: ... the fixed modes ...') is only partly true. The off mode does not reach the entity with its fixed value: publish skips the entity on mode_off and the off restore writes 0. This is the same mechanism as F1, so I did not count it separately.

## Coverage gaps
- External links (developer.tibber.com, github.com/strutsfarm/ecl110) are not reachable: the HEAD requests return 403 from the sandbox proxy. Not verified.
- The live Pages site is not in this part's cells and was not fetched.
- RELEASE_NOTES: 495 historical units were read, but only the claims listed above were executed against their tag. The PR descriptions of solver, learner and tooling behaviour (for example '0.05 K' in #4183, '18 persist handlers' in #3845, the Open-Meteo two-decimal rounding in #4286) were not re-derived at their tags, because a per-claim tag checkout was not cheap. They are not_reached for execution and examined for reading.
- I did not run text_ledger.py check --plant. The brief's output contract asks for findings.jsonl and notes.md; rows.tsv carries one verdict per unit for all 931.
- External sources cited in heat-curve.md (python-luxtronik commit, Daikin/NIBE/Micron documents, the handoff-body research id) are not checked; they are outside the tree.
