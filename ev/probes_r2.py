"""Reviewer's probes: edit a temp copy of the live package, run a runner's audit_repo, print the finding diff vs clean."""
import subprocess, sys, shutil, tempfile, json, collections, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
SP=Path(sys.argv[1]); C="custom_components/heatpump_optimizer/"
REG="_register(SPACE, stale=True, cooling=True)"
P={
"clean":[],
"unregister-circ-space":[("circulation.py",REG,"pass")],
"no-switch-release-cycle":[("legionella.py","await switch.release(now, keep=switch.entity_id)","pass"),("legionella.py","await switch.release(now)","pass")],
"no-switch-release-unload":[("legionella.py","await self.disinfect.release_blind()","pass")],
"shutdown-skips-legionella":[("coordinator.py","await self._legionella.async_release_switch()","pass")],
"no-unload":[("__init__.py",'restore = (await _async_lazy(hass, "off_restore")).async_unload','restore = _nothing')],
"no-expire":[("__init__.py","await restore_mod.async_expire(hass, entry)","pass")],
"no-mode-change":[("coordinator.py","await off_restore.async_mode_change(","await _nothing(")],
"no-cycle-coord":[("coordinator.py","await off_restore.async_cycle(","await _nothing(")],
"no-cycle-any":[("coordinator.py","await off_restore.async_cycle(","await _nothing("),("supply_hold.py","await off_restore.async_cycle(","await _nothing(")],
"circ-space-stale-false":[("circulation.py",REG,"_register(SPACE, stale=False, cooling=True)")],
"supply-stale-false":[("pump_arbiter.py","off_restore.register_consumer(SUPPLY, _supply_restorer, stale=True)","off_restore.register_consumer(SUPPLY, _supply_restorer)")],
"numbers-stale-false":[("number_restore.py","off_restore.register_consumer(key, restorer, write, stale=True, cooling=cooling)","off_restore.register_consumer(key, restorer, write, cooling=cooling)")],
"supply-unregistered":[("pump_arbiter.py","off_restore.register_consumer(SUPPLY, _supply_restorer, stale=True)","pass")],
"arbiter-row-unregistered":[("pump_arbiter.py","off_restore.register_release(ROW, _release_row, keeps=_retakes)","pass")],
"arbiter-space-unregistered":[("pump_arbiter.py","off_restore.register_consumer(CONSUMER, _restorer, write=write_setpoint_c)","pass")],
"curve-stale-true":[("heat_curve.py","off_restore.register_consumer(CONSUMER, _restorer, write=write_setpoint, cooling=True)","off_restore.register_consumer(CONSUMER, _restorer, write=write_setpoint, cooling=True, stale=True)"),("heat_curve.py","off_restore.register_consumer(MQTT_CONSUMER, _mqtt_restorer, cooling=True)","off_restore.register_consumer(MQTT_CONSUMER, _mqtt_restorer, cooling=True, stale=True)")],
"cycle-after-stale-return":[("coordinator.py","        if not self._current_action or self._mode == MODE_OFF:\n            return\n        if stale:","        if stale:"),],
"arm-removed-circ":[("circulation.py","if not await off_restore.async_arm(hass, entry, config, pump):\n            return","if False:\n            return")],
"unrelated-Other":[("__init__.py",'restore = (await _async_lazy(hass, "off_restore")).async_unload','restore = _nothing'),("__init__.py","await restore_mod.async_expire(hass, entry)","pass"),("supply_hold.py",None,"\n\nclass Other:\n    async def async_unload(self): pass\n    async def async_expire(self): pass\nasync def elsewhere():\n    await Other().async_unload()\n    await Other().async_expire()\n")],
}
def one(tree,name):
    d=Path(tempfile.mkdtemp(dir=SP)); shutil.copytree(SP/tree/"custom_components",d/"custom_components",ignore=shutil.ignore_patterns("__pycache__"))
    for f,o,n in P[name]:
        p=d/C/f; t=p.read_text()
        if o is None: p.write_text(t+n); continue
        assert t.count(o)==1,(name,f,o,t.count(o)); p.write_text(t.replace(o,n))
    r=subprocess.run([sys.executable,"-I",str(SP/tree/"tools/audit/operation_runner.py"),"run","--repo",str(d)],capture_output=True,text=True)
    shutil.rmtree(d)
    return r.returncode,collections.Counter(re.sub(r" \| \w+:.*?hold ('[^']+').*",r" \1",l)[11:] for l in r.stdout.splitlines() if l.startswith("UNREL")),r.stderr[-300:]
for tree in sys.argv[2:]:
    with ThreadPoolExecutor(3) as ex: res=dict(zip(P,ex.map(lambda n:one(tree,n),P)))
    base=res["clean"][1]
    for n,(rc,f,e) in res.items():
        print(f"## {tree} {n} rc={rc} total={sum(f.values())} {e}")
        if n=="clean": [print("   ",k,v) for k,v in f.items()]
        else:
            for k in sorted(set(f)|set(base)):
                if f[k]!=base[k]: print("   ",k,base[k],"->",f[k])
