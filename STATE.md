# R13-NZONE-PUBLISH state (2027-01-02 10:00Z)

Code: handoff-wip/r13-nzone-publish = -wip = 71d1e76df450a3cf8c709635dac18858122c1b5d
(main 4989674191b5 merged).

## Done
- Scoped gate on that head: 43 scripts passed, 3 scoped out. closure.py no-copies passes.
  Archscore dS +0.0014 IMPROVES; structure budgets record gains only.
- Review F1, F3 to F9 and the card trial's max_c and problem; F2 carried (BODY.md).
- Finder probe: 1 on main, 0 here (measured before the review fixes).
- Null control over 12 house kinds (measured before the review fixes).

## Left
1. Pins: 0 of 13 judged after about 4.5 h of the run (baselines and null controls only);
   stopped on the lead's note. Sites in PINS.txt. No ledger rows were added by this run.
   Review F8: rooms.py:157 (`i < len(seen)`) is not reached with fewer readings than zones.
2. origin/main has moved: `git merge-tree HEAD origin/main` conflicts in
   www/heatpump-optimizer-card.js (the other files merge; the budgets file by its driver).
   Not merged here; after a merge the gate owes a run.
3. `Fix done:` line and PR handoff.
