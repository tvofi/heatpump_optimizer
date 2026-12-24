Part 2 of `R12-SEAM-plant-shape-F`: the plant model takes its limits from the configured plant (`ADR-R12-004`, in `ADRS.md` on `plan/r12`). It builds four of the group's six findings. D2-s1-04 and D2-s2-03 are closed by a reading. Part 1 (#4905) is on main.

- **D2-s1-02.** A hot-water charge into a combi store now keeps both limits of the plain tank step, the pump's maximum outlet and the store's rating, through the same two functions (`outlet_bounded_kw`, `store_step`).
- **D2-s1-03.** One coupling step between joined tanks moves at most what evens out the two tanks. The outlet's lead over the wood tank still drives the flux.
- **D2-s1-04: cured on main, closed by the reading.** 2.28 kWh at #4905's head, 0.0 at main `b669484abf`: #4859 bounds the coil by what the wood tank holds (`dhw_coil_debit`, #4648). This branch had built the same bound and drops its copy; its balance checks stay, and pass on main's function.
- **D2-s2-04.** The pump charges a buffer behind a mixing valve no hotter than its maximum outlet, one zone or two, and the refused heat is booked. Heat that is not the pump's, a wood fire or a combi store's hot-water side, is not limited by it. The plan's charge ceiling, its ceiling repair, the thermostat's hold and the published store read the same figure (`buffer_charge_max_c`). With joined tanks the limit applies to what is left of the pump's heat after the crossing: the review of `f75908e1` found the clamp subtracting the crossing twice, fixed in both twins, with its own table.
- **D17-s1-03.** All eight values of the two-zone page turn Automatic on. The parent had already added the two floor heat losses; the floor-area share and the solar orientation were left.
- **D2-s2-03: not reproduced, closed by the reading.** The one-zone flow curve already reads the house's own coefficient: 0 % at this base, 36.5 % at `1e15e4d4bf~1`, the commit before the parent's fix (#4431). No code here.

## Release notes

An install with the two-zone model on Automatic that has saved only a floor-area share or a solar orientation becomes two-zone at this update; Off keeps one zone.

- Joined tanks: with the wood tank as warm as the buffer or warmer, the model now moves no heat into it, where the outlet's lead alone used to. This is the bound the finding names. The share learner (`coupling_sample`) is unchanged and still samples such intervals. The estimator's fixture stood in that state (buffer 45, wood 60) and now has the buffer at 62.
- An install that enters no maximum outlet keeps its walk bit for bit, except where D2-s1-02's rating or D2-s1-03 binds.

Alternatives not taken: a third and fourth copy of the outlet clamp in the scalar and batch two-zone steps (the three copies of the tank clamp are one function instead, `tank_charge_rate`); lowering `buffer_max_temp` to the outlet, which would also stop a wood fire.

The text findings the brief lists: no sentence known to be theirs is changed. This diff rewrites the sentences it makes untrue: two passages of `docs/how-it-works.md` (joined tanks, the charging outlet), one added there for the coil, and one row of `docs/configuration.md`. Their findings stay with their text groups. Lead 8 (the layout editor) was built in #4905.

## Head

`1a9285d3d9af805f185e58afab0afbb2e6dfa2af`: a merge with `a12036a4965d6cb2f15d2b089ba67ef10de42259` (#4908's head, reviewed as `5d8cfe4d25`) as first parent and `0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058` as second: main `29be5a7849` with #4907, #4855 and #4845, after which this lands. The merge changes no line of this change's production code. `tests/features_model.py` keeps both sides' appended sections: 401 and 422 checks on a base of 382, 441 merged, none lost.

Hunks of `thermal_model.py` where the earlier merge of main (#4859) had to choose:

1. The `valve_store` import list: the union of both sides.
2. `combi_dhw_net_kw`: main's signature (`dt_hours`, `level_kw` by keyword), delivered-heat law and cold-water floor; this change's outlet and rating limits run before that floor.
3. `combi_dhw_net_series`, signature and call: main's.
4. The batch's valve conductances: main's `ua_valve`; the two-zone pair through `two_zone_uas`, the same floats.
5. The batch's call of `single_valve_rates`: main's `exo_sub`, plus `pump_kw=pump_heat_i`. The two-zone clamp beside it reads the same `pump_heat_i`.
6. `simulate_trajectory_with_dhw`'s call of `combi_dhw_net_kw`: main's.
7. `apply_dhw_coil`, docstring and debit: main's `dhw_coil_debit`; this branch's `held_kw` and `coil_held_kw` are gone.

In `dhw_planner.py` and `optimizer.py` every conflicting hunk is main's.

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/valve_store.py:109 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

Each fix broken by hand at this head, the added sections of `tests/features_model.py` and `tests/features_plan.py`:

- D2-s1-02, the charge unbounded: 3 red. With only the rating dropped: 2 red.
- D2-s1-03, the bound back on the outlet's lead: 2 red.
- D2-s2-04, the outlet cap off: 5 red, among them the solved plan. With only the crossing left in the clamp's pump heat: 1 red, the joined-tanks table.
- D17-s1-03, the two keys removed: 1 red.

Mutants the diff draws (`python3 tools/audit/seat/mutant_run.py --diff`, max 120, run before the merge and the survivors re-driven after checks were added): every survivor has a killing check except two equivalents. One is triaged in the ledger (`outlet_bounded_kw`, CMP_BOUND). The other lowers the 1e-6 h step floor in `tank_charge_rate` to 1e-7 h, which no caller's step reaches.

The ledger marks of lines this diff removes are deleted. `_tank_bounded_draw` is public now that the batch step calls it, so its four marks move with the name.

## Unpinned sites

- `custom_components/heatpump_optimizer/thermal_model.py:660 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:660 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2235 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2244 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2246 CLAMP_DROP*3`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2246 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:3695 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:191 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:192 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:193 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:195 CLAMP_DROP*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:196 CLAMP_DROP*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:196 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:355 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:410 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:423 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:444 CLAMP_DROP*2`: pinned by mutation-autofix

## Null control

D12 matrix, 24 steps of 0.25 h at 4 kW electrical, 0 degC, starts at 40, 54 and 56 degC. "Past" is the highest tank temperature over 55 degC with a 55 degC outlet entered, from any start at or below it:

| store | one zone | two zones | none entered against 200 degC entered |
|---|---|---|---|
| 100 L tank | 0 | 0 | bit-identical |
| 35 L tank, sub-stepped | 0 | 0 | bit-identical |
| combi store | 0 | 0 | bit-identical |
| wood tank as its own store | not a one-zone plant | 0 | bit-identical |
| slab fed direct | not a one-zone plant | 0 | bit-identical |

- With none entered every row passes 56 degC. The batch twin equals the scalar walk bit for bit in all 72 walks.
- Joined tanks, 45 starts (buffer 55 to 69 degC, wood 20 to 54 degC, 3 to 12 kW): in the 15 where less crosses than the pump makes, the pump never leaves the buffer colder than with it off, and never hotter than it started. Before the review's fix 12 of the 15 were colder. In all 45 the pump's heat is in the two tanks or refused to 1e-9 kWh, and the batch twin is bit-identical.
- With a 25 kW fire the shared tank still passes 55 degC with the pump off and on.
- D2-s1-03: a small flow keeps the outlet-driven flux.
- `GOLDEN_MODE=drift` against `origin/main` (`tests/env_drift.py --all`): exit 0, no fixture claimed.

## Figures

The finders' harnesses are not on origin, only their claim, metric and perturbation (`design-input/r12-finding-texts` `f6b271e88e`; the six sections are unchanged from `50a5698172`). These are my own measurements of those metrics, from a scratch probe on the production functions:

| finding | finder's reading | #4905's head | main `b669484abf` | head |
|---|---|---|---|---|
| D2-s1-02, K past the outlet (no offset) | 15.0 | 15.0 | 15.0 | 0 (peak 0.09 K under) |
| D2-s1-03, K of overshoot | 5.0 | 5.0 | 5.0 | 0.0 |
| D2-s1-04, kWh | 2.28 | 2.28 | 0.0 | 0.0 |
| D2-s2-03, relative COP error | 23.6947 % | 0 % | 0 % | 0 % |
| D2-s2-04, K risen from 56 degC | 0.9884 | 30.6 (35 L tank) | 30.6 | 0 (falls 0.14) |
| D17-s1-03, fields of 8 | 4 | 2 | 2 | 0 |

My D2-s2-03 and D2-s2-04 set-ups are not the finder's (its volume and climates are not in the text), so those two compare in sign, not in size.

- New checks: 19 in `tests/features_model.py` and 5 in `tests/features_plan.py`, none in `tests/features.py`, reading their plants from six added `tests/plant_cells.py` cells. Before they were split by seam, the section run against #4905's head: 6 of its first 7 checks red, then it stops on the planner's added argument.
- The coil balance is driven over 120 inputs (5 wood temperatures from below the inlet to 90 degC, 4 draws, 3 tank temperatures, 2 steps); the coupling over 36 (4 offsets, 3 capacity pairs, 3 temperature pairs).
- Seams that charge a store from the pump: `simulate_dhw_step` (already bounded), `combi_dhw_net_kw` (closed here), `single_valve_rates`, the two-zone step and its batch twin (closed here, one function). The unvalved buffer is a pass-through and is not charged.
- `python3 tests/structure.py`: passed; both budgets this change lowers stay below the table it merges with. Nothing raised.
- `python3 tools/audit/archscore/score.py --diff 0437a8e4b4`: `Architecture score: dS +0.0000 NULL`
- `tests/closures.json`: the recordings of `tests/features_model.py` and `tests/features_plan.py`, by `tests/derive_closures.sh --single` on Linux, because both now read `tests/plant_cells.py`.
- `python3 tests/closure.py select`: MODE: SCOPED, 39 scripts.
- Runs at this head, single scripts, each exit 0: `tests/features_model.py` (479 checks), `tests/features_plan.py`, `tests/features.py`, `tests/features_dhw.py`, `tests/features_cycle.py`, `tests/features_surface.py`, `tests/features_inputs.py`, `tests/features_actuation.py`, `tests/entities.py`, `tests/guard_pins.py`, `tests/optimality.py`, `tests/plan_view.py`, `tests/card.mjs`, `tests/card_drift.mjs`, `tests/edge.py`, `tests/validate.py`, and `tests/class_ratchet.py` (P2 33, P7 31, N-staleness 14, each at its recorded count).
- Every script the scope names, `tests/stress.py` (136 checks, whole-solve CPU median 1.004x of its baseline over 54 scenarios) and golden drift included, exited 0 at `5d8cfe4d25`, whose production files of this change are the ones here. The scope's remaining scripts are left to CI at this head.

## Red checks

- `mutation`: the unpinned sites above, each killed by a check of this diff and pinned by `mutation-autofix`. No cheaper detector: `prepr.sh` step 6d already names them before the push.
- `tests / nightly-status`: main's own nightly (run 51476353030, `f9d635d981`), not this branch: `tests/finite_boundary.py`, 1 of 153 (#4481's bounded instant). That script exits 0 at this head, so the next nightly on main is the check of it. No cheaper detector for this diff: it does not touch the stores.
- Inherited with the merged stack, none on a commit of this change: `arch-score / arch-score` (`b1ba6677b1`), `governance / wave-script` (`81a35b0c1a`), `tests / fast (3.14, 3/4)` (`81019ef910`), `tests / fast (3.14, 4/4)` and `tests / mutation-autofix` (`24a62a5fe6`, `ad1ea5dc9a`, `9a8f81897d`). They are earlier commits of #4855, #4907 and #4845; the stack's head `0437a8e4b4` showed only `tests / nightly-status` red when read. No cheaper detector: the reds are other pull requests' history.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
