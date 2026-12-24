Design review: approve 899771efee00dde8dbff380779ccf58b33030d0e

Third round, the delta from c196a2273c7c. It is one file, `design.md`. My first two verdicts (ffba6c6ae7fa, 84f54b6f7994) hold the measurements behind this one.

## The open point is answered

- **One replay gives the level and the ratios**, and one rule splits the heat in every replay of an interval: weighed when every group's calling is known, by the configured shares when one is not, and then only the level is learned.
- **The slabs follow the same rule and have an owner**: `_propagated_slab` returns each group's slab every cycle, and `zone_learning.observed` writes them to `zone_slab_temperatures`.
- **The evidence plan covers it**: a D12 row learns level and ratios together with the first group warmer, with its null, and the share rule in both replays is a mutation target. The bounds, 0.08 and 0.15, leave room over what I measured, +0.05 and 0.10, and the broken forms miss them by far (level 0.32 to 0.42).
- **The fifth consumer** of the residual, `room_source.fold_coefficient`, is named and gets the whole house's mass.

No open point is left from the earlier rounds.

## Decisions

All ruled by the coordinator before this verdict: two parts; Part 1 on batch B, merging learners-sysid-F before its handoff; Part 2 also after R12-NZONE-PHYSICS; one coordinator slot, above the cap; the reading of `sensor_entity` in this group; the level on the whole house; one rule for unknown calling. None is open.

## Notes for the fixer

- The wait after a gap in the calling reports came from my note dr2-2, and I have now measured it (`ev/gap.txt`): one day without calling after ten days of learning, then two days more, three seeds. With no wait the worst ratio error is 0.088, with twelve hours' wait 0.091, with no gap 0.091. So the wait changes nothing I can measure. Leave it out unless Part 2's own test shows a need; the D12 row "calling lost for a day" then asks that the ratios stand still during the gap and are not disturbed after it.
  Carry: R12-NZONE-LEARNER (item dr3-1)

## Not run

The architecture score, any suite, a valve or a wood tank on my own plant, intervals other than half an hour, and a real installation's record.
