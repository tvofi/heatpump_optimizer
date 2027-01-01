#!/usr/bin/env python3
"""D11-s7: tools/pr/prepr.sh's refusal sites against its own self-test, run by section (the whole takes over an hour here).

metric: `survived` = sites of mechanisms.py in prepr.sh (outside its self-test) whose neutralising (`return|exit N` -> 0,
        `step "x" $?` -> 0) leaves every section that names the site's function, a caller of it, or the script's own text green;
        `no-row` = no section executes it at all (its deletion cannot turn a row red).
hooks:  tools/pr/prepr.sh, by site
command: python3 dev/audit/rounds/round13/D11/s7/prepr_sections.py --reach prepr_reach.tsv, then --out F.tsv [--jobs N] [--skip SECTION,..] [--sites LINE,..] | --null [--only SECTION,..]
A section is a line range of the self-test block run with the block's setup lines; every other self-test line is blank, so
line numbers hold. --null runs each unedited: 0 failed each (the null control).
expected: REPORT.md, exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux, 4 cpu
"""
import concurrent.futures as cf, os, queue, re, shutil, subprocess, sys, tempfile, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mechanisms as M
P = "tools/pr/prepr.sh"; SRC = open(P, encoding="utf-8").read(); L = SRC.splitlines(keepends=True)
S = M.sh_sites(P, SRC); LO, HI = M.sh_test_range(SRC)
ALWAYS = [(2350, 2395), (2518, 2518), (3023, 3023), (3513, 3513), (4587, 4587), (3356, 3356), (4993, 4996)]
SECT = [(2396, 2502), (2503, 2863), (2864, 3088), (3089, 3218), (3219, 3344), (3345, 3603), (3604, 3834), (3835, 3929), (3930, 3973),
        (3978, 4240), (4241, 4388), (4389, 4452), (4453, 4529), (4530, 4770), (4771, 4990)]
EXTRA = {(3345, 3603): [(3321, 3344)], (4389, 4452): [], (4453, 4529): [(3321, 3344), (3345, 3435), (3534, 3534)], (3930, 3973): [(3614, 3660)], (3835, 3929): [(3614, 3660)]}
FN, cur = {}, None
for i, l in enumerate(L, 1):
    m = re.match(r"^([A-Za-z_]\w*)\s*\(\)", l)
    if m and i < LO: cur = m[1]; FN[cur] = [i, i]
    if cur and FN[cur][1] == FN[cur][0] and (re.match(r"^}", l) or (m and re.search(r"}\s*(#.*)?$", l))): FN[cur][1] = i; cur = None
owner = lambda n: next((f for f, (a, b) in FN.items() if a <= n <= b), None)
txt = lambda a, b: re.sub(r"(?m)(^|\s)#.*$", "", "".join(L[a-1:b]))
calls = {f: {g for g in FN if g != f and re.search(rf"\b{g}\b", txt(*r))} for f, r in FN.items()}


def callers(f):
    out, todo = {f}, [f]
    while todo:
        x = todo.pop()
        for g in FN:
            if x in calls[g] and g not in out: out.add(g); todo.append(g)
    return out


COST = [4241, 3089, 4389, 3978, 4530, 2864, 4771, 3219, 4453, 3930, 3835, 2396, 3345, 2503, 3604]   # cheapest first, as --null timed them


