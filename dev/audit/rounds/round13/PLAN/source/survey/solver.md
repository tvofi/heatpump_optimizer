# Seam: solver, hot water planning, money

Code read at 080843615d9. 50 findings: 49 keep, 1 merge, 0 done, 0 refuse. No merge since 9b111749abb cures one.
PR 5045 and 5058 made one simulated step cheaper; the D9 and D15 CPU figures must be measured again before any CPU work.
Line numbers are `optimizer.py` unless named. Sizes are my judgement from reading; nothing was run.

## Mechanisms that cure several findings

**one-descent-stage** (D0-s1-71, D0-s1-73, D0-s1-74). Owner: optimizer, `_descend`. Size M.
Both solve paths call one function that clips the starts to the bounds, descends on a smoothed objective and then on the exact one. What is smoothed (comfort corner, peak hinge, group floor price, starts, switches) is one small record handed to the objective; today it is the string `descent` plus `_breach_width_k` and `_floor_l1_scale` written on the optimizer (1582, 1601).
Closes by construction: a smoothing present on one path and missing on the other. Files: optimizer, tests/optimality.
Before: one-objective-row. Roster: R12-SIMPLIFY-P08's rest ("one continuation"), R12-SEAM-solver-objective.
Harm: more descents on two-zone houses with hot water and on every peak tariff house; the 6 h loop on plain/winter_extreme paid 2.29 SEK more to remove a 0.002 K-step breach.

**one-objective-row** (D7-s2-72, D2-s3-74). Owner: `_solve_objectives` (5181). Size M.
The scalar objective becomes row 0 of `objective_batch`, as it already is with zone groups (5232). The peak tie gap in tariff (1061, 1086) is then corrected in the one form left.
Closes: every scalar/batch divergence of the objective. The gap law itself is a plain repair. Files: optimizer, tariff, slot_drivers, fd_gradient callers.
Before: nothing but the CPU reading. Roster: R12-SEAM-solver-objective (none names it).
Harm: a one-row batch costs more than the scalar call (tariff.py says so); measure on a one-zone house without hot water. Plans move on houses with an upper floor slab.

**solve-returns-one-record** (D1-s3-85 with D14-s2-72, D1-s3-88, D2-s3-76, D7-s4-03). Owner: optimizer, `_Solved`/`_played_plan`. Size M.
A space solve returns plan, status, score, availability, hot-water requirement, walk and end state as one frozen record; both paths publish from that walk. `_space_avail` and `_dhw_requirement` stop being attributes that each stage must save and restore.
Closes: stale state after a discarded candidate; an end state from another schedule than the walk. Files: optimizer, duty_legs callers, topology (only `GapProbe` of D7-s4-03).
Before: none; do it before any work on the arms. Roster: none. Harm: none expected to plans; D2-s3-76 changes the saving shown where a pump approach is learned.

**candidates-by-score** (D0-s1-02, D0-s1-72, D0-s2-71, D0-s2-72). Owner: optimizer, `_best_runs` and the start lists. Size L.
One list of candidates (starts, run masks, the below-floor-off plan, valve holds from prices alone), scored in one batch, and the stage refines the best ones while the work meter allows; no fixed two. Every candidate is judged by the same exact objective, so an added one cannot make the plan's score worse.
Does not close its class: a local search can always miss a basin. It closes "a candidate type was never offered" for these four.
Before: one-descent-stage and resolve-from-incumbent, which must pay for it. Roster: R13-HOT-WATER-STEP ("the solver's starts"), R12-SEAM-solver-objective part 2.
Harm: CPU on on/off pumps and priced starts. Worth little money (D0-s1-02 realised under 0.01 SEK a day); I would do 72 and s2-71 and accept the rest if CPU is short.

