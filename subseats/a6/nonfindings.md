# D7 M7 (clone and size family, Python only): non-findings

Baseline 20d2f3a9e5. Every listing comes from `PYTHONPATH=tests/hastub python3 harnesses/enumerate_clones.py .`
(the full listing is in `enum_baseline.txt`). For duplication groups, the shared statement windows come from
`harnesses/dup_windows.py .` (`dup_windows_baseline.txt`). Both read the metric modules' own code, with every
counter on: `counters.gapped_clones` on the flattened tree for `duplication_copies` (copies = members minus
groups, so 16 members in 7 groups gives 9), `shapes.classes` for `shape_copies`, `literal_clones.specs` for
`literal_clone_copies`, and `footprint.coord_footprint` for `coord_footprint`.
Weights: duplication_copies 8.93 (P2+P3); literal_clone_copies and coord_footprint 1.0 (floor); shape_copies 0
(gate-only). A move that touches only shape_copies therefore always scores 0.0000, whatever it is worth.

## duplication_copies: the groups with no sound move (2 of 7)

| group (baseline file:line) | the shared windows | why no sound move |
|---|---|---|
| optimizer.py:5740 `_optimize_space_only` / :5954 `_optimize_with_dhw` | 31 windows, nearly all anchored on the horizon unpack `initial_state, prices, dt, n_steps = (h.initial_state, ...)` (:5746 / :5964), which runs to about 25 nodes, so it reaches 30 paired with any statement; the rest pair `WeatherSeries.from_horizon(h)`, `p_min`/`p_max`, `_anticipatory_weights(...)`, `_compute_baseline_power(...)`, and the settlement `savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())` (:5873 / :6121) | The copies are a shared preamble of calls to owners that already exist, plus a local unpack the code documents as deliberate (:5743-5745). Only the settlement line is a rule written twice, and extracting it leaves the unpack windows, so the group stays. Removing the group means merging the two solve paths, which is an L/XL design move (designer seat), not a prototype. Reads 0 for any local edit. |
| thermal_model.py:4204 `simulate_trajectory` / :4585 `simulate_trajectory_with_dhw` | 8 windows: `n_steps = len(...)`, `weather_or_calm(...)`, `_seeded_tracks(...)`, `source_steps(...)`, `state = initial_state`, `return (...)` (:4249-4282 / :4629-4717) | Each statement already calls one owner (`weather_or_calm` thermal_model.py:2082, `_seeded_tracks` :2480, `source_steps` valve_store.py:332). What is duplicated is the order of the calls, not a rule. Bundling them into a "trajectory preamble" helper would only move the score: the tuple targets make the call statements big, which is the window's blind spot. |

## shape_copies (29, 10 classes): every class, weight 0

No shape-only move can read dS > 0, so none of these is an M7 opportunity. Each line gives the class and whether a sound move exists:

- sensor.py:516/536/618/630/1365/2966 `__init__` x6 (`super().__init__(coordinator, entry, key, translation)` plus `_attr_native_unit_of_measurement = coordinator.currency`): Home Assistant entity boilerplate. A currency-sensor base class would remove it at 0.0000.
- sensor.py:2314/2449/2572/2615/2662 `extra_state_attributes` x5 (`return dict(self._data().get(KEY, {}) or {})`): HA attribute boilerplate, one key per entity. Weight 0.
- sensor.py:2009/2267/2306/2331 `native_value` x4, sensor.py:917/930 x2, sensor.py:467/481 x2: HA property boilerplate, one payload key each. Weight 0.
- binary_sensor.py:67 / button.py:79 base `__init__`; datetime.py:32 / switch.py:78 `__init__`; sensor.py:645/2475 `__init__`: HA platform-entity constructors. These must stay per platform (each subclasses a different HA entity class). Weight 0.
- battery.py:64 `StorageComponent.soc` / :110 `VirtualBattery.soc`: the same state-of-charge rule written twice. A sound move exists (one owner of the rule), but it reads 0.0000 because the class is weight 0. Recorded as a review note, not a finding.
- optimizer.py:6393 `_deferred_energy_cost._capped` / :6615 `_stored_thermal_energy._t`: one nested cap helper written twice. A sound move exists (a module function); weight 0, 0.0000.

## literal_clone_copies (107, 38 classes): the classes not moved, and why

Prototyped and moved: the services.py validators (14 inline `vol.All(vol.Coerce(float), vol.Range(..))` and 4 hour validators; finding P6) and wood_fuel.py:313/317/337 (finding P7). All the others:

