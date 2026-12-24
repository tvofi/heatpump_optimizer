# RESULT: batchb-4ef3fe42-b2

head=4ef3fe42486c2c7b323f8f04929d6498e7872b9f
target=4ef3fe42486c2c7b323f8f04929d6498e7872b9f
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
tree=f2897fe6a18d22d3742f0b5be1f35ed6fd8d7d74

class_ratchet rc=0 (92 s, logs/000.log)
features_plan rc=1 (187 s, logs/001.log)
features: NOT RUN to its end yet: running for 6 min, last line: ok   #1753: the background callers' steady pairs leave the user's slot and cached answer alone
physics_metamorphic: NOT RUN
guard_pins: NOT RUN
doc_claims: NOT RUN
typing_ruler: NOT RUN
optimality: NOT RUN
finite_boundary: NOT RUN

    the last lines:
    |   ok   planned fuel lists only a priced, registered supplier: no price, a None price or an unregistered source plan none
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
    |   File "./tests/features_plan.py", line 3884, in <module>
    |     _sco_box = {arm: [p.tolist() for p in _sco_om._relaxed_plans(
    |                                           ~~~~~~~~~~~~~~~~~~~~~~^
    |         _sco_box_opt, lambda start: (np.array([1.0, 2.0, 0.5]), _sco_box_scope), _sco_box_scope,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         np.full(3, 2.5), [np.zeros(3)], np.zeros(3), arm)[1]] for arm in ("both", "operand", "unpriced")}
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/optimizer.py", line 279, in _relaxed_plans
    |     plans.append(np.clip(_committed_ends(opt, res), 0.0, headroom))
    |                          ~~~~~~~~~~~~~~~^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/optimizer.py", line 251, in _committed_ends
    |     ends: np.ndarray = res.ends if opt.config.start_price > 0 else np.asarray(res.x, dtype=float)
    |                        ^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'ends'
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: features_plan rc=1: AttributeError: 'types.SimpleNamespace' object has no attribute 'ends'
VERDICT: INCOMPLETE