**resolve-from-incumbent** (D9-s1-03, D9-s1-77, D15-s3-77). Owner: optimizer (`_lowest_arm`, `_repair_throttled_buffer_caps`) with work.py. Size M.
A re-solve after a changed bound (cap repair, hold candidate, pin release) descends from the plan in hand and one price-ranked start, not from the whole start set. The single arms reuse the two descents `_BOTH` has already run (285-313) instead of running them again.
Closes: an outer loop multiplying whole solves. Files: optimizer, work.
Before: stress-from-matrix, or the gain and a later loss are invisible. Roster: R12-SEAM-solver-objective (#4590 rest), R12-SIMPLIFY-P09 rest (`_Descents` memos).
Harm: small hot tanks behind a valve and wood coil houses can lose a better basin; compare the exact score, both arms.

**one-stored-heat-price** (D0-s3-71, D0-s3-72). Owner: heat_price (holds `tank_span_per_cop` already). Size M.
One function prices an end state: caps, buffer survival, COP over the span, part load, source cap, refill price not under 0. `_terminal_cost` and `_deferred_energy_cost` both call it, the second for two end states.
Closes: plan and published saving valuing the same heat differently. Files: optimizer, heat_price.
Before: one-objective-row (then only the batch form calls it). Roster: R12-SEAM-solver-tank-credit, and #4658 of solver-objective, whose first design failed two backtests: keep the price level out of this change.
Harm: large store behind a valve, in summer: the saving falls; on days with 6 h or more of negative price the plan fills the house more.

**pins-one-owner** (D17-s3-01, D7-s4-04). Owner: manual_plan. Size M.
A pin row becomes a type with `off_at`, `on_at`, `release_for(breach)`; the release frees the run-up a breach needs, latest steps first, and re-checks, not the whole block. The run-up is found from the walk (release back in growing pieces), not the finder's 12 steps, which fits one house only.
Closes: the private rule read in seven places. Files: manual_plan, optimizer (2347, 2429, 4601, 5067-5158), dhw_planner 1426.
Before: resolve-from-incumbent (more release rounds). Roster: none. Harm: slow floor heating needs the longest run-up; hot water pins use the same function and a tank needs its own.

**tibber-one-client** (D12-s2-03, D10-s1-02, D1-s3-71). Owner: new module `tibber.py`. Size M.
One function posts a query and returns ok, refused, unreachable or malformed (401, 403, or UNAUTHENTICATED on 200 and 400); setup and the cycle both use it. One checked walk of the answer picks the first home with a subscription, and setup refuses an account with none.
Closes: two readings of one refusal; an unchecked level in the payload. Files: tibber, price_model (682, 780, 845-885, 1008, 1035-1087), config_flow (417-452).
Before: none. Roster: none. Harm: an account with two subscribed homes still gets the first: name the home in the form. Tibber's live refusal was not observed; a 200 with errors that is not UNAUTHENTICATED must stay an outage.

**number-door** (D7-s3-77, D7-s3-78, D2-s2-73). Owner: const (`finite_float`, `typed_number`). Size M, wide and shallow.
Named sites call the owner; a check lists new bare `isinstance(x, (int, float))`. Closes with the check, not without. Before: none. Roster: none.
Harm: a store that holds `true` as a number loads as missing. Low value: run beside others.

**one-commit-check** (D1-s1-01, D1-s1-73). Owner: solve_pipeline. Size S/M.
Every await of a cycle goes through one helper that returns only if the entry is live and the mode is the one it began in; `end_solve` clears the trailing refresh only if the fixed mode's action was adopted.
Closes: an unguarded await, if the effects are reachable only through the helper. Files: solve_pipeline, solve_gate 302, coordinator 7901. Before: none. Roster: none; shares lines with R13-HOTFIX-LIVE-1. Harm: one extra refresh after a mode change.

**period-close** (D14-s3-71, D14-s1-73). Owner: tariff.PeakTracker. Size S.
`billing_statements(when)` closes the open window by the clock itself, so call order no longer matters; `observe` ignores a sample of an earlier month. Closes: both. Files: tariff, coordinator 7395. Before: none. Roster: none.
Harm: after a clock that stood wrongly ahead, samples are ignored until the month catches up: accept a step back if the stored month is ahead of now by more than the open window.

**drift-by-lead** (D15-s2-04, D15-s2-05). Owner: accuracy. Size M.
The alarm reads signed errors of promises made hours ahead (the 24 h class), each day judged on that day's promises alone. `lead_pending` has the pairs; only the absolute error is kept today (accuracy 296).
Closes: both. Files: accuracy, snapshots, coordinator 6703, docs/how-it-works. Before: none. Roster: none.
Harm: weather forecast error enters at a long lead, so a well-modelled house in changeable weather could get a false rollback: replay the promise on measured weather before judging.

## Single repairs (one finding each)

| mech | owner and change | size | harm or note |
|---|---|---|---|
| comfort-in-money (D2-s3-01) | currency: one reference price per currency multiplies the comfort terms and the default start price; not the day's own prices, or comfort would get dearer on dear days | M | `money_scale` cannot serve: EUR and SEK are both 1. Every non-SEK house changes plan; release note |
| one-reference-house (D12-s2-01) | optimizer 1081 and dhw_planner 363: one thermostat walk with room and tank under one pump limit, started where that pump can be | M | changes the saving of undersized pumps only; null on a house the pump holds. tank-credit group |
| one-tank-charge (D2-s1-72) | thermal_model: one charge function (COP, outlet bound, share below), walked once per hot-water plan and given to the batch | M | combi stores only; part load makes it depend on the row's level. R13-HOT-WATER-STEP |
| hot-water-min-run (D9-s1-76) | dhw_planner 1889: refresh the reference only as far as the next test needs it | S | no plan may change, bit for bit. R13-HOT-WATER-STEP may delete this stage: then no repair |
| hybrid-dhw-plan (D17-s1-01) | hybrid_source: one predicate "the source makes the hot water now" read by planner, arbiter and baseline | M | a source that stops must give the tank back within a cycle; disinfection needs an owner |
| wood-probe-read (D8-s1-03) | the advisor reads the probes itself; `state.wood_tank_temperature` stays the two-tank model's | S | do not fill the state: the solve would count the heat twice |
| fee-piecewise (D2-s3-77) | ledger: mean fee over the bought part of each piece | S | needs four rare things at once |
| background-by-cost (D9-s1-04) | solve_gate.admit_background weighs the main solve's work, not its minutes | S | fewer price tiles on slow machines; tiles are off by default |
| gate-lives-with-coordinator (D14-s2-71) | the gate is an attribute of the coordinator; delete `_GATES` | S | test doubles use `gate_for` |
| price-row-once (D2-s3-71) | entity_rows keeps one row per start | S | raw_* wins over today |
| sigma-unsigned (D2-s3-72) | price_model 377: size of the level | S | no plan changes today |
| stress-from-matrix (D9-s3-01) | tests: the sweep takes one plant per solve shape from generality_matrix | M | gate time against R13-OWNER-CI-TIME; go first |
| flat-price-one-test (D8-s1-75) | one local `cheap` mask in classify_space_steps | S | text shown only |
| valve-one-reason (D7-s3-09); constant-one-owner (D14-s1-02) | delete two branches of recommend_target; import the prefix and the two channel names | S | two sentences vanish; Tibber's URL goes with its client |
| log-latch (D1-s3-02); stub-statement (D10-s3-71) | two calls through log_held; the quality_scale comment names scipy-stubs and doc_claims checks it | S | none |

## Facts or rules with two owners

- Comfort-corner smoothing: 1575 and 1592, chosen at about 5355, absent at 261.
- The objective: scalar 5223, batch 5267. Peak top-k: tariff 1061 and 1086.
- Value of heat left at the end: 3734 and 5703. End state: the walk, and `_replay_end_state` 5988.
- Heat of a hot-water charge into the lower store: 1705-1714 and thermal_model 3595-3605.
- Start lists: 1983 and 2028, with the same fractions written twice. Clipping to bounds: 4887, 5346, nowhere for the rest.
- Cheap price: 2249 and 2252; also 4958 (p40) and sysid 1572, which are other questions and may stay.
- Tibber's refusal: price_model 1035 and config_flow 442. Its URL: price_model 682 and config_flow 417.
- "Wood tank is readable": wood_fuel 166 and coordinator 4334. Hot-water pump limit: the plan's bounds, and none in dhw_planner 363.

## Refactorings worth doing without a finding
1. One objective form. Deleted: the scalar body, `_comfort_terms`, the scalar closure in `_terminal_cost`, the scalar capacity and `peak_cost_smooth`, the two-zone half of `zone_scores`.
2. One solve record, one walk. Deleted: `_replay_end_state`, `_arm_state` and the save/restore pairs, `_solve_space_only`'s own frame (the space-only solve is the hot-water solve with no hot water), the untyped `reported` dict.
3. Smoothing as a record. Deleted: one of the two continuations, both mutable attributes, the meaning "relaxed" that now also switches off the learned approach and turns on the peak hinge.

## Order of the known works
1. stress-from-matrix, then a CPU reading at main.
2. R12-SEAM-solver-tank-credit: its two defects are in the code (heat_price 52, optimizer 1081). Close it; its left-over hot-water miss goes to R13-HOT-WATER-STEP.
3. R12-SIMPLIFY-P11: every carry says implemented. Check its removal list once and close.
4. one-objective-row and solve-returns-one-record, then R12-SIMPLIFY-P08 and P09 rests in one branch: `walk_to_shortfall` (dhw_charges 437), the second continuation, `_Descents` (1543), `_cop_column` (dhw_charges 285). They delete lines every later work would edit.
5. R12-ONE-ENGINE-CPU with resolve-from-incumbent: cost per step times number of descents; each hides the other if measured apart.
6. R12-SEAM-solver-objective's rest: one-stored-heat-price, comfort-in-money, one-descent-stage. Plans move here, once, on a cheap solve.
7. R13-HOT-WATER-STEP with one-tank-charge and candidates-by-score.
8. The thermostat wish: a comfort weight per step and room, for a time. Needs comfort-in-money, or "firmly" means another thing in each currency. Its array must be `[K, n]` from the first day.
9. The what-if page's quick solve: the same one-descent-stage from the plan in hand with one start; no second solver. Needs 5; can run beside 8.
10. R12-ONE-ENGINE's rest (`SplitZone.air_c`, `house_slab_c`), then the full n-zone model: largest, and it multiplies any CPU and any twin still standing. Its design can start now.

## Not read
Tests (only names and the head of the stress list), dhw_charges, duty_legs, heat_price, runs and lockstep beyond the named places, most of dhw_planner (requirements, linear plan, disinfection), zone_solver's band code, accuracy's COP part, wood_fuel's burn plan, harnesses of the findings, GitHub issues, designs on branches, the R12 judge's removal tables. Records were read shortened; D15's three carry no mechanism. Roster texts were read shortened from the local roster, not checked against the branches.
