Not done: none (PR/comment/merge skipped per job rules).
Status: done
Head: ff3dddf75fad9b623742c85c5bb2d04d621f2ad0
Base: 04b1515cfc1898970e51d47c228030ee41f2e3e3
Code ref: refs/heads/handoff-wip/r13-tank-cold-alarm-agy
Probe ref: refs/heads/probe/agy-g14
- tests/features.py: rc=0 (6454 passed, logs/features.log)
- tests/features_surface.py: rc=0 (1658 passed, logs/features_surface.log)
- tests/entities.py: rc=0 (3535 passed, logs/entities.log)
- tests/doc_claims.py: rc=0 (493 passed, logs/doc_claims.log)
- tests/structure.py: rc=0 (all budgets flat, logs/structure.log)
- tests/plan_view.py: rc=0 (logs/plan_view.log)
- tests/card_drift.mjs: rc=0 (50/50 identical, logs/card_drift.log)
- tools/audit/archscore/score.py --diff: rc=0 (dS +0.0000 NULL, logs/archscore.log)
- tools/audit/seat/mutant_run.py: rc=0 (SURVIVED NULL, 7/7 KILLED, logs/mutant_run.log)
- tools/audit/seat/tmp_paths.py --check: rc=0 (0 refused, logs/tmp_paths.log)
No-tank store omits cold_dhw (byte-identical). Low setpoint uses its own floor.
