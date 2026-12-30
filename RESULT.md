1 product, 2 test

Head 820242c65bb0f6e8631a0d9b985768e3d2442776, base a5b4956115a9a399e00bf0a157b2f22779569653, Linux, one BLAS thread.
What must be repaired before the merge: the two tests (without them `tests/features_dhw.py` crashes and the combi power-cap check tests nothing). The product fault is small: a wrong statement in the plan, no wrong heat. No fault in the engine or in the combi tank's energy balance was found here.

## Findings on the product

### 1. A combi house whose pump mode makes no hot water is told that a disinfection cycle runs (low)

- Measured: 500 l combi store, -8 C, cycle due, mode without hot water. Head: `dhw_legionella_due` True at hour 0.5, with 0 kWh of hot water and a store that stays at 45 C. Base: False, no hour.
- Root cause: `dhw_planner.py:1187` (`_build_dhw_requirements`). The block for a mode without hot water sets the schedule to nil but leaves the cycle's three fields as `_dhw_legionella_due` (line 438) set them, and that function never reads the mode. On the base the combi branch did (through `PlanLimits.hot_shut`), and the batch removed that branch. A separate tank has the same fault on both trees.
- Who feels it: combi houses while the pump is in a mode without hot water and a cycle is due. The published plan names an hour at which nothing happens. The hot-water plan itself is 0 kWh on both trees.
- Repair: `product.diff`, in that same block, for every tank; no line and no branch added. It also corrects the statement for separate tanks, which the batch promised not to move. The plan itself does not move: heating, hot water and tank track are equal to the byte before and after in 8 arms (combi and separate; free, no hot-water mode, two pin arms), `logs/repair-same.txt`.
- The batch had deleted the check that saw this ("a mode without hot water plans no cycle and claims none"). `tests.diff` puts it back for both kinds of tank.

### Behaviour of combi houses that changed and that the owner should know (no repair proposed)

The combi store is now planned as two tanks, so it takes the rules a separate tank already had. In every arm below, head combi behaves as a separate tank does on the base.

- Hot water pinned off all day with a cycle due: the plan now releases 88 pinned steps (0 to 87) where the base released 41; it then runs on 21 of them. A pin over steps 14 to 31 is now kept whole, where the base released 18.
- A window is asked to open on a full tank (55.9 C in the store). The base asked for less when the pump's least run could not fit (`_ready_when_full`, removed). The head therefore books a shortfall of 1.36 K at 06:00 although the tap gives about 48 C. It is a constant in the cost, not cold water.
- Rooms: at -8 C and prices 0.5/2.0 the lowest room is 19.48 C, was 20.5 C. A separate-tank house on the base gives 19.48 C. The old store had to be kept hot for the tap and so heated the rooms.
- A store maximum of 55 C now also caps the disinfection cycle at 55 C, so the cycle is not reached there. That is B1 of the batch, with a warning; it is by design.

## Every check that fails at the head and passes at the base

| check | verdict | why |
|---|---|---|
| `features_dhw.py:3113`, NameError `_r12c__r12c_tm` | TEST | typing fault; hid the last 3 checks |
| `R12-SEAM-solver-tank-credit 0` (new in the batch, so not on the base) | TEST | asks `dhw_breach_cost == 0`. Its own null, the separate tank, gives 5675.3 on the head AND on the base, with the same hot-water plan: it was never true. |
| `setup_outcomes.py --probe-combi`, `check_combi_cap_4942` | TEST | its config is not migrated, so no row is a combi house: `rows: []`, `ok: false`. |

The other two checks after line 3113 pass as they stand. With the name cured alone 204 of 205 pass (the script up to line 3113 in one run, the last three checks each in a run of its own).

### Tank-credit 0

The shortfall is 1.92 K at step 11 (separate) and 1.25 K (combi), against a full tank. The least run (1 kW for 30 min) adds at least 2.16 K and 1.66 K, so it does not fit under the set-point. Null: with a least draw of 0.1 kW the shortfall at 06:00 is gone on both trees (separate tank: the breach cost is then 900.0 on both). The 23 C ceiling plays no part: without it the figure is the same 3741.
New check: 45 C at the tap at every step of both windows, and each window opens on a tank full to within one least run at a COP of 1 (the smallest it can be). No tolerance was loosened: the old number was no tolerance but a wrong statement.

- Mutant A, the store held at the user's 50 C without the coil's loss (`dhw_tank_setpoint`): FAIL, tap 42.34 C.
- Mutant B, no readiness asked before a window (`dhw_planner.py:894`): FAIL, 5.89 K under full against 1.66 K.

