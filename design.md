# Design: R11-OUTSIDE-THERMAL-PRICE (thermal energy price in the plan chart), revision 2

Outside request #4167 by rasenschachmatt. Answers `Design review: revise 73fb21e893f8dc867f7c06323e0fa028020f0db3 class-open` (design-verdict/r11-outside-thermal-price 7d9afb7c57); the three points are answered in "Revise points" and folded into the sections they change. Base (fork and code read) 11409a606b93b5972910688360c0a1b252dcc870, which is `origin/main`; `git diff --stat fadeb8cda1 11409a606b` over the cited files prints nothing, so revision 1's anchors hold. No predecessor handoff head on this seam. Roster read at handoff/audit-r11-roster b78dfc45a0: R11-OUTSIDE-COP-SOURCE-P2 in progress (pull request 4175; design 37fdcb7a13 read), R11-OUTSIDE-HYBRID-SOURCE merged as #4106, R11-OWNER-LANGUAGES in review at handoff/r11-owner-languages, R11-SEAM-plant-model merged as #3731 (38e231f9c3, in the base). No finder harness: owner-routed outside request; the evidence is the issue's requirement and the fixer builds the fixtures of the evidence plan. `card.js` below is custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js; other paths are under custom_components/heatpump_optimizer/ unless they start with tests/ or docs/.

## Revise points

1. **Hidden by default has a mechanism, named.** Each of the two new `SERIES_DEFS` entries carries a default-hidden flag (a new def field; no existing def carries it). Three sites read it:
   - `Legend.load` (card.js:9636): before the config loop, every flagged def seeds `hidden[key] = true`; inside the loop, `v === true` on a flagged def sets `hidden[key] = false`. `v === false` and the stored-toggle override below it are unchanged, so a chip click still wins over config.
   - Editor form data (card.js:17045): a flagged def reads `cfg.series[key] === true`; an unflagged def keeps the base expression.
   - Editor save (card.js:17114): a flagged def stores `true` when the toggle is on and nothing when off; an unflagged def keeps "only `false` is stored". The stored map is then exactly the choices that differ from each def's default.
   - Config validation (card.js:15856) already accepts a boolean per `SERIES_DEFS` key; no change.
   - docs/dashboard-card.md: the `series` option row (:1131, default "all `true`") names the two exceptions; the YAML block (:1106) lists both keys as `false`; the editor paragraph (:1085) reads "only choices that differ from the default are stored".
   - Lost: resolving the default at every read of the hidden map (buildSeries card.js:6716, `Legend.html` card.js:9697 and each further reader): more sites, and a reader added later that forgets the lookup draws the series. Lost: no flag, and the docs telling a user to write `false`: that is visible by default, decision 5's loser.
   - Named change: the hidden map now always carries the two new keys, so the JSON a chip click stores under `storageKey` gains them. It is written only on a click and read back per key, so no existing key's stored value or load result moves.
2. **Empty chips: a def-level opt-in drops them.** `Legend.html` (card.js:9696) drops a chip when `def.style === "band"` and the series has no data; the two new defs carry an opt-in flag that joins that condition. Every existing def renders as at the base, its dimmed `nodata` chip included. Lost: accepting dimmed chips, which costs no code but leaves one permanent dead chip on every install without a hot-water channel and two chips labelled heat price on a cooling plan, where the brief wants no heating price shown; the band rule is the existing precedent for a def-driven drop on that line. The editor still lists both toggles on every install: a config is written without a plan in hand. Revision 1's invariant is restated below, and the D12 rows and the null control now say "chip absent" only where this flag makes it so.
3. **R11-SEAM-plant-model is named, and already in the base.** Merged as #3731. It owns the zone-trajectory predicate: `OptimizationResult.zone_trajectories` (optimizer.py:2754) and its one call in `_build_plan_views` (coordinator.py:4824), which fills the rows' `upper`/`lower` keys. This group adds two per-step COP lists to the result and one heat-price key per row; it reads and writes neither that method nor those keys. Serial position: after it, satisfied by the fork. The ordering the verdict routed to the orchestrator is therefore moot; nothing is pending there.

