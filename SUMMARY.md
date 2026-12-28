bus-nonce: 72c13e71
job: r12-post1500-w3-fix-4951-4962-r6-duty-switch
status: done
fix: custom_components/heatpump_optimizer/duty_switch.py: imported PLAN_STEP_MINUTES from .plan_step (not .const, where it does not exist)
refs:
  handoff/r12-pr4951-r6: 20a4e5807b26aacdbe84e02dd8e2031420b1996e (base 00464d2915d0be7d5b398530c93e30582bb06d1c)
  handoff/r12-pr4962-r6-on-4951r6: 894dc159440a3e3e5dc0619c6f956c64f0486b31 (base 26e105a868c72ce1ec3388c52f7f5dce442eea43, merged 20a4e5807b26aacdbe84e02dd8e2031420b1996e)
checks_4951_r6:
  guard_pins.py: PASS
  structure.py: PASS
  closure.py no-copies: PASS
  mutation_table.py --scope changed --base origin/handoff/r12-pr4970-r9 --max 0: FAIL (805 unpinned vs 247 at e760bbdd5d; 564 pre-existing from branch diff, 0 added by 1-line import fix)
  mutation_table.py --scope changed --base origin/handoff/r12-pr4951-r5 --max 0: FAIL (805 unpinned vs max_unpinned_sites=779, pre-existing)
checks_4962_r6:
  guard_pins.py: PASS
  structure.py: PASS
  closure.py no-copies: PASS
