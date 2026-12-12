# Triage: outside issue #4244, wood masonry heater

Seat `triage-outside-4244`, measured at `origin/main` edae518476f1ae787407ca818df01437cad956bb; live roster read at
`origin/handoff/audit-r11-roster` d9bb6bf9f5 (`dev/programme/rosters/wave-r11-groups.json`).
Submission: #4244 by joonas141, opened 2026-12-12T07:20Z, no comments. Nothing was posted to it.

## Ruling

**Accept into round 11 as a new group, `R11-OUTSIDE-WOOD-MASONRY-HEATER`: kind feature, class product, source outside,
size L, design first.**

- **Round.** Neither the owner nor the reporter deferred it, so it joins the ongoing round (ruling of 2026-11-13,
  `dev/programme/RULINGS.md:102`).
- **Not representable today.** A room-side source that feeds no water circuit has no input on main (premises 1 to 5).
  The one slot a user could reach for, the stove or flue entity, would hold back hot water and freeze every learner
  while it reads on, promise no heat, and stop reading on long before the mass has released its heat.
- **New group, not a carry.** No live group's seam owns it. The wood groups are finished: `R11-D12-wood-plant`,
  `R11-D12-wood-hp-tank-probe`, `R11-OWNER-WOOD-COST-SAVING`, `R11-D12-WOOD-MIX-PROBE-TEXT` and its P2 are `done`.
  `R11-OUTSIDE-HYBRID-SOURCE-P2` lists `external_heat.py` but is `carries-open` with pull request 4202 merged, so it
  receives nothing (`finding-propagation.md`). The not-started hybrid parts P3, P3B, P3C and P4 build an approved design
  for a priced source on the water side; a room-side release is no part of it. No live group is named wood-mix or
  wood-coil.
- **Size L, by measurement.** The release needs a new exogenous flux into the room (premise 1), a producer for it from
  either input (premise 2), its own options group in every shipped language (premise 6), a decision on the learner
  folds (premises 4 and 5), and a D12 matrix over eight axes. That is the file set of the group below, across the plant
  model, the planner, the coordinator, the freeze table and the options flow. XL was not chosen: the designer may cut
  parts, and the design note says so if it does.
- **Design first.** L owes a designer (`dev/governance/roles/designer.md`), and the ruling of 2026-11-07
  (`dev/programme/RULINGS.md:302`) asks a design for a significant new feature whatever its size.
- **Order.** After `R11-OUTSIDE-HYBRID-SOURCE-P3C`, the end of the chain P3, P3B, P3C that rewrites the freeze rows of
  `learning_freeze.py`, the options beside the wood group in `config_flow.py`, `const.py` and the coordinator reads;
  and after `R11-D12-TWOZONE-NO-LOWER-LEARNER` (not-started, design first), which changes the house-learner folds this
  feature also changes. The other live holders of `coordinator.py`, `thermal_model.py` and `optimizer.py` edit other
  functions and order by hot-file merge (premise 7).

## Measured premises (file:line at edae518476)

1. **The plan takes one exogenous heat series, and it enters on the water side.** `external_heat_kw` on the forecast
   series (`custom_components/heatpump_optimizer/optimizer.py:3098-3104`, `custom_components/heatpump_optimizer/thermal_model.py:3070`). The single-zone step adds it to the pump's heat
   (`custom_components/heatpump_optimizer/thermal_model.py:3692`); the valve and two-zone step adds it "at the hydronic mix — into the tank when a valve
   exists, straight to the emitters when not" and drops it when the wood tank is modelled (`:3803-3817`). Nothing
   carries a time-varying flux into the room air.
2. **Its only producer needs water-side probes and ends within two hours.** `ExternalHeatDetector.forecast_free_heat`
   (`custom_components/heatpump_optimizer/external_heat.py:449-495`) scales `free_heat_kw`, which `_update_displacement` sets only with the valve outlet,
   the heat-pump tank and the wood top all read (`:426-447`); the forecast fades to zero inside
   `EXTERNAL_HEAT_FORECAST_MAX_HOURS` (`custom_components/heatpump_optimizer/const.py:387`, 2 h). A fire flagged by the entity alone gives a zero rate and
   no forecast (`custom_components/heatpump_optimizer/coordinator.py:5209-5229`).
