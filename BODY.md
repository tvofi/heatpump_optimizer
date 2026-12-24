A tank's stored heat is priced at the COP of the temperatures it spans, and the savings reference of a two-floor house starts where the plant holds its floors. Stacked on a1a4c839 (#4871's reviewed head). Approved shape: ADR-R12-052.

**One check is red on this head and is not repaired: `tests/backtest.py`, "storage pays where the spread is wide".** A 750 L tank's typical-day gain over its flat-price null reads 0.959 SEK against the check's 1.0 (1.821 on the base). The cause and the question are under Red checks.

- **Tank price.** `heat_price.tank_span_per_cop` integrates 1 / `marginal_cop(T)` between two tank temperatures. `_terminal_cost` (objective) and `_deferred_energy_cost` (saving) both read the same curve, for the buffer. The scalar and batch terminal costs still share one per-plan function.
- **Hot-water row**, same rule. Measured first: the settlement over-credited a warmer tank by up to 1.17 SEK at a flat 1.5 SEK/kWh (35 to 50 C, -10 C outdoors). It now credits what the charge costs.
- **Held state.** `_thermostat_held_state` opens a two-floor reference at the steady state its own step keeps (`valve_store.settled_floors`): no valve, valve or slab shunt, one circuit capped or idle, and past the pump's rating. It opened with both floors at the target, which one pump cannot hold.
- **Plans do not move through the held state.** The solver's starts were anchored on the booked reference, so a new reference would have moved plans. They keep the level-floor schedule (`_start_anchor`), one more reference run per two-floor solve.
- `REFERENCE_BASIS` goes from 5 to 6, once for both parts.

### Two floors at a flat price

The published saving goes from -2.1699 to -0.5971 at 0 C. The plan's own script read -0.2352 with the reference opened at the plant's steady state for an upper floor at 21 C. The plant can hold that state but the thermostat does not ask for it: its own steps leave it by 0.35 K in 8 h. This head opens where those steps stay.

The rest has a cause: the settlement's caps. With every stored kWh settled at both ends, the saving is 0.0454, and the envelope loss the plan avoided is 0.0454. The caps take the other 0.6425:

