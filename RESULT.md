status: done
Not done: origin/main moved to 5d4513b465 (#5825, closure re-record 4e701b95e9) mid-run; not merged (brief targets write-door-joined, unchanged at af587d87d7).
Not run: tests/features_plan.py, full prepr.sh (not listed in brief).
Head: 461d13af4a4a9a7a21047dd5ac9bde7f8b4f586f (refs/heads/handoff-wip/r13-nzone-publish-2)
Base: 29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14 + af587d87d7a325a82ed59e7513e053f143ff5c0d (contains #5824/#5822 7fc49a9bae and #5823 8e8e37da24)
Conflicts: coordinator.py _solve_hubs, tests/features.py relax wiring; unmarked: coordinator.py _solve_readings, tests/features_surface.py _zp_limits. See RESOLUTION.md, TABLE.tsv (132 rows).
- structure: rc 0 (class_excess=13877, inherited=376, max_class=5337, module_excess=16421, seam_cut=273) logs/structure.log
- plan_view: rc 0 logs/plan_view.log; card.mjs: rc 0 logs/card_mjs.log
- card_drift vs write-door-joined: rc 0, 51/51 identical logs/card_drift_joined.log
- card_drift vs origin/main (307d9a2dff): rc 0, 3 claimed / 48 identical logs/card_drift_main.log
- mutation_table --max 0 vs write-door-joined: rc 0, 0 unpinned/13559 logs/mutation_table_joined.log
- mutation_table --max 0 vs origin/main: rc 0, 0 unpinned/13559 logs/mutation_table_main.log
- features_surface: rc 0, 1475 passed logs/features_surface.log
- guard_pins: rc 0, 1248 passed logs/guard_pins.log
- doc_claims: rc 0, 493 passed logs/doc_claims.log
- entities: rc 0, 3529 passed logs/entities.log
- features: rc 0, 6454 passed logs/features.log
- archscore vs write-door-joined: rc 0, dS +0.0014 IMPROVES logs/archscore.log
Logs scrubbed of host path prefixes (<HOME>, <WT>, <user>, <id>); test outputs untouched.
