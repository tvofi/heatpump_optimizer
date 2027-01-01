Design done: 760f1c82d32ecaf3637b425fd855bb5440c2c5a7

Note: design.md on refs/heads/design/r13-hot-water-step; prototypes and measurements beside it in spike/. Base: main 4989674191b5.

What it says
- One function owns a charge's heat, outlet limit included; the objective walks the tank once per plan. Largest buffer gap 2.7951 to 0 K (#5115).
- One settling pass after the planner's last stage drops, moves or adds whole steps: #5327 1.2489 to 0.1082 SEK, #5330 1.02 to 0, #5333 5.08 to 1.66.
- The least-run stage walks only as far as it reads: 30444 to 17618 tank steps on 48 h (#5437).
- The no-rise verdict waits one step and asks the plan whether a rise was due: 191 of 350 wrong to 0.
- Cold two-zone houses: no planner fault. All the shortage lies outside the use windows. The bound of 49f6d69ba0 is not taken.

Controls, each against main
- 1, 68 own-tank houses, 3 price seeds (204 plans): nobody misses more; 0.07 SEK a day cheaper.
- 2, 54 store houses, 3 price seeds (162 plans): nobody misses more, 28 miss less; 0.15 SEK a day cheaper; rooms 0.49 K h a day colder on average.
- Mixed tanks with a part-load derate, 16 plans: one misses 0.07 K h more, three miss less.

Weak points for the reviewer
- The colder rooms sit in mixed tanks with a 45 C outlet limit on cold days. The old plan counted heat the pump cannot give.
- One of 18 cold mixed-tank plans scores 5.55 worse on the solve's own objective: its rooms' descent ends elsewhere. The fixer runs it again.
- Work: +0.10 s of 2.7 s a solve, +0.27 s of 2.3 s at 48 h, before the lazy stage gives some back.
- Not measured: a coil house in the controls, and carries 0, 2, 4, 11, 18, 19, 22, 24. The prototype's tank start and draws come from the harness, not through the real call.
- R13-SEAM-SOLVE-RECORD is not built; the note must be read again against its merged diff.

Questions only the owner can answer
1. A home whose heat pump cannot make water as warm as the tap is set to: should it pay 10 to 14 SEK a day for water 0.1 degrees warmer on average? The design says no.
2. A mixed combi tank whose owner has not answered that it is mixed runs clearly short of hot water. Should the program keep asking until it is answered? It belongs to R13-SETTINGS-TABLE.
