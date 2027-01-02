"""Hook the prototype into a tree: python3 patch_tree.py <tree>. Every edit asserts that its anchor stands exactly once."""
import pathlib
import sys

P = pathlib.Path(sys.argv[1]) / "custom_components/heatpump_optimizer"


def edit(name, pairs):
    f = P / name; s = f.read_text()
    for old, new in pairs:
        assert s.count(old) in (1,), (name, s.count(old), old)
        s = s.replace(old, new)
    f.write_text(s)


(P / "room_trust.py").write_text((pathlib.Path(__file__).parent / "room_trust.py").read_text())
edit("learning_freeze.py", [
    ("    ventilation: bool = False\n    #: the boost freeze's", "    #: room readings that are not the room (``room_trust``): key -> reason\n    misplaced: Mapping[str, str] = field(default_factory=dict)\n    ventilation: bool = False\n    #: the boost freeze's"),
    ('            return f"{problem}:{key}"\n', '            return f"{problem}:{key}"\n        if sample in _ROOM_AIR_KINDS and key in facts.misplaced:\n            return f"{facts.misplaced[key]}:{key}"\n'),
])
edit("coordinator.py", [
    ("        ventilation=bool(coord._learned.vent_cusum.tripped),\n", "        misplaced=coord._learned.room_trust.misplaced({} if health is None else {k: r.entity_id for k, r in health.readings.items() if r is not None}),\n        ventilation=bool(coord._learned.vent_cusum.tripped),\n"),
])
edit("thermal_learning.py", [
    ("        if previous_state is None or previous_time is None or power is None:\n            return None\n        dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0\n",
     "        dt_h = None if previous_time is None else utc_elapsed_seconds(now, previous_time) / 3600.0\n        self._judge_rooms(previous_state, dt_h, power)\n        if previous_state is None or previous_time is None or power is None:\n            return None\n"),
    ("    def _close_interval(self) -> FabricInterval | None:\n", '''    def _judge_rooms(self, before, hours, power) -> None:
        """Prototype: one house zone, heat as the drive."""
        params, cfg, state = self._ports.params(), self._ports.config(), self._ports.state()
        heat = self.measured_heat_kw()
        if heat is None and power is not None and before is not None:
            heat = power * self._ports.model().compute_cop(before.outdoor_temperature)
        split = self._ports.commanded_split(); total = sum(split) or 1.0
        seen = {}
        if cfg.indoor_temp_entity:
            area = params.heated_area_m2 * (params.upper_floor_area_ratio if params.two_floors else 1.0)
            share = (split[0] / total) * heat_shares(params)[0]
            look = None if heat is None or hours is None else room_trust.Look(
                hours, state.room_temperature, 1000.0 * heat * share / area, not is_sunlit_interval(state.solar_radiation))
            seen[cfg.indoor_temp_entity] = look, room_trust.CEILING
        if self.room_trust.close(seen):
            self._void((HEAT_LOSS_LEARNERS[0],), (), "its room sensor swings with the heating")

    def _close_interval(self) -> FabricInterval | None:
'''),
    ('            "emitter_output": self.emitter_learner.as_dict(),\n',
     '            "emitter_output": self.emitter_learner.as_dict(),\n            "room_trust": self.room_trust.as_dict(),\n'),
    ('        today = self.curve_learner\n        self._inert_folds()\n',
     '        today, rooms = self.curve_learner, self.room_trust.readings\n        self._inert_folds()\n'),
    ('today.open_day, today.open_worst\n        self._reanchor(stored)\n',
     'today.open_day, today.open_worst\n        self._reanchor(stored)\n        # Where a sensor hangs is today\'s fact; what it taught is void in any week\'s copy.\n        self.room_trust.readings = rooms\n        if any(r.misplaced for r in rooms.values()):\n            self._void((HEAT_LOSS_LEARNERS[0],), (), "its room sensor swings with the heating")\n'),
    ('        two cannot drift apart.\n        """\n', '        two cannot drift apart.\n        """\n        self.room_trust.load(stored.get("room_trust"))\n'),
])
s = (P / "thermal_learning.py").read_text()
mark = "self.vent_cusum ="
i = s.index(mark); line = s.rfind("\n", 0, i) + 1; pad = s[line:i]
s = s[:line] + pad + "self.room_trust = room_trust.RoomTrust()\n" + s[line:]
s = s.replace("from . import ", "from . import room_trust\nfrom .emitters import heat_shares\nfrom . import ", 1)
(P / "thermal_learning.py").write_text(s)
print("patched", P)
