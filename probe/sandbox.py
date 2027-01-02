"""The economy blueprint of a tree in a real Home Assistant core: every warning and error the automation logs while the price enters the dear side,
then the same file with the lists built without .append, as a null control."""
import asyncio, logging, os, pathlib, re
from hx import *
F=os.environ["HEAD_TREE"]+"/blueprints/automation/economy_mode_on_price_peak.yaml"
S="sensor.heat_pump_optimizer_cost_current_electricity_price"
class Keep(logging.Handler):
    rows=[]
    def emit(self,r):
        m=r.getMessage()
        if r.levelno>=logging.WARNING and ("econ" in m.lower() or "template" in m.lower() or "append" in m or "unsafe" in m): self.rows.append(f"{r.levelname} {r.name}: {m}"[:330])
async def go(f,inp):
    calls=[]; Keep.rows=[]; h=Keep(); logging.getLogger().addHandler(h)
    box=await boot(f,"econ",inp,calls,{S:("1.0",{"day_rank":0.0})})
    for cur,rank in ((1.0,0.0),(2.0,0.9),(2.1,0.95),(1.0,0.1),(2.0,0.9)): await put(box.hass,S,cur,{"day_rank":rank})
    await end(box); logging.getLogger().removeHandler(h); return [c[2]["mode"] for c in calls],Keep.rows
async def main():
    print("HOME ASSISTANT",VERSION)
    for name,inp in (("defaults (place in the day)",{}),("fixed prices 1.5/1.2",{"price_high":1.5,"price_back_down":1.2})):
        modes,rows=await go(F,inp); print(f"  as pushed, {name}: modes set over two dear spells and one cheap: {modes or 'none'}"); print("".join(f"      {r}\n" for r in dict.fromkeys(rows)) or "      no warning\n",end="")
    t=pathlib.Path(F).read_text(); n=t.count(".append(")
    t=t.replace("{% set out = [] %}","{% set ns = namespace(out=[]) %}").replace("{% set _ = out.append(ok","{% set ns.out = ns.out + [(ok").replace(") %}{% endfor %}",")] %}{% endfor %}").replace("{{ out[1] and not out[0] }}","{{ ns.out[1] and not ns.out[0] }}")
    g=pathlib.Path(os.environ["PROBE_TMP"])/"econ_noappend.yaml"; g.write_text(t)
    modes,rows=await go(str(g),{}); print(f"  null control, the {n} .append replaced by a namespace list, defaults: {modes or 'none'}; {list(dict.fromkeys(rows)) or 'no warning'}")
asyncio.run(main())