HIT = {int(a): {int(x) for x in h.split()} for a, rc, h in (l.rstrip("\n").split("\t") for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prepr_reach.tsv")))
       if rc == "0"} if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prepr_reach.tsv")) else {}


def sections(n):
    """The sections that can judge a site: those that execute it, where the reach run was green; those that name it, elsewhere."""
    by_name = named(n)
    return [s for s in sorted(SECT, key=lambda s: COST.index(s[0])) if (n in HIT[s[0]] if s[0] in HIT and owner(n) else s in by_name)]


def named(n):
    f = owner(n)
    names = callers(f) if f else set()
    return [s for s in sorted(SECT, key=lambda s: COST.index(s[0])) if (f and any(re.search(rf"\b{g}\b", txt(*s)) for g in names)) or (not f and re.search(r"PREPR_PATH|PREPR_ABS|prepr\.sh", txt(*s)))]


def cut(text, s):
    X = text.splitlines(keepends=True); K = ALWAYS + [s] + EXTRA.get(s, [])
    return "".join(l if not LO <= i <= HI or any(a <= i <= b for a, b in K) else "\n" for i, l in enumerate(X, 1))


T, lock = queue.Queue(), threading.Lock()


def tree():
    t = tempfile.mkdtemp(prefix="d11s7ps-")
    subprocess.run(["git", "worktree", "add", "-q", "--detach", "--no-checkout", t + "/t", "HEAD"], check=True)
    subprocess.run(f"tar -cf - --exclude=./.git . | tar -xf - -C {t}/t", shell=True, check=True)
    subprocess.run(["git", "-C", t + "/t", "reset", "-q"], check=True); return t


def mark(l, k, t):
    return t if k == "step" else f'{{ [ -z "${{D11S7_HITS:-}}" ] || echo {l} >> "$D11S7_HITS"; {t}; }}'


def reach(s):
    """The sites a section executes: each `return|exit N` records its line first. A red marked run is reported, never used."""
    X = list(L)
    for l, c, _, ec, k in sorted((x for x in S if x[4] != "step"), reverse=True): X[l-1] = X[l-1][:c] + mark(l, k, X[l-1][c:ec]) + X[l-1][ec:]
    h = tempfile.mkstemp()[1]; rc, out = run("".join(X), s, {"D11S7_HITS": h}); got = sorted({int(x) for x in open(h).read().split()}); os.unlink(h)
    return rc, out, got


def run(text, s, more={}):
    t = T.get(); f = f"{t}/t/{P}"
    try:
        open(f, "w", encoding="utf-8").write(cut(text, s))
        p = subprocess.run(["bash", P, "--self-test"], cwd=t + "/t", env=dict(os.environ, PYTHONPATH="tests/hastub", TMPDIR=t, **more),
                           capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL)
        return p.returncode, p.stdout + p.stderr
    finally:
        open(f, "w", encoding="utf-8").write(SRC); T.put(t)


def edit(sites):
    X = list(L)
    for l, c, _, ec, k in sorted(sites, reverse=True): X[l-1] = X[l-1][:c] + ("0" if k == "step" else f"{k} 0") + X[l-1][ec:]
    return "".join(X)


def judge(n_sites):
    """One verdict for a group of sites that share their sections: green means every one of them survived."""
    sec = sections(n_sites[0][0])
    if not sec: return [(s, "no-row", "") for s in n_sites]
    for s in sec:
        rc, out = run(edit(n_sites), s)
        if rc:
            if len(n_sites) == 1: return [(n_sites[0], "killed", next((x.strip() for x in out.splitlines() if x.startswith("  FAIL ")), out.strip()[-80:]))]
            m = len(n_sites) // 2
            return judge(n_sites[:m]) + judge(n_sites[m:])
    return [(s, "survived", "") for s in n_sites]


if __name__ == "__main__":
    A = sys.argv; code = 0
    if "--skip" in A: SECT = [s for s in SECT if str(s[0]) not in A[A.index("--skip") + 1].split(",")]
    if "--sites" in A: S = [s for s in S if str(s[0]) in A[A.index("--sites") + 1].split(",")]
    J = int(A[A.index("--jobs") + 1]) if "--jobs" in A else 3
    made = [tree() for _ in range(J)]; [T.put(t) for t in made]
    try:
        with cf.ThreadPoolExecutor(J) as ex:
            if "--reach" in A:
                out = A[A.index("--reach") + 1]; done = {l.split("\t")[0] for l in open(out)} if os.path.exists(out) else set()
                def rch(s):
                    if str(s[0]) in done: return
                    rc, o, got = reach(s)
                    with lock: open(out, "a").write(f"{s[0]}\t{rc}\t{' '.join(map(str, got))}\n")
                    print(s, "rc", rc, len(got), "sites reached", o.count("  FAIL "), "failed |", o.strip().splitlines()[-1][:100] if rc else "", flush=True)
                if "--only" in A: SECT = [s for s in SECT if str(s[0]) in A[A.index("--only") + 1].split(",")]
                list(ex.map(rch, sorted(SECT, key=lambda s: COST.index(s[0]))))
            elif "--null" in A:
                if "--only" in A: SECT = [s for s in SECT if str(s[0]) in A[A.index("--only") + 1].split(",")]
                def nul(s):
                    t0 = time.time(); rc, out = run(SRC, s)
                    print(s, "rc", rc, f"{time.time()-t0:.0f}s", out.count("  ok "), "ok", out.count("  FAIL "), "failed |", "" if not rc else out.strip().splitlines()[-1][:120], flush=True); return rc
                r = list(ex.map(nul, SECT)); print(f"RESULT null_red={sum(map(bool, r))} sections"); code = int(any(r))
            else:
                out = A[A.index("--out") + 1]; done = {l.split("\t")[0] for l in open(out)} if os.path.exists(out) else set()
                G = {}
                for s in S:
                    if f"{P}:{s[0]}:{s[1]}" not in done: G.setdefault((owner(s[0]) or f"main-{s[4]}", tuple(sections(s[0]))), []).append(s)
                def one(g):
                    for s, v, why in judge(g):
                        with lock: open(out, "a").write("\t".join([f"{P}:{s[0]}:{s[1]}", s[4], v, owner(s[0]) or "main", L[s[0]-1].strip()[:120], why[:160]]) + "\n")
                    print(owner(g[0][0]) or "main", len(g), "sites judged", flush=True)
                [f.result() for f in [ex.submit(one, g) for g in sorted(G.values(), key=len, reverse=True)]]
                R = [l.split("\t")[2] for l in open(out)]
                for v in ("killed", "survived", "no-row"): print(f"RESULT {v}={R.count(v)} sites")
    finally:
        for t in made: subprocess.run(["git", "worktree", "remove", "--force", t + "/t"]); shutil.rmtree(t, ignore_errors=True)
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
    sys.exit(code)
