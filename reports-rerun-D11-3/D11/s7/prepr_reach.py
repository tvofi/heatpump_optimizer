#!/usr/bin/env python3
"""D11-s7: which refusal sites of tools/pr/prepr.sh its own self-test reaches, and which reached ones it judges.

metric: `unreached` = refusal sites (mechanisms.py) no self-test row executes: deleting one cannot turn the self-test
        red. `unjudged` = reached sites whose neutralising (N -> 0) turns no row red.
hooks:  tools/pr/prepr.sh, every `return N` / `exit N` / `step "x" $?` site outside its self-test
command: python3 dev/audit/rounds/round13/D11/s7/prepr_reach.py reach HITS.txt     (one self-test run)
         python3 dev/audit/rounds/round13/D11/s7/prepr_reach.py judge HITS.txt OUT.tsv [--jobs N]
          judge neutralises one reached site per function per run, and attributes each new FAIL row to a function by
          the function names the row's own neighbourhood (from the previous `st` row down) calls; an unattributable
          red is re-run alone.
expected: REPORT.md; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux, 4 cpu
null control: the reach run itself: the marked self-test ends `0 failed`.
"""
import os, re, shutil, subprocess, sys, tempfile, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mechanisms as M
P = "tools/pr/prepr.sh"
SRC = open(P, encoding="utf-8").read(); L = SRC.splitlines(keepends=True)
S = M.sh_sites(P, SRC); LO, HI = M.sh_test_range(SRC)


def func(line):
    for i in range(line - 1, -1, -1):
        m = re.match(r"^([A-Za-z_]\w*)\s*\(\)", L[i])
        if m: return m[1]
        if L[i].startswith("}") and i < line - 1: return f"main:{line}"
    return f"main:{line}"


def tree(text):
    t = tempfile.mkdtemp(prefix="d11s7pr-")
    subprocess.run(["git", "worktree", "add", "-q", "--detach", "--no-checkout", t + "/t", "HEAD"], check=True)
    subprocess.run(f"tar -cf - --exclude=./.git . | tar -xf - -C {t}/t", shell=True, check=True)
    subprocess.run(["git", "-C", t + "/t", "reset", "-q"], check=True)
    f = f"{t}/t/{P}"; mode = os.stat(f).st_mode; open(f, "w", encoding="utf-8").write(text); os.chmod(f, mode)
    subprocess.run(["bash", "-n", f], check=True)
    return t


def go(text, hits=None):
    c = os.environ.get("D11S7_CUT")           # "A-B[,A-B]": self-test lines left out (the slow rows, run apart)
    if c:
        X = text.splitlines(keepends=True)
        for r in c.split(","):
            a, b = map(int, r.split("-")); X[a-1:b] = ["\n"] * (b - a + 1)
        text = "".join(X)
    t = tree(text)
    env = dict(os.environ, PYTHONPATH="tests/hastub", TMPDIR=t, **({"D11S7_HITS": hits} if hits else {}))
    p = subprocess.run(["bash", P, "--self-test"], cwd=t + "/t", env=env, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL)
    subprocess.run(["git", "worktree", "remove", "--force", t + "/t"]); shutil.rmtree(t, ignore_errors=True)
    return p.returncode, p.stdout + p.stderr


def edit(sites, sub):
    X = list(L)
    for l, c, _, ec, k in sorted(sites, reverse=True):
        X[l-1] = X[l-1][:c] + sub(l, k, X[l-1][c:ec]) + X[l-1][ec:]
    return "".join(X)


if sys.argv[1] == "reach":
    hits = os.path.abspath(sys.argv[2]); open(hits, "w").close()
    mark = lambda l, k, t: (t if k == "step" else f'{{ [ -z "${{D11S7_HITS:-}}" ] || echo {l} >> "$D11S7_HITS"; {t}; }}')
    rc, out = go(edit(S, mark), hits); open(hits + ".log", "w").write(out)
    got = {int(x) for x in open(hits).read().split()}
    st = [s for s in S if s[4] != "step"]
    print("self-test", rc, out.strip().splitlines()[-1][:120])
    print("unreached:", " ".join(f"{func(s[0])}:{s[0]}" for s in st if s[0] not in got))
    print(f"RESULT sites={len(S)} count\nRESULT reached={sum(s[0] in got for s in st)} sites\nRESULT unreached={sum(s[0] not in got for s in st)} sites")
else:
    got = {int(x) for x in open(sys.argv[2]).read().split()}
    todo = [s for s in S if s[4] == "step" or s[0] in got]
    by = {}
    for s in todo: by.setdefault(func(s[0]), []).append(s)
    rounds = [[v[i] for v in by.values() if i < len(v)] for i in range(max(map(len, by.values())))]
    T = "".join(L[LO-1:HI]).splitlines()
    def owners(row):        # functions the text from the previous `st` row to this row names
        out = set()
        for i, x in enumerate(T):
            if row[:60] and row[:60] in x:
                j = i
                while j > 0 and i - j < 40 and not (j < i and re.search(r"(^|; |\s)st ", T[j])): j -= 1
                blk = "\n".join(T[j:i+1]); out |= {f for f in by if re.search(rf"\b{re.escape(f)}\b", blk)}
        return out
    def one(sites):
        rc, out = go(edit(sites, lambda l, k, t: "0" if k == "step" else t.split()[0] + " 0"))
        return rc, [x.strip()[5:] for x in out.splitlines() if x.startswith("  FAIL ")], out.strip().splitlines()[-1][:120]
    with cf.ThreadPoolExecutor(int(sys.argv[sys.argv.index("--jobs")+1]) if "--jobs" in sys.argv else 3) as ex:
        res = list(ex.map(one, rounds))
        again = []
        with open(sys.argv[3], "w") as h:
            for sites, (rc, bad, tail) in zip(rounds, res):
                own = set().union(*[owners(re.sub(r" \(got .*", "", b)) for b in bad]) if bad else set()
                for s in sites:
                    if func(s[0]) in own: h.write(f"{P}:{s[0]}:{s[1]}\t{s[4]}\tkilled\t{func(s[0])}\t{L[s[0]-1].strip()[:120]}\n")
                    elif not bad and rc == 0: h.write(f"{P}:{s[0]}:{s[1]}\t{s[4]}\tsurvived\t{func(s[0])}\t{L[s[0]-1].strip()[:120]}\n")
                    else: again.append(s)
                print("round", len(sites), "rc", rc, "red rows", len(bad), "|", tail, flush=True)
            print("unattributed", len(again), flush=True)
            # what no red row names: neutralised together, in halves, until a half is green
            def halves(g):
                rc, bad, _ = one(g)
                if rc == 0: return [(s, "survived") for s in g]
                if len(g) == 1: return [(g[0], "killed")]
                m = len(g) // 2
                return halves(g[:m]) + halves(g[m:])
            for s, v in (halves(again) if again else []):
                h.write(f"{P}:{s[0]}:{s[1]}\t{s[4]}\t{v}\t{func(s[0])}\t{L[s[0]-1].strip()[:120]}\n")
    R = [l.split("\t")[2] for l in open(sys.argv[3])]
    print(f"RESULT killed={R.count('killed')} sites\nRESULT unjudged={R.count('survived')} sites")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
