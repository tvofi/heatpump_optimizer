"""my own mutants: each a one-place change in the head's production; run the group's pins, and features_model for survivors"""
import subprocess,sys,os
W=sys.argv[1]; C=W+"/custom_components/heatpump_optimizer/"
M=[("start stronger","emitters.py","0.0 < sum(firsts[k] for k in mine) <= sum(rated[k] for k in mine)","sum(firsts[k] for k in mine) >= sum(rated[k] for k in mine)"),
("half a told zone is told","emitters.py","told = all(entries","told = any(entries"),
("groups take the first figure","emitters.py","return [min(nameplate, nzone_first_ua(p, group) or nameplate)","return [(nzone_first_ua(p, group) or nameplate)"),
("learned strength on the start","emitters.py","(first * learned[ids[zone]] if","(start * learned[ids[zone]] if"),
("loop answer read for groups","emitters.py"," and not p.nzone_active else -1]"," else -1]"),
("standing read as running","emitters.py","return loop_running(reader) is False","return not loop_running(reader)"),
("split samples kept","thermal_learning.py","split._replace(samples=min(split.samples, 1))","split"),
("balance with two tanks","thermal_learning.py","or params.two_tank_modelled or params.one_store","or params.one_store"),
("balance with a slab around the valve","thermal_learning.py"," or params.slab_fed_direct\n","\n"),
("balance over the house meter","thermal_learning.py","if tank_c is not None and house_heat_kw is None:","if tank_c is not None:"),
("balance sign","thermal_learning.py","* (tank_c - believed.buffer","* (believed.buffer_tank_temperature - tank_c + 0 * believed.buffer"),
("defrost unread","thermal_learning.py",".any_defrost or bool(self._ports.signals().defrosting)",".any_defrost"),
("cap by any slab","valve_store.py",'g.emitter_kind == "slab" and not g.bypasses_valve','g.emitter_kind == "slab"'),
("cold water folds","valve_store.py","if lb < 0.0 and not running:","if False:"),
("rated curve written over the cap","valve_store.py","if p.emitters_rated or not p.valve_flow_written:","if not p.valve_flow_written:"),
("coarse small tank","zone_physics.py","max(valve_ua(p), nameplate_ua(p))","valve_ua(p)"),
("group open part","emitters.py","open_parts.get(group.group_id, p.emitter_open_part)","p.emitter_open_part"),
("seed dropped","emitter_learning.py","if not (seed_flag or taught(cnt)","if not (taught(cnt)"),
("reopen on every load","thermal_learning.py","if HEAT_LOSS_ANCHOR_KEYS[-1] not in stored and starts_apart","if starts_apart"),
("basis kept","ledger.py","REFERENCE_BASIS = 8","REFERENCE_BASIS = 7")]
drv='''
import sys,os
sys.argv=["g"]; sys.path[:0]=["tests","tests/hastub","custom_components"]
import guard_pins as g
try: bad=[k for k,v in g._emitter_known_pins().items() if not v]
except Exception as e: bad=["raise "+repr(e)[:80]]
print("KILLED" if bad else "ALIVE",bad[:2])
'''
open("pins.py","w").write(drv)
def go(): return (subprocess.run([sys.executable,os.path.abspath("pins.py")],cwd=W,capture_output=True,text=True).stdout.strip().splitlines() or ["?"])[-1]
print("clean",go(),flush=True)
for n,f,a,b in M:
    s=open(C+f).read(); c=s.count(a)
    if c!=1: print(n,"NOMATCH",c); continue
    open(C+f,"w").write(s.replace(a,b))
    try: print(n,"|",go()[:230],flush=True)
    finally: open(C+f,"w").write(s)
