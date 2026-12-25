Fix review: merge 9ca18d95b7c5fea8e26b8d6c28c4352db0df7676
pending-ci: gate

One condition in `_lowest_arm`: the all-off arm is ranked only when the best descended arm solved. It never descends, so it always reads "optimal"; since v11.1.0 a failed plan ranks at infinity, and the all-off plan then won over every failure.

Own harness, `ev/descents.py`, one-zone house at about -3 degrees, with and without hot water, with and without a start price, on v11.1.0 and on this head:

- Every descent raising, with hot water: v11.1.0 ships "optimal" with 0.0 kWh of heating; this head says "failed (descent broke)", so the coordinator keeps the last plan and counts the failure. Without hot water both say failed.
- Only the first descent raising: solved, with the same plan as with none raising.
- Null control, none raising: heating, hot water and set-points equal to the last bit on both, and the same number of descents, in all four houses.

The author's two checks fail for the reason they state where the condition is taken out, as read. Not run by me: the feature scripts, the mutants, stress.

- Note: `_avoid_priced_switches` can let a cheaper failed candidate replace a solved plan. The result says failed, so a solve is lost and no wrong plan ships. Carry: R12-CLASS-CLOSE-PRODUCT
