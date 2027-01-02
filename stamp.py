"""A thermometer that froze on one number but still reports: its age by the tree's one freshness rule."""
import os, sys, datetime as dt
ROOT = os.getcwd(); sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub")]
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer import inputs
now = dt.datetime(2027, 1, 2, 12, tzinfo=dt.timezone.utc); old = now - dt.timedelta(hours=26)
print("value unchanged for 26 h, reported a minute ago: age", inputs.state_age(NS(last_changed=old, last_updated=old, last_reported=now - dt.timedelta(minutes=1)), now))
print("dead for 26 h: age", inputs.state_age(NS(last_changed=old, last_updated=old, last_reported=old), now))
