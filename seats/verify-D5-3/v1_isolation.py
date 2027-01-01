"""V1: does each file's --fix take that file's count to 0 and leave every other file's count where it was?
Run: python3 ~/verify-D5-3/v1_isolation.py   (after v1_rerun.sh)"""
import glob, os, re
R = os.path.expanduser("~/verify-D5-3/runs/")
rd = lambda p: dict(re.findall(r"c1_false\[(.*?)\]=(\d+)", open(p).read()))
base = rd(R + "c1_all.txt")
ok, bad = 0, []
for p in sorted(glob.glob(R + "fix_*.txt")):
    f = p.split("fix_")[1][:-4]
    d = rd(p)
    if d and all(d.get(k) == ("0" if k.split(":")[1] == f else v) for k, v in base.items()): ok += 1
    else: bad.append(f)
files = {k.split(":")[1] for k in base}
print(f"RESULT isolated_perturbations={ok} of {len(files)} files; not isolated or not run: {bad}")
print(f"RESULT base_total={sum(map(int, base.values()))} units")
