Fix review: blocked d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc harness: the hot-water patch 905afe72cb leaves checks of this tree red; both production changes are sound

**Decision.** `ba0c4087f6` (speed) may go in as it is. The production change of `905afe72cb` (hot water) may go in as it is too, but its patch file does not apply to the preview, and three checks need a decision or new wording first (finding 1).

The tree is the preview. "With the patch" is the preview plus `905afe72cb`'s `patch.diff`, its test in `tests/features_dhw.py` put in by hand. x86_64, OpenBLAS as Haswell unless said. Paths are under `custom_components/heatpump_optimizer/` unless they begin with `tests/`.

## Findings, worst first

**1. The hot-water patch turns three checks red that are green in the preview. Blocks as red checks, not as a product fault.**

| check | preview | with the patch | what it needs |
|---|---|---|---|
| `tests/optimality.py`, cell `dhw\|one\|winter_narrow\|shoulder`, bar 0.10 % | gap 0, hot water missed (1254) | gap 0.147 %, worth 0.028; nothing missed | a decision: a bar with this figure, or the start that finds it. The shipped plan is itself better (19.05 to 18.93) |
| `tests/features_plan.py:11190`, "1 hot-water build and under 16 000 tank steps" (reworded in baf3ef8733) | 1 build | 2 builds, 28 592 steps | a new bound. The limits were set on the plan that missed hot water |
| `tests/features_plan.py:11107`, "misses no more than a separate tank" (6f853f4c5d) | green, although the combi store misses 0.85 K, because the tank misses as much | red by 0.001 K in six of eight cells, tolerance 1e-6 | the planner's own dead band (0.05 K) as tolerance, and a bound on the miss itself. As written it cannot see the fault this patch cures |

- `git apply` of the whole patch fails on the preview at `tests/features_dhw.py:3233`; 2e8f0a2cff's notice test now stands there. All other files apply. With the test put in by hand, features_dhw is green (211 checks).
- Two more checks stay red in both trees, much closer with the patch: "that house's hot water stays served" 2653 to 246, and the days of zero or negative prices 1236, 1607, 1866 to 102, 132, 122.
- Harness: `cert_gap.py`, `checks.py`; `out/parts/gap*`, `out/checks_*.txt`.
- Carry: R12-OWNER-COMBI-LAYERED

**2. The speed commit's memories do not see a value edited in place. Note: no path of the product I could find does that to a model that simulates.**
- `_nzone_pump_heat` (`thermal_model.py`, `_direct_cop_cache`) and `_PreparedPlant.horizon_ops` (`zone_physics.py`) decide on `params ==` a shallow copy. The learned defrost table and the hourly gains list are the same objects in both, so after an edit in place the old COP or gains are used. The parent read them afresh.
- Measured: 0 stale walks at the parent. At ba0c4087f6 106 of 240 houses differ from the parent, all of them only after such an edit, and lone steps then differ from the batch by up to 1.6 K.
- Why it does not reach the owner today: the defrost learner does edit in place (`defrost.py`, `observe`, `observe_duty`), on the object the live model shares. But solves, what-ifs and replays run on deep copies, and nothing found simulates a trajectory on the live model. This was traced by reading, not driven. The gains list is replaced, not edited.
- Smallest repair, tried: `out/cure_stale.diff`, a deep copy in both places. 0 stale walks in 25 houses, same bits as the parent, CPU within the noise.
- Carry: R12-ONE-ENGINE

**3. No test I ran holds most of the new memory keys. Note.** ba0c4087f6 changes no test. I dropped one input at a time from the keys and ran physics_metamorphic and features_surface: free heat and room heat are seen; wind, outdoor temperature, clock hours, humidity in the COP key and the parameters in the COP key are not. Other suites were not run on these. Smallest repair: one check that walks one model through changed inputs against a fresh model; `harness/walks.py` is that check.
- Carry: R12-ONE-ENGINE

