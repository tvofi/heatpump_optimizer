"""The displace commands around a hung MQTT call's late return, and a hung switch-off that lands late."""
import asyncio

from rig import run

for d in ("off", "control"):
    r = asyncio.run(run(hang="mqtt", until=200, duty=d))
    for x in r["log"]:
        if 60 < x[0] < 235 and "mqtt" in str(x[2]):
            print(d, x[0], x[2], x[3][:230])
r = asyncio.run(run(hang="switch.hp", at=30, until=200))
print("the off never landed until 200:", r["switch"][:6], [(x[0], x[1]) for x in r["log"] if x[2] in ("switch.hp",)][:6])