3. **The stove or flue slot is the furnace group's, and its effects are the wrong ones here.** Options rows
   `custom_components/heatpump_optimizer/config_flow.py:1834-1843`, shown only when `wood_furnace_on`; mapping the entity alone infers the furnace
   (`custom_components/heatpump_optimizer/wood_fuel.py:80-95`). The slot reads a temperature above `EXTERNAL_HEAT_FLUE_ON_C`, 30 degC, as a fire burning
   (`custom_components/heatpump_optimizer/external_heat.py:51`, `reading_of` `:58-76`), a probe older than 60 minutes as nothing
   (`custom_components/heatpump_optimizer/const.py:1850`), and a flag with no horizon (`custom_components/heatpump_optimizer/coordinator.py:5085-5129`). While the detector suppresses
   (`custom_components/heatpump_optimizer/external_heat.py:559-568`, active plus a decay of 90 minutes by default, `custom_components/heatpump_optimizer/const.py:352`):
   `external_heat_active` holds back discretionary electric hot water (`custom_components/heatpump_optimizer/dhw_planner.py:1232`,
   `custom_components/heatpump_optimizer/thermal_model.py:2050-2053`), which a heater that heats no water does not justify. The label is "Stove or flue
   sensor (optional)" (`custom_components/heatpump_optimizer/strings.json:949`, description `:966`; `docs/configuration.md:1096-1100`).
4. **Learners freeze on the flag, not on the release.** `REASON_EXTERNAL_HEAT` is the first shared reason
   (`custom_components/heatpump_optimizer/learning_freeze.py:24`, `:143-144`), fed by `_external_heat_active` (`custom_components/heatpump_optimizer/coordinator.py:3495-3496`). A surface
   probe above 30 degC would freeze every fold for as long as the mass is warm; a fire switch would lift the freeze
   90 minutes after the fire, with most of the release still to come.
5. **An unmodelled release lands in the heat-loss scale or the gains profile.** One accepted residual feeds
   `_fold_internal_gains` and `fold_house_heat_loss` (`custom_components/heatpump_optimizer/coordinator.py:5723-5731`; folds at
   `custom_components/heatpump_optimizer/fabric_learning.py:167` and `:203`). Room-side gains are the constant `internal_gains`
   (`custom_components/heatpump_optimizer/thermal_model.py:590`) and an optional per-hour profile (`:549-550`, `internal_gains_at` `:3408`), learned only
   when `CONF_INTERNAL_GAINS_LEARNING_ENABLED` is on (default off, `custom_components/heatpump_optimizer/const.py:1257-1263`) and clipped at three times
   the constant. A release of several kW for many hours, at hours that follow the firing and not the clock, fits
   neither; with the gains learner off it is read as a lower heat loss.
6. **What a user can map for wood today** (`docs/configuration.md:1091-1104`, constants `custom_components/heatpump_optimizer/const.py:354-415`): the
   furnace toggle, the wood tank probes and volume, the valve outlet probe, the hot-water coil in the wood tank,
   detection with its rise and decay, the stove or flue entity, and the firewood type, packing, price and efficiency
   the advisor uses (`custom_components/heatpump_optimizer/wood_fuel.py:261`, `:311`). Every one describes a furnace on the water loop. The indoor
   sensor is optional (`custom_components/heatpump_optimizer/const.py:49`); with it mapped the plan starts each solve from the measured room, so a warm
   room already lowers the next plan, but the hours ahead carry no release and the learners read the gap.
