"""Step 5: every scenario of tests/stress.py's sweep once: the counts, kernel and solve CPU and objective its per-call channels read."""
import sys, json; sys.argv=sys.argv[:1]
import plants, stress
for c in stress.sweep_combinations():
    c=dict(c); l=c.pop("label"); r=stress.build_case(**c); x=r["result"]
    print(json.dumps([l,r["solver_evals"],r["solver_simulate_steps"],r["solver_kernel_ms"],r["solve_cpu_ms"],getattr(x,"objective_value",None),float(x.predicted_cost)]),flush=True)
