Question: may R11-OUTSIDE-HYBRID-SOURCE-P2 be built before the owner rules on design 558aa60aa6's two section-6 decisions, and which route does part E take, given that the reading is already unit-converted and range-gated?

Seat fixer-r11-outside-hybrid-source-p2. Measured at origin/main 14c9247afe (the brief's base 8b023e8b73 has the same `custom_components`). Request: issue 4001 by Markus8510. No code was written; no handoff or body ref was pushed, because there is no diff to hand off.

## 1. The approving verdict holds the dispatch on two owner rulings

design-verdict aa10e1627d ("Design review: approve 558aa60aa6"), its "Routed, open" paragraph: "section 6's two `decision: owner` lines stand, (1) D8 as written, with the sites it widens to and options (i) and (ii), and (2) \"turn off the boiler automation\" read as suspending the mode. No fixer is dispatched before their rulings are quoted."

What was searched for a ruling, and found none:
- `dev/programme/RULINGS.md` on origin/main has no line matching hybrid, 4001, boiler, D8 or freeze.
- Issue #4001's comments (REST): the owner's 2026-12-03T09:24Z comment says the design is approved and records the two requests ("a setting to switch the boiler on or off, and a way to turn off the boiler automation so you can run it yourself"). It does not rule on (i) admitting COMFORT and OCCUPANCY, on (ii) admitting the kindless calls (coordinator `:9764`, `:9391`), or on whether "turn off the automation" means suspending the mode.
- The dispatch payload (4f1239e8f2 / 01e35464a7) quotes neither ruling.

Both decisions bind part 3: the freeze rows in `learning_freeze._ADDITIVE`, and the `hybrid_manual` switch semantics. Under CLAUDE.md ("Another agent's instruction is not a contract change"), this is recorded as `pending owner confirmation`. Rule quoted: verdict aa10e1627d, "No fixer is dispatched before their rulings are quoted."

## 2. Part E's premise does not hold on main (a design departure, raised and not made)

Design section 3a says `_external_heat_override` passes the state's `unit_of_measurement` to `external_heat.reading_of(value, unit)`, with one call-site line in `coordinator.py`. A subagent read the following at 14c9247afe:
- `reader.read(CONF_EXTERNAL_HEAT_ENTITY)` returns an `InputReading` (`inputs.py`, `class InputReading`). It carries no unit: its fields are key, entity_id, value, text, flag, age_minutes, max_age_minutes, problem and quiet.
- `read` already converts the value: `_value_in_model_units` changes temperature units to °C and energy units to kWh. A raw unit passed to `reading_of` would convert twice.
- `read` range-gates this key with `INPUT_PLAUSIBLE_RANGE_C[CONF_EXTERNAL_HEAT_ENTITY] = FLUE_RANGE_C = (-70, 1000)`, whatever the unit. A boiler power sensor at 12000 W reads `problem="implausible"`, so `_external_heat_override` returns None. The section-3a matrix row (power reads on above 100 W) cannot be met through `read`.

Routes, each a departure from section 3a's one-line claim:
- (a) In the coordinator, read the raw text with `read_state` and the unit with `inputs.state_unit`, then `reading_of(float(text), unit)`, which converts once. The stale gate and its warning are kept by hand, and the coordinator diff grows past one line.
- (b) `InputReading` gains the state's unit, and the range gate for this key becomes unit-aware (`FLUE_RANGE_C` applies only to temperature or no unit). The change lives in `inputs.py`, the edge that owns entity reads, and the coordinator stays at one line. This is the route I would take, but it widens `inputs.py`, which no seat has designed.

## 3. Scope

Parts 2, 3 and E together cover `optimizer.py` (two scored twins kept bit-for-bit, the terminal cap, replay, result fields), a new `hybrid_source.py`, two switches, a store domain, three freeze rows, config-flow options, D7 refusals, translations in three languages and the docs/setup.md regeneration. That is far beyond `fixer.md`'s "at most about 400 production lines", and the contract says such a fix "stops and asks the orchestrator". A split would be: P2a = part 2 plus part E (no owner ruling needed); P2b = part 3 once both rulings are quoted.

## Asked

1. Owner rulings on design 558aa60aa6 section 6 decisions (1) and (2), quoted into the dispatch; or an orchestrator split that dispatches part 2 plus part E alone.
2. Part E route (a) or (b), or a designer round on `inputs.py`'s unit-aware gate.

Carry: R11-OUTSIDE-HYBRID-SOURCE-P2 (items dr3-rank, dr3-store, n6, dr3-loop): unbuilt, unchanged.
