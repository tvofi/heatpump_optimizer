Design review: approve 7953395ee25f4842bdf1a253135cb2e1155a95d7

Round 3. Reviewed from a detached worktree at 7953395ee25f4842bdf1a253135cb2e1155a95d7 (the one file `design.md`), against the base 44bcd608243a2333aecde2f6be61460c67f2bc58; the diff reviewed is `git diff 6f46d7e576d0..7953395ee25f`. Nothing was rerun because there is no code; for the same reason the round's vacuous probe has no head to read.

Round-2 point 1 (`architecture-unsound`, the gate undoes the raise) is closed. Section 3 items 5-6 lift the passed-sample requirement once a persisted raised flag is set; the invariant is restated so it holds as written: with the flag set and no pass in the window, the product-limit fallback returns min(largest kept duration, `LEG_MIN_MAX_MINUTES`), and every kept censored leg is at least the minimum served at its entry, which is at most the cap. The appendix oracle, run by hand in the review seat, prints the sequences section 3 item 6 states: at 10.75 the latch gives 10.75, 14.5 (x6), 15.0, 10.75 (x7) and the gate alone reaches 0 at the 10th append; at the served minimum the latch holds 15.0 to the 14th append and the gate reaches 0 at the 10th. Section 5's censoring test, its cleared-flag control and the harness's `learned --append-censored ... --no-latch` perturbation each move under the perturbation point 1 names. The latch-over-floor reasoning is consistent with carry r5.

Carry r4 is designed in section 3 item 3. At the base, `inputs.source_polls` (`inputs.py:328`, `hass` as owner), `state_stamp` (`inputs.py:243`) and the supply's `math.inf` on-change limit (`const.py:1931`) are as cited. The arbiter fills the two polling flags as a caller of `SwitchContext`, so `duty_switch.py` remains the only owner of the episode and the latch (step 1). The new D12 rows (on-change supply, on-change tank, configured 0 opening no episode, flag set with no pass in the window) each have a test or a null. Steps 3, 5 and 6 still pass. Of the open `design/*` notes that touch `duty_switch.py`/`duty_legs.py`, none uses `source_polls` or claims the episode, the latch or the new record key. Size stays M.

## Decisions routed (no revise points)

- decision: owner, item a3: whether a learner worth 0.75 min on the one evidence install is built at all, and whether it gets its own toggle. **Still open at approve.** No fixer is dispatched before that ruling is quoted on a verdict.

## Carries

- The record's new key (samples plus raised flag) is a new store leaf. If the base's `tests/finite_boundary.py` `DOMAINS["pump_duty"]` or a store-cell budget (`domain_cell_fields`) reads duty-switch record leaves, the fixer declares them there and pays the cell under the ratchet in the same pull request; section 6 names only `module_excess_loc`. Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (item r7)
- A supply sensor that stops reporting while it holds a value below the tank stays `ok` (on-change limit `inf`), so every hot-water leg opens an episode, never closes passed, and ends censored at its served minimum. Once raised, the served-minimum run climbs to the cap (item r6's mechanism, here driven by a dead sensor instead of a slow approach). The fixer adds a frozen-supply case to the stamp test, asserts that the climb is bounded by `LEG_MIN_MAX_MINUTES`, and states in the attribute's doc that a frozen supply reads as a long approach. Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER (item r8)

Seat tokens: the harness reports none for this seat.
