COMPLETE: the joined tree meets every size limit. No raise has to be judged.

# brc-structure-pay

Code: `handoff-wip/r12-brc-structure-pay` at 2021c46d9f, two commits on cef71798ff.
The merge of a5c8231e20 on cef71798ff conflicts in `tests/features_dhw.py` and `tests/features_plan.py`, so the pushed branch stands on cef71798ff alone, as the brief says. The production files merge cleanly, so the payment was measured and proved on a local join: cef71798ff, plus the production part of a5c8231e20, with and without the payment. That join is not pushed. Whoever joins has to settle the two test files.

## Size

| metric | cap | cef71798ff | joined, before | joined, after |
|---|---|---|---|---|
| class_excess_loc | 14013 | 14013 | **14016** | 14010 |
| module_excess_loc | 16693 | 16693 | **16696** | 16690 |

All other metrics are at or under their caps. No budget file was touched. 3 lines are now free in each of the two metrics.
Architecture score (`score.py --delta`, joined before to after): dS 0, no metric rises, verdict NULL.

## Commits

| commit | what |
|---|---|
| e3963cdb9c | `zone_physics.py`: the signature function of the horizon cache key is typed. Same key, same number of lines. Typing errors 2 to 0 |
| 2021c46d9f | `dhw_planner.py`, `_plan_dhw_cheapest_first`: the rule "no charge can reach this step, move on" stood there twice with the same two statements. With no candidate the loop runs zero times and the second place does the same. The first copy goes, 6 lines, and with it its triage row, which already called it equivalent |

## The three reds from the notes

- **Typing**: both errors were calls of one untyped lambda in `horizon_ops`. Repaired in e3963cdb9c; the typing ruler passes on that commit.
- **Set-up page** (`tests/config_flow_steps.py`): reproduced on ff56539147, 2 of 1445 checks red. On cef71798ff it is already repaired, 1445 of 1445 pass, so nothing was written. The field was `dhw_combi_tank_type`: it was listed among the fields whose absence means something else than their default, but the program reads its absence as the default. `config_flow.py` is byte for byte the one of d9d55b586e. It holds for every field of that kind: the test derives the whole list and compares it both ways.
- **guard_pins**: the IndexError reproduces on ff56539147. A pin replaces `uncoupled_dhw_tracks` and reads its tenth argument, which is no longer passed there. On cef71798ff it is gone, 1094 of 1094 pass.

## Proof that no plan moved

Joined tree before and after, 18 scenarios: every number of the result compared bit for bit (1570 to 2198 floats each), with the same evaluations, solver calls and simulated steps. All 18 are equal.

- Separate tank: summer and winter, one and two zones; fuse cap; a step pinned off; a cold tank; a cold tank under a 1.2 kW cap.
- Slab house, radiator house, space heating only.
- Layered, uniform and tank in tank, each with one and two zones; layered with a cold tank under a 1.2 kW cap.
- The removed lines did run: 4, 2 and 2 times in the three cold-tank scenarios, and the remaining place took over exactly as many. In the other 15 they never ran, so those show only that nothing else moved.
- Null control: the same scenario with a COP scale of 1.0001 gives another result, so the comparison can see a change.
- `tests/stress.py` has no combi scenario in its list. The combi and cold-tank ones use its `build_case` with a store configuration of this seat. Layered and tank in tank gave the same plan as each other in both zone counts, with these settings.

| script | joined before | joined after | pushed branch |
|---|---|---|---|
| tests/features_model.py | 1186 pass | 1186 pass | 1186 pass |
| tests/physics_metamorphic.py | 38 pass | 38 pass | not run |
| tests/guard_pins.py, joined version of the file | 1 red | the same 1 red | 1094 pass (own version) |

The mutation pin of the guard that stays (`GUARD_OFF 4d962260`) was driven again and is still killed by `tests/guard_pins.py`.

## What is left, for others

1. **A red that a5c8231e20 brings itself.** Pin `5b123e9e step at p_dhw_max - 1e-6 is full` in `tests/guard_pins.py` is red on a5c8231e20 alone and on the join, with or without the payment. Probable cause, read and not run: the new step that takes back a charge which did not help also takes back the top-up of 2e-6 kW that the pin expects. It belongs to the hot-water seat.
   Carry: r12-cloud-brc-hotwater
2. **The mutation ledger of cef71798ff has one orphan**: `simulate_nzone RETURN_DEL 52aa7d43`. Until it is gone `tests/mutation_table.py` refuses to run. ff56539147 repairs it and applies cleanly on 2021c46d9f; with it the ledger agrees with the inventory. Not put on this branch.
   Carry: r12-cloud-brc-ckpt2
3. **Unpinned sites**: 174 there. The typed `sig` has a return statement that the lambda had not, so one of them is probably new from e3963cdb9c. The pin run should drive it.
   Carry: r12-cloud-brc-ckpt2

Not run: the full gate, `tests/stress.py` as a whole, and the two test files that conflict. The four functions other seats repair were not touched.
