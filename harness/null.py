"""No block pressed: every write, action and switch attribute over 6 h of cycles, one line each."""
import sys; sys.argv = sys.argv[:1]
import rig, asyncio, json; from rig import *
async def main():
    for fl, room in ((19., 20.5), (19., 17.0), (16., 16.5), (21., 19.0)):
        fresh(); r = Rig({"min_temperature": fl}, t_out=3.0); r.vals["sensor.indoor"] = (str(room), "°C"); await r.start()
        for i in range(8):
            await r.cycle(45)
            print(fl, room, i, json.dumps([r.writes(), {k: v for k, v in (r.c._current_action or {}).items()}], default=str, sort_keys=True))
            print("ATTR", fl, room, i, r.ents["switch.block_space"].extra_state_attributes)
asyncio.run(main())
