"""Reviewer's probe on the finder's findings.py helpers: every service write with both plans empty, by control kind and mode.
Run from the tree root with the finder's directory on argv[1]."""
import sys, asyncio, io, contextlib
sys.path.insert(0, sys.argv[1])
import findings as f
c = f.c
print("set-point consts:", [k for k in dir(c) if "SETPOINT_ENTITY" in k])
KINDS = {
 "supply switch": ({c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}, {"switch.hp": "off"}),
 "set-point only": ({c.CONF_SPACE_SETPOINT_ENTITY: "number.sp"}, {"number.sp": "20"}),
 "no control": ({}, {}),
}
for kind, (cfg, st) in KINDS.items():
    for mode in (c.MODE_AUTO, c.MODE_ECONOMY, c.MODE_COMFORT, c.MODE_BOOST, "off"):
        try:
            with f.clock():
                hass, entry, coord = f.seed(cfg, st); calls = f.record(hass); coord._mode = mode
                async def nosolve(): return "no"
                coord.async_run_optimization = nosolve
                with contextlib.redirect_stdout(io.StringIO()):
                    asyncio.run(coord._async_update_data())
            print(f"{kind:15} {mode:8} writes={[x[:2] for x in calls if x[0] != 'weather']}")
        except Exception as e:
            print(kind, mode, "ERR", repr(e)[:160])
