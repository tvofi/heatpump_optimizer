"""The hand-written half: the owner's construction, its ports, and the writes other methods made into its state."""
import re, sys, textwrap
P = sys.argv[1] + "/custom_components/heatpump_optimizer/"
rid = open(sys.argv[2]).read()
load, mem, init = (rid.split("### LOAD\n")[1].split("\n### MEM\n")[0], rid.split("### MEM\n")[1].split("\n### INIT\n")[0], rid.split("### INIT\n")[1])
def sub(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:90]); return t.replace(a, b)
t = open(P + "thermal_learning.py").read()
t = t.replace("async_call_held(\n        self._ports.held_by, ", "self._ports.held(\n        ").replace("async_call_held(\n            self, ", "self._ports.held(\n            ")
t = re.sub(r"async_call_held\(\s*self(\._ports\.held_by)?, ", "self._ports.held(", t)
t = t.replace("    held_by: Any\n", "    held: Callable[..., Awaitable[Any]]\n")
t = t.replace("lambda: self._ports.off_loop(\n", "lambda: self._ports.off_loop(\n").replace("_replay_step", "replay_step")
I = '''        params, config = ports.params(), ports.config()
        self.store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass, THERMAL_LEARNING_STORE_VERSION, f"{DOMAIN}_{entry_id}_thermal_learning")
        # 0.0 on the parameters means "no rate known yet": the prior then comes from the tank's own size.
        self.buffer_cooling_rate: float = float(params.buffer_cooling_rate or default_buffer_cooling_rate(params.buffer_tank_volume))
        self.buffer_cooling_samples: int = 0
        self._last_buffer_temp_sample: float | None = None
        self._last_buffer_sample_time: datetime | None = None
        self._buffer_heating_since_sample: bool = False
        # 1.0 means the configured heat loss is taken at face value.
        self.house_heat_loss_scale: float = float(params.house_heat_loss_scale)
        self.house_heat_loss_samples: int = 0
        self._last_house_sample: ThermalState | None = None
        self._last_house_sample_time: datetime | None = None
        #: Each zone's learned share of the loss, by zone id (``zone_learning``).
        self.splits: dict[str, zone_learning.Split] = {
            LOWER: zone_learning.Split(), **zone_learning.stored_splits({}, params.zone_groups)}
        # #26: an open window shows as a sustained cold CHANGE in the replay residual (#2241).
        self.vent_cusum = Cusum(threshold=VENT_CUSUM_THRESHOLD_C, drift=VENT_CUSUM_DRIFT_C, side=-1,
                                clip=VENT_CUSUM_CLIP_C, reference_hours=VENT_CUSUM_REFERENCE_HOURS)
        self.cop_health_cusum = Cusum(threshold=COP_HEALTH_THRESHOLD, drift=COP_HEALTH_DRIFT, side=1)
        self.cop_samples: int = 0
        self.measured_cop = MeasuredCop()
        self._inert_folds()
        self._apply_cop_scale(config.cop_scale)

    def _inert_folds(self) -> None:
        """The additive learners at their start: a new install's, and what a rollback clears first."""
        #: Per (3 degC bucket, reference curve): a hot-water sample is judged against its own curve (#12).
        self.cop_baseline: dict[tuple[int, bool | str], list[float]] = {}
        self.capacity_envelope: dict[int, list[float]] = {}
        self.solar_aperture: dict[str, float] = {"n": 0.0, "mx": 0.0, "my": 0.0, "cov": 0.0, "var": 0.0, "scale": 1.0}
        self.internal_gains_profile: list[float] | None = None
        self.curve_learner = CurveLearner()
        self.freq_map = FrequencyMap()
        self.flow_bias = FlowCurveBias()

    def restore(self, stored: Mapping[str, Any]) -> None:
        """A snapshot's document over the live one: cleared first, so a restore is no merge; the caller saves."""
        self._load_scalars(stored)
        today = self.curve_learner
        self._inert_folds()
        reset_joint_gains_moments(self)
        self._load_folds(stored)
        # The open day is this day's reading, not the snapshot's week-old one.
        self.curve_learner.open_day, self.curve_learner.open_worst = today.open_day, today.open_worst
        self._reanchor(stored)

    def reset_house(self) -> None:
        """A new nameplate invalidates the learned correction (#86); the caller saves."""
        self._apply_house_scale(DEFAULT_HOUSE_HEAT_LOSS_SCALE)
        self.house_heat_loss_samples = 0

    def reset_buffer(self, rate: float) -> None:
        """An explicit rate replaces the learned one; the caller saves."""
        self._apply_buffer_rate(rate)
        self.buffer_cooling_samples = 0

    def adopt_house(self, scale: float, weight: float) -> None:
        """Blend an experiment's scale in at ``weight``; the caller saves."""
        self._apply_house_scale((1.0 - weight) * self.house_heat_loss_scale + weight * scale)
        self.house_heat_loss_samples = max(self.house_heat_loss_samples, int(20 * weight))'''
