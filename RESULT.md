INCOMPLETE

Fix review of R13-SYSID-ONE-FIT at 3a84845095448f065625ecbc9e44b2faadc3a968. Blocking points that stand; the long runs are still going.

1. No check drives the wait to its end. Mutant: `_begin_step_phase` waits without emptying `samples`; all 14 checks of the #5475 span pass. Driven through step(): 8 m/s on the first night, calm on the second. The head adopts (0.8 % off); the mutant is refused ("slab mode too slow") and the press is gone. Wanted: one check, a windy night then a calm one, ending in an adopted fit.
2. README.md:304 and docs/how-it-works.md say the experiment waits for a calmer night. That holds only for wind at the end of the settle hour. Wind that rises later lets the run end, the gate refuses it without naming the weather, and `last_run` blocks the next press for 30 days. Wanted: wait there too, or say it in both texts.
