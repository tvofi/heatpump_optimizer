# RESULT: pinfast-e-7c0516c9-s1

head=7c0516c9522b6be76637908cbfed33ffc8168779
main=cc91df78ec11cf7c5f508a4e5a3b26733b6c2c34
shard=1/1
state=partial
written=24
survivors=0

26 site(s): 25 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 21 min on 4 workers.

pinned   custom_components/heatpump_optimizer/fuse_advisor.py:43 BOOLOP -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ceee2440 failed what-if on a fresh fuse advisor records the error; R11-SEAM-cycle-reporting-p2 341d807c 0.05 K s
pinned   custom_components/heatpump_optimizer/fuse_advisor.py:43 GUARD_OFF -- killed by tests/features_cycle.py: the fuse advisor's fourteen cases: verdict, instant and caps asked
pinned   custom_components/heatpump_optimizer/fuse_advisor.py:45 GUARD_OFF -- killed by tests/features_cycle.py: the fuse advisor's fourteen cases: verdict, instant and caps asked; a blocked channel asks nothing and says at debug level which mode blocke
pinned   custom_components/heatpump_optimizer/fuse_advisor.py:50 CMP_BOUND -- killed by tests/features_cycle.py: a verdict of this month is fresh one second short of seven days and due at seven
pinned   custom_components/heatpump_optimizer/fuse_advisor.py:52 GUARD_OFF -- killed by tests/features_cycle.py: the fuse advisor's fourteen cases: verdict, instant and caps asked; a verdict in hand is not replaced from the store; a verdict of this mont
pinned   custom_components/heatpump_optimizer/fuse_advisor.py:54 CLAMP_DROP -- killed by tests/features_cycle.py: the fuse advisor's fourteen cases: verdict, instant and caps asked
pinned   custom_components/heatpump_optimizer/fuse_advisor.py:56 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ceee2440 failed what-if on a fresh fuse advisor records the error
pinned   custom_components/heatpump_optimizer/fuse_advisor.py:59 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ceee2440 failed what-if on a fresh fuse advisor records the error
pinned   custom_components/heatpump_optimizer/fuse_advisor.py:66 CLAMP_DROP -- killed by tests/features_cycle.py: the fuse advisor's fourteen cases: verdict, instant and caps asked; the shortfall is the lesser of the breach and the extra cold, 0 when war
pinned   custom_components/heatpump_optimizer/fuse_advisor.py:66 CLAMP_DROP -- killed by tests/features_cycle.py: the fuse advisor's fourteen cases: verdict, instant and caps asked; the shortfall is the lesser of the breach and the extra cold, 0 when war
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:22 GUARD_OFF -- killed by tests/features_cycle.py: the pipeline and the record name the solver's types for the type checker only: a run-time import would load the solver
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:47 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:108 GUARD_OFF -- killed by tests/plan_view.py: - status pill hot-water step: (hvac_action, space active_now, dhw active_now) ('idle', False, False) != ('heating', False, True)
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:117 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 b028ad9d previous plan seeds the fresh optimizer
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:124 GUARD_OFF -- killed by tests/features_cycle.py: the life table: answer, plan, failures, cut step, gate and solves of nine solve lives; buffer untouched: fixed mode in the solve keeps the p
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:130 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:132 GUARD_OFF -- killed by tests/features_cycle.py: a solve the stop killed answers shutdown and counts no failure
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:138 GUARD_OFF -- killed by tests/features_cycle.py: the life table: answer, plan, failures, cut step, gate and solves of nine solve lives; order: one plain run causes its effects in the one or
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:142 BOOLOP -- killed by tests/debug_collect.py: see the driver's own summary
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:142 GUARD_OFF -- killed by tests/features_cycle.py: the life table: answer, plan, failures, cut step, gate and solves of nine solve lives; re-run: a request during the solve is recorded, then 
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:163 GUARD_OFF -- killed by tests/features_cycle.py: the life table: answer, plan, failures, cut step, gate and solves of nine solve lives; buffer untouched: entry released in the solve keeps t
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:166 GUARD_OFF -- killed by tests/features_cycle.py: the life table: answer, plan, failures, cut step, gate and solves of nine solve lives; buffer untouched: fixed mode in the solve keeps the p
pinned   custom_components/heatpump_optimizer/solve_pipeline.py:169 GUARD_OFF -- killed by tests/features_cycle.py: buffer untouched: solver answers failed keeps the plan and its instant
pinned   custom_components/heatpump_optimizer/solve_record.py:18 GUARD_OFF -- killed by tests/features_cycle.py: the pipeline and the record name the solver's types for the type checker only: a run-time import would load the solver
pinned   custom_components/heatpump_optimizer/solve_record.py:86 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/solve_record.py:86 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 

still running: base tests/features.py for 17 min; null tests/features.py for 17 min; custom_components/heatpump_optimizer/solve_record.py:86 CLAMP_DROP tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/solve_record.py:86 CLAMP_DROP tests/features_cycle.py for 0 min
VERDICT: INCOMPLETE
