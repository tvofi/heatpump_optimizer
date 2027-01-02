"""The functions that change themselves, old text and new, for ``step_input_move.py``. Trial code of R13-STEP-INPUT."""

P = "custom_components/heatpump_optimizer/"

EDITS = {
    P + "zone_physics.py": [
        ('''class DhwWalk(NamedTuple):
    """Timing, draws, valve targets and trail for :func:`uncoupled_dhw_tracks`."""

    hours: np.ndarray
    dt_hours: float
    draw_rates: np.ndarray
    valve_targets: np.ndarray | None
    trail: WalkTrail | None
''', '''class DhwWalk(NamedTuple):
    """How a coupled walk is stepped: its clock, the tank's draw (kW per step; ``None`` the pattern's own), the valve's
    targets, and an earlier walk of the same day to take up (``WalkTrail``)."""

    step_hours: np.ndarray | None = None
    dt_hours: float = 0.25
    draw_rates: Any = None
    valve_targets: np.ndarray | None = None
    trail: WalkTrail | None = None
'''),
        ('''        return None
    space, dhw = (np.asarray(plan, dtype=float) for plan in plans)
''', '''        return None
    hours = np.asarray(walk.step_hours, dtype=float)
    space, dhw = (np.asarray(plan, dtype=float) for plan in plans)
'''),
        ("    SourceStep, StepLimits, ZoneCircuits, buffer_charged,", "    MeteredStep, SourceStep, StepLimits, ZoneCircuits, buffer_charged,"),
        ("valve_targets=walk.valve_targets, step_hours=walk.hours)", "valve_targets=walk.valve_targets, step_hours=hours)"),
        ("hour_of_day=float(walk.hours[i])", "hour_of_day=float(hours[i])"),
        ('''class StepInput(NamedTuple):
    """Scalar inputs for one prepared single step."""

    electrical_power: float
    outdoor: float
    wind: float
    rain: float
    sun: float
    humidity: float | None
    ext_kw: float
    source: SourceStep | None
    room_heat_kw: tuple[float, ...] | None
    level_kw: float | None
    measured_kw: float | None
    valve_target: float | None
    hour_of_day: float | None
''', '''class StepInput(NamedTuple):
    """What one step is run under: the pump's electrical power, the weather, and what else heats or holds the house.

    ``None`` is the model's own: ``humidity`` (#21) and ``hour_of_day`` (#53) the configured values, ``valve_target`` the
    configured set-point, ``level_kw`` the power itself. ``measured_kw`` is the pump's metered heat (#2016), in place of the
    inferred one; its producer (``flow_meter.read_heat_output_kw``) refuses a reading that is stale or impossible. ``source``
    is ``WeatherSeries.second_source``'s step."""

    electrical_power: float
    outdoor: float
    wind: float = 0.0
    rain: float = 0.0
    sun: float = 0.0
    humidity: float | None = None
    ext_kw: float = 0.0
    source: SourceStep | None = None
    room_heat_kw: tuple[float, ...] | None = None
    level_kw: float | None = None
    measured_kw: float | None = None
    valve_target: float | None = None
    hour_of_day: float | None = None


class StepBooked(NamedTuple):
    """What a step booked beside the state it left, kW over its sub-steps: the heat each tank's bound refused, the second
    source's, the wood tank's draw and loss; the emitters' heat in kWh; a house meter's correction (``metered_step``)."""

    buffer_refused_kw: float = 0.0
    wood_refused_kw: float = 0.0
    source_kw: float = 0.0
    emitter_kwh: float = 0.0
    wood_draw_kw: float = 0.0
    wood_loss_kw: float = 0.0
    metered: MeteredStep = MeteredStep()


class StepResult(NamedTuple):
    """The house after one step, and what the step booked."""

    state: ThermalState
    booked: StepBooked
'''),
        ('''    drive: _UnvalvedDrive,
) -> ThermalState:
''', '''    drive: _UnvalvedDrive,
) -> StepResult:
'''),
        ('''    a0, s0 = new_x[0], new_x[1] if plant.slabs_t else x1
    model._step_buffer_refused = refused
''', '''    a0, s0 = new_x[0], new_x[1] if plant.slabs_t else x1
'''),
        ('''    out.outdoor_temperature, out.solar_radiation = step.outdoor, step.sun
    return out
''', '''    out.outdoor_temperature, out.solar_radiation = step.outdoor, step.sun
    return StepResult(out, StepBooked(refused))
'''),
        ('''    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> ThermalState:
    """One unthrottled step of any number of zones, by the sums of a batch''', '''    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> StepResult:
    """One unthrottled step of any number of zones, by the sums of a batch'''),
        ('''    model._step_buffer_refused = refused
    return _state_after(plant, state, slab_t, new_x, step)
''', '''    return StepResult(_state_after(plant, state, slab_t, new_x, step), StepBooked(refused))
'''),
        ('''    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float,
) -> ThermalState:
    p = model.params
    law, rise, vstep, n_sub''', '''    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float,
) -> StepResult:
    p = model.params
    law, rise, vstep, n_sub'''),
        ('''    (model._step_buffer_refused, model._step_wood_refused, model._step_source_kw, emitted_kw,
     model._step_wood_draw_kw, model._step_wood_loss_kw) = (float(v) for v in acc)
    model._step_emitter_kwh += emitted_kw * dt_hours
    return _state_after(plant, state, slab_t, x, step, buffer_tank_temperature=float(buffer[0]),
                        wood_tank_temperature=None if wood is None else float(wood[0]))
''', '''    refused, wood_refused, source_kw, emitted_kw, wood_draw, wood_loss = acc.tolist()
    return StepResult(
        _state_after(plant, state, slab_t, x, step, buffer_tank_temperature=float(buffer[0]),
                     wood_tank_temperature=None if wood is None else float(wood[0])),
        StepBooked(refused, wood_refused, source_kw, emitted_kw * dt_hours, wood_draw, wood_loss))
'''),
        ('''    model: ThermalModel, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> ThermalState:
    """One step of the zone groups using a prepared plant''', '''    model: ThermalModel, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> StepResult:
    """One step of the zone groups using a prepared plant'''),
        ('''        out.buffer_tank_temperature = float(_standing(''', '''        out.state.buffer_tank_temperature = float(_standing('''),
    ],
    P + "thermal_model.py": [
        ('''    #: The wood tank's draw the last two-zone step used, kW (the coupling estimator's input).
    _step_wood_draw_kw: float = 0.0
    _step_wood_loss_kw: float = 0.0
    #: The priced second source's heat this step, kW, sub-step averaged like
    #: the refused ledgers (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510).
    _step_source_kw: float = 0.0
    #: The house meter's emitter node (``valve_store.metered_step``): the valve
    #: laws' factor, the emitters' kWh this step, the last metered step.
    _emitter_factor: float = 1.0
    _step_emitter_kwh: float = 0.0
    _step_house: MeteredStep = MeteredStep()
''', '''    #: The valve laws' factor while a house meter's step is corrected (``valve_store.metered_step``).
    _emitter_factor: float = 1.0
'''),
        ('''        self._step_buffer_refused = 0.0
        self._step_wood_refused = 0.0
        self._step_store_below_refused: float = 0.0
''', '''        self._step_store_below_refused: float = 0.0
'''),
        ("RE", r'''    def simulate_step\(
        self,
        state: ThermalState,
        electrical_power: float,.*?
            \), dt_hours, limits\)
''', '''    def simulate_step(
        self, state: ThermalState, step: StepInput, dt_hours: float = 0.25, *,
        house_heat_kw: float | None = None, limits: StepLimits | None = None,
    ) -> StepResult:
        """One time step of the house under ``step``, whatever its zoning: the state it leaves and what it booked.

        ``house_heat_kw`` is the house circuit's metered heat for an elapsed
        interval (``flow_meter.read_house_heat_kw``), the emitters' delivery
        on a valved step (``valve_store.metered_step``); ``None`` is today's.
        ``limits`` is ``valve_store.direct_limits``, which a trajectory takes
        once for all its steps; ``None`` takes them here.
        """
        if house_heat_kw is not None:
            return metered_step(self, house_heat_kw, dt_hours, partial(self.simulate_step, state, step, dt_hours, limits=limits))
        return step_implicit_nzone(
            self, state, StepInput(*map(float, step[:5]), step.humidity, max(0.0, float(step.ext_kw)), *step[7:]), dt_hours, limits)
'''),
        ('''        weather: WeatherSeries, *, step_hours: np.ndarray | None = None, dt_hours: float = 0.25,
        dhw_draw_rates: np.ndarray | None = None, valve_targets: np.ndarray | None = None,
        coil_wood_read: np.ndarray | None = None, trail: WalkTrail | None = None,
''', '''        weather: WeatherSeries, walk: DhwWalk = DhwWalk(), *, coil_wood_read: np.ndarray | None = None,
'''),
        ('''            dhw_draw_rates: Optional pre-computed per-step DHW draw power (kW),
                the planner's own series; None derives it from the pattern.
''', ""),
        ('''            trail: Optional earlier walk of the same day''', '''            walk: Its ``trail`` is an optional earlier walk of the same day'''),
        ('''        hours = dhw_clock_hours(n_steps, dt_hours, step_hours)
        if dhw_draw_rates is None:
            dhw_draw_rates = self.dhw_draw_rates(hours)
''', '''        dt_hours, trail = walk.dt_hours, walk.trail
        hours = dhw_clock_hours(n_steps, dt_hours, walk.step_hours)
        dhw_draw_rates = self.dhw_draw_rates(hours) if walk.draw_rates is None else walk.draw_rates
'''),
        ('''            DhwWalk(hours, dt_hours, dhw_draw_rates, valve_targets, trail), (coupled_below, coil), dhw_charge_kw)
''', '''            walk._replace(step_hours=hours, draw_rates=dhw_draw_rates), (coupled_below, coil), dhw_charge_kw)
'''),
        ("_step_floats(n_steps, valve_targets, None)", "_step_floats(n_steps, walk.valve_targets, None)"),
        ('''            state = self.simulate_step(
                state, sp_i, outdoor_temps[i], wind_speeds[i], precipitation[i], solar_radiation[i], dt_hours,
                ext_kw[i], targets[i], hum_i, hr_i, source=lift[i], room_heat_kw=rooms[i],
                level_kw=level, limits=limits)
            source_kw[i] = self._step_source_kw
''', '''            state, booked = self.simulate_step(
                state, StepInput(
                    sp_i, outdoor_temps[i], wind_speeds[i], precipitation[i], solar_radiation[i], hum_i, ext_kw[i],
                    lift[i], rooms[i], level, None, targets[i], hr_i), dt_hours, limits=limits)
            source_kw[i] = booked.source_kw
'''),
        ("    DhwWalk, StepInput, step_implicit_nzone, uncoupled_dhw_tracks,", "    DhwWalk, StepInput, StepResult, step_implicit_nzone, uncoupled_dhw_tracks,"),
        ("    House, THERMAL_MASS_FLOOR,", "    THERMAL_MASS_FLOOR,"),
        ("    MeteredStep, SecondSource, SourceStep, StepLimits,", "    SecondSource, StepLimits,"),
    ],
    P + "valve_store.py": [
        ("if TYPE_CHECKING:\n    from .thermal_model import ThermalModel, ThermalParameters, ThermalState\n",
         "if TYPE_CHECKING:\n    from .thermal_model import ThermalModel, ThermalParameters, ThermalState\n    from .zone_physics import StepResult\n"),
        ('''    model: ThermalModel, house_kw: float, dt_hours: float, step: Callable[[], ThermalState],
) -> ThermalState:
''', '''    model: ThermalModel, house_kw: float, dt_hours: float, step: Callable[[], StepResult],
) -> StepResult:
'''),
        ("The last pass is published: its state, and ``_step_house``\n    (:class:`MeteredStep`), whose shortfall",
         "The last pass is returned, with its ``metered``\n    (:class:`MeteredStep`), whose shortfall"),
        ('''    p = model.params
    model._step_house = MeteredStep()
    if not mixing_valve''', '''    p = model.params
    if not mixing_valve'''),
        ('''    result, passes = step(), 1
    delivered_kw = model._step_emitter_kwh / dt_hours
    if delivered_kw <= 0.0:
        model._step_house = MeteredStep(house_kw, house_kw > 0.0)
        return result
''', '''    result, passes = step(), 1
    delivered_kw = result.booked.emitter_kwh / dt_hours
    if delivered_kw <= 0.0:
        return result._replace(booked=result.booked._replace(metered=MeteredStep(house_kw, house_kw > 0.0)))
'''),
        ('''            result, passes = step(), passes + 1
            delivered_kw = model._step_emitter_kwh / dt_hours
''', '''            result, passes = step(), passes + 1
            delivered_kw = result.booked.emitter_kwh / dt_hours
'''),
        ('''    model._step_house = MeteredStep(shortfall, False, abs(shortfall) > METERED_TOLERANCE * house_kw, passes)
    return result
''', '''    told = MeteredStep(shortfall, False, abs(shortfall) > METERED_TOLERANCE * house_kw, passes)
    return result._replace(booked=result.booked._replace(metered=told))
'''),
    ],
    P + "hybrid_source.py": [
        ("RE", r'''def replay_kwh\(step: .*?model\._step_emitter_kwh\)
''', '''def replay_kwh(model: Any, state: Any, step: Any, dt_h: float, house_heat_kw: float | None = None) -> tuple[float, float]:
    """An interval replayed as ``thermal_learning.replay_step`` does: its source kWh and the kWh it charged into the store,
    where the emitters drew less than it gave (D2's negative store share)."""
    booked = model.simulate_step(state, step, dt_h, house_heat_kw=house_heat_kw).booked
    source_kwh = booked.source_kw * dt_h
    return source_kwh, max(0.0, source_kwh - booked.emitter_kwh)
'''),
    ],
    P + "flow_lift.py": [
        ('''    probe = copy.copy(model)  # the step's scratch figures stay off the live model
    probe.simulate_step(state, power_kw, state.outdoor_temperature, dt_hours=dt_h, measured_heat_kw=heat_kw)
''', '''    booked = model.simulate_step(state, StepInput(power_kw, state.outdoor_temperature, measured_kw=heat_kw), dt_h).booked
'''),
        ("d_wood, probe._step_wood_loss_kw, probe._step_wood_draw_kw, heat_kw,", "d_wood, booked.wood_loss_kw, booked.wood_draw_kw, heat_kw,"),
        ("charging_outlet_c, tanks_coupled\n", "charging_outlet_c, tanks_coupled\nfrom .zone_physics import StepInput\n"),
        ("import copy\n", ""),
    ],
    P + "thermal_learning.py": [
        ("RE", r'''    state: ThermalState,
    power: float,
    outdoor: float,
    weather: tuple\[float, float\],
    dt_h: float,.*?
        room_heat_kw=room_heat_kw,
    \)
''', '''    state: ThermalState,
    step: StepInput,
    dt_h: float,
    house_heat_kw: float | None = None,
) -> ThermalState:
    """The interval replay's model step: the worker's job, shipped by name (P10), under ``FabricInterval.conditions``.

    ``house_heat_kw`` is the house circuit's metered heat, the emitter node's
    delivery on a valved step (``ThermalModel.simulate_step``)."""
    return model.simulate_step(state, step, dt_h, house_heat_kw=house_heat_kw).state
'''),
        ('''    #: With zone groups, what the carry's replay of it gave; the learners read that one.
    replayed: ThermalState | None = None
''', '''    #: With zone groups, what the carry's replay of it gave; the learners read that one.
    replayed: ThermalState | None = None

    def conditions(
        self, weather: tuple[float, float], heat_kw: float | None, room_kw: tuple[float, float] | None, source: Any = None,
    ) -> StepInput:
        """What the interval ran under, for its replay: ``weather`` its wind and rain, ``heat_kw`` the pump's metered heat,
        ``source`` the hybrid source's ``SourceStep``, ``room_kw`` room-source ``(upper, lower)`` kW.

        The hour is the interval's own (#53): the replay must predict with the learned per-hour profile, or its residuals
        never re-centre and the gains learner becomes an open-loop integrator converging to alpha/ridge times the true
        correction. Without a profile it changes nothing."""
        return StepInput(
            self.power, self.state.outdoor_temperature, *weather, self.state.solar_radiation, source=source,
            room_heat_kw=room_kw, measured_kw=heat_kw, hour_of_day=self.start.hour + self.start.minute / 60.0)
'''),
        ('''            self.replay_model(interval), interval.state, interval.power, interval.state.outdoor_temperature, self._ports.weather(),
            interval.dt_h, interval.start.hour + interval.start.minute / 60.0, heat_kw, self.flow_bias.house_heat_kw,
            *((None, room_kw) if room_kw is not None else ())))
''', '''            self.replay_model(interval), interval.state, interval.conditions(self._ports.weather(), heat_kw, room_kw),
            interval.dt_h, self.flow_bias.house_heat_kw))
'''),
        ("from .zone_learning import LOWER\n", "from .zone_learning import LOWER\nfrom .zone_physics import StepInput\n"),
    ],
    P + "coordinator.py": [
        ('''            coord.hass, _hybrid_replay, coord._learned.replay_model(interval), interval.state, interval.power,
            interval.state.outdoor_temperature, coord._current_weather(), interval.dt_h,
            interval.start.hour + interval.start.minute / 60.0, heat_kw, coord._learned.flow_bias.house_heat_kw, step,
            *((room_kw,) if room_kw is not None else ()),
''', '''            coord.hass, _hybrid_replay, coord._learned.replay_model(interval), interval.state,
            interval.conditions(coord._current_weather(), heat_kw, room_kw, step), interval.dt_h,
            coord._learned.flow_bias.house_heat_kw,
'''),
        ('''    """:func:`_replay_step` with the source, through ``hybrid_source.replay_kwh``: the worker's job."""
    return hybrid_source.replay_kwh(thermal_learning.replay_step, model, *args)
''', '''    """``hybrid_source.replay_kwh``: the worker's job."""
    return hybrid_source.replay_kwh(model, *args)
'''),
    ],
    P + "optimizer.py": [
        ("        house, state = opened_house(p, state)\n", "        _, state = opened_house(p, state)\n"),
        ('''    trail = WalkTrail()
    walk_of = partial(
        opt.model.simulate_trajectory_with_dhw, initial_state=h.initial_state, space_power_schedule=heat,
        dhw_power_schedule=dhw, weather=weather, step_hours=h.step_hours, dt_hours=h.dt,
        dhw_draw_rates=draw_rates, valve_targets=h.valve_targets)
''', '''    trail, stepped = WalkTrail(), DhwWalk(h.step_hours, h.dt, draw_rates, h.valve_targets)
    walk_of = partial(
        opt.model.simulate_trajectory_with_dhw, initial_state=h.initial_state, space_power_schedule=heat,
        dhw_power_schedule=dhw, weather=weather, walk=stepped)
'''),
        ("walk_of(trail=trail) if whole", "walk_of(walk=stepped._replace(trail=trail)) if whole"),
        ("from .zone_physics import WalkTrail, end_state", "from .zone_physics import DhwWalk, StepInput, WalkTrail, end_state"),
    ],
    P + "sysid.py": [
        ("RE", r"    measured: bool = False, house: House \| None = None,", "    measured: bool = False,"),
        ("RE", r"    house, state = opened_house\(model\.params, _held_state\(model, baseline", "    _, state = opened_house(model.params, _held_state(model, baseline"),
        ("RE", r"    house, state = opened_house\(model\.params, _held_state\(model, first_room_c", "    _, state = opened_house(model.params, _held_state(model, first_room_c"),
        ("RE", r"outdoor, dt, house=house(.*?)\)", r"outdoor, dt\1)"),
        ("RE", r"/ n_sub, bool\(flag\), house(.*?)\)", r"/ n_sub, bool(flag)\1)"),
        ("RE", r"house_emitters, House, opened_house", "house_emitters, opened_house"),
    ],
}
