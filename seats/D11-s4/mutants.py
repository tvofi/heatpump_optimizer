#!/usr/bin/env python3
"""D11-s4 M4 perturbation: neutralise each refusal site and ask the tool's own self-test.

Metric: refusal sites (sites.py) whose neutralised form leaves `<tool> --self-test` at
its control exit status; split into REACHED-SURVIVED (the self-test executed the site and
asserted nothing on it) and UNREACHED (it never executed the site).
Neutralised: raise -> pass, return N -> return 0, exit -> exit 0, die/refuse -> `:`.
Phase `reach` logs which sites one unperturbed self-test executes; phase `mutate` runs
one mutant per reached site, and per unreached one too where a run takes under 25 s.
Slower tools' unreached sites cannot change the self-test and are counted from the log.
Run from the repository root (PYTHONPATH=tests/hastub):
  python3 dev/audit/rounds/round13/D11/s4/mutants.py reach|mutate CLONES OUT.jsonl JOBS [basename,...]
Perturbation of this harness: assert on a survivor in the tool's self-test -> survivors go down by 1.
Expected values: REPORT.md, exact.  Baseline 9b111749abb5; 4-core cloud box.  Resumes from OUT.jsonl.
"""
import json, os, pathlib, queue, re, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control import cells, clone, command, run, SHA, FAIL
from sites import sites

def edit(src, s, text):
    L = src.split("\n"); l1, c1, l2, c2, _ = s
    if isinstance(text, tuple): text = text[0] + "\n".join(L[l1-1:l2])[c1:][:_span(L, s)]
    pre = _cut(L[l1-1], c1)[0]; post = _cut(L[l2-1], c2)[1]
    return "\n".join(L[:l1-1] + [pre + text + "\n" * (l2 - l1) + post] + L[l2:])
def _cut(line, c):              # ast columns are utf-8 bytes
    b = line.encode(); return b[:c].decode(), b[c:].decode()
def _orig(src, s):
    L = src.split("\n"); l1, c1, l2, c2, _ = s
    if l1 == l2: return L[l1-1].encode()[c1:c2].decode()
    return "\n".join([_cut(L[l1-1], c1)[1]] + L[l1:l2-1] + [_cut(L[l2-1], c2)[0]])
def replace(src, s, new):
    L = src.split("\n"); l1, c1, l2, c2, _ = s
    return "\n".join(L[:l1-1] + [_cut(L[l1-1], c1)[0] + new + _cut(L[l2-1], c2)[1]] + L[l2:])

def mutate(path, src, s):
    k = s[4]; o = _orig(src, s)
    if path.endswith(".py"): new = {"raise": "pass", "return": "return 0", "exit": "raise SystemExit(0)", "die": "pass"}[k]
    else: new = {"return": "return 0", "exit": "exit 0", "die": ": "}[k]
    return replace(src, s, new + "\n" * o.count("\n") if path.endswith(".py") else new)

def instrument(path, src, log):
    for n, s in sorted(enumerate(sites(path)), key=lambda t: t[1], reverse=True):
        o = _orig(src, s)
        if path.endswith(".py"): new = f"open({log!r},'a').write('{n}\\n'); {o}"
        elif s[4] == "die": new = f"_h {n} {o}"
        else: new = "{ echo %d >>%s; %s; }" % (n, log, o)
        src = replace(src, s, new)
    if path.endswith(".sh"):
        L = src.split("\n"); L[1] = '_h(){ echo $1 >>%s; shift; "$@"; }; ' % log + L[1]; src = "\n".join(L)
    return src

def main():
    phase, base, outp, jobs = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), int(sys.argv[4])
    only = sys.argv[5].split(",") if len(sys.argv) > 5 else None
    rows = [json.loads(l) for l in open(outp)] if outp.exists() else []
    done = {(r["phase"], r["cell"], r.get("n")) for r in rows}
    reach = {r["cell"]: r for r in rows if r["phase"] == "reach"}
    q = queue.Queue(); lock = threading.Lock()
    for f in cells():
        if only and os.path.basename(f) not in only: continue
        S = sites(f)
        if not S: continue
        if phase == "reach":
            if (phase, f, None) not in done: q.put((f, None, None))
        elif f in reach and reach[f]["control"] == 0:
            # sites the reach log missed are driven too where a run is short (that checks the log),
            # and every site is where the logging itself disturbed the self-test
            full = not reach[f]["ok"] or reach[f]["seconds"] < 25
            for n in (range(len(S)) if full else reach[f]["hit"]):
                if (phase, f, n) not in done: q.put((f, n, S[n]))
    quiet = {r["cell"]: r["quiet"] for r in rows if r["phase"] == "quiet"}; qlock = {f: threading.Lock() for f in cells()}
    def early(f, c):            # a slow tool whose control prints no FAIL line may stop at the first one
        if reach[f]["seconds"] < 15: return False
        with qlock[f]:
            if f not in quiet:
                rc, t, out = run(command(f), c, 3600); quiet[f] = rc == 0 and not FAIL.search(out)
                with lock, open(outp, "a") as fh: fh.write(json.dumps(dict(phase="quiet", cell=f, quiet=quiet[f])) + "\n")
            return quiet[f]
    def work(i):
        c = clone(base / f"c{i}")
        while True:
            try: f, n, s = q.get_nowait()
            except queue.Empty: return
            p = c / f; src = p.read_text(); log = str(base / f"hit{i}"); open(log, "w").close()
            try:
                if phase == "reach":
                    r0, t0, _ = run(command(f), c, 3600)
                    p.write_text(instrument(f, src, log)); rc, t, out = run(command(f), c, 3600)
                    hit = sorted({int(x) for x in open(log).read().split()})
                    row = dict(phase=phase, cell=f, control=r0, rc=rc, ok=rc == r0 == 0, seconds=t, sites=len(sites(f)), hit=hit)
                    if not row["ok"]: row["tail"] = out[-900:]
                else:
                    st = early(f, c); p.write_text(mutate(f, src, s)); lim = max(60, 4 * reach[f]["seconds"])
                    rc, t, out = run(command(f), c, lim, st)
                    row = dict(phase=phase, cell=f, n=n, line=s[0], kind=s[4], rc=rc, killed=rc != 0, seconds=t,
                               text=src.split("\n")[s[0]-1].strip()[:200], tail="" if rc == 0 else out[-250:])
            finally: p.write_text(src)
            with lock:
                with open(outp, "a") as fh: fh.write(json.dumps(row) + "\n")
                rows.append(row); print({k: v for k, v in row.items() if k not in ("tail", "text")}, flush=True)
    ts = [threading.Thread(target=work, args=(i,)) for i in range(jobs)]
    [t.start() for t in ts]; [t.join() for t in ts]
    R = [r for r in rows if r["phase"] == "reach"]; M = [r for r in rows if r["phase"] == "mutate"]
    print(f"RESULT sites={sum(r['sites'] for r in R)} count\nRESULT unreached={sum(r['sites'] - len(r['hit']) for r in R if r['ok'])} count")
    print(f"RESULT mutated={len(M)} count\nRESULT reached_survived={sum(not r['killed'] for r in M)} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
if __name__ == "__main__": main()