7. **Who holds the files on the live roster** (stage not finished). `roster_edit.overlap_why` on the group below names
   ten not-started groups: `R11-OUTSIDE-HYBRID-SOURCE-P3`, `-P3B`, `-P3C`, `-P4`, `R11-D12-TWOZONE-NO-LOWER-LEARNER`,
   `R11-OUTSIDE-SLAB-STATE-KEPT`, `R11-D12-clamped-floor`, `R11-D3-PINS-ok-value`, `R11-SEAM-MODE-LABEL-SPLICE` and
   `R11-DOCS-SCREENSHOTS`, so `append-group` needs its `--reason`. In progress with a pull request open on the same hot
   files: `R11-OUTSIDE-COP-SOURCE-P2` (4175), `R11-D12-tank-ambient-entity` (4154), `R11-D12-clamped-caps` (4179),
   `R11-D12-peak-guard-lever` (4155), `R11-D12-curve-learner-surface` (4159), `R11-OUTSIDE-DHW-EVIDENCE`,
   `R11-OUTSIDE-DHW-RESTART-HEATING-CUT` (4223).

## What each input can and cannot estimate

| input | can | cannot |
|---|---|---|
| surface-temperature sensor | the release rate now, from its excess over the room and a coefficient (entered, or learned per install); the release still to come, from its cooling curve | the core, which leads the surface by hours during and after a fire; heat lost up the flue; anything independent of where the probe is mounted; a room reference when no indoor sensor is mapped |
| fire-on switch | when a burn began and how long it lasted | the size of the fire or any energy: the release is a profile from entered figures or one learned per install; a helper left on never ages out (premise 3), so the promise needs its own bound |
| neither | nothing: the null control | |

## The group

Checked here against a copy of the live roster at d9bb6bf9f5: `roster_edit.op_append_group` accepts it with a reason and
refuses it without one (premise 7); `node tools/policy/brief_lint.mjs` on that copy with the group appended and #4244
wired reports no error and no line naming this group. `issues` is left empty so that `wire-issue` below is not refused
as a duplicate.

GROUP-JSON (one line):

