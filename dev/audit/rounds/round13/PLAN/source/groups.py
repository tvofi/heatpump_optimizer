"""The architect's decisions for round 13, as data. compose.py renders them.

G(id, wave, size, seam, adr, files, mech=[survey slugs], ids=[finding ids], absorbs=[open groups],
  items=[owner items], facts=[two-owner facts], cards=[...], after=[...], metrics={}, fitness=[...],
  design="owed|adr|approved: where|none", kind, sev, note)
"""
GROUPS = []
K = "K"  # kept open group: the live roster's own entry is carried into the draft


def G(id, wave, size, seam, adr, files, note, **k):
    GROUPS.append(dict(group=id, wave=wave, size=size, seam=seam, adr=adr, files=files.split(), note=note, **k))


BASE = ["structure budgets", "gate-only tripwires", "behaviour inventory", "mutation kill rate", "change coupling"]

# ------------------------------------------------------------------ wave 0: first, nothing waits for them
G("R13-FIX-TWO-FLOOR-VALVE", 0, "S", "physics", "ADR-R13-006", "~/valve_store.py ~/emitters.py tests/features_model.py",
  "Two floors behind a mixing valve, one of them with two kinds of emitter: every solve crashes and the house gets no plan. `_settled_groups` sums its circuits by zone. Ships alone as a hotfix, with a solve test of that house. R13-SEAM-STEP-KERNEL then deletes the two sibling copies.",
  mech=["one-steady-house"], only=["D12-s2-04"], design="none", kind="bugfix", sev="high")
G("R13-STRESS-GUARD", 0, "M", "test guards", "ADR-R13-007", "tests/stress.py tests/generality_matrix.py",
  "The speed check that the solver work is judged by: zone groups and one plant per solve shape come from the setup matrix, time is judged per kind of house as well as over the sweep, hot-water kernel metered apart, `combi_tank` rows run as the house they name. Show the added gate seconds (R13-OWNER-CI-TIME). D9-s3-72 and D9-s3-76 are settled by a sentence.",
  mech=["stress-per-family", "stress-from-matrix", "matrix-reads"], design="none", kind="defect")
G("R13-MEASURES-HONEST", 0, "L", "test guards", "ADR-R13-014", "tests/structure.py tests/structure_budgets.json tools/audit/archscore/counters.py tests/class_ratchet.py tests/cycle_lane.py tests/entities.py",
  "The counters read what they claim: dotted and `_view` reads of private names, loads resolved to their module, protocol declarations not counted, a reading below its record refused. Dead members named by the census are deleted here, except those a product group deletes. No move of this plan takes credit for a counter that moves here. New rows are first values; an existing row that rises needs the owner's word (`## Raise justification`).",
  mech=["ratchet-resolves-loads", "census-dotted-views", "structure-counts", "record-follows-reading", "lists-read-from-code", "archscore-literal-clones"], minus=["D7-s3-75", "D7-s3-07", "D7-s3-08"], design="adr", kind="instrument", issues=[4677, 4733])
G("R13-CHECKS-SAY-RED", 0, "L", "governance checks", "ADR-R13-015", ".github/workflows/nightly.yml .github/workflows/tests.yml tools/policy/policy_lint_mutants.mjs tools/ci/selftest_step.sh tools/audit/seat/selftest_wiring.py tools/pr/prepr.sh tools/audit/seat/selftest_mutants.py tools/policy/brief_lint.mjs",
  "A check that did nothing, or lost its verdict, is not green. Order: delete six dead tools; pipefail and a named decision for every required job; one runner that refuses a self-test without its tally; a refusal test names its reason; exit status driven by one table. Second part: on a pull request, only the refusal sites its diff touches are neutered (about 950 old ones are not backfilled).",
  mech=["retire-dead-tools", "no-work-no-green", "selftest-one-runner", "refusal-says-why", "exit-status-driven", "refusal-floor", "small-tool-batch", "merged-tree-check", "held-run-one-script"], ids=["D5-s10-03"], design="adr", kind="instrument", issues=[4731, 4633, 4623, 4639, 4560, 4737])
G("R13-REPLAY-HOME", 0, "L", "evidence", "ADR-R13-015", "~/replay_doc.py ~/debugger.py ~/setup_history.py tests/harness.py tests/replay.py tools/replay/debug_ingest.py tools/replay/debug_replay.py tools/replay/install_replay.py tests/card_drift.mjs",
  "One way to read a home's download, and a replay that behaves as Home Assistant does: the task double returns a task, rows are delivered between cycles, one id map, units and options of the install, nothing dropped without a name. It is the proof other groups use, so it goes first. Structured settings are re-serialised from their parsed value, never passed as text (privacy). E13-BUNDLE closes with one local run.",
  mech=["bundle-one-loader", "replay-checks-read-home", "asked-is-answered", "replay-real-home-assistant", "replay-doc-complete", "replay-one-id-map", "debug-selftest-resume", "debug-one-parser", "debug-cycle-id", "diagnose-guard"], cards=["E13-BUNDLE"], design="adr", kind="defect", issues=[3758])
G("R13-ASSISTANT-REMOVAL", 0, "M", "setup", "ADR-R13-009", "~/assistant.py ~/assistant_flow.py ~/config_flow.py ~/zone_answers.py ~/services.yaml ~/strings.json docs/configuration.md",
  "The old assistant goes as designed (697059b1e8): two modules, its services, texts and docs. Five findings and one false document go with it. First of the setup changes, because it takes lines out of every file they edit.",
  mech=["assistant-removal", "assistant-removed"], ids=["D5-s1-06"], absorbs=["R13-ASSISTANT-REMOVAL"], items=["owner:assistant-removal"], design="approved: 697059b1e8", kind="feature")
G("R13-CARD-HELPERS", 0, "L", "card", "ADR-R13-012", "~/www/heatpump-optimizer-card.js tests/card.mjs",
  "What the new card would otherwise copy again: one place for an icon button's name, the lane strip's position, the open edit of the layout editor, one remove handler, patch pD, one formatter for numbers, money and clock in the reader's own locale, and text with its ground colour from one switch. The locale replaces the decimal point house.md C6 chose: tell the owner. Chart readings carry their own unit (#4753).",
  mech=["card-helpers", "card-locale", "card-colour-pairs", "card-reads-running"], items=[], facts=["step-counts-as-running"], design="adr", kind="refactor",
  metrics={"card_clone_copies": 1.0375}, fitness=["card_drift: same markup from the same inputs", "no function leaves the census by losing its braces"], issues=[4753])
G("R13-CARD-DRAWINGS", 0, "M", "card", "ADR-R13-012", "~/www/heatpump-optimizer-card.js tests/card.mjs",
  "The pipe that leads nowhere (`processTagRouting`, `teeAt`; the trial diff in house.md clears all seven test houses), the empty space below the setup boxes, a box as wide as its widest row in the language, and one frame that draws from the measured width.",
  mech=["card-svg-frame", "card-setup-rows"], absorbs=["R13-PROCESS-VIEW-LOOSE-PIPE", "R13-SETUP-BOX-SPACE", "R12-SIMPLIFY-P17"], items=["owner:loose-pipe", "owner:setup-box-space"], design="approved: r13 card house, Known faults", kind="defect")
G("R13-DAY-RECORD", 0, "M", "evidence", "ADR-R13-011", "~/day_record.py ~/store_schema.py ~/coordinator.py",
  "The recorder half of look-back: runs, temperatures, price and the reason at the time, two weeks, bounded. Early, so that it has data when the page comes. Budgets B4 and B6 of D9-criteria.md hold; size and privacy are the design.",
  design="owed", kind="feature", items=[])
G("R13-CALENDAR-AND-SMALL", 0, "S", "surface", "ADR-R13-011", "~/calendar.py ~/__init__.py ~/coordinator.py ~/sensor.py ~/strings.json",
  "The plan as a calendar, off from the start; the forecast row that is no mapping; the fuse advisor that cannot pickle a JSON fragment and then is silent (reproduce first); the plan sensor's attribute size.",
  items=["idea:plan-calendar", "plan:forecast-row-guard", "plan:fuse-advisor-pickle", "plan:plan-sensor-size"], mech=["series-not-recorded"], design="none", kind="feature")
G("R13-BLUEPRINTS", 0, "M", "surface", "ADR-R13-011", "blueprints/automation/ ~/manual_plan.py ~/payload.py docs/automations.md",
  "Each blueprint reads what the integration publishes instead of guessing: the override's own identity, the day's price level, the house's own load, the receipt held. Users must import them again: first in the notes.",
  mech=["bp-override-identity", "bp-price-level", "bp-own-load", "bp-receipt-hold", "bp-entity-id-note"], ids=["D6-s2-04"], design="none", kind="defect")

# ------------------------------------------------------------------ the solver's chain
G("R13-SEAM-STEP-KERNEL", 1, "L", "physics", "ADR-R13-006", "~/zone_physics.py ~/valve_store.py ~/sysid.py ~/zone_groups.py ~/thermal_model.py",
  "One step drive and one steady house. New helpers (unvalved drive, direct heat list, state after a step) replace the three spellings in the step functions; new ones for slabs in series, a slab at rest and a node's draw replace the loops in `sysid._held_groups` and `_nzone_top_equilibrium`. The dead limits computed on every valved step go. The direct circuits' limits take their certainty by circuit, which closes a gap the code records itself. Hot-file order: rebase on R13-FIX-TWO-FLOOR-VALVE.",
  mech=["one-steady-house", "one-step-state", "series-lift-bound", "coupling-text"], minus=["D12-s2-04"], ids=["D7-s3-75"], items=["plan:valve-sure-by-circuit"], design="adr", kind="refactor", issues=[4734],
  metrics={"duplication_copies": 17.8556}, fitness=["held and top states equal to the last bit over the plant matrix", "step time not up (R13-STRESS-GUARD)", "`k_slab / (ua + k_slab)` spelled only in valve_store"])
G("R13-SEAM-SPEED", 1, "L", "solver", "ADR-R13-007", "~/zone_physics.py ~/optimizer.py ~/work.py ~/solve_gate.py",
  "First re-measure at main: pull requests 5045 and 5058 made a step cheaper after the baseline. Then the valved sub-step walk as one array operation, a solve after a changed bound that descends from the plan in hand, and one quick solve (`from today's plan, one start`) that the what-if page, the wish's answer and the room ceilings all use. One limit: 60 s on a Pi 4 (B1 of D9-criteria.md), the box figure derived from it; the older 30 s on the box goes.",
  mech=["valved-step-cost", "resolve-from-incumbent", "background-by-cost"], absorbs=["R12-ONE-ENGINE-CPU"], after=["R13-SEAM-STEP-KERNEL", "R13-STRESS-GUARD"], design="owed", kind="defect", hot=True)
G("R13-SEAM-SOLVE-RECORD", 1, "L", "solver", "ADR-R13-005", "~/optimizer.py ~/tariff.py ~/duty_legs.py ~/topology.py ~/dhw_charges.py ~/emitter_learning.py",
  "One objective row and one frozen solve record. The scalar objective becomes row 0 of the batch; plan, status, score, walk and end state come back together, so no stage saves and restores attributes. The rest of the removals P08 and P09 go in the same branch, because they delete lines every later solver change would edit.",
  mech=["one-objective-row", "solve-returns-one-record"], absorbs=["R12-SIMPLIFY-P08", "R12-SIMPLIFY-P09"], after=["R13-STRESS-GUARD"], design="adr", kind="refactor",
  metrics={"params_over_10": 0.8074}, fitness=["no `**` of a mapping into a package function", "every golden plan equal, or claimed with its direction"])
