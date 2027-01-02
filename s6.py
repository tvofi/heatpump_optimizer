"""The commands from the hand-back to an hour after the hung call returned at minute 200, duty Control."""
import asyncio

from rig import run

for h in ("weather", "mqtt", "save", "switch.hp", "mode"):
    r = asyncio.run(run(hang=h, until=200, duty="control"))
    print(h, "switch", [(x[0], x[1].split(".")[1]) for x in r["log"] if x[2] == "switch.hp" and 100 < x[0] < 262])
    print("   modes", [(x[0], x[3]) for x in r["log"] if x[2] == "select.pump_mode" and 100 < x[0] < 262])
    near = [(x[0], x[2], x[3]) for x in r["log"] if 100 < x[0] < 262 and x[2] != "mqtt:ecl110/command"]
    print("   twice in a minute", [n for n in set((m, e) for m, e, _ in near) if sum(1 for m, e, _ in near if (m, e) == n) > 1])
