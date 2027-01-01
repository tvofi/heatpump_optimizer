Fix review: request_changes ba491cec00a9198dcaf08e053ddea48e93f0c973 tests: the scoped gate is red in two scripts, both reds made by this branch; the product code has no finding

Round 1. Base f7caa76e9c7d18a54eca94e51c6b543a459f64d6. The two repairs are test-only. A head that changes only tests needs a delta review, not a new one.

## To change

1. `tests/features_surface.py`: 1 of 1479 red at the head, 0 at the base: "the frequency watchdog's stand-down raises one persistent notice naming the entity".
   Cause: `_sf_stand_down` replaces `_commanded_split`, which the frequency code no longer reads. The branch moved this stub in two scripts and missed the third.
   Settled by: `coord._current_action = {"power": 2.0}` in its place gives 1479 of 1479 (run here, not pushed).
   Carry: r13-hotfix-freq-split
2. `tests/entities.py`: 2 of 3533 red, one cause: the features.py freeze refuses section "R12-SEAM-actuation-feedback part 1" in `tests/features_actuation.py`, "whose home is tests/features_inputs.py".
   Cause: the new check names `pump_signals` and `pump_mode`, so the section now reads three modules of the inputs seam against two of actuation. `tree_refusals` of `dev/audit/harnesses/features_freeze.py`: none at the base, this one at the head.
   Settled by: dropping `pump_mode` alone is not enough (a tie goes to inputs), nor is a section of its own in the same script. With neither module named by the section the refusal is gone for it. Left to the builder: move the check to `tests/features_inputs.py`, or build the signals without naming those modules. I ran no complete repair of this one.
   Carry: r13-hotfix-freq-split

## Product code: settled, no finding

- Finder's harness (sha1 fb6d7a3433355ad08bf1e1daca1b6435ebce2992): 365 of 1410 wrong minutes at the base, 0 at the head; null 0 at both.
- Own arms on the finder's rig, 53, base against head: only frequency writes move, no other write in any arm, no watchdog trip in any. 16 null arms (no select, a combined-mode pump, duty observe or off, frequency observe or absent, heating only) are identical.
- Mode late, never, turned by a person: 0 wrong minutes at the head, in the builder's harness (rerun here) and in my arms for a refusing select, a select unavailable for 90 minutes, and a person's Heating, DHW, Heating + DHW and Auto.
- A person's cooling still blocks: 45 to 150 wrong minutes remain of 174. It is a mode the optimizer does not write, as before.
- Learners: with the meter on the plan's kW, no stored value moves in 9 arms. With the meter following the frequency, stored values do move, because the pump's real draw changes; the frequency map stays 0.00 Hz off in both trees.
- Restart at minute 16, 22, 31, 47 and 77: wrong minutes after the first six are 0, 2, 0, 0, 0 (base 31, 39, 47, 32, 17). The 2 are the five-minute write limit, which starts again at a restart, as at the base.
- Update from v12.0.0: a store written by the v12.0.0 code, loaded at minute 22: 2 wrong minutes after the first six (base 39).
- R13-HOTFIX-LIVE-1 rows of `tests/features_actuation.py`: identical at both ends; its other lines too, apart from the new check (764 to 765).
- Red first: the head's test on the base's code is 1 of 765 red, the new check.
- Own mutants of the new lines: 17 of 19 killed by the changed checks. The two survivors change the default for a missing `power` or `dhw_power` key; those defaults are the base's own, moved.
- Version, manifest, notes heading, golden and claim files: untouched. Merges cleanly with main at 4989674191b5.

## Runs the builder left open, run here

- Scoped gate at the head, against f7caa76e9c7d: 34 scripts selected, red only in the two above.
- Mutation table: inconclusive at the head as it stands, because item 1 makes its baseline red. With item 1 repaired and `tests/features_actuation.py` as the only driver: 2 new sites, 2 killed (`_commanded_split` RETURN_DEL, `_observe_frequency` CMP_BOUND). The full driver set was stopped before any mutant ran. The two pins are not in the branch.
- Closures of `tests/features_actuation.py` and `tests/harness_headers.py` recorded: nothing read that is not committed. The other scripts' closures were not recorded.

## Notes

- Note: sibling: `_commanded_power` still reads 0 kW at a change of duty, so the immersion check and the accuracy forecast miss that interval, as at the base.
  Carry: #5346
- Note: figure: BODY.md's mutation proof still reads MUTATION_TODO, and its gate result is missing.
  Carry: r13-hotfix-freq-split
