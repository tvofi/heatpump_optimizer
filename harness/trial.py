"""Admission of a script to cutting.

    trial.py lanes  RECDIR OUT N JOBS SCRIPT...            every lane at the clean tree; check lines by exact text against the whole run RECDIR/SCRIPT.txt
    trial.py faults RECDIR OUT N JOBS SEED COUNT SCRIPT... COUNT one-token faults on production lines the script runs; whole run and lanes, each fault in
                                                          a checkout of its own; the same checks must be red
cwd: a clean checkout. A script is admitted when every line is found, no lane is red, and whole and lanes agree on every planted fault.
"""
import ast, collections, json, os, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); mode, REC, OUT, N, J = sys.argv[1:6]; N, J = int(N), int(J); os.makedirs(OUT, exist_ok=True)
RX = re.compile(r"^\s+(ok|FAIL|SKIP)\s+(.*)$")
rd = lambda f: collections.Counter((m[1], m[2].strip()) for m in map(RX.match, open(f, errors="replace")) if m)
short = lambda t: re.sub(r"[-\d.]+", "#", t.split("[")[0])[:90]


def go(a):
    out, cwd, args = a; e = dict(os.environ, PYTHONPATH=f"{cwd}/tests:{cwd}/tests/hastub", GOLDEN_MODE="drift", GOLDEN_REF="origin/main", PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    t = time.monotonic()
    with open(out, "w") as f: rc = subprocess.run([sys.executable, f"{H}/lane2.py", *args], cwd=cwd, env=e, stdout=f, stderr=subprocess.STDOUT).returncode
    return rc, time.monotonic() - t


def mx(fs):
    c = collections.Counter()
    for f in fs:
        for k, v in rd(f).items(): c[k] = max(c[k], v)
    return c


S = sys.argv[6:] if mode == "lanes" else sys.argv[8:]
if mode == "lanes":
    jobs = [(f"{OUT}/{s}-{k}.txt", os.getcwd(), ["lane", f"tests/{s}.py", "--rec", f"{REC}/{s}.json", "--lane", f"{k}/{N}", *(["--rec2", os.environ["REC2"] + f"/{s}.json"] if os.path.exists(os.environ.get("REC2", "-") + f"/{s}.json") else [])]) for s in S for k in range(1, N + 1)]
    with ThreadPoolExecutor(J) as ex: R = list(ex.map(go, jobs))
    for i, s in enumerate(S):
        r = R[i * N:(i + 1) * N]; w = rd(f"{REC}/{s}.txt"); l = mx([f"{OUT}/{s}-{k}.txt" for k in range(1, N + 1)]); miss = w - l; extra = [k for k in l if k not in w]
        last = [open(f"{OUT}/{s}-{k}.txt", errors="replace").read().rstrip().split("\n")[-1] for k in range(1, N + 1)]
        print(f"{s}: whole {sum(w.values())} checks; {N} lanes rc {[x[0] for x in r]} seconds {[round(x[1]) for x in r]}; lines missing {sum(miss.values())}, only in a lane {len(extra)} ({sum(k[0]=='FAIL' for k in extra)} red); inputs-differ {[re.search(r'inputs-differ=(\d+)', x)[1] if 'inputs-differ' in x else '?' for x in last]}")
        for k in list(miss)[:4]: print("    missing", k[0], k[1][:150])
        for k in extra[:4]: print("    extra  ", k[0], k[1][:150])
else:
    seed, cnt = int(sys.argv[6]), int(sys.argv[7]); rng = random.Random(seed); P = "custom_components/heatpump_optimizer/"
    SW = {ast.Lt: ">=", ast.Gt: "<=", ast.LtE: ">", ast.GtE: "<", ast.Eq: "!=", ast.NotEq: "==", ast.Is: "is not", ast.IsNot: "is", ast.In: "not in", ast.NotIn: "in"}
    tot = collections.Counter(); jobs = []; meta = []
    for s in S:
        cov = json.load(open(f"{REC}/{s}.cov.json"))["lines"]; C = []
        for f, L in cov.items():
            on = {int(l) for l, c in L.items() if set(c) - {"<header>"}}; src = open(P + f).read(); T = src.split("\n")
            C += [(f, x.lineno, x.left.end_col_offset, x.comparators[0].col_offset, SW[type(x.ops[0])]) for x in ast.walk(ast.parse(src)) if isinstance(x, ast.Compare) and len(x.ops) == 1 and x.lineno == x.end_lineno and x.lineno in on and type(x.ops[0]) in SW and T[x.lineno - 1].isascii()]
        for f, l, a, b, o in rng.sample(sorted(C), cnt): meta.append((s, f, l, a, b, o))
    def fault(i):
        s, f, l, a, b, o = meta[i]; d = os.path.abspath(f"{OUT}/wt{i}")
        subprocess.run(["git", "worktree", "add", "-q", "--detach", d, "HEAD"], check=True)
        T = open(f"{d}/{P}{f}").read().split("\n"); T[l - 1] = T[l - 1][:a] + " " + o + " " + T[l - 1][b:]; open(f"{d}/{P}{f}", "w").write("\n".join(T))
        r = [go((f"{OUT}/{i}-w.txt", d, ["whole", f"tests/{s}.py", "--rec", f"{OUT}/{i}.json"]))] + [go((f"{OUT}/{i}-{k}.txt", d, ["lane", f"tests/{s}.py", "--rec", f"{REC}/{s}.json", "--lane", f"{k}/{N}", "--no-verify"])) for k in range(1, N + 1)]
        subprocess.run(["git", "worktree", "remove", "--force", d]); return r
    with ThreadPoolExecutor(J) as ex: R = list(ex.map(fault, range(len(meta))))
    for i, r in enumerate(R):
        s, f, l, *_ = meta[i]; w = rd(f"{OUT}/{i}-w.txt"); L = mx([f"{OUT}/{i}-{k}.txt" for k in range(1, N + 1)])
        fw = {short(t) for o, t in w if o == "FAIL"}; fl = {short(t) for o, t in L if o == "FAIL"}; a, b = r[0][0] != 0, any(x[0] for x in r[1:]); tot[s, a, b, fw == fl] += 1
        print(f"{s} {f}:{l} whole rc {r[0][0]} FAIL {len(fw)} | lanes rc {[x[0] for x in r[1:]]} FAIL {len(fl)}; only whole {len(fw - fl)}, only lanes {len(fl - fw)}", *[f"\n      not red in a lane: {t}" for t in list(fw - fl)[:2]])
    for (s, a, b, e), v in sorted(tot.items()): print(f"{s}: whole {'red' if a else 'green'}, lanes {'red' if b else 'green'}, {'same' if e else 'OTHER'} failing checks: {v}")