G("R13-SEAM-PINS", 1, "M", "overrides", "ADR-R13-005", "~/manual_plan.py ~/optimizer.py ~/dhw_planner.py",
  "A pin answers for itself: is it on, is it off, and what to release for a given breach. A release frees the run-up a breach needs, latest steps first, not the whole block. Not the finder's rename of the private name, which the scorer's own list calls a game.",
  mech=["pins-one-owner"], after=["R13-SEAM-SOLVE-RECORD"], design="adr", kind="defect",
  metrics={"private_cross_module": 1.585}, fitness=["no comparison of a pin with 0.5 outside manual_plan"])
G("R13-SEAM-OBJECTIVE", 1, "L", "solver", "ADR-R13-005", "~/optimizer.py ~/heat_price.py ~/zone_solver.py ~/currency.py ~/dhw_planner.py",
  "Plans move here, once. One price for heat left in any store, one reference price per currency under the comfort terms, one descent stage for both solve paths, one reference house under the pump's own limit, and the two open issues on the day temperature and the end of the plan. The price level of the end credit failed two backtests before: it is a part of its own, tried last. Every house without SEK changes plan: release note.",
  mech=["one-stored-heat-price", "comfort-in-money", "one-descent-stage", "one-reference-house"], absorbs=["R12-SEAM-solver-objective", "R12-SEAM-solver-tank-credit"], after=["R13-SEAM-SOLVE-RECORD", "R13-SEAM-SPEED"], design="owed", kind="defect", issues=[4451, 4658, 4770, 4932])
G("R13-HOT-WATER-STEP", 1, "L", "hot water", "ADR-R13-005", "~/dhw_planner.py ~/dhw_charges.py ~/thermal_model.py ~/duty_ledger.py ~/heat_energy.py",
  "One charge function (COP, outlet bound, share below), candidates by score, needless steps taken back, a verdict that waits until the heat can arrive. Layered stores: a need above the outlet limit, and the cold two-zone houses whose cause is not found yet; commit 49f6d69ba0's bound is taken only if that measurement asks for it. Control: 68 houses with a tank of their own at three price seeds, nobody misses more.",
  mech=["dhw-prune-after-repairs", "one-tank-charge", "candidates-by-score", "hot-water-min-run"], absorbs=["R13-HOT-WATER-STEP", "R12-OWNER-COMBI-LAYERED"],
  items=["plan:combi-need-above-outlet", "plan:combi-two-zones-cold", "plan:store-over-need", "plan:dhw-no-rise-too-early"], after=["R13-SEAM-SOLVE-RECORD", "R13-SEAM-SPEED"], design="owed", kind="defect")
G("R13-HYBRID-SOURCE", 1, "M", "hot water", "ADR-R13-005", "~/hybrid_source.py ~/wood_fuel.py ~/topology.py",
  "One answer to `does the other source make the hot water now`, read by planner, arbiter and comparison; the wood advisor reads its probes itself.",
  mech=["hybrid-dhw-plan", "wood-probe-read"], design="owed", kind="defect")

# ------------------------------------------------------------------ everything that writes to the pump
G("R13-SEAM-WRITE-DOOR", 1, "L", "other writes", "ADR-R13-001", "~/write_door.py ~/heat_curve.py ~/mixing_valve.py ~/circulation.py ~/freq_control.py ~/disinfection.py ~/pump_arbiter.py ~/inputs.py ~/coordinator.py",
  "One `send` puts a value on the entity's grid inside the band, asks whether it can arrive, calls, and only then records it; it answers landed, held or owed and sends again within a bound. Two pull requests: valve, frequency, circulation, heat curve and MQTT; then arbiter, power switch, modes and disinfection. Grace stays per device; no second send on a missing reading; the heat curve keeps its daily budget in front of the door. A tree check refuses a service call outside it. After both hotfixes on main.",
  mech=["write-door", "setpoint-write-delivers"], after=["R13-HOTFIX-LIVE-1"], design="adr", kind="defect", hot=True, issues=[3800])
G("R13-SEAM-HOLD-LEDGER", 1, "L", "other writes", "ADR-R13-001", "~/off_restore.py ~/arbiter_record.py ~/pump_arbiter.py ~/fault_hold.py ~/supply_hold.py ~/number_restore.py ~/store_schema.py",
  "Every hold is one entry: entity, value before, value written. One table says which exit gives which back. Five registration tables, `night_before` and `_RELEASED_HOLDING` go. Needs a store migration; an entity deleted for good ends with a repair after a bounded time.",
  mech=["hold-ledger", "freq-trip-restores"], after=["R13-SEAM-WRITE-DOOR"], design="adr", kind="defect")
G("R13-SEAM-STEP-PASS", 2, "L", "pump duty", "ADR-R13-002", "~/pump_arbiter.py ~/pump_schedule.py ~/pump_signals.py ~/legionella.py ~/disinfection.py ~/coordinator.py",
  "One ticker in the cycle's own order, and one frozen record of what this house can do (hot water, a switch, its modes, a driven curve) that every row function reads. The started disinfection finishes (the owner's order of 25 December) inside the same pass. Learners share `_commanded_split`: a control of their own.",
  mech=["one-step-pass", "house-reach", "effective-plan", "space-pump-curve"], absorbs=["R12-OWNER-DISINFECTION-CYCLE"], after=["R13-SEAM-HOLD-LEDGER"], design="adr", kind="defect")
G("R13-SEAM-POWER-LOOP", 2, "L", "pump duty", "ADR-R13-002", "~/pump_arbiter.py ~/arbiter_record.py ~/freq_control.py",
  "A pump over its plan is brought down to it, the designed half of #5064. The loop moves into a module of its own first. Safe default: tell the planner the lowest level this pump holds on its step, so the plan stops asking for less; a write one step under the water only where the stop hysteresis is read and wider. Four notes have failed: the design is timeboxed to two reviews, then the default alone is built.",
  mech=["pump-down-to-plan"], absorbs=["R12-SEAM-actuation-feedback-P2"], items=["plan:pump-down-to-plan"], after=["R13-SEAM-WRITE-DOOR"], design="owed", kind="defect", issues=[5064])
G("R13-SAFE-STOP", 2, "M", "pump duty", "ADR-R13-001", "~/setup_check.py ~/pump_arbiter.py ~/off_restore.py docs/setup.md .github/ISSUE_TEMPLATE/",
  "Heat returns if Home Assistant stops. Part 1: a check row, and recipes per relay and per make of pump (the form and the example of #4243, with its author's consent). Part 2: an off order that expires and is renewed each tick.",
  items=["idea:safe-if-stopped", "idea:pump-recipes"], after=["R13-SEAM-HOLD-LEDGER"], design="owed", kind="feature")

# ------------------------------------------------------------------ overrides and wishes
G("R13-TIMED-WISH", 1, "L", "overrides", "ADR-R13-003", "~/wishes.py ~/boost.py ~/coordinator.py ~/services.py ~/switch.py ~/supply_hold.py",
  "One record of what a person asked for until when (boost, block, pause, room target, hot water by), one store, one owner of `has it ended`, a timer for the end, settled at load. Carries pause. The action published, booked and written comes from one overlay: nothing in Off, nothing a pump mode blocks. Blocks and boosts respect the plan's own floors. The frost floor ends a pause.",
  mech=["timed-wish", "boost-one-truth", "measured-floors", "away-in-fixed-modes"], items=["idea:pause"], facts=["boost-hours"], design="owed", kind="feature")
G("R13-THERMOSTAT", 2, "L", "comfort bounds", "ADR-R13-004", "~/climate.py ~/zone_solver.py ~/solve_record.py ~/comfort_learning.py ~/rooms.py ~/button.py ~/strings.json",
  "Turning the thermostat moves the floor and the target of that zone, per step, for a chosen time; never the comfort weight. With the buttons too cold and too warm. The array is zone by step from the first day, as the n-zone model needs. The savings reference holds the same wish. An old stored value stays quiet at the update. The field's text is corrected first, as its own small change.",
  mech=["target-means-one-thing"], items=["idea:thermostat", "idea:feel-buttons"], after=["R13-TIMED-WISH", "R13-SEAM-SOLVE-RECORD", "R13-HONEST-SAVING"], design="owed", kind="feature")
G("R13-HOT-WATER-WISH", 2, "L", "hot water", "ADR-R13-003", "~/dhw_schedule.py ~/dhw_planner.py ~/water_heater.py ~/__init__.py",
  "Hot water by a chosen time is one extra demand window with its own temperature (#4242); the water heater entity is a face on the wish, boost and away, and holds nothing itself.",
  items=["idea:hot-water-by", "idea:hot-water-device"], after=["R13-TIMED-WISH", "R13-HOT-WATER-STEP"], design="owed", kind="feature")

# ------------------------------------------------------------------ learners
G("R13-COP-LEARNER", 1, "M", "pump behaviour", "ADR-R13-008", "~/accuracy.py ~/cop_law.py ~/thermal_model.py ~/coordinator.py",
  "An electrical ask that follows no longer stands in for a heat ask that follows; the efficiency is asked at the store the heat goes into, never from the outdoor temperature alone; a finite floor and a cap at Carnot. Measure the external-heat threshold on a real charge: it falls by a third at a hot tank.",
  mech=["cop-fold-fixed-point", "cop-at-store", "cop-map-law"], design="adr", kind="defect", sev="high")
G("R13-SEAM-LEARN-EVIDENCE", 1, "L", "house learning", "ADR-R13-008", "~/heat_energy.py ~/learning_freeze.py ~/fabric_learning.py ~/thermal_learning.py ~/coordinator.py ~/store_schema.py ~/snapshots.py",
  "One row per learner names its keys, sensors, anchor and count; one answer per interval says seen, asked by the plan, or nobody knows, and the plan's word is never taken as a measurement. Snapshot health before the interval marks, or still fewer snapshots remain usable. Provisional folds under an open window need a design.",
  mech=["learner-declaration", "heat-attribution", "snapshot-sensor-health", "interval-freeze", "vent-provisional-folds", "freeze-row", "install-asks-owner"], items=["plan:plan-word-as-measurement", "prework:learner-rows"], design="owed", kind="defect", issues=[4749, 4750])
G("R13-LEARNER-LAWS", 1, "L", "house learning", "ADR-R13-008", "~/draw_range.py ~/dhw_learning.py ~/fabric_learning.py ~/thermal_learning.py ~/drift.py ~/flow_lift.py ~/accuracy.py ~/quiet_windows.py ~/defrost.py",
  "The learners' arithmetic: one running threshold and one floor with its source, one standby decay, one release of a deferred draw, a seed on the first sample, a day counted once, drift judged on promises made hours ahead. D2-s2-01 is re-run first: the code at the baseline seems to compare all four corners already; if it does not reproduce it goes back to the judge.",
  mech=["running-draw-owner", "one-standby-fold", "dhw-release-on-every-exit", "aperture-seed", "forward-day-counter", "drift-by-lead", "running-level", "coupling-off-loop", "loop-reading-store"], ids=["D2-s2-01"], design="adr", kind="defect")
