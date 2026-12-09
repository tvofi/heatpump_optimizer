# R11-OUTSIDE-HYBRID-SOURCE-P2: the priced source in the objective, and its options (architect note, round 1)

Designer seat. Base 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe (origin/main); no predecessor handoff head (`after` is empty). Part 1 merged as #4106 (c9ec8f16b5) and is in the base. This note builds parts 2 and 3 of the approved parent design at design/r11-outside-hybrid-source 4f7c96badd (design-verdict b1dd93f5df). It keeps that note's D1 to D9, its invariants (i) to (vii) and its saving decision (a), and changes only what moved at this base or what a carry adds. Request: issue 4001 by Markus8510, read as data; credit Markus8510 and issue 4001 in every commit message and body. No finder harness: outside request. The reporter's attached document (comment 2026-12-02 20:29Z) returns 403 to this seat; the owner's reply of 2026-12-03 09:24Z states the two requests it carries, and section 3 builds them from that text.

## 1. What moved since the parent note (re-measured at the base)

- The source field is `WeatherSeries.second_source`, a `SecondSource` (`valve_store.py`: capacity per step, zero is off; hold temperature; design spread), copied by `from_horizon`. `source_steps` and `source_track` give the kernel's per-step source and its trailing track. Neither `optimizer.py` nor `coordinator.py` passes one yet: `git grep -n "second_source" -- custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/coordinator.py` prints nothing.
- Arms (carry 1dbaf4b7 / 1f71bcea): `arm_through` in `_optimize_with_dhw` walks each arm's plan and scores it with `objective`; `_lowest_arm` ships the lower by `_better_objective`. The fuel term therefore goes inside `objective` and `_cost_terms_batch`, beside the electricity term and weighted the same way, and nothing is added after `_lowest_arm`. The control stays the check in `tests/features_plan.py` "the branched solve scores the operand and the unpriced arm exactly as each runs alone".
- COP (carry 2ac4c7cc / 98dbea8f): the pump's heat is priced by the kernel. Its electrical draw buys heat at `compute_cop` at the step's flow, and stored heat at `marginal_cop`, and both go through the map under `params.cop_map`. Part 2 adds no COP law. Its two explicit readers call those methods: the terminal cap compares the source's cost with the refill value per kWh of heat (`_refill_price`, the window's cheap-tail price, over `marginal_cop` of the buffer at its end temperature, with `_refill_law`'s part-load derate), and the diagnostics' per-step pump heat cost is the price over `compute_cop(outdoor, humidity, flow_temp=planned tank)`, derated by `wood_fuel._derated` as `cheaper_steps` is. `lift_factor` is not a price: it is the COP watch's normaliser (`_watch_lift`, its only caller), taken at the pump's measured supply. The source sits downstream of the store, so it never raises that supply. A diagnostic that multiplied `compute_cop` by `lift_factor` would count the lift twice, because `compute_cop` with `flow_temp` already applies `flow_lift_factor` or `map_lift`. Part 3 pins the watch: a sample with the source delivering gives the same divisor as without it.
- Detector (parent D8): `_external_heat_config` enables `ExternalHeatDetector` only when `wood_furnace_on`, and D7 refuses the mode together with the wood furnace group. On a valid hybrid configuration the detector is already off, so D8's detector clause needs no code. Its pin is the refusal itself (section 3).
- Cooling: the optimizer has no cooling physics. While `pump_arbiter.cooling_mode` reports cooling, the plan is let go and the arbiter hands off.

## 2. Part 2, owner `optimizer.py`

**Shape.**
- `ForecastSeries` and `_Horizon` each gain two optional fields: the `SecondSource` and a per-step cost in money per kWh of heat. None means off.
- `_horizon_weather` puts the source into the `WeatherSeries` it builds. `_compute_baseline_power` sets it to None on entry, the one exclusion site (parent D3).
- In `objective`, the fuel term is the sum over steps of cost × source track × dt, read from the trajectory the objective already simulates. It sits in the same summand as `energy_cost`, under the same weight. `_cost_terms_batch` reads the batch dict's source key, uses the same addition order and agrees bit for bit row by row.
- `_terminal_cost` and `_terminal_cost_batch` cap a kWh's refill value at the source's cost when the source is available at the horizon's last step.
- `_replay_end_state` passes the step's source to `simulate_step` the same way it passes `external_heat_kw`.
- `OptimizationResult` gains the fuel cost (money, never inside `predicted_cost`) and the source's kW schedule. Both are None when the mode is off.

