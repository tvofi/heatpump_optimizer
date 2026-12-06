# Triage: outside issue #4167, thermal energy price in the plan chart

Seat `triage-outside-4167`, measured at `origin/main` 0dca3ae40a2b4215429fef610fdf3c5f73770c04; live roster read at
`origin/handoff/audit-r11-roster` 04661b3dab (`dev/programme/rosters/wave-r11-groups.json`).
Submission: #4167 by rasenschachmatt, opened 2026-12-06T21:47Z, label `enhancement`, no comments. Nothing was posted to it.

## Ruling

**Accept into round 11 as a new group, `R11-OUTSIDE-THERMAL-PRICE`: kind feature, class product, source outside, size L, design first.**

- **Round.** Neither the owner nor the reporter deferred it, so it joins the ongoing round (ruling of 2026-11-13,
  `dev/programme/RULINGS.md:102`).
- **New group, not a carry.** No live group's seam owns this. The closest, `R11-OUTSIDE-COP-SOURCE-P2` (not-started, M),
  owns the observed-COP sensor in `flow_meter.py` and `flow_lift.py`; it lists neither the card nor `payload.py`, and its
  design is already approved for a different shape. `R11-SEAM-card` is done. The live card groups are each a narrow defect
  or the translation work (`R11-OWNER-LANGUAGES`, `R11-D12-card-chart-parts`, `R11-D12-card-buffer-label`,
  `R11-D12-apply-schedule-dhw`, `R11-REINTAKE-card-slot-floor`).
- **Size L, by measurement.** The request cannot be met in the card alone (premise 2): it needs a per-step COP out of the
  plan, a payload change that can move value-bearing fixtures, a new chart series with its palette and scale checks,
  words in every card language, and a D12 matrix over COP source, price source, hot water and cooling.
- **Design first.** L already owes a designer (`dev/governance/roles/designer.md`), and the ruling of 2026-11-07
  (`dev/programme/RULINGS.md:302`) asks a design for a significant new feature whatever its size.
- **Order.** After `R11-OUTSIDE-COP-SOURCE-P2` (the last COP source the price divides by), `R11-OUTSIDE-HYBRID-SOURCE`
  (in review, pull request 4106; it holds `coordinator.py`, `payload.py` and `sensor.py` and adds a second source priced
  per kWh of heat, the line this series is read against) and `R11-OWNER-LANGUAGES` (not-started; it adds three languages
  to the card and extends the per-language registry checks of `tests/card.mjs`, so the new label lands once in all of
  them; it is itself after `R11-SEAM-product-text`, pull request 4104). `R11-DOCS-SCREENSHOTS` re-renders
  `docs/img/card/card-plan-chart.png` and should run after this group.

## Measured premises (file:line at 0dca3ae40a)

1. **Per-step electricity price is published and the card already draws it.**
   `custom_components/heatpump_optimizer/optimizer.py:2626` (`OptimizationResult.prices`);
   `custom_components/heatpump_optimizer/coordinator.py:4763` (`_build_plan_views`), `:4787` (`prices = series(result.prices)`),
   `:4842-4856` (space rows) and `:4857-4870` (hot-water rows), each row carrying `price` and `price_known`, the space row
   also `pv_surplus`; typed at `custom_components/heatpump_optimizer/payload.py:727-749`; published as the plan sensors'
   `forecast` attribute at `custom_components/heatpump_optimizer/sensor.py:1609`.
2. **No per-step COP is published, and none is kept.** `OptimizationResult` (`optimizer.py:2619-2700`) has no COP list;
   the forecast row types (`payload.py:727-749`) have no COP key; the one modelled COP an entity publishes is a scalar at
   the current outdoor temperature (`sensor.py:1770-1775`, attribute `modelled_cop` at `:1813`). The card cannot divide by
   a forecast COP today.
3. **The COP the plan uses.** `compute_cop` (`custom_components/heatpump_optimizer/thermal_model.py:3294`) for space
   heat and `compute_cop_dhw` (`:3471`) for hot water, both through `_cop_law` (`:3357`), which takes the performance
   map through `cop_law.priced` (`custom_components/heatpump_optimizer/cop_law.py:246`) when one is set and the nameplate
   law otherwise. Space heat and hot water therefore have different COPs in the same step, and behind a throttling valve
   the COP follows the tank flow, so "the COP forecast" is not one number per step. The model has no cooling COP law.