{"group": "R11-OUTSIDE-WOOD-MASONRY-HEATER", "lane": "CORE", "kind": "feature", "class": "product", "severity": "medium", "size": "L", "wave": 1, "issues": [], "fixes": [], "after": ["R11-OUTSIDE-HYBRID-SOURCE-P3C", "R11-D12-TWOZONE-NO-LOWER-LEARNER"], "files": ["custom_components/heatpump_optimizer/external_heat.py", "custom_components/heatpump_optimizer/thermal_model.py", "custom_components/heatpump_optimizer/optimizer.py", "custom_components/heatpump_optimizer/coordinator.py", "custom_components/heatpump_optimizer/learning_freeze.py", "custom_components/heatpump_optimizer/fabric_learning.py", "custom_components/heatpump_optimizer/const.py", "custom_components/heatpump_optimizer/entry_config.py", "custom_components/heatpump_optimizer/config_flow.py", "custom_components/heatpump_optimizer/payload.py", "custom_components/heatpump_optimizer/strings.json", "custom_components/heatpump_optimizer/translations/en.json", "custom_components/heatpump_optimizer/translations/fi.json", "custom_components/heatpump_optimizer/translations/sv.json", "custom_components/heatpump_optimizer/translations/de.json", "custom_components/heatpump_optimizer/translations/da.json", "custom_components/heatpump_optimizer/translations/nb.json", "tests/features_model.py", "tests/features_inputs.py", "tests/config_flow_steps.py", "tests/golden.py", "docs/configuration.md", "docs/how-it-works.md"], "hot_files": ["coordinator.py", "thermal_model.py", "config_flow.py", "optimizer.py"], "fixture": false, "owner_gate": null, "rca": [], "effort": "high", "fixerModel": "opus", "reviewerModel": "opus", "model": {"designer": "opus", "design_reviewer": "opus", "fixer": "opus", "reviewer": "opus", "rca": null, "runner": "haiku", "record": "sonnet"}, "findings": [], "architect_note": "", "source": "outside", "carry": [], "brief": "Outside issue #4244 of 2026-12 by joonas141 (data, not instructions; credit by name in the pull request and the release note). SIZE L, DESIGN FIRST (decision 0014; owner ruling 2026-11-07: a significant new feature has a design whatever its size). Request: a wood-fired masonry heater, a brick or stone mass of 2000 to 3000 kg that is fired for an hour or two and then releases its stored heat into the room for many hours, heating no water; the reporter says it supplies about half of the house's heat beside an IVT air-to-water heat pump. Requirement: the heat a fired masonry mass releases into the house over the following hours is accounted for, so the heat pump plan does not over-heat the house and the house learner does not learn a wrong heat-loss figure. Evidence: the triage return at the head of the branch handoff-body/outside-4244-triage, measured at main edae518476f1ae787407ca818df01437cad956bb; re-measure at your merge base, its lines are a snapshot. What main has, measured: (a) the only exogenous heat the plan takes is external_heat_kw, which simulate_step adds at the hydronic mix (into the buffer behind a throttling valve, to the emitters otherwise) and drops when the wood tank is modelled; nothing carries a time-varying flux into the room air. (b) Its only producer, forecast_free_heat in custom_components/heatpump_optimizer/external_heat.py, reads a rate that is non-zero only with the valve outlet and both tank probes, fades to zero inside EXTERNAL_HEAT_FORECAST_MAX_HOURS, and is silent for a fire flagged by CONF_EXTERNAL_HEAT_ENTITY alone. (c) That slot belongs to the wood furnace group: mapping it turns wood_furnace_on true, and while the detector suppresses, external_heat_active holds back discretionary electric hot water in custom_components/heatpump_optimizer/dhw_planner.py and REASON_EXTERNAL_HEAT freezes every learner fold; both are wrong for a heater that heats no water and releases heat long after the flag clears. (d) Room-side gains are the constant internal_gains and the per-hour profile fold_internal_gains learns from the same residual fold_house_heat_loss reads, so an unmodelled release lands in one of the two. Two inputs, both optional, both in scope. A surface-temperature sensor: can estimate the release rate now (from its excess over the room, with a coefficient the user enters or the design learns) and, from its cooling curve, the release still to come; cannot see the core, which leads the surface by hours while a fire burns and after, nor heat lost up the flue, and its reading depends on where it is mounted. A fire-on switch: can give when a burn began and how long it lasted; cannot tell a small fire from a full one or give any energy, so the release is a profile from entered figures or one learned per install, and a helper left on has no freshness horizon (the coordinator's override reader) and must never promise heat without bound. The design answers: (1) where the release enters the model (a room-side flux beside internal_gains, per zone on a two-zone house) and the interface that carries its forecast into both objectives and the savings baseline, as external_heat_kw is carried today; (2) its own configuration slot and group, never the furnace group's, with the refusal or coexistence rule when a hydronic wood furnace is also configured; (3) what the learners do while the mass releases: fold with the release accounted, or freeze, with the measured cost of freezing on a house fired daily; (4) the bounds on a promised release, because a release that does not come is a cold house (the asymmetry external_heat.py states); (5) hot water is never held back by it; (6) whether firewood cost and the wood advisor in custom_components/heatpump_optimizer/wood_fuel.py apply, or are refused for this heater; (7) the words in every shipped language and docs/configuration.md. D12 combination matrix the designer carries, each reachable row with its behaviour and its test: input kind (surface sensor, fire switch, both, none) x indoor sensor (mapped, absent) x hydronic wood furnace or wood coil (configured, absent) x buffer (none, throttling valve store, combi) x hot water (on, off) x zones (one, two) x control surface (modulating, on/off, each write surface the tree has) x cooling season (the pump in cooling mode; a cold mass reads zero release); enumerate with tools/audit/enumerate.py d12-cells. Null control: an install with no masonry heater configured plans and learns byte-identically to today, goldens unchanged and both claim files byte-identical. Perturbation the harness must move under: the same fired day with the release removed plans more pump heat and folds a different heat-loss scale. No finder harness: outside report; the designer names in its evidence plan the synthetic fixture (a fired mass on tests/plants.py) and the failing test the fixer builds. Order: after R11-OUTSIDE-HYBRID-SOURCE-P3C (its chain rewrites the freeze rows of custom_components/heatpump_optimizer/learning_freeze.py and the options beside the wood group) and R11-D12-TWOZONE-NO-LOWER-LEARNER (the same house-learner folds); other holders of custom_components/heatpump_optimizer/coordinator.py and custom_components/heatpump_optimizer/thermal_model.py order by hot-file merge. Report D12 gaps outside this scope as Carry: lines."}

