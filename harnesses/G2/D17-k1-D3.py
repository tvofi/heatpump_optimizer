"""Own lens-2 harness for D17-k1-D3.
Doc: docs/configuration.md:1592 'On an on/off compressor whose minimum power is above the ceiling the pump stays off
inside those hours: the plan reports the shortfall'; strings.json:2872 idle_fuse = 'Capped by the fuse';
card 'why.sub_fuse': 'the fuse limit caps heating'; docs/automations.md:148 comfort_at_risk cause e.g. idle_fuse.
Metric: one real coordinator cycle, no main fuse configured, on/off compressor min 3.5 kW of max 4.5 kW,
pump night-mode schedule 22:00-06:00 at 0.7 (ceiling 3.15 < 3.5). Per published space_plan/dhw_plan step:
reason vs whether the step lies inside the schedule. Report idle_fuse inside/outside the window and the set of
reasons published inside the window. Arm B: same with fraction 0.8 (3.6 kW >= min) where nothing is forced off.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from own_rig import build, cycle, const
from datetime import datetime, timezone
NOW = datetime(2026, 1, 20, 18, 0, tzinfo=timezone.utc)

def arm(frac, tag):
    opts = {"heat_pump_max_power": 4.5, "heat_pump_min_power": 3.5, "compressor_modulation": "on_off",
            "silent_mode_windows": "22:00-06:00", "silent_mode_power_fraction": frac, const.CONF_DHW_TANK_VOLUME: 180.0}
    hass, e, c = build(NOW, {"sensor.indoor": "20.5", "sensor.outdoor": "-6.0"}, data={const.CONF_DHW_TANK_VOLUME: 180.0},
                       options=opts, outdoor=-6.0, price=lambda h: 0.3 if ((h + 18) % 24) < 6 or ((h + 18) % 24) >= 22 else 1.2, eid=tag)
    d = cycle(c)
    assert not (c.entry.options.get("main_fuse_amperes") or c.entry.data.get("main_fuse_amperes"))
    steps = [(ch, s) for ch in ("space_plan", "dhw_plan") for s in (d.get(ch) or {}).get("forecast") or []]
    ins = lambda s: (lambda h: h >= 22 or h < 6)(datetime.fromisoformat(s["t"]).astimezone(timezone.utc).hour)
    fin = sum(1 for _, s in steps if s.get("reason") == "idle_fuse" and ins(s))
    fout = sum(1 for _, s in steps if s.get("reason") == "idle_fuse" and not ins(s))
    nin = sum(1 for _, s in steps if ins(s))
    rin = sorted({str(s.get("reason")) for _, s in steps if ins(s)})
    pin = max((float(s.get("space_power") or s.get("dhw_power") or 0) for _, s in steps if ins(s)), default=0)
    print(f"RESULT frac={frac} idle_fuse_inside={fin}/{nin} idle_fuse_outside={fout}/{len(steps)-nin} reasons_inside={rin} max_power_inside={pin:.2f}")
    return fin

a = arm(0.7, "d3a"); b = arm(0.8, "d3b")
print(f"RESULT fuse_blamed_no_fuse_configured={a} null_frac08={b}")
