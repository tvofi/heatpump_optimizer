Design done: 46aa9b6b19bfc11d0d1198c466a4456f0fe19cdf

Group R13-THERMOSTAT, job design-r13-thermostat. Note: `design.md` on refs/heads/design/r13-thermostat; prototype: `prototype.patch` beside it; figures: `measured/`, `plans-last.tsv`, `plans-ends.tsv`; the card's row: `pictures/`. The note is 172 lines, longer than the two pages asked for.

Measured on main 4989674191b5 joined with R13-TIMED-WISH bccde33e9013, R13-SEAM-SOLVE-RECORD e6ede157b43f, R13-SOLVE-INPUTS 390f304b2c45, write door ef20ecc172e2; R13-HONEST-SAVING read from its design 891bd3afc2ad.

What it says
- A turn is a wish of a room in `wishes.py`, read per step and zone through `OptimizationConfig.asked`; no option is written, nothing reloads, no solve touches the comfort weight.
- A turn up cools no hour, a turn down warms none: target the warmer (or cooler) of wish and schedule; the floor is 0.5 K under the wish unless it is a turn down.
- New action `set_room_temperature`, two buttons, a row on the card; an end is a time of day and holds over a restart.

Measured
- F7 at both ends: 0.003 K, then 1.60 K; perturbed 1.58 and 1.58; control 1.58.
- Nothing asked: golden 56 of 56 scenarios alike; 56 kinds of house alike but the thermostat's own figure at night, the solver's milliseconds and the two buttons.
- 1.5 K more until tonight: room 1.4 to 3.7 K warmer at 19 to 22 h; half a degree down for good costs 0.
- Architecture score dS -0.027 (the coordinator's footprint, 2067 to 2106, the only figure that moves).

Live review (FOUND.md at 2df7820160): fourteen points. Taken: F1, F3, F4, F6 with a bound, F8 to F12, F14. F2 and F13 taken but for one half each, with the reason; F5 stays as a named exception; F7 answered under Neighbours. This note corrects the one before it (6986a4d65189): a cost given per day was the first day's only, and the groups' rule kept an unused room warm at night.

Open
- The rules changed by F2, F4, F6, F9, F10, F12 and F13 are not in the prototype and not measured; the note names what the fixer runs on them first.
- The suite: ten scripts run over the prototype (`measured/suite.txt`), the rest not. Five stop or fail because of this change, in ways the note lists; what comes after a stop is unknown. `tests/features_plan.py`, where the first failing test goes, stops on the join alone too.
- Structure budgets: payments named, not measured. Two rows of the cost table are from an earlier edit.

Worst weak point
- In a heavy winter house an evening 1.4 K warmer adds twice the day's whole cost, and its warmth peaks at night; the price is told after the turn.

For the owner, each with a recommendation in the note
1. The thermostat shows what the plan aims at, 19.5 at night: yes. 2. A turn while Away is on waits until Away ends: yes. 3. The third press offers to keep the warmth for good, day and night: yes. 4. A turn in an app, which can give no end, stays for good: yes. 5. Two structure budgets may have to rise: decide on what is left after the payments.