## Owning seam

The COP the plan prices a step at is the solver's (optimizer.py, `OptimizationResult`). The plan rows are the `views` seam (`tests/seam_map.json`: `_build_plan_views`), typed in payload.py. The card draws. Three existing owners, each changing its own concern; none is split. The card divides nothing.

## Shape

1. **Solver publishes the per-step COP it priced.** `OptimizationResult` gains two per-step float lists (space, hot water), empty by default, filled at result assembly beside `settlement_schedule=_settlement_schedule(...)` (optimizer.py:4089), where humidity, outdoor and the buffer trajectory are in hand.
   - Space, step i: `model.compute_cop(outdoor[i], humidity=humidity[i], flow_temp=buffer_temps[i] if throttled else None)`, `throttled` as `_simulate_step_single` (thermal_model.py:3677-3685) and `_simulate_step_two_zone` (:3787-3805) read it; `buffer_temps[i]` is the start-of-step state.
   - Sub-steps (verdict item n-sub-cop): when `_substeps_and_loss` returns `n_sub > 1` (thermal_model.py:4004), the simulator prices each sub-step at the moving tank temperature, so behind a valve the published figure is the first sub-step's COP, not the step mean. Decision: publish start-of-step and state it. Lost: a per-step mean taken from the simulator, because the result assembly holds trajectories, not a simulator pass, and replaying one adds a `simulate_step` per horizon step against `SCENARIO_CALLS_GROWTH`; `n_sub == 1` on every sane configuration by that function's own comment. The fixer pins equality at `n_sub == 1`, measures the residual on a valved `n_sub > 1` fixture and writes it in the body; docs say "COP at the start of the step".
   - Hot water: `DhwPlanner._dhw_cop_profile(outdoor, dhw_temp_trajectory[:-1], humidity)` (dhw_planner.py:1306), the function the refine prices at (:1520); empty when no DHW channel is modelled or `combi_dhw_fraction` is not None.
   - Cost: one `compute_cop` and one `compute_cop_dhw` per horizon step per published result, outside every iteration loop. The fixer quotes `tests/stress.py`'s ratio against `SCENARIO_CALLS_GROWTH`; over it, the remedy is the stress file's vouched work count, never a raise.
2. **Views publish the finished price.** `_build_plan_views` (coordinator.py:4794) adds one heat-price key to each space row and each DHW row: unrounded `result.prices[i] / cop[i]`, rounded to 3 decimals; `None` where the price is `None`, the list is short or empty, `cop[i]` is not finite or `<= 0`, or the cycle is in cooling mode. `SpaceForecastStep` and `DhwForecastStep` (payload.py:727, :740) gain the key.
3. **Card draws two series** in `SERIES_DEFS` (card.js:2674), appended after `solar`: space heat price (sensor `space`) and hot-water heat price (sensor `dhw`), both `axis: "price"`, `panel: "price"`, each carrying the two flags of revise points 1 and 2. Chip click, `series:` map and editor toggle are the generic per-key machinery plus those two flags.

```
Optimizer.optimize --(prices, space COP[], DHW COP[])--> OptimizationResult
coordinator._build_plan_views --(row.price, row heat price)--> plan sensors' forecast
card buildSeries --(two flagged SERIES_DEFS)--> Legend.load seeds hidden --> price panel
```

Invariants: the plan's prices and COPs are unchanged; the card computes no COP; a flagged series whose every value is `None` has `hasData` false (card.js:6715), draws nothing and has no chip; an unflagged def's load, save, chip and SVG are byte-identical to the base.

## Decisions, each with the alternative that lost

