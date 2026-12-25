"""Round 2: the readers by name follow the state, and each outside change of a learner gets one named method."""
import sys
P = sys.argv[1] + "/custom_components/heatpump_optimizer/"
def sub(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:90]); return t.replace(a, b)
c = open(P + "coordinator.py").read(); t = open(P + "thermal_learning.py").read()
# 1. five readers that name the field as text
c = sub(c, '''    LEARNERS = ("_accuracy", "_comfort_learner", "_curve_learner", "_price_model")''', '''    LEARNERS = {
        "accuracy": attrgetter("_accuracy.summary"), "comfort_learner": attrgetter("_comfort_learner.summary"),
        "curve_learner": attrgetter("_learned.curve_learner.summary"), "price_model": attrgetter("_price_model.summary")}''')
c = sub(c, '''        for name in cls.LEARNERS:
            obj = getattr(coord, name, None)
            summary = getattr(obj, "summary", None)
            if not callable(summary):
                continue
''', '''        for name, read in cls.LEARNERS.items():
            try:
                summary = read(coord)
            except AttributeError:
                continue
''')
c = sub(c, 'summaries[name.lstrip("_")]', "summaries[name]", 2)
c = sub(c, "        summaries: dict[str, Any] = {}\n        for name, read in cls.LEARNERS.items():", "        learned = getattr(coord, \"_learned\", None)\n        summaries: dict[str, Any] = {}\n        for name, read in cls.LEARNERS.items():")
for f in ("cop_scale", "cop_samples", "house_heat_loss_scale"):
    c = sub(c, f'{f}=getattr(coord, "_{f}", None)', f'{f}=getattr(learned, "{f}", None)')
c = sub(c, '_view("_measured_cop")', '_view("_learned.measured_cop")')
# 2. the outside changes
c = sub(c, '''        observe_water(self._learned.flow_bias, reader, self.effective_config, running_signal.running_now(running_signal.signal_for(self)), self._pump_signals,
                      heat_energy.meter_of(self), self._measured_power, pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None)
''', '''        self._learned.observe_water(reader, self.effective_config, running_signal.running_now(running_signal.signal_for(self)),
                                    pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None)
''')
c = sub(c, '''        self._learned.flow_bias.advance_coupling(
            now, ctx._current_state.wood_tank_temperature, _longest_h(self, COUPLING_ANCHOR_MAX_H))
''', "        self._learned.advance_coupling(now)\n")
i = c.index("        if self._learned.vent_cusum.release_if_starved("); j = c.index("            await self._learned.async_save()\n", i) + len("            await self._learned.async_save()\n")
c = c[:i] + "        await self._learned.async_release_vent(now)\n" + c[j:]
c = sub(c, "self._learned.freq_map.observe(\n            reported, float(self._measured_power), hz_min, hz_max\n        )", "self._learned.observe_frequency(reported, float(self._measured_power), hz_min, hz_max)")
c = sub(c, '''zone_learning.watch_of(self._learned, ctx._thermal_params).observe(state, ctx._thermal_params, read_groups(''', "self._learned.observe_groups(state, read_groups(")
c = sub(c, "zone_learning.watch_of(self._learned, ctx._thermal_params).held.get(g)", "held.get(g)")
c = sub(c, "for g, split in self._learned.splits.items() if g != LOWER})", "for held in (self._learned.held_groups(),) for g, split in self._learned.splits.items() if g != LOWER})")
c = sub(c, "zone_learning.replay_model(coord._learned, coord._thermal_model, interval)", "coord._learned.replay_model(interval)")
t = sub(t, '''    def _longest_h(self) -> float:
        """The longest gap that is still one cycle here, hours."""
        return longest_sample_hours(self._ports.config().optimization_interval, HOUSE_LOSS_MAX_SAMPLE_HOURS)
''', '''    def observe_water(self, reader: Any, config: Any, running: bool | None, cooling: bool) -> None:
        """This cycle's supply temperature, heat output and COP reading, every cycle, the unreadable one too (#1067)."""
        flow_meter.observe_water(self.flow_bias, reader, config, running, self._ports.signals(), self._meter, self._ports.measured_power(), cooling)

    def observe_groups(self, state: ThermalState, temps: Sequence[float | None], readings: Sequence[Any]) -> None:
        """This cycle's zone-group thermometers and callings, onto ``state``."""
        params = self._ports.params()
        zone_learning.watch_of(self, params).observe(state, params, temps, readings)

    def held_groups(self) -> Mapping[str, str]:
        """Why each zone group's split stands still."""
        return zone_learning.watch_of(self, self._ports.params()).held

    def replay_model(self, interval: FabricInterval) -> ThermalModel:
        """The live model's copy for a replay of ``interval``."""
        return zone_learning.replay_model(self, self._ports.model(), interval)

    def observe_frequency(self, hz: float, power_kw: float, hz_min: float, hz_max: float) -> None:
        """One admitted sample of the draw at a compressor frequency."""
        self.freq_map.observe(hz, power_kw, hz_min, hz_max)

    def advance_coupling(self, now: datetime) -> None:
        """The wood tank's rate moves with every closing interval, whatever the gates (D14-s3-04)."""
        self.flow_bias.advance_coupling(now, self._ports.state().wood_tank_temperature, self._longest_h(COUPLING_ANCHOR_MAX_H))

    async def async_release_vent(self, now: datetime) -> None:
        """Let go of an open-window latch that no residual can feed any more, and save."""
        if self.vent_cusum.release_if_starved(now, VENT_CUSUM_STARVE_HOURS):
            _LOGGER.info("Open-window detector released: no residuals for %.0f h", VENT_CUSUM_STARVE_HOURS)
            await self.async_save()

    def _longest_h(self, floor: float = HOUSE_LOSS_MAX_SAMPLE_HOURS) -> float:
        """The longest gap that is still one cycle here, hours."""
        return longest_sample_hours(self._ports.config().optimization_interval, floor)
''')
t = t.replace("zone_learning.replay_model(self, self._ports.model(), interval)", "self.replay_model(interval)").replace(
    "        return self.replay_model(interval)\n", "        return zone_learning.replay_model(self, self._ports.model(), interval)\n", 1)
t = sub(t, "from __future__ import annotations\n", "from __future__ import annotations\n#LATE#\n")
import ast
need = {"VENT_CUSUM_STARVE_HOURS", "COUPLING_ANCHOR_MAX_H"}
have = {a.asname or a.name for n in ast.parse(t).body if isinstance(n, ast.ImportFrom) for a in n.names}
late = ["from . import flow_meter"] if "flow_meter" not in have else []
for n in ast.parse(c).body:
    if isinstance(n, ast.ImportFrom):
        k = [a for a in n.names if a.name in need - have]
        if k: late.append(ast.unparse(ast.ImportFrom(n.module, k, n.level)))
t = t.replace("#LATE#\n", "\n".join(late) + "\n")
open(P + "coordinator.py", "w").write(c); open(P + "thermal_learning.py", "w").write(t); print("late imports", late)
