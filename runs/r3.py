"""S9 at chosen minutes: three pauses, a heating run, four points in the two hot-water runs."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import r2; from r2 import *
kind = sys.argv[1]
for variant, closing, passing in (("no S9", 0, 0), ("S9 as written", 0, 0), ("S9 closing reason", 1, 0)):
    for lag in (0, 60):
        with um.patch.object(OR, "_CLOSING_REASONS", OR._CLOSING_REASONS + ((OR.TIMED,) if closing else ())):
            for m in (100, 300, 605, 640, 1010):
                ran, on, heats, mode, water, sent = R.go(stop_at(kind, m, variant, lag))
                print(f"{kind:14} {variant:18} {'late  ' if lag else 'prompt'} min {m:4} {'run  ' if ran else 'pause'} on {on} heats {heats} {mode} {water} sent {[(k, list(d.values())) for k, s, d in sent]}", flush=True)