1. **Where.** COP lists on the result, finished price on the rows. Lost: the coordinator recomputing COP (the result carries no per-step humidity: a second COP); a COP key the card divides (the card would price, and round twice); a separate attribute list (it can drift from the rows).
2. **Two series.** Space heat and hot water run at different COPs in one step; one line would show the space figure for a hot-water decision.
3. **Values.** Idle step: valued (what heat would cost there; `None` gaps the line where shifting load matters). `price_known` false: valued from the prior price, drawn with the price series' estimated treatment (card.js:7182). PV surplus: import price over COP, because the objective prices surplus-covered energy piecewise (optimizer.py:4497-4501); lost: export price over COP. Zero or negative price: divided as is, sign kept. Cooling: every heat price `None` while `cooling_mode` (coordinator.py:3453) holds. Part-load derate (`heat_per_cop_kw`, thermal_model.py:2565) is not folded in, being undefined on idle steps; the tooltip note and docs/dashboard-card.md say the figure excludes it (verdict item partload-wording).
4. **Axis.** The shared price axis, same scale and unit; lost: a third axis, which `CHART_PANELS` (`["price","solar"]`) does not carry. The domain already counts only visible series with data (card.js:8347, :8372); no code and no mutation target there (verdict item axis-mutant). Step line, no area. Space `#0b7d8c` / dark `#2bb3c4`, solid; hot water `#a8326e` / dark `#e0609a`, dash `2 2`. Both pass tests/card.mjs's 3:1 and within-panel colour-blind checks against price and solar, or the hex is replaced, never the check.
5. **Hidden by default** (both), by revise point 1. Lost: visible by default, which moves every existing card's SVG.
6. **Words** for each language `STRINGS` carries at the fixer's merge base: en, sv, de at this base (card.js:48, :988, :1873); fi, nb, da once R11-OWNER-LANGUAGES merges (verdict item languages-at-fork).

| | space label | hot-water label | tooltip note | unit suffix |
|---|---|---|---|---|
| en | Heat price, heating | Heat price, hot water | Electricity price ÷ planned COP at the start of the step, before part-load losses | /kWh heat |
| sv | Värmepris, uppvärmning | Värmepris, varmvatten | Elpris ÷ planerad COP vid stegets början, före dellastförluster | /kWh värme |
| de | Wärmepreis, Heizung | Wärmepreis, Warmwasser | Strompreis ÷ geplanter COP zu Beginn des Schritts, vor Teillastverlusten | /kWh Wärme |
| fi | Lämmön hinta, lämmitys | Lämmön hinta, käyttövesi | Sähkön hinta ÷ suunniteltu COP jakson alussa, ennen osakuormahäviöitä | /kWh lämpöä |
| nb | Varmepris, oppvarming | Varmepris, varmtvann | Strømpris ÷ planlagt COP ved stegets start, før dellasttap | /kWh varme |
| da | Varmepris, opvarmning | Varmepris, varmt vand | Elpris ÷ planlagt COP ved trinnets start, før dellasttab | /kWh varme |

## D12 matrix (sites by `python3 tools/audit/enumerate.py d12-cells`; one pinned test per reachable row)

| axis | row | behaviour |
|---|---|---|
| COP source | nameplate law; performance map (`cop_law.priced`); observed-COP sensor (P2 moves `cop_scale`); learned scale on, off | heat price = price / that source's COP; changing the source moves the rows |
| price source | `PRICE_SOURCE_TIBBER`; `PRICE_SOURCE_ENTITY` user sensor with a horizon shorter than the plan; negative prices | prior-filled steps valued and drawn estimated; negatives keep their sign |
| control surface | on/off switch; set-point or heat curve; frequency; power | unreached: neither the COP law nor the price reads the surface; the switch row pins values unchanged |
| buffer | valve-modelled store; small or absent | flow temperature = planned tank temperature at step start (`n_sub > 1`: residual stated); else `None` |
| DHW | none; separate tank with diverter; combi store; wood coil | none: DHW values `None`, DHW chip absent, space chip present; tank: both chips; combi: DHW values `None`, chip absent, the space series carries the store; wood coil: values unchanged |
| secondary heat | none; wood; generic external; PV; hybrid | wood and external do not move the COP; PV by decision 3; hybrid comparison line unreached (its cost per kWh of heat does not exist before R11-OUTSIDE-HYBRID-SOURCE-P2) |
| cooling | no circuit; cooling mode | cooling: every heat price `None`, both chips absent, no line |
| zones, emitters | two-zone; emitter supply | the two-zone simulator's own `compute_cop` call; emitters reach it through its flow input |
| optional entities | humidity absent | `humidity=None`, as the solve |
| card config | `series` absent; new key `true`; new key `false`; existing key `false`; stored chip toggle | hidden; visible; hidden; existing key's load and editor save byte-identical to the base; the stored toggle wins |

