#!/usr/bin/env python3
"""Real `git merge` of two branches, each appending one _rca entry to the tree's register.
usage: python3 out/h_register_merge.py TREE_ROOT [SCRATCH_DIR]
Cells: {as committed, final newline added} x {driver installed by its own --install, no driver}.
Metric per cell: git merge exit code, conflict hunks, both entries present, JSON parses."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
root = Path(sys.argv[1]).resolve()
scratch = sys.argv[2] if len(sys.argv) > 2 else None
F = "dev/audit/config/bugclasses.json"
ENV = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", PYTHONDONTWRITEBYTECODE="1",
           GIT_AUTHOR_NAME="h", GIT_AUTHOR_EMAIL="h@x.invalid", GIT_COMMITTER_NAME="h", GIT_COMMITTER_EMAIL="h@x.invalid")
def git(d, *a, check=True):
    r = subprocess.run(["git", *a], cwd=d, env=ENV, capture_output=True, text=True)
    if check and r.returncode: raise RuntimeError(r.stderr)
    return r
def cell(driver, newline_base, newline_sides=None, edit_other=False):
    newline_sides = (newline_base, newline_base) if newline_sides is None else newline_sides
    d = Path(tempfile.mkdtemp(dir=scratch))
    for rel in (F, ".gitattributes", "tools/merge/ledger_merge.py"):
        (d / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(root / rel, d / rel)
    base = (d / F).read_bytes().decode().rstrip("\n") + ("\n" if newline_base else "")
    (d / F).write_text(base)
    git(d, "init", "-q", "-b", "trunk"); git(d, "add", "-A"); git(d, "commit", "-qm", "base")
    if driver:
        subprocess.run([sys.executable, "tools/merge/ledger_merge.py", "--install"], cwd=d, env=ENV, check=True, capture_output=True)
    for br, nl in zip(("a", "b"), newline_sides):
        git(d, "checkout", "-q", "-b", br, "trunk")
        v = json.loads(base); v["_rca"]["zz-%s" % br] = {"record": "r-%s" % br}
        (d / F).write_text(json.dumps(v, indent=2, ensure_ascii=False) + ("\n" if nl else ""))
        git(d, "commit", "-qam", br)
    git(d, "checkout", "-q", "a")
    r = git(d, "merge", "--no-edit", "b", check=False)
    got = (d / F).read_text()
    try: json.loads(got); parses = True
    except ValueError: parses = False
    body = re.sub(r"(?m)^(<{7}|>{7}|\|{7}).*$", r"\1", got)
    out = dict(rc=r.returncode, hunks=len(re.findall(r"(?m)^<{7}", got)), both=("zz-a" in got and "zz-b" in got),
               parses=parses, final_nl=got.endswith("\n"), msg=" | ".join(l for l in r.stderr.splitlines() if "LEDGER" in l)[:200])
    shutil.rmtree(d)
    return out, body
base_text = (root / F).read_text()
print("committed_final_newline", base_text.endswith("\n"), "bytes", len(base_text.encode()), "rca_entries", len(json.loads(base_text)["_rca"]))
for nl in (False, True):
    res = {drv: cell(drv, nl) for drv in (True, False)}
    for drv, (o, _) in res.items():
        print("newline=%s driver=%s" % (nl, drv), o)
    print("newline=%s conflicted_bytes_equal_modulo_marker_labels=%s" % (nl, res[True][1] == res[False][1]))
for sides in ((True, False), (False, True)):
    for drv in (True, False):
        print("mixed base_nl=False sides_nl=%s driver=%s" % (sides, drv), cell(drv, False, sides)[0])
