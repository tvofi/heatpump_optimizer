"""The prototype's one hunk that the newer solve-inputs head moved: what a month's figure leaves out, in the tree given."""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / "custom_components/heatpump_optimizer/coordinator.py"
s = p.read_text()
for old, new in (
    ('''                readings = ask.readings.lasting() if held_start or lasting else ask.readings
                return self._whatif_solve(asked, ask.config, ask.params, ask.state, ask.horizon, ask.start, held_start, readings)
''', '''                config, readings = ask.config, ask.readings
                if held_start or lasting:  # a wish is for today
                    config, readings = replace(config, asked={}), readings.lasting()
                return self._whatif_solve(asked, config, ask.params, ask.state, ask.horizon, ask.start, held_start, readings)
'''),
    ('''                bought = simulated if days is None or not snap.passing(
                    scratch.model.params.max_electrical_power) else await _month_solve(_scratch(overrides, lasting=True)[:2])
''', '''                bought = simulated if days is None or not (ask.config.asked or snap.passing(
                    scratch.model.params.max_electrical_power)) else await _month_solve(_scratch(overrides, lasting=True)[:2])
'''),
):
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{n} x {old[:80]!r}")
    s = s.replace(old, new)
p.write_text(s)
print("one hunk placed anew")
