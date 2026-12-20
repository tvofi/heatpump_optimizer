Fix review: merge 87b5ab3778df64dedc774634aa974986a3cbfd1a

bus-nonce: c351b97cfd39cb5e2447cd56542df8e5
pending-ci: gate

## Block

none

## Findings

none

## Evidence

- Round 2, a delta review (step 12) of the round-1 verdict `Fix review: blocked b22b0a739556f4d0d85a56662601e3708ebcffcc carry-missing: own-group`. `git diff b22b0a739556f4d0d85a56662601e3708ebcffcc 87b5ab3778df64dedc774634aa974986a3cbfd1a` touches only tests/card.mjs and tests/features_surface.py. No production delta, so the scope does not widen. `review_carry.py` prints FRESH-REVIEW, which is why this delta is reviewed here (ev/checks.txt).
- The prior block is resolved. The own-group carry (the A leg at the buffer's top port, the exchanger return at the heat-pump inlet) is built here. Production already emitted both, through process_plant.py:270 (leg tag), :117 (`{tank}.top`) and :254 (return pipe). The delta pins them with the census `R11-OWNER-TWO-TANK-COUPLING-COP P3: ... (731 cells, 82 two-tank)` and tightens card bullets 4 and 5. The census asserts its own precondition (at least one two-tank cell). The body's Group carries line now ends `Carry: dismissed: built in this diff`.
- The prior Note (Carry 2 / Carry 5, `_FANOUT`) is resolved. The body routes it as built by #4374 (346ae68de9), and that commit is an ancestor of this head.
- At head `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 842 FEATURE CHECKS (surface) PASSED`, the new census ok.
- Mutation proof (step 1). These are the reviewer's own hand mutants. Each was applied alone to a `git archive` copy, and the driver refuses an unapplied mutant (ev/mut_driver.sh). Each was judged by features_surface.py and by card.mjs after plan_view.py:
  - M0 null control: surface `ALL 842 ... PASSED`, card `ALL CARD CHECKS PASSED`.
  - J2: the card's network routes `diverter.a` onto `buffer_tank.mid`. KILLED by `process view (a): the owner's reference plant draws every hydraulics bullet (1-9)` plus the golden.
  - J1: the card routes `dhw_tank.coil_out` into `buffer_tank.bottom`. KILLED by bullets 1-9, the golden and the meter-leg check.
  - P3: process_plant swaps the legs a/b. KILLED by the new P3 census, P1 meter_leg, card C1, bullets 1-9 and the golden.
  - M1: process_plant `_tank_port` lands on `.mid`. KILLED, by the existing P1 3-way check (a broad mutant).
  - Not re-run here: the fixer's claim that J1 and J2 pass b22b0a73's older bullets (the failing-first gap). It is plausible from the diff, which replaces `(top|mid)` and the any-lane-L source.
- Step 5: VERSION, manifest.json and RELEASE_NOTES.md are untouched three-dot (0 paths). The delta moves no golden or claim file.
- Step 13: `git merge-tree --write-tree origin/main 87b5ab3778df64dedc774634aa974986a3cbfd1a` exits 0 against origin/main 93a8170c3d.
- Step 12: the live head over REST is 87b5ab3778df64dedc774634aa974986a3cbfd1a, unmoved.
- Step 16: not reached; no actuator write in the delta.
- CI (step 11): the digest at render showed these owed contexts red: `gate`, `tests / mutation`, `tests / coverage-ratchet` and `budget-raise-gate`. The body's `## Red checks` answers each as stacked predecessor #4333's (its unpinned sites, its coverage, its raise under mandate 7761231887). The delta adds no production line. `merge_train.py classify 87b5ab3778df64dedc774634aa974986a3cbfd1a --pr 4359` has printed `WAIT 87b5ab3778df64dedc774634aa974986a3cbfd1a pending: gate red: none` (rc 3) at every poll since 19:47 UTC (ev/classify.log).
- Not re-derived: prepr, golden drift, structure and archscore figures at this head. The delta is test-only, and these are CI's heavy runs or carry from round 1's re-derivation at b22b0a73.