**Flow.** `SolveInputs` → `_horizon_weather` (source in) → `_solve_space` / `arm_through` → `objective` (fuel inside) → `_lowest_arm` → result. Every other simulation of the shipped plan reads the same weather (invariant vii).

**Alternative that lost.** Add the fuel after `_lowest_arm` (onto the published objective). The arms would then rank on electricity alone and publish electricity plus fuel, and the carry's control check fails by construction.

## 3. Part 3, owner: a new module for the mode's inputs (no Home Assistant imports); `coordinator.py`, `config_flow.py`, `switch.py` call it

This is the parent's part 3 unchanged: options, the D7 refusals, entity reads (cost entity when fresh, else the entered number; the availability entity, where unknown or stale reads as unavailable), the interval replay in `_replay_step`, the freeze rows in `learning_freeze.py`, the hot-water flag, the payload block, the sensor, `describe_setup`, `docs/configuration.md`, `strings.json`, `translations/en.json`. The module's coordinator method is registered in `tests/seam_map.json`. On top of that come the reporter's two requests (carries 9a8aed07 and the issue-4001 requirement):

- **Boiler on/off.** A switch entity, built on `_KeyedSwitch` and restored across restarts, created only when the mode is configured. Off is a definite "not available": the series is None, the solve is today's arithmetic, and no freeze row is raised. Availability is the AND of this switch and the availability entity (when one is mapped).
- **Manual control** (the boiler automation off). A second switch, created on the same condition. On suspends the mode: no series, no fuel, no diagnostics block. Every solve is then the mode-off solve bit for bit, with the configuration kept. Nothing models the boiler while the user runs it by hand, so the freeze rows treat that state like unknown availability: the house-response learners freeze (parent D8 list), and `Sample.CEILING` and `Sample.DELIVERED_RATIO` stay admitted.
- The integration commands no boiler (the parent's "a second decision vector" lost). If the reporter's document asks for the integration to write a boiler entity, that is new actuation outside this group, routed in section 6.
- Cooling: while `cooling_mode` reports cooling, the module resolves the source as unavailable, with its own reason code.

**Alternative that lost.** One three-state select (auto, on, off). `select.py` does not exist at the base, so a new platform and its golden entity lists would be needed. The two switches reuse `_KeyedSwitch`.

## 4. D12 matrix (`python3 tools/audit/enumerate.py d12-cells`); each row's behaviour is pinned by a test of the part named

| axis, level | behaviour | part, test |
|---|---|---|
| null: mode unconfigured, every cell | plans, payload, entity set byte-identical; goldens byte-identical | 2 and 3, `tests/golden.py` + `env_drift.py --all` |
| layout single_tank_valve, two_zone_mode off/on/auto | priced; zero capacity = off bit for bit | 2 |
| layout no_valve, valve_upper_direct_slab, two_tank_4way, slab_shunt | options refused with an error key each; a stored mode inert, reason published | 3, `tests/config_flow_steps.py` |
| wood tank entities present (wood furnace group) | refused with the mode; detector stays off | 3 (supersedes P4's pin, see Carry) |
| emitter floor / radiators | spread option drives W; both priced | 2 |
| buffer: tank_volume min/default/max; buffer temp entity present/absent | store share from the modelled tank; absent sensor uses the state estimate as today | 2 |
| combi_tank none / internal_coil / tank_in_tank / external_station; DHW entities present/absent | hot-water figure unchanged by the mode, or the moved figure named (n3); D5 flag owner/not owner | 2 (figure), 3 (flag) |
| mixing_valve_mode none/manual/smart_read/smart_write; valve_write_target flow/indoor | `valve_targets` lower the curve the source lifts to (n1): source kWh with and without the hold-candidate pass | 2 |
| compressor_modulation on_off / modulating / auto | the schedule's zero steps on source-cheaper hours reach the pump the same way as today's zero steps | 2 (plan), 3 (write) |
| climate winter_cold/winter_mild/shoulder/summer_warm/summer_cool | cooling: unavailable, reason `cooling`; others priced | 3 |
| control surface: heat pump switch entity present/absent; heat_curve_target_kind offset/persistent; ECL110 MQTT; pump_duty_mode control/observe/off; operation_mode each level | the mode changes only the schedule; a hybrid zero step writes what today's zero step writes on each surface; observe and off write nothing, as today | 3 |
| own entities: cost entity absent/fresh/stale; availability entity absent/on/off/unknown/stale | number used / entity used / number used; always / on / off / frozen-unavailable ×2 | 3 |
| switches: on/off × manual on/off | off: today's plan, no freeze; manual: mode-off plan bit for bit, learners frozen | 3 |
| supply temp entity present/absent | `_watch_lift` divisor unchanged by source delivery | 3 |
| external heat entity present | `external_heat_kw` unchanged by the mode; docs say not to map the boiler there | 3 |
| valve outlet / floor return / flow meter / heat energy / thermal power present | pump-loop meters unchanged; the outlet and return learners freeze while the source delivers (D8) | 3 |
| PV surplus, grid fee, capacity tariff, price_source entity/tibber | fuel term independent of `_energy_cost_fn`'s split | 2 |

## 5. Evidence, by file

- **Part 2.**
  - Failing test in `tests/features_plan.py`: pump off at a step whose price over COP is above the cost, on where it is below.
  - Measured claim in `dev/audit/harnesses/r11_outside_hybrid_source.py` (new arm): plan total ≤ pump-never and ≤ the request's rule.
  - Nulls: None reproduces every `tests/golden/` fixture; cost zero gives zero pump kWh; the reference with the mode on equals mode off bit for bit on both solve paths and `reference_day`; each invariant (vii) check from the parent note.
  - Arms: the control check above still passes, plus a new row with the mode on.
  - Under a COP map, the terminal cap uses `marginal_cop` (a map-on fixture whose cap moves when the map moves).
  - Mutation targets: the fuel term in each twin, the terminal cap, the replay's source argument, the clearing line in `_compute_baseline_power`.
  - Solver work (carries 39b32c0d and the moved R11-HOTFIX-SOLVE-COST bench): run `sweep_counts.py` and `cmp_counts.py` from the roster carry at the merge base and at the head, mode off. Zero differing scenarios is the null. Then a mode-on arm whose evals are reported beside the base.
- **Part 3.**
  - Failing test in `tests/features.py`: the manual switch on gives the mode-off plan sha.
  - Rows for every part-3 line of section 4. The freeze arm on a synthetic season, including unknown and stale apart from a definite off (r2).
  - The churn arm on a toggling availability trace (r1).
  - `tests/config_flow_steps.py` for each D7 refusal, the wood group included.
  - `tests/golden/config_flow.json` moves and is claimed in `tests/golden/claimed_drift.txt` for the version current at build time. Any other fixture that moves is a stop back to the designer.
  - Mutation targets: the availability AND, the manual bypass, the cooling guard, the freeze rows.

## 6. Hot files, serial position, routed decisions

- Part 2 → part 3, serial: two pull requests, one owner each.
- Hot files: `optimizer.py`, `coordinator.py`, `config_flow.py`, plus `switch.py`, which the roster's `files` lacks and part 3 adds.
- Structure ratchet: `module_excess_loc` and `class_excess_loc` count `optimizer.py` and `coordinator.py`. Pay by a move inside the part, or ask for the raise before pushing.
- decision: owner, open from the parent. The house-response learners idle while the source delivers (D8); manual control extends that to every manual hour. Parts 2 and 3 are unchanged either way.
- decision: owner. Section 3 reads "turn off the boiler automation" as suspending the mode, because the integration commands no boiler. If the reporter's document asks for boiler actuation, that is a new group.

## Carries

- R11-OUTSIDE-HYBRID-SOURCE-P4's pin of the hybrid D7 refusal together with the wood furnace group (its carry 1199c51d) moves to part 3 here, because part 3 lands the mode's options. P4 cites part 3's test rather than adding a second one. This note is the newer copy. Carry: R11-OUTSIDE-HYBRID-SOURCE-P4 (item p2-w6a)
- Parent notes n1 to n6, r1 to r4 and r6 to r7 bind the fixer of each part as written there; n6 (`away.py`'s recovery) is measured in part 3. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2 (items n1-n6, r1-r7)

Seat tokens: the harness reports none for this seat.
