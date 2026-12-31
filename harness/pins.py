"""Pinned mutants, driven by the reached blocks only.

    pins.py draw OUT.json PER_SCRIPT SEED COVDIR SCRIPT...     (cwd: a checkout; PYTHONPATH tests:tests/hastub)  seeded draw from the ledger
    pins.py run  OUT.json INDEX RECDIR WT LOGS                 one mutant in its own checkout WT: reached blocks at the clean tree, then mutated
    pins.py table OUT.json LOGS RECDIR                         the result

Reached = blocks that execute the mutated line, or read its file as text. A line no traced block executes (import time, a child process) reaches every block.
"""
import json, os, random, re, subprocess, sys, time
mode, D = sys.argv[1:3]
if mode == "draw":
    import mutation_table as m
    per, seed, covd = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; rows = m.read_rows()["killed_by"]; out = []; rng = random.Random(seed); memo = {}
    for s in sys.argv[6:]:
        cov = json.load(open(f"{covd}/{s}.cov.json")); got = 0
        pool = sorted(a for a, e in rows.items() if e["killed_by"] == f"tests/{s}.py"); rng.shuffle(pool)
        for a in pool:
            p = m.ROOT / a.split(":", 1)[0]
            if not p.exists(): continue
            if p not in memo: src = p.read_text(); memo[p] = src, m.anchor_sites(src, list(m.candidates(p, m.LISTED, src=src)))
            src, sites = memo[p]; t = next((x for x in sites if x["anchor"] == a and x["old"] == rows[a]["old"]), None)
            if not t: continue
            rel = os.path.relpath(p, m.ROOT / "custom_components/heatpump_optimizer")
            on = set(cov["lines"].get(rel, {}).get(str(t["line"]), [])); txt = set(cov["text"].get(rel, []))
            out.append(dict(script=s, file=t["file"], line=t["line"], new=t["new"], kind=t["kind"], on=sorted(on), text=sorted(txt), anchor=a)); got += 1
            if got == per: break
    json.dump(out, open(D, "w")); print(len(out), "pins drawn")
elif mode == "wstop":     # the simpler arm: the whole script, unchanged and undivided, stopped at its first FAIL
    i, wt, logs = int(sys.argv[3]), sys.argv[5], sys.argv[6]; t = json.load(open(D))[i]; p = f"{wt}/{t['file']}"; src = open(p).read()
    lane = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane.py"); L = src.splitlines(True); L[t["line"] - 1] = t["new"] + "\n"
    try:
        open(p, "w").write("".join(L)); t0 = time.monotonic(); q = subprocess.run([sys.executable, lane, "whole", f"tests/{t['script']}.py", "--stop", "--known", f"{os.path.abspath(sys.argv[4])}/{t['script']}.txt"], cwd=wt, capture_output=True, text=True); s = time.monotonic() - t0
    finally: open(p, "w").write(src)
    open(f"{logs}/{i}-wstop.txt", "w").write(q.stdout + q.stderr); json.dump([q.returncode, len(re.findall(r"^\s+FAIL\s", q.stdout, re.M)), s], open(f"{logs}/{i}.wstop.json", "w"))
elif mode == "run":
    i, recd, wt, logs = int(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6]; t = json.load(open(D))[i]; s = t["script"]
    rec = json.load(open(f"{recd}/{s}.json")); allb = [b["name"].split("::", 1)[1] for b in rec["blocks"]]
    here = (set(t["on"]) | set(t["text"])) - {"<header>"}
    if not set(t["on"]) - {"<header>"}: here = set(allb)      # no block executes the line in this process: it may run in a child process
    p = f"{wt}/{t['file']}"; src = open(p).read(); lane = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane.py"); r = dict(i=i, script=s, kind=t["kind"], line=f"{os.path.basename(t['file'])}:{t['line']}", blocks=len(here), of=len(allb))
    def go(tag, *x):
        t0 = time.monotonic(); q = subprocess.run([sys.executable, lane, "lane", f"tests/{s}.py", "--rec", f"{recd}/{s}.json", "--blocks", "\x1f".join(sorted(here)), "--no-verify", *x], cwd=wt, capture_output=True, text=True)
        open(f"{logs}/{i}-{tag}.txt", "w").write(q.stdout + q.stderr); return q.returncode, len(re.findall(r"^\s+FAIL\s", q.stdout, re.M)), time.monotonic() - t0
    r["clean"] = go("clean")
    L = src.splitlines(True); L[t["line"] - 1] = t["new"] + "\n"
    try: open(p, "w").write("".join(L)); r["mut"] = go("mut"); r["stop"] = go("stop", "--stop")
    finally: open(p, "w").write(src)
    json.dump(r, open(f"{logs}/{i}.json", "w"))
else:
    logs, recd = sys.argv[3:5]; T = json.load(open(D)); by = {}
    whole = {s: json.load(open(f"{recd}/{s}.json")) for s in {t["script"] for t in T}}
    ws = {s: sum(r["stmt_s"]) for s, r in whole.items()}; tot = [0.0] * 5; ks = 0; k = 0; miss = 0
    print("script               mutated line                      blocks     clean  mutant  to first FAIL  whole script  whole to first FAIL  red checks")
    for i, t in enumerate(T):
        f = f"{logs}/{i}.json"
        if not os.path.exists(f): print("missing", i); miss += 1; continue
        r = json.load(open(f)); g = f"{logs}/{i}.wstop.json"; W = json.load(open(g)) if os.path.exists(g) else [0, 0, float("nan")]; ks += W[0] != 0; tot[4] += W[2]; red = r["clean"][0] == 0 and r["mut"][0] != 0; k += red
        for j, v in enumerate((r["clean"][2], r["mut"][2], r["stop"][2], ws[t["script"]])): tot[j] += v
        by.setdefault(t["script"], []).append((r["clean"][2], r["mut"][2], r["stop"][2], ws[t["script"]]))
        print(f"{t['script']:<20} {r['line']:<30} {r['blocks']:>4} of {r['of']:<4} {r['clean'][2]:6.1f} {r['mut'][2]:7.1f} {r['stop'][2]:9.1f} {ws[t['script']]:13.0f} {W[2]:16.1f}{'' if W[0] else ' (not killed)'}   {r['mut'][1]:>4} {'killed' if red else 'NOT KILLED (clean rc %s, mutant rc %s)' % (r['clean'][0], r['mut'][0])}")
    n = len(T) - miss; print(f"\n{n} pins, {k} killed by the reached blocks alone; seconds: clean {tot[0]:.0f}, mutant {tot[1]:.0f}, to first FAIL {tot[2]:.0f}, whole scripts {tot[3]:.0f}; undivided to first FAIL {tot[4]:.0f} ({ks} killed)")
    for s, v in by.items(): z = [sum(x) for x in zip(*v)]; print(f"  {s:<20} mutant/whole {z[1]/z[3]:.3f}   (clean+mutant)/(2 x whole) {(z[0]+z[1])/(2*z[3]):.3f}   median pin {sorted(x[1]/x[3] for x in v)[len(v)//2]:.3f}")
