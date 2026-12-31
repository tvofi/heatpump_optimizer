#!/usr/bin/env python3
"""Ask tests/case_select.py whether section "two" of each small case needs section "one".

    cs_cases.py --repo CHECKOUT --cases DIR [--out FILE] [name ...]

CHECKOUT/tests/{case_select,closure}.py are imported, never edited. Each case is copied
into a throwaway git repository as tests/{t,prod,reg,plug,res}.py. In the importing
process only, these are patched: case_select.ROOT, case_select.TABLE and closure.ROOT
(to the throwaway repository). case_select.static_needs and dynamic_needs are wrapped to
copy their results. record() is the real one, run with BAD=0. Then, with BAD=1, the script
is run whole and as the recorded needs-closure of "two" (case_select.run with a plan).
"""
import argparse, contextlib, io, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True


def load(repo, work):
    sys.path.insert(0, str(Path(repo) / "tests"))
    import case_select as cs
    import closure
    cs.ROOT = closure.ROOT = work
    cs.TABLE = work / "tests" / "case_closures.json"
    return cs


def record(repo, work):
    cs = load(repo, work)
    got = {}
    for name in ("static_needs", "dynamic_needs"):
        def wrap(*a, _f=getattr(cs, name), _n=name):
            r = _f(*a)
            got[_n] = {k: set(v) for k, v in r.items()}
            if _n == "dynamic_needs":
                got["units"] = a[1]
            return r
        setattr(cs, name, wrap)
    log = io.StringIO()
    with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        rc = cs.record(str(work / "tests" / "t.py"), cs.TABLE)
    if rc:
        return {"rc": rc, "log": log.getvalue()}
    needs = cs.entry(cs.load(cs.TABLE), "tests/t.py")["spans"]
    u = got["units"]
    return {"rc": rc,
            "needs": {k: v["needs"] for k, v in needs.items()},
            "static": sorted(got["static_needs"]["two"]),
            "recorded": sorted(got["dynamic_needs"]["two"]),
            "one_moved": {k: sorted(u["one"][k]) for k in ("names", "mods", "state")},
            "two_files": sorted(u["two"]["files"])}


def replay(repo, work, plan):
    cs = load(repo, work)
    log = io.StringIO()
    with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        rc = cs.run(str(work / "tests" / "t.py"), set(plan) if plan is not None else None)
    res = sys.modules.get("res")
    return {"rc": rc, "failures": res.R.failures if res else None,
            "raised": "Traceback" in log.getvalue()}


def child(args, bad):
    env = dict(os.environ, BAD=bad, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0")
    p = subprocess.run([sys.executable, __file__, *args], env=env, capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(f"child {args} failed:\n{p.stdout}{p.stderr}")
    return json.loads(p.stdout.splitlines()[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--cases")
    ap.add_argument("--out")
    ap.add_argument("--child")
    ap.add_argument("--work")
    ap.add_argument("--plan")
    ap.add_argument("names", nargs="*")
    a = ap.parse_args()
    if a.child:
        work = Path(a.work)
        r = record(a.repo, work) if a.child == "record" else replay(a.repo, work, json.loads(a.plan))
        print(json.dumps(r))
        return
    repo = str(Path(a.repo).resolve())
    names = a.names or sorted(p.name for p in Path(a.cases).iterdir() if p.name.startswith("a") and p.is_dir())
    lines = [f"python {sys.version.split()[0]}",
             f"{'case':22} {'two needs one':14} {'rule':16} {'BAD=1 whole':12} {'BAD=1 needs+two':16}"]
    details = []
    for name in names:
        work = Path(os.path.realpath(tempfile.mkdtemp(prefix="cs-case-")))
        try:
            (work / "tests").mkdir()
            for f in ("t.py", "prod.py", "reg.py", "plug.py", "res.py"):
                shutil.copy(Path(a.cases) / name / f, work / "tests" / f)
            git = ["git", "-C", str(work), "-c", "user.name=x", "-c", "user.email=x@invalid",
                   "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
            for c in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "case"]):
                subprocess.run(git + c, check=True)
            base = ["--repo", repo, "--work", str(work)]
            r = child(base + ["--child", "record"], "0")
            if r["rc"]:
                lines.append(f"{name:22} record failed rc={r['rc']}")
                details.append(r["log"])
                continue
            want, todo = {"two"}, ["two"]
            while todo:
                for n in r["needs"][todo.pop()]:
                    if n not in want:
                        want.add(n)
                        todo.append(n)
            whole = child(base + ["--child", "replay", "--plan", "null"], "1")
            part = child(base + ["--child", "replay", "--plan", json.dumps(sorted(want))], "1")
            rule = "+".join(k for k in ("static", "recorded") if "one" in r[k]) or "-"
            show = lambda x: f"{x['failures']} fail" + (" RAISED" if x["raised"] else "")
            yes = "yes" if "one" in r["needs"]["two"] else "NO"
            lines.append(f"{name:22} {yes:14} {rule:16} {show(whole):12} {show(part):16}")
            details.append(f"{name}: needs(two)={r['needs']['two']} static={r['static']} recorded={r['recorded']}\n"
                           f"  one moved {r['one_moved']}\n  two files {r['two_files']}")
        finally:
            shutil.rmtree(work, ignore_errors=True)
    text = "\n".join(lines + [""] + details) + "\n"
    print(text, end="")
    if a.out:
        Path(a.out).write_text(text)


if __name__ == "__main__":
    main()
