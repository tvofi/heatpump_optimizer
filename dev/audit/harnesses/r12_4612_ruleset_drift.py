#!/usr/bin/env python3
"""#4612 companion: offline ruleset drift probe for counts.mjs across all repository rulesets.

Serves a saved directory of `ruleset_<id>.json` objects through a fake `gh` on PATH
answering `/rules/branches/main`, `/rulesets` (list), and `/rulesets/<id>`, then runs
the tree's own `liveRequiredContexts()` and `requiredContextsDrift()` from
`tools/policy/counts.mjs` against `tools/policy/fixtures/required-contexts.json`.

Metrics:
  RESULT baseline_drift=<n>
  RESULT baseline_drift_hidden=<n>   every ruleset served without `bypass_actors` (a non-admin token)
  RESULT baseline_drift_admin=<n>    every ruleset lacking it served with its recorded one, else a synthetic one; owed equal to
                                     the hidden view's while the record declares those fields unrecorded
  RESULT detected_22628467_change=<0|1>
  RESULT detected_23937752_change=<0|1>
  RESULT detected_28726563_change=<0|1>
  RESULT detected_28726572_change=<0|1>
  RESULT detected_unrecorded_added=<0|1>
  RESULT detected_recorded_deleted=<0|1>
  RESULT null_detected_23698884_change=<0|1>
  RESULT uncontrolled_rulesets=<n>

Command:
  python3 -I dev/audit/harnesses/r12_4612_ruleset_drift.py --rulesets-dir <dir> [--tree <checkout>]
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)

GH_STUB = """#!/usr/bin/env python3
import glob, json, os, sys
d = os.environ["FAKE_RS"]
path = sys.argv[2].split("?", 1)[0]
rs = {int(os.path.basename(p)[8:-5]): json.load(open(p)) for p in glob.glob(d + "/ruleset_*.json")}
if path.endswith("/rules/branches/main"):
    out = []
    for i, r in rs.items():
        if r.get("target") != "branch":
            continue
        inc = ((r.get("conditions") or {}).get("ref_name") or {}).get("include") or []
        if "~DEFAULT_BRANCH" not in inc:
            continue
        for rule in r.get("rules") or []:
            out.append({**rule, "ruleset_source_type": "Repository", "ruleset_source": r.get("source", ""), "ruleset_id": i})
    print(json.dumps(out))
    sys.exit(0)
if path.endswith("/rulesets"):
    print(json.dumps([{"id": i, "name": r.get("name", ""), "target": r.get("target"), "enforcement": r.get("enforcement")} for i, r in sorted(rs.items())]))
    sys.exit(0)
