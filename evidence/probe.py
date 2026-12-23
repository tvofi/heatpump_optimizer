"""Drives the two functions whose modules had the import conflict, across Stockholm's DST changes."""
import sys, os
sys.path[:0] = [os.path.abspath(p) for p in ("tests/hastub", "tests", "custom_components")]
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from heatpump_optimizer import notifier, debugger
Z = ZoneInfo("Europe/Stockholm"); U = timezone.utc


def say(ok, text):
    print("ok  " if ok else "FAIL", text)


P = [{"input": "floor_return_temp_entity", "entity_id": "sensor.fr"}]
t0 = datetime(2026, 3, 29, 0, 50, tzinfo=U).astimezone(Z)
for off, want in ((-30, False), (0, True)):
    now = (t0.astimezone(U) + timedelta(minutes=notifier.FLOOR_RETURN_SILENT_MINUTES + off)).astimezone(Z)
    got = notifier.floor_return_silence(P, t0, now)[1] is not None
    say(got is want, f"notifier spring {off:+d} min alert={got} want={want}")
b = {"start": datetime(2026, 10, 25, 0, 0, tzinfo=Z), "at": None, "gap": [], "cols": {}, "last": {}, "n": 0}
debugger.trace_add(b, datetime(2026, 10, 25, 2, 45, tzinfo=Z, fold=0), {"a": "1"})
debugger.trace_add(b, datetime(2026, 10, 25, 2, 0, tzinfo=Z, fold=1), {"a": "2"})
say(b["gap"] == ["0", "14"], f"debugger autumn fold gap={b['gap']} want ['0', '14']")
w = debugger.replay_window(None, datetime(2026, 4, 1, 12, tzinfo=U).astimezone(Z))
say(w[1].astimezone(U) - w[0].astimezone(U) == debugger.REPLAY_SPAN,
    f"debugger replay_window over spring: {w[1].astimezone(U) - w[0].astimezone(U)} want {debugger.REPLAY_SPAN}")
