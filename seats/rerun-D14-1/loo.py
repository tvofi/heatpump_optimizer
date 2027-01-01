"""Leave-one-out re-runs on scratch copies of the tree, for the aggregates with a droppable input cell. Writes loo.json."""
import json, os, re, shutil, subprocess, tempfile
from pathlib import Path
RR = Path(__file__).resolve().parent
D = "dev/audit/rounds/round13/D14"
env = dict(os.environ, PYTHONPATH="tests/hastub", PYTHONDONTWRITEBYTECODE="1")

def res(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=600)
    return dict(re.findall(r"^RESULT (\S+?)=(\S+)", p.stdout, re.M))

out = {}
with tempfile.TemporaryDirectory() as t:
    W = Path(t) / "tree"
    shutil.copytree(Path.cwd(), W, symlinks=True)
    p = W / D / "s1/gh_slice.json"
    d = json.loads(p.read_text())
    items = d["merge_red"]["items"]
    k = next(n for n, i in enumerate(items) if i.get("reddened_by_merge"))
    sha = items.pop(k)["merge_sha"][:10]
    p.write_text(json.dumps(d))
    out["D14-s1-03"] = f"{res(['python3', D + '/s1/gh_rows.py'], W).get('reddened')} with merge {sha} dropped from the slice (re-run)"
    (W / "custom_components/heatpump_optimizer/strings.json").unlink()
    got = res(["python3", D + "/s1-twin/detect_copy_style.py"], W)
    out["D14-s1-71"] = f"{got.get('total_outliers')} with strings.json (2 strings, tied for the largest file cell) removed (re-run)"
out.update({
    "D14-s1-01": "18 with the largest cell (en percent, 5) dropped; summed from this box's per-cell lines, not a separate run",
    "D14-s1-02": "8 with one copy of one constant renamed (the --perturb run)",
    "D14-s1-04": "1 with the second run dropped (posts_single of the same execution)",
    "D14-s1-72": "not an aggregate over cells: one call site, one cycle",
    "D14-s1-73": "not an aggregate: one difference of two peaks",
    "D14-s1-74": "not run: the aggregate's input file is not in the box",
    "D14-s1-75": "2 with one of the three tracker lines dropped; counted from this box's per-tracker lines, not a separate run"})
json.dump(out, open(RR / "loo.json", "w"), indent=1)
print(out["D14-s1-03"], "|", out["D14-s1-71"])
