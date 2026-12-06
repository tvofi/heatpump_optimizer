RV-D0 schema re-intake, round 11 -- main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22, baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692

D0-s1-01 | status_at_main=reproduced | vote=verify | severity=medium | race.py gap at main 1.04297 (winter_typical, = finder), 1.06599 (winter_moderate); baseline byte-identical; perturbation 1.04297 -> 0.284882, flat 0.255775 unmoved; V2 end-to-end shipped objective drop with anchored seeds 0.758088 (wt), 0.230915 (wm), 0 (flat), comfort cost 0. The refactor did not close the gap: the shared builder _space_only_starts serves only _optimize_space_only, and _solve_space (optimizer.py:5112) still anchors on init_base.

RETURNED 07d651a5404db6aba654b9a611e7740830641700 refs/heads/handoff/audit-r11-reverify-D0
