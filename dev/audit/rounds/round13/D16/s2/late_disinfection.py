"""D16.M3: the pump's disinfection switch against the plan's disinfection step.

Metric: minutes of the plan's commanded disinfection steps (dhw_reason legionella, booked dhw-only) in which the
        configured switch, under control, is not on. The step before books `pre`; the arbiter writes every mode itself.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/late_disinfection.py [--fix]
Expected: off_minutes as REPORT.md (exact); --fix (the guard asks the mode the select holds now) moves it to 0.
          Null control: pre=dhw-only, whose last reading already makes hot water, 0 both ways.
Hooks: heatpump_optimizer.legionella:LegionellaGuard._drive_switch, disinfection:DisinfectionSwitch.turn_on,
       pump_signals:PumpSignals.makes_no_dhw (driven through the step tail).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container. Counts on a frozen clock.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cells as c  # noqa: E402
from rig import *  # noqa: E402,F403

c0, t0 = time.process_time(), time.thread_time()
total, null, cells = 0, 0, []
for every in (30, 60):
    for pre in ("partial", "full", "dhw-only"):
        for phase in (0, 5, 14):
            r = c.R([pre, pre, "dhw-only", "dhw-only", "dhw-only", "dhw-only", "idle"], unit="flow", tank=40, extra=c.BASE, phase=phase, on="on",
                    cycle_every=every)
            seed_freq(r)
            g = r.coord._legionella
            act = g._action
            r.coord._thermal_params.dhw_legionella_enabled = True
            g._action = lambda: {**act(), **({"dhw_reason": c.MODS["legionella"].REASON_LEGIONELLA} if 30 <= c.NOW[0] < 90 else {})}
            if "--fix" in sys.argv:
                live = c.MODS["pump_mode"].capability
                g._dhw_blocked = lambda r=r: not live(r.hass.states.get(MODE).state).dhw
            off, modes, real = [], set(), r.pump.step

            def step(rig):
                real(rig)
                if 31 <= c.NOW[0] < 90:  # from the first full minute
                    modes.add(rig.hass.states.get(MODE).state)
                    if rig.hass.states.get(c.DIS).state != "on":
                        off.append(c.NOW[0])
            r.pump.step = step
            r.run(90)
            print(f"CELL pre={pre} cycle={every} phase={phase} off_minutes={len(off)} first={off[:1]} last={off[-1:]} modes_written={sorted(modes)}")
            cells.append(len(off)) if pre != "dhw-only" else None
            total, null = total + (len(off) if pre != "dhw-only" else 0), null + (len(off) if pre == "dhw-only" else 0)
print(f"RESULT off_minutes={total} min\nRESULT cells={len(cells)} count\nRESULT worst={max(cells)} min\nRESULT least={min(cells)} min"
      f"\nRESULT off_minutes_drop_worst={total - max(cells)} min\nRESULT null_off_minutes={null} min")
tail_results(c0, t0)