G("R13-EMITTER-KNOWN", 1, "L", "physics", "ADR-R13-008", "~/emitters.py ~/emitter_learning.py ~/thermal_learning.py ~/valve_store.py ~/store_schema.py",
  "What counts as known. One rule: a value with no samples gives way (COP, solar, buffer, emitters, hot water). The first figure of every emitter kind comes from the house's own loss and design temperature, since the nameplate is 3 to 10 times what one night measured. A floor for the supply temperature that emitters can use. Plans move in every house with emitters: claim the direction.",
  items=["plan:no-samples-gives-way", "plan:emitter-first-figure", "plan:supply-floor"], after=["R13-HOTFIX-LIVE-1"], design="owed", kind="feature")
G("R13-SENSOR-PLACEMENT", 2, "L", "house learning", "ADR-R13-008", "~/room_trust.py ~/room_history.py ~/learning_freeze.py ~/emitter_learning.py ~/zone_learning.py ~/issues.py",
  "One judgement, per sensor and time, of whether a room reading is the room. It decides the placement warning and what every learner leaves out, so the two cannot disagree. Silent for a boost, airing, a stove, strong sun and a light house.",
  items=["owner:sensor-placement"], after=["R13-SEAM-LEARN-EVIDENCE", "R13-MESSAGE-PATH"], design="owed", kind="feature")
G("R13-SYSID-ONE-FIT", 1, "M", "house learning", "ADR-R13-006", "~/sysid.py tests/features.py tests/guard_pins.py tests/dst_checks.py",
  "The fit only the test harness enters leaves production (about 400 lines), and the experiment carries wind and rain as the plan does. Each lost check is named: dead with its code, or moved to `identify_slab`. The size of the one-zone experiment is decided here.",
  mech=["sysid-same-plant"], ids=["D7-s3-07"], absorbs=["R13-ONE-ZONE-EXPERIMENT-SIZE"], after=["R13-SEAM-STEP-KERNEL"], design="adr", kind="refactor",
  metrics={"literal_clone_copies": 0.3265}, fitness=["no reader of `_slab_fit_used` or `.identify()` remains", "every removed check is listed by name"])
G("R13-STEP-INPUT", 2, "L", "physics", "ADR-R13-006", "~/zone_physics.py ~/thermal_model.py ~/thermal_learning.py ~/coordinator.py ~/hybrid_source.py ~/flow_lift.py",
  "The step takes the record it builds inside today and returns its side results as one, in place of `model._step_*` written by two modules and read by two others. The dead `house` parameter goes. About 250 test call sites move with it.",
  ids=["D7-s3-08"], after=["R13-SEAM-SPEED", "R13-SYSID-ONE-FIT"], design="adr", kind="refactor",
  metrics={"params_over_10": 2.0}, fitness=["no parameter a function never reads", "no wrapper that keeps the old signature", "step time not up"])

# ------------------------------------------------------------------ cycle, feeds, store
G("R13-SEAM-READINGS", 1, "L", "readings", "ADR-R13-010", "~/inputs.py ~/room_source.py ~/rooms.py ~/flow_meter.py ~/cycle_draw.py ~/slab_seed.py ~/fault_hold.py ~/pump_arbiter.py ~/setpoint_check.py",
  "One table says when anything reads an optional slot, and one reader answers with the value, its age and whether it can be true. A dead meter that never repeats a value gets an age limit. D12-s2-78 (one line, medium) ships first. A wrong row hides a real sensor: every row is tested both ways.",
  mech=["slot-active", "plausible-windows", "heat-run-gate", "held-reading-expiry", "one-reader", "slab-one-verdict", "room-slot-table", "room-rated-peak", "zone-measured-temp", "cycle-draw-coverage", "one-clamp"], items=["prework:stale-rows"], after=["R13-REPLAY-HOME"], design="adr", kind="defect", issues=[3748, 3762, 4740, 4755, 4772])
G("R13-NUMBER-DOOR", 1, "M", "settings", "ADR-R13-016", "~/const.py ~/inputs.py ~/boost.py ~/diagnosis.py ~/accuracy.py ~/dhw_learning.py ~/entity.py ~/store.py",
  "Every outside number goes through `finite_float` or `typed_number`, and a check refuses a new hand-written one. Wide and shallow: it closes the class by the check, not by the list.",
  mech=["one-number-reader", "number-door", "finite-leaf", "typed-entry"], design="none", kind="defect", issues=[3757])
G("R13-SEAM-FEEDS", 1, "L", "hub", "ADR-R13-010", "~/weather_feed.py ~/tibber.py ~/event_watch.py ~/coordinator.py ~/price_model.py ~/open_meteo.py ~/config_flow.py",
  "The feeds leave the coordinator: one object per feed holds the rows, when they went stale and the single answer to what the plan stands on now; no reader invents 5 degrees. One Tibber client for setup and cycle. The detectors of snow, heater and outage hold the eleven attributes the coordinator writes from several places. A dead weather feed raises a notice and has a stand-in.",
  mech=["weather-feed", "held-latch", "tibber-one-client", "tibber-account", "constant-one-owner", "price-row-once", "sigma-unsigned", "price-unit-vocab", "irradiance-bisect", "log-latch"], design="adr", kind="refactor",
  metrics={"coordinator_multiassigned_attrs": 0.2429, "coord_footprint": 0.0267}, fitness=["no assignment to a detector's field from outside its module", "shared_inplace_writes stays 0"])
G("R13-PRICE-SOURCES", 2, "M", "money", "ADR-R13-010", "~/price_model.py ~/inputs.py ~/config_flow.py ~/strings.json",
  "Home Assistant's own Nord Pool, whose tomorrow comes only through an action. A price entity without a unit in öre is settled here (owner's question P3).",
  items=["idea:price-sources"], after=["R13-SEAM-FEEDS"], design="none", kind="feature")
G("R13-SEAM-LIFECYCLE", 1, "L", "install services", "ADR-R13-010", "~/store.py ~/entry_tasks.py ~/solve_pipeline.py ~/solve_gate.py ~/coordinator.py ~/__init__.py ~/worker_pipe.py ~/room_record.py ~/snapshots.py",
  "A store saves by asking for its document after the read has landed, each module's last save runs once at unload and at stop, loads start after construction, and an await of the cycle returns only if the entry lives and the mode is the one it began in. Energy is saved after the last interval is settled. P05's rest goes here.",
  mech=["entry-last-save", "entry-left-prune", "save-takes-a-builder", "store-field-table", "store-reads-counted", "start-order", "tick-in-entry-tasks", "gate-lives-with-coordinator", "worker-reap", "room-history-snapshot", "one-commit-check", "ctx-publish-fresh"], absorbs=["R12-SIMPLIFY-P05"], after=["R13-REPLAY-HOME"], design="adr", kind="defect", issues=[3784, 3744, 4767])
G("R13-HUB-SPLIT", 2, "M", "hub", "ADR-R13-010", "~/coordinator.py ~/worker_pipe.py ~/solve_record.py ~/entry_config.py ~/rooms.py",
  "The process worker leaves the coordinator (about 400 lines and seven globals), yes/no questions about the installation move to entry_config, and room readings stop loading solver arithmetic. No finding: it opens the layers the n-zone model and the feeds need.",
  after=["R13-SEAM-FEEDS", "R13-SEAM-LIFECYCLE", "R13-SOLVE-INPUTS"], design="adr", kind="refactor")
G("R13-SOLVE-INPUTS", 1, "L", "solve run", "ADR-R13-005", "~/solve_record.py ~/whatif.py ~/coordinator.py ~/fuse_advisor.py ~/price_tiles.py",
  "One function builds the limits of the plan and of every what-if, from readings taken once. Today the what-if leaves out manual pins, the fuse, the learned capacity, free heat and room sources. Control: an ask that changes nothing answers 0 in every house. Comes before the page that multiplies its callers.",
  mech=["whatif-answer-key"], facts=["whatif-limits-vs-solve-record"], design="adr", kind="defect")
G("R13-CAPS-AND-FLOORS", 2, "M", "solve run", "ADR-R13-005", "~/comfort_floor.py ~/whatif.py ~/coordinator.py ~/solve_record.py ~/inputs.py ~/power_guard.py",
  "One list of ceilings and floors, each with its reason: the power limit other automations can set, and the mold guard with each humidity beside its own temperature, a slow mean over days, and the setting explained. Steady humidity and one sensor give the same floor as today.",
  items=["idea:power-limit", "plan:mold-guard"], facts=["raised-floor-reason"], after=["R13-SOLVE-INPUTS"], design="owed", kind="feature")
G("R13-HONEST-SAVING", 1, "L", "money", "ADR-R13-011", "~/ledger.py ~/scenario_savings.py ~/payload.py ~/sensor.py ~/tariff.py ~/www/heatpump-optimizer-card.js",
  "The saving in parts that sum to today's total to the cent: cheaper hours, cooler rooms, stored heat. One length of a month, published. A peak window closes by the clock, whatever the call order.",
  mech=["period-close", "fee-piecewise"], items=["idea:honest-saving"], design="owed", kind="feature")
G("R13-BACKUP-HEATER", 2, "S", "money", "ADR-R13-011", "~/ledger.py ~/pump_signals.py ~/sensor.py",
  "What the electric heater costs, as one line of the same settlement and one row of the message table. No signal, no line.",
  items=["idea:backup-heater"], after=["R13-HONEST-SAVING", "R13-MESSAGE-PATH"], design="none", kind="feature")

# ------------------------------------------------------------------ what a person meets
G("R13-SEAM-NOTICES", 1, "L", "install services", "ADR-R13-011", "~/issues.py ~/repairs.py ~/setpoint_check.py ~/notifier.py ~/legionella.py ~/legionella_notices.py ~/__init__.py",
  "A notice is raised with its entry, kept over a reload, and cleared by the first settled cycle that does not raise it again. Checks return findings and never touch the registry. A feature switched off withdraws what it said. Reverses D6-s6-03's repair: its test stays and must hold.",
  mech=["issue-lifecycle", "notice-per-entry", "feature-off-withdraws", "absent-signal", "layer-declared", "age-not-ahead", "event-saved"], design="adr", kind="defect",
  metrics={"layer_violations": 1.0, "coord_footprint": 0.0007}, fitness=["setpoint_check imports neither homeassistant nor issues and names no hass"], issues=[4746])
G("R13-MESSAGE-PATH", 1, "L", "surface", "ADR-R13-011", "~/notifier.py ~/issues.py ~/plan_breach.py ~/cold_watch.py ~/config_flow.py ~/strings.json blueprints/automation/notifications.yaml",
  "One table: event or notice, urgency (act now, look, log), group, text, button. Phone messages, trouble first; the cold alarm; fewer notices. Quiet hours queue instead of drop. A healthy year replayed gives no cold alarm.",
  items=["idea:phone-messages", "idea:cold-alarm", "idea:fewer-notices"], after=["R13-SEAM-NOTICES"], design="owed", kind="feature")
