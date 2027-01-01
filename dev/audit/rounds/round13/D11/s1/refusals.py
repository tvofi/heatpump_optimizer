#!/usr/bin/env python3
"""Metric: refusal sites of the tree's self-testing instruments whose neutering leaves the
instrument's own `--self-test` green (a refusal with no positive control), per instrument.

A site is, outside self-test code: in Python an `if` whose body directly raises, returns a non-zero
int, exits non-zero or appends to an error list; in shell an `exit N`/`return N`, N>0.
Neutering makes the `if` test false (the test is still evaluated) / the exit a `:`.

Command (export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/refusals.py [--jobs 4] [--only SUBSTR] [--list] [--max-secs S] | --perturb
Hooks: each instrument named on its output line, through its own `--self-test`.
Perturbation: add one self-test case driving a surviving site -> that site's rc moves 0 -> non-zero (count down).
Null control: the unmutated self-test is run in the same clone first; an instrument whose own run is red is not measured.
Expected: see REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
Resumable: a site already in refusals.jsonl is skipped.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, ast, json, queue, re, subprocess, sys, threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C

ST = re.compile(r"self_?_?test|selftest|^_?st_|^_?test_|fixture|mutant", re.I)
ERR = re.compile(r"err|bad|fail|problem|refus|red|finding|miss|violat|why|reason|out$", re.I)


def nonzero(n):
    return isinstance(n, ast.Constant) and ((isinstance(n.value, int) and not isinstance(n.value, bool) and n.value != 0) or isinstance(n.value, str))


def refuses(st):
    if isinstance(st, ast.Raise):
        return "raise"
    if isinstance(st, ast.Return) and isinstance(st.value, ast.Constant) and type(st.value.value) is int and st.value.value != 0:
        return "return"
    if isinstance(st, ast.Expr) and isinstance(st.value, ast.Call):
        f = st.value.func; name = ast.unparse(f)
        if name in ("sys.exit", "exit", "die", "refuse", "fail") and (not st.value.args or nonzero(st.value.args[0]) or name in ("die", "refuse", "fail")):
            return "exit"
        if isinstance(f, ast.Attribute) and f.attr == "append" and ERR.search(ast.unparse(f.value)):
            return "append"
    return None


def py_sites(src, spans=False):
    tree = ast.parse(src); lines = src.splitlines(keepends=True)
    off = [0]
    for l in lines:
        off.append(off[-1] + len(l.encode()))
    out = []

    def walk(n):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and ST.search(n.name):
            return
        if isinstance(n, ast.If) and not re.search(r"__name__|self.?test", ast.unparse(n.test)):
            k = [refuses(s) for s in n.body]; k = [x for x in k if x]
            if k:
                t = n.test
                out.append((off[t.lineno-1] + t.col_offset, off[t.end_lineno-1] + t.end_col_offset, n.lineno, k[0],
                            ast.unparse(t)[:120], " ".join(ast.unparse(n.body[0]).split())[:200]))
        for c in ast.iter_child_nodes(n):
            walk(c)
    walk(tree)
    b = src.encode()
    if spans:
        return [(s, e, ln, test) for s, e, ln, kind, test, body in out]
    return [(ln, kind, test, body, (b[:s] + b"((" + b[s:e] + b") and False)" + b[e:]).decode()) for s, e, ln, kind, test, body in out]


def sh_sites(src):
    lines = src.splitlines(keepends=True); out = []; skip = None; here = None
    for i, l in enumerate(lines):
        if here:
            if l.strip() == here:
                here = None
            continue
        m = re.search(r"<<-?\s*['\"]?(\w+)", l)
        if skip is None:
            if re.match(r"\s*(function\s+)?\w*self_?test\w*\s*\(\)", l) or re.match(r"\s*st\w*\s*\(\)\s*\{", l):
                skip = "fn" if not l.rstrip().endswith("}") else None
                if skip is None:
                    continue
            elif re.match(r"\s*(--)?self-test\)", l):
                skip = "arm" if ";;" not in l else None
                if skip is None:
                    continue
            elif re.match(r"\s*if .*self-test", l) and " fi" not in l:
                skip = "if"; ind = l[:len(l) - len(l.lstrip())]
        else:
            if (skip == "fn" and l.startswith("}")) or (skip == "arm" and l.strip().startswith(";;")) or (skip == "arm" and l.rstrip().endswith(";;")) or (skip == "if" and l.rstrip() == ind + "fi"):
                skip = None
            if m:
                here = m.group(1)
            continue
        if not l.lstrip().startswith("#"):
            for k in re.finditer(r"(?<![\w-])(exit|return)\s+[1-9]\d*(?![\w])", l):
                new = l[:k.start()] + ":" + l[k.end():]
                out.append((i + 1, k.group(1), l.strip()[:120], l.strip()[:200], "".join(lines[:i] + [new] + lines[i+1:])))
        if m:
            here = m.group(1)
    return out


OTHER = re.compile("this " + "host|host " + "path|HOST_" + "PATH|SEC" + "RET|priv" + "acy", re.I)   # another dimension's sites: not measured here


def sites(root, rel):
    return [s for s in all_sites(root, rel) if not OTHER.search(s[2] + s[3])]


def all_sites(root, rel):
    src = (root / rel).read_text()
    try:
        return py_sites(src) if rel.endswith(".py") else sh_sites(src) if rel.endswith(".sh") else []
    except SyntaxError:
        return []


def perturb():
    """The named perturbation, run: one self-test case added for tools/plan/size_durations.py's `not xs` refusal."""
    rel = "tools/plan/size_durations.py"; d = C.clone("pt"); src = (d / rel).read_text(); out = []
    case = "\n    try:\n        pctl([], 50); check('percentile of nothing is refused', False)\n    except ValueError:\n        check('percentile of nothing is refused', True)\n    except IndexError:\n        check('percentile of nothing is refused', False)\n"
    mark = "\n    # The REST read writes the GraphQL read's cache"
    assert src.count(mark) == 1
    for name, text in (("as is", src), ("with the case", src.replace(mark, case + mark))):
        cut = next(s[4] for s in py_sites(text) if s[2] == "not xs")
        for arm, t in (("whole", text), ("refusal neutered", cut)):
            (d / rel).write_text(t); out.append(C.run(d, C.command(rel))[0]); print(name, "|", arm, "| rc", out[-1])
    (d / rel).write_text(src)
    print(f"RESULT perturb_uncovered_before={int(out[1] == 0)} count\nRESULT perturb_uncovered_after={int(out[3] == 0)} count\nRESULT perturb_whole_green={int(out[0] == 0 and out[2] == 0)} count"); C.footer()


