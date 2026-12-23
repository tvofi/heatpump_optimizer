Fix review: blocked 216040cbe4005c3c03960dc71c2ab1474e68ddb9 class-open: optimizer.py:6086 and optimizer.py:1992 combi_dhw_net_series without the compressor's level; thermal_model.py:2678 dhw_cap_per_cop_kw without the COP floor

First review round of #4859: the PR's whole patch, merge base `e24da1b7f0`. The laws themselves hold under every attack made. Three seams of the set the body claims are not on them, the head conflicts with main, and the step growth put to the owner turns main red on the merge push.

pending-ci: gate. Its red at this head says only that run 51347369740 was still being judged. `mutation-pins` lanes 6 to 12 had not concluded when last read.

## Block

1. **The combi hot-water series the solver is scored on is derated at the hot-water draw alone, while the walk derates it at space plus hot water. New at this head.** The body says the factor is read at the compressor's level and "both walks pass it". `combi_dhw_net_series` takes no level, and `optimizer.py:6086` calls it after the space plan exists. `simulate_trajectory_with_dhw` passes `level_kw=sp_i + dw_i`.

   Real `HeatPumpOptimizer` solves, combi 300 L, valve manual, 24 h, derate 0.3. The gap is the objective's buffer against the published walk of the same plan:

   | case | two-leg steps of 96 | largest gap, K | net heat overstated, kWh |
   |---|---|---|---|
   | one zone, typical/cold | 33 | 6.950 | 4.14 |
   | two zones, typical/cold | 47 | 4.632 | 3.50 |
   | one zone, extreme/cold | 23 | 5.377 | 3.12 |
   | one zone, shoulder | 17 | 1.254 | 0.51 |
   | one zone, narrow/mild | 24 | 6.688 | 3.67 |

   Null controls: 0 at derate 0 at both ends, and 0 at derate 0.3 at the merge base. The series sets `objective_value`, which ranks the descent arms and the valve schedule candidate and is published. Published temperatures and cost come from the walk and are right. No flipped choice was observed. On a copy, giving the function a `level_kw` and passing `heat + dhw` at 6086 takes the gap to 0.000 K in all seven cells run at the head, moves `objective_value` (124.87 to 127.53 in the first case), and keeps `features_model.py` at 381 ok.

   `optimizer.py:1992`, the series the space descent searches against, omits the level too. There the space draw is the unknown, so it is not a pass-through; read, not measured. The body's carry names the hot-water planner only.

   Owed: the level at 6086 with a check that fails without it, and 1992 closed or named in the body as residue with its reason.
   Carry: dismissed: owed inside this pull request before it merges

2. **The hot-water taper's cap is not floored.** The body says forward law and inverse are "floored alike" everywhere. `dhw_cap_per_cop_kw` calls `heat_per_cop_kw(params, max_power)` without the COP. Derate 0.3, COP 1.2, 3 kW, outlet 55, charge offset 5, tank 50, where the taper fraction is exactly 1.0 and should take nothing: `dhw_heat_kw` gives 2.52 kW, `delivered_heat_kw` 3.00, a delivered COP of 0.84. Inside the taper it is low by the same factor. It needs a maximum outlet set (default none), a derate, and a hot-water COP under 1/(1 - derate): at nominal COP 3.5 and derate 0.3, 55 C water at -8 C outdoors or colder. The merge base gives the same number here, so the seam is left behind, not introduced. The finder's harness sets no outlet and cannot see it. On a copy, handing the COP through at the function and its three callers restores 3.00 kW, leaves all 288288 outputs compared at derate 0 bit-identical, and keeps `features_model.py` at 381 ok. No existing check fails without it.
   Carry: dismissed: owed inside this pull request before it merges

3. **The head conflicts with main `ed93672c04` in `tests/wood_advisor.py`** (`git merge-tree`, one region: `3a69b0b88d` and this PR both append checks). The batch tip `85a2eff633` holds both sides, but this head is not in it, only `486518d0f1` is. Both sides are to be kept.
   Carry: dismissed: owed inside this pull request before it merges