G("R13-ALL-WELL", 2, "M", "surface", "ADR-R13-011", "~/all_well.py ~/sensor.py ~/www/heatpump-optimizer-card.js",
  "One line, one sensor, one place that writes the sentence; the card prints it. With `still learning`. A stale input gives `cannot see`, never `well`. The score moves to the health page.",
  items=["idea:all-well", "idea:still-learning"], after=["R13-MESSAGE-PATH", "R13-CARD-HOUSE"], design="owed", kind="feature")
G("R13-SEAM-ENTITIES", 1, "L", "surface", "ADR-R13-011", "~/entity.py ~/sensor.py ~/climate.py ~/plan_rows.py ~/coordinator.py ~/www/heatpump-optimizer-card.js",
  "An entity's gate is one declaration, from which availability, default and reason follow; five mixins become one. Every plan sensor and the card read one published `plan is too old`. New entities appear after the update, and plan sensors go unavailable in Off: release note.",
  mech=["entity-gate", "entity-fact-reader", "plan-in-force", "flat-price-one-test", "valve-one-reason"], design="adr", kind="defect")
G("R13-SETTINGS-TABLE", 1, "L", "setup", "ADR-R13-009", "~/setting_ranges.py ~/config_flow.py ~/services.py ~/services.yaml ~/quick_setup.py ~/comfort_learning.py ~/strings.json ~/settings_index.py",
  "One table of settings as data: range, unit, default, page, who switches it off, which companion it needs. Form, services, learners and store read it; one judge checks the configuration a save would leave, on every door, and only the pair the save touches. Combi store in quick setup comes with it.",
  mech=["settings-save-judge", "setting-row-owner", "services-form-from-schema", "services-judge-first", "refusal-by-key", "names-from-keys", "quick-setup-off-answer"], absorbs=["R13-COMBI-QUICK-SETUP", "R12-NZONE-CONFIG-FLOW"], after=["R13-ASSISTANT-REMOVAL"], design="adr", kind="defect", issues=[4423],
  facts=["day-comfort-max", "wood-price-min", "quiet-step", "hot-water-min-35", "card-fallback-hours-and-comfort"],
  metrics={"literal_clone_copies": 0.3109}, fitness=["all 293 option rows equal: key, order, default, widget, group"])
G("R13-INPUT-RANKING", 2, "L", "setup", "ADR-R13-009", "~/input_rank.py ~/topology.py ~/thermal_model.py ~/sensor.py ~/config_flow.py ~/setup_slots.py ~/device_prefill.py ~/strings.json ~/www/heatpump-optimizer-card.js",
  "One function gives every optional input with rank, gain, what is lost without it, and whether that is measured or estimated. First setup, last page, overview, card and entity read it; the three rankings and the typed `recommended` go. The order is measured over the setup matrix (cloud). Mandatory and optional are marked alike on every page.",
  mech=["gap-window-terms", "prefill-one-resolver"], items=["idea:clear-first-setup"], facts=["next-sensor"], after=["R13-SETTINGS-TABLE"], design="owed", kind="feature")
G("R13-FIRST-HOUR", 3, "M", "setup", "ADR-R13-009", "~/config_flow.py ~/setup_page.py ~/www/heatpump-optimizer-card.js ~/strings.json",
  "The last page of setup and three steps on the card, both from the ranking. A dashboard the user made is never changed.",
  items=["idea:first-hour"], after=["R13-INPUT-RANKING", "R13-CARD-HOUSE"], design="owed", kind="feature")
G("R13-HELP-PAGE", 1, "L", "setup", "ADR-R13-009", "~/help_checks.py ~/help_page.py ~/plan_start.py ~/config_flow.py ~/solve_pipeline.py ~/strings.json",
  "The approved page without AI, 28 rows, in its own four steps. The AI box only if its test passes. The owner still owes who may read it.",
  items=["owner:help-page"], absorbs=["R13-HELP-PAGE", "R12-OWNER-ASSISTANT-GUIDE"], after=["R13-ASSISTANT-REMOVAL"], design="approved: 1670858cb9", kind="feature")
G("R13-CARD-HOUSE", 1, "XL", "card", "ADR-R13-012", "~/www/heatpump-optimizer-card.js tests/card.mjs tests/card_browser.mjs docs/dashboard-card.md",
  "The card as approved, in house.md's own steps, each shipping alone: 1 to 4, 7, then 6, for one zone and two floors. Step 2 first: it cures four findings outright and carries the shared blocks, the control rule and the aligned time fields.",
  mech=["card-shared-blocks", "card-control-rule"], absorbs=["R13-CARD-HOUSE"], items=["owner:card-house", "owner:time-inputs-aligned"], after=["R13-CARD-HELPERS"], design="approved: house.md 5ca22c83, REVIEW-3", kind="feature")
G("R13-CARD-HOUSE-ZONES", 2, "L", "card", "ADR-R13-012", "~/www/heatpump-optimizer-card.js tests/card.mjs",
  "Steps 5, 8, 9 and 10: the house for zone groups, with each group's name, temperature and line.",
  absorbs=["R12-NZONE-CARD-DOCS"], after=["R13-CARD-HOUSE", "R13-NZONE-PUBLISH"], design="approved: house.md", kind="feature")
G("R13-FAMILY-VIEW", 3, "S", "card", "ADR-R13-012", "~/www/heatpump-optimizer-card.js",
  "A setting of the same card, never a second card: the house, the line, and the buttons this house has.",
  items=["idea:family-view"], after=["R13-ALL-WELL", "R13-THERMOSTAT", "R13-HOT-WATER-WISH"], design="owed", kind="feature")
G("R13-WHAT-IF-PAGE", 3, "L", "card", "ADR-R13-012", "~/www/heatpump-optimizer-card.js ~/whatif.py ~/services.py",
  "Seven sliders, the quick plan at once and the full plan after it; cost and coldest room always together. The three comfort choices are three ready positions of the page. The two sliders on the Plan tab go (owner's question).",
  items=["owner:what-if-page", "idea:comfort-choice"], after=["R13-SOLVE-INPUTS", "R13-SEAM-SPEED", "R13-CARD-HOUSE", "R13-THERMOSTAT"], design="owed", kind="feature")
G("R13-LOOK-BACK", 3, "M", "card", "ADR-R13-012", "~/www/heatpump-optimizer-card.js ~/services.py",
  "The page that reads the day record.",
  items=["idea:look-back"], after=["R13-DAY-RECORD", "R13-CARD-HOUSE"], design="owed", kind="feature")

# ------------------------------------------------------------------ zones
G("R13-NZONE-PUBLISH", 1, "M", "plan form", "ADR-R13-013", "~/payload.py ~/published_plan.py ~/topology.py ~/rooms.py tests/zone_rows.py",
  "`zones` and `zone_forecast` get their writer: limits, age and whether measured, within 16,384 bytes at 32 zones. The card's test fixture is shown to be the real shape. A box the diagram draws can be moved.",
  ids=["D5-s4-01"], absorbs=["R12-NZONE-CYCLE-SURFACE"], facts=["zone-names-and-traces"], design="approved: design/r13-per-room-r5", kind="feature")
G("R13-ONE-ENGINE-END", 1, "L", "physics", "ADR-R13-013", "~/zone_physics.py ~/zone_solver.py ~/optimizer.py ~/room_alloc.py ~/zone_learning.py",
  "What is left of one engine: lower-floor special cases, `SplitZone.air_c`, `house_slab_c`, one continuation, a zone's own night limit, a loss set to 0 that keeps the measured one. P11's list is checked once and closed.",
  absorbs=["R12-ONE-ENGINE", "R12-SIMPLIFY-P11"], after=["R13-SEAM-STEP-KERNEL"], design="approved: round 12 design", kind="refactor")
G("R13-NZONE-ROOM-LAW", 2, "L", "solver", "ADR-R13-013", "~/room_alloc.py ~/zone_solver.py ~/solve_record.py ~/emitters.py",
  "Part 1 of the approved design: thermostat law, circuit supply, ceilings per room, one judge. Shadow only, writes nothing. Its extra solves are the quick solve.",
  absorbs=["R13-NZONE-FULL-MODEL"], items=["owner:nzone-full"], after=["R13-SEAM-SPEED", "R13-ONE-ENGINE-END", "R13-EMITTER-KNOWN"], design="approved: design/r13-per-room-r5", kind="feature")
G("R13-NZONE-ACTUATION", 3, "L", "other writes", "ADR-R13-013", "~/room_actuation.py ~/rooms.py ~/heat_curve.py ~/wishes.py ~/coordinator.py",
  "Parts 2a and 2b: measured water less the shift in one rule; writes to a room's thermostat through the door, holds in the ledger, a person's own change as a wish. Seven shadow days of ten before the first write in a house.",
  after=["R13-NZONE-ROOM-LAW", "R13-TIMED-WISH", "R13-SEAM-STEP-PASS"], design="approved: design/r13-per-room-r5", kind="feature")
G("R13-NZONE-FORM", 3, "M", "setup", "ADR-R13-013", "~/zone_flow.py ~/config_flow.py ~/www/heatpump-optimizer-card.js ~/strings.json",
  "Part 3: the choice per room in the form and its row on the card. Opens control to users, behind a choice that is off.",
  after=["R13-NZONE-ACTUATION", "R13-CARD-HOUSE-ZONES", "R13-SETTINGS-TABLE"], design="approved: design/r13-per-room-r5", kind="feature")
G("R13-NZONE-VALVE-HOUSES", 3, "L", "solver", "ADR-R13-013", "~/room_alloc.py ~/emitter_learning.py ~/zone_learning.py",
  "Houses behind a mixing valve, where the zone's emitters are learned. No second learner: main's has the source already. What is missing is the proof: five cells at 30 minutes over the full weather set.",
  after=["R13-NZONE-ROOM-LAW"], design="owed", kind="feature")

# ------------------------------------------------------------------ one fact, one owner; small rules
G("R13-ONE-FACT-ONE-OWNER", 2, "M", "settings", "ADR-R13-016", "~/const.py ~/optimizer.py ~/name_match.py ~/defrost.py ~/store_schema.py ~/narrative.py ~/services.yaml ~/strings.json tests/features_surface.py",
  "The facts of the one-source study that have no comparing check, and the repeated rows that are one fact. Python owns; card, services and texts are compared by the test #5063 began. Nine solver defaults read const. D7-s3-01 is cured by #5063: its harness is run and it closes here. Predict from the counter after R13-MEASURES-HONEST.",
  ids=["D7-s3-01"], facts=["nine-solver-defaults", "manual-plan-window", "modes-and-channels", "room-limit-32", "solar-gain-range", "open-window-relief", "retry-five-minutes"], after=["R13-SETTINGS-TABLE", "R13-SYSID-ONE-FIT", "R13-MEASURES-HONEST"], design="adr", kind="refactor", items=["prework:two-rules"],
  metrics={"literal_clone_copies": 0.9773}, fitness=["a name is added only for one fact, never for equal values", "the comparing test fails when either side moves"])
G("R13-HA-RULES", 1, "S", "surface", "ADR-R13-016", "~/quality_scale.yaml ~/manifest.json ~/entity_shims.py",
  "Three quality rules are deliberately not met: say so, each with its reason. The stub's package named right; the shims below the lowest Home Assistant go.",
  mech=["ha-rule-record", "dependency-exception", "stub-statement", "ha-floor-shims"], design="none", kind="defect")