**4. The bar of `dhw|two|winter_moderate|winter_cold` (2.6 %) is fitted to the fault. Note.** Its gap is 2.34 % (Haswell) and 2.55 % (SkylakeX) in the preview, worth 2.5 to 2.8, and 0 and 0.26 % with the patch. Once the patch is in, 2.6 % would let ten times today's gap pass. Smallest repair: about 0.4 %.
- Carry: R12-OWNER-COMBI-LAYERED

**5. Three claimed cells have no upper limit. Note.** `_claimed or _gap <= _bar` passes any gap (part 3). Smallest repair: a bar for each, as 67594bfde1 did for two others.
- Carry: R12-ONE-ENGINE

**6. One law is now written in more places. Note.** `simulate_nzone` spells out the tank's cooling instead of calling `_stood`, and `_direct_span` spells out `step_nodes`' `einsum`. A change to either law must now be made twice. The array `known` travels as an attribute on a lambda, and the COP memory is set with `setattr`, not declared in `ThermalModel.__init__`.
- Carry: R12-ONE-ENGINE

**7. One house of 175 misses slightly more with the patch. Note.** House 40, a wood tank beside a tank-in-tank store: 5.66 to 6.05 K, breach 18 928 to 20 232. `hold_to_the_hour` made each hot-water build better on its own walk (8.79 to 6.05, 7.12 to 6.86). The other first build led to another space plan, and the second build started worse. It is tipping between solves, not a fault in the step (`out/trace40_*.txt`).
- Carry: dismissed: tipping between solves, breach falls in the sum

**8. One other red in the preview. Note.** `tests/features_surface.py`, "without a valve one step serves any house, however stiff; behind one a light room's own circuit counts". It is red with the speed commit's two files put back as well, so not from it. Cause not looked for.
- Carry: R12-ONE-ENGINE

## 1. The speed commit, ba0c4087f6 against its parent f24cf262ab

| what | cases | plans, tracks or values that differ in any bit |
|---|---|---|
| random houses, each walked 15 to 18 times by one model while tank volume, tank room, tank temperature, losses, COP scale, humidity, pump, emitters, weather (also edited in place), clock, horizon and step length change | 240 houses | 0 before the edits in place of finding 2 |
| whole solves: one optimizer solves, solves again, gets another tank and weather, another house solves in between, the first solves again | 146 solves, and 50 in a first run | 0; simulated steps also equal |
| one row alone against the same row in a batch | over 3000 | 0 |

- The houses: one or two zones and one to four groups, with and without a valve, wood tank alone and joined, second source, two circuits in a zone, slab, direct slab. The solves add a separate tank and each of the four layered combi stores. The uniform combi store was not drawn.
- Lone step against batch in a model with no edit in place: 1.8e-14 K at most, as at the parent. 6fc056c888 is meant to cure that rest.
- physics_metamorphic: green (38).
- **Speed**, the best of four solves: one zone 0.09 to 0.06 s, two zones 1.87 to 1.26 s, one zone with hot water 0.18 to 0.14 s. Without the two memories: 0.07, 1.58 and 0.16 s. So roughly half of the gain is the simpler walk, and the rest is the memories. The spread between runs is about 10 %.
- **Simpler or harder to change?** The standing tank and the walk without a valve have less to do, which is simpler. The memories make it harder: a new weather input must now also be added to a key, and findings 2 and 3 say nothing would warn if it is forgotten.

## 2. The hot-water patch, 905afe72cb

**The eight cells: confirmed to the figure.** Six go from 0.85 K to 0. The two with a 55 C outlet go from 2.85 K over seven steps to 0.10 K in one (breach 7134 to 254, 19 974 to 711). Objectives as in its table. `out/parts/cells_*`.

**200 random houses of my own** (80 to 500 l, set-points 48 to 58 C, starts 38 to 58 C, 12 to 36 h, 15 and 30 minutes, four kinds of price day, outlet none, 50, 55 or 60 C; 54 with a separate tank, 146 with a layered combi store, every valve kind). `out/random_houses.txt`:

