# State, design-r13-speed
Base: hotfix-joined d162a52a6; predecessor step-kernel-wip 4e0551214. Done: findings read, baselines, two prototypes (proto/).
- exact-walk.patch (on 4e0551214): a step walked without the tanks' bounds, bounds asked once per span as arrays, the step where one binds walked again with them. 23 houses equal to the bit (eq2.py), one tank 1.5 to 2.2 times faster; two tanks still slower than before.
- mat.py: one matrix per sub-step. 2.9 times faster per gradient, but ends on another plan (cost +0.04 % in valve_storage): ruled out.
Full solve, 35 l: 154.6 -> 63.6 Pi s, same plan to the bit (earlier form of the exact walk).
Next: two tanks' speed; then tests/golden.py on the patch; then the note.
Ruled out: merging the starts' batches (MAX_BATCH_ROWS holds memory down on purpose), adjoint gradient, coarser sub-step.
