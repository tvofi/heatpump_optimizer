Fix done: c01280a39675ed21ef6779f4a7ec53c7522493d0

Group R13-QUICK-SOLVE. Code on handoff-wip/r13-quick-solve, on the speed branch at 9bcb92555c (merged, no conflict). Body and title beside this file. The three rulings of design-verdict/r13-quick-solve are followed: quick solves are for the what-if page only, #5433 and #5435 go to R13-SEAM-SPEED, #5503's tiles stay here.

## Decision
It may open as a pull request once R13-SEAM-SOLVE-RECORD and R13-SEAM-SPEED are on main.

## Findings
- #5438 fixed: the finder's harness reads 83 to 58 s and 105680 to 62045 steps.
- #5503 fixed: the finder's harness reads 127 to 49 s for the dearest cycle, 6 to 0 of 17 cycles over 60 s.
- #5433, #5435 not met here, by the ruling. #5435's harness reads the same at both ends.

## What to know before the review
- **A quick answer that is called sure can still be wrong:** 3 of 107 over 78 kinds of house (at most 2.45 a day or 0.48 K), all "much cooler" with a pump that runs on or off or a wood coil; and 0 of 165 in a wider set of asks on 41 kinds. One more with two tanks of 10 l, 0.43 K. 205 of the 312 wait, 195 of those needlessly.
- **Two limits differ from the design:** descents count as apart from 2.5 % (design: 5 %), and a house with a priced second source never gets a sure answer. Both because my own houses showed wrong sure answers of 0.6 to 0.9 K. The 2.5 % was set on those rows; eight kinds solved after it had none wrong.
- **The plan cut to now changes the whole solve too.** 22 of 26 kinds stay the same. A leaky house the pump cannot keep warm trades a hot-water shortfall for a room 0.39 K colder (score far better). One zone with radiators and 200 l is 0.15 a day dearer. That is a kind of house slightly worse off by money; the alternative is the start an hour late.
- **Nothing asks for a quick solve yet.** The page has to hand over the plan uncut, say when nothing was asked (`asked` False), and read `sure`. Its design at 7c68308c94 still cuts the plan itself.
- **The 9 s aim holds in 29 of 78 kinds**, among them all 22 without a small tank; 20 take over 60 s. Every figure is a row of tests/work_budgets.json that may only fall.
- A degree tile no longer publishes `min_room_temperature`; nothing read it.
- The job's text for this group named ADR-R13-010, R13-FIX-STORE-SAVE and R13-REPLAY-HOME. They belong to another group (feeds and lifecycle); the plan's entry names ADR-R13-007, which I followed. Nothing of them was used.

## Checks
- Green on this tree: features, entities, features_plan, features_model, features_cycle, guard_pins, structure, class_ratchet, doc_claims, debug_collect, stress. Every other script the scoped gate names was green one commit earlier, before a guard in solve_gate.py was turned round and docstrings were split.
- Typing ruler clean. All added mutants killed by guard_pins.py. Architecture score dS 0. No budget raised; class_excess_loc five lower.
- Null control: 50 goldens and 134 houses the same to the last bit without a plan in hand.
- prepr, scoped: the code steps were skipped as ruled. One refusal is left, the 37 memory caps in tests/stress_budgets.json that come with R13-SEAM-SPEED. It goes when that is on main. The red history was not read here.
- tests/closures.json: plan_in_hand.py was added by rule to the 39 closures that hold optimizer.py, and the harness to stress.py's; they were not recorded by a run.

## Merge onto the joined chain
Tried on handoff-wip/r13-chain-trial at 1813587dc4: this group's 31 checks pass there. Conflicts that are mine, all in optimizer.py:
- `_cap_tighten_starts` goes, the record's `_lowest_arm` stays.
- `meter = work.begin(limits.work_budget, quick is not None)`, without `_dhw_requirement`.
- The cap repair's solve: `solve((np.minimum(..., power_caps),), few=True)`, without `_arm_state`.
- The space-only starts: the record's `descent_batch`, this group's `starts_of`.
To do again when the predecessors' heads move: that merge, the times (`r13_quick_solve.py --all --jobs 3 --record`), the gate.
