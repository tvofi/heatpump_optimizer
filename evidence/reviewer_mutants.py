import subprocess, sys, pathlib, os
B="custom_components/heatpump_optimizer/"
M={
 "X1 restored length unvalidated": (B+"boost.py",
   'if isinstance(hours, (int, float)) and admitted("boost", {channel: {"hours": hours}}):',
   'if isinstance(hours, (int, float)):'),
 "X2 restored block held to the boost lead": (B+"boost.py",
   "held._expire_one(held.blocked, channel, parsed_block, now, _BLOCK_LEAD, settle=False)",
   "held._expire_one(held.blocked, channel, parsed_block, now, _MAX_LEAD, settle=False)"),
 "X3 service default four hours": (B+"services.py",
   "duration=duration or timedelta(hours=boost.BOOST_HOURS), extend=extend)",
   "duration=duration or timedelta(hours=4), extend=extend)"),
 "X4 switch window without the active guard": (B+"switch.py",
   "if start is None or not held.active(channel, dt_util.now()):",
   "if start is None:"),
 "X6 unknown sum priced at the two-hour tail": (B+"boost.py",
   "    if boosted is None or boosted >= BOOST_MAX:\n        return _SETTLE_CAP\n",
   "    if boosted is None:\n        return SPACE_SETTLE_TAIL\n    if boosted >= BOOST_MAX:\n        return _SETTLE_CAP\n"),
 "X7 extension restarts start (length = delta)": (B+"boost.py",
   "        self.length[channel] = dt_util.as_utc(until) - dt_util.as_utc(start)\n",
   "        self.length[channel] = delta\n"),
}
env=dict(os.environ, PYTHONPATH="tests/hastub")
for name,(f,a,b) in M.items():
    p=pathlib.Path(f); src=p.read_text()
    assert src.count(a)==1, (name, src.count(a))
    p.write_text(src.replace(a,b))
    try:
        r=subprocess.run([sys.executable,"tests/boost_duration.py"],capture_output=True,text=True,env=env,timeout=900)
        fails=[l for l in r.stdout.splitlines() if l.lstrip().startswith("FAIL")]
        last=[l for l in r.stdout.splitlines() if l.strip()][-1:] 
        print(f"{name}: rc={r.returncode} {last} ")
        for l in fails[:4]: print("   ",l)
    finally:
        p.write_text(src)
print("restored; git diff empty:", subprocess.run(["git","diff","--quiet"]).returncode==0)
