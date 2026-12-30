INCOMPLETE. Early reading of the big batch at the preview d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc (22fe976d3a..d3371c25c8 without ba0c4087f6)

Checkpoint 1. Established so far:

1. 42fc1106bf, tank_memory.py `stand_in`/`async_fallback` and pump_arbiter.py `_effective`: a uniform store or a tank in tank whose ONLY probe is entered as the buffer probe is no longer read there. After a restart the kept 49.3 C becomes an assumed 45.3 C, and a hot-water run is judged without a reading: a store standing at its set-point (50 C) is booked as charging (base: not). `tank_levels` still reads that probe, so the two disagree. out/probes4_head.txt, out/probes4_base.txt.
2. Same commit: after a restart the lower part of a uniform store or tank in tank is planned at 20 C whatever the store holds. First day's plan on the field house at 2 C: 15.13 against 12.29 (tank in tank), 23.98 against 21.91 (uniform). With two probes base read it right.
3. d6f76350ab, zone_physics.py `_worst_substep_rate`: tests/features_surface.py:11163 is red, 3877 sub-steps where it wants 1. Green at 22fe976d3a.
4. Cured, finder's harness or own matrix: the notice for a store maximum (19 of 160 cases named the wrong limit at 22fe976d3a, 0 now), the options page's refusals, the lone step without a valve.

Still running: whole test files, mutants, lives at -10, 2 and 7 C.
