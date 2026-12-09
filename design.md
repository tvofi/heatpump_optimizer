# Design: R11-OUTSIDE-THERMAL-PRICE (thermal energy price in the plan chart)

Outside request #4167 by rasenschachmatt. Base (fork and code read) fadeb8cda158cdfb2d7f33bbaadc5d8d0ffb0abc, which is `origin/main`; no predecessor handoff head exists for this seam. Predecessors read: R11-OUTSIDE-COP-SOURCE-P2 at its approved design 37fdcb7a13 ("Shape, P2"), R11-OUTSIDE-HYBRID-SOURCE part 1 merged as #4106, R11-OWNER-LANGUAGES not started. Roster read at handoff/audit-r11-roster 65f1a4a4f5. No finder harness: owner-routed outside request; the evidence is the issue's requirement, and the fixer builds the synthetic fixtures of step 6.

## Owning seam

The COP the plan prices each step at is the solver's: `optimizer.py` (`_settlement_schedule`'s site, `OptimizationResult`). The plan view rows are the `views` seam (`tests/seam_map.json`: `_build_plan_views`), typed in `payload.py`. The card only draws. This is a producer/consumer interface over three existing owners, each changing only its own concern; no concern is split. The card divides nothing.

## Shape

1. **Solver publishes the per-step COP it priced.** `OptimizationResult` gains two per-step float lists (space COP, hot-water COP), empty by default, filled at the result assembly beside `settlement_schedule=_settlement_schedule(...)` (custom_components/heatpump_optimizer/optimizer.py:4089), where the horizon `h` (humidity, outdoor) and the buffer trajectory are in hand.
   - Space, step i: `model.compute_cop(outdoor[i], humidity=humidity[i], flow_temp=buffer_temps[i] if throttled else None)` with `throttled` exactly as `_simulate_step_single` reads it (custom_components/heatpump_optimizer/thermal_model.py:3677-3685, and `_simulate_step_two_zone` :3787-3804). `buffer_temps[i]` is the start-of-step state the simulator stepped from (class N-step-grid).
   - Hot water, step i: `DhwPlanner._dhw_cop_profile(outdoor, dhw_temp_trajectory[:-1], humidity)` (custom_components/heatpump_optimizer/dhw_planner.py:1306), the function and inputs the planner's refine prices at (dhw_planner.py:1520); empty when the DHW channel is not modelled or `combi_dhw_fraction` is not None (a combi store's hot water is store heat the space plan charges; R11-SEAM-combi-split).
   - Cost: one `compute_cop` and one `compute_cop_dhw` per horizon step (`horizon_hours`/`dt_hours`) per published result, outside every iteration loop. The fixer runs `tests/stress.py` and quotes its ratio against `SCENARIO_CALLS_GROWTH`; over it, the remedy is the stress file's vouched work count, never a raise.
2. **Views publish the finished price.** `_build_plan_views` (coordinator.py:4794) adds one field, a heat price, to each space row and each DHW row: `result.prices[i] / cop[i]` from the unrounded price, rounded to 3 decimals; `None` where the price is `None`, the COP list is short or empty, or `cop[i]` is not finite or `<= 0` (class N-silent-zero: never the `raw_prices` 0.0 fill). `SpaceForecastStep` and `DhwForecastStep` (payload.py:727, :740) gain the key.
3. **Card draws two series** in `SERIES_DEFS` (card.js:2674): space heat price (sensor `space`) and hot-water heat price (sensor `dhw`), both `axis: "price"`, `panel: "price"`, so the unit is `priceUnit()` per kWh of heat. Legend chip, `series:` map and editor are the generic per-key machinery (`Legend`, `onChipClick`, editor save card.js:17114); no new mechanism.

```
Optimizer.optimize --(prices, space COP[], DHW COP[])--> OptimizationResult
coordinator._build_plan_views --(row.price, row heat price)--> plan sensors' forecast
card buildSeries --(SERIES_DEFS: heat price keys)--> price panel, shared price axis
```

Invariants: the plan's priced prices and COPs are not changed; the card computes no COP; a series with every value `None` draws nothing and shows no chip.

## Decisions, each with the alternative that lost

1. **Where.** COP lists on the result, finished price on the rows. Lost: (a) the coordinator recomputing COP from result fields: the result carries no per-step humidity, so it would be a second COP (class N-solve-recompute); (b) a COP field the card divides: the brief forbids the card pricing anything, and it rounds twice; (c) a separate attribute list aligned by index: the rows are already the per-step contract and a second list can drift from them.
2. **Two series.** Space heat and hot water run at different COPs in one step (`compute_cop` vs `compute_cop_dhw` at the tank temperature); one merged line would show the space figure for a hot-water decision. An install with no DHW channel gets one chip only, because its DHW rows carry no values.
3. **Values.** Idle step: valued (it is what heat would cost there, the comparison the request asks for; `None` would gap the line exactly where shifting load matters). `price_known` false: valued from the prior price and drawn with the price series' estimated treatment (card.js:7182). PV surplus: the import price over COP, because the objective prices the surplus-covered energy piecewise (optimizer.py:4497-4501) and a trivial-sun step must not read as repriced wholesale; lost: export price over COP. Zero or negative price: divided as is, sign kept (negative heat price is heat that earns). Cooling: every heat price `None` while `cooling_mode(...)` (coordinator.py:3453) is set for the cycle, so no heating price is drawn for a cooling plan. Part-load derate (`heat_per_cop_kw`, thermal_model.py:2565) is not folded in: it depends on planned power and is undefined on idle steps.
4. **Axis.** The shared price axis, same scale: heat price and electricity price are the same unit, and the comparison is the feature; lost: a third axis, which the panel's two-axis layout (CHART_PANELS, `["price","solar"]`) does not carry and which invites reading two scales as one. The axis domain includes a heat-price series only while visible. Style: step line, no area. Space: `#0b7d8c` / dark `#2bb3c4`, solid. Hot water: `#a8326e` / dark `#e0609a`, dash `2 2`. Both must pass `tests/card.mjs` 3:1 light/dark (around :10236) and the within-panel colour-blind distances (around :10474) against price and solar; a failing hex is replaced with one that passes, never a check loosened.
5. **Hidden by default** (both). Lost: visible by default, which changes every existing card's SVG.
6. **Words** (languages at fork; R11-OWNER-LANGUAGES precedes, so six). Wording follows R11-SEAM-product-text.

