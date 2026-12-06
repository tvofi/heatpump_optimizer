# Design: R11-MUTPIN-optimizer — classify every unpinned mutation site in optimizer.py

Seat designer-r11-mutpin-optimizer. Base `0dca3ae40a2b4215429fef610fdf3c5f73770c04` (= origin/main at dispatch; `After: none`, so no predecessor head). Drain box head `004f30d3f57ac9e9c82076b3eeba6d30821c2e62`; drained pins at `c1ff40c58899f4921a1b2a0254617fe9001bd0f6:seats/optimizer`.

## Measured at the base (re-measure at your own merge base)
- Unpinned stock: `python3 tests/mutation_table.py --list <KIND>` for BOOLOP, CLAMP_DROP, CMP_BOUND, CONST, GUARD_OFF, RETURN_DEL, RAISE_DEL, filtered to `heatpump_optimizer/optimizer.py:` with `UNPINNED`. At 0dca3ae4 this equals the box's 1 kill + 92 survivors; every survived anchor in the box's `survived.json` is still unpinned with its `old` text unchanged (anchor keys carry the `old` digest), so nothing moved out of scope at this base although optimizer.py changed since 004f30d3. The box's "1 skipped" is the drained site. Out of scope: any site whose anchor no longer matches at the fixer's merge base, or that another PR pinned. Name each one in the body.
- Register: `tests/mutation_survivors.json` keys containing `heatpump_optimizer/optimizer.py:` at 0dca3ae4 include `HeatPumpOptimizer._optimize_with_dhw CMP_BOUND ac159d7b`, which the brief's list omits. Count the rows with that enumerator, not from the brief. Every row is an unpinned site below.