4. **`tests/stress.py` would turn main red on the merge push, and that needs the owner's ruling first.** Two of the body's six rows re-derived with the script's own meter, exact to the step: `summer/1z/dhw` 210616 to 434104 (2.06x), `summer/2z/dhw` 80440 to 154936 (1.93x), against a limit of 1.80x on an unchanged plan. With the ceiling law off both read the base count, and the plans are bit-identical. The pull-request lane skips `stress.py`; a push that touches production runs it against the parent. The body puts the choice to tvofi, and no answer was in the packet of this review.
   Carry: dismissed: the choice is already put to the owner in the body

## Findings

- `tests / fast (3.14, 3/4)` is red at this head on `class_ratchet.py`, swallowed-failure 56 against 54. Not this PR's: the merge base has the same two seams, from #4860, and main's current enumerator reads 54 on this tree. Merging main clears it.
  Carry: dismissed: inherited from main and cleared there
- A stored COP map with a cell above Carnot is dropped at load with no message: the user sees the refusal only on the next save. The body names the fallback, not the silence. By reading, the learned COP scale restarts as well.
  Carry: dismissed: the documented fallback of any refused map, a message is an addition
- The supply ceiling is not strict for a light slab tightly coupled to the room: one case of slab mass 0.88 and transfer 3.3 reaches 65.4 C under a 55 C ceiling, against 99.1 C at the merge base. A random search passed it in 24 of 20000 one-zone and 12 of 20000 two-zone cells, none at default masses. It is the step's older ringing, reduced here; the body's "held at the ceiling" is stronger than that.
  Carry: dismissed: older integration ringing that this change reduces, on masses no default setup has
- `docs/how-it-works.md` says the plan prices each step at the combined draw. The hot-water planner prices at its own, as the body's own carry says.
  Carry: dismissed: a wording note for this pull request's next push
- `flow_meter.cop_evidence` compares metered heat with the COP before the derate, and `coordinator.py:9058` records a commanded draw's heat without it. Both are the same at the merge base, and the body's census reads only calls of the inverses.
  Carry: dismissed: unchanged by this diff and measured only at function level

## Evidence

- Finders' harnesses, unmodified, sha1 as the body states, merge base then this head: `ec_energy.py` 9.499e-01 to 1.895e-14 kWh and 2.7297 to 0.0000 K; `mb_combi_floor.py` 2702 to 75 violations, margin -162.1897 to -0.1222 K; `mb_direct_ceiling.py` 1356 to 0, valved 0 at both; `m2_copcarnot_map_admits.py` typo accepted 1 to 0, 127 to 0, the documented map accepted at both; `m2_priced_bothstep.py --partload 0.3` 0.0719 to 0.0819 down to 0; `M8-C_physics_money_agreement.py` 6, 7, 12 to 0, 0, 12, derate 0 null at 0. All as the body states. `m2_copcarnot_partload_floor.py` least delivered COP 1.000000 at head.
- Reviewer's mutants on copies of the head, checks of `features_model.py` that fail: `derated_cop` bare 5, `direct_excess_kw` zero 10, `combi_net_floored_kw` off 8, coil excess off 2, Carnot guard off 2, an inert comment 0.
- Scalar against batch: 648 plant cells and six further seeds, difference exactly 0. The ceiling's skip certificate: 15960 cells with the law forced on, no difference. Energy balance over 63645 cells within 4e-13 kWh, refused heat removed once. Round trip of the inverses: 295000 points, worst 1.1e-13.
- Published prices equal the booked heat at the combined level at derate 0 and 0.3; short lists and missing values do not raise.
- Entities: the 13 binary sensors and buttons keep unique_id, translation key and entity id. The new translation key is in all six languages.
- Goldens, claim files, `VERSION`, the manifest and the release notes are untouched. All four structure budgets that move go down, and `structure.py` passes. The two re-keyed equivalence records still describe equivalent mutants.
- Each merge on the first-parent chain back to `630bc04028` equals git's own automatic merge.
- At this head: `features_model.py` 381 ok, `wood_advisor.py` 29 ok.
- Not run here: the full stress sweep, `features.py`, `entities.py`, `env_drift.py --all`, `arch_score.py`, the mutation table, and the other four step rows. The architecture score and the 1.012 call ratio of the body are not re-derived. The reading of the diff and the probes were done by helper sessions of this seat, on its attack list.
