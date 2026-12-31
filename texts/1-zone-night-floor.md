# Carry: a zone's own night target keeps the night allowance
Group: R13-NZONE-FULL-MODEL. No live group holds it (roster read at 9ad6e2e294).
Carry: R13-NZONE-FULL-MODEL

What is missing: `zone_solver.own_figures` clips a zone group's night targets at the group's own minimum (`inside`, zone_solver.py:140-151). The house's night floor is `min_temp - night_min_offset` (0.5 K unless set). A group with its own minimum gets no such allowance for its target, though its night bound (optimizer.py:2841) does have it. So the plan may let that room go to 19.5 at night and still aims at 20.

Why it was not dropped: pull request #4964 merged the house part and says of the rest "(The multi-zone solver wiring from `e5d941771290` is deferred until `R12-NZONE-SOLVER` lands on `main`.)" The solver landed with #4952, after #4964. No record of the deferral was found.

Evidence, main 1a7fac2950 (probes/night_probe.py, night-main.txt, night-branch.txt): group minimum 20, night 20, house weekend night 19.5: main aims at 20 on weekend nights, the branch at 19.5. The branch's four checks run on main: three pass, one fails, "own_figures lowers night everyday and weekend bounds by night_min_offset only when min_c is stored, never day" (19.0 where it wants 18.5).

Reach today: small. `zone_groups.py:210-213` refuses a stored group whose night is under its own minimum, so only the weekend case above shows it. With one zone per room it becomes the ordinary case.

Before porting: (1) the refusal in `zone_groups.py` has to accept a night down to the night limit, as the house's form does; (2) `with_house_band` derives a minimum for zones the editor saves without one, and the branch's condition "own minimum stored" would then also hold for those: test that such a zone keeps today's floor.
Control: a group without its own minimum, and every day target, unchanged to the bit.
Source: tag `archive/handoff/r12-owner-night-minimum` (or the branch), e5d9417712; the change is in b08d953bb1 and e5d9417712.
