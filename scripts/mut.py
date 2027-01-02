"""The body's six mutations, each in its own copy of the head; the suites it names, side by side."""
import subprocess, sys, os, shutil
H=os.environ["HOME"]; P="custom_components/heatpump_optimizer/"
M={
 "void":(P+"boost.py","        self.void = self.owes_plan\n","        self.void = False\n",["features_actuation"]),
 "waits":(P+"wishes.py",'        duty = DHW if wish.target == DHW else SPACE\n','        return None\n        duty = DHW if wish.target == DHW else SPACE\n',["boost_duration"]),
 "plan_mode":(P+"coordinator.py","        return wishes.book_of(self).mode_asked() or away_mode.mode_in_force(self._mode, self._away_state)","        return self._mode",["features_actuation"]),
 "fixed":(P+"coordinator.py","mode != MODE_OFF and (boost.held_for(coord).owes_plan or boost.plan_base(coord) is None)","False",["features_actuation"]),
 "refused":(P+"__init__.py","        await (await _async_lazy(hass, \"off_restore\")).async_refused(\n            hass, entry, coordinator_module.plan_stale_limit_minutes(coordinator.effective_config))\n","",["features_actuation"]),
 "tick":(P+"coordinator.py","or (refused and not coord._entry_released)","",["features_cycle"]),
}
n=sys.argv[1]; f,a,b,ts=M[n]; d=f"{H}/mut/{n}"
subprocess.run(["rm","-rf",d]); shutil.copytree(os.getcwd(),d,ignore=shutil.ignore_patterns("node_modules"))
s=open(f"{d}/{f}").read(); assert s.count(a)==1,(n,s.count(a)); open(f"{d}/{f}","w").write(s.replace(a,b))
for t in ts:
    r=subprocess.run([sys.executable,f"tests/{t}.py"],cwd=d,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":"tests/hastub"})
    print("MUT",n,t,"rc",r.returncode,"|",*[x.strip()[:170] for x in r.stdout.splitlines() if x.startswith("  FAIL")][:8],sep="\n   ",flush=True)
shutil.rmtree(d)
