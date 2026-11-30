from heatpump_optimizer import mixing_valve as _mv  # noqa: E402
from heatpump_optimizer.optimizer import (  # noqa: E402
    HeatPumpOptimizer as _StoreOpt,
    OptimizationConfig as _StoreCfg,
    OptimizationResult as _StoreRes,
    _Horizon,
    _price_ranked_start,
)
_n234 = 8
_dt234 = 0.25
_z234 = np.zeros(_n234)
_p234 = np.array([3.0, 0.4, 2.0, 1.2, 4.0, 0.2, 1.8, 0.9])
_st234 = ThermalState(
    room_temperature=21.0, upper_floor_temperature=21.0,
    lower_floor_temperature=21.0, slab_temperature=23.0,
    buffer_tank_temperature=55.0, outdoor_temperature=-2.0,
)
_opt234 = _StoreOpt(
    ThermalModel(ThermalParameters(
        two_zone_enabled=True, buffer_tank_volume=35.0,
        mixing_valve_mode=_mv.MODE_MANUAL, buffer_max_temp=70.0,
        cop_flow_carnot=True,
    )),
    _StoreCfg(horizon_hours=2, time_step_minutes=15,
              target_temp=21.0, min_temp=17.0, max_temp=23.0),
)
_caps234 = np.full(_n234, 1.0)
_prev234 = np.array([0.8, 0.9, 0.7, 1.2, 0.6, 1.5, 0.5, 0.4])
_clipped234 = np.minimum(_prev234, _caps234)
_bang234 = np.minimum(
    _price_ranked_start(
        _p234, float(np.sum(_clipped234) * _dt234),
        _opt234.model.params.max_electrical_power, _dt234,
    ),
    _caps234,
)
_h234 = _Horizon(
    initial_state=_st234,
    prices=_p234,
    outdoor_temps=np.full(_n234, -2.0),
    wind_speeds=_z234,
    precipitation=_z234,
    solar_radiation=_z234,
    start_time=datetime(2026, 1, 15),
    n_steps=_n234,
    dt=_dt234,
    comfort_targets=np.full(_n234, 21.0),
    temp_min_bounds=np.full(_n234, 17.0),
    temp_max_bounds=np.full(_n234, 23.0),
    step_hours=np.arange(_n234) * _dt234,
    solar_gains=_z234,
    heat_loss_factors=np.ones(_n234),
    forecast={
        "future_solar_energy_kwh": 0.0,
        "solar_peak_indices": [],
        "pre_heat_urgency": 0.5,
        "solar_reduction_factor": 1.0,
        "wind_anticipation_factor": 1.0,
        "rain_anticipation_factor": 1.0,
    },
    t_start=0.0,
    power_caps=_caps234,
    extra_starts=(_clipped234, _bang234),
)
from heatpump_optimizer import optimizer as _f21_optmod  # noqa: E402
class _Min234:
    def __init__(self, x):
        self.x = x
        self.success = True
        self.message = "ok"
        self.nit = 0
        self.nfev = 1
        self.fun = 0.0


