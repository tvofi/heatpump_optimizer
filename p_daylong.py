"""A message quiet hours held back, and Home Assistant off from before they end until the next quiet hours have begun."""
from datetime import timedelta

from home import T0, world


async def main(home):
    for off, minutes in (("03:00 to 09:00", 360), ("03:00 to 21:30", 1110), ("03:00 to 22:30", 1170), ("03:00 to 03:00", 1440)):
        h = await home("h", floor_return_temp_entity="sensor.fr", quiet=(22.0, 7.0)).start()
        dead, stop = T0 + timedelta(hours=9, minutes=15), T0 + timedelta(hours=15)
        gone = [{"input": "floor_return_temp_entity", "entity_id": "sensor.fr", "problem": "unavailable"}]
        stopped = False
        while h.now < T0 + timedelta(days=5):
            if h.now >= stop and not stopped:
                stopped = True
                h.stop(minutes)
                await h.start()
            await h.cycle(15, input_problems=gone if h.now + timedelta(minutes=15) >= dead else [])
        print(f"floor return dead from 21:15 on, Home Assistant off {off}: told {[x for x in h.log if 'told' in x]}; on the phone in five days {h.on_phone('floor_return')}")
world(main)
