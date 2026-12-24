Part 2 of `R12-SEAM-plant-shape-F`: the plant model takes its limits from the configured plant (`ADR-R12-004`, in `ADRS.md` on `plan/r12`). It builds five of the group's six findings; the sixth, D2-s2-03, is closed by a reading. Part 1 (#4905) is on main.

- **D2-s1-02.** A hot-water charge into a combi store now keeps both limits of the plain tank step, the pump's maximum outlet and the store's rating, through the same two functions (`outlet_bounded_kw`, `store_step`).
- **D2-s1-03.** One coupling step between joined tanks moves at most what evens out the two tanks. The outlet's lead over the wood tank still drives the flux.
- **D2-s1-04.** The wood coil credits no more than the wood tank holds above the inlet, and the rest stays in the draw. The planner's credited draws take the same bound.
- **D2-s2-04.** The pump charges a buffer behind a mixing valve no hotter than its maximum outlet, one zone or two, and the refused heat is booked. Heat that is not the pump's, a wood fire or a combi store's hot-water side, is not limited by it. The plan's charge ceiling, its ceiling repair, the thermostat's hold and the published store read the same figure (`buffer_charge_max_c`).
- **D17-s1-03.** All eight values of the two-zone page turn Automatic on. The parent had already added the two floor heat losses; the floor-area share and the solar orientation were left.
- **D2-s2-03: not reproduced, closed by the reading.** The one-zone flow curve already reads the house's own coefficient: 0 % at this base, 36.5 % at `1e15e4d4bf~1`, the commit before the parent's fix (#4431). No code here.

**What an install can notice**

- An Automatic install that saved only a floor-area share or a solar orientation becomes two-zone at the update. That is what the option text already says; Off keeps one zone.
- Joined tanks: with the wood tank as warm as the buffer or warmer, the model now moves no heat into it, where the outlet's lead alone used to. This is the bound the finding names. The share learner (`coupling_sample`) is unchanged and still samples such intervals. The estimator's fixture stood in that state (buffer 45, wood 60) and now has the buffer at 62.
- An install that enters no maximum outlet keeps its walk bit for bit, except where D2-s1-02's rating, D2-s1-03 or D2-s1-04 binds.

Alternatives not taken: a third and fourth copy of the outlet clamp in the scalar and batch two-zone steps (the three copies of the tank clamp are one function instead, `tank_charge_rate`); lowering `buffer_max_temp` to the outlet, which would also stop a wood fire; capping the coil only in the walk, which leaves the planner crediting heat the tank does not hold.

The text findings the brief lists: no sentence known to be theirs is changed. This diff rewrites the sentences it makes untrue: two passages of `docs/how-it-works.md` (joined tanks, the charging outlet), one added there for the coil, and one row of `docs/configuration.md`. Their findings stay with their text groups. Lead 8 (the layout editor) was built in #4905.

## Head

`f75908e1ce1db53b10ed235ee9ce3d19d61c373d`, one commit on `afc15947a3a627595f56b2f4f3eedeec9cd107f1` (#4905's head, now on main). `git merge-tree` against `origin/main` `fcaf97616798c9131a3a7b589566bb563748ab0b` is clean.

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/valve_store.py:75 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

Each fix broken by hand at this head, the added sections of `tests/features_model.py` and `tests/features_plan.py`:

- D2-s1-02, the charge unbounded: 3 red. With only the rating dropped: 2 red.
- D2-s1-03, the bound back on the outlet's lead: 2 red.
- D2-s1-04, no bound on the coil: 1 red ("the wood tank loses exactly the heat the coil spares the hot-water tank").
- D2-s2-04, the outlet cap off: 4 red, among them the solved plan.
- D17-s1-03, the two keys removed: 1 red.

Mutants the diff draws (`python3 tools/audit/seat/mutant_run.py --diff`, max 120, run at an earlier commit of this branch and the survivors re-driven after checks were added): every survivor now has a killing check except three equivalents. Two are triaged in the ledger (`outlet_bounded_kw` and `dhw_coil_draw_reduction`, CMP_BOUND). The third lowers the 1e-6 h step floor in `tank_charge_rate` to 1e-7 h, which no caller's step reaches.

Five ledger triages and twenty kill pins named lines this diff removes and are deleted. `_tank_bounded_draw` is public now that the batch step calls it, so its four marks move with the name.

## Unpinned sites

- `custom_components/heatpump_optimizer/optimizer.py:1990 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:657 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:657 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2260 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2269 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2271 CLAMP_DROP*3`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2271 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2954 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2954 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2956 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2961 CLAMP_DROP*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:2961 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:3659 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:4484 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:4814 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:154 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:155 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:156 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:157 CLAMP_DROP*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:158 CLAMP_DROP*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:158 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:284 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:339 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:352 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:373 CLAMP_DROP*2`: pinned by mutation-autofix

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
- With a 25 kW fire the shared tank still passes 55 degC with the pump off and on.
- D2-s1-04: a coil the tank can feed splits the draw exactly as before. D2-s1-03: a small flow keeps the outlet-driven flux.
- `GOLDEN_MODE=drift` against `origin/main` (`tests/env_drift.py --all`): exit 0, no fixture claimed.

## Figures

The finders' harnesses are not on origin, only their claim, metric and perturbation (`design-input/r12-finding-texts` `f6b271e88e`; the six sections are unchanged from `50a5698172`). These are my own measurements of those metrics, from a scratch probe on the production functions:

| finding | finder's reading | base `afc15947a3` | head |
|---|---|---|---|
| D2-s1-02, K past the outlet (no offset) | 15.0 | 15.0 | 0 (peak 0.09 K under) |
| D2-s1-03, K of overshoot | 5.0 | 5.0 | 0.0 |
| D2-s1-04, kWh | 2.28 | 2.28 | 0.0 |
| D2-s2-03, relative COP error | 23.6947 % | 0 % | 0 % |
| D2-s2-04, K risen from 56 degC | 0.9884 | 30.6 (35 L tank) | 0 (falls 0.14) |
| D17-s1-03, fields of 8 | 4 | 2 | 0 |

My D2-s2-03 and D2-s2-04 set-ups are not the finder's (its volume and climates are not in the text), so those two compare in sign, not in size.

- New checks: 17 in `tests/features_model.py` and 5 in `tests/features_plan.py`, none in `tests/features.py`, reading their plants from six added `tests/plant_cells.py` cells. Before they were split by seam, the section run against the unfixed base: 6 of its first 7 checks red, then it stops on the planner's added argument.
- The coil balance is driven over 120 inputs (5 wood temperatures from below the inlet to 90 degC, 4 draws, 3 tank temperatures, 2 steps); the coupling over 36 (4 offsets, 3 capacity pairs, 3 temperature pairs).
- Seams that charge a store from the pump: `simulate_dhw_step` (already bounded), `combi_dhw_net_kw` (closed here), `single_valve_rates`, the two-zone step and its batch twin (closed here, one function). The unvalved buffer is a pass-through and is not charged.
- `python3 tests/structure.py`: passed. `class_excess_loc` 16306 to 16288 and `module_excess_loc` 21452 to 21443, re-recorded downwards; nothing raised.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`
- `dev/audit/config/scopes.json` takes the lines of `69b4891c` unchanged (`tools/release/**` moves out of D5 s2), because the new checks took D5 s2 to 4528 units of 4500.
- `python3 tests/closure.py select`: MODE: SCOPED, 39 scripts.
- Runs, as single scripts, each exit 0. At this head: `tests/entities.py`, `tests/stress.py` (alone on the host; whole-solve CPU median 1.003x of its baseline over 54 scenarios), `tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/harness_headers.py`, `tests/structure.py`.
- At `aad6352576`, from which this head differs only in removed ledger pins and the `scopes.json` lines: `tests/features.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_dhw.py`, `tests/typing_ruler.py`.
- At `7bed329004`, whose production code and docs are byte-identical to this head's: `tests/env_drift.py --all` (drift mode, in place of `tests/golden.py`), `tests/optimality.py`, `tests/edge.py`, `tests/backtest.py`, `tests/boost_drift_replay.py`, `tests/card.mjs`, and the other scripts the scope names but one: `tests/card_drift.mjs` ran on this branch's first commit, and no card file changes.

## Red checks

- `mutation`: the unpinned sites above, each killed by a check of this diff and pinned by `mutation-autofix`. No cheaper detector: `prepr.sh` step 6d already names them before the push.
- `tests / closures`: UNDER-SCOPED, `tests/plants.py` now reads `tests/plant_cells.py`; `closures-autofix` re-derives it. `prepr.sh` step 6d already names it before the push.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