# ------------------------------------------------------------------ records, audit, policy
G("R13-RECORDS-ONE-READER", 1, "M", "governance records", "ADR-R13-015", "tools/audit/seat/batch_build.py tools/audit/seat/review_strength.py tools/audit/seat/round_metrics.py tools/pr/app_comment.sh tools/audit/seat/ci_pause.py",
  "Merges, runs and verdicts are each read in one place; a verdict is posted once; a cancelled run names its cause. First-verdict yield is 0.698, not 0.852.",
  mech=["verdicts-one-reader", "verdict-posted-once", "runs-one-reader", "cancel-cause"], cards=["E13-ROUND-METRICS-CLOSED", "E13-MERGE-GROUP-LINK", "E13-ROLE-CLAUSES"], after=["R13-PLAN-one-date"], design="adr", kind="instrument")
G("R13-AUDIT-UNIVERSE", 2, "M", "governance records", "ADR-R13-015", "tools/audit/product_reads.py tools/audit/enumerate.py tools/audit/fold_ledger.py dev/audit/config/bugclasses.json dev/audit/config/objective.json",
  "What round 14's finders count with: no unreachable cell in the universe, ledgers that agree with each other. The six ledgers of D12 and D16 are merged and read. `band_model_gap` is set to 0.2, as the owner accepted.",
  mech=["audit-universe", "class-ledger-checked", "product-reads-list-slot", "objective-axes"], cards=["E13-T-band_model_gap", "E13-D12-LEDGER", "E13-D16-LEDGER", "E13-RULE-LINK"], after=["R13-FINDER-RECORDS"], design="none", kind="instrument", issues=[4738])
G("R13-FINDER-RECORDS", 0, "S", "governance records", "ADR-R13-015", "dev/audit/rounds/round12/ dev/audit/rounds/round13/",
  "Round 12's finder reports and one judge record land, round 13's with them, without which three terms of the objective cannot be read. Coverage is read per step from round 13's reports and each short step is named.",
  cards=["E13-FINDER-RECORDS", "E13-COVERAGE-SHORT"], design="none", kind="record")
G("R13-HELD-OUT", 0, "S", "governance records", "ADR-R13-015", "tools/audit/seat/plant_recall.py tools/audit/seat/finder_overlap.py",
  "Known faults nobody was told of: the finder half is counted after the judge, the reviewer half needs five of them in this round's fix branches, so it starts before the first fix is reviewed. What they are stays with the orchestrator.",
  cards=["E13-HELD-OUT-CHECKS"], design="none", kind="instrument")
G("R13-SEVERITY-TEXT", 1, "S", "policy", "ADR-R13-017", "dev/governance/roles/COMMON.md dev/governance/dimensions/D11.md dev/governance/dimensions/D13.md dev/governance/roles/verifier.md",
  "The approved definition stands once. Before round 14's finders; the owner approves the text.",
  items=["owner:severity-definition"], design="none", kind="policy")
G("R13-AUDIT-PLAN-PERMANENT", 1, "S", "governance checks", "ADR-R13-017", ".claude/workflows/audit-plan.js .claude/workflows/audit-verify.js tools/audit/seat/p3/",
  "The updated workflow lands with its checker, its tests and the roster path of audit-verify.js. The architect's copy and its list of changes are with the orchestrator.",
  items=["owner:audit-plan-permanent", "intake:script-trial"], after=["R13-CHECKS-SAY-RED"], design="none", kind="instrument")
G("R13-BETA-CHANNEL", 1, "S", "release", "ADR-R13-017", "tools/release/stamp.py hacs.json README.md",
  "Trial versions between the three minor releases, at most ten, each from a green main; stamp.py ignores them today. Only if the owner takes the channel.",
  items=["owner:release-pace"], design="adr", kind="instrument")
G("R13-ONE-RECORD", 2, "M", "governance records", "ADR-R13-017", "tools/audit/seat/bus.sh tools/audit/seat/roster_edit.py",
  "One record and one writer for claims, messages, results and verdicts, one queue, an archive of finished records. No database.",
  items=["owner:one-record"], after=["R13-GATE-writer-reviewer", "R13-LOOPS-end", "R13-ROSTER-derived-done"], design="owed", kind="instrument")

# ------------------------------------------------------------------ text
G("R13-TEXT-DOCS", 4, "M", "text", "ADR-R13-018", "README.md docs/ blueprints/",
  "README and docs: 40 judged sentences and the sentences lost in a merge (#4379). Each product group already corrects what it makes false (R13-DOCS-CHANGE-FIRST), so this is the rest.",
  pack=["text-docs"], mech=["user-docs"], after="PRODUCT-TAIL", design="none", kind="text")
G("R12-TEXT-product-strings", 4, "M", "text", "ADR-R13-018", "~/strings.json ~/translations/",
  "Every string after the last change that moves one, with one table of writing rules per language checked beside sentence case.",
  pack=["text-strings"], mech=["catalogue-lint"], absorbs=["R12-TEXT-product-strings"], after="PRODUCT-TAIL", design="none", kind="text")
G("R12-TEXT-comments-production", 4, "L", "text", "ADR-R13-018", "~/",
  "Comments of the package and the card that contradict the code. First strike out what the refactorings deleted.",
  pack=["text-package", "text-card"], absorbs=["R12-TEXT-comments-production", "R12-TEXT-card"], after="PRODUCT-TAIL", design="none", kind="text")
G("R12-TEXT-comments-tooling", 1, "L", "text", "ADR-R13-018", "tools/ .claude/workflows/ .github/",
  "202 judged units in the tools; no product group touches them. In four parallel lanes by folder, after the dead tools are deleted.",
  pack=["text-tools"], absorbs=["R12-TEXT-comments-tooling"], after=["R13-CHECKS-SAY-RED"], design="none", kind="text")
G("R12-TEXT-dev-docs", 1, "L", "text", "ADR-R13-018", "dev/ CLAUDE.md SECURITY.md ROADMAP.md RELEASE_NOTES.md",
  "The development record states the tree. 101 judged units, none behind a product group. Dead and stale policy documents go with it (the owner's order of 25 December).",
  pack=["text-dev"], absorbs=["R12-TEXT-dev-docs", "R12-OWNER-STATELESS-DOCS"], after=[], design="none", kind="text")
G("R12-TEXT-comments-tests", 4, "L", "text", "ADR-R13-018", "tests/",
  "Comments of the test suite and tests/README.md, with the 77 unlanded lines of the readme branch, each checked again.",
  pack=["text-tests"], absorbs=["R12-TEXT-comments-tests", "R12-TEXT-tests-readme"], items=["intake:tests-readme-branch"], after="PRODUCT-TAIL", design="none", kind="text")
G("R13-TEXT-VERIFY", 5, "M", "text", "ADR-R13-018", "docs/ ~/strings.json tests/README.md",
  "One last check of every surface, in parallel readers: each text finding again against the code as it ends. Replaces six verify groups.",
  absorbs=["R12-TEXT-verify-strings", "R12-TEXT-verify-comments", "R12-TEXT-verify-docs", "R12-TEXT-verify-card", "R12-TEXT-verify-dev"], items=["intake:text-issues"],
  after=["R13-TEXT-DOCS", "R12-TEXT-product-strings", "R12-TEXT-comments-production", "R12-TEXT-comments-tests", "R12-TEXT-comments-tooling", "R12-TEXT-dev-docs"], design="none", kind="text")

# ------------------------------------------------------------------ open groups that stay as they are (the live entry, plus what joins)
KEEP = {
    "R13-HOTFIX-LIVE-1": dict(wave=0, adr="ADR-R13-001", ids=["D15-s2-78", "D15-s2-79"], note2="D15-s2-78 and D15-s2-79 are cured by #5081 and #5075: run their harness and close."),
    "R13-OWNER-CI-TIME": dict(wave=0, adr="ADR-R13-015", mech=["ci-time"], items=["owner:ci-time"]),
    "R13-GATE-one-door": dict(wave=0, adr="ADR-R13-015", cards=["E13-GATE-RED-CAUSE"]),
    "R13-GATE-test-box": dict(wave=0, adr="ADR-R13-015"),
    "R13-GATE-writer-reviewer": dict(wave=0, adr="ADR-R13-015", mech=["approval-needs-verdict"]),
    "R13-GATE-no-admin": dict(wave=1, adr="ADR-R13-015", mech=["merge-origin-check"], ids=["D11-s4-01"]),
    "R13-ROSTER-derived-done": dict(wave=0, adr="ADR-R13-015", mech=["critical-path-live"]),
    "R13-POLICY-standin": dict(wave=1, adr="ADR-R13-017", mech=["policy-one-place", "decisions-linted", "score-target"], cards=["E13-CARD-AFTER"], items=["owner:convergence"], issues=[3656, 4625, 4735, 4978, 4979, 4980]),
    "R13-POLICY-full-universe": dict(wave=0, adr="ADR-R13-017"),
    "R13-PLAN-one-date": dict(wave=0, adr="ADR-R13-017"),
    "R13-LOOPS-end": dict(wave=0, adr="ADR-R13-015", mech=["selftest-own-checkout"], ids=["D11-s5-07"]),
    "R13-LEAD-exam": dict(wave=1, adr="ADR-R13-015"),
    "R13-HA-DEPS": dict(wave=0, adr="ADR-R13-016"),
    "R13-DOCS-CHANGE-FIRST": dict(wave=0, adr="ADR-R13-018", items=["owner:docs-change-first"]),
    "R12-LEDGERED-SURVIVORS": dict(wave=1, adr="ADR-R13-014"),
    "R12-OWNER-BUG-CAUSE": dict(wave=1, adr="ADR-R13-015", cards=["E13-ESCAPE-FIELDS", "E13-CAUSE-PER-BUG"]),
    "R12-OWNER-SETUP-TESTS": dict(wave=1, adr="ADR-R13-014"),
    "R12-CLASS-CLOSE-PRODUCT": dict(wave=4, adr="ADR-R13-018", items=["intake:kept-issues"], after="PRODUCT-TAIL"),
    "R12-CLASS-CLOSE-GOV": dict(wave=4, adr="ADR-R13-018", items=["intake:mac-selftests", "intake:carries-r10-r11"], absorbs=["R12-GOV-merge-classes"], after=["R13-CHECKS-SAY-RED", "R13-RECORDS-ONE-READER", "R13-AUDIT-UNIVERSE", "R13-POLICY-standin"], issues=[3313, 3369, 3961]),
    "R13-CLOSEOUT-CLEANUP": dict(wave=5, adr="ADR-R13-018", cards=["E13-TOKEN-LEDGER", "E13-OPEN-AT-BASELINE"], absorbs=["R13-INTAKE-R12-RESIDUE"], items=["intake:late-review-carries"], after="ALL"),
    "R13-STAMP-ROUND-MAJOR": dict(wave=5, adr="ADR-R13-017"),
}
DONE_GROUPS = {"R13-ARCHITECT-PLAN": "This plan. It closes at the owner's approval and takes no time in the projection."}
# Product groups nothing else of the product waits for: the text groups follow them.
SEAM_OF_KEEP = "governance"


# ---- revision 2: what the attack changed (ATTACK.md gives the reason for each line)
BY = {g["group"]: g for g in GROUPS}


