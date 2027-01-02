"""Which zones the group's own eight checks ever read: the group's place in the list, whether it has a thermometer of its own, whether the indoor one reads. Nothing is changed, only noted."""
import collections, contextlib, io, sys
mini = sys.argv[1]
import harness  # noqa: F401
import solve_state  # noqa: F401
from heatpump_optimizer import inputs, rooms, coordinator
seen_groups, seen_rows = collections.Counter(), collections.Counter()
real_read, real_rows = inputs.read_groups, rooms.zones_published
def read_groups(reader, groups, indoor):
    for i, g in enumerate(groups):
        seen_groups[("first" if i == 0 else "later", "own thermometer" if g.sensor_entity else "none of its own", "indoor reads" if indoor.ok else "indoor silent")] += 1
    return real_read(reader, groups, indoor)
def zones_published(params, state, config, now, seen, report):
    k = len(params.zone_groups); seen_rows[("no groups" if not k else "groups", "a reading for each" if len(seen) >= k else "fewer readings than groups")] += 1
    return real_rows(params, state, config, now, seen, report)
for mod in list(sys.modules.values()):
    for name, real, new in (("read_groups", real_read, read_groups), ("zones_published", real_rows, zones_published)):
        if getattr(mod, name, None) is real: setattr(mod, name, new)
text = io.StringIO()
with contextlib.redirect_stdout(text): exec(compile(open(mini).read(), mini, "exec"), {"__name__": "mini"})
out = text.getvalue(); print("the eight checks:", out.count("  ok "), "ok,", out.count("  FAIL"), "fail")
print("zones read:"); [print("  ", *k, "|", n) for k, n in sorted(seen_groups.items())]
print("rows built:"); [print("  ", *k, "|", n) for k, n in sorted(seen_rows.items())]