t = sub(t, "#INIT#", I)
t = sub(t, "        ctx_opt_config = self._ports.opt_config()\n", "")
t = sub(t, "        hour = now.hour + now.minute / 60.0\n        try:", "        try:")
t = sub(t, "float(ctx_opt_config.get_temp_bounds(hour, when=now)[0])", "self._ports.comfort_floor_c(now)")
open(P + "thermal_learning.py", "w").write(t)
c = open(P + "coordinator.py").read()
def cut(c, a, b, new):
    i = c.index(a); j = c.index(b, i); return c[:i] + new + c[j:]
c = cut(c, "        # #26: an open window shows as a sustained cold CHANGE in the heat-loss\n", "        # #11: the immersion element announces", "")
c = cut(c, "        # T4b learners (#17 #36 #53 #2), each fully behind its own flag —", "\n    def ", "")
c = cut(c, "        # Learned correction to the modelled COP, from measured input against", "        # --- Input health ---", "")
c = cut(c, "        self._learned.freq_map = FrequencyMap()\n        # #1067's learner", "        self._freq_watchdog", "")
c = cut(c, "            self._learned._load_scalars(thermal)", "        profile = learners.get(\"dhw_profile\")", "            self._learned.restore(thermal)\n")
c = cut(c, "            self._learned._apply_house_scale(DEFAULT_HOUSE_HEAT_LOSS_SCALE)", "        if CONF_BUFFER_COOLING_RATE in params:", "            self._learned.reset_house()\n")
c = cut(c, "            self._learned._apply_buffer_rate(float(params[", "        if CONF_DHW_COOLING_RATE in params:", "            self._learned.reset_buffer(float(params[CONF_BUFFER_COOLING_RATE]))\n")
c = cut(c, "        weight = decision.weight\n        blended", "        # Persist immediately: the whole point", "        self._learned.adopt_house(decision.scale, decision.weight)\n")
c = c.replace("    _COP_CURVE_SHARE = 0.15\n", "")
ports = '''    def _init_learned(self, hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
        """The learners of the elapsed interval; they read the cycle through these ports and never hold the coordinator."""
        self._learned = thermal_learning.ThermalLearning(hass, entry.entry_id, heat_energy.meter_of(self), thermal_learning.LearningPorts(
            params=lambda: _ctx_of(self)._thermal_params, config=lambda: _ctx_of(self)._config,
            comfort_floor_c=lambda now: float(_ctx_of(self)._opt_config.get_temp_bounds(now.hour + now.minute / 60.0, when=now)[0]), state=lambda: _ctx_of(self)._current_state,
            model=lambda: self._thermal_model, publish=functools.partial(_publish_params, self),
            frozen=self._learning_frozen, freezes=lambda: self._learner_freezes, signals=lambda: self._pump_signals,
            measured_power=lambda: self._measured_power, immersion_active=lambda: self._immersion_active,
            draw_distorted=functools.partial(_cop_fold_blocked, self), commanded_split=self._commanded_split,
            commanded_power=self._commanded_power, space_power=self._interval_space_power,
            action=lambda: self._current_action, draw=lambda: self._accuracy.draw, defrost_window=lambda: self._defrost_window,
            weather=self._current_weather, target_c=lambda: self.target_temperature, external_heat=lambda: self._external_heat.state,
            planned_slab=lambda: _open_loop_plan_value(self._optimization_result, "slab_temp_trajectory", dt_util.now()),
            rooms_whole_since=functools.partial(rooms.whole_since, self), advance_rooms=functools.partial(rooms.advance, self),
            room_sources=lambda: room_source.states_for(self), room_report=lambda: room_record.report_of(self),
            off_loop=functools.partial(_await_off_loop, hass), interval_closed=functools.partial(_observe_hybrid_interval, self),
            interval_learned=lambda: boost.persist_room_source(self, self.effective_config, throttle=True),
            cop_watch=self._note_cop_watch, refresh_corrections=self._refresh_model_corrections,
            memory=self._event_memory, load_memory=self._load_event_memory, held=functools.partial(async_call_held, self),
        ))

    def _event_memory(self) -> dict[str, Any]:
        """What the learners' document also carries for the coordinator's detectors."""
        return {
''' + mem.rstrip() + '''
            # T7 #61: the watchdog's stand-down latch, a safety fact no rollback touches.
            "freq_fallback": bool(self._freq_fallback),
        }

    def _load_event_memory(self, stored: Mapping[str, Any]) -> None:
        """The detectors' part of the document, read at the store's load alone, never at a rollback."""
''' + load.rstrip().replace("self._ports.config()", "_ctx_of(self)._config") + '''

    def _note_cop_watch(self, baseline: float | None) -> None:
        """The health watch tripped against ``baseline``, or released."""
        if baseline is None:
            issues.clear_issue(self.hass, "cop_degradation", self.entry.entry_id)
        else:
            self._raise_cop_issue(baseline)

    async def async_reset_heat_loss_learners(self, learners: Sequence[str] = HEAT_LOSS_LEARNERS) -> None:
        """The reset action; the button and the service refresh."""
        await self._learned.async_reset(learners)

'''
c = sub(c, "    def _init_measurements(self) -> None:", ports + "    def _init_measurements(self) -> None:")
c = c.replace("        self._init_dhw_learning(hass, entry)\n        self._init_thermal_learning(hass, entry)", "        self._init_dhw_learning(hass, entry)\n        self._init_learned(hass, entry)")
open(P + "coordinator.py", "w").write(c)