def main():
    if "--perturb" in sys.argv:
        return perturb()
    a = argparse.ArgumentParser(); a.add_argument("--jobs", type=int, default=4); a.add_argument("--only", default="")
    a.add_argument("--max-secs", type=float, default=1e9); a.add_argument("--from-reach", action="store_true"); a.add_argument("--list", action="store_true"); a = a.parse_args()
    base = {json.loads(l)["tool"]: json.loads(l) for l in (C.HERE / "controls.jsonl").open()} if (C.HERE / "controls.jsonl").exists() else {}
    todo = [t for t in C.tools(C.ROOT) if a.only in t and "tools/audit/round" not in t]
    if a.list:
        tot = cost = 0
        for t in todo:
            n = len(sites(C.ROOT, t)); s = base.get(t, {}).get("secs", 0); tot += n; cost += n * s
            print(n, s, round(n * s), base.get(t, {}).get("rc"), t)
        print("TOTAL sites", tot, "cpu-s", round(cost)); return
    res = C.HERE / "refusals.jsonl"
    done = {(json.loads(l)["tool"], json.loads(l)["line"], json.loads(l)["col"]) for l in res.open()} if res.exists() else set()
    todo = [t for t in todo if base.get(t, {}).get("rc") == 0 and base[t]["secs"] <= a.max_secs]
    only = None
    if a.from_reach:      # the tools whose logged run turned red: neuter, one at a time, what that run never entered
        bad = [r for r in map(json.loads, (C.HERE / "reach.jsonl").open()) if r["rc"] and r["tool"].endswith(".py") and "owner_only" not in r["tool"]]
        only = {(r["tool"], *u) for r in bad for u in r["unreached"]}; todo = [r["tool"] for r in bad]
    todo.sort(key=lambda t: base[t]["secs"])
    q = queue.Queue(); lock = threading.Lock()
    for t in todo:
        for i, s in enumerate(sites(C.ROOT, t)):
            if (t, s[0], i) not in done and (only is None or (t, s[0], s[2]) in only):
                q.put((t, i, s))

    def worker(n):
        d = C.clone(f"m{os.getpid() % 1000}_{n}")   # its own clones: a cleanup elsewhere must not restore a neutered file
        while True:
            try:
                t, i, (ln, kind, test, body, new) = q.get_nowait()
            except queue.Empty:
                return
            p = d / t; old = p.read_bytes()
            p.write_text(new)
            try:
                rc, s, out = C.run(d, C.command(t), limit=max(60, 6 * base[t]["secs"]))
            finally:
                p.write_bytes(old)
                subprocess.run("git checkout -q . && git clean -fdq", shell=True, cwd=d)
            with lock:
                with res.open("a") as f:
                    f.write(json.dumps(dict(tool=t, line=ln, col=i, kind=kind, test=test, body=body, rc=rc)) + "\n")
                print("SURVIVED" if rc == 0 else "killed", t, ln, kind, test[:80], flush=True)
    th = [threading.Thread(target=worker, args=(n,)) for n in range(a.jobs)]
    [x.start() for x in th]; [x.join() for x in th]
    rows = [json.loads(l) for l in res.open()]
    print("RESULT sites=%d count" % len(rows))
    print("RESULT surviving=%d count" % sum(r["rc"] == 0 for r in rows))
    C.footer()


if __name__ == "__main__":
    main()
