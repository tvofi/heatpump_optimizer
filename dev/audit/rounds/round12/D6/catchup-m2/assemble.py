#!/usr/bin/env python3
"""Writes REPORT.json and REPORT.md from the committed *.out files and rows.tsv (no measurement of its own).
RUN (export root): python3 dev/audit/rounds/round12/D6/catchup-m2/assemble.py"""
import csv, json, re, collections, subprocess
from pathlib import Path
H = Path(__file__).resolve().parent; REL = "dev/audit/rounds/round12/D6/catchup-m2"
SHA = "d8af6f3341834f62e33cd4fb592d1e2929ca4a17"
R, U, PT = {}, {}, {}
for f in ("findings.out", "findings2.out", "findings_card.out"):
    for m in re.finditer(r"^RESULT (\S+?)=(\S+) ?(.*)$", (H / f).read_text(), re.M): R[m[1]] = m[2]; U[m[1]] = (m[3].split(" (")[0] or "count", f)
for f in ("findings.perturb.out", "findings2.perturb.out"):
    for m in re.finditer(r"^PERTURB (\S+): (\S+) -> (\S+) OK", (H / f).read_text(), re.M): PT[m[1]] = m[3]
for m in re.finditer(r"^RESULT (\S+?)=(\S+)", (H / "findings_card.perturb.out").read_text(), re.M): PT.setdefault(m[1], m[2])
C = "custom_components/heatpump_optimizer/"
S, EN, CARD = C + "strings.json", C + "translations/en.json", C + "www/heatpump-optimizer-card.js"
CFG, HIW, HC, DC = "docs/configuration.md", "docs/how-it-works.md", "docs/heat-curve.md", "docs/dashboard-card.md"
# id, severity, class, bug?, names, title, claim, symbol, mechanism, perturbation, null, property, fix, files, class_guess
F = [
("s1-81","medium","bug",["fee_rules_refused"],"Documented one-per-line time-of-use fee rules are refused",
 "The docs, the field hint and the error text all say one rule per line, but a rule that starts with a time on the line after a rate is merged with it and refused.",
 "grid_fee:parse_rules","parse_rules turns newlines and ';' into commas and then reads a comma between two digits as a decimal comma, so '= 0.25\\n22:00' is never split. The options page answers invalid_grid_fee_rules; GridFeeSchedule.from_config would price such a stored text at zero. Workaround: ', ' between rules, or start the next line with a month or weekday.",
 "parse_rules splits on newline and ';' before the decimal-comma rule","the same rules joined by ', ' or '; ': 0 refused","Every separator the text offers splits two valid rules, whatever character each begins or ends with","Split on newline and ';' first, then on commas not between digits",[CFG,S,EN,C+"grid_fee.py"],"new"),
("s1-82","medium","bug",["lag_fraction_error"],"Heat-curve lag model advances half as fast as documented at the default interval",
 "heat-curve.md says the effective displace moves interval / time constant each interval; at the default 30 min interval it moves half of that, at 60 min a quarter.",
 "coordinator:_update_current_state","update_ecl110_displace_state gets the 0.25 h plan step once per optimization cycle, with no elapsed time; an extra refresh advances it again. Readers are the Effective Displace sensor and attributes, not the solver.",
 "pass the optimization interval in hours","15 min interval: ratio 1.0","A state advanced once per cycle uses the elapsed time of that cycle","Advance by elapsed time; also correct heat-curve.md:162-164, which says the model prices the tracked state (the plan starts its own filter at 0)",[HC,C+"coordinator.py"],"N-step-grid"),
("s1-83","medium","bug",["learners_not_restored"],"\"Every learner\" is rolled back, but five learned values keep the drifted value",
 "README, index.html, how-it-works, configuration.md and the service text say every learner is snapshotted and restored; five learned quantities survive a successful restore.",
 "coordinator:_learner_snapshot_payloads","No payload for the duty_switch store (duty directions, hot-water approach) or room_source store (surface coefficient, decay hours); cop_baseline_measured is in the snapshot but not applied.",
 "add the missing payloads and apply cop_baseline_measured","loss scale, solar aperture, curve bias and hot-water profile are restored","Every persisted learned value is in the snapshot and applied on restore, or the text names the exception","Snapshot and restore the two stores, or state the exceptions wherever 'every learner' is claimed",["README.md","docs/index.html",HIW,CFG,S,C+"coordinator.py"],"new"),
("s1-84","medium","bug",["ha_stop_writes_missing"],"Docs promise values are written back when Home Assistant stops; nothing is written",
 "configuration.md:1024 and heat-curve.md:216, 224 and 290 say a Home Assistant stop writes the found values back; no actuator is written.",
 "__init__:async_unload_entry","Restoring lives in async_unload_entry. Home Assistant's own stop only calls ConfigEntry.async_shutdown, which does not unload; the integration's two stop listeners write nothing. The comment at __init__.py:422 makes the same assumption, and README.md:1310 says the opposite of these pages.",
 "run the unload restore on stop (in the harness's stop)","entry unload and disable: written back","What the docs say happens at a Home Assistant stop is what a stop does","Owner decides: restore from a stop listener, or correct the three passages and the comment",[CFG,HC,C+"__init__.py"],"N-unreleased-hold"),
("s1-85","low","hygiene",["removal_handed_back"],"README says removal leaves the last command in force; removal hands the actuators back",
 "README.md:409 says the pump keeps its last command and nothing but a heat-curve entity is restored on removal; ten actuators are changed back.",
 "off_restore:async_unload","async_unload_entry runs every registered restorer: supply switch, pump mode, set-points, pumps, frequency, valve, disinfection switch, curve entity and MQTT displace.",
 "off_restore.async_unload does nothing","","The removal section lists exactly what removal writes","Rewrite the README bullet from configuration.md's restore section",["README.md"],"new"),
("s1-86","medium","hygiene",["fuse_ceiling_without_guard"],"how-it-works calls the main fuse a hard ceiling, but the plan exceeds it by default",
 "how-it-works.md:873 says entering amperes and phases becomes a hard per-step ceiling; with 16 A single phase (3.68 kW) the plan reaches 5.0 kW.",
 "coordinator:_fuse_kw","The cap also needs fuse_guard_enabled, off by default. That section never names the switch, and the amperes field's own text says 0 keeps the guard dormant.",
 "fuse_guard_enabled on by default","guard on: 3.68 kW","A protection the docs state is active under exactly the settings they name","Name the switch and its default in how-it-works and on the amperes field",[HIW,CFG,S],"new"),
("s1-87","low","hygiene",["fire_confirmations","cop_floor","single_step_actuated","start_profiles","irradiance_sensor_horizon","price_factor_guard","open_window_freeze"],"how-it-works.md: seven mechanism sentences the code contradicts",
 "Seven sentences of how-it-works.md state a rule the driven module does not follow (lines 49, 108, 744, 793, 934, 1166-1215, 1452).",
 "external_heat; draw_range:DrawRange; pump_arbiter:supply_tick; optimizer:_dhw_space_starts; price_model; learning_freeze","Release is no quicker than activation (2 and 2); the 80 % draw floor drops to 60 % in the harness's draw window; later plan steps are written between solves; two-zone solves start from 7 profiles, not 5; an irradiance sensor does not reach the horizon when a forecast exists; price factors are renormalised after the clip (9.47 on a deliberately extreme day, 4.03 on an evening spike); four of nine sample kinds keep learning while a window is open.",
 "one in-memory production change per row (harness header)","15 min interval 1 step; no draw window 80 %; no forecast 500 W/m2","Each mechanism sentence equals the driven module's behaviour","Correct each sentence; for the price clip decide whether the bound should hold after normalisation",[HIW],"new"),
("s1-88","medium","bug",["long_interval_learner","sweep_levels","ceiling_probe_length"],"Learner and probes assume a 30 min cycle although 10-120 min is allowed",
 "At a 120 min interval the house heat-loss learner takes no sample, the power sweep skips levels at 60 and 120 min, and the ceiling probe overruns its sized length.",
 "coordinator:_close_fabric_interval; sysid","House samples longer than 1.5 h are rejected; the sweep and probe count in fixed 30 min cycles but advance once per real cycle. how-it-works.md:1166, 1318 and 1344 state none of this, and neither does the interval setting.",
 "sample limit raised to the interval; sweep and probe use the real cycle","30 min: samples taken, five levels of 30 min","Everything advanced once per cycle works, or says it does not, over the whole allowed interval range","Use the configured interval, or bound or explain the setting",[HIW,CFG,C+"coordinator.py",C+"sysid.py"],"N-step-grid"),
("s1-89","low","hygiene",["box_step_rows","hold_ceiling"],"configuration.md: 54 rows state a step the field does not enforce, and more",
 "54 settings rows state 'N steps' for box fields that accept any value; line 789 says the bare 35 C hold goes above the ceiling, but 30 is written under a 30 C ceiling.",
 "config_flow:_number; pump_arbiter","Box selectors are built with step 'any' on purpose (#1679). The hold is capped whenever the weather curve has a value, which is every finite outdoor temperature. Also false, by run.py only: line 404 (five meters, not three), 1788 (restore_learned_snapshot writes settings back after a factory reset), 319 (the full rain multiplier needs 2 mm/h).",
 "_number keeps the step for boxes; hold not capped","21 slider rows match; ceiling 40 writes 35","A documented range or limit equals the rendered selector or the written value","Drop the step from box rows; correct the other lines",[CFG],"new"),
("s1-90","low","hygiene",["off_mode_displace"],"heat-curve.md says off commands your minimum; off publishes 0",
 "heat-curve.md:51 says off commands your minimum displace; the wire gets 0. Line 228 says MQTT is not written on off, against line 221 and the code.",
 "coordinator:_publish_ecl110_displace","The Off publish returns early and the restore writes 0; -20 appears only in the sensor.",
 "Off publishes the minimum","boost publishes the maximum, comfort +4","The text states the value that reaches the controller","Correct lines 51 and 228",[HC],"new"),
("s1-91","low","hygiene",["startup_states"],"README states two start-up sensor states the integration does not publish",
 "README.md:646 says Heat Pump Action is idle before a plan and :660 says Schedule Steps is unknown until the first solve; they are 'unknown' and 0.",
 "sensor:native_value","The setup refresh publishes a payload with no action and an empty schedule before the first solve.",
 "sensors return the documented states for that payload","","A documented start-up state equals the state published then","Swap the two descriptions",["README.md"],"new"),
("s1-92","low","hygiene",["finish_menu_answers"],"setup.md says three finish answers; the menu has four",
 "setup.md:125 says 'each of the three answers'; the live finish menu offers four, five with an AI Task entity.",
 "config_flow:async_step_finish_setup","The AI assistant entries were added; the same page later says so.",
 "drop one menu entry","","A stated count equals the live menu","Say four, five with AI Task",["docs/setup.md"],"new"),
("s1-93","medium","hygiene",["supply_on_without_plan"],"Fallback text says the optimizer actuates nothing; boost and comfort still switch the pump",
 "dashboard-card.md:73 and the card's Fallback tooltip say nothing is actuated without a plan; in boost and comfort the supply switch is still turned on.",
 "coordinator:_async_update_data","A fixed mode adopts its own plan when no solve has succeeded.",
 "disable the fixed-mode adoption","auto: 0 writes","The Fallback status is shown only when nothing is written, or its text says which modes still write","Scope the sentence to automatic mode",[DC,CARD],"new"),
("s1-94","medium","bug",["escape_closes_view"],"Escape on a slot menu also closes the enlarged view",
 "dashboard-card.md:541-548 says Escape dismisses the menu and returns focus to the slot; after all three ways of opening it, Escape closes the whole view.",
 "www/heatpump-optimizer-card.js:onEscape","The handler stops propagation but does not prevent the default, so the native dialog cancels. Chromium only, outside Home Assistant.",
 "the handler also calls preventDefault (served text, in memory)","Escape with no menu open closes the view, as expected","Escape closes the innermost open layer only","preventDefault in onEscape and return focus to the slot",[DC,CARD],"new"),
("s1-95","low","bug",["legend_rows_375px"],"The phone legend wraps to six rows in the enlarged view, not one scrolling row",
 "dashboard-card.md:134 says the legend is a single sideways-scrolling row on a phone; at 375 px the dialog shows six rows.",
 "www/heatpump-optimizer-card.js:styles","The nowrap rule is scoped to ha-card, and the dialog is its sibling.",
 "the rule applies to the dialog too (served text, in memory)","1100 px: 2 rows, no rule applies","A style the docs describe applies where the element is mounted","Scope the rule to the legend itself",[DC,CARD],"new"),
("s1-96","low","hygiene",["configure_button_slots","nonadmin_assign_hint","idle_reasons_missing"],"dashboard-card.md: three descriptions wider or narrower than the card",
 "The Configure button is said to name the page owning a box's inputs, but 26 of 46 slots live elsewhere; the click-to-assign hint is shown to non-admins, for whom it does nothing; one idle reason is missing.",
 "www/heatpump-optimizer-card.js:SETUP_CONFIGURE_PAGE; config_flow:_OPTION_FIELDS; quiet_windows:tighten_caps","One page per box, while its sensor slots spread over up to three pages. The silent-mode idle reason is published but not listed. Also, by run.py only: line 889 omits two problem words.",
 "slots moved to the named page; picker opens; reason not published","an admin's picker opens; the five listed reasons are found","The text holds for every slot, user and reason the card can show","Link each slot to its own page; hide the hint for non-admins; list the reason",[DC,CARD],"new"),
("s2-81","medium","hygiene",["currency_label"],"Price-currency repair names the wrong label currency",
 "The notice says money fields are labelled in the configured currency; while it is raised, all of them are labelled in the feed's currency.",
 "currency:figure_currency","figure_currency puts the feed first, so the labels are already right when the notice says they are not. A user following it may convert figures that need no conversion.",
 "figure_currency returns the configured currency","feed currency equals configured: no notice","A repair text states the label the options page renders in the state that raises it","Rewrite the sentence in all languages and the comment in _audit_price_units",[S,EN,C+"coordinator.py"],"new"),
("s2-82","low","hygiene",["lower_floor_page_missing"],"Lower-floor repair sends the user to a page without the field",
 "The notice says the lower floor sensor is under the zone options; both zone pages lack it, and Sensors and entities has it.",
 "config_flow:_OPTION_FIELDS","The field's row belongs to the entities step.",
 "move the row to a zone page","","A text naming where a field is matches the page that renders it","Name Sensors and entities",[S,EN],"new"),
("s2-83","low","hygiene",["factory_reset_survivors"],"Factory reset text omits seven settings that are kept",
 "The options text says every setting returns to default except a listed set; seven unlisted fields survive.",
 "entry_config:factory_settings","The three ECL110 topics, QoS and retain, solar_forecast_source and modbus_prefill_prefix are treated as wiring. configuration.md lists them correctly.",
 "remove them from the wiring list","","The text's exception list equals what factory_settings keeps","Name the MQTT settings, the solar source and the pre-fill prefix",[S,EN],"new"),
("s2-84","medium","bug",["room_source_survives_reset"],"Resetting learned values keeps the learned room heat source values",
 "The text says everything learned about the house is forgotten; the learned heat-release coefficient and decay time survive the reset.",
 "coordinator:_FACTORY_VOID","The room_source store is not in the list of stores a learned-values reset clears. The reload was emulated by building a new coordinator.",
 "add room_source to _FACTORY_VOID","the loss scale is cleared","Every learned store is cleared by the reset or named as kept","Clear the store with the others",[S,EN,CFG,C+"coordinator.py"],"new"),
("s2-85","low","hygiene",["comfort_band_never"],"Two comfort repairs claim a permanent violation that does not occur",
 "For night above day and for an empty day window the notice says the plan permanently violates its band; the solved plan has no step outside it.",
 "optimizer:get_temp_bounds","The band comes from the minimum and maximum, which these two mistakes do not touch.",
 "the band follows the mistaken comfort pair","minimum above target: 57 steps outside","Each variant's text states that variant's consequence","Give the two variants their own consequence sentence",[S,EN],"new"),
("s2-86","low","hygiene",["feedback_off_lift","dhw_gate_low"],"Two pump-control hints state a set-point the arbiter does not write",
 "With power feedback off the hint says inlet plus lift is written, true at 1 of 3 power levels; the hot-water gate is said to be 30 C but is 22 C with a 20 C tank.",
 "pump_arbiter:_flow_target; pump_arbiter:_dhw_gate_c","The target rises towards the maximum with planned power; the gate is the lower of 30 and tank plus hysteresis. Also, by run.py only: buffer_cooling_rate is clamped by tank volume without saying so.",
 "target fixed at inlet plus lift; gate fixed at 30","floor level = inlet plus lift; 45 C tank writes 30","A stated set-point equals the value written at every level","State both rules",[S,EN],"new"),
("s2-87","medium","hygiene",["wood_price_currency"],"What-if wood price is labelled SEK but added in the feed's currency",
 "The simulate_plan field asks for SEK; on a EUR feed 100 entered adds 100 to a EUR total.",
 "wood_fuel:simulate_wood_slots","The price is multiplied and added with no conversion, and the options page labels the same setting in the feed's currency.",
 "convert the entered price at an assumed rate","","A money field's stated currency is the one it is computed in","Say 'in your price currency' and drop the fixed unit",[S,EN,C+"services.yaml"],"N-missing-unit-scale"),
("s4-81","medium","hygiene",["dhw_setpoint_covers"],"Setpoint advice says it covers the heaviest draw when it does not",
 "The advisor row says the setpoint still covers your heaviest draw; in 9 of 12 tank and use cells the backend recommends one marked as not covering it.",
 "coordinator:_dhw_setpoint_sweep","With no covering candidate the sweep returns its last one with covers_heaviest_window false, and the card ignores the flag. The grid includes deliberately undersized tanks, so 9 of 12 is not a field rate.",
 "recommend only covering candidates","3 cells covered","Advice text follows the flag published with it","Show a different sentence when the flag is false",[CARD,DC],"N-dead-input"),
("s4-82","low","hygiene",["grade_without_heat_reading","card_partload_note"],"Two card explanations contradict what the backend computes",
 "The card says there is no pump grade without a metered heat reading, but a COP sensor with a power meter is graded; the heat-price note says before part-load losses, but the price includes them (10 % at a 0.3 loss).",
 "thermal_model:cop_measured; heat_price:space_heat_cops","The COP sensor path was added to the grade; dashboard-card.md:154 describes the price correctly.",
 "a COP sensor is not graded; price without the part-load factor","power meter alone: no grade; loss 0: ratio 1.002","A card explanation matches the published figure it explains","Correct both strings in every language",[CARD],"new"),
("s5-81","low","hygiene",["dev_doc_claims_tests_readme"],"tests/README.md: eight stale statements about the gate",
 "Eight statements (card scripts, closure table rows, fixture count, which events are scoped, the browser job never scoped) differ from the tools.",
 "tests/closure.py:select; tools/ci/prelude.py; tests/golden.py:SCENARIOS","The page hedges that script counts move; the named sets and events are stale all the same.",
 "the tools patched to agree","RELEASE_NOTES row matches","A stated selection or count equals what the named tool prints","Replace counts by the command that prints them",["tests/README.md"],"new"),
("s5-82","low","hygiene",["dev_doc_claims_web_fragments","dev_doc_claims_orchestrator"],"Two seat texts omit that harness_headers.py needs the gate lease",
 "web-fragments.md:52 and orchestrator.md:251 say only stress.py needs the lease; gate_lock.py also requires it for harness_headers.py. orchestrator.md:73 cites a moved decision path.",
 "gate_lock.py:MACHINE_MEASURING","A second measuring script joined the list.",
 "gate_lock patched to agree","","The lease rule in prose equals the list the lock enforces","Point both texts at gate_lock.py's list",[".claude/workflows/web-fragments.md","dev/governance/roles/orchestrator.md"],"N-duplicated-rule"),
("s5-83","low","hygiene",["dev_doc_claims_dev_readme","dev_doc_claims_audit_readme"],"dev/README.md and dev/audit/README.md name a missing job and missing self-tests",
 "dev/README.md:189 describes a ci.yml refresh job that does not exist; dev/audit/README.md:16 says every seat instrument has --self-test, and 14 files do not mention one.",
 ".github/workflows/ci.yml; tools/audit/seat","Also, by run.py only: dev/audit/README.md lists 5 coordinator topologies (6 exist) and a 51-combination sweep (54).",
 "listings patched to agree","","A development page's inventory equals the tree","Correct the entries",["dev/README.md","dev/audit/README.md"],"new"),
("s6-81","medium","bug",["preheat_tag"],"\"Pre-heating before colder weather\" is shown during wind, never before cold",
 "The reason is attached to steps while wind or rain lasts at a flat temperature; a real temperature drop ahead gets no such tag.",
 "optimizer:classify_space_steps","The rule compares the step's own wind and rain loss factor with the horizon mean; outdoor temperature is not an input. The same words ship in six languages.",
 "the tag needs a later colder step","calm and flat: 0; real drop: 0","A published reason describes the condition that set it","Tag heating ahead of a rise in heat demand, or rename the reason",[C+"narrative.py",S,C+"optimizer.py"],"N-event-misattribution"),
("s6-82","low","bug",["solar_tag"],"\"Covered by solar surplus\" counts energy the surplus did not cover",
 "A heating step with any surplus above 1e-6 kW is reported as fully covered: 2000 times the covered energy at a 0.001 kW surplus.",
 "optimizer:classify_space_steps","On golden scenarios the overstatement is 0.9 % of tagged energy, and 21 % at a quarter of that surplus (solar_tag_share.py); the 2000 is the extreme that shows the threshold.",
 "count only the energy the surplus covers","no PV: 0 tagged","Energy reported as covered is at most the surplus","Report the covered share",[C+"narrative.py",C+"optimizer.py"],"N-event-misattribution"),
("s6-83","low","hygiene",["translation_constraints","translated_names"],"Translations drop constraints and name labels that are not shown",
 "18 translated leaves drop a constraint the English states (leave out to keep the value; refused on two-zone installs), and 17 name a page, field or sensor by a label that language does not render.",
 "services:_refuse_house_fields_on_two_zones; translations/*.json","Constraints: all five languages for two apply_topology fields, sv and de for the two-zone refusals. Names: de, sv and fi.",
 "leaves given the constraint and the rendered label in memory","","A translation carries every constraint of its English leaf and quotes labels as rendered","Add the sentences and use the rendered labels",[C+"translations/%s.json" % l for l in ("de","sv","da","fi","nb")],"N-vocabulary-drift"),
("s7-81","low","hygiene",["dev_doc_claims_contributing"],"CONTRIBUTING.md says CodeQL always runs after a merge; light pushes skip it",
 "CONTRIBUTING.md:60 says the push to main always runs the CodeQL analysis; for a docs or tests push all three legs are skipped.",
 "tools/ci/prelude.py:outputs","Light pushes are graded like a pull request.",
 "prelude patched to agree","","A stated CI guarantee matches the job plan for every push class","Say which pushes run it",["docs/CONTRIBUTING.md"],"new"),
("s7-82","low","hygiene",["dev_doc_claims_fixer"],"fixer.md cites a decision file at a path that moved",
 "fixer.md:100 cites docs/decisions/0011-app-authored-identity.md, which is under dev/governance/decisions/.",
 "tracked tree","Also, by run.py only: D7.md:20 names a removed attribute, D8.md:58 a misspelt class, D9.md:61 two solver sleeps where there are three, D10-criteria.md:5 a platinum manifest that says gold.",
 "the cited path exists","","Every cited path and symbol resolves","Correct the citations",["dev/governance/roles/fixer.md","dev/governance/dimensions/D7.md","dev/governance/dimensions/D8.md","dev/governance/dimensions/D9.md","dev/governance/dimensions/criteria/D10-criteria.md"],"N-move-stale-path"),
]
num = lambda s: float(s) if re.fullmatch(r"-?\d+(\.\d+)?", s) else s
out = []
for (i, sev, stop, names, title, claim, sym, mech, pch, null, prop, fix, files, cls) in F:
    n0 = names[0]; harness = U[n0][1].split(".")[0]; ext = "mjs" if harness == "findings_card" else "py"
    pre = "NODE_PATH=$(npm root -g) node" if ext == "mjs" else "PYTHONPATH=tests/hastub python3"
    only = "" if ext == "mjs" else " --only " + " ".join(names)
    cmd = f"{pre} {REL}/{harness}.{ext}{only}"
    val = num(R[n0]) if len(names) == 1 else "; ".join(f"{n}={R[n]}" for n in names)
    after = num(PT[n0]) if len(names) == 1 else "; ".join(f"{n}={PT[n]}" for n in names)
    b, p = num(R[n0]), num(PT[n0])
    o = open(H / U[n0][1]).read()
    g = lambda k, d: float(m[1]) if (m := re.search(rf"^RESULT {k}=([\d.]+)", o, re.M)) else d
    d = dict(id="D6-" + i, scope="D6-" + i.split("-")[0], step="D6.M2", title=title, severity=sev, claim=claim, mechanism=mech,
        evidence=dict(command=cmd, harness_path=f"{REL}/{harness}.{ext}", value=val, unit=U[n0][0], baseline_sha=SHA, machine="linux x86_64 cloud container, 4 cores",
            cpu_or_wall="count", contention_note="shared container; counts and written values only, no timing", tolerance="exact", load1=g("load1", 1.0), thread_factor=g("thread_factor", 1.0)),
        instrumented_symbol=sym, perturbation=dict(change=f"--perturb: {pch}", expected_direction="to_zero" if p == 0 else "up" if p > b else "down", observed_value=after),
        metric_definition="; ".join(f"{n}: {U[n][0]}" for n in names)[:200], phenomenon_property=prop,
        seam_rule=f"{pre} {REL}/{harness}.{ext}{only}" if ext == "mjs" else f"PYTHONPATH=tests/hastub python3 {REL}/run.py (FALSE lines naming {files[0]})",
        proposed_fix_scope=fix, files=files, stop_rule_class=stop, class_guess=cls)
    if null: d["null_control"] = dict(command=cmd, value=null, note="printed or asserted by the same harness")
    assert len(title) <= 120, title
    out.append(d)
