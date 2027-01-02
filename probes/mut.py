"""The change's new mutation sites without a recorded test, and with "run" which of them the group's own new checks kill.

Run from the root of the tree under review: mut.py <base commit> list | run <folder for the trees> <mini.py>"""
import json, os, shutil, subprocess, sys
sys.path.insert(0, "tests")
import mutation_table as mt
base, what = sys.argv[1], sys.argv[2]
sites = mt.inventory()
new = mt.new_unpinned(mt.unpinned_sites(mt.load_budgets(), sites), mt.base_unpinned_sites(base, sites) or [])
changed = mt.changed_lines(base)
print(len(sites), "sites,", len(new), "new without a disposition")
if what == "list":
    print("keys of one site:", sorted(new[0]) if new else "-")
    for s in new: print(f"{s['file'].rsplit('/', 1)[-1]}:{s['line']} {s['kind']:10s} {s['old'].strip()[:110]}  ->  {str(s.get('new')).strip()[:90]}")
    sys.exit()
folder, mini = sys.argv[3], sys.argv[4]
root = os.getcwd()
def outcome(tree):
    env = {**os.environ, "PYTHONPATH": f"{tree}/tests:{tree}/tests/hastub", "PYTHONDONTWRITEBYTECODE": "1"}
    r = subprocess.run([sys.executable, mini], cwd=tree, env=env, capture_output=True, text=True, timeout=240)
    fails = [l.strip()[:110] for l in r.stdout.split("\n") if l.startswith("  FAIL")]
    if r.returncode: fails.append("died: " + (r.stderr.strip().split("\n") or ["?"])[-1][:100])
    return fails
tree = os.path.join(folder, "tree"); shutil.rmtree(tree, ignore_errors=True); os.makedirs(tree)
for part in ("custom_components", "tests/hastub"): shutil.copytree(part, os.path.join(tree, part))
for f in os.listdir("tests"):
    if f.endswith(".py"): shutil.copy(os.path.join("tests", f), os.path.join(tree, "tests", f))
print("null control, nothing changed:", outcome(tree) or "all pass", flush=True)
for s in new:
    rel = s["file"] if s["file"].startswith("custom_components") else os.path.relpath(s["file"], root)
    path = os.path.join(tree, rel); text = open(path).read(); lines = text.splitlines(keepends=True)
    i = s["line"] - 1
    if lines[i].rstrip("\n") != s["old"].rstrip("\n") and s["old"].strip() not in lines[i]:
        print("line not found", rel, s["line"]); continue
    lines[i] = (s["new"].rstrip("\n") + "\n") if s["new"].strip() and s["old"].strip() == lines[i].strip() else lines[i].replace(s["old"], s["new"])
    open(path, "w").write("".join(lines))
    try: got = outcome(tree)
    except subprocess.TimeoutExpired: got = ["ran out of time"]
    open(path, "w").write(text)
    print(("KILLED   " if got else "SURVIVED ") + f"{rel.rsplit('/', 1)[-1]}:{s['line']} {s['kind']} {s['old'].strip()[:90]} | {got[:1]}", flush=True)
shutil.rmtree(tree, ignore_errors=True)
