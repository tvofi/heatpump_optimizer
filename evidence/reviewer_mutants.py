import subprocess, sys, os
W="/root/wt"; P=W+"/custom_components/heatpump_optimizer/"
M=[
 ("A abs instead of max(-kw,0)", "heat_energy.py", "max(-float(kw), 0.0) for kw in space_net_kw", "abs(float(kw)) for kw in space_net_kw"),
 ("B dt dropped from outflow term", "heat_energy.py", "for kw in space_net_kw) * dt_h", "for kw in space_net_kw)"),
 ("C forecast never recounts", "dhw_planner.py", "space_side = optimal_space if combi_fraction is None else (", "space_side = optimal_space if True else ("),
 ("D settlement ignores fraction", "coordinator.py", 'recount_dhw(dhw_share, pending.get("combi_dhw_fraction"))', 'recount_dhw(dhw_share, None)'),
 ("E pending key not captured", "coordinator.py", '"combi_dhw_fraction": self._current_action.get("combi_dhw_fraction"),', ''),
 ("F except reset removed", "optimizer.py", "            self._combi_dhw_fraction = None\n\n        return space_power", "            pass\n\n        return space_power"),
 ("G per-solve reset removed", "optimizer.py", "self._combi_dhw_fraction = None  # until", "pass  # until"),
 ("H fraction inverted (1-f)", "heat_energy.py", "return dhw if fraction is None else dhw * fraction", "return dhw if fraction is None else dhw * (1 - fraction)"),
 ("I economics passes None", "optimizer.py", "h.humidity,\n                self._combi_dhw_fraction,", "h.humidity,\n                None,"),
]
out=[]
for name,f,a,b in M:
    path=P+f; s=open(path).read()
    n=s.count(a)
    if n!=1: out.append(f"{name}: NOT APPLIED (count {n})"); continue
    open(path,"w").write(s.replace(a,b))
    try:
        r=subprocess.run(["python3","tests/features_inputs.py"],cwd=W,env=dict(os.environ,PYTHONPATH="tests/hastub"),capture_output=True,text=True,timeout=600)
        txt=r.stdout+r.stderr
        fails=[l.strip() for l in txt.splitlines() if l.strip().startswith(("FAIL","fail","✗")) or "Error" in l][:3]
        verdict="SURVIVED" if "ALL 15 FEATURE CHECKS (inputs) PASSED" in txt else "KILLED"
        out.append(f"{name}: {verdict} rc={r.returncode} :: {' | '.join(fails)[:400]}")
    finally:
        open(path,"w").write(s)
print("\n".join(out))
