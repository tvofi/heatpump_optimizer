import subprocess, sys, pathlib
wt = pathlib.Path(sys.argv[1]); f = wt / "tools/ci/gate.py"; orig = f.read_text()
M = [
 ("M1 every run owes this run's count", "(fast if r is me else", "(fast if True else"),
 ("M2 other run owes only listed shards", "[x.split(\" / \", 1)[1] for x in shards.owed_fast(r[\"jobs\"])]",
  "[k.split(\" / \", 1)[1] for k in r[\"jobs\"] if k.startswith(\"tests / \" + FAST[:-1])]"),
 ("M3 another run owes no fast job", "(fast if r is me else [x.split(\" / \", 1)[1] for x in shards.owed_fast(r[\"jobs\"])])",
  "(fast if r is me else [])"),
 ("M4 verdict loop reads this run's names", "        for n in owes(src, unit):", "        for n in owes(me, unit):"),
 ("M5 source pick reads this run's names", "for n in owes(r, unit)]", "for n in owes(me, unit)]"),
 ("M6 fresh reads this run's names", "        names = owes(r, unit)", "        names = owes(me, unit)"),
]
for name, a, b in M:
    assert orig.count(a) == 1, (name, orig.count(a))
    f.write_text(orig.replace(a, b))
    p = subprocess.run([sys.executable, "-I", str(f), "--self-test"], cwd=wt, capture_output=True, text=True)
    out = p.stdout + p.stderr
    fails = [l for l in out.splitlines() if l.startswith("FAIL")]
    last = [l for l in out.splitlines() if "checks," in l]
    print(f"{name}: {'KILLED' if p.returncode else 'SURVIVED'} rc={p.returncode} {last[-1] if last else out[-300:]}")
    for l in fails: print("   ", l[:200])
f.write_text(orig)