rows = list(csv.DictReader(open(H / "rows.tsv"), delimiter="\t", quoting=csv.QUOTE_NONE))
cells = (H / "cells.txt").read_text().split()
units = [l.split("\t")[0] for l in subprocess.run(["python3", "tools/audit/text_ledger.py", "units", "--dim", "D6", *cells], cwd=H.parents[5], capture_output=True, text=True, check=True).stdout.splitlines()]
U_ = set(units); ex = {r["unit"] for r in rows} & U_; false = {r["unit"] for r in rows if r["verdict"] == "false"} & U_
tot, got = collections.Counter(u.split("#")[0] for u in units), collections.Counter(u.split("#")[0] for u in ex)
grp = collections.Counter()
for f, n in tot.items():
    if n > got[f]: grp["tools/audit/seat/instruments/*.md" if "/instruments/" in f else f] += n - got[f]
nr = [f"{f} ({n} units)" for f, n in grp.most_common()]
assert len(nr) <= 200 and sum(grp.values()) == len(units) - len(ex)
ENUM = f"python3 tools/audit/text_ledger.py units --dim D6 $(cat {REL}/cells.txt)"
rep = dict(dimension="D6", baseline_sha=SHA, exposure="docs/ and README (D6's own text). Round 11's D6 coverage rows (enumerator, not_reached) were read, and its checkers were run for leads; some of their output replays round 11 rows and was not used. No round-12 finder output was read.",
  coverage=[dict(step="D6.M2", enumerator=ENUM, universe=len(units), examined=len(ex), not_reached=nr, redispatched=[],
    evidence=f"rows.tsv: {len(ex)} in-scope units bound to an executed check by run.py; {len(false)} rowed false before adjudication. Depth varies: many label, menu, path and cross-reference checks prove that the named thing exists or matches, not every fact of the sentence. cells.txt is the round-12 cut recomputed at this SHA with finder-cut/cut.py. Not counted as examined: number and identifier parity of translated leaves with English (lang_facts.py), which does not establish their truth.")],
  unfinished=[dict(step="D6.M2", what=f"{len(units)-len(ex)} of {len(units)} units have no executed check, listed per file in not_reached: mostly translated prose, the card's and topology.py's non-English text, the 2026-09 plan, HANDOVER history and release history.")],
  findings=out,
  non_findings=[dict(claim=c, command=k, value=v) for c, k, v in [
   ("README: the learner converges towards a 35 % larger heat loss without overshoot, cuts the comfort breach, and leaves a correct model alone", "SLOW=1 PYTHONPATH=tests/hastub python3 tests/rolling.py", "rc 0; the six learner checks ok"),
   ("configuration.md:490: switching the hot-water schedule off costs more. Off is cheaper as shipped in 16 of 16 moving-price cells, but only because the assumed draws differ; at equal draws it is cheaper in 2 of 16", f"PYTHONPATH=tests/hastub python3 {REL}/dhw_schedule_cost.py", "eq_cheaper_adj_moving_prices=2 of 16; flat 0 of 3"),
   ("README: anti-legionella is on by default at 60 C every 7 days", "ThermalParameters() defaults", "True, 60.0, 7.0"),
   ("strings.json and translations/en.json are byte-identical", "cmp strings.json translations/en.json", "rc 0"),
   ("Free-text window, tariff, COP map and manual-slot parsers accept every documented form (wood slots were not driven over formats)", f"PYTHONPATH=tests/hastub python3 {REL}/run.py --only B3", "only the fee-rule checks are false"),
   ("Second passes over option texts, topology strings and the remaining service, issue and entity sentences", f"PYTHONPATH=tests/hastub python3 {REL}/run.py --only F3 (and G4)", "units_false=0 in both"),
   ("Candidates dismissed on reading (rows.tsv keeps them as false): README:752 six more disabled entities; configuration.md:270 and 346; how the derate limit rounds to 0.17; the ErP hint; apply_manual_plan's 20 h clamp; register 711; 'leaving the house warm'; notify blueprints; architecture.md:91 and 448; dashboard-card.md:318, 777 and 831; the room-spread name; INSTRUMENTS.md's heading; services.yaml's source comment; set_boost's block text", f"PYTHONPATH=tests/hastub python3 {REL}/run.py", "reading-dependent, disclosed elsewhere, or not shown to a user"),
  ]],
  harnesses=[f"{REL}/{f}" for f in ("run.py","lib.py","findings.py","findings2.py","findings_card.mjs","lang_facts.py","solar_tag_share.py","dhw_schedule_cost.py","leads.py","assemble.py")] + sorted(f"{REL}/checks/{p.name}" for p in (H/"checks").iterdir() if p.is_file()),
  leads=[dict(owner_seat="unknown", file=C+f, symbol=s, what=w) for f, s, w in [
   ("config_flow.py","async_step_thermal / async_step_zones","After Quick setup, 'Continue setup' with direct values renders factory defaults; submitting them unchanged overwrote 9 derived values (leads.py)."),
   ("dhw_planner.py","_apply_dhw_min_run","A local search from the plan's own schedule found cheaper hot-water plans: median 1.7 %, max 9.8 % on moving prices, 0.1 % flat (dhw_schedule_cost.py). Tank-only simulation, synthetic profiles."),
   ("services.py","assign_entity","Accepted a sensor the building page refuses as shared with room source A (room_source_entity_shared). Seen once in a draft check, not in a harness."),
   ("sysid.py","ceiling probe","At a 120 min interval the probe ran 04:00-06:00, past the documented 23:00-05:00 window. One run, not in a harness."),
  ]])