- config_flow.py:1702/1703/1711/1849/1850/1860/1910 x7, `selector.TextSelector(selector.TextSelectorConfig(type=TEXT))`: a sound move exists (the module's own factory idiom, `_number`/`_select`/`_multiline_text`). It was not prototyped to green. Generalising `_multiline_text` (config_flow.py:1046) into `_text(multiline=False)` breaks its two uncalled uses (config_flow.py:2697 `staticmethod(_multiline_text)`, :4065 `multiline_text=_multiline_text`). A new `_text()` costs +5 lines in a module over 2000 lines (config_flow.py, 2066), which breaches `module_excess_loc` at zero headroom. Value: +0.097. Left as a candidate for whoever pays the lines.
- config_flow.py:1684-1695 x3 classes and :1644/1715/1741/1800 x2 classes: the same quantity's `_number(...)` selector on its weekday, weekend and holiday rows (or on the wizard and options rows). A per-quantity selector constant is possible, but it adds lines in the same over-limit module. Not prototyped. Same reason as above.
- services.py:239/639 `_float_range(0, 30)`: absorbed by P6, which spells both through `_float_range`. The two settings stay separate validators (manual valve setpoint and ECL110 displacement are different settings).
- thermal_model.py:379/640/687/776/779/782 x6, `field(default=None, init=False, repr=False, compare=False)` cache fields: a dataclass declaration idiom. A factory would hide each field's contract from someone reading the dataclass. No rule is duplicated.
- accuracy.py:360 x2 / sysid.py:2323-2325 x3, `np.asarray(x, dtype=float)`: a numpy conversion idiom, not a rule.
- coordinator.py:1676/1679/1681/1686 x4, `np.array([], dtype=float)`: NamedTuple field defaults; an idiom.
- name_match.py:156-160 x4, :166-168 x3 (`Role(...)` rows); const.py:255-257 x3 (unit rows); store.py:436/437 and :500/501 (`Domain(...)` rows); config_flow.py:1126/1127 (`_select(...)` rows): rows of a lookup table. Each row is a distinct key, and the table is the one owner. Equal values are data, not a rule written twice.
- defrost.py:92/193/610 and :96/192/611, `range(len(TEMP_EDGES) - 1)` and the humidity twin: the bucket count spelled at the centres' definition, `_grid` and the bucket listing. Renaming it to `range(len(TEMP_CENTERS))` moves the metric (5 nodes, under MIN_NODES 6) without moving a rule. That is the instrument's size floor, not a dedupe.
- sysid.py:2360/2485/2740 x3, :917/2499, :2292/2682, :2321/2685, :919/2530, :924/2590, `SysIdResult(completed=False, reason=...)`: the same refusal reached on several fit paths. A `_refused(reason)` wrapper would still spell each reason literal at each site, which drops the count without the copies going.
- __init__.py:194 / store.py:1037 (`dt_util.as_utc(dt_util.now()) - dt_util.as_utc(stamped_at)`); coordinator.py:8046 / dhw_learning.py:769 (`dt_util.now().date().isoformat()`): clock idioms in different seams, 2 copies each. Not prototyped (+0.013 each). They are a candidate for a clock owner, which is ARCH2-s4's territory: the UTC clock already has one.
- coordinator.py:3786/9321 (solar aperture default dict), debugger.py:517/549, narrative.py:206/237, dhw_schedule.py:126/155 (`[0, 1, 2, 3, 4]` weekday list): pairs in one module each, worth +0.013. Not prototyped (budget).

## coord_footprint (2518): top contributors

`enum_baseline.txt` lists the top 40: class 1940 plus 160 charged functions at 578. The leaders are `_update_current_state` 80, `_async_learn_house_heat_loss` 38, `_accumulate_energy` 37, `async_simulate` 33 and `_weather_series` 33. Each costs 1.0 x log2 per statement, about +0.00057 per statement. No sound move was found inside these whose payoff beats the clone moves: they are logic statements, not copies. Lowering the footprint means moving logic out of the coordinator (a seam move under `seam_cut_total`/`coordinator_private_reach`), which is the decomposition stage's work, not M7's. All 7 prototypes keep the footprint flat (2518 -> 2518, measured). P1 first read 2518 -> 2519, because `_ctx_of(coord)._config` inside a call is not plumbing; splitting it into `ctx = _ctx_of(coord)` restored 2518.

## Instrument cells

- `duplication_copies` through vector.py: 16 members, 7 groups, 9 copies, which matches the arch vector. `tests/structure.py` adjacent-window census: 6 members, 3 copies, which matches its budget of 3.
- No hole was found in the clone counters during this sweep. The size floors (DUP_MIN_NODES 30, literal MIN_NODES 6, shape MIN_NODES 12) are documented thresholds, not holes. Every prototype was checked to remove the rule's spelling, not just to shrink it under a floor; the one move that would only shrink (defrost) is recorded above as void.
