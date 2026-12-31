Fix review: merge d80588f0e958218565f31c69e6af301c52c4386d

Round 2, on the delta since 4d2b45880f581946117fc3b8cec153e648504571. The brief gave no bus nonce, so none is stated. The head was re-read before publishing and had not moved. The harnesses are the reviewer's own (round 1's, plus extra.py, first.py, firstwalk.py, pins2.py here); the frontier script is the repository's.

## Answers to the brief

1. **Both blocks are closed.**
   - thread.py: 0 stale houses in both windows on all 10 houses; the previous head shows its stale fields again in all 10.
   - crash.py, 45 s each: 0 exceptions and 0 stale at rest in 40,660 steps at this head; 270 exceptions and 18 stale in 38,242 at the previous head; 0 and 0 in 31,418 at v12.0.0. So the run had power. The step counts are far under round 1's 2.0 million; the cause was not looked for, and the previous head's 270 show they are enough.
   - stale.py: 0 stale of 12,921, apart from the 16 bypass rows known from round 1; 760 when assignments leave the stamp alone. Same on the joined tree.
   - ident.py: 600 cases, digests equal at this head, the base, v12.0.0 and the joined tree; no errors.
2. **The different remedy is sound.** extra.py: parameters rebuilt from `__dict__` (raw and through the constructor), copied, deep-copied, replaced, pickled with protocols 2 to 5, from a stepped and an unstepped source, edited on either side and swapped, or assigned before their first plant: 26,080 comparisons, 0 stale; 6,950 with the harness's own perturbation. The order holds by reading too: an assignment writes the value and then looks for the stamp, a new plant takes the stamp and then copies, so an assignment that finds no stamp has its value in the copy.
3. **Both new pins are red without their line, each alone** (pins2.py). The twelve recorded sites are killed: eleven by the step-speed pins, `assign_dropping_stamp.BOOLOP` only by the whole script, which ends in a TypeError where it rebuilds parameters from `__dict__`.
4. **The golden question: yes.** Strict mode exits 1 on the base too, and the output of base and head is identical byte for byte (sha256 8ef14a244cfd...). It is the environment, not the fix.
5. **Join with main.** Joined with 718a1296a7: guard_pins, features_model, structure and golden in drift mode all pass; no unclaimed drift, no stale fixture, `env_drift.py --all` passes. Main moved to 9fdad610b6 during the review: only `tools/policy/check-wave-script.mjs` changed, and the head merges with it without conflict. No suite was re-run on that second join.
6. BODY.md and TITLE.txt are beside this file. The body carries an `## Architecture score` section, because the arch-score check refuses this head without one: reflective_writes 13 to 15 and computed_attr_access 26 to 27, dS +0.0000. Both rises come from the mechanism itself. The licence box is ticked as in the earlier bodies; whoever opens the pull request makes that statement. The arch-score gate passes on it. The body lint passes on the joined tree; at the bare head it refuses the carry, because the round-13 roster is on main only, so the branch needs main joined in or the lint run on the merge. Its one carry to R12-ONE-ENGINE-CPU is not yet in that group's brief in dev/programme/rosters/wave-r13-groups.json; it has to be written there by the merge.

## Notes

Note: first-step: a first step on new parameters adds the `_stamp` key, and a deep copy of them in another thread at that moment raises RuntimeError: 13,677 of 100,221 copies in first.py, 0 at base and v12.0.0 there. Not a new kind of fault: firstwalk.py, which places the step inside the copy, raises at v12.0.0 and at the base in 7 of 10 houses, through their own cache keys; the head adds the three without a valve or second store (1z, 1z-radiators, 3z). It is loud and never a wrong plan. A second trace of the thread hand-overs, like round 1's, found none that shares live parameters; a few closures were not followed to the end (away.py, sysid.py step_detached, setup pages). The docstring's "Never removed" is true; "never resized" would not be.
Carry: dismissed: no shared caller found
Note: time: the slowest runner may still end above 240 s. Frontier, three rounds side by side on pinned cores with the cores rotated, CPU seconds, base / previous head / this head: 208.4 / 177.7 / 163.6, 225.8 / 168.7 / 172.9, 237.8 / 185.4 / 188.3. Head to base 0.77 to 0.79; no loss against the previous head. Scaled: 262 s becomes about 206 s, 342 s about 269 s. An earlier unpinned pair of rounds read worse (base 206.9 and 201.0, head 168.6 and 189.5); this box swings by more than 10 %.
Carry: R12-ONE-ENGINE-CPU
Note: step: one zone 10.6 us here against 17.4 at the base; the goal of 9 us is not met on this box, and was met on round 1's faster one (8.3).
Carry: R12-ONE-ENGINE-CPU
Note: gate: the builder's scoped gate ran at the previous head and was not repeated by anyone at this one; the pull request's own checks have to answer it.
Carry: dismissed: the pull request's checks run it

Not done: no full gate and no whole mutation table here, as the contract says.
