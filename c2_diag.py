"""The sibling of c1_room: what the diagnosis of the last interval calls the actual room, with a dead indoor sensor (runs on main too)."""
import common
from common import *
import c1_room as c1

for what in ("live (null control)", "unavailable since the start", "unavailable, a plan in force"):
    _got, c = run(lambda: c1.drive(what))
    rec = c._last_interval_record
    print(f"{what}: diagnosis record 'actual' {None if rec is None else rec['actual']}; _reading_ok(indoor) {c._reading_ok('indoor_temp_entity')}")