json.dump(rep, open(H / "REPORT.json", "w"), indent=1, ensure_ascii=False)
md = [f"# D6.M2 catch-up, round 12\n\nBaseline `{SHA}` (#4856's merge; #4861 is an ancestor). Cells: `cells.txt`, the round-12 cut at this SHA, 11 D6 scopes run as one seat.\n",
 f"**Coverage: {len(ex)} of {len(units)} units have an executed check; {len(units)-len(ex)} do not** (`not_reached`, by file). Depth varies: many label, menu, path and cross-reference checks prove only that the named thing exists or matches.\n",
 "## Method\n\n`run.py` binds a quoted sentence to a value production delivers and compares it with what the sentence states (`checks/`, `rows.tsv`). The checks were written by delegated readers. A separate skeptic tried to refute most candidates; H2.py's development-page rows and the translations that drop a constraint were not put to it. `findings.py`, `findings2.py` and `findings_card.mjs` re-measure each finding with a perturbation and, where one applies, a null control. An independent audit of the first version of `findings.py` led to two measurements being dropped and six repaired; `findings2.py` had no such audit.\n\nWeaker perturbations: the development-page rows patch the tools or listings to agree with the text; `ha_stop_writes_missing` adds the restore to the harness's stop; `wood_price_currency` assumes a rate; `start_profiles` truncates the recorded candidates. `removal_handed_back` and `ha_stop_writes_missing` move to 1, not 0, because the disinfection switch has its own restore path.\n",
 "## Findings\n\n| id | severity | class | value | perturbed | title |\n|---|---|---|---|---|---|"]
md += [f"| {d['id']} | {d['severity']} | {d['stop_rule_class']} | {d['evidence']['value']} | {d['perturbation']['observed_value']} | {d['title']} |" for d in out]
md += ["\nIds start at 81 so that they cannot collide with the round's own D6 seats.\n\n## Non-findings\n"] + [f"- {n['claim']}: `{n['command']}` -> {n['value']}" for n in rep["non_findings"]]
md += ["\n## Leads\n"] + [f"- `{l['file']}` {l['symbol']}: {l['what']}" for l in rep["leads"]]
md += ["\n## Not finished\n", rep["unfinished"][0]["what"], "\n## Exposure\n", rep["exposure"], "\nSecurity or privacy matters met: 0.\n"]
(H / "REPORT.md").write_text("\n".join(md))
print(f"RESULT findings={len(out)} count\nRESULT universe={len(units)} count\nRESULT examined={len(ex)} count\nRESULT rowed_false={len(false)} count\nRESULT not_reached_groups={len(nr)} count")
