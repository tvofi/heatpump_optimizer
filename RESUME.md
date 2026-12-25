# Resume note: r12-fix-cycle-mean-draw-r2

Code head: ea7c31a7c2b128e4dbf9ca697ad85f329abd8597 at `handoff/r12-fix-cycle-mean-draw-r2`, final. Two refusals of the body stay, and no edit of this branch answers either:

1. The body lint measures the architecture score of the stack, because batch D edits `tests/features_frozen_budgets.json`. The scorer of `main` at `88b4b39842` (#4862) does not finish on batch D's tree: its memory grew steadily to 12.6 GB in 24 minutes, still in `hub_solve_writes` when traced. The run was then ended by a memory limit set on it, so the lint reads "could not be measured". Question: is the metric repaired on `main` first?
2. The carry check refuses `R12-SEAM-actuation-feedback` as no group. It takes the round from the newest roster on `main`, which is round 11's. The group is on `handoff/audit-r12-roster`. The two carries are in the body's `## Forward-carry` and are not yet in the group's brief.
