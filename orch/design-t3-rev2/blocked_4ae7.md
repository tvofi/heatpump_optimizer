Question: the approved design's D9 stop has fired. On the owner-away replay the head reads cpu_ratio 986.3, against 609.6 at base and the 802.1 budget. The design `1c412a80` (Evidence, Cost) says a median over budget stops for a design revision (its alternative 1: drop `_co_optimize`'s coil replan on descended arms), never a raise. Should the designer revise, or does the orchestrator want the three-draw medians first? Separately: if the fix keeps this shape, may `module_excess_loc` be raised by 14, from 21597 to 21611? The raise needs the owner's confirmation before it is pushed, so the code at handoff/r11-zero-power-builds-t3 does not include it.

## D9, the stop that fired

Command, run once each at base 448d4ad113 (a detached worktree) and at the head, concurrently on a 4-core container that was also running two mutation probes:

`PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json`

| tree | cpu_ratio | seconds | loop_cpu_ratio | ref_ms |
|---|---|---|---|---|
| base | 609.5964 | 1397.5 | 0.1706 | 30.61 |
| head | 986.3379 | 2115.3 | 0.2245 | 33.84 |

The budgets are COST_BUDGETS in tests/replay.py: cpu_ratio 802.1454 and loop_cpu_ratio 0.2275.

These are single draws, not the design's interleaved three-draw medians. A replay draw costs 23-35 minutes here. The head is +62% on cpu_ratio and +51% on wall seconds, so the head reads over budget well outside what one draw's noise explains. The fixture enables `dhw_wood_coil_enabled`, so every cycle runs the descended self-pricing rounds: up to 3 rounds for loop A, plus loop B when a candidate is adopted.

## The ratchet


Seat: fixer-r11-zero-power-builds-t3, base origin/main `448d4ad113fb51cbe2f724f69d3194282d7a5e78`, code head `3cc86564406516b0ba16b724ed589576ff18e2d9 (handoff/r11-zero-power-builds-t3)`.

Refusing command: `python3 tests/structure.py`. Its last lines:

```
FAIL module_excess_loc 21611 > 21597 (+14)
  A budget is also BREACHED above, so --record would refuse this table
1 STRUCTURE BUDGET(S) BREACHED
```

The 14 lines are new functionality that the approved design `1c412a80` and its review `1c34794d` require. On a coil, a descended arm ships its own last self-priced round (`_self_priced_rounds`). An adopted priced-switch candidate re-prices itself with its ban held, and it ships only where it still ranks lower (`_self_priced_descent`, review note loopB-no-recompare). The production diff was +60 before any payment.

## Payments

Taken (34 lines, archscore `dS +0.0000 NULL` before and after):
- The orphaned comment on the removed `_MULTI_START_SOLVES`: 11 lines.
- Two dead locals in `_optimize_space_only`: 2 lines.
- The single-use `_space_breach_due` forwarder, inlined at its one caller: 21 lines.
- The fix's own code compacted, with the separate `_switch_ban` helper dropped: 12 lines.

Considered and not taken:
- Inline `_bought_back`, `_fd_divide` or `_cap_tighten_starts` (about 24 lines). Each anchors rows in tests/mutation_ledger/killed_by, so inlining orphans those pins and does not improve the code.
- Merge `_self_priced_rounds` with the all-off loop in `_published_walk` (about 8 lines). The all-off arm's build site moves away from `_published_walk`, which T1-T7 key on to tell the all-off build apart, so it weakens those rows. T3's flip spy would also start flipping the descended arm.
- Drop the adopted-candidate re-pricing (loop B). This deletes behaviour that the design requires.

If the answer is yes, the raise is `python3 tests/structure.py --record --allow-regression="<reason>"`, with the reason in the commit, and the PR then takes the owner's approving review under budget-raise-gate.

## State at this stop (what is done, so a resumer starts from here)

- The code head (above) carries the design's shape, with T3 and the features_model.py P1 checks green under both numpy dispatches. Commands, each run plain and with BLOCKED.md `6d20f7c8`'s `NPY_DISABLE_CPU_FEATURES`:
  - `PYTHONPATH=tests/hastub python3 tests/features_plan.py` reads `ALL 326 FEATURE CHECKS (PLAN SEAM) PASSED` both ways.
  - `PYTHONPATH=tests/hastub python3 tests/features_model.py` reads `ALL 185 FEATURE CHECKS (MODEL SEAM) PASSED` both ways.
- At base with AVX512 dispatch off, T3 and P1 read 1.1728 K / 0.009930 kW, FAIL. At the head they read 0.0000 K / 0.000000 kW.
- Mutation proofs: `PROOF` at optimizer.py:2183 LINE_REVERT and at :490 LINE_REVERT, each killed by tests/features_plan.py, green on the head and on an inert edit.
- `env_drift.py --all origin/main` reports NO UNCLAIMED DRIFT. The only fixture that moves is `wood_coil`, a may-drift fixture, so no claim-file change is owed.
- Not run: scoped `prepr.sh`. The body is published so the PR can carry the stop, and it marks every unrun step.

## The return refusal (why there is no handoff-body)

`bash tools/audit/seat/body_push.sh r11-zero-power-builds-t3 BODY.md` at code tip `3cc8656440`. The carry, privacy, figures and pr-body checks were repaired. Its last lines:

```
review_packet: REFUSE structure: tests/structure.py refuses the head merged with main: message: main's history keeps it and never a pull-request body.
review-packet handoff: R11-ZERO-POWER-BUILDS-T3 at 3cc865644065, 0 live, 0 dispatched carries, 1 refused
body_push: the review packet refuses this head at the handoff (above); answer each, push the code, then the body
body_push: REFUSED REVIEW-PACKET
```

This is the module_excess_loc question above, so the body cannot repair it. The refused body is kept at handoff-wip/r11-zero-power-builds-t3-body `476bf01070`, and a resumer re-runs body_push.sh with it once the raise or a revision lands. The code tip `3cc8656440` adds only the deletion of two stale mutation-ledger pins (`_co_optimize` CMP_BOUND 674746fd, `_published_walk` GUARD_OFF 255b914a) on top of the measured `efdd62c410`, as ci_predict asked.