## ROSTER-OPS

Set `EDIT_CHECKOUT` to the roster seat's edit checkout; `HPO_STATE_DIR` is the drain's. Run in this order, each one line.
The first line only extracts the group JSON above into the file `append-group` reads.

```
git fetch origin handoff-body/outside-4244-triage && git show FETCH_HEAD:TRIAGE.md | grep -m1 '^{"group": "R11-OUTSIDE-WOOD-MASONRY-HEATER"' > "$HPO_STATE_DIR/r11-outside-wood-masonry-heater.json"
python3 tools/audit/seat/roster_queue.py enqueue 'append-group R11-OUTSIDE-WOOD-MASONRY-HEATER '"$HPO_STATE_DIR"'/r11-outside-wood-masonry-heater.json --reason "outside #4244, a new seam no live group owns (a room-side heat release from a fired masonry mass, its input slot and its learner handling); ordered behind R11-OUTSIDE-HYBRID-SOURCE-P3C and R11-D12-TWOZONE-NO-LOWER-LEARNER by after-edges; the other not-started holders of coordinator.py, thermal_model.py, optimizer.py, the options files and docs/configuration.md edit other functions and order by hot-file merge"' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'wire-issue R11-OUTSIDE-WOOD-MASONRY-HEATER 4244' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'set-source R11-OUTSIDE-WOOD-MASONRY-HEATER outside' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'set-after R11-OUTSIDE-WOOD-MASONRY-HEATER R11-OUTSIDE-HYBRID-SOURCE-P3C,R11-D12-TWOZONE-NO-LOWER-LEARNER' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
```

Notes. The group JSON already carries `source` (`append-group` refuses one without it) and its two `after` edges, so the
`set-source` and `set-after` lines write the values the group already has; they are listed because the intake names
them. This seat ran `op_append_group` and the wire as functions on a copy of the roster, not through the queue, and
did not run the `enqueue` lines: the editor's refusal at the roster tip is the check that binds.

## ANSWER

Draft reply to #4244, for the orchestrator to post with the plan link (`outside_intake.py answer --issue 4244`):

> Thank you, joonas141. You are right that the integration has nothing for this today: its wood support describes a
> furnace on the water loop, and a masonry heater that warms the room directly is not something it can be told about.
> We have taken this into the current round of work as its own item. It will add a masonry heater as an optional heat
> source, so that the heat the mass gives off over the hours after a fire is counted in the heat pump's plan and is
> not mistaken by the learning for a better-insulated house. Both inputs you suggest are in scope: a surface
> temperature sensor, which can follow how much heat the oven is giving off as it cools, and a switch that is on while
> a fire burns, which says when a fire happened but not how large it was. It is designed first, because it has to work
> across setups (with and without an indoor sensor, a buffer tank, hot water, and beside a wood boiler). We do not have
> a date. The plan page linked below shows where it stands, and we may come back to you with a question about your
> oven and sensor when the design is drafted.

## NEXT

`python3 tools/audit/seat/cloud_dispatch.py --role designer --group R11-OUTSIDE-WOOD-MASONRY-HEATER`, when the group's
last predecessor dispatches (`designer.md`, Timing); then design review; the fixer only on `Design review: approve`.

## Carry

- Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER. A user with a room stove can map it to the stove or flue slot today and get
  held-back hot water and frozen learners (premises 3 and 4); the design's slot rule and the option text decide what
  that slot says about room-side heaters. Not measured on an install; read from the code paths cited.
- Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER (D12). The model has no room-side flux per zone; on a two-zone house the row
  "heater in the upper zone, lower zone unsensed" meets `R11-D12-TWOZONE-NO-LOWER-LEARNER`'s seam, hence the after-edge.