def change(x, note="", files="", after=(), drop=(), ids=(), **k):
    g = BY[x] if x in BY else KEEP[x]
    if note:
        key = "note" if x in BY else "note2"
        g[key] = (g.get(key, "") + " " + note).strip()
    if files:
        g["files"] = list(dict.fromkeys(g["files"] + files.split()))
    if after or drop:
        g["after"] = [y for y in g.get("after") or [] if y not in drop] + [y for y in after if y not in (g.get("after") or [])]
    if ids:
        g["ids"] = g.get("ids", []) + list(ids)
    g.update(k)


def swap(x, old, new):
    assert old in BY[x]["note"], (x, old)
    BY[x]["note"] = BY[x]["note"].replace(old, new)


# edges
change("R13-NZONE-ACTUATION", "A house whose pump follows a flow set point: the room shift and the power loop touch one figure, so the loop is settled first.",
       files="~/pump_arbiter.py ~/flow_anchor.py ~/flow_lift.py", after=["R13-SEAM-POWER-LOOP", "R13-THERMOSTAT", "R13-SEAM-HOLD-LEDGER"], drop=["R13-SEAM-STEP-PASS"])
change("R13-NZONE-FORM", after=["R13-SEAM-STEP-PASS"])
G("R13-PAUSE", 2, "S", "overrides", "ADR-R13-003", "~/wishes.py ~/off_restore.py ~/switch.py ~/strings.json docs/configuration.md",
  "Pause: Off, and back at a time. Needs the hold ledger, because under Off one device that is away today leaves the others on the optimizer's values. The pump then runs by itself. Only a measured room at the house's own lowest temperature ends a pause, with a message; the frost hold by outdoor temperature never does, so nobody's service visit is interrupted.",
  items=["idea:pause"], after=["R13-TIMED-WISH", "R13-SEAM-HOLD-LEDGER"], design="owed", kind="feature", sev="medium")
BY["R13-PAUSE"] = GROUPS[-1]
BY["R13-TIMED-WISH"]["items"] = [x for x in BY["R13-TIMED-WISH"]["items"] if x != "idea:pause"]
swap("R13-TIMED-WISH", "Carries pause. ", "")
swap("R13-TIMED-WISH", " The frost floor ends a pause.", " Away is settled at every cycle, not only as a solve is prepared.")
change("R13-FAMILY-VIEW", after=["R13-PAUSE"])
change("R13-THERMOSTAT", "A call without an end, as an automation makes it, keeps today's meaning: the value stays until it is changed. An end is given by the card and by the new action. Comfort mode keeps its stored target at the update.",
       after=["R13-SEAM-SPEED", "R13-SOLVE-INPUTS"])
change("R13-SEAM-SPEED", "Two pull requests: the valved walk first; the solve from the plan in hand and the quick solve after R13-SEAM-SOLVE-RECORD, which rewrites the same descents. The two reflective writes the merged step-speed work added to zone_physics.py go here.",
       fitness=["reflective_writes back to 13, its value at the baseline"])
change("R13-HYBRID-SOURCE", "The season switch says the burner may fire, not that it does: the pump still holds the tank's minimum and hygiene whenever the measured tank falls below need, and without a tank sensor the option takes no duty from the pump. D8-s1-03 may ship first, alone.",
       files="~/dhw_planner.py ~/optimizer.py ~/pump_arbiter.py ~/coordinator.py ~/sensor.py", after=["R13-HOT-WATER-STEP", "R13-SEAM-STEP-PASS"], wave=2)
change("R13-HONEST-SAVING", after=["R13-CARD-HELPERS"])
change("R13-INPUT-RANKING", "The gap terms the three rankings compute become one record here, not earlier.", after=["R13-CARD-HELPERS"], metrics={"params_over_10": 0.3219},
       fitness=["the removed rankings are deleted, not wrapped"])
change("R13-PRICE-SOURCES", after=["R13-SETTINGS-TABLE"])
change("R13-HELP-PAGE", "Its step that edits the form comes after R13-SETTINGS-TABLE; the others wait for nothing.")
change("R13-MESSAGE-PATH", "Its form part comes after R13-SETTINGS-TABLE. No cold alarm from a predicted room: a house without a room sensor gets none and is told so.")
change("R13-ALL-WELL", "A house without a room sensor reads `room not measured`, not a fault.")

# findings in a better home
change("R13-SEAM-OBJECTIVE", "The choice among several starts, the hold schedule and the best runs (D0-s1-02, D0-s1-72, D0-s2-71, D0-s2-72) belong to the one descent stage and go here. The second continuation in optimizer.py is removed here and nowhere else.",
       ids=["D0-s1-02", "D0-s1-72", "D0-s2-71", "D0-s2-72"])
change("R13-HOT-WATER-STEP", "The charge function also reaches the hot-water power in optimizer.py (D2-s1-72). Second control, since that function changes them: stores in layers, uniform, and tank in tank, with one and two zones, nobody misses more. Its stress rows must pass before the speed group too.",
       files="~/optimizer.py", drop=["R13-SEAM-SPEED"])
if "one continuation, " in BY["R13-ONE-ENGINE-END"]["note"]:
    swap("R13-ONE-ENGINE-END", "one continuation, ", "")
change("R13-EMITTER-KNOWN", "A return reading goes to the store of its own loop, or to none (D17-s2-01: today it warms the wrong floor's slab and the plan stops heating).",
       files="~/emitters.py ~/slab_seed.py ~/thermal_model.py", ids=["D17-s2-01"])
change("R13-SEAM-NOTICES", "D12-s2-78 ships first, alone: a house without hot water is offered a wrong write to the tank.", files="~/setpoint_check.py", ids=["D12-s2-78"])
if "D12-s2-78 (one line, medium) ships first. " in BY["R13-SEAM-READINGS"]["note"]:
    swap("R13-SEAM-READINGS", "D12-s2-78 (one line, medium) ships first. ", "")
change("R13-SEAM-READINGS", "Later zones get their reading and its lift as the first ones do (D17-s1-03); a solar reading has an upper limit (D1-s3-75).", files="~/pv_forecast.py")
change("R13-SEAM-STEP-PASS", "Supply reads the effective plan, and a closed run clears its on flag too: one half alone still switches on wrongly (D16-s2-72).")
change("R13-SEAM-STEP-KERNEL", "D2-s1-71 is a change of behaviour and a commit of its own, outside the equality proof: a capped source never gives less than no source.")
change("R13-SEAM-HOLD-LEDGER", "The frequency watchdog rests under a fault hold (D16-s3-75, a fault of its own beside D16-s3-04).", files="~/coordinator.py ~/freq_control.py")
change("R13-SETTINGS-TABLE", "The same judge runs at setup and raises a notice, so a fault stored long ago is found too (D15-s2-80, D12-s2-02).", files="~/setup_check.py")
change("R13-CAPS-AND-FLOORS", "The limit ends when its source goes stale. A limit under the pump's lowest level is reported, and the design decides what the rooms and the tank then get: today's solver would switch an on/off pump off for as long as it stands. The frost hold stands above it.")
change("R13-SEAM-LEARN-EVIDENCE", "Where no sensor can see it, the plan's word stays as the weakest evidence, as the documentation promises, and gives way to the first measurement. Control: a house with an indoor sensor and nothing else still learns; hot water off is a known split.")
change("R13-SAFE-STOP", "Covers houses with a timed switch. For a driven curve or set point without one the check row says `not covered`.")
change("R13-CHECKS-SAY-RED", "The old untested refusals and exits (D11-s4-05, D11-s5-01, D11-s5-02) become a counted list that may only fall; the three findings close when the list refuses a rise.")
change("R13-GATE-writer-reviewer", "No merge without a standing verdict (D11-s2-02): merge_pr.sh asks for it.")
change("R13-ROSTER-derived-done", "The critical path is derived from open edges (D11-s2-08), in gate_priority.py.")
change("R13-MEASURES-HONEST", "Expected readings after it: literal copies 97 to 90, attributes set in several places 70 to 74, private reach 2 to 18. Baseline, predictions and end are then read again with the corrected counters; the edit of archscore/counters.py needs the owner's word, the weights and the calibration are not touched.")

# moves and clauses
BY["R13-SEAM-SOLVE-RECORD"]["metrics"] = {"params_over_10": 0.4855}
if " and the feeds need" in BY["R13-HUB-SPLIT"]["note"]:
    swap("R13-HUB-SPLIT", "it opens the layers the n-zone model and the feeds need", "it ends three calls that go the wrong way, and takes 400 lines out of the hub")
change("R13-LEARNER-LAWS", "")
NOT_MERGED = {"D16-s3-75"}
REASON = {x: "no self-test and no reader left: the tool is deleted, and the finding closes on the deletion" for x in ("D11-s4-02", "D11-s4-06", "D11-s5-04", "D11-s5-05")}
RERUN = {"D2-s2-01": "the code at the baseline seems to do what the finding asks for", "D5-s3-01": "the Finnish sentence at the baseline has both figures in the right place"}


# ---- revision 3: the owner's answers of 1 January (PLAN.md, section 9)
G("R13-NZONE-BARE-VALVES", 3, "L", "other writes", "ADR-R13-019", "~/room_actuation.py ~/rooms.py ~/off_restore.py ~/zone_flow.py ~/config_flow.py ~/strings.json ~/www/heatpump-optimizer-card.js tests/room_plant.py docs/configuration.md",
  "Rooms whose valve has no thermostat of its own. A design note and its review come first, and may start as soon as the plan is approved. Ruled: such a valve may be controlled even if it does not open by itself. The test at setup closes it, falls silent, and watches whether it opens; the result chooses the text, not whether control is allowed. A valve that stays shut, or was not tested, gets a very clear warning, which the person accepts for that valve before control can be switched on, and which stays visible afterwards in the form and on the card. It says: if Home Assistant stops, the battery or the radio dies, or the integration is removed, the valve stays where it was, the room may go cold, and the water flow past the pump may fall too low. Another valve in its place asks again. The note answers with measurements: does opening such valves before a planned stop, restart or removal reach them in time; how long may one stay shut before it is opened or the command renewed, so that a crash finds few of them shut, and what does that cost in battery and comfort; how many circuits must stay open for the pump's minimum flow, a silent valve counted as shut; and who holds the room's temperature between two cycles. Holds in the ledger, writes through the door, seven shadow days of ten as for thermostats. Control: a house that does not use it is unchanged, byte for byte. Its row in the form is its last commit, after R13-NZONE-FORM.",
  items=["owner:bare-valves"], after=["R13-NZONE-ACTUATION"], design="owed", kind="feature", sev="medium")
BY["R13-NZONE-BARE-VALVES"] = GROUPS[-1]
change("R13-NZONE-ACTUATION", "Decided: a person's change holds to the room's next day or night boundary, two hours at least; seven of ten shadow days.")
change("R13-NZONE-FORM", "Decided: without a buffer tank a room is offered only with its share of the flow entered.")
change("R13-STRESS-GUARD", "One more row per kind of house: the quick solve, from today's plan with one start, beside the full one.")
change("R13-SEAM-SPEED", "Aim: the quick solve under 9 s on a Pi 4 in every kind of house. This group pays for it. Estimated before its work: 1 to 4 s without a buffer tank, 12 s with one zone and a tank, 40 s with two, 33 to 45 s with a wood tank. So the two-zone tank house needs a walk about five times cheaper. An aim, not a gate: a kind that stays above it is named with its figure, and the page shows that it is calculating.",
       fitness=["reflective_writes back to 13, its value at the baseline", "quick solve per kind of house reported against 9 s on a Pi 4"])
