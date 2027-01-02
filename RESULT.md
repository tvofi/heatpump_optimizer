Fix review: request-changes 398e8a0072990a190b066073cb9b76f2d8335a6f
Seat: 3d16b57b6820
Reviewed whole. Two blocking points, both small and outside the record. THERMOSTAT, PAUSE, HOT-WATER-WISH and ACTUATION may start on this head; the merge waits for b1 and b2, then a delta review.

- **b1. A false sentence in user text (docs-false).** `docs/configuration.md:1108`: under a boost an entity whose maximum cannot be read or is above 70 °C "keeps the planned level". #5102 ends that: 2 kW step, maximum 100: 40 °C on the base, 55 °C here. Say: it gets the set-point of full power (the flow ceiling). Same words in the comment at `const.py:921`.
  Carry: R13-TIMED-WISH
- **b2. A refused sign-in after a crash sets the entry up again every minute until somebody signs in.** `off_restore.async_refused` goes on while anything is armed, but a stale hand-back disarms only keys registered `stale=True`; the pump's row and space set-point stay armed. 150 min, pump held off: 61 setups (min 91, 92, 93...) under Pump duty control, also with no tank or with a space pump; 2 with a power switch alone, the only house the branch's check has; base 1. Each is another sign-in with the refused token. The body says "no second try". Cure: stop once the hand-back has run and no `stale=True` key is left; test it with mode and flow steered.
  Carry: R13-TIMED-WISH
- n1. A stored end the store scrubs to null (1e300, "nan", true) reads as Away with no end; the design says dropped. No release writes one. Carry: R13-TIMED-WISH
- n2. Away set here, back to v12.0.0, a boost pressed there, forward: Away is gone (untouched there, it returns). One line for the release note. Carry: R13-TIMED-WISH
- n3. A start with the clock in 1970, then set right: Away is lost (kept on the base); two hours slow: kept. Carry: dismissed: the clock must be over ten years behind
- n4. After a crash in a price outage heat is back at 94 min, not within the hour; now in Comfort too, as Away lowers it. Carry: dismissed: same bound as the base in Auto
- n5. The Away switch does nothing at the first press after a stored return time has passed. Carry: dismissed: the base does the same

**A wish against its end**, own plant (`scripts/`): boost, block, Away by 15 faults (restart, reload, both, no price, failing solver, clock back and on, a second wish, over while down): none outlives, loses or shortens its end, but a boost after a clock set back and a restart, which keeps its length. Days of 23 and 25 hours: 0 min off. v12.0.0 there and back, 9 walks: ends kept, but n2.
**Away over, no plan to be had:** 18 kinds of house by 5 cases, 90 cells, in 76 of which the heat was held off before: heat in 1 min by clock or hand, by presence at the next cycle (16 to 31 min; 61 with hourly cycles). Base, Auto by the clock: 91.
**Second copies left:** a hand-drawn plan's `expires_at`/`is_expired` (`manual_plan.py`); `mode_since` beside `mode_told` (`boost.py`). `Wish.ended`, `waits_for` and `plan_mode` have none. Carry: dismissed: the first is a plan and not a wish, the second holds a start
**Checks:** 16 suites pass (`dst_checks` in its zone); 6 of 6 mutants red; drift against main: none unclaimed, none stale; merges clean with main. Not run: a real Home Assistant, the whole gate.
Docs: switch in Off, `boost_waits`, Away in Comfort, set-point above 70 °C, tank block | away, boost, block, 70 °C, planned level, stale plan | b1's
