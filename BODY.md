Closes #4167, the outside request by rasenschachmatt: the card's plan chart shows, beside the electricity price, the price of a kWh of heat per plan step. Built to the approved design (design/r11-outside-thermal-price 12d6d22ad66ac3ef7d8f11e3294eb8a5ab2f0aaf).

- The solver publishes the COP it priced each step at: `OptimizationResult.space_cop` (filled in `_build_result` by `heat_price.space_cops`, the simulator's own law at the step's start, the planned tank as flow behind a throttling valve) and `dhw_cop` (`heat_price.dhw_cops`, `DhwPlanner._dhw_cop_profile` at the published tank trajectory; empty on a combi store or with no hot-water channel). One `compute_cop` / `compute_cop_dhw` per step per published result, outside every iteration loop.
- `_build_plan_views` adds `heat_price` to every space and hot-water forecast row: `heat_price.heat_prices` divides the unrounded `result.prices[i]` by that COP, rounded to 3 decimals; `None` on a missing price, a non-finite or non-positive COP, a short list, and on every row while the pump's mode reads cooling. The cooling flag is read by the caller, `_build_data_dict`, through `pump_arbiter.cooling_mode`, so the views read no arbiter state.
- The card draws two `SERIES_DEFS` entries, `heat_space` and `heat_dhw`, on the price axis. A def-level `hiddenByDefault` seeds `Legend.load` (a config `true` shows one), the editor form (`true` only when configured so) and the editor save (a choice is stored only where it differs from the def's default); `chipNeedsData` joins the band rule that drops a chip with no data. The chip title carries the unit (`SEK/kWh heat`) and the note that the figure is at the step's start and before part-load losses. Words in en, sv and de, the languages `STRINGS` carries at this base.
- Paid in code it touches: `_build_plan_views`' three per-index lookups fold into one `at` helper; `_build_result`'s five present-or-empty float lists into `_float_list`.

Departure from the design, raised here: the design's step 2 had `_build_plan_views` decide cooling itself; `tests/plan_view.py` drives it on a fake coordinator with no `arbiter_inputs`, so the flag is a parameter its one caller passes. Behaviour as designed.

## Head

a9d133831a814ab7ec4b17e5bd06a0a635b295b5, which merges origin/main d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4 (the merge base; origin/main read at `date -u` 2026-12-09T12:13Z) into the branch cut from 11409a606b93b5972910688360c0a1b252dcc870; the merge resolved one conflict, both sides appending a block to `tests/features_plan.py`. Every figure below is re-taken at this head unless it names another.

## Mutation proof

Probe, the fix's own revert (`--list` draws it as `LINE_REVERT`): `mutant_run.py --probe --diff d6da72aa8c...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:58 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'` prints

    PROOF custom_components/heatpump_optimizer/optimizer.py:58 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit

Diff pass, every added Python line (`mutant_run.py --diff d6da72aa8c...HEAD --report-only`, at the merge cc52f6c87c), killing check: the heat-price block of `tests/features_plan.py` run under the script's own header (the same checks the full script runs, at 36 s per mutant against 150 s): 46 mutants, 44 KILLED. The two survivors, and one the pass before the merge found, each killed by spec (`mutant_run.py --spec`, NULL survived first):

- `heat_price.py` `cop <= 0` -> `cop <= 1` (CONST_SWAP), the pre-merge pass's survivor at a3f1cc95ff: no test COP lay in (0, 1]; the check "heat price: price over COP to 3 decimals ..." now divides by 0.5. KILLED `cop_le_one`, same block; killed again in the pass above.
- `payload.py` `SpaceForecastStep.heat_price` and `DhwForecastStep.heat_price` (STMT_DEL): type-only fields, so no runtime check reads them; `tests/typing_ruler.py` does (the coordinator writes a key the TypedDict no longer has). KILLED `space_row_type`, `dhw_row_type` by `env PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`.

The two views-fold lines the diff restores to their base text (`"price_known": price_known_at(i),`, coordinator.py:4872 and :4888), probed with the full script at the merge head in the same call as the probe above:

    PROOF custom_components/heatpump_optimizer/coordinator.py:4872 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/coordinator.py:4888 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit

Card, by hand (`mutant_run.py --spec`, 9 mutants, killing check `node tests/card.mjs`; NULL survived): legend seed of a hidden-by-default def, the config `true` branch, the `chipNeedsData` term, the editor form's flagged branch, the editor save's flagged branch, the area-fill guard, the `unitKey` unit, the chip note, the hot-water dash: all 9 KILLED.

Failing first: the new block against origin/main's production tree is red (`ImportError: cannot import name 'heat_price'`); the new card checks against origin/main's card are red (6 FAIL, then `unknown series 'heat_space' in 'series'`).

## Null control

- Card, both series hidden (the default): `collect(card.shadowRoot)` of a plan whose rows carry `heat_price` equals, byte for byte, that of the same plan with the key stripped, the base's payload (check "heat price null control" in `tests/card.mjs`). The expanded legend gains exactly two chips, `heat_space` and `heat_dhw`, both off; every existing chip, dimmed ones included, is unchanged (check "the legend gains exactly the two off chips").
- `tests/card_drift.mjs` against origin/main: 50 states move, all claimed in `tests/golden/card_claimed_drift.txt` with direction. Every state's `<style>` gains the two series' colour tokens; with those two tokens dropped (a scratch edit of the `CARD_TOKENS` loop, reverted), 20 states still move and every one of those moves is the two off chips (19 expanded states) or the two editor toggles (`editor_schema`), nothing else.
- Solver fixtures: `GOLDEN_MODE=drift python3 tests/golden.py` prints `NO STALE FIXTURE: 56 committed fixture(s) still match`; nothing claimed in `tests/golden/claimed_drift.txt`.
- An install that never opens the card sees one new key, `heat_price`, per forecast row of the two plan sensors.

## Figures

- Sub-step residual (design item n-sub-cop): `PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `heat price sub-steps: n_sub=13, max |first - mean| COP=0.1542` on a 20 L store behind a valve with flow-priced COP; the published figure is the first sub-step's, and the docs say "at the start of the step". At `n_sub == 1` the published COP equals the simulator's (check "each published space COP is the first COP the simulator prices that step at").
- Structure: `PYTHONPATH=tests/hastub python3 tests/structure.py` passes; recorded below origin/main's budgets: `class_excess_loc` 16930 -> 16913, `max_class_loc` 7589 -> 7586, `module_excess_loc` 21481 -> 21472; no row rose.
- Architecture score: `python3 tools/audit/archscore/score.py --diff d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4` prints `Architecture score: dS +0.0012 IMPROVES` (`coord_footprint` 2469 -> 2467). A first cut read `private_cross_module 7 -> 8` (`heat_price -> thermal_model._step_humidity`); the optimizer now resolves the step's humidity with its own import and passes it in.
- Local runs at the merge head: `tests/features_plan.py` 180 checks, `tests/card.mjs`, `tests/card_drift.mjs` (50 moved, 50 claimed), `tests/guard_pins.py` 568, `tests/typing_ruler.py`, `tests/doc_claims.py` 461, `tests/golden.py` (drift, 56 checked against origin/main), `tests/structure.py`, all green. Before the merge, at a3f1cc95ff: `tests/features.py` 6462, `tests/validate.py`, `tests/edge.py` green; `tests/entities.py` red at that point only on the closure classification of `heat_price.py`, since recorded (## Friction).

## D12 combination matrix

The design's matrix, each reachable row pinned by a named check (`P` = `tests/features_plan.py`, `C` = `tests/card.mjs`).

| axis | row | pinned by |
|---|---|---|
| COP source | nameplate law, performance map, learned scale 0.8 | P "each published space COP is the first COP the simulator prices that step at, under every COP source, ..."; perturbation P "the COP source moves the published COP" |
| COP source | observed-COP sensor | reaches the law through `cop_scale`, the learned-scale row; the sensor itself is R11-OUTSIDE-COP-SOURCE-P2's, not in this base |
| price source | Tibber / entity with a horizon shorter than the plan | P "a step priced from the learned prior carries a heat price, marked by its row's price_known"; drawn with the price panel's estimated wash, unchanged |
| price source | negative prices | P "a negative price gives a negative heat price"; P "heat price: price over COP to 3 decimals, sign kept" |
| control surface | on/off, set-point or curve, frequency, power | unreached: neither the COP law nor the price reads the surface |
| buffer | valve-modelled store; with sub-steps; small or absent | P valve and no-valve rows of the first check; P "with sub-steps the published COP is the first sub-step's"; P "a throttled plan without a tank trajectory publishes no space COP"; P "a tank trajectory exactly one entry per step is enough" |
| DHW | none | P "no hot-water channel publishes no hot-water COP"; P "without a hot-water channel the hot-water rows' heat price is None"; C "no hot-water price drops the hot-water chip and keeps the space chip" |
| DHW | separate tank | P "the published hot-water COP is the planner's own profile at the published tank trajectory"; P "each space and hot-water forecast row carries price over that channel's planned COP" |
| DHW | combi store | P "... a combi store publishes none either" (a real combi solve: `combi_dhw_fraction` set, `dhw_cop == []`, `space_cop` full) |
| DHW | wood coil | unreached: the coil moves the tank's heat, not the COP law's inputs beyond the published trajectory |
| secondary heat | wood, generic external | unreached: free heat never touches the COP (`_simulate_step_single`) |
| secondary heat | PV | P "a step PV surplus covers carries the import price over its COP, not the export price" (24 surplus steps) |
| secondary heat | hybrid second source | unreached: its cost per kWh of heat does not exist before R11-OUTSIDE-HYBRID-SOURCE-P2 (Forward-carry) |
| cooling | cooling mode | P "while the pump's mode reads cooling, no published row carries a heat price; heating mode does"; P "while the pump reads cooling every heat price is None"; C "with no heat price on any row (cooling) neither chip nor line is drawn" |
| zones, emitters | two zones | P first check's "two zones" row |
| optional entities | humidity forecast present / absent | P first check's "humidity forecast" row and every other row (`humidity=None`) |
| card config | `series` absent; `heat_space: true`; `false`; an existing key `false`; a stored chip toggle | C "with no series config both series load hidden"; C "series.heat_space true draws the space line alone"; C "series false keeps it hidden; an existing key's false still hides that key"; C "a chip click is stored and wins over the config on reload"; C "heat price editor: toggles start off, on stores true and survives a round trip, off stores nothing"; the base's C "only non-default series choices are stored" passes unedited |

## Unpinned sites

The sites the mutation lane draws on lines this diff adds, none yet pinned in the ledger. Every line they sit on had each operator `mutant_run.py` draws there killed in the diff pass under ## Mutation proof; the lane's own operators (BOOLOP, CONST) are measured by mutation-autofix, which pins the kills after the push (`ci-autofix.md`) and names any survivor red.

- `custom_components/heatpump_optimizer/coordinator.py:4863 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4863 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:25 CONST`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:45 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:46 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:46 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:70 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:70 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:72 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:87 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:88 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:89 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:89 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:93 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/optimizer.py:914 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/optimizer.py:914 RETURN_DEL`: pinned by mutation-autofix

## Red checks

- `tests / mutation` (predicted): the 16 sites above are added unpinned, so the lane refuses until mutation-autofix pins them. Cheaper detector: none owed, prepr's step 6d already names each site before the push, and the pinning is the autofix lane's by `ci-autofix.md`.

## Forward-carry

- docs/img/card/card-plan-chart.png shows neither series (both start hidden); a re-render with one turned on shows the feature; lands in the group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-DOCS-SCREENSHOTS-CARD
- The four new `STRINGS` keys (`series.heat_space`, `series.heat_dhw`, `series.heat_note`, `series.heat_unit`) need fi, nb and da; the design's table gives the words; lands in the group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OWNER-LANGUAGES
- The hybrid source's own cost per kWh of heat is the comparison line for this panel: a third series on the same price axis once that cost exists; lands in the group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2
- `_settlement_schedule`'s per-step `steady_cop` prices without the tank flow behind a valve, unlike the simulator; observed, not measured. Carry: dismissed: unmeasured observation, outside this group's seam

## Friction

- closure-classification: cost: the new `heat_price.py` is read by 34 scripts through `coordinator.py` and `optimizer.py`; prepr's step 6d refuses UNDER-SCOPED and calls 31 recordings "the orchestrator's to record on Linux" (CI's last took 7409 s), while the brief leaves closures to closures-autofix. This seat is Linux, so it recorded each with `tests/derive_closures.sh --single` before the handoff; `entities.py` exits 1 while its own closure checks read the unrecorded state, so it was recorded `--record-only` and merged `--partial --allow-failures` after a full run; `harness_headers.py` exited 1 on the record below and was re-recorded once that record was regenerated. Carry: dismissed: repaired in this diff
- harness-output-side-effect: cost: `tests/harness_headers.py` executes `dev/audit/rounds/round4/D6/claims.py`, whose committed output moves with `docs/dashboard-card.md`'s series keys (C85); the regenerated record is in this diff. Carry: dismissed: repaired in this diff
- features-block-scope: cost: `tools/audit/seat/features_block.py` runs blocks of `tests/features.py` only (`_binders` keys on its `R = Results("Feature modules")`), so the diff pass used a scratch runner over `tests/features_plan.py`'s header and block. Carry: dismissed: one-off, the full script is the resolvable killing check

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