i = int(path.rsplit("/", 1)[1])
print(json.dumps(rs[i]))
"""

DRIVE_MJS = """import fs from 'node:fs'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
const tree = process.argv[2]
const { liveRequiredContexts, liveRequiredContextsWhy, requiredContextsDrift } = await import(pathToFileURL(path.join(tree, 'tools/policy/counts.mjs')).href)
const fx = JSON.parse(fs.readFileSync(path.join(tree, 'tools/policy/fixtures/required-contexts.json'), 'utf8'))
const live = liveRequiredContexts()
const d = live ? requiredContextsDrift('tools/policy/fixtures/required-contexts.json', fx, live) : null
console.log(JSON.stringify({ read: !!live, why: liveRequiredContextsWhy(), drift: d ? d.length : -1, objects: live ? Object.keys(live.objects || {}) : [] }))
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rulesets-dir", type=Path, required=True)
    ap.add_argument("--tree", type=Path, default=ROOT)
    args = ap.parse_args()
    rs_src = args.rulesets_dir.resolve()
    tree = args.tree.resolve()
    src_files = sorted(glob.glob(str(rs_src / "ruleset_*.json")))
    if not src_files:
        print(f"no ruleset_*.json in {rs_src}", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        bin_dir = tmp / "bin"
        bin_dir.mkdir()
        gh_path = bin_dir / "gh"
        gh_path.write_text(GH_STUB, encoding="utf-8")
        gh_path.chmod(0o755)
        drive = tmp / "drive.mjs"
        drive.write_text(DRIVE_MJS, encoding="utf-8")

        def run_arm(label: str, mutate=None) -> dict:
            rs_dir = tmp / f"rs_{label}"
            rs_dir.mkdir(exist_ok=True)
            for p in src_files:
                shutil.copy2(p, rs_dir / Path(p).name)
            if mutate is not None:
                mutate(rs_dir)
            env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "FAKE_RS": str(rs_dir)}
            p = subprocess.run(["node", str(drive), str(tree)], env=env, capture_output=True, text=True)
            if p.returncode != 0:
                raise RuntimeError(f"arm {label} failed: {p.stderr}")
            data = json.loads(p.stdout.strip().splitlines()[-1])
            print(f"# {label} {json.dumps(data)}")
            return data

        def edit(rs_dir: Path, rid: int, fn) -> None:
            p = rs_dir / f"ruleset_{rid}.json"
            d = json.loads(p.read_text(encoding="utf-8"))
            fn(d)
            p.write_text(json.dumps(d), encoding="utf-8")

        base = run_arm("baseline")
        b = base["drift"]
        recorded = json.loads((tree / "tools/policy/fixtures/required-contexts.json").read_text(encoding="utf-8")).get("ruleset_objects") or {}

        def view(admin: bool):
            def mutate(d: Path) -> None:
                for p in d.glob("ruleset_*.json"):
                    o = json.loads(p.read_text(encoding="utf-8"))
                    if not admin:
                        o.pop("bypass_actors", None)
                    elif "bypass_actors" not in o:
                        rec = recorded.get(str(o["id"]), {})
                        o["bypass_actors"] = rec.get("bypass_actors", [{"actor_id": 1, "actor_type": "Integration", "bypass_mode": "always"}])
                    p.write_text(json.dumps(o), encoding="utf-8")
            return mutate

        hidden = run_arm("view_hidden", view(False))["drift"]
        admin = run_arm("view_admin", view(True))["drift"]
        a_226 = run_arm("drop_nff_22628467", lambda d: edit(d, 22628467, lambda o: o.__setitem__("rules", [r for r in o["rules"] if r["type"] != "non_fast_forward"])))
        a_239 = run_arm("disable_23937752", lambda d: edit(d, 23937752, lambda o: o.__setitem__("enforcement", "disabled")))
        a_287a = run_arm("disable_28726563", lambda d: edit(d, 28726563, lambda o: o.__setitem__("enforcement", "disabled")))
        a_287b = run_arm("drop_del_28726572", lambda d: edit(d, 28726572, lambda o: o.__setitem__("rules", [r for r in o["rules"] if r["type"] != "deletion"])))
        a_add = run_arm("add_99999999", lambda d: (d / "ruleset_99999999.json").write_text(json.dumps({"id": 99999999, "name": "extra", "target": "tag", "enforcement": "active", "rules": [{"type": "deletion"}]}), encoding="utf-8"))
        a_del = run_arm("delete_23937752", lambda d: (d / "ruleset_23937752.json").unlink())
        a_null = run_arm("flip_23698884", lambda d: edit(d, 23698884, lambda o: [r["parameters"].__setitem__("dismiss_stale_reviews_on_push", True) for r in o["rules"] if r["type"] == "pull_request"]))

        det = {
            "22628467_change": int(a_226["drift"] > b),
            "23937752_change": int(a_239["drift"] > b),
            "28726563_change": int(a_287a["drift"] > b),
            "28726572_change": int(a_287b["drift"] > b),
            "unrecorded_added": int(a_add["drift"] > b),
            "recorded_deleted": int(a_del["drift"] > b),
        }
        print(f"RESULT baseline_drift={b}")
        print(f"RESULT baseline_drift_hidden={hidden}")
        print(f"RESULT baseline_drift_admin={admin}")
        for k, v in det.items():
            print(f"RESULT detected_{k}={v}")
        print(f"RESULT null_detected_23698884_change={int(a_null['drift'] > b)}")
        uncontrolled = sum(1 - det[k] for k in ("22628467_change", "23937752_change", "28726563_change", "28726572_change"))
        print(f"RESULT uncontrolled_rulesets={uncontrolled}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
