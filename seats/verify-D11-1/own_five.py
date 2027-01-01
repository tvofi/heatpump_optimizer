#!/usr/bin/env python3
"""Verifier's own measure for D11-s1-03: ONLY the five verdict statements cut, as text, in one clone; the other clone whole.

Metric: number of CI controls whose result differs between the whole clone and the cut clone.
Controls: the --self-test of every tools/ci, tools/pr, tools/audit/seat program whose text names prelude, codescan_wait,
ruleset_cutover, coverage_ratchet or cycle_lane (importers included), and (--entities) tests/entities.py in both clones,
compared by the set of FAIL titles with digits masked.
Run from the D11-s1 export: PYTHONPATH=tests/hastub python3 ~/verify-D11-1/own_five.py [--entities]
Null control: the whole clone, same commands, same session.
"""
import os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(".").resolve(); TMP = Path(tempfile.mkdtemp(prefix="v_five_"))
CUT = {"tests/coverage_ratchet.py": "    if failures:\n", "tests/cycle_lane.py": "    if bad:\n", "tools/ci/prelude.py": "            if why:\n",
       "tools/ci/codescan_wait.py": "    if not ok:\n        raise Fail(got", "tools/ci/ruleset_cutover.py": '    if not same(after, want):\n        raise Refuse("DISABLE'}
for n in ("whole", "cut"):
    subprocess.run(["git", "clone", "-q", "--shared", str(R), str(TMP / n)], check=True)
for f, a in CUT.items():
    p = TMP / "cut" / f; s = p.read_text(); k = s.count(a)
    if k != 1:
        i = s.rfind(a) if f != "tools/ci/prelude.py" else s.find(a, s.index("def main("))
        print("anchor", f, "seen", k, "using line", s[:i].count("\n") + 1)
    else:
        i = s.index(a)
    head = a.split("\n")[0]; new = head.split("if ")[0] + "if False and (" + head.strip()[3:-1] + "):"
    p.write_text(s[:i] + s[i:].replace(head, new, 1)); print("cut", f, s[:i].count("\n") + 1, new.strip())
env = {k: v for k, v in os.environ.items() if k not in ("GH_TOKEN", "GITHUB_TOKEN") and not k.startswith("CLAUDE")} | {
    "PYTHONPATH": "tests/hastub", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}


def run(n, *c):
    try:
        p = subprocess.run(c, cwd=TMP / n, env=env, capture_output=True, text=True, errors="replace", timeout=5400)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return 124, ""


if "--entities" in sys.argv:
    with ThreadPoolExecutor(2) as ex:
        w, c = ex.map(lambda n: run(n, "python3", "tests/entities.py"), ("whole", "cut"))
    t = lambda o: {re.sub(r"\d+", "#", l.strip())[:130] for l in o.splitlines() if l.lstrip().startswith("FAIL")}
    print(f"RESULT entities_rc_whole={w[0]} rc_cut={c[0]}\nRESULT entities_fails_whole={len(t(w[1]))} cut={len(t(c[1]))}")
    for l in sorted(t(c[1]) - t(w[1])): print("NEW ", l)
    for l in sorted(t(w[1]) - t(c[1])): print("GONE", l)
else:
    pat = re.compile(r"\b(prelude|codescan_wait|ruleset_cutover|coverage_ratchet|cycle_lane)\b")
    L = [str(p.relative_to(R)) for d in ("tools/ci", "tools/pr", "tools/audit/seat") for p in sorted((R / d).glob("*.py"))
         if pat.search(t := p.read_text(errors="replace")) and "--self-test" in t]
    def both(f): return f, run("whole", "python3", "-B", f, "--self-test")[0], run("cut", "python3", "-B", f, "--self-test")[0]
    with ThreadPoolExecutor(3) as ex:
        r = list(ex.map(both, L))
    for x in r: print(*x)
    print(f"RESULT drivers={len(r)}\nRESULT drivers_changed={sum(a != b for _, a, b in r)}")
print("RESULT load1", os.getloadavg()[0], "\nRESULT thread_factor=1.0 (subprocess exit statuses)")
shutil.rmtree(TMP, ignore_errors=True)