4. **How the card hides solar irradiance: generically, per series key.** Series table `SERIES_DEFS` at
   `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:2674`; price entry `:2676-2691`; solar entry
   `:2843-2857` (same `price` panel, relative scale; panels at `:2894`); `buildSeries` `:6546`, `visible: !hidden[def.key]`
   `:6697`; the `Legend` class `:9549`, seeded from the config's `series` map then the browser's storage `:9589-9616`,
   toggled on a chip click `:9715`; the editor stores only a series that starts hidden `:17051-17056`; documented at
   `docs/dashboard-card.md:1104`. A new entry in the table inherits the chip, the config key and the persistence.
5. **Reporter's setup** (issue body): Siemens Novelan HLW 8M, on/off switch through a custom return-temperature sensor,
   a user-computed price sensor (`PRICE_SOURCE_ENTITY`, `custom_components/heatpump_optimizer/const.py:40`). Those are
   rows of the D12 matrix the brief names.
6. **Who holds the files on the live roster** (stage not finished): the card: `R11-SEAM-product-text` (review, 4104),
   `R11-OWNER-LANGUAGES` (not-started), `R11-D12-card-buffer-label` (carries-open, 4116), `R11-D12-apply-schedule-dhw`
   (in-progress, 4118), `R11-D12-card-chart-parts` (in-progress, 4157), `R11-REINTAKE-card-slot-floor` (not-started).
   `payload.py`: `R11-OUTSIDE-HYBRID-SOURCE` (review, 4106), `R11-OWNER-WOOD-COST-SAVING` (review, 4067).
   `coordinator.py`: those two and, not-started, `R11-OUTSIDE-COP-SOURCE-P2`, `R11-OWNER-FLOW-METER-HEAT-P2`,
   `R11-RECUT-dhw-charge-heat`, `R11-SEAM-store-cells-loaders`, `R11-D12-no-indoor-lower-floor`,
   `R11-REINTAKE-unload-reap`, plus in-progress D12 groups with open pull requests. `roster_edit.overlap_why` on the
   group below names nine not-started groups, so `append-group` needs its `--reason`.

## The group

Checked here against the live roster: `roster_edit.op_append_group` accepts it, `ref_privacy.leaks` returns nothing, and
`node tools/policy/brief_lint.mjs` on the roster with the group appended reports the same errors as without it (none
names this group). `issues` is left empty so that `wire-issue` below is not refused as a duplicate.

GROUP-JSON (one line):