Null control: with both series hidden (the default), the card SVG for a fixture plan is byte-identical to the fork's. Legend delta, stated: one off-state chip per new key that has data (two on a separate-tank install, one with no DHW channel or a combi store, none in cooling or with an empty COP list); every existing chip, dimmed ones included, unchanged. Editor: two new toggles, off. An install that never opens the card sees one new key per forecast row; a moved golden is claimed in tests/golden/claimed_drift.txt or tests/golden/card_claimed_drift.txt with direction "added key", never re-recorded.

## Evidence plan (fixer.md steps 2-4)

- Failing tests first, solver and views (the `tests/` script owning `_build_plan_views` rows): heat price equals `prices[i]/cop[i]` with the COP captured by spying `compute_cop` in one simulator pass over the published plan, on valve, no-valve and valved `n_sub > 1` fixtures (the last reports its residual); DHW equals `_dhw_cop_profile` at the published trajectory; each `None` path (price `None`, empty list, cooling, combi).
- Failing tests first, tests/card.mjs: the two defs; a config with no `series` loads both hidden; `series: {key: true}` loads visible and survives an editor round trip as `true`; an editor toggle left off stores nothing; the existing editor check "only non-default series choices are stored" (:6097) and the legend label check (:542) still pass unedited on a plan without the new data; chip absent with all-`None` values, present and off with data; SVG equality when hidden; palette checks; key presence per language.
- Perturbation: map versus nameplate moves the rows; dropping DHW removes the DHW values and chip; hiding restores the fork's SVG.
- Mutation targets: the throttled flow-temperature conditional; the finite and `<= 0` guard; the `None`-price guard; the cooling guard; the combi guard; in `Legend.load` the flagged seed and the `true` branch; the flagged branch of editor form data and of editor save; the opt-in term of the chip drop. Then the round's vacuous-probe overlay.
- Budgets: `tests/structure.py`; the views change adds no coordinator attribute, and card growth is paid in the card. Docs: docs/dashboard-card.md series row, YAML block, editor paragraph and legend section; docs/img/card/card-plan-chart.png is re-rendered by R11-DOCS-SCREENSHOTS.

## Hot files, serial position, carries

Hot files: optimizer.py, coordinator.py, payload.py, `card.js`, tests/card.mjs, docs/dashboard-card.md. Serial: after R11-SEAM-plant-model (merged), R11-OUTSIDE-COP-SOURCE-P2 and R11-OWNER-LANGUAGES; before R11-DOCS-SCREENSHOTS. No p1/p2 split.

- The roster's hot files for this group omit optimizer.py and payload.py. Carry: R11-OUTSIDE-THERMAL-PRICE
- Verdict items n-sub-cop, partload-wording, axis-mutant and languages-at-fork are decided above at the places named. Carry: R11-OUTSIDE-THERMAL-PRICE
- The hybrid source's own cost per kWh of heat is the comparison line for this panel; add it as a series on the same price axis once that cost exists. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2
- `_settlement_schedule`'s per-step `steady_cop` (optimizer.py:992) prices without the tank flow temperature behind a valve, unlike the simulator; observed, not measured. Carry: dismissed: unmeasured observation, out of this group's seam