## Seam
Owner: `custom_components/heatpump_optimizer/optimizer.py` (no `tests/seam_map.json` seam names it; no second owner). **No production code changes.** The change set is tests plus ledger: new checks in `tests/guard_pins.py`, the driver that already holds direct-call pins for these helpers (`_fd_steps` at :3758, the `_safety_release_steps` fixture `_svb_opt` at :3925, `_buffer_charge_ceiling` at :4117), plus `tests/mutation_ledger/killed_by/optimizer.py/*` and `tests/mutation_ledger/survivor_triage/optimizer.py/*` entries (tests/guard_pins.py runs in 9 s against features.py's 1013 s, so every new kill lands there unless a row says otherwise).

## Shape
1. Land the drained pin: extract `seats/optimizer`, then from `tests/`, run `mutation_table.apply_drained(<dir>, <HEAD>, mutation_table.drain_changed(<dir>/head contents, <HEAD>))` → `HeatPumpOptimizer._pin_on_power CLAMP_DROP 65c77e76` killed_by tests/guard_pins.py.
2. Kill (K): one check per site (several sites may share a fixture), asserting the behaviour the mutant breaks, never the production formula (tests/README.md). Use docstrings in the existing `_safety_release_steps: … (<digest>)` style. Each is recorded under killed_by with the `mutant_run.py --spec` proof.
3. Equivalent (E): a survivor_triage `equivalent` entry whose reason gives the argument below, written by hand per site, like `HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.bafde796.json`.
4. Probe (P): run the stated probe first. The result decides K or E, and the body records which result decided it.
Operator semantics the reasons rely on: GUARD_OFF rewrites the condition to `if False:`, so the guarded body never runs. CLAMP_DROP removes one min/max/clip. CMP_BOUND moves one comparison across equality. No site is planned as `gap`. Use `gap` only if a K fixture proves out of reach, naming this group and the date.

## Per-site plan (line at 0dca3ae4 · operator · anchor digest → state: fixture / reason)
**Module functions**
- 797 GUARD_OFF dacd4cc6 → K: `_holiday_flags_for(steps, frozenset())` is None (the mutant returns an all-False array).
- `_fd_steps` (oracle: scipy's own bound-adjusted steps, as the existing checks do): 1563 CMP 7702a21b → E: `sign_x0` is read only where `x0+eps == x0`, which never holds at x0 == 0. 1567 CLAMP 78426205 → K: x0 = 1e10, where the fallback step scales with |x0|. 1573 CMP 5b2af4e0 `x>=ub` → K: x0 = ub − h, with h a power of two. 1573 CMP 5b2af4e0 `x<=lb` → K: x0 = −2**60 (fallback h < 0), lb = x0 + h. 1574 CMP 5e969940 → E: at |h| == max(dists), flipping gives the same step as the bound branch (−h = −lower_dist when x>ub; +|h| = upper_dist when x<lb).
- 1838 CONST 51d622d2 → K: `_lbfgsb_restart` on a synthetic objective whose restart improves the score by 3e-5·scale, a gain the constant must keep.
- 2161 CMP 26cd5e23 → K: `_better_objective` with ro == lo − 1e-9 keeps `left`.
- 2243 CMP fc7a9935 ×3: `energy_kwh<0` → E (energy 0: the loop breaks at once, zeros). `p_max<0` → E (take 0 every step, zeros). `dt<0` → K: dt = 0 returns zeros where the mutant raises ZeroDivisionError. 2247 CMP 26c7dead → E: remaining == 0 assigns take = 0, so the schedule is unchanged.
- `classify_space_steps`: 2403 GUARD 6db9f7d9 → P: call with n_steps 0 and empty arrays; K if the mutant raises, else E (range(0) appends nothing). 2411 CMP 43242c56 → K: power == CHANNEL_ACTIVE_KW is idle. 2416 CMP ac6d90d7 → K: room_temps of length n (no IndexError). 2474 CMP 43242c56 (`classify_dhw_steps`) → K: as at 2411.
- 2529 CLAMP c87a208a / 2534 CMP b5267853 (`_apply_pins_to_bounds`), 2609 CLAMP c87a208a / 2611 CMP 69bbbda7 (`_mark_manual_reasons`) → K: pins shorter than bounds/reasons, and a pin of exactly 0.5 reads as forced-on.
- `baseline_load_array`: 2985 GUARD 43e0c376 → K (empty list → zeros). 2987 CMP 19e7fefe → E: at equal size the pad is `np.full(0)`, giving the same float values. 2987 GUARD 19e7fefe → K: a longer list truncates.
- 3006 GUARD 54840de4 → K: `_solver_status` with success=True and objective(x) > objective(guess) is "optimal".
- `stored_heat_survival`: 3364 CMP ddd90b1f → K: span 0, demand 0 → 1.0 (the mutant gives 0.0). 3364 GUARD ddd90b1f → K: span < 0 → 1.0, never > 1. 3373 CLAMP b145889a → E: the argument is positive, so the clamp bites only above 700, where exp gives 9.9e-305 against 0.0; `math.exp` underflow does not raise, and no consumer separates the two.
- 3515 1a5e5be6 / 3516 a8295e2d / 3525 9bb715a6 CLAMP (`_terminal_row_cost.row_cost`) → K: cop_end = 0 (and cop_buffer = 0 on the split arm) prices finitely; the mutant raises ZeroDivisionError.
**HeatPumpOptimizer methods**
- 3592 CMP + GUARD 055feb1c (`_anticipatory_weights`) → K: dt = 9 h (lookahead 0) under `warnings.simplefilter("error")`. Each mutant takes the mean of an empty slice, which raises a RuntimeWarning that would land in the HA log. Weights stay at 1.0 either way, so the warning is the only separating behaviour.
- 3962 CMP a1e0230e (`cost_batch`) → E: d == 0 yields 0.0 on both arms, and NaN is False on both.
- `_window_offset_steps`: 4260 GUARD 2295f470 → K (a start on a window boundary → 0). 4262 CLAMP 490abb71 `return (0)` → K (phase ≠ 0 → >0). 4262 CLAMP 490abb71 dt-floor → K (dt = 0 does not raise).
- `_analyze_forecast_trajectory`: 4398 GUARD 2641a2a6 → K (empty forecast → the documented defaults dict). 4416 CMP ed2d6ba6 → K (one step at 200 W/m² is not a peak). 4421 85664bbe / 4422 d283bb4f CLAMP → E: both are used only as slice bounds at :4423, and numpy clamps a slice to n. 4437 CLAMP 22184b9a ×2 → K: large solar → solar_reduction_factor ≥ 0.6, and a tiny positive heat loss with small solar. 4452 CMP 253672a0 → K: n = 1, precipitation 0.1 → rain factor 1.0. 4453 CLAMP 86078a63 → K: precipitation 10 → factor = rain_heat_loss_multiplier.
- `optimize` (patch `_safety_release_steps`, as guard_pins.py:3798 does): 4700 GUARD 9d25ee00 → K: with no release, the solve and the release check each run once. The mutant runs `_SAFETY_REPAIR_ROUNDS`+1 of each, which is CPU on the Pi-class target. 4710 GUARD 7add1271 / 4714 GUARD 5fc3725f → K: GUARD_OFF is `if False:`, so the per-round release body never runs. With a release returning `rel_s`=[k] (resp. `rel_d`) once and then [], the original releases exactly {k} and breaks. The mutant re-solves with the pin still set, so `manual_plan_released` lacks k. 4742 BOOLOP + CMP de6d4fb9 → K: a release that always breaches exhausts the rounds, and a forced-on pin (1.0, and 0.5) survives the wholesale release. 4792 CMP d9b2b8a5 → K: smart-write valve, buffer store; stub the candidate solve to return objective == fixed − 1e-9, which is not adopted.
- `_stash_price_horizon`: 4878 CMP 77fcf2f4 → E (sibling of recorded bafde796: equal size, empty pad, a copy instead of a view). 4899 CMP 99240c85 → E: at λ = 0, risk = 0·σ is all zero, so `np.any(risk > 0)` is False and the prices are untouched.
- 4993 CMP 934404a3 (`_build_space_power_caps`) → E: equal size, empty pad; `extra` is already a fresh `np.clip` copy.
- `_publish_breach_reports` (direct call, stub result): 5041 CMP d7face80 → K (an n-entry trajectory keeps its first step). 5063 BOOLOP 02bb0a69 → K (requirement None, DHW trajectory present → 0.0). 5068 CMP b373b301 → K (equal sizes keep index 0). 5069 CLAMP 499eb4d6 → K (planned longer than req). 5070 CMP 979263b5 → K (empty requirement → 0.0).
- 5102 CLAMP e843c472 ×2 (`_solve_space`) → P: show that the guess feeds only `_seed_pinned_guess` (clamps into bounds) and the bounded solve. E if every bound's upper value is ≤ headroom ≤ p_max (read `_space_scope`) and init_base ≤ 0.9·p_max (:5922). Otherwise K on a warm start above p_max.
- `_derive_hold_schedule`: 5209 GUARD cf033f9b → K (n = 0 and a length mismatch → None). 5219 CMP d4fe0ab5 → K: an all-zero-price day is flat → None. 5224 GUARD 720b1445 → E: no charging step makes `after_charge` all False, so hold is empty and :5239 returns None; `expensive` is never empty, because max(prices) ≥ p85.
- 5285 GUARD b467baf0 (`_tighten_buffer_caps`) → K: a model stub whose `refused` is None → False, unchanged caps.
- `_safety_release_steps`/`_expand_off_blocks` (extend `_svb_opt`): 5377 92c9617c, 5378 796b2800, 5387 1a159a14, 5390 60d71c27, 5393 100f498e, 5394 9384ba6e (CMP), 5413 17730fd3 (CLAMP), 5436 32915bf0 ×2 (CMP) → K: pins, floors, room and requirement each shorter than the schedule; a pin of 0.5 is forced-on; an off-block that starts at step 0 is released whole.
- 5457 CLAMP 37394cac (`_seed_pinned_guess`) → K: bounds shorter than the guess.
- 5647 CLAMP e50408a5 (`_optimize_space_only`) → P: trace `initial_power` to its consumers. E if each re-clamps to [p_min, p_max]; otherwise K by asserting the start handed to the solve lies in [p_min, p_max] at a price spike (weights > 1).
- 5834 CMP 45535842 / 5840 CMP df43b236 / 5842 CLAMP cb686f74 (PV surplus) → K: a surplus of exactly 1e-6 publishes [] and 0.0 (5840 needs n·dt ≥ 500); power longer than the surplus does not raise.
- `_optimize_with_dhw`: 6021 CMP f3bd0f4a → E: the value only feeds the `_LOGGER.info` format. 6076 ac159d7b / 6082 24899d07 CMP → P: does DhwPlanner emit a step of exactly 0.1 kW (forced-on pin floor `max(min_electrical_power, 0.1)`, :5448)? K with that fixture; E if no path can emit it. 6065 CLAMP 8d062eb9 → K: in a demand window with ready > floor, `dhw_required_temperature_now` is the ready temperature.
- 6158 GUARD 495d6b24 (`_settlement_caps`) → K: `two_tank_modelled` → caps carry "wood" = WOOD_TANK_MAX_TEMP (the mutant never adds it).
- `_buffer_charge_ceiling`: 6190 CMP 384d6fb8 → E: with hi == lo every return path yields hi. 6190 GUARD 384d6fb8 → K: buffer_max_temp below the flow reference, cold → returns buffer_max_temp. 6213 CMP + GUARD cf0ef9fc → E: once net(lo) ≤ 0, monotone net never moves lo, and :6221 returns lo. The only difference is 32 extra `net()` calls.
- `_power_to_displace_schedule`: 6616 CMP 36d40b7b → K (outdoor shorter than the schedule). 6617 CMP 391508c8 → E: out_t == 0 adds min(2, 0) = 0. 6628 CLAMP 40f9510e → K: `ecl110_displace_min` = 2 makes the EMA from 0 start below d_min, and the published value stays ≥ d_min.
- `get_current_action`: 6669 GUARD 3b62d281 → K (an empty plan → idle action). 6678 CMP 42c879d9 → E: now == starts[0] selects i = 0 on both arms.

Planned tally: K 65, E 20, P 7, plus the drained pin. Report the final figure as killed / in scope, with E and gap beside it.

## Alternatives rejected
- Spreading kills across features.py/features_plan.py through full solves: rejected. Those drivers cost 107–1013 s per mutant against 9 s, and they reach these guards only through a fixture that happens to cross a boundary, which is how 92 sites survived them.
- Deleting dead guards instead of triaging them (e.g. 4878/4993, 3373): rejected. It is a production change in a pin group that would move closures and needs a fixer-level null control on goldens, for sites whose equivalence argument is short.

## Evidence (fixer.md steps 2–4)
- Per K site: `tools/audit/seat/mutant_run.py --spec` killed with the new check and alive without it; its NULL mutant survives; the new check passes on unmutated main (null control).
- Per E site: the argument above, plus `mutation_table.py --anchor <anchor> --scripts tests/guard_pins.py` showing it alive.
- Run the round note's `vacuous_probe.py` before handoff, and answer every rule A/B/C line.
- Goldens: none move (no production change). The claim files stay byte-identical.

## D12 matrix
Tests-only: the null control is structural, because the production diff is empty, so unconfigured keys behave exactly as before and goldens stay byte-identical. Each K fixture names its cell:
- Buffer store present/absent: 6190, 4792 (smart-write valve + store).
- Two-tank (wood) on/off: 6158.
- DHW on/off: 2474, 5063–5070, 5413, 6065, 6076/6082.
- PV-surplus sensor present/absent: 5834–5842.
- Manual pins (control surface) space/DHW: 2529–2611, 4710/4714, 4742, 5377–5457.
- ECL110 displacement surface: 6616–6628.
- Holidays configured/absent: 797.
Cooling, zones and emitters are reached by no site.

## Hot files, order, carries
Hot: tests/guard_pins.py and tests/mutation_budgets.json. The ledger dirs are per-anchor files, so `--carry-rows` handles a ledger conflict after a merge. Serial position: none (`After: none`). The ledger is shared with every R11-MUTPIN group, so merge origin/main before handoff and re-run `apply_drained`/`--normalize`. No carry owed or received. If the diff outgrows review size, split it into module-function sites and method sites, one PR each.
