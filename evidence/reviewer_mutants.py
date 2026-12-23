"""Reviewer's own targeted mutants of tests/structure.py's PR-local row code.

Each mutant is written to a private copy of tests/ and judged by local_row_self_check().
"""
import concurrent.futures as cf, pathlib, shutil, subprocess, sys, tempfile

SRC = pathlib.Path("/root/wt/tests")
TXT = (SRC / "structure.py").read_text()
M = [
 ("null (unmutated)", None, None),
 ("verdict > to >=", "    if own_delta > allowed:", "    if own_delta >= allowed:"),
 ("verdict > to <", "    if own_delta > allowed:", "    if own_delta < allowed:"),
 ("own_delta sign", "own_delta = head_val - base_val", "own_delta = base_val - head_val"),
 ("allowed sign", "allowed = budget - rec_val", "allowed = rec_val - budget"),
 ("allowed ignores budget", "allowed = budget - rec_val", "allowed = 0"),
 ("own_delta vs recorded", "own_delta = head_val - base_val", "own_delta = head_val - rec_val"),
 ("local_keys empty", "local_keys = {k for k in budget_keys if k not in base_keys}", "local_keys = set()"),
 ("local_keys all", "local_keys = {k for k in budget_keys if k not in base_keys}", "local_keys = set(budget_keys)"),
 ("abs keys unfiltered", "abs_budget_keys = {k: v for k, v in budget_keys.items() if k not in local_keys}", "abs_budget_keys = dict(budget_keys)"),
 ("breached drops local", "breached=bool(local_failures or regression_rows(abs_budget_keys, metrics))", "breached=bool(regression_rows(abs_budget_keys, metrics))"),
 ("breached drops regression", "breached=bool(local_failures or regression_rows(abs_budget_keys, metrics))", "breached=bool(local_failures)"),
 ("base_err ignored", "    if base_err is not None:\n        print(f\"FAIL {BUDGET_FILE.name}", "    if False:\n        print(f\"FAIL {BUDGET_FILE.name}"),
 ("no dedupe", "        if resolved not in measured_revs:", "        if True:"),
 ("base key missing unguarded", "if base_m is None or key not in base_m:", "if base_m is None:"),
 ("rec key missing unguarded", "elif rec_m is None or key not in rec_m:", "elif rec_m is None:"),
 ("rec uses base", '_rev_metrics(budgets.get("recorded_at", ""))', "_rev_metrics(base_sha)"),
 ("outside root guard", "    except ValueError:\n        return None, None, None\n    upstream", "    except ValueError:\n        rel = 'x'\n    upstream"),
 ("absent table fallback", "    if not ls.stdout.strip():\n        return base_sha, None, None", "    if False:\n        return base_sha, None, None"),
 ("absent table -> all local", "    if not ls.stdout.strip():\n        return base_sha, None, None", "    if not ls.stdout.strip():\n        return base_sha, {}, None"),
 ("ls-tree rc", "    if ls.returncode != 0:", "    if False:"),
 ("show rc", "    if shown.returncode != 0:", "    if False:"),
 ("isinstance dict", "    if not isinstance(table, dict):\n        return base_sha, None, f\"{rel} at", "    if False:\n        return base_sha, None, f\"{rel} at"),
 ("merge-base rc", "    if mb.returncode != 0 or not base_sha:", "    if False:"),
 ("ref order", '    upstream: str | None = None\n    for ref in ("origin/main", "main"):', '    upstream: str | None = None\n    for ref in ("main", "origin/main"):'),
 ("ref only origin", '    upstream: str | None = None\n    for ref in ("origin/main", "main"):', '    upstream: str | None = None\n    for ref in ("origin/main",):'),
 ("dash guard", ' or rev.startswith("-"):', ":"),
 ("archive rc", "    if archive.returncode != 0 or not archive.stdout:", "    if not archive.stdout:"),
 ("archive empty", "    if archive.returncode != 0 or not archive.stdout:", "    if archive.returncode != 0:"),
 ("pkg dir", "            if not pkg.is_dir():", "            if False:"),
 ("no restore", "        REPO_ROOT, PACKAGE_DIR, SEAM_MAP_FILE = saved\n", "        pass\n"),
 ("no cache_clear", "        _flow_static.cache_clear()\n        REPO_ROOT", "        REPO_ROOT"),
 ("PACKAGE_DIR not switched", "            PACKAGE_DIR = pkg\n", ""),
 ("SEAM_MAP not switched", '            SEAM_MAP_FILE = tmp_path / "tests" / "seam_map.json"\n', ""),
 ("REPO_ROOT not switched", "            REPO_ROOT = tmp_path\n", ""),
 ("local breach not counted", "                if not ok:\n                    failures += 1\n", "                if not ok:\n"),
]

def run(m):
    name, old, new = m
    t = TXT
    if old is not None:
        if t.count(old) != 1:
            return name, f"BAD-ANCHOR count={t.count(old)}", ""
        t = t.replace(old, new)
    with tempfile.TemporaryDirectory() as td:
        d = pathlib.Path(td) / "tests"
        d.mkdir()
        for f in SRC.glob("*.py"):
            (d / f.name).symlink_to(f)
        (d / "structure.py").unlink()
        (d / "structure.py").write_text(t)
        code = ("import sys;sys.path.insert(0,%r);import structure as s;"
                "c=s.local_row_self_check();b=[m for m,o in c if not o];"
                "print(len(c),'checks',len(b),'failed;',' | '.join(b)[:220]);sys.exit(bool(b))" % str(d))
        p = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, timeout=200)
        tail = (p.stdout.strip() or p.stderr.strip().splitlines()[-1])
        return name, ("SURVIVED" if p.returncode == 0 else "killed"), tail

with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(run, M):
        print("%-28s %-9s %s" % r, flush=True)
