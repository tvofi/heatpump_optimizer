VERDICT: INCOMPLETE

head=1a99926ea056439ce170b2eb9387240d8ff73da3
target=ciproxy/d2-late3-1a99926e-tests (trial tests, read-only)
main=638ef80fdb1f990188cb8d0341f410251e81b5bf (merge-base at claim time)
tree=fb4f28fa3245be17bab828e9f2b9b15014e9c556

## Planned commands
- env PYTHONPATH=tests/hastub python3 tests/features_dhw.py  NOT RUN
- env PYTHONPATH=tests/hastub python3 tests/features_model.py  rc=1  seconds=53
- env PYTHONPATH=tests/hastub python3 tests/features_plan.py  NOT RUN
- env PYTHONPATH=tests/hastub python3 tests/features_surface.py  NOT RUN
- env PYTHONPATH=tests/hastub python3 tests/features_inputs.py  rc=143  seconds=103
- mypy/pyright type check over custom_components/heatpump_optimizer: ABSENT (CI's pinned .venv-typing is not on this box; the system mypy is not the pinned one, so not run)

## Failures and controls
### tests/features_model.py rc=1: last 40 lines
    |   ok   a simulation carries the hot-water requirement where a disinfection cycle takes it over a combi store's limit, and only there
    |   ok   the solver hands its simulations the hot-water plan's draw, and nothing where there is none
    |   ok   4769 sweep: no modelled store passes its own ceiling at full power or its floor at the tap, over every plant shape
    |   ok   4769 sweep: a wood tank stays between inlet and its 95 C ceiling, and every COP reader at or under Carnot over -25..20 C
    |   ok   no derate takes no factor, no flux asks no bound, a step takes one COP, and a light unvalved slab reads alike in the batch
    |   ok   a space-off step publishes its bare COP whatever hot water draws
    |   ok   a wood tank's batch track is the scalar walk's
    |   ok   the combi's floor is the lower of inlet and room: a room under the inlet lets the tank give more
    |   ok   flow_setpoint_for_level: idle, a missing or non-finite figure and a thin band hold the ceiling; between them it slides; a floor above the ceiling never lifts it
    |   ok   near the outlet's ceiling the taper binds the forward law, its per-COP reading, and the top-up, which never turns negative
    |   ok   a zero COP prices a refill, a battery charge and a step finitely, at the floor each reads COP at
    |   ok   the combi flux a published plan is scored on is derated at space + hot water, one and two zones; at derate 0 the level is not read
    |   ok   the flux exchange hands the space step a combi flux derated at the level of both legs
    | Traceback (most recent call last):
    |   File "/home/user/heatpump_optimizer/tests/features_model.py", line 7768, in <module>
    |     _pl_opt._combi_flux_exchange(
    |     ~~~~~~~~~~~~~~~~~~~~~~~~~~~~^
    |         _NS_P6(model=_cl_m, config=None, _pv_surplus=None, _price_known=None, _dhw_requirement=None, _space_avail=None,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     ...<2 lines>...
    |                heat_loss_factors=None, solar_gains=None, room_heat_kw=None, second_source=None),
    |                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         _NS_P6(charge_runs=None, builds={}), _lx_sp, _lx_dw, np.ones(4), 5.0)
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 2062, in _combi_flux_exchange
    |     space_net, best = None, walked(dhw_power)
    |                             ~~~~~~^^^^^^^^^^^
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 2057, in walked
    |     return _walked_breach(opt, h, draw_rates, beside(schedule), schedule, opt._dhw_requirement), schedule, _arm_state(opt)
    |                                               ~~~~~~^^^^^^^^^^
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 2038, in beside
    |     return _left_beside(h, space_power, schedule, p_max) if store.limited else space_power
    |            ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 1972, in _left_beside
    |     kept: np.ndarray = np.minimum(space, np.maximum(0.0, _pump_top(h, p_max, space.size) - dhw[:space.size]))
    |                                                          ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 1966, in _pump_top
    |     top: np.ndarray = np.fmin(np.full(n, p_max), _padded(h.power_caps_extra, n))
    |                                                          ^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'power_caps_extra'

## Log files
- logs/features_dhw.log
- logs/features_model.log
