VERDICT: INCOMPLETE

# ciproxy-job-solver-tank-credit-r6-suites: round-12 suites, head 858965462243bf857608ee04154ce03711103231

head=858965462243bf857608ee04154ce03711103231
base=72bbd506fb82a6de13ddf0c3c8f19e3e35a40bc1 (72bbd506, worktree of the one commit below head)
tree=9a10e87d00b1881e967f894a51e32b789e322830
stage=after features_plan
env: PYTHONPATH=tests/hastub, python3 Python 3.14.7, homeassistant not installed

## Planned commands
- tests/features_plan.py: rc=1 ok=0 FAIL-lines=0
- tests/features.py: NOT RUN
- tests/features_model.py: NOT RUN
- tests/guard_pins.py: NOT RUN
- tests/optimality.py: NOT RUN
- tests/manual_plan.py: NOT RUN
- tests/entities.py: NOT RUN
- tests/golden.py: NOT RUN

## Base 72bbd506 reruns of the reds
- base tests/features_plan.py: rc=0 ok=0 FAIL-lines=0

## Reds on head: FAIL lines with the 3 lines after, and the last 40 lines of the log

### tests/features_plan.py (rc=1)
```

last 40 lines:
    |   ok   space-only solve: a priced fire lowers the planned saving by price x the burn's kWh, and doubling the price doubles the drop
    |   ok   space-only solve: the firewood price moves no plan: schedules and objective equal the unpriced solve's
    |   ok   space-only solve: no price, or a price with no fire forecast, keeps the saving bit for bit
    |   ok   hot-water joint solve: a priced fire lowers the planned saving by price x the burn's kWh, and doubling the price doubles the drop
    |   ok   hot-water joint solve: the firewood price moves no plan: schedules and objective equal the unpriced solve's
    |   ok   hot-water joint solve: no price, or a price with no fire forecast, keeps the saving bit for bit
    | 
    | -- The descent's capacity threshold (R11-HOTFIX-SOLVE-COST)
    |   ok   the descent's softplus width is the design's 0.002 kW: on each of four BLAS kernels it cuts shoulder/tariff+pv+cycle's committed evaluations to at most 0.76x the hard hinge's, where 0.0005 kW leaves 1.10x on one; a wider one moves more plans further
    |   ok   the descent's threshold excess is the hard hinge but for at most hinge_kw * ln 2, reached at the threshold
    |   ok   peak_cost_batch is peak_cost_smooth on every row under the descent's softplus threshold, bit for bit
    |   ok   the scored capacity term keeps the hard threshold, and a descent's takes the softplus, scalar and batch alike
    |   ok   the objective twins agree row for row, bit for bit, on a descent
    |   ok   and that walk reaches the threshold, where a descent prices differently from the scored objective
    | 
    | -- R11-SEAM-solver-coopt: a first solve publishes at most each descent arm alone
    |   ok   a first solve with a stop priced publishes at most each descent arm run alone through every stage call (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)
    |   ok   the branched solve scores the operand and the unpriced arm exactly as each runs alone, descends once from the first call's starts, one descent and its result per single-arm stage call, and ships the winning arm's availability and hot-water requirement (R11-SEAM-solver-coopt)
    |   ok   each descent arm starts from the solve's entry availability, requirement and combi hot-water fraction, the lowest ships with its own, and an unbranched solve runs the both arm alone (R11-SEAM-solver-coopt, R11-SEAM-combi-split)
    |   ok   the all-off arm ships, with its own state, only where it scores lower than every descended arm by more than the 1e-9 tie margin; a tie ships the descended plan (D0-s3-02)
    |   ok   a branched combi solve keeps the shipped arm's hot-water fraction, not the last arm's, and publishes the last solve's (R11-SEAM-combi-split)
    |   ok   a branched first solve publishes at most the same solve unbranched, and only the first solve branches (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)
    |   ok   a first solve under a space-power cap that does not throttle still branches over the descent arms and publishes at most each arm run alone (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)
    |   ok   no solve branches over the descent arms under a manual pin, a throttled cap, no priced stop or no priced start, and each ships today's plan bit for bit (R11-SEAM-solver-coopt)
    | Traceback (most recent call last):
    |   File "/home/user/heatpump_optimizer/tests/features_plan.py", line 4168, in <module>
    |     _sco_box = {arm: [end.tolist() for p in _sco_om._relaxed_plans(
    |                                             ~~~~~~~~~~~~~~~~~~~~~~^
    |         _sco_box_opt, lambda start: (np.array([1.0, 2.0, 0.5]), _sco_box_scope), _sco_box_scope,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         np.full(3, 2.5), [np.zeros(3)], np.zeros(3), arm)[1] for end in p] for arm in ("both", "operand", "unpriced")}
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 315, in _relaxed_plans
    |     res = descend(scope, starts, _RELAXED)
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 310, in descend
    |     return _descend(opt, at, begin, dhw_plan, descent, memo)
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 275, in _descend
    |     opt._evaluations += res.evaluations
    |                         ^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'evaluations'
```

## Reds on base: the same, so that only new reds count

## end of record
