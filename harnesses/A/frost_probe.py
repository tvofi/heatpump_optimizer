import os, sys, asyncio, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import failcycle_common as F
import plants as P
real = P._r11ar_config
for frost, outdoor in ((True, "-5.0"), (True, "8.0")):
    P._r11ar_config = lambda duty="control", windows="08:00-09:00", frost=frost: real(duty, windows, frost)
    real_hass = P._r11ar_hass
    def h(*a, _o=outdoor, **k):
        hs = real_hass(*a, **k); hs.states.get("sensor.outdoor").state = _o; return hs
    F.P._r11ar_hass = h
    for trig in ("update", "ok"):
        r = F.run(trig, f"fp_{trig}_{time.monotonic_ns()}")
        print(f"frost={frost} outdoor={outdoor} {trig}: pre={r['pre']} final={r['final']} miss={r['miss']}")
    F.P._r11ar_hass = real_hass
