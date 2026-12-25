import pathlib, re
O = pathlib.Path("."); N = pathlib.Path("A4/logs/null1")
def fails(p): return {re.split(r"\s{2}\[", l.strip()[5:])[0] for l in p.read_text(errors="replace").split("\n") if re.match(r"\s*FAIL ", l)}
def base(script):
    p = O / "logs/null" / f"{script}.log" if script.startswith("e1_") else N / f"{script}.log"
    return fails(p) if p.exists() else set()
for d in sorted((O / "logs").iterdir()):
    if d.name.startswith("null"): continue
    print("##", d.name)
    summ = (d / "summary.txt").read_text() if (d / "summary.txt").exists() else ""
    for f in sorted(d.glob("*.log")):
        new = fails(f) - base(f.stem)
        rc = re.search(rf"^{f.stem} (rc=\d+)", summ, re.M)
        print(f"  {f.stem} {rc.group(1) if rc else ''} new_red={len(new)}")
        for n in sorted(new): print("     -", n[:150])
