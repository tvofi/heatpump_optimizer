"""Reviewer's histories, on the finder's own World: what the new listener does once the entry is unloaded."""
import os,sys,asyncio
src=open(os.path.expanduser("~/eff2.py")).read().replace("asyncio.run(main())","")
exec(compile(src,"eff2","exec"))
def armed(w): return KEY in off_restore.diagnostics(w.entry)["armed"]
def n(w): return len([x for x in getattr(w.hass,"state_listeners",[]) if SW in x[0]])
async def go():
    # A plug that drops out and comes back off, unloaded: still owed
    w=await up(50); w.put("unavailable"); await spin(); await w.unload(); w.put("off"); await spin(); w.calls.clear()
    print("A dropout, unloaded: armed",armed(w),"listeners",n(w)); await w.remove(); print("  removal ->",w.end(),"listeners",n(w))
    # B successful unload: no listener, on
    w=await up(51); await w.unload(); print("B clean unload:",w.end(),"armed",armed(w),"listeners",n(w))
    # C failed unload, person on only, then reload + plan off, then stop: optimizer's own again -> on
    w=await up(52); w.put("unavailable"); await spin(); await w.unload(); await w.person("on"); w.entry.runtime_data=Runtime(); await w.setup(); await w.optimizer(False); await w.stop(); print("C reloaded, off by plan, stop ->",w.end(),"listeners",n(w))
    # D five reloads with the switch away: no stacking
    w=await up(53); w.put("unavailable"); await spin()
    for _ in range(5): await w.unload(); w.entry.runtime_data=Runtime(); await w.setup()
    print("D five reloads: listeners",n(w))
    # E setup fails after off_restore.async_setup (on_unload run, no unload): hold still watched, then a person's on/off, then setup
    w=await up(54)
    while w.entry._on_unload: w.entry._on_unload.pop()()
    print("E failed setup: armed",armed(w),"listeners",n(w)); await w.person("on","off"); w.entry.runtime_data=Runtime(); await w.setup(); w.calls.clear(); await w.stop(); print("  ->",w.end(),"writes",len(w.calls))
    # F first call hangs: time and one call; slow answer inside the wait
    w=await up(55)
    async def slow(): await asyncio.sleep(W*.7)
    w.fault=slow; t=await w.stop(); print("F slow answer 0.7 W ->",w.end(),"calls",len(w.calls),"wait %.2f W"%t)
    # G slow then refusal: second try cut at the same single wait
    w=await up(56)
    async def bad(): await asyncio.sleep(W*.7); raise RuntimeError("no")
    w.fault=bad; t=await w.stop(); print("G slow refusals ->",w.end(),"calls",len(w.calls),"wait %.2f W"%t,"armed",armed(w))
    # H arm after stop / after unload refused
    w=await up(57); await w.optimizer(True); await w.stop(); w.calls.clear(); await w.optimizer(False); print("H off asked after the stop: calls",w.calls,"armed",armed(w))
    # I removed entry: later events do nothing
    w=await up(58); w.put("unavailable"); await spin(); await w.unload(); w.put("off"); await w.remove(); await w.person("off","on"); print("I after removal: listeners",n(w))
asyncio.run(go())
