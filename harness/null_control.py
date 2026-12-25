"""null_control.py <tree>: three items believed sound, driven on a tree that has them (v11.1.0) and on one that has not (v11.0.0)."""
import sys, datetime as dt
sys.path[:0] = [sys.argv[1], sys.argv[1] + "/tests/hastub"]
from custom_components.heatpump_optimizer import room_history as R, drift as D, config_flow as F
def t(name, f):
    try: r = f()
    except Exception as e: r = f"RAISES {type(e).__name__}"
    print(name, "->", r)
t("py3-39 room report with no room yet", lambda: R._correlations({}).shape)
def edge():
    w = D.stored_instant("0001-01-01T00:30:00+14:00"); return None if w is None else w.astimezone(dt.timezone.utc)
t("py4-22 a damaged stamp turned to UTC", edge)
t("py1-19 the stored answer True and a posted 1 are one setting", lambda: F._same_setting(True, 1))
