Design done: 8b92cfbe50e854ff8fefadd22c338f70576c2107

The note is `design.md` on `design/r13-speed`; the prototype and harness are in `prototype/`. "Before" is `handoff-wip/r13-step-kernel-wip` 7cff53f5ae. Times are seconds on a Pi 4, scaled from this box as in round 1.

**Result:** solves get 1.8 to 4.2 times faster in all 48 kinds of house tried, and no schedule or cost moves. 22 kinds stay over 60 s.

## The five points

1. **Starts side by side: settled.** It is the first step, with 388 rows a batch. A solve's memory grows by 18 MB at most (limit 32). 582 rows gave no clear gain. The pins are named.
2. **Order under a budget: settled.** With a budget the starts run one after the other. Plans were equal in 5 of 5 houses at 30,000 units. The test is named.
3. **List of kinds: settled.** 48 houses from the setup's options, each with its figure before and after. New against the review: tanks of 10 and 20 l, which the form allows, three zones, wood coil, hot water with two tanks. Pairs of rare kinds were not run.
4. **No kind slower: settled.** Per batch 28 of 30 kinds are faster, a tank at its ceiling by 1.15 times and a wood tank at its ceiling by 1.03. A second source is level within the noise of about 5 %; its whole solve is 1.8 to 2.2 times faster.
5. **One owner: settled.** The free step is `_valved_flows` itself with its bounds asked later by the same functions. The COP laws have one spelling each in `cop_law.py`. For one tank this costs up to half again the time of round 1's walk per batch.

## The question to the owner

These kinds stay above 60 s on a Pi 4 whatever we do without changing plans:
- one tank of 10 l (169 s) or 20 l (97 s); two heat tanks with a buffer of 10 l (440 s), 35 or 60 l (about 173 s) or 100 l (95 s);
- two joined tanks up to 200 l (88 to 454 s); a second heat source with a small tank (175 to 264 s); three zones (79 to 91 s);
- small tanks with a COP table (81 to 235 s) or with a wood tank that heats hot water (126 s).
May they stay so, each listed with its time, which may only fall? The only other way is to let their plans change a little.

## Checks

- Equal to the bit in 30 kinds; no golden drift in 57 scenarios; architecture score unchanged.
- `features_model`, `features_surface` and `physics_metamorphic` pass. `features_plan` and `guard_pins` fail only on pins the note names; two of those I stood in for to read the rest.
- The structure check refuses the prototype (two long functions, 7 lines). The note says how the fixer pays; no raise is asked for.
- Calls on the replayed day fall by 68,365 only, and stay above the audit baseline (4,807,785 against 4,707,413).
- The design also edits `cop_law.py`, `lockstep.py` and one line of `zone_groups.py`, which the roster does not list.
- Not run: `features.py`, `stress.py`, a real quick solve, a real Pi.