swap("R13-WHAT-IF-PAGE", "The two sliders on the Plan tab go (owner's question).", "The two sliders on the Plan tab go. Warmth by day is not among them yet, since it hardly moves today's plan: R13-WHAT-IF-DAY-WARMTH adds it. Aim: under 10 s on a Pi 4 from letting go of a slider to the new figures, in every kind of house. This group pays for all but the solve, 1 s: the way to the worker and back, its turn before background solves, the drawing. Measured from release to figures, per kind. From the first 0.1 s the page shows that it is calculating and that the old figures are old, with the time expected for this house; for a tank house on a Pi 4 that may be 12 to 45 s.")
swap("R13-WHAT-IF-PAGE", "Seven sliders, ", "Six sliders, ")
change("R13-WHAT-IF-PAGE", drop=["R13-THERMOSTAT"], wave=2)  # only the warmth-by-day slider needed it
G("R13-WHAT-IF-DAY-WARMTH", 3, "S", "card", "ADR-R13-012", "~/www/heatpump-optimizer-card.js ~/whatif.py tests/card.mjs",
  "The seventh slider, warmth by day, and its place in the three ready positions. It comes when the thermostat and the new objective have made it move the house. Shown first, in the study's six houses: one degree more leaves no house cooler, where four of six became slightly cooler before. If that does not hold, the slider stays away and the figures go to the owner.",
  items=["owner:day-warmth-slider"], after=["R13-WHAT-IF-PAGE", "R13-SEAM-OBJECTIVE", "R13-THERMOSTAT"], design="none", kind="feature", sev="low")
BY["R13-WHAT-IF-DAY-WARMTH"] = GROUPS[-1]
swap("R13-HELP-PAGE", "The owner still owes who may read it.", "Everyone in the home may read it; what it changes stays with administrators.")
swap("R13-PRICE-SOURCES", "A price entity without a unit in öre is settled here (owner's question P3).", "A price entity without a unit: setup asks once, and never guesses from the size.")
swap("R13-CARD-HELPERS", "The locale replaces the decimal point house.md C6 chose: tell the owner.", "Numbers stand in the reader's own language (21,5), in place of the point house.md C6 chose: decided.")
swap("R13-BETA-CHANNEL", "Only if the owner takes the channel.", "Decided: yes, for this round.")
swap("R13-SEVERITY-TEXT", "the owner approves the text.", "the definitions are approved, with at most 10 medium faults a round as the limit for converged; the pull request carries them into the policy files.")
change("R13-MEASURES-HONEST", "Decided: the three counters may be corrected, and both ends are read again.")
change("R13-FIX-TWO-FLOOR-VALVE", "Under way: ships in v12.0.1, before the plan.")
BY["R13-MEASURES-HONEST"]["note"] = BY["R13-MEASURES-HONEST"]["note"].replace("the edit of archscore/counters.py needs the owner's word, the weights", "the weights")


# ---- the plan review, first round (REVIEW.md gives each answer)
# R2: the speed group becomes two
BY["R13-SEAM-SPEED"]["note"] = ("The valved walk. First re-measure at main: pull requests 5045 and 5058 made a step cheaper after the baseline. Then the valved sub-step walk as one array operation. "
    "One limit for a plan: 60 s on a Pi 4 (B1 of D9-criteria.md), the box figure derived from it; the older 30 s on the box goes. The two reflective writes the merged step-speed work added to zone_physics.py go here. "
    "It also pays the larger part of the what-if page's aim: the house with two zones and a tank needs a walk about five times cheaper for a quick solve under 9 s on a Pi 4.")
BY["R13-SEAM-SPEED"]["mech"] = ["valved-step-cost"]
BY["R13-SEAM-SPEED"]["fitness"] = ["reflective_writes back to 13, its value at the baseline", "golden plans equal, or claimed with their direction"]
G("R13-QUICK-SOLVE", 1, "M", "solver", "ADR-R13-007", "~/optimizer.py ~/work.py ~/solve_gate.py ~/whatif.py tests/stress.py",
  "The solve from the plan in hand, and the quick solve. A solve after a changed bound descends from the plan that stands; one quick solve (from today's plan, one start) serves the what-if page, the wish's answer and the room ceilings. Background solves take their turn by what they cost. Aim: the quick solve under 9 s on a Pi 4 in every kind of house; estimated before this round's work 1 to 4 s without a buffer tank, 12 s with one zone and a tank, 40 s with two, 33 to 45 s with a wood tank. The check: one row per kind of house in the stress run. A kind that reads under 9 s may not rise above it; a kind above it stands in a list with its figure, which may only fall.",
  mech=["resolve-from-incumbent", "background-by-cost"], after=["R13-SEAM-SPEED", "R13-SEAM-SOLVE-RECORD"], design="owed", kind="defect",
  fitness=["quick solve per kind of house: under 9 s on a Pi 4 it stays there, above it the listed figure only falls"])
BY["R13-QUICK-SOLVE"] = GROUPS[-1]
for x in ("R13-THERMOSTAT", "R13-NZONE-ROOM-LAW", "R13-WHAT-IF-PAGE"):
    change(x, drop=["R13-SEAM-SPEED"], after=["R13-QUICK-SOLVE"])
change("R13-SEAM-OBJECTIVE", "It needs the cheaper walk of R13-SEAM-SPEED to pay for its second descent, not the quick solve; in optimizer.py it goes before R13-QUICK-SOLVE where both are ready.")
change("R13-STEP-INPUT", "Waits for the walk only.")

# R3: orders of the help page and the messages
HELP = "The help page's row `hot_water` says that this version runs short more often in some houses and that a repair is planned. Once that is repaired the sentence goes: its part of the row, its line of the report and its text in six languages. "
change("R13-HOT-WATER-STEP", HELP + "If R13-HELP-PAGE is on main, this group removes it; if not, the page ships without it.", files="~/help_checks.py ~/help_page.py ~/strings.json tests/help_checks.py")
swap("R13-HELP-PAGE", "Its step that edits the form comes after R13-SETTINGS-TABLE; the others wait for nothing.",
     "It waits for no settings table: the page is an entry in the options menu and adds no setting. If R13-HOT-WATER-STEP is on main first, the row `hot_water` ships without the sentence about running short.")
swap("R13-MESSAGE-PATH", " Its form part comes after R13-SETTINGS-TABLE.", " The new choices in the form are R13-MESSAGE-FORM.")
BY["R13-MESSAGE-PATH"]["files"] = [f for f in BY["R13-MESSAGE-PATH"]["files"] if not f.endswith("config_flow.py")]
G("R13-MESSAGE-FORM", 2, "S", "setup", "ADR-R13-011", "~/config_flow.py ~/strings.json tests/golden/config_flow.json",
  "The choices of the messages in the form: which urgency reaches the phone, and quiet hours that queue. Rows of the one settings table, never rows of their own. Until it lands the messages use the settings there are today.",
  after=["R13-MESSAGE-PATH", "R13-SETTINGS-TABLE"], design="none", kind="feature", sev="low")
BY["R13-MESSAGE-FORM"] = GROUPS[-1]

# notes
change("R13-SEAM-STEP-PASS", "It takes one thing from the write door, the answer that a command is still owed. With the hold ledger it shares only the file, so that is an order.", drop=["R13-SEAM-HOLD-LEDGER"], after=["R13-SEAM-WRITE-DOOR"])
swap("R13-SEAM-HOLD-LEDGER", "Five registration tables, `night_before` and `_RELEASED_HOLDING` go.",
     "The eight registration tables of off_restore.py go (consumers, writers, releases, stale, cooling, stop, before-stop, keeps), with `night_before` and `_RELEASED_HOLDING`.")
change("R13-SEAM-WRITE-DOOR", "`inputs.write_setpoint` is half a door already: build on it.")
BY["R12-TEXT-dev-docs"]["files"] = [f for f in BY["R12-TEXT-dev-docs"]["files"] if f not in ("SECURITY.md", "RELEASE_NOTES.md")]
change("R13-TEXT-DOCS", "With RELEASE_NOTES.md and SECURITY.md, which users read.", files="RELEASE_NOTES.md SECURITY.md", ids=["D6-s1-03", "D6-gh-05"])
change("R12-TEXT-comments-production", "In four parallel lanes by seam, as for the tools. D5-s3-34 (defrost.py) keeps five of its nine units: lines 100, 198, 263 and 503, and in line 306 only the clause on NaN. Lines 85, 161, 352 and 610 and the first clause of 306 are true at the baseline: leave them alone (issue 5776).")
change("R13-CARD-HELPERS", "All four parts have a prototype in source/prototypes (buttons, gestures, lanerows, pD); +1.04 is the four together. The buttons change the blanks between attributes, which card_drift reports as 48 differences: claim them, and nothing else may differ.")
BY["R13-CARD-HELPERS"]["fitness"] = ["card_drift: same markup from the same inputs, but for the claimed blanks between attributes", "no function leaves the census by losing its braces"]
change("R13-SEAM-NOTICES", "The prototype shows the score, not the finished move: it still hands `hass` to every check, and block_duty fails 8 of 286. A check takes readings and settings only.")

# R1: void at the baseline
VOID = {"D2-s2-01", "D5-s3-01", "D7-s3-06"}
RERUN = {}
BY["R13-LEARNER-LAWS"]["note"] = BY["R13-LEARNER-LAWS"]["note"].split(" D2-s2-01 is re-run first")[0]

# R4: every check reaches its seat
TWO = "May not raise `duplication_copies` or `params_over_10`, explained or not: one new copy costs 8.9 and alone loses the target."
FIVE = ("zone_physics.py", "valve_store.py", "sysid.py", "optimizer.py", "thermal_model.py")
for g in GROUPS:
    if any(f.rsplit("/", 1)[-1] in FIVE for f in g["files"]):
        g["fitness"] = list(g.get("fitness") or []) + ["duplication_copies and params_over_10 do not rise"]
        g["note"] = (g["note"] + " " + TWO).strip()


# ---- severities rated again (1 January): what is high comes as early as its real dependencies allow
def first(name, seam, adr, files, note, ids, **k):
    G(name, 1, "S", seam, adr, files, note + " Goes before every other group; ships in the next patch release, no release cut waits for it.", ids=ids, design="none", kind="defect", **k)
    BY[name] = GROUPS[-1]


first("R13-FIX-TIBBER-HOME", "solver", "ADR-R13-010", "~/price_model.py tests/features_plan.py",
      "An account whose first home has no subscription gets no prices, and the setup never ends. The rule: the first home where it has a subscription, as today; else the only home that has one. Where several others have one, nothing is guessed: prices differ by area, so the choice comes with R13-SEAM-FEEDS, which moves this rule as it stands into the one Tibber client.", ["D12-s2-03"])
