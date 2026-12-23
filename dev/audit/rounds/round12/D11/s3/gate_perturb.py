#!/usr/bin/env python3
"""Does a gate script go red when the behaviour it checks is broken?

metric: gate scripts that exit 0 unmodified and still exit 0 under a one-line edit of the behaviour they assert; a script this machine cannot
        run green (golden.py, entities.py in the box) is live when the edit adds a FAIL line or moves its count
count key: the gate script's path; live when the edited run exits non-zero and the unmodified run exits zero
run:    python3 dev/audit/rounds/round12/D11/s3/gate_perturb.py --clone <throwaway clone> [--only <script>...] [--jobs 3] --out <json>
expect: per-script exit codes, exact   baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64, 4 cpu
"""
import sys as _sys; from pathlib import Path as _P; _sys.path.insert(0, str(_P(__file__).resolve().parent)); from footer import footer
import argparse, concurrent.futures as cf, json, os, shutil, subprocess, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
C = "custom_components/heatpump_optimizer/"
# script: (command, file, old line text (once in the file, or `N@text` for its Nth), new text)
def j(s, *e): return (f"python3 tests/{s}.py", *e)
CARD = 'export HPO_PLANDATA=/tmp/plandata.json; python3 tests/plan_view.py >/tmp/pv.log 2>&1; '
T = json.loads((HERE / "gate_edits.json").read_text())
def run(clone, f, text, cmd, lim):
    d = tempfile.mkdtemp(prefix="gp-")
    try:
        if f: p = Path(d, f); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text); shutil.copymode(Path(clone, f), p)
        t = time.time()
        r = subprocess.run(["bash", str(HERE / "box.sh"), d if f else "-", str(lim), "bash", "-c", cmd], capture_output=True, text=True, errors="replace", env={**os.environ, "CLONE": str(clone)})
        o = r.stdout + "\n" + r.stderr
        bad = [l[:220] for l in o.split("\n") if l.lstrip().startswith(("FAIL", "✗", "not ok", "Traceback")) or "Error:" in l][:400]
        return dict(rc=r.returncode, s=round(time.time() - t, 1), bad=bad, tail=o[-300:])
    finally: shutil.rmtree(d, ignore_errors=True)
def main():
    a = argparse.ArgumentParser(); a.add_argument("--clone", required=True); a.add_argument("--only", nargs="*"); a.add_argument("--jobs", type=int, default=3); a.add_argument("--limit", type=int, default=1500); a.add_argument("--out", required=True); a = a.parse_args()
    out = json.loads(Path(a.out).read_text()) if Path(a.out).exists() else {}
    def one(s):
        cmd = T[s]["cmd"].replace("@PLAN", CARD); r = out.get(s, {})
        if "base" not in r: r["base"] = run(a.clone, None, None, cmd, a.limit)
        for e in T[s]["edits"]:
            k = f"{e['file']}|{e['old']}|{e['new']}"
            if k in r: continue
            if e.get("sh"): r[k] = run(a.clone, None, None, e["sh"] + cmd, a.limit); continue
            src = Path(a.clone, e["file"]).read_text(); n = e.get("nth", 0)
            parts = src.split(e["old"]); assert len(parts) > 1 + n and (n or "nth" in e or len(parts) == 2), (s, "old text count", len(parts) - 1)
            r[k] = run(a.clone, e["file"], e["old"].join(parts[:n + 1]) + e["new"] + e["old"].join(parts[n + 1:]), cmd, a.limit)
        print(s, r["base"]["rc"], r["base"]["s"], [v["rc"] for k, v in r.items() if k != "base"], flush=True); return s, r
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for f in cf.as_completed([ex.submit(one, s) for s in (a.only or T)]):
            s, r = f.result(); out[s] = r; Path(a.out).write_text(json.dumps(out, indent=1))
    ok = [s for s in out if out[s]["base"]["rc"] == 0]
    dead = [s for s in ok if all(v["rc"] == 0 for k, v in out[s].items() if k != "base")]
    print(f"RESULT gate_scripts_green_unmodified={len(ok)} count\nRESULT gate_scripts_blind={len(dead)} count {' '.join(dead)}"); footer()
main()
