Closes #4167, the outside request by rasenschachmatt: the card's plan chart shows, beside the electricity price, the price of a kWh of heat per plan step. Built to the approved design (design/r11-outside-thermal-price 12d6d22ad66ac3ef7d8f11e3294eb8a5ab2f0aaf).

- The solver publishes the COP it priced each step at: `OptimizationResult.space_cop` (filled in `_build_result` by `heat_price.space_cops`, the simulator's own law at the step's start, the planned tank as flow behind a throttling valve) and `dhw_cop` (`heat_price.dhw_cops`, `DhwPlanner._dhw_cop_profile` at the published tank trajectory; empty on a combi store or with no hot-water channel). One `compute_cop` / `compute_cop_dhw` per step per published result, outside every iteration loop.
- `_build_plan_views` adds `heat_price` to every space and hot-water forecast row: `heat_price.heat_prices` divides the unrounded `result.prices[i]` by that COP, rounded to 3 decimals; `None` on a missing price, a non-finite or non-positive COP, a short list, and on every row while the pump's mode reads cooling. The cooling flag is read by the caller, `_build_data_dict`, through `pump_arbiter.cooling_mode`, so the views read no arbiter state.
- The card draws two `SERIES_DEFS` entries, `heat_space` and `heat_dhw`, on the price axis. A def-level `hiddenByDefault` seeds `Legend.load` (a config `true` shows one), the editor form (`true` only when configured so) and the editor save (a choice is stored only where it differs from the def's default); `chipNeedsData` joins the band rule that drops a chip with no data. The chip title carries the unit (`SEK/kWh heat`) and the note that the figure is at the step's start and before part-load losses. Words in en, sv and de, the languages `STRINGS` carries at this base.
- Paid in code it touches: `_build_plan_views`' three per-index lookups fold into one `at` helper; `_build_result`'s five present-or-empty float lists into `_float_list`.

Departure from the design, raised here: the design's step 2 had `_build_plan_views` decide cooling itself; `tests/plan_view.py` drives it on a fake coordinator with no `arbiter_inputs`, so the flag is a parameter its one caller passes. Behaviour as designed.

## Head

`581f190a72c736fe6b41a63fe28480912323609b` is this repair's head: PR head `00402c88114db946375f1022f359b6ee18fcfa2c` (the "ci: merge main" over `bc93b1fb`) plus the repair of verdict 56ec2387 (`blocked 00402c88 class-open: axis d12 unenumerated`), which moves `tests/features_plan.py` and its record in `tests/closures.json` only; no production line moves. Merge base and origin/main are both `53a7d0b2c4377239a35341e4a17fb4f36a944d29` (read at `date -u` 2026-12-09T20:06Z); `git merge-tree --write-tree origin/main HEAD` exits 0, no conflict. Figures under ## Mutation proof's "Verdict 56ec2387 repair", ## Figures' "D12 matrix" and the ## D12 combination matrix rows marked (#4201) are taken at this head; every other figure is the earlier seats' at bc93b1fb / 47b15796 / a9d13383, whose code is unchanged here.

## Mutation proof

Verdict 56ec2387 repair, at this head: `mutant_run.py --spec <5 mutants> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'` (copy-tree, per-mutant timeout 567 s) prints

    SURVIVED NULL
    KILLED humidity_none
    KILLED price_rounded_view
    KILLED space_humidity_ignored
    KILLED space_flow_ignored
    KILLED dhw_humidity_ignored

- `humidity_none` is the reviewer's mutant (optimizer.py `_build_result`: the `space_cops` humidity list -> `[None] * h.n_steps`), which survived at 00402c88. Run alone on a mutated copy, the checks it reddens: 2 of 193 FAIL, "each published space COP is the first COP the simulator prices that step at, under every COP source, ..." at the row "humidity forecast, learned defrost derate" (published 2.0125 against the simulator's 1.5659 at step 0) and "a humidity forecast moves the published space COP only through a learned defrost derate ...".
- `price_rounded_view` is the reviewer's survivor (coordinator.py `_build_plan_views`: `heat_prices(result.prices, ...)` -> `heat_prices(prices, ...)`), now killed by a check here instead of carried (own seam, no self-carry): the views of a plan whose prices sit 0.0049 off a cent divide the unrounded price on every step, and the rounded price would move the 3-decimal quotient on at least one. Run alone: 1 of 193 FAIL, "a row's heat price divides the plan's unrounded price, not the row's rounded one" (`(0.62, 0.6249, 0.308)`: row price, plan price, heat price).
- `space_humidity_ignored` (heat_price.py `space_cops` passes `humidity=None`), `space_flow_ignored` (`flow_temp=None`), `dhw_humidity_ignored` (`dhw_cops` passes no humidity to `_dhw_cop_profile`): the matrix rows' own perturbations, each killed.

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

