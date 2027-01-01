"""Lays the wish on the package of this tree, for measuring only. Run once from the tree's root."""
P = 'custom_components/heatpump_optimizer/'


def sub(f, a, b, n=1):
    s = open(P + f).read()
    assert s.count(a) >= 1, (f, a)
    open(P + f, 'w').write(s.replace(a, b, n))


sub('dhw_schedule.py', '# Full-day window used when', '''class HotWaterBy(NamedTuple):
    """One dated demand window: hot water of ``tap_c`` at the tap from ``by``, asked for until ``until``."""

    by: datetime
    until: datetime
    tap_c: float

    def steps(self, start: datetime, dt: float, n_steps: int) -> tuple[int, int] | None:
        """The plan's steps it asks for, first and end: from the step ``by`` falls in, as a window binds (``binding_windows``); below 0 while under way."""
        first, end = (utc_elapsed_seconds(at, start) / (3600.0 * dt) for at in (self.by, self.until))
        lo, hi = math.floor(first + 1e-9), min(n_steps, math.ceil(end - 1e-9))
        return (lo, hi) if lo < n_steps and hi > 0 else None

    def on(self, day: date, zone: tzinfo) -> list[Window]:
        """Its hours on ``day``'s clock."""
        a, b = (utc_instant(t).astimezone(zone) for t in (self.by, self.until))
        if not a.date() <= day <= b.date():
            return []
        lo = a.hour + a.minute / 60.0 if a.date() == day else 0.0
        hi = b.hour + b.minute / 60.0 if b.date() == day else 24.0
        return [(lo, hi)] if hi > lo else []


# Full-day window used when''')
s = open(P + 'dhw_schedule.py').read()
if '\nimport math' not in s:
    s = s.replace('import logging\n', 'import logging\nimport math\n', 1)
s = s.replace('from typing import Any, Final', 'from typing import Any, Final, NamedTuple', 1)
a = '''    binding: bool = False,
) -> list[Window]:
    """The hot-water demand windows in force'''
assert a in s
s = s.replace(a, a.replace(') ->', '    wish: HotWaterBy | None = None,\n) ->'), 1)
a = '    return binding_windows(windows) if binding else windows\n'
assert a in s
s = s.replace(a, '''    if wish is not None:
        windows = _normalize([*windows, *wish.on(day, when.tzinfo or timezone.utc)])
''' + a, 1)
open(P + 'dhw_schedule.py', 'w').write(s)

a = '    dhw_idle_min_temp: float = DEFAULT_DHW_IDLE_MIN_TEMP  # °C outside windows\n'
sub('thermal_model.py', a, a + "    #: What a person asked for by a time; only a solve's own copy carries it.\n    dhw_wish: HotWaterBy | None = None\n")

sub('dhw_planner.py', '''        wood_temps: np.ndarray | None,
        holiday_flags: np.ndarray | None = None,
    ) -> tuple[''', '''        wood_temps: np.ndarray | None,
        holiday_flags: np.ndarray | None = None,
        start: datetime | None = None,
    ) -> tuple[''')
sub('dhw_planner.py', '''            wood_temps,
            holiday_flags,
        )
''', '''            wood_temps,
            holiday_flags,
            h.start_time,
        )
''')
sub('dhw_planner.py', '''            ready_temps[ready_idx] = max(ready_temps[ready_idx], required_ready)
        return (''', '''            ready_temps[ready_idx] = max(ready_temps[ready_idx], required_ready)
        wish = params.dhw_wish
        if wish is not None and start is not None and (span := wish.steps(start, dt, n_steps)) is not None:
            least = min(store.store_temp_for_tap(wish.tap_c), dhw_setpoint)
            first, end = max(0, span[0]), span[1]
            in_window[first:end] = True
            floor_temps[first:end] = np.maximum(floor_temps[first:end], least)
            if span[0] >= 0:
                ready_idx = max(0, first - 1)
                ready_temps[ready_idx] = max(ready_temps[ready_idx], least)
        return (''')
