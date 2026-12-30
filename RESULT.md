COMPLETE

design: r13-one-date. Read design.md first; it is the note. Base: `origin/main` dfbf802919299ce411797f86236c64797bddbb83.

- A rule does better than "remaining groups divided by the 72 h rate", in the middle of both rounds only: typical miss 126 h against 320 h (round 10) and 109 h against 321 h (round 11). In the last five
  days the simple rule misses by less: 34 h against 166 h, and 22 h against 37 h. Two rounds are two, however many points.
- The 80 % date held at 0.73 of round 10's dated points and 0.82 of round 11's with the factor fitted on the other round (needed: 0.70), and at 0.80 and 0.93 with the constant proposed, which was chosen with both rounds in view.
- With every refusal, round 10 has a date at 15 of 110 points and none in its last five days; round 11 at 45 of 107.
- On round 12's roster at 30 December 18:00 UTC the tool gives no date: a closed group has an unmarked carry.
- Two of the seven refusals (groups not checked, closure audit open) have no marker in the tree and were not tested. The design adds the markers.

Limits: roster states are read once an hour, so a group opened and closed inside one hour is not counted. Repairs are counted by branch name (hotfix, main-red, main-green, repair, late-fix), which can miss some.
main's run results are GitHub's present conclusion of each run, so a run repeated later counts by its last attempt. archscore and the structure ratchet were not run: no production code changed. `brief_lint.mjs` reads roster files only and cannot read a note;
every path the note names was checked to exist at the base instead.

Files: `tables.txt` (tables A to H), `one_date.py` (`--test`, `--now`, `--self-test`), `points.json` (its facts), `extract.py` and `main-runs.txt` (how the facts were read).
