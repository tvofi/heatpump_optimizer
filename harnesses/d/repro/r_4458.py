"""#4458 residue: Block Space Heating on a mode select with no DHW-only option and no space set-point entity.
Exit 1: the pump is left supply-on in a mode that serves heating, nothing gating it. --control: a select
offering DHW (Hot Water)."""
import sys, subprocess, os, asyncio
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import ast
NULL = "--control" in sys.argv
ns = {"__name__": "s", "__file__": "tests/features_actuation.py"}
def load(path, ranges):
    tree = ast.parse(open(path).read())
    ns["__file__"] = path
    class R:
        check = staticmethod(lambda *a, **k: None); section = staticmethod(lambda *a: None)
    ns["R"] = R
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)) or any(a <= n.lineno <= b for a, b in ranges):
            try: exec(compile(ast.Module([n], []), path, "exec"), ns)
            except Exception as e: pass
load("tests/features_actuation.py", [(5030, 5070)])
from heatpump_optimizer import pump_arbiter as pa, boost, const
space_key = [k for k, v in vars(const).items() if k.startswith("CONF_") and "SPACE_SETPOINT" in k and "UNIT" not in k]
key = getattr(const, space_key[0])
opts = ns["_R11AR_TUYA"] if NULL else ns["_AS_MODBUS"]
async def main():
    hass = ns["_r11ar_hass"]()
    for e, s in {"select.pump_mode": ns["FakeState"]("Heating" if NULL else "Heat + DHW", attributes={"options": list(opts)}),
                 "number.dhw_set": ns["FakeState"]("50", attributes={"min": 10, "max": 63, "step": 1}),
                 "switch.hp": ns["FakeState"]("on")}.items():
        hass.states.set(e, s)
    cfg = {**ns["_r11ar_config"](), key: ""}
    c = ns["_r11ar_coord"](hass, ns["FakeEntry"](data=cfg, entry_id="r4458"))
    c._mode, c._optimization_result = ns["_PA_AUTO"], ns["_r11ar_plan"]("s" * 8)
    c._current_state.dhw_temperature, c._current_state.dhw_start_hysteresis_k = 40.0, 5.0
    boost.held_for(c).set("space", True, ns["_R11AR_T0"], block=True)
    await ns["_r11ar_cycle"](c, 1); ns["_r11ar_settle"](hass)
    mode, tank, sw = (hass.states.get(x).state for x in ("select.pump_mode", "number.dhw_set", "switch.hp"))
    full = boost.held_for(c).full_block(ns["_R11AR_T0"])
    print(f"space_key={key} block_in_force={boost.blocks(boost.held_for(c), ns['_R11AR_T0'])} full_block={full} mode={mode!r} switch={sw} tank_set={tank}")
    return int(sw == "on" and "heat" in mode.lower() and "dhw (" not in mode.lower())
sys.exit(asyncio.run(main()))
