from datetime import timezone  # noqa: E402
from unittest import mock as _sa_mk  # noqa: E402
import heatpump_optimizer.optimizer as _sco_om  # noqa: E402
_SCO_PAIR, _SCO_OFF, _SCO_STEPS = (1.0, 0.0), (501.0, 0.0), np.arange(96)
_sco_real_owd = _sco_om.HeatPumpOptimizer._optimize_with_dhw
def _sco_solve(clamp=False, pair=_SCO_PAIR, cost=0.3, valve="none", pins=None):
    """The scan's house at -2 degC: the optimizer and its published result."""
    params = _sco_om.ThermalParameters()
    params.mixing_valve_mode, params.buffer_tank_volume = valve, 750.0
    params.valve_write_configured = valve == "smart_write"
    params.min_electrical_power, params.max_electrical_power, params.dhw_enabled = 1.5, 5.5, True
    cfg = _sco_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost)
    cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = pair, _SCO_OFF
    opt = _sco_om.HeatPumpOptimizer(_sco_om.ThermalModel(params), cfg)
    outdoor = -2.0 + 3.0 * np.sin(2 * np.pi * (_SCO_STEPS - 50) / 96.0)
    return opt, opt.optimize(inputs=solve_inputs(
        initial_state=_sco_om.ThermalState(
            room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
            slab_temperature=21.0, outdoor_temperature=float(outdoor[0]), buffer_tank_temperature=30.0,
            dhw_temperature=45.0, dhw_hours_since_legionella=20.0),
        prices=1.3 + 0.9 * np.sin(2 * np.pi * (_SCO_STEPS - 30) / 96.0), outdoor_temps=outdoor,
        start_time=datetime(2026, 1, 10, tzinfo=timezone.utc), dhw_pins=pins))
_sco_cb_real_lo, _sco_cb_seen = _sco_om._lowest_arm, []
def _sco_cb_lo(opt, through, branch):
    arms = []

    def spy(arm):
        got = through(arm)
        arms.append((got, opt._combi_dhw_fraction))
        return got

    shipped = _sco_cb_real_lo(opt, spy, branch)
    _sco_cb_seen.append((branch, [f for got, f in arms if got is shipped], opt._combi_dhw_fraction,
                         [f for _, f in arms]))
    return shipped
def _sco_cb_branched(self, h, planner):
    return _sco_real_owd(self, _hdr_with(h, branch_descents=True), planner)
_sco_flags = []
def _sco_flagged(self, h, planner):
    _sco_flags.append(getattr(h, "branch_descents", None))
    return _sco_real_owd(self, h, planner)