### The power cap of combi houses (#4942), after `PlanLimits` was removed

The limit still holds. Row 6, config migrated as at entry load: 3.0 kW of 3.0 on both trees. Mutant (the cap taken from the solve): 3.033 kW, FAIL. Rows 2, 3 and 4 hold too; rows 1 and 5 are no combi houses on either tree. Rows 3 and 4 plan 0 kW on the head: away houses losing 0.01 kW/K, and a separate tank on the base also plans 0.
24 h lane with migrated configs: 55 of 55 combi rows, 0 over the pump's power, as on the base. Unmigrated, the head's lane checked 19 rows only and still said ok.
Repair: `setup_outcomes.diff`. It is outside the one file this seat may change, so it is a proposal, kept apart from `tests.diff`.

## Is the new engine right?

- Same schedule, step length 30, 15 and 1 min, 24 h. No valve: base 21.989 / 21.980 / 21.972 C, head 21.972 at all three. Both have the same limit; the old Euler step was 0.017 K off, the new one is exact. With valve and buffer both end at 21.784 / 26.307 / 29.562 C at 1 min; at 30 min they differ by 0.003 K. (My "2z" arms gave the one-zone figures to the digit: `two_zone_enabled` did not take effect there, so two zones are NOT covered by this.)
- So one-zone houses are not equal to the bit, as the one-engine design promised for them. The cause is the exact step.
- That moves plans between near-equal optima: separate tank, 23 C ceiling, space heat 23.84 kWh on the base and 28.72 on the head, objectives 33.16 and 33.34. In other arms it is the head that is lower (32.46 against 32.49), or the kWh go the other way. Hot-water plan identical.
- Energy balance, house losses set to nil: 3.0 kWh into the space side of a combi store, 2.989 stored, 0.007 idle loss. A hot-water charge goes to the upper layer whole; a draw of 0.5 kW beside the charge takes 0.432 kWh in the hour from a store that starts at 40 C (the draw scales with the tap temperature, on both trees). The separate tank gives the base's numbers in all four hot-water arms.
- Pump limit, heating and hot water together, combi at -8 C, five houses: never over 5 or 6 kW. Tap under 45 C in the windows: 0 K h on the head; up to 9.5 K h on the base.

## The checks the batch deleted

The base script has 253 checks, the head reached 202; 56 texts are gone, 5 are new. I ran the 56 against the head, with old combi configs translated as the migration does. This was not in the brief, and it is where finding 1 came from.

- Pass at the head: the pump's limit (#4938, 5 and 6 kW); a due cycle keeps to mode, pins, Off windows and limit; a separate tank reaches 60 C beside a 4 kW draw; the solve copy with away values; and "on less energy than at home" for a due cycle while away. That last clause was dropped from a kept check: `tests.diff` restores it (mutant, away values not laid over: 3.668 against 3.668 kWh, FAIL).
- Fail or cannot run because they read removed names or the one-level store (`combi_store_limited`, `_within_limits`, `off_for_a_cycle`, `store_need_c`, the user's limit on space heat): by design. I did not find a number that makes one of them a product fault other than finding 1, but those that crash were NOT judged by a run of their own.

## Commands

| command | rc | last line |
|---|---|---|
| base `python3 tests/features_dhw.py` | 0 | whole script, 253 ok |
| head, same | 1 | NameError at line 3113, 202 ok before it |
| head + `product.diff` + `tests.diff`, same | 0 | ALL 206 FEATURE CHECKS (DHW SEAM) PASSED |
| head `python3 tests/setup_outcomes.py --probe-combi` | 1 | `combi_4942: rows [], ok false` |
| base, same | 0 | 55 rows, cap 3.0 of 3.0, all ok |
| head + the three diffs: `python3 tests/structure.py` | 0 | STRUCTURE RATCHET PASSED |
| head + `setup_outcomes.diff`: the three probes, run apart | 0 | 55 rows ok, cap ok, step size ok |

All with `PYTHONPATH=tests/hastub`, the feature scripts also `GOLDEN_MODE=drift GOLDEN_REF=<base>`. Logs in `logs/`.

## Not run

- `--probe-combi` as one command with `setup_outcomes.diff` (its three parts were run apart).
- Any other script with `product.diff`, `structure.py` apart: goldens, `entities.py`, `guard_pins.py`, `features_plan.py`, the mutation scan. A golden that records a plan in a mode without hot water would show the corrected fields.
- Two zones and zone groups in the engine comparison; the real wood-tank house beyond the #4437 checks.
- The body lint and the red history: no pull request was made.
- Other seats' files: `tests/features_plan.py:11045` still names `PlanLimits`.
