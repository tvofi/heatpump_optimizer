# State, design-r13-speed
Done: brief, kernel (step-kernel-wip 4e0551214), findings read. Baseline times running on hotfix-joined d162a52a6 and step-kernel-wip 4e0551214.
Next: prototype the valved walk so: walk a span's sub-steps without the tank's bounds, ask the bounds once over the whole span as arrays, walk again with them only the step where one binds. Equal to the bit.
Ruled out: derivative by adjoint (moves every plan), a coarser sub-step (moves plans).
