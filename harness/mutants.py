"""Mutants of the repair. python3 mutants.py <tree> <name>|list: rewrites one line in that throw-away tree."""
import sys
C, P = "coordinator.py", "plan_step.py"
E = "next(iter(step_starts), midnight)) is None"
M = {"never-ended": (C, "ended = covering_forecast_row(self._weather_forecast, " + E, "ended = False"),
     "judged-at-midnight": (C, E, "midnight) is None"),
     "judged-at-last-step": (C, E, "(list(step_starts) or [midnight])[-1]) is None"),
     "always-fades": (C, "math.inf if ended else OUTDOOR_ANCHOR_TAU_HOURS", "OUTDOOR_ANCHOR_TAU_HOURS"),
     "never-fades": (C, "math.inf if ended else OUTDOOR_ANCHOR_TAU_HOURS", "math.inf"),
     "storm-past-the-end": (C, "        health = getattr(self, \"_input_health\", None)\n        # An ended", "        wind = [25.0] * len(wind) if ended else wind\n        health = getattr(self, \"_input_health\", None)\n        # An ended"),
     "calm-past-the-end": (C, "        health = getattr(self, \"_input_health\", None)\n        # An ended", "        wind = [0.0] * len(wind) if ended else wind\n        health = getattr(self, \"_input_health\", None)\n        # An ended"),
     "live-one-repeats-too": (P, "if not (ended and starts[1:])", "if not starts[1:]"),
     "day-of-23h": (P, "day = timedelta(days=1)", "day = timedelta(hours=23)"),
     "a-day-is-too-short": (P, "if end - starts[0] < day", "if end - starts[0] <= day"),
     "no-short-guard": (P, "if end - starts[0] < day", "if False"),
     "one-day-too-many": (P, "// day + 1)", "// day + 2)"),
     "last-row-has-no-width": (P, "end = starts[-1] + (starts[-1] - starts[-2])", "end = starts[-1]"),
     "last-row-always-1h": (P, "(starts[-1] - starts[-2])", "timedelta(hours=1)"),
     "lone-row-not-asked": (P, "(ended and starts[1:])", "ended")}
if __name__ == "__main__":
    if sys.argv[2] == "list": print(*M)
    else:
        f, a, b = M[sys.argv[2]]; p = f"{sys.argv[1]}/custom_components/heatpump_optimizer/{f}"; s = open(p).read()
        assert s.count(a) == 1, (sys.argv[2], s.count(a)); open(p, "w").write(s.replace(a, b))
