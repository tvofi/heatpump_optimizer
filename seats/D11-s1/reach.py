#!/usr/bin/env python3
"""Metric: refusal sites (refusals.py's definition) of the slow self-testing instruments that the
instrument's own green `--self-test` never enters: a refusal never entered has no positive control.

One instrumented run per tool: every site writes its number to a log when its condition holds.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/reach.py [--jobs 3] [--min-secs 3]
Hooks: each instrument named on its output line. Perturbation: a self-test case that trips an unentered
refusal -> that tool's `unreached` falls by one (down). Null control: the instrumented self-test must stay
rc 0; a tool whose run turns red (it checks its own text) is printed UNMEASURED and counted apart.
Expected: see REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, json, queue, re, subprocess, sys, threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C, refusals as R


def instrument(src, rel, log):
    """The source with every site logging its index, and [(line, text)] per index."""
    if rel.endswith(".py"):
        sp = R.py_sites(src, spans=True); b = src.encode(); names = [(ln, t) for _, _, ln, t in sp]
        for i, (s, e, ln, t) in sorted(enumerate(sp), key=lambda x: -x[1][0]):
            b = b[:s] + b"((" + b[s:e] + f") and [open({log!r}, 'a').write('{i}\\n')])".encode() + b[e:]
        return b.decode(), names
    names = [(s[0], s[2]) for s in R.sh_sites(src)]; lines = src.splitlines(keepends=True); i = len(names)
    seen = {}
    for idx, (ln, _) in enumerate(names):
        seen.setdefault(ln, []).append(idx)
    for ln, ids in seen.items():
        l = lines[ln - 1]; ms = list(re.finditer(r"(?<![\w-])(exit|return)\s+[1-9]\d*(?![\w])", l))
        for idx, m in reversed(list(zip(ids, ms))):
            l = l[:m.start()] + "{ echo %d >>%s; %s; }" % (idx, log, m.group(0)) + l[m.end():]
        lines[ln - 1] = l
    return "".join(lines), names


def main():
    a = argparse.ArgumentParser(); a.add_argument("--jobs", type=int, default=3); a.add_argument("--min-secs", type=float, default=3)
    a.add_argument("--only", default=""); a = a.parse_args()
    base = {json.loads(l)["tool"]: json.loads(l) for l in (C.HERE / "controls.jsonl").open()}
    res = C.HERE / "reach.jsonl"; done = {json.loads(l)["tool"] for l in res.open()} if res.exists() else set()
    q = queue.Queue(); lock = threading.Lock()
    for t in sorted(base, key=lambda t: base[t]["secs"]):
        if base[t]["rc"] == 0 and base[t]["secs"] > a.min_secs and t not in done and a.only in t and "tools/audit/round" not in t and R.sites(C.ROOT, t):
            q.put(t)

    def worker(n):
        d = C.clone(f"r{n}")
        while True:
            try: t = q.get_nowait()
            except queue.Empty: return
            log = str(C.WORK / f"hit_{t.replace('/', '_')}"); Path(log).unlink(missing_ok=True)
            p = d / t; old = p.read_bytes(); new, names = instrument(old.decode(), t, log)
            p.write_text(new)
            try: rc, s, out = C.run(d, C.command(t))
            finally:
                p.write_bytes(old); subprocess.run("git checkout -q . && git clean -fdq", shell=True, cwd=d)
            hit = {int(x) for x in Path(log).read_text().split()} if Path(log).exists() else set()
            miss = [names[i] for i in range(len(names)) if i not in hit]
            with lock:
                with res.open("a") as f:
                    f.write(json.dumps(dict(tool=t, rc=rc, sites=len(names), reached=len(hit), unreached=miss)) + "\n")
                print("ok" if rc == 0 else f"UNMEASURED rc={rc}", t, f"sites={len(names)} unreached={len(miss)}", round(s), out[-160:].replace("\n", " / ") if rc else "", flush=True)
    th = [threading.Thread(target=worker, args=(n,)) for n in range(a.jobs)]
    [x.start() for x in th]; [x.join() for x in th]
    rows = [json.loads(l) for l in res.open()]; ok = [r for r in rows if r["rc"] == 0]
    print(f"RESULT reach_tools={len(ok)} count\nRESULT reach_sites={sum(r['sites'] for r in ok)} count\nRESULT unreached={sum(len(r['unreached']) for r in ok)} count\nRESULT unmeasured_tools={len(rows) - len(ok)} count")
    print("RESULT thread_factor=1.0\nRESULT load1=%.2f\nRESULT swapins=0" % os.getloadavg()[0])


if __name__ == "__main__":
    main()