Added unpinned sites (the 16 `tests / mutation` named in CI run 48329905255, job 148397057886), each mutated with the lane's own operator text (`tests/mutation_table.py` `_generate`: GUARD_OFF `if False:`, RETURN_DEL `pass`, BOOLOP ` and `->` or `, CMP_BOUND one bound moved, CONST doubled) by `mutant_run.py --spec` with killing check `env PYTHONPATH=tests/hastub python3 tests/features_plan.py`; NULL SURVIVED first on each of the four runs; 16 of 16 KILLED, no survivor. The probe of each (`mutant_run.py --probe --diff d6da72aa8c...HEAD --spec <shard> --cmd '<that check>'`):

- `coordinator.py:4863 BOOLOP` (spec `C4863_BOOLOP`):

      PROOF C4863_BOOLOP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `coordinator.py:4863 CMP_BOUND` (spec `C4863_CMP`):

      PROOF C4863_CMP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:25 CONST` (spec `H25_CONST`):

      PROOF H25_CONST: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:45 GUARD_OFF` (spec `H45_GUARD`):

      PROOF H45_GUARD: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:46 CMP_BOUND` (spec `H46_CMP`):

      PROOF H46_CMP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:46 GUARD_OFF` (spec `H46_GUARD`):

      PROOF H46_GUARD: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:70 CMP_BOUND` (spec `H70_CMP`):

      PROOF H70_CMP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:70 GUARD_OFF` (spec `H70_GUARD`):

      PROOF H70_GUARD: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:72 RETURN_DEL` (spec `H72_RET`):

      PROOF H72_RET: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:87 CMP_BOUND` (spec `H87_CMP`):

      PROOF H87_CMP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:88 CMP_BOUND` (spec `H88_CMP`):

      PROOF H88_CMP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:89 CMP_BOUND` (spec `H89_CMP`):

      PROOF H89_CMP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:89 GUARD_OFF` (spec `H89_GUARD`):

      PROOF H89_GUARD: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `heat_price.py:93 RETURN_DEL` (spec `H93_RET`):

      PROOF H93_RET: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `optimizer.py:914 BOOLOP` (spec `O914_BOOLOP`):

      PROOF O914_BOOLOP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
- `optimizer.py:914 RETURN_DEL` (spec `O914_RET`):

      PROOF O914_RET: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit

## Null control

- Card, both series hidden (the default): `collect(card.shadowRoot)` of a plan whose rows carry `heat_price` equals, byte for byte, that of the same plan with the key stripped, the base's payload (check "heat price null control" in `tests/card.mjs`). The expanded legend gains exactly two chips, `heat_space` and `heat_dhw`, both off; every existing chip, dimmed ones included, is unchanged (check "the legend gains exactly the two off chips").
- `tests/card_drift.mjs` against origin/main: 50 states move, all claimed in `tests/golden/card_claimed_drift.txt` with direction. Every state's `<style>` gains the two series' colour tokens; with those two tokens dropped (a scratch edit of the `CARD_TOKENS` loop, reverted), 20 states still move and every one of those moves is the two off chips (19 expanded states) or the two editor toggles (`editor_schema`), nothing else.
- Solver fixtures: `GOLDEN_MODE=drift python3 tests/golden.py` prints `NO STALE FIXTURE: 56 committed fixture(s) still match`; nothing claimed in `tests/golden/claimed_drift.txt`.
- An install that never opens the card sees one new key, `heat_price`, per forecast row of the two plan sensors.

## Figures

- D12 matrix (#4201): `env PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `D12 heat-price matrix: 5 install axes -> 32 installs x 5 COP sources x 2 derates x 3 humidities = 960 cells` and `ALL 193 FEATURE CHECKS (PLAN SEAM) PASSED` (rc 0, 3m04s) at this head; 180 at 00402c88, the 13 added are the verdict's rows. The install set is a rule's output, not a list: every axis of `dev/audit/config/supported_installs.json` whose `present` config moves a `ThermalParameters.from_config` field (dhw, valve, buffer, wood, two_zone), the full 2^5 product; the census check asserts its own precondition, that every other axis (cooling, indoor, rooms, and cooling's `absent_also`), every control level and every invariant moves no field. The COP-input set is every optional input `ThermalModel._cop_law` / `cop_law.priced` reads: COP source (nameplate, map declaring defrost, map declaring none, learned scale, weather-curve lift with a learned bias), `defrost_derate` (none, learned in the humid frost band), humidity (absent, configured ambient, forecast). Its residue, by category: inputs on the price side (PV surplus, price source, sign, cooling), pinned by the solve-level checks below.
- Kernels (#4201): `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py` at this head prints `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`; the matrix compares the published COP with the simulator's by exact float equality, so a kernel that moved one would read red here.
- Null control of the humidity row (#4201): the same 92 % forecast with `defrost_derate=None` publishes the nameplate law's space COP exactly, and with the learned derate it differs (check "a humidity forecast moves the published space COP only through a learned defrost derate"). Learned derate: `factor(-12, 92)` 0.7712, `factor(-12, None)` 1.0 (dry bucket, no evidence).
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
| optional entities | humidity forecast present / absent, with and without a learned defrost derate (#4201) | P first check's "humidity forecast, learned defrost derate" row (simulator agreement at the solve, kills `humidity_none`); P "a humidity forecast moves the published space COP only through a learned defrost derate: with one it differs from the nameplate law, without one it equals it" (null control) |
| matrix (#4201) | 960 cells: 32 supported installs x 5 COP sources x 2 derates x 3 humidities (## Figures' rule) | P "in every cell each published space COP is the first COP the simulator prices that step at" |
| matrix (#4201) | humidity (ambient or forecast) | P "D12 row: humidity (ambient or forecast, against absent) moves the space COP iff a learned derate is read (not under a map declaring defrost)"; P "D12 row: humidity moves the hot-water COP iff a learned derate is read" |
| matrix (#4201) | learned defrost derate | P "D12 row: a learned derate moves the space COP iff humidity is present and the law reads it" |
| matrix (#4201) | COP source, incl. a map declaring no defrost and the weather-curve lift | P "D12 row: each COP source moves the space COP from the nameplate law; the curve lift only off a valve, whose tank is the flow"; P "D12 row: a map or scale moves the hot-water COP; the curve lift does not, the tank is its flow" |
| matrix (#4201) | throttling valve; planned tank temperature | P "D12 row: a throttling valve moves the space COP"; P "D12 row: the planned tank temperature moves the space COP iff a throttling valve makes it the flow" |
| matrix (#4201) | buffer tank, wood, two zones, hot-water tank (null control) | P "D12 row: null control: a buffer tank, wood, two zones or a hot-water tank never moves the space COP"; P "D12 row: a hot-water tank publishes a hot-water COP on every install with one, none without" |
| matrix (#4201) | control surface, indoor sensor, room list, cooling circuit, emitters, price source | P "census precondition: every supported-install axis, control level and invariant either moves a ThermalParameters field and is crossed below, or moves none and so reaches no COP" |
| card config | `series` absent; `heat_space: true`; `false`; an existing key `false`; a stored chip toggle | C "with no series config both series load hidden"; C "series.heat_space true draws the space line alone"; C "series false keeps it hidden; an existing key's false still hides that key"; C "a chip click is stored and wins over the config on reload"; C "heat price editor: toggles start off, on stores true and survives a round trip, off stores nothing"; the base's C "only non-default series choices are stored" passes unedited |

## Unpinned sites

Each site below is killed by `tests/features_plan.py` (## Mutation proof, its PROOF line); the ledger pin is mutation-autofix's to write (`ci-autofix.md`), so none is hand-written here.

- `custom_components/heatpump_optimizer/coordinator.py:4863 BOOLOP`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4863 CMP_BOUND`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:25 CONST`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:45 GUARD_OFF`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:46 CMP_BOUND`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:46 GUARD_OFF`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:70 CMP_BOUND`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:70 GUARD_OFF`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:72 RETURN_DEL`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:87 CMP_BOUND`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:88 CMP_BOUND`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:89 CMP_BOUND`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:89 GUARD_OFF`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_price.py:93 RETURN_DEL`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/optimizer.py:914 BOOLOP`: killed by tests/features_plan.py; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/optimizer.py:914 RETURN_DEL`: killed by tests/features_plan.py; pinned by mutation-autofix

## Red checks

At 00402c88 (CI read over REST, `check-runs`): no check in `merge_train.py owed-reds` is red; `tests / nightly-status` is red and outside that set, so it is unowed. The items below were answered at earlier heads of this PR and stay as recorded.

- `tests / browser` (job 148402658834): P40 read the plan and plan-why page figures' structure as stale (`b63a120078610a64` committed, `beba38c443f3c49a` drawn; `20d409d2706e0094` committed, `3fdaa80599373e68` drawn), because this PR adds the two heat-price chips to the plan page's legend. The figures belong to this PR, not to R11-DOCS-SCREENSHOTS-CARD: they record the page this diff draws, and P40 fails on any PR that changes it. Re-recorded with P40's own recorder, `HPO_PAGES_OUT=<dir> node tests/card_browser.mjs`; of the 14 figures only `plan-{light,dark}.png` and `plan-why-{light,dark}.png` and their four `pages.json` entries differ, and the drawn digests equal CI's. At this head `node tests/card_browser.mjs` exits 0 with both P40 checks ok (its null control included), and `tests/doc_claims.py`'s P40 arm passes (461 checks). Cheaper detector: `card_browser.mjs` exists and runs locally; no scope selects it (`fixer.md` step 5, #2841), which is a recorded gap of the gate, not this PR's; no new detector built.
- `tests / mutation` (job 148397057886): 16 `ADDED UNPINNED` sites, every one killed by `tests/features_plan.py` (## Mutation proof). The ledger pins are mutation-autofix's to write (`ci-autofix.md`); the lane stays red until those pins land on the head. Cheaper detector: none owed, prepr's step 6d names each site before the push.
- `tests / nightly-status`: main's known red, owned by #4183; this diff does not touch its inputs.
- `gate` (two runs, 48331771638 and 48329911775, both `CI edit` runs on a body edit): `tools/ci/gate.py` printed `FAIL run(s) [48329905255] at this head are still being judged; their gate decides`. That defers to the push run; it is not a check of this diff.

## Forward-carry

- docs/img/card/card-plan-chart.png shows neither series (both start hidden); a re-render with one turned on shows the feature; lands in the group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-DOCS-SCREENSHOTS-CARD
- The four new `STRINGS` keys (`series.heat_space`, `series.heat_dhw`, `series.heat_note`, `series.heat_unit`) need fi, nb and da; the design's table gives the words; lands in the group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OWNER-LANGUAGES
- The hybrid source's own cost per kWh of heat is the comparison line for this panel: a third series on the same price axis once that cost exists; lands in the group's brief in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2
- `_settlement_schedule`'s per-step `steady_cop` prices without the tank flow behind a valve, unlike the simulator; observed, not measured. Carry: dismissed: unmeasured observation, outside this group's seam

## Friction

- seat-identity: cost: this seat's brief gives the commit identity `tvofi` and its fire `hpo-fixer`; the fire is the later of the two and was followed (`git log --format='%an' 53a7d0b2..HEAD` names hpo-fixer for the repair commits). Carry: dismissed: the identity is the dispatcher's to settle; no code effect
- closure-classification: cost: the new `heat_price.py` is read by 34 scripts through `coordinator.py` and `optimizer.py`; prepr's step 6d refuses UNDER-SCOPED and calls 31 recordings "the orchestrator's to record on Linux" (CI's last took 7409 s), while the brief leaves closures to closures-autofix. This seat is Linux, so it recorded each with `tests/derive_closures.sh --single` before the handoff; `entities.py` exits 1 while its own closure checks read the unrecorded state, so it was recorded `--record-only` and merged `--partial --allow-failures` after a full run; `harness_headers.py` exited 1 on the record below and was re-recorded once that record was regenerated. Carry: dismissed: repaired in this diff
- harness-output-side-effect: cost: `tests/harness_headers.py` executes `dev/audit/rounds/round4/D6/claims.py`, whose committed output moves with `docs/dashboard-card.md`'s series keys (C85); the regenerated record is in this diff. Carry: dismissed: repaired in this diff
- features-block-scope: cost: `tools/audit/seat/features_block.py` runs blocks of `tests/features.py` only (`_binders` keys on its `R = Results("Feature modules")`), so the diff pass used a scratch runner over `tests/features_plan.py`'s header and block. Carry: dismissed: one-off, the full script is the resolvable killing check

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


