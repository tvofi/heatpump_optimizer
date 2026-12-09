# Design: R11-NIGHTLY-COLD-RANK — the all-off plan as a no-descent arm (D0-s3-02 re-cut for #4183), revision 4, fresh re-cut

Base: origin/main `53a7d0b2c4377239a35341e4a17fb4f36a944d29`. Code read there. optimizer.py, dhw_planner.py and tests/features.py are unchanged from `da79d963bd`, so every line number in verdicts `611e5b4786`, `451c9557a2` and `1ea63b2694` still holds. No predecessor handoff head. Inputs: BLOCKED.md on handoff-wip/r11-nightly-slow-lane-4183-red4, verdict/4183 `0abf9a25`, #4183's `## Red checks`, and design verdicts `611e5b4786`, `451c9557a2` and `1ea63b2694` (third revise, of `da1848617a`). This note replaces revisions 1-3. It is written fresh, not amended.

**Orchestrator ruling, quoted** (inbox/r11-nightly-cold-rank, command 1; plan/r11 deviation (z) `d5619f50`): "split it. P1 is the minimal shape that unblocks #4183 (critical path). P2 runs after P1 merges, on the same seam, one after the other. An open point the minimal shape cannot close becomes a named carry (design-review.md)."

## Measured at the base (spike, never merges; below)

