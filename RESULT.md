VERDICT: BLOCKED (repair made and measured; one of 615 self-test checks is red and needs a ruling)

# fix-r12-archscore-c15-memo

Head measured: 7b93bf2fde2bdc9697a111ba8bb666a0799e5691, base 2c2573aae300af1034f8486210f57f7fe40d44b0. No budget raised.

## Cause
Not the memo's key. `propagate` read each function once for all its callers. `_await_off_loop(hass, fn, *args)` forwards every off-loop job, so each job was handed the arguments of every other. The memo then held one context per state of that growing set, in every call below.

## Repair
`Engine._propagate` keeps one environment per function and the callables it was handed (`_handed_callables`). The memo and its key are unchanged. No cap, timeout or list of names.

## D2 and 0b8e18b7 (hub_solve_writes, one process, nothing else running)
| tree | value | wall | peak RSS | old tool |
|---|---|---|---|---|
| D2 1f34d55233 | 4 | 24.0 s | 428 MB | MemoryError at 4 GB (09e68accbc, not re-run to its end here) |
| 0b8e18b7 | 4 | 20.0 s | 406 MB | MemoryError at 4 GB (same) |

With other jobs running on the box, D2 took between 21.7 s and 129.3 s. Its details are identical under hash seeds 0, 1 and 2.

Writers on D2, all in `ThermalParameters.from_config`:
- `thermal_model.py:1217 _current_state.charge_offset_dhw_k`
- `thermal_model.py:1217 _current_state.charge_offset_space_k`
- `thermal_model.py:1217 _thermal_params.charge_offset_dhw_k`
- `thermal_model.py:1217 _thermal_params.charge_offset_space_k`

On 0b8e18b7 the same four, at line 1207.

**These four look like false reads, so D2's score should not be judged on them.** The line stores on `params = cls(**values)`, a new object. The engine evaluates `cls(**values)` to the items of `values`. A synthetic class method of that form reads 1 on both the old and the new tool, and 0 when the class is named instead of `cls`. This defect is older than this change and is not repaired here; ABOUT.md states it. Carry: r12-archscore-c15-memo

## Oracle
| input | result |
|---|---|
| main 381da76e7e, v11.0.0, batch D1 32ae616ba0: every key of `vector.measure` | identical |
| the same three: hub_solve_writes with all its details | identical |
| self-test `tests/arch_score.py`, full | 614 of 615 pass; red: `rt_11_params_kwargs_bag` is recorded WORSENS and now reads NULL |
| `tests/arch_score_head.py` | 18 of 18 pass |

The scores were not computed separately: they are a function of these vectors.

## Self-test case (`hub_forwarders`, 12 checks)
On the old tool 5 fail: four forwarders read a write nobody makes, and the contexts grow 44 to 560 from 8 to 32 jobs. On the new tool all 12 pass, 16 to 64. Hand mutants of the added lines: 5 were applied and all are killed (one by a crash); 3 more did not apply and prove nothing; a comment-only edit stays green. `mutant_run.py --list` draws 44 mutants, which were not run: owed before the handoff.

## Rules tried that keep attempt 11 as recorded (77)
| split only | D2 |
|---|---|
| functions with `*args` | no answer in 200 s |
| functions with `*args` or `**kw` | no answer in 280 s |
| functions that splat into a call | no answer in 280 s |
| arguments that are nothing but callables | no answer in 280 s |
| all but one named function (`simulate_step`, `_copy_state_with` or `_simulate_step_two_zone`) | ends, value 4, but it is a list of names |

These ran three or four at a time.
The memo without object attributes was tried first: it read 4 on main instead of 0 and did not end on D2.

## Gate
Scoped: 5 scripts. `tests/structure.py`, class_ratchet and doc_claims pass. entities: passes too (3340 checks).
prepr, the body and a handoff ref were not made, because of the question in BLOCKED.md.

A nested `def` handed a callable is still read once for all its callers.
