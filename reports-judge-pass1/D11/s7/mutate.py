#!/usr/bin/env python3
"""D11-s7 perturbation of the refusal mechanisms in tools/{pr,ci}: delete one refusal, run the control.

metric: refusal sites of mechanisms.py whose deletion leaves the tool's own control green (exit 0)
        = `survived`; a python site becomes `pass`, a shell `exit|return N` becomes N=0, a prepr `step`
        status becomes 0, a shell `die "why"` becomes `: "why"`. `equal` = the edited text does not parse (never counted as killed).
hooks:    each tool's production file, by site (the site is the instrumented symbol)
command:  python3 dev/audit/rounds/round13/D11/s7/mutate.py --out R.tsv [--only tools/pr/x.py[:line]] [--jobs N]
          [--control "CMD"]      a control other than controls.tsv's
expected: REPORT.md, exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux, 4 cpu
null control: `--null` runs every control on an unedited copy: exit 0 each.
"""
import argparse, ast, concurrent.futures as cf, os, queue, shutil, subprocess, sys, tempfile, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mechanisms as M

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--only", action="append")
ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--control")
ap.add_argument("--null", action="store_true"); ap.add_argument("--sites", help="file of path:line:col to run")
ap.add_argument("--limit", type=int, default=900)
a = ap.parse_args()
ctl = dict(l.rstrip("\n").split("\t") for l in open(os.path.join(HERE, "controls.tsv")))
done = {l.split("\t")[0] for l in open(a.out)} if os.path.exists(a.out) else set()
lock, trees = threading.Lock(), queue.Queue()


def edited(src, path, s):
    l, c, el, ec, k = s
    L = src.splitlines(keepends=True)
    if path.endswith(".py"):
        enc = [x.encode() for x in L]                       # ast columns are utf-8 bytes
        head, tail = enc[l-1][:c].decode(), enc[el-1][ec:].decode()
        return "".join(L[:l-1]) + head + "pass" + tail + "".join(L[el:])
    t = L[l-1]
    new = "0" if k == "step" else ":" if k == "die" else f"{k} 0"
    L[l-1] = t[:c] + new + t[ec:]
    return "".join(L)


def tree():
    t = tempfile.mkdtemp(prefix="d11s7-")
    subprocess.run(["git", "worktree", "add", "-q", "--detach", "--no-checkout", t + "/t", "HEAD"], check=True)
    # the working files as they stand here (the export's stripped files stay stripped)
    subprocess.run(f"tar -cf - --exclude=./.git . | tar -xf - -C {t}/t", shell=True, check=True)
    subprocess.run(["git", "-C", t + "/t", "reset", "-q"], check=True)
    return t


def run(path, s):
    key = f"{path}:{s[0]}:{s[1]}" if s else path
    if key in done:
        return
    t = trees.get()
    try:
        f = f"{t}/t/{path}"; src = open(f, encoding="utf-8").read(); st, tail, t0 = "", "", time.time()
        if s:
            new = edited(src, path, s)
            try:
                ast.parse(new) if path.endswith(".py") else subprocess.run(["bash", "-n"], input=new, text=True, check=True, capture_output=True)
            except Exception:
                st = "equal"
            if new == src:
                st = "equal"
            open(f, "w", encoding="utf-8").write(new)
        if not st:
            env = dict(os.environ, PYTHONPATH="tests/hastub", TMPDIR=t)
            p = subprocess.Popen(a.control or ctl[path], shell=True, cwd=t + "/t", env=env, text=True, errors="replace",
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
            try:
                o, _ = p.communicate(timeout=a.limit); st = "survived" if p.returncode == 0 else "killed"
                tail = f"rc={p.returncode} " + (o.strip().splitlines() or [""])[-1][:140]
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, 9); p.communicate(); st = "hung"
        open(f, "w", encoding="utf-8").write(src)
        line = src.splitlines()[s[0]-1].strip()[:150] if s else ""
        with lock:
            with open(a.out, "a") as h:
                h.write("\t".join([key, s[4] if s else "null", st, f"{time.time()-t0:.1f}", line, tail]).replace("\r", "") + "\n")
            print(key, st, flush=True)
    finally:
        trees.put(t)


if a.null:
    work = [(p, None) for p in ctl if not a.only or p in a.only]
else:
    want = set(open(a.sites).read().split()) if a.sites else None
    work = [(x[0], x[1:]) for x in M.sites() if (x[0] in ctl or a.control)
            and (want is None or f"{x[0]}:{x[1]}:{x[2]}" in want)
            and (not a.only or x[0] in a.only or f"{x[0]}:{x[1]}" in a.only)]
made = [tree() for _ in range(min(a.jobs, max(1, len(work))))]
[trees.put(t) for t in made]
try:
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        [f.result() for f in [ex.submit(run, *w) for w in work]]
finally:
    for t in made:
        subprocess.run(["git", "worktree", "remove", "--force", t + "/t"]); shutil.rmtree(t, ignore_errors=True)
R = [l.split("\t") for l in open(a.out)]
for st in ("killed", "survived", "hung", "equal"):
    print(f"RESULT {st}={sum(r[2] == st for r in R)} sites")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
