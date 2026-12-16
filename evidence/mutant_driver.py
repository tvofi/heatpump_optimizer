import sys, subprocess, shutil, os, tempfile, json
wt=sys.argv[1]; src=open(wt+"/tests/replay.py").read()
M = {
 "A-max": ("""            **(COST_CLASS_BUDGETS[name][borrowed] if borrowed else {})}""",
           """            **{k: max(b[k] for b in COST_CLASS_BUDGETS[name].values() if k in b) for b in COST_CLASS_BUDGETS[name].values() for k in b}}"""),
 "A-below-last": ("        return names[0]\n", "        return names[-1]\n"),
 "A-above-strict": ("return names[-1] if ref_ms >= COST_RUNNER_CLASSES[names[-1]][1] else None",
                    "return names[-1] if ref_ms > COST_RUNNER_CLASSES[names[-1]][1] else None"),
 "A-above-none": ("return names[-1] if ref_ms >= COST_RUNNER_CLASSES[names[-1]][1] else None", "return None"),
 "A-below-lte": ("    if ref_ms < COST_RUNNER_CLASSES[names[0]][0]:", "    if ref_ms <= COST_RUNNER_CLASSES[names[0]][0]:"),
 "B-inside-always": ("if vals and min(span) <= math.sqrt(min(vals) * max(vals)) <= max(span):", "if vals:"),
 "B-never": ("if vals and min(span) <= math.sqrt(min(vals) * max(vals)) <= max(span):", "if False:"),
 "B-lo-strict": ("if vals and min(span) <= math.sqrt", "if vals and min(span) < math.sqrt"),
 "B-hi-strict": ("max(vals)) <= max(span):", "max(vals)) < max(span):"),
 "B-mean": ("math.sqrt(min(vals) * max(vals)) <= max(span)", "(min(vals) + max(vals)) / 2 <= max(span)"),
 "B-bound-all": ("bound_classes = _gap_groups(pre,", "bound_classes = _gap_groups(jobs,"),
 "B-module-anchor": ("named = [c for c in cuts if c[\"fixture\"] == name]", "named = [c for c in COST_CUTS if c[\"fixture\"] == name]"),
 "B-earliest-anchor": ("anchor = max(named, key=lambda c: c[\"from\"])", "anchor = min(named, key=lambda c: c[\"from\"])"),
 "B-post-strict": ("post = [t for t in jobs if created[t[0]] >= anchor[\"from\"]]", "post = [t for t in jobs if created[t[0]] > anchor[\"from\"]]"),
 "B-pre-incl": ("pre = [t for t in jobs if created[t[0]] < anchor[\"from\"]]", "pre = [t for t in jobs if created[t[0]] <= anchor[\"from\"]]"),
 "B-band-lo-incl": ("vals = [value(t) for t in post if lo <= t[1][0] < hi]", "vals = [value(t) for t in post if lo < t[1][0] < hi]"),
 "B-band-all": ("vals = [value(t) for t in post if lo <= t[1][0] < hi]", "vals = [value(t) for t in post]"),
 "B-metric-fixed": ("[anchor[\"metric\"]]", "[\"loop_cpu_ratio\"]"),
 "derive-keep-all": ("if j not in gone]", "if True]"),
 "derive-fallback-empty": ("              or [((r, lr), a) for _, (r, lr), a in g] for _, g in classes]", "              for _, g in classes]"),
 "offenders-keep-all": ("if \"clean\" not in runs or job in gone[fixture]:", "if \"clean\" not in runs:"),
 "gap-ge-gt": ("        if ruler(cur) - ruler(prev) >= gap_ms:", "        if ruler(cur) - ruler(prev) > gap_ms:"),
 "bands-widen": ("+ [rs[-1][-1] * 1.05])", "+ [rs[-1][-1] * 1.06])"),
 "centre-nosqrt2": ("round(math.sqrt(COST_DETECTION * min(vals) * max(vals)), 4)", "round(math.sqrt(2 * min(vals) * max(vals)) * 1.0, 4)"),
 "cut-factor": ("\"from\": \"2026-12-13T12:23:15Z\", \"factor\": 1.0912,", "\"from\": \"2026-12-13T12:23:15Z\", \"factor\": 1.09,"),
 "cut-drop": ("    {\"commit\": \"3a96a0182a\",", "    {\"commit\": \"3a96a0182a\", \"fixture_\": 0,"),
 "budget-ref53": ("\"ref53\": {'cpu_ratio': 1.4361}", "\"ref53\": {'cpu_ratio': 1.316}"),
 "drift-null-1": ("COST_DRIFT_NULL = 14601119 / 13179513", "COST_DRIFT_NULL = 1.0"),
 "notice-class": ("f\"{fallback_class(name, ref_ms)}); append", "f\"{None}); append"),
}
res={}
for k,(o,n) in M.items():
    if src.count(o)!=1: res[k]=f"SITE-COUNT {src.count(o)}"; print(k,res[k],flush=True); continue
    d=wt; open(d+"/tests/replay.py","w").write(src.replace(o,n))
    try:
        p=subprocess.run([sys.executable,"-I",os.path.expanduser("~/ctl.py"),d],capture_output=True,text=True,timeout=300,cwd=d)
        line=[l for l in p.stdout.splitlines() if l.startswith("RED")] or [("CRASH "+p.stderr.strip().splitlines()[-1]) if p.stderr.strip() else "NOOUT"]
        res[k]=line[0]
    except Exception as e: res[k]="ERR "+str(e)
    print(k, res[k][:200], flush=True)
open(wt+'/tests/replay.py','w').write(src)
json.dump(res, open(sys.argv[2],"w"), indent=1)