A spike was run on the tests/features.py coil-wood fixture (`golden` scenario `wood_coil`, the block's external heat), under `cloud-setup.sh --kernels`. It spied on `optimizer._dhw_build`, giving each build's call site, its wood (zero-power or solved-space forecast) and the draws credited during that build. It also spied on `_avoid_priced_switches`'s return and on the published walk (`shipped.walk`). Results on all four kernels:
- The published hot-water schedule **is**, by object identity, the `_co_optimize` replan build (optimizer.py:4174). It passes through `_avoid_priced_switches` and `_realize_joint` unchanged: `shipped.dhw is` the object `_avoid_priced_switches` returned, which `is` that build's `plan.schedule`.
- That build's gaps against the published walk are 0.0000 / 0.0164 / 0.0002 / 0.0430 K (wood) and ≤ 8.4e-5 kW (draws), on SkylakeX / Haswell / Sandybridge / Nehalem. These equal what main's checks print, because main's `[-1]` takes the same build here. Nehalem's 0.0430 K leaves 0.007 K of the cap.
- The entry build (optimizer.py:5888, priced at `_dhw_coil_wood_forecast(h)`, zero space power) is 3.38–3.51 K and 0.027–0.030 kW off, and is never published here. No `_avoid_priced_switches` build (optimizer.py:492) is made: no priced stop.
- Under forced `branch_descents` (three arms), the three replan builds have **equal schedules**, and only the shipped arm's build is the published object. This is the within-arm and cross-arm coincidence of points 1 and 2, measured.

## P1 — the coil-wood checks paired by identity (tests only; from main; after: none)

**Seam.** Tests only. The block moves whole from tests/features.py to the seam script that dev/audit/harnesses/features_freeze.py's `home()` names for it (expected tests/features_plan.py), and is deleted from tests/features.py. This follows the freeze rule (tests/entities.py:46588 "tests/features.py is frozen in place"). The move is not a raise: tests/features_frozen_budgets.json `lines` only falls. Re-derive the receiving script's `tests/closures.json` entry on Linux (dev/governance/rules/gate-scoping.md).

**The pricing build.** One pure function over spy records, used by both checks:
1. **Published walk**: the recorded walk whose output `is shipped.walk`. Shipped is the object `_lowest_arm` returned; the block wraps the module global, which optimizer.py:5983 calls.
2. **Published build B**: the build whose `plan.schedule` `is` the `dhw` input of the `_realize_joint` call whose output `is shipped.dhw`. This is an identity chain through the module global `_realize_joint`, and it holds when `clamp_planned_levels` copies the array. Exactly one build must match; zero or several fails "ran on nothing / ambiguous". Each build allocates its own plan, so builds with equal schedules are distinct objects (measured above).
3. **Requirement build Q**: the build whose returned requirement `is shipped.kept[1]`, the `_dhw_requirement` restored for the shipped arm.
4. **Pricing build P**: Q if `np.allclose(Q.schedule, B.schedule, atol=1e-4)`, else B. This tolerance is production's own adoption test at optimizer.py:4180. On that path production returns the entry schedule but keeps the replan's requirement (optimizer.py:4174). The replan priced the schedule the plan ships with, within production's tolerance, and that build's floor is the one published.
5. Check 1: `max|P.wood − walk coil read| ≤ 0.05 K`. Check 2: `max|P.credited − walk applied draws| ≤ 2e-4 kW`, where `P.credited` comes from the one `_dhw_planner_draws` call made during P's build; a build with no such call or with several has none. Names and caps are unchanged. **Filter kept:** P's wood is not None (the fixture has a coil). Main's `solved-space only` filter (tests/features.py:17729) is **dropped**. A published schedule priced at zero power is exactly what check 1 exists to catch. Filtering it out is how main's check stays blind to point 1's sites.

**Point 1, per build site whose schedule can be published** (`grep -n "_dhw_build(" custom_components/heatpump_optimizer/optimizer.py`):

| site, path to publication | P | what (a) requires; predicted at main |
|---|---|---|
| 4174 replan, adopted at :4190 | B = Q = replan | within caps. Measured above: 0.0000–0.0430 K, ≤ 8.4e-5 kW |
| 5888 entry, `allclose` return at :4180 | Q = replan (step 4) | within caps. Same build as main's `[-1]` pairing, same number |
| 5888 entry, :4171 (no pin, coil credits nothing at solved-space wood) | B = Q = entry | check 1 compares a zero-power wood. Predicted ≈ the entry gap above (3.4–3.5 K): **red** |
| 5888 entry, :4189-4192 (replan loses on score) | B = entry (Q's schedule differs) | a schedule credited at a wood the plan does not run. Predicted ≈ 3.4–3.5 K: **red** |
| 492 switch candidate, published at :516-518 | B = Q = switch build | priced at `_dhw_coil_wood_forecast(h)`, zero space and zero hot-water power. Predicted: the gap the omitted space and hot-water drain make: **red** |
| 2077 combi exchange | — | out of scope: `combi` store, which `wood_coil` is not, and its build passes no `wood_temps` |

The three red rows are **not reached at main** by the fixture on any kernel (measured: the published object is the 4174 build). So P1 lands green and adds no red over a tests-only change. If they are reached, they are a real production gap: a plan credited the coil at temperatures its own walk does not read, the class tests/features.py:17644's comment records breaching the floor at low `cop_scale`. P1 makes them detectable rather than filtered. Owner if reached: P2 for the all-off arm (below); otherwise the `_co_optimize` seam's owner, routed by the orchestrator. Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds).

**Point 2.** B is matched by identity within the arm as well as across arms. Step 4 is the one value comparison, and it compares one fixed pair, Q and B, by production's own tolerance; it never searches. An entry build and a same-arm replan with equal schedules are therefore distinct: P is the replan, which production's restored requirement names.

**Evidence (P1's fixer, fixer.md steps 2–4)**
- **Null control** at main on all four kernels: P is the 4174 build, and both checks print the gaps above, byte-equal to the old pairing's.
- **Multi-arm case (finder's harness)**: the fixture under forced `branch_descents` with `_better_objective` patched to return its left argument. The both arm ships and `_UNPRICED` runs last. Both re-paired checks pass on every kernel. The old `[-1]`/value pairing is printed alongside and takes `_UNPRICED`'s build; its numbers are printed. Equal schedules here mean equal woods (measured), so this case discriminates nothing, and the **hand-built records** carry the control.
- **Hand-built records**, through the pure function:
  - (R1) Two arms with equal schedules and woods 1 K apart, the first shipped. Only the shipped build is selected. The old pairing fails checks 1 and 2.
  - (R2) Entry and replan in one arm, schedules within 1e-4, the replan's requirement kept, woods 3.5 K apart, the replan's wood equal to the walk. Both checks pass. The control, B-only (step 4 deleted), fails check 1.
  - (R3) Entry published, the replan's schedule outside 1e-4. P is the entry, and check 1 fails: the detector shown failing on the defect. The control, main's solved-space filter, passes R3.
  - (R4) The switch build published. Check 1 fails.
- **Mutation targets**:
  - `is` to `==` on B's match: R1 fails.
  - Step 4 deleted: R2 fails.
  - `allclose` to always-true: R3 passes, so it is killed.
  - The during-build draws window to `[-1]`: an R2 variant whose replan makes no draws call fails.
  - The walk identity replaced by the last walk: R1's walk order fails.
- **Gate**: `tests/structure.py`, with growth paid by code or a stop; scoped `prepr.sh` only; `vacuous_probe.py` lines answered.

## P2 — the fix (#4183's branch, rebased on main after P1 merges; after: P1)

**How the cold solve commits.** The commit stage of `_solve_space` no longer ranks the all-off plan; #4183's rank after `_commit_runs` is deleted. #4183's removal of the fifth (lower-bound) start stays. The all-off plan becomes a **whole arm**, which `_lowest_arm` runs first from the entry `_arm_state`. On that arm, `_solve_space` returns `_lower_bound_start(bounds)` of its rescoped bounds as it stands: no starts, no `_relaxed_plans`, no `_commit_runs`, `warm_start` ignored, `first` passed as None so the descended arms' `first[0]` cache never reads it. The score is that scope's true objective, and the status is a converged string that `_solver_status` gives. That arm's `_co_optimize` and `_avoid_priced_switches` re-solves return the same plan, so every coil forecast on the arm is priced on the published space plan. `_lowest_arm` then returns `_better_objective(descended, all-off)`: ties go to the descended plan, ranked on the published walk's achieved objective. This holds in one module, optimizer.py, with no payload key, entity attribute or public signature. Alternatives (each lost on code):
- #4183's in-stage rank: CI 1.1728 K; forced, 3.51–4.24 K.
- Descend from all-off when it wins: Haswell 0.144 K forced, and it re-adds the removed descent.
- Rank inside `_co_optimize`: misses `_avoid_priced_switches` and ranks on the pre-walk objective.

**Order.**
0. Carry 0: measure the `confidence_margins` drift on four kernels. Direction differing across kernels with tiny magnitude: claim it in tests/golden/claimed_drift.txt per dev/governance/rules/claim-files.md (a `shape:` line if host-dependent; `claims-for:` equal to `VERSION`), never re-recorded, never both claimed and may-drift. Direction consistent: P2 owns it and fixes it first.
1. Cost projection: `_dhw_build` and `simulate_trajectory_with_dhw` calls per cycle, plus cycle CPU of `tests/replay.py --one tests/replay/owner-2026-10-30-away.json`. Baselines are taken from both the merge base and #4183's head; the fifth start is already gone at the head, so it is subtracted only against the merge base. Over the `COST_BUDGETS` entry is a stop before the sweep.
2. The failing natural test at #4183's head, in tests/features_plan.py. Main's three-arm row is the "each descent arm under a priced stop, branch_descents=True" row of `_SA_ROWS` (`_sa_dsc`).
3. The edits above.
4. `_arm_state` traced to its tail over every attribute the arm writes.
5. The D12 rows below.
6. **(a)**: P1's merged checks on all four kernels, unforced and forced (`_better_objective` returns the all-off arm). Required: P on the shipped arm within 0.05 K and 2e-4 kW. At #4183's head, forced fails every kernel. The pairing table's site column, printed per kernel, names the published site. **A shipped all-off arm publishing a 492 build is P1's R4 red, and a stop**: the all-off arm runs `_avoid_priced_switches`. The stop carries the per-kernel gap, routed under item zero-power-builds.
7. **(b)**: the owner replay's `cycle_cost` under its `COST_BUDGETS` entry, measured as in step 1. CI `tests / replay` and the Nightly slow lane are the authority. Over budget is a stop, never a raise.
8. Goldens (`env_drift.py`, claims per rule 3), mutation (the arm's `_solve_space` branch, its `_lowest_arm` call, the `_better_objective` argument order with a tie row; #4183's `killed_by` rows for the deleted rank go with it), `tests/structure.py` paid by code, scoped prepr, docs/how-it-works.md's #4183 paragraph rewritten.

**D12** (`python3 tools/audit/enumerate.py d12-cells`; null control: unconfigured keys are byte-identical to main's goldens):

| setup | all-off arm | row |
|---|---|---|
| no DHW | never runs | space-only goldens byte-identical |
| DHW, no coil | runs; re-plans on contention only | new tests/features_plan.py row |
| DHW + wood coil | coil priced from off | P1's checks, four kernels |
| combi store | flux exchange, no re-solve | combi row asserts the lower bound |
| priced stops, `branch_descents` | ranked last, ties descended; first-cache pin | `_SA_ROWS` branch row |
| forced-on pins | off = pin floor | new row |
| buffer, two zones, mixing valve, cooling | through bounds/objective | one row each: finite objective |

## Hot files, serial position, carries

P1: tests/features.py (block deleted), tests/features_plan.py or `home()`'s file, tests/closures.json. P2: optimizer.py, tests/features_plan.py, docs/how-it-works.md, tests/golden/claimed_drift.txt if Carry 0 claims. P1 → P2, on the same seam, one after the other (ruling above). No p1/p2 grader split is owed: P2 registers no grader.

Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds: the three red rows of P1's site table; reached by no fixture at main; P2 step 6 stops on it in the all-off arm; elsewhere the orchestrator routes it to the `_co_optimize` seam's owner)
Carry: R11-NIGHTLY-COLD-RANK (item cost-baseline, P2 step 1; item cost-projection, P2 step 1; item first-cache, P2's shape)
Carry: dismissed: the kernel-sweep non-reproduction of CI job 148304641227 is recorded in #4183's `## Red checks` and belongs to the root-cause seat.