| | space label | hot-water label | tooltip note | unit suffix |
|---|---|---|---|---|
| en | Heat price, heating | Heat price, hot water | Electricity price ÷ planned COP | /kWh heat |
| sv | Värmepris, uppvärmning | Värmepris, varmvatten | Elpris ÷ planerad COP | /kWh värme |
| de | Wärmepreis, Heizung | Wärmepreis, Warmwasser | Strompreis ÷ geplanter COP | /kWh Wärme |
| fi | Lämmön hinta, lämmitys | Lämmön hinta, käyttövesi | Sähkön hinta ÷ suunniteltu COP | /kWh lämpöä |
| nb | Varmepris, oppvarming | Varmepris, varmtvann | Strømpris ÷ planlagt COP | /kWh varme |
| da | Varmepris, opvarmning | Varmepris, varmt vand | Elpris ÷ planlagt COP | /kWh varme |

## D12 matrix (sites by `python3 tools/audit/enumerate.py d12-cells`; one pinned test per reachable row)

| axis | row | behaviour |
|---|---|---|
| COP source | nameplate law; performance map (`cop_law.priced`); observed-COP sensor (P2: moves `cop_scale` only); learned scale on/off | heat price = price / the law's COP under that source; changing source moves the rows |
| price source | `PRICE_SOURCE_TIBBER`; `PRICE_SOURCE_ENTITY` user sensor, horizon shorter than plan; negative prices | prior-filled steps valued and drawn estimated; negatives keep sign |
| control surface | on/off switch; set-point or heat curve; frequency; power | unreached: the COP law and prices do not read the surface; one row (switch) pins it unchanged |
| buffer | valve-modelled store; small or absent | flow temp = planned tank temp at step start; else `None` |
| DHW | none; separate tank with diverter; combi store; wood coil | no DHW chip; DHW series; combi: DHW values `None`, space series carries the store; wood coil: unchanged values |
| secondary heat | none; wood; generic external; PV; hybrid | wood/external do not move the COP; PV per decision 3; hybrid comparison line unreached at fork (its cost lives in R11-OUTSIDE-HYBRID-SOURCE-P2) |
| cooling | no circuit; cooling mode | heat prices `None`, no line |
| zones, emitters | two-zone; emitter supply | same `compute_cop` call as the two-zone simulator; emitters reach via its flow input |
| optional entities | humidity absent | `humidity=None`, as the solve |

Null control: series hidden, the card SVG for a fixture plan is byte-identical to the fork's; the legend gains the new chips in off state (two with DHW, one without). With an empty COP list (a result built by a path that does not fill it), rows carry `None` and nothing draws. Plan-sensor attributes gain one key per row: a named change; any moved golden is claimed in tests/golden/claimed_drift.txt or tests/golden/card_claimed_drift.txt with direction "added key", never re-recorded.

## Evidence plan (fixer.md steps 2-4)

- Failing tests first: `tests/` script owning `_build_plan_views` rows: heat price equals `prices[i]/cop[i]` where the COP is captured by spying `compute_cop` inside one simulator pass over the published plan (proves the same COP, not a recomputation); valve and no-valve rows; DHW equals `_dhw_cop_profile` at the published trajectory; `None` paths (price `None`, empty list, cooling, combi). `tests/card.mjs`: two series defs, hidden by default, SVG equality when hidden, chip toggles, `series:` seeding, six-language key presence, palette checks.
- Perturbation: COP source map vs nameplate moves rows; dropping DHW removes the DHW values and chip; hiding restores the fork's SVG.
- Mutation targets: the throttled flow-temp conditional, the `<= 0`/finite guard, the `None` price guard, the cooling guard, the combi guard, the axis-domain visibility filter. Then the round's vacuous-probe overlay.
- Budgets: `tests/structure.py` (coordinator keys sit at zero headroom; the views change adds no coordinator attribute). Docs: docs/dashboard-card.md series table (around :1131) and legend section gain the keys; docs/img/card/card-plan-chart.png is re-rendered by R11-DOCS-SCREENSHOTS.

## Hot files, serial position, carries

Hot files: `optimizer.py`, `coordinator.py`, `payload.py`, `www/heatpump-optimizer-card.js`, tests/card.mjs, docs/dashboard-card.md. Serial: after R11-OUTSIDE-COP-SOURCE-P2 and R11-OWNER-LANGUAGES; before R11-DOCS-SCREENSHOTS. No p1/p2 split.

- The roster's hot files for this group omit `optimizer.py` and `payload.py`. Carry: R11-OUTSIDE-THERMAL-PRICE
- The hybrid source's own cost per kWh of heat is the natural comparison line on this panel; add it as a series on the same price axis when that cost exists. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2
- `_settlement_schedule`'s per-step `steady_cop` (optimizer.py:992) prices without the tank flow temperature behind a valve, unlike the simulator; observed, not measured, so not carried as a finding. Carry: dismissed: unmeasured observation, out of this group's seam
