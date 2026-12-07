Thank you for the report, @rasenschachmatt.

What you see is how 10.2.1 works. The performance map replaces the nominal COP curve, and the COP is interpolated from it as described above. One correction factor, learned from your power readings, still multiplies the map, so that the plan follows what your installation measures where that differs from the data sheet. Saving the map restarted that factor from the configured value with no samples, which is why the learning shows as started again. It is described under [Performance map](https://github.com/tvofi/heatpump_optimizer/blob/main/docs/configuration.md#performance-map) in the configuration guide.

Two changes are planned in the second part of this feature (`R11-OUTSIDE-COP-SOURCE-P2`):

- a switch that turns the learned correction off, so the plan uses the map alone;
- wording on the card that says a map is in force and that the learned value is a correction to it.

Your comment is recorded with that part. Its place in the plan is on the public plan page: https://tvofi.github.io/heatpump_optimizer/plan/

If the messages in your screenshot are somewhere other than the card's Health section or the two "Learning … COP" sensors, please say where, and that place is covered too.
