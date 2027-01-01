"""V2 (own) harness for D11-s7-02. Run from $HOME/audit-r13-D11-s7:  python3 v2_refusals.py
Metric A: of three write-guarding tools' refusals, found by my own plain-text patterns (python `raise Refuse(`; shell `|| die` and `die "`; push.sh `exit N`, N>0,
  outside the self-test), those whose single edit leaves the tool's --self-test at rc 0. Python: raise -> `_ = Refuse(`. Shell: die -> `: `, exit N -> exit 0.
Metric B (consequence): app_approve.sh's CODEOWNERS and file-list block, cut from the script, with the named read failing: does it still refuse once
  that read's own die is gone? A survivor backed by a later refusal admits nothing.
Null: unedited copies exit 0. Sites run JOBS (4) at a time, each in its own file copy beside the tool in its own clone.
"""
import os, pathlib, re, shutil, subprocess, sys, tempfile, queue, time
from concurrent.futures import ThreadPoolExecutor
SRC = pathlib.Path.cwd(); B = pathlib.Path(tempfile.mkdtemp(prefix="v2ref-")); J = int(os.environ.get("JOBS", 4)); FREE = queue.Queue()
ENV = dict(os.environ, PYTHONPATH="tests/hastub", GITHUB_TOKEN="", GH_TOKEN="")
for i in range(J):
    t = B/f"t{i}"; subprocess.run(["git", "clone", "-q", "--shared", str(SRC), str(t)], check=True, stderr=subprocess.DEVNULL); FREE.put(t)
T = {"tools/ci/ruleset_cutover.py": (["python3", "-I"], r"raise Refuse\(", "_ = Refuse(", None),
     "tools/pr/app_approve.sh": (["bash"], r"(?<![\w#])die (?=\")", ": ", r"--self-test"),
     "tools/pr/push.sh": (["bash"], r"\bexit [1-9]\d*\b", "exit 0", None)}
def selftest_range(f, ls):
    """Lines inside the tool's own self-test: python def self_test..., shell from the `self_test()`/--self-test branch to its end."""
    out = set()
    if f.endswith(".py"):
        on = False
        for i, l in enumerate(ls):
            if re.match(r"(def|class) ", l): on = bool(re.match(r"def (_?self_?test|_st_|st_)", l))
            if on: out.add(i)
    else:
        a = next((i for i, l in enumerate(ls) if re.match(r"(run_)?self_?test\(\) *\{", l)), None)
        if a is not None: b = next(i for i in range(a+1, len(ls)) if ls[i] == "}"); out |= set(range(a, b+1))
        elif f.endswith("push.sh"): out |= set(range(298, 606))
    return out
def run(t, f, cmd):
    try: return subprocess.run([*cmd, f, "--self-test"], cwd=t, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, timeout=900).returncode
    except subprocess.TimeoutExpired: return "timeout"
def site(x):
    f, cmd, i, a, b, new = x; t = FREE.get()
    try:
        src = (SRC/f).read_text(); ls = src.split("\n")
        if i is not None: ls[i] = ls[i][:a] + new + ls[i][b:]
        (t/f).write_text("\n".join(ls)); return run(t, f, cmd)
    finally: (t/f).write_text((SRC/f).read_text()); FREE.put(t)
for f, (cmd, pat, new, _) in T.items():
    s = time.time(); ls = (SRC/f).read_text().split("\n"); skip = selftest_range(f, ls); sites = []
    for i, l in enumerate(ls):
        if i in skip or l.lstrip().startswith("#"): continue
        for m in re.finditer(pat, l): sites.append((f, cmd, i, m.start(), m.end(), new))
    only = os.environ.get("ONLY")
    if only and only not in f: continue
    with ThreadPoolExecutor(J) as ex: rc = list(ex.map(site, [(f, cmd, None, 0, 0, "")] + sites))
    free = [x[2]+1 for x, r in zip(sites, rc[1:]) if r == 0]
    print(f"A {f}: null_rc={rc[0]} free={len(free)} of {len(sites)} {time.time()-s:.0f}s lines={free}", flush=True)
src = (SRC/"tools/pr/app_approve.sh").read_text(); pages = re.search(r"^PAGES_PY='.*?'$", src, re.S | re.M)[0]
blk = src[src.index("  local owners files owned\n"):src.index('  if [ "$dry" = 1 ]; then', src.index("  local owners files owned\n"))]
OWN = '{"content":"' + __import__("base64").b64encode(b"/tools/ @tvofi\n").decode() + '"}'
for name, fail, cut in (("owners read fails, as shipped", "owners", None), ("owners read fails, its die gone", "owners", "could not read .github/CODEOWNERS"), ("files read fails, as shipped", "files", None), ("files read fails, its die gone", "files", "could not list the files"), ("both answer", "-", None)):
    b = blk if cut is None else re.sub(r'die (?="%s)' % re.escape(cut), ": ", blk); assert cut is None or b != blk
    sc = pages + f"""
die() {{ echo "REFUSED: $*"; exit 1; }}
gh_read() {{ v=$1; if [ "$v" = "{fail}" ]; then GH_ERR=down; return 1; fi; if [ "$v" = owners ]; then printf -v owners '%s' '{OWN}'; else printf -v files '%s' '[{{"filename":"tools/x.py"}}]'; fi; }}
f() {{ repo=o/r pr=1
{b}
echo ADMITTED; }}
f"""
    p = subprocess.run(["bash", "-o", "pipefail", "-c", sc], capture_output=True, text=True); print(f"B {name}: {(p.stdout.strip().splitlines() or ['?'])[-1][:110]}")
shutil.rmtree(B); print(f"RESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}")