- the plan's end heat above the target and the slab cap is not credited (1.1979 against 0.5554);
- the start's is debited in full, by `_start_gap_cost`'s rule for a warmer start (#2492).

A cap at what a two-floor plant holds would close it, and would also move plans through `_terminal_cost`. This group's null control forbids that, so it is not built. The strict expected failure stays on the published figure, beside a bounded check (-0.65 to 0.05) and a check of the uncapped identity.

### A price spread still charges the tank

One floor, manual valve, 12 h, peak tank temperature, base then this head:

| day | 100 L | 500 L |
|---|---|---|
| cheap window before a dear one | 70.00, 70.00 C | 59.24, 59.24 C |
| sine day | 70.00, 70.00 C | 52.54, 52.47 C |
| flat price | 56.34, 35.00 C (its start) | 46.52, 35.00 C (its start) |

The base charged the tank at a flat price, where storage cannot pay.

### Checks that encoded the old rule

- Two floors "both at 21.0 C" in the held state (four checks of `tests/features.py`) now read one zone at the target and two floors about it; the under-sized pump's and the capped curve's floors now stand apart, both below it.
- The buffer and hot-water settlement checks (`tests/features.py`, `tests/features_plan.py` #4660) expect the span's COP, not the cap's.
- #4586's write-entity check moves to the golden smart-write day. On its old day (0.2 then 3.0, 750 L) the solver now ships a plan without a hold, charged to 49.6 C for 5.47 SEK where the base shipped a hold at 53.8 C for 5.85.
- The half-price continuation's check moves from a 55 C to a 58 C tank, as that cell has moved before: it gains 0.93 there on all four kernels, and nothing at 55 C.
- `tests/optimality.py` reads the anchor the starts use, now that the booked reference is another schedule.

### Setups

67 cells, 12 h, base against this head: one and two floors; no valve, manual, smart, slab shunt; buffer 35, 100, 500 L; hot water off, separate, combi; second source absent, present; wood tank absent, present.

| setup | plan | saving |
|---|---|---|
| no valve, one floor | identical | identical; the hot-water row moves only where the tanks end apart |
| no valve, two floors | identical | lower by about 0.6 (held state) |
| valve, 35 L tank, one floor | identical | identical |
| valve, 35 L tank, two floors | identical | up 0.20, slab shunt 0.15 (held state alone) |
| valve, 100 or 500 L | moves in most cells | up |
| slab shunt | moves in most 100 and 500 L cells | up |
| combi tank | priced once, as the buffer | up |
| second source | its price still caps the house's heat | up |
| wood tank | the reference still has none | up |

The held state alone, on and off: 0 of 53 plans moved (the 53 cells without a second source).

A held-start what-if (`SolveInputs.held_start`, #2257) starts its solve from the held state, so its two-floor plan does move.

Alternatives considered: the COP of the end temperature over-credits at 7 C outdoors (ADR-R12-052). A reference with both floors kept level needs two controls the plant does not have. Anchoring the starts on the new reference loses because plans would move with a bookkeeping change.

For the coordinator: #4859 rewrites `_terminal_row_cost` and `_deferred_energy_cost` too, so whichever merges second restacks. If #4871 lands with a may-drift entry for AVX-512 runners, this pull request removes it at its rebase; there is none at this base.

## Head

eacf481480c9ceb4c180f974d36d928c75da4b25, stacked on a1a4c839f4973e08d2d76f3a9fd27e2b52d7080f, 2026-12-24T07:51:05Z.

Prepr, scoped (the code and closure steps skipped by ruling).

## Mutation proof

By hand, each on a copy of the tree, with `tests/physics_metamorphic.py` and the R12-SEAM-solver-tank-credit block of `tests/features_plan.py`; an inert edit leaves both green.

- the three that survived #4835, all killed now: the settlement's sign flipped (uncapped identity, published bound); the start gap dropped (the same two); the tank's COP correction removed (span price, hot-water and buffer checks)
- 131 drawn mutants run with `tools/audit/seat/mutant_run.py`, 24 survived. The checks added for them kill the hot-water path's start anchor, the held-start solve, the first step's weather, the default step length, the room's area mean and the curve's first cell. The rest change nothing observable: an antiderivative's constant, a fifth Newton pass, a 41st halving, a bracket end the search moves off, a floor under a COP that is never below 1, an annotation, the second step of a constant schedule
- by hand, killed: the cap's COP back in the settlement; the cap's COP back in the objective; the level reference back; the starts anchored on the booked reference; no level state for a house needing no heat; one Newton pass; half the pump's rating; the pump check dropped; the tank search from 24 C; a small tank priced over its span
- PROOF custom_components/heatpump_optimizer/optimizer.py:3738 LINE_REVERT: killed by tests/physics_metamorphic.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/optimizer.py:6478 LINE_REVERT: killed by tests/physics_metamorphic.py, which the diff changed; green on the head and on an inert edit

## Null control

On the base the over-credit check's worst cell reads +1.9041 and the hot-water row up to +1.1709. On this head every one of the 18 fixed charges reads below zero, -0.5337 at best. Held fixed: a one-floor house and a two-floor house needing no heat hold the level state bit for bit; a tank under the store threshold keeps its cap's COP; an unthrottled house keeps the single-sum arithmetic. 14 goldens are claimed with direction; every other fixture is byte-identical or a standing may-drift.

## Figures

- fixed tank charges and the two-floor base reading: `tank_pricing.py`, sha1 c0835c9a7a520cb0e12c7f57c68e0fb6c3c47ba1, at handoff/audit-r12-plan-nzone-amend d3822d5065, `grid` and `two`. Its `cap` column on this head equals its `span` column on the base within 0.001. Its `two` replaces `_thermostat_held_state` with a four-argument function and does not run on this head
- the in-tree forms of both, the residual's identity and the held state: `python3 tests/physics_metamorphic.py`, 38 of 38 under `OPENBLAS_CORETYPE` Haswell, SkylakeX, Nehalem and Sandybridge; `--verify-perturbations` detects 5 of 5
- the paying spread, the hot-water row, the small tank, the plan held under the reference: `python3 tests/features_plan.py`
- the setups table and the peak temperatures: one-off drivers, kept out of the tree by the instrument freeze
- the claimed goldens: `python3 tests/env_drift.py --all a1a4c839`
- structure, two totals lower: `python3 tests/structure.py`
- Architecture score: dS +0.0000: `python3 tools/audit/archscore/score.py --diff a1a4c839 HEAD`

## Unpinned sites

- `custom_components/heatpump_optimizer/heat_price.py:39 CLAMP_DROP`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:45 CLAMP_DROP`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:47 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:49 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP*2`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:61 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:71 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/ledger.py:87 CONST`: the stamp checks of `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:258 BOOLOP`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:258 GUARD_OFF`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:263 GUARD_OFF`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:265 RETURN_DEL`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:365 RETURN_DEL`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:397 BOOLOP`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:397 GUARD_OFF`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:400 RETURN_DEL`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1071 BOOLOP`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1109 GUARD_OFF`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1123 BOOLOP`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1123 CMP_BOUND`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1123 GUARD_OFF`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1126 RETURN_DEL`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1132 GUARD_OFF`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1134 CLAMP_DROP`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1135 GUARD_OFF`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1139 RETURN_DEL`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1151 BOOLOP`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1151 GUARD_OFF`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3702 RETURN_DEL`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3738 GUARD_OFF`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3746 CLAMP_DROP`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3747 RETURN_DEL`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3895 CLAMP_DROP*2`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5298 RETURN_DEL`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5603 CLAMP_DROP`: #4871's own line, disposed in its body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6374 BOOLOP`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6374 GUARD_OFF`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6376 GUARD_OFF`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6378 GUARD_OFF`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6510 GUARD_OFF`: the R12-SEAM-solver-tank-credit and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:400 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:402 CLAMP_DROP*2`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:404 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:421 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:425 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:427 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:428 CLAMP_DROP`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:434 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`

## Red checks

- `tests` / `tests/backtest.py`, "storage pays where the spread is wide, beyond any arm asymmetry". Read as the check computes it, typical day minus flat null, SEK a day at 750 L:

| kernel | base | this head |
|---|---|---|
| Haswell | 1.821 | 0.959 |
| SkylakeX | 1.544 | 0.834 |
| Nehalem | 1.505 | 0.794 |
| Sandybridge | 1.254 | 0.543 |

  - Two things move it, on Haswell. The flat null's gain rises by 0.40 (0.622 to 1.023), because the 750 L arm no longer charges its tank at a flat price. The typical day's falls by 0.46 (2.443 to 1.982).
  - The fall is not the price ending storage. Both typical plans take the tank to 29.7 C and leave it at 25.9 C, and the extreme day's gain rises (4.433 to 4.680). It is a worse local optimum: this head's own objective scores the base's plan 104.2194 and the plan it ships 104.3949.
  - The start set misses it. This head's six starts, each refined alone, land between 104.338 and 106.999, and the multi-start ships 104.395 although one of them alone reaches 104.338. A start at 0.15 of the reference's energy reaches 104.159.
  - The check is not loosened and no start is added here. A start picked on this day would be fitted to the check, would move other plans, and #4859 and #4871 own that set.
  - Cheaper detector: none. The backtest is the detector, and the solve certificate (`tests/optimality.py`) does not hold this day.
  - **Question for the orchestrator:** does this group wait for a start-set repair, take one here, or land with the check re-based on the owner's word?
- `mutation` / `tests / mutation`: the added lines carry no pin yet; each is listed under Unpinned sites. Cheaper detector: the ledger prediction in `tools/pr/prepr.sh`, which named them before the handoff.
- `tests / briefs` at 9b6c9be995 and `governance / wave-script` at da424242e6: #4871's own earlier heads in this ancestry. On this head `node tools/policy/brief_lint.mjs` and `node tools/policy/check-wave-script.mjs` both pass. Those two commands are the cheaper detectors; no further one is owed.
- `tests/stress.py`: its coverage floors are red here and at a1a4c839 alike (14 of 54 scenarios judged on each), because #4871 re-plans 40 scenarios against main. No scenario passes its cost budget on this head.

## Forward-carry

- The settlement's caps cut a two-floor house's end heat, as above; the strict expected failure in `tests/physics_metamorphic.py` turns red when that is closed. Carry: R12-NZONE-SOLVER
- The start set ships a worse optimum on the backtest's 750 L typical day, as under Red checks. Carry: R12-SEAM-solver-objective

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