first("R13-FIX-LOOP-READING", "plant", "ADR-R13-008", "~/emitters.py ~/slab_keep.py ~/strings.json tests/guard_pins.py tests/features_model.py",
      "Radiators below and floor heating above, with the sensor in the radiator loop as the help text says: the hot water is read as a warm floor and the plan stops heating. `read_fields` names the lower floor's slab, or nothing where that floor has none. The saved estimate of an only slab must still go to both state fields (slab_keep.py), or the first cycle fails. This reverses a tested decision: features_model.py and two checks in guard_pins.py say that in such a house the sensor reads the upper floor's loop, while the help text sends people to the radiator loop. Nothing tells the two placements apart, so the reading is not used there, which is the plan of a house without the sensor; the help text says so. Those three checks change, each with this reason. R13-EMITTER-KNOWN later asks which loop the sensor is in and gives each loop its own store, in the same function.", ["D17-s2-01"])
first("R13-FIX-STORE-SAVE", "cycle", "ADR-R13-010", "~/store.py ~/dhw_learning.py ~/coordinator.py ~/boost.py ~/notifier.py ~/room_record.py ~/arbiter_record.py ~/legionella.py ~/tank_memory.py tests/finite_boundary.py",
      "A save that starts while the startup read is under way replaces what is stored with empty values. `async_save` takes a function and calls it after the read has landed; the ten savers hand over the function in place of the finished document. A save from inside a load still does not wait. This is the form ADR-R13-010 decides, so R13-SEAM-LIFECYCLE builds on it and redoes nothing.", ["D1-s2-71"])
first("R13-FIX-BLOCK-FLOOR", "overrides", "ADR-R13-003", "~/boost.py README.md docs/dashboard-card.md tests/block_duty.py tests/boost_duration.py tests/features_actuation.py",
      "With heating blocked the room falls to 15.25 degrees in every house. The block ends at the floor the README names: the house's lowest comfort temperature less economy's 1.5 degrees, never under 15, taken from the function the plan itself uses (`zone_solver.widened_floor`) on the band before it was widened. R13-TIMED-WISH then asks the same function, per zone.", ["D17-s3-02"])
first("R13-FIX-FREQ-SPLIT", "actuation", "ADR-R13-002", "~/coordinator.py tests/features_actuation.py",
      "When a step changes between heating and hot water, the compressor keeps the old frequency, because the mode read a cycle ago still blocks the new duty, although the optimizer wrote that mode itself. `_commanded_split` asks `space_blocked` and `dhw_blocked`, which know that. Its learner readers get the same figure: a control of their own, one day replayed with a mode that follows late and one with a mode that never follows. R13-SEAM-STEP-PASS keeps the rule and moves the ticker. After the set-point hotfix is on main, so that a live comparison can tell the two changes apart.",
      ["D16-s2-01", "D15-s3-05"], after=["R13-HOTFIX-LIVE-1"])

G("R13-COMFORT-MONEY", 1, "M", "solver", "ADR-R13-005", "~/currency.py ~/optimizer.py ~/comfort_learning.py ~/coordinator.py RELEASE_NOTES.md",
  "Comfort is priced in fixed units of money, so a house that pays in euro holds its rooms far dearer than one that pays in SEK: 9 to 87 % more cost for the same day. One reference price per currency multiplies the comfort terms and the default price of a start, where the solver's configuration is built; never the day's own prices. Houses that pay in SEK keep their plans byte for byte. The note answers first: which figure each currency gets and where it comes from; what an unknown currency gets; and what happens to a comfort weight that a person or the learner already turned down against today's scale, since the same weight then buys less comfort. Waits for nothing: it is one factor, not a new descent.",
  mech=["comfort-in-money"], design="owed", kind="defect")
BY["R13-COMFORT-MONEY"] = GROUPS[-1]
BY["R13-SEAM-OBJECTIVE"]["mech"] = [m for m in BY["R13-SEAM-OBJECTIVE"]["mech"] if m != "comfort-in-money"]
swap("R13-SEAM-OBJECTIVE", "Plans move here, once.", "Plans move here, once; only houses that do not pay in SEK have moved before, in R13-COMFORT-MONEY.")
swap("R13-SEAM-OBJECTIVE", "one reference price per currency under the comfort terms, ", "")
swap("R13-SEAM-OBJECTIVE", " Every house without SEK changes plan: release note.", "")
change("R13-SEAM-OBJECTIVE", after=["R13-COMFORT-MONEY"])
BY["R13-EMITTER-KNOWN"]["ids"] = [i for i in BY["R13-EMITTER-KNOWN"]["ids"] if i != "D17-s2-01"]
swap("R13-EMITTER-KNOWN", "A return reading goes to the store of its own loop, or to none (D17-s2-01: today it warms the wrong floor's slab and the plan stops heating).",
     "A return reading goes to the store of its own loop; the form asks which loop the sensor is in. Until then, by R13-FIX-LOOP-READING, it is not used where the lower floor has radiators and the upper a floor loop.")
for x, y in (("R13-SEAM-FEEDS", "R13-FIX-TIBBER-HOME"), ("R13-EMITTER-KNOWN", "R13-FIX-LOOP-READING"), ("R13-SEAM-LIFECYCLE", "R13-FIX-STORE-SAVE"),
             ("R13-TIMED-WISH", "R13-FIX-BLOCK-FLOOR"), ("R13-SEAM-STEP-PASS", "R13-FIX-FREQ-SPLIT")):
    change(x, after=[y])
change("R13-THERMOSTAT", "Waits for the solve record, which carries the target per step, and not for the quick solve: until R13-QUICK-SOLVE the answer to a wish comes with the ordinary solve, up to a minute on a Pi 4, and the card shows that it is calculating. Today's text promises that the plan holds the value, which moves the room by 0.003 K (D17-s3-07); the text goes ahead as its own small pull request.", drop=["R13-QUICK-SOLVE"])
change("R13-QUICK-SOLVE", "If R13-THERMOSTAT is on main first, its answer to a wish moves to the quick solve here.")
FIRST = ["R13-FIX-TWO-FLOOR-VALVE", "R13-HOTFIX-LIVE-1", "R13-FIX-TIBBER-HOME", "R13-FIX-LOOP-READING", "R13-FIX-STORE-SAVE", "R13-FIX-BLOCK-FLOOR", "R13-FIX-FREQ-SPLIT", "R13-COMFORT-MONEY"]
for g in GROUPS:
    if g["group"] == "R13-COMFORT-MONEY":
        g["fitness"] = list(g.get("fitness") or []) + ["duplication_copies and params_over_10 do not rise"]
        g["note"] = (g["note"] + " " + TWO).strip()
DELTA = {"against": "0d6f1f53a05612d890ddd34f749d836daa789b03", "why": "severities rated again by the approved definition, 1 January (55 of 230 changed)",
         "moved": ["D1-s2-71", "D2-s3-01", "D12-s2-03", "D15-s3-05", "D16-s2-01", "D17-s2-01", "D17-s3-02"],
         "groups_added": ["R13-FIX-TIBBER-HOME", "R13-FIX-LOOP-READING", "R13-FIX-STORE-SAVE", "R13-FIX-BLOCK-FLOOR", "R13-FIX-FREQ-SPLIT", "R13-COMFORT-MONEY", "R13-NZONE-BARE-FORM"],
         "edges_dropped": ["R13-QUICK-SOLVE before R13-THERMOSTAT"],
         "edges_added": ["R13-SEAM-HOLD-LEDGER before R13-SEAM-STEP-PASS", "R13-HONEST-SAVING before R13-WHAT-IF-PAGE"]}


# ---- the plan review, second round (REVIEW.md)
# S1: the form's part of the bare valves
swap("R13-NZONE-BARE-VALVES", "Its row in the form is its last commit, after R13-NZONE-FORM.",
     "No such valve can be controlled when this group is merged: the writer refuses a valve that has no stored acceptance, and only R13-NZONE-BARE-FORM can store one. A check proves the refusal. Until then such rooms may collect shadow days if the note allows it.")
BY["R13-NZONE-BARE-VALVES"]["files"] = [f for f in BY["R13-NZONE-BARE-VALVES"]["files"] if f.rsplit("/", 1)[-1] not in ("config_flow.py", "strings.json", "heatpump-optimizer-card.js")]
G("R13-NZONE-BARE-FORM", 3, "S", "setup", "ADR-R13-019", "~/config_flow.py ~/strings.json ~/www/heatpump-optimizer-card.js tests/golden/config_flow.json docs/configuration.md",
  "The form and the card for valves without a thermostat: the test at setup, the warning in the plain words of R13-NZONE-BARE-VALVES, its acceptance for each valve, and the switch that turns control on. The switch is offered only after the acceptance is stored; without it the writer refuses, whatever the form says. Without a buffer tank the room's share of the flow is asked for first. The warning stays visible in the form and on the card, and another valve in its place asks again. Six languages.",
  after=["R13-NZONE-BARE-VALVES", "R13-NZONE-FORM"], design="none", kind="feature", sev="medium")
BY["R13-NZONE-BARE-FORM"] = GROUPS[-1]
# S2
swap("R13-SEAM-STEP-PASS", "It takes one thing from the write door, the answer that a command is still owed. With the hold ledger it shares only the file, so that is an order.",
     "It takes two things from the groups before it: from the write door the answer that a command is still owed, and from the hold ledger the hand-back when an option is switched off (D12-s1-01), which has no exit today.")
change("R13-SEAM-STEP-PASS", after=["R13-SEAM-HOLD-LEDGER"])
# S3
swap("R13-SEAM-OBJECTIVE", "not the quick solve; in optimizer.py it goes before R13-QUICK-SOLVE where both are ready.", "not the quick solve. Where both are ready, R13-QUICK-SOLVE goes first in optimizer.py; an order, not an edge.")
change("R13-QUICK-SOLVE", "In optimizer.py it goes before R13-SEAM-OBJECTIVE where both are ready.")
# prework, ruled on 1 January
for x in ("R13-FIX-TIBBER-HOME", "R13-FIX-LOOP-READING", "R13-FIX-STORE-SAVE", "R13-FIX-BLOCK-FLOOR", "R13-FIX-FREQ-SPLIT"):
    swap(x, "Goes before every other group; ships in the next patch release, no release cut waits for it.",
         "Ruled: ahead of the plan, in v12.0.2. Prototype and what was run: `refs/heads/handoff-wip/r13-prework-patches`, the folder of the finding.")
change("R13-FIX-FREQ-SPLIT", "Starts after v12.0.1.")
change("R13-FIX-LOOP-READING", "The pull request names the three reversed checks.")
# notes
swap("R13-HELP-PAGE", "Everyone in the home may read it; what it changes stays with administrators.",
     "Everyone in the home may read it; what it changes stays with administrators. Home Assistant opens an options menu to administrators only, so the others read it through the action and through a tab on the card, which is the last step here.")
change("R13-HELP-PAGE", files="~/services.py ~/coordinator.py ~/www/heatpump-optimizer-card.js")
change("R13-CARD-HELPERS", "The reviewer compared all 50 states that card_drift draws: only blanks differ. They never draw the feedback row (`feedbackRowHtml`), where two buttons are rewritten: add that state before the claim.")
change("R13-WHAT-IF-PAGE", "The saving shown at the ready positions is the one of R13-HONEST-SAVING.", after=["R13-HONEST-SAVING"])
change("R13-FIX-BLOCK-FLOOR", "Two checks in features_actuation.py expect the old 15 degrees (the house without an indoor sensor, and the resume margins) and change with it.")