| | missed nothing before | missed before |
|---|---|---|
| houses | 25 | 175 |
| miss, K summed | 0, 0 | 3709 to 2759 |
| miss nothing after | 25 | 67 |
| miss more after | 0 | 1 (finding 7) |
| plan unchanged | 23 | 55 |
| objective plus priced miss higher | 0 | 1 (the same) |
| colder rooms | 0 | 0 |
| simulated steps, million | 25.6 to 30.5 | 810 to 784 |

- **Dearer, where nothing was missed? No.** Two of the 25 plans moved, both for the better (2.74 to 2.63, 195.60 to 195.43). So "a store that misses nothing keeps its plan" holds for the hot-water step, not for a whole solve: an earlier build inside the solve may miss.
- **Slower, where nothing was missed? In one house.** House 47 took 11.6 to 16.5 million steps; the others are as before.
- Where something was missed, the plan alone usually costs more, as it must; 19 became cheaper.
- Most of the rest that still miss have a 50 or 55 C outlet or a start far below the need. The step mends at most eight missed hours a plan (`_HELD_HOURS`), and none that already has a charge in it. I did not prove which of these could be served.

**Is it general?** Yes. The patch adds no condition that names a kind of house and removes one: `params.one_store` in `ship_charges`. What remains there:
- `planner.charge_runs is None`: whether this solve plans whole runs. A mode of the solve, not a house.
- `start_below`, `forced_off`: the pump's start limit and blocked hours, for any house. Pinned hours are applied afterwards, so a pin still wins.
- Outside the patch, `work.py:243` still names `one_store` and the wood coil.

## 3. Exemptions in tests/optimality.py of the preview

A claimed cell is exempt: any gap passes, and only a gap that has closed fails. Every other cell is held to its bar. Gaps by the file's own functions, the larger of its two challengers, Haswell / SkylakeX, in per cent:

| cell | status | figure in the text | preview | with the patch | held? |
|---|---|---|---|---|---|
| one, summer_negative, shoulder | claimed | +10.55 % in a comment | 14.48 / 12.94 (0.04 in money) | same | **no** |
| one, shoulder, winter_cold | claimed | none | 0.42 / 0.42 (0.20) | same | **no** |
| dhw one, summer_negative, shoulder | claimed | "about one krona", the plan's worth | 1.74 / 1.74 (0.02) | same | **no** |
| two, winter_typical, winter_cold | bar 0.4 | 0 arm64, 0.30 CI | 0.00 / 0.00 | same | yes |
| dhw two, winter_typical, winter_cold | bar 0.6 | 0.56 SkylakeX | 0.00 / 0.00 | 0.00 / 0.20 | yes |
| dhw two, winter_extreme, winter_cold | bar 1.1 | 0.94 arm64, 1.00 x86 | 1.01 / 1.00 | 0.35 / 0.15 | yes |
| dhw two, winter_moderate, winter_cold | bar 2.6 | 0.66 arm64, 2.55 x86 | 2.34 / 2.55 | 0.00 / 0.26 | yes, finding 4 |
| the other five | bar 0.1 | | 0.01 at most | dhw one winter_narrow 0.147, **red** | yes |

- The claim on dhw one, winter_narrow, shoulder that main carries (0.24 %) is gone from the preview; the cell is still in the grid and held to 0.1 %. That is why the patch turns it red.
- 67594bfde1 cures finding 6 of the round 3 engine review: both two-zone cells are held now, with true figures.

## Not run

- guard_pins, features_plan and features_surface whole: guard_pins stops at `:14580` and features_plan at `:441` in the preview (stand-ins or call forms not yet repaired). features_surface runs to its end there.
- stress, backtest, generality_matrix, entities, the mutation table, golden drift. Plans move, so expect drift to claim.
- A real long solve was met: house 31 (36 h in 30 minute steps, prices below zero) took 324 CPU seconds in the preview and 461 with the patch, with four jobs running side by side. It was still running after 50 s on main as well, where I stopped it. Not caused here.
- Harnesses are this review's own, except `rh.py` and `plan_reds.py` (round 3 engine review) and `cells_part.py`, `cert_cells.py` (the patch's author; one label changed in `cells_part.py`, because the check it looks up was renamed).