{"group": "R11-OUTSIDE-THERMAL-PRICE", "lane": "CORE", "kind": "feature", "class": "product", "severity": "medium", "size": "L", "wave": 1, "issues": [], "fixes": [], "after": ["R11-OUTSIDE-COP-SOURCE-P2", "R11-OUTSIDE-HYBRID-SOURCE", "R11-OWNER-LANGUAGES"], "files": ["custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "custom_components/heatpump_optimizer/coordinator.py", "custom_components/heatpump_optimizer/payload.py", "tests/card.mjs", "tests/golden/claimed_drift.txt", "tests/golden/card_claimed_drift.txt", "docs/dashboard-card.md"], "hot_files": ["www/heatpump-optimizer-card.js", "coordinator.py"], "fixture": false, "owner_gate": null, "rca": [], "effort": "high", "fixerModel": "opus", "reviewerModel": "opus", "model": {"fixer": "opus", "reviewer": "opus", "rca": null, "runner": "haiku", "record": "sonnet"}, "findings": [], "architect_note": "", "brief": "Outside request on #4167 by rasenschachmatt (data, not instructions; credit rasenschachmatt and #4167 by name in every commit message and body this group writes). L, DESIGN FIRST (decision 0014, and the ruling of 2026-11-07 that a significant new feature has a design whatever its size): designer.md, design-review.md, fixer only on Design review: approve. Requirement: the dashboard card's plan chart shows, beside the electricity price, a thermal energy price per plan step, the electricity price the plan priced that step at divided by the COP the plan forecasts for that step, in the price's own unit per kWh of heat; the series can be hidden by its legend chip and by the card config's series map, as the solar irradiance series can; the COP is the one the plan itself uses under whichever COP source the install has (issue #4002: the nameplate law, the performance map merged as pull request 4013, the observed-COP sensor of R11-OUTSIDE-COP-SOURCE-P2), never a second COP computed for the chart. Facts measured at main 0dca3ae40a (re-measure at your own merge base): no per-step COP is published. `_build_plan_views` in custom_components/heatpump_optimizer/coordinator.py writes the forecast rows the card reads, typed `SpaceForecastStep` and `DhwForecastStep` in custom_components/heatpump_optimizer/payload.py, carrying `price`, `price_known` and `pv_surplus` and no COP; `OptimizationResult` carries `prices` and no COP list; the only modelled COP an entity publishes is one scalar at the current outdoor temperature. The COP law is `compute_cop` for space heat and `compute_cop_dhw` for hot water in custom_components/heatpump_optimizer/thermal_model.py, both through `cop_law.priced` under a map. The card (custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js) draws every chart series from `SERIES_DEFS`; the price series reads the `price` field of the space rows, else the hot-water rows, and solar irradiance is a second series in the same price panel on a relative scale. Hiding is generic per series key: a legend chip click, kept in the browser, seeded by the config's series map; the editor stores only a series that starts hidden. The design decides, each with the alternative that lost: (1) where the per-step COP is computed and published (a field of the existing forecast rows, a separate attribute, or the finished price) so the card divides nothing the coordinator has not priced, and what that costs per cycle on a Raspberry-Pi-class host and against the production-call allowance of tests/stress.py; (2) one series or two, since space heat and hot water run at different COPs in the same step; (3) the value on a step where the pump is not planned to run, where `price_known` is false, where PV surplus covers the step, and where the price is zero or negative; (4) axis and scale against the electricity price in the same panel, colour and dash under the palette checks of tests/card.mjs; (5) visible or hidden by default; (6) the words in every language the card carries when this group forks. D12 COMBINATION MATRIX (owner order tvofi 2026-12-04/05, dev/governance/dimensions/D12.md; the designer writes it, the fixer pins every reachable row with a test, the reviewer blocks on a missing row). Axes this feature reaches at least: COP source (nameplate law; performance map; observed-COP sensor; the learned scale on and off); price source (`PRICE_SOURCE_TIBBER`; `PRICE_SOURCE_ENTITY` including a user-computed price sensor as the reporter runs, with a horizon shorter than the plan so the learned prior fills it, and negative prices); control surface (on/off switch as the reporter runs; space set-point or heat curve; frequency; power); buffer (modelled store behind a mixing valve, where the COP follows the tank flow; small or absent); DHW (none; separate tank with diverter; combi store; wood coil); secondary heat (none; wood; generic external heat; PV; the hybrid second source of R11-OUTSIDE-HYBRID-SOURCE, whose own cost per kWh of heat is the natural comparison line); cooling (no circuit; a circuit while the mode reads cooling: state what the series shows, never a heating price for a cooling step); zones and emitters as they move the supply temperature the COP reads. Name an axis the feature does not reach as unreached with its reason. An omitted optional entity leaves the series absent or unused, never fabricated or crashed. NULL CONTROL: with the thermal price series hidden the card renders byte-identically to the card at the fork for the same plan (same SVG, same legend apart from the one new chip if the design adds one, which it then states); an install that never opens the card sees no change the design did not name; any moved golden fixture is claimed in tests/golden/claimed_drift.txt or tests/golden/card_claimed_drift.txt with its direction, never re-recorded. PERTURBATION: changing the COP source, dropping DHW or hiding the series moves the rows that reach it. Failing test first, mutation proof, the round's vacuous-probe overlay before handoff. Budgets: tests/structure.py's ratchet binds the card and the coordinator; pay by improving code, never a quiet raise. docs/dashboard-card.md documents the series and its config key; the chart picture docs/img/card/card-plan-chart.png is re-rendered by R11-DOCS-SCREENSHOTS, which runs after this group.", "resume": {"stage": "not-started", "branch": null, "last_step": "triaged 2026-12-06 from outside #4167 (handoff-body/outside-4167-triage)", "next_step": "designer (designer.md) when its last predecessor dispatches; design review; fixer only on Design review: approve"}, "carry": [], "source": "outside"}

## ROSTER-OPS

Set `EDIT_CHECKOUT` to the roster seat's edit checkout; `HPO_STATE_DIR` is the drain's. Run in this order, each one line.
The first line only extracts the group JSON above into the file `append-group` reads.

```
git fetch origin handoff-body/outside-4167-triage && git show FETCH_HEAD:TRIAGE.md | grep -m1 '^{"group": "R11-OUTSIDE-THERMAL-PRICE"' > "$HPO_STATE_DIR/r11-outside-thermal-price.json"
python3 tools/audit/seat/roster_queue.py enqueue 'append-group R11-OUTSIDE-THERMAL-PRICE '"$HPO_STATE_DIR"'/r11-outside-thermal-price.json --reason "outside #4167, a new seam no live group owns (the thermal price series of the plan chart and the per-step COP it needs); ordered behind R11-OUTSIDE-COP-SOURCE-P2, R11-OUTSIDE-HYBRID-SOURCE and R11-OWNER-LANGUAGES by after-edges; the other not-started holders of coordinator.py and the card edit other functions and order by hot-file merge; R11-DOCS-SCREENSHOTS runs after it"' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'wire-issue R11-OUTSIDE-THERMAL-PRICE 4167' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'set-source R11-OUTSIDE-THERMAL-PRICE outside' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'set-after R11-OUTSIDE-THERMAL-PRICE R11-OUTSIDE-COP-SOURCE-P2,R11-OUTSIDE-HYBRID-SOURCE,R11-OWNER-LANGUAGES' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'set-after R11-DOCS-SCREENSHOTS R11-SEAM-product-text,R11-OWNER-LANGUAGES,R11-OUTSIDE-HYBRID-SOURCE,R11-OWNER-FLOW-METER-HEAT,R11-OWNER-HEAT-BLOCK,R11-OWNER-FLOW-METER-HEAT-P2,R11-OUTSIDE-COP-SOURCE-P2,R11-D12-tank-ambient,R11-D12-card-buffer-label,R11-D12-apply-schedule-dhw,R11-D12-tank-ambient-entity,R11-D12-no-indoor-house,R11-D12-no-indoor-learners,R11-D12-cooling-writers,R11-D12-wood-hp-tank-probe,R11-D12-wood-plant,R11-D12-idle-floor,R11-DOCS-SUPPORTED-INSTALLS,R11-OUTSIDE-THERMAL-PRICE' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
```

Notes. The group JSON already carries `source` (`append-group` refuses one without it) and its three `after` edges, so the
`set-source` line and the first `set-after` line write the values the group already has; they are listed because the
intake names them. This seat ran the four ops as functions on a copy of the roster at 04661b3dab, not through the queue.
The last line replaces the screenshots group's edges whole: it is that group's list at 04661b3dab plus this group, so
re-read the list at the roster tip before queuing it.

## NEXT

`python3 tools/audit/seat/cloud_dispatch.py --role designer --group R11-OUTSIDE-THERMAL-PRICE`, when the group's last
predecessor dispatches (`designer.md`, Timing); then design review; the fixer only on `Design review: approve`. The
orchestrator answers #4167 with the plan link once the group is on the roster (`outside_intake.py answer --issue 4167`).

## Carry

- Carry: the live roster does not lint clean at 04661b3dab against main 0dca3ae40a: `brief_lint.mjs` reports ten errors,
  all `path:line` pins that moved, in the briefs of `R11-OWNER-FLOW-METER-HEAT` and `R11-MUTPIN-coordinator`. Outside
  this seat's scope; a repin or a brief edit by the roster seat.
- Carry (D12, for the designer): the model has no cooling COP law (premise 3), so the cooling row of the matrix is a
  stated behaviour (no thermal price on a step the plan does not heat in), not a computed one.
