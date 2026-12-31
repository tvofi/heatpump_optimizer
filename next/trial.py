"""Admission of a script to cutting.

    trial.py lanes  RECDIR OUT N JOBS SCRIPT...            every lane at the clean tree; check lines by exact text against the whole run RECDIR/SCRIPT.txt
    trial.py compare RECDIR OUT N JOBS SCRIPT...          the comparison alone, over lanes that ran
    trial.py faults RECDIR OUT N JOBS SEED COUNT SCRIPT... COUNT one-token faults on production lines the script runs; whole run and lanes, each fault in
                                                          a checkout of its own; the same checks must be red
cwd: a clean checkout. A script is admitted when every line is found, no lane is red, and whole and lanes agree on every planted fault.
"""
import ast, collections, glob, json, os, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); mode, REC, OUT, N, J = sys.argv[1:6]; N, J = int(N), int(J); os.makedirs(OUT, exist_ok=True)
RX = re.compile(r"^\s+(ok|FAIL|SKIP)\s+(.*)$")
rd = lambda f: collections.Counter((m[1], m[2].strip()) for m in map(RX.match, open(f, errors="replace")) if m)
short = lambda t: re.sub(r"[-\d.]+", "#", t.split("[")[0])[:90]


def go(a):
    out, cwd, args = a; e = dict(os.environ, PYTHONPATH=f"{cwd}/tests:{cwd}/tests/hastub", GOLDEN_MODE="drift", GOLDEN_REF="origin/main", PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    t = time.monotonic()
    with open(out, "w") as f: rc = subprocess.run([sys.executable, f"{H}/lane.py", *args], cwd=cwd, env=e, stdout=f, stderr=subprocess.STDOUT).returncode
    return rc, time.monotonic() - t


def mx(fs):
    c = collections.Counter()
    for f in fs:
        for k, v in rd(f).items(): c[k] = max(c[k], v)
    return c


def compare(s, rs):
    """Every block's check lines in the whole run against those of the lane that owns it. A text printed by two blocks counts twice and must come from
    both: the maximum over lanes called one of the two missing. A block no lane finished is missing with all its lines. -> (whole, missing, extra, owners per block)"""
    cl = lambda l: re.sub(r"\s+", " ", l)
    w = [cl(m[1] + " " + m[2].strip()) for m in map(RX.match, open(f"{REC}/{s}.txt", errors="replace")) if m]; B = json.load(open(f"{REC}/{s}.json"))["blocks"]; k = 0; W = {}
    for b in sorted(B, key=lambda b: not b["name"].endswith("<header>")): W[b["name"]] = w[k:k + b["checks"]]; k += b["checks"]
    assert k == len(w), "the recording's counts do not cover its output"
    got = collections.defaultdict(list)
    for r in rs:
        for b in r["blocks"]: got[b["name"]].append([cl(l) for l in b["lines"]])
    miss, extra = [], []
    for n, ls in W.items():
        for o, c in ([(got[n][0], 1)] if got[n] else [([], 1)]):
            a, b = collections.Counter(ls), collections.Counter(o); miss += [(n, x) for x in (a - b).elements()]; extra += [(n, x) for x in (b - a).elements()]
    name = lambda t: t.split("  [")[0].split(" [")[0]
    A_, B_ = collections.Counter((n, name(x)) for n, x in miss), collections.Counter((n, name(x)) for n, x in extra)
    return len(w), miss, extra, sorted((A_ - B_).elements()), sorted((B_ - A_).elements()), {n: len(g) for n, g in got.items() if len(g) != 1 and not n.endswith("<header>")} | {n: 0 for n in W if n not in got}


S = sys.argv[6:] if mode in ("lanes", "compare") else sys.argv[8:]
if mode in ("lanes", "compare"):
    jobs = [(f"{OUT}/{s}-{k}.txt", os.getcwd(), ["lane", f"tests/{s}.py", "--rec", f"{REC}/{s}.json", "--lane", f"{k}/{N}", *(["--rec2", os.environ["REC2"] + f"/{s}.json"] if os.path.exists(os.environ.get("REC2", "-") + f"/{s}.json") else []), *(["--admitted", *sorted(glob.glob(os.environ["ADMIT"] + f"/{s}-*.json"))] if "ADMIT" in os.environ else [])]) for s in S for k in range(1, N + 1)]
    for o, _, a in jobs: a += ["--receipt", o[:-4] + ".json"]
    if mode == "lanes":
        for o, *_ in jobs: os.path.exists(o[:-4] + ".json") and os.remove(o[:-4] + ".json")
        with ThreadPoolExecutor(J) as ex: R = list(ex.map(go, jobs))
        json.dump(R, open(f"{OUT}/runs.json", "w"))
    else: R = json.load(open(f"{OUT}/runs.json"))
    red = 0
    for i, s in enumerate(S):
        r = R[i * N:(i + 1) * N]; rs = [json.load(open(f)) for k in range(1, N + 1) if os.path.exists(f := f"{OUT}/{s}-{k}.json")]
        n, miss, extra, mn, xn, own = compare(s, rs); red |= bool(mn or xn or own or any(x[0] for x in r))
        last = [open(f"{OUT}/{s}-{k}.txt", errors="replace").read().rstrip().split("\n")[-1] for k in range(1, N + 1)]
        print(f"{s}: whole {n} checks; {N} lanes rc {[x[0] for x in r]} seconds {[round(x[1]) for x in r]}; missing by name {len(mn)}, extra by name {len(xn)}, same name with other detail {len(miss) - len(mn)}; blocks not owned once {len(own)}; inputs-differ {[re.search(r'inputs-differ=(\d+)', x)[1] if 'inputs-differ' in x else '?' for x in last]}")
        for x in mn: print("    missing", *x)
        for x in xn: print("    extra  ", *x)
        for x in own.items(): print("    owners ", *x)
        for x in miss[:10]: print("    whole said", x[1][:200])
        for x in extra[:10]: print("    lane said ", x[1][:200])
    sys.exit(red)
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
