#!/usr/bin/env python3
"""Verifier D11-late, s3-03. Smallest input: the script `false\\ntrue`, run through tools/ci/selftest_step.sh exactly as a workflow
step is (`bash wrapper <file>`), in each state of SELFTEST_TRACE, before and after dropping -e from the UNTRACED exec only.
Then every control that names selftest_step.sh (found by grep here, not listed by the finder) is run on the unmodified and edited tree.
Null input: a script `true` must exit 0 in all states; null edit: a trailing comment must leave every control green.
Second edit (is the control alive?): -e dropped from the TRACED branch only.
Run: python3 wrapper_errexit.py <throwaway git tree>"""
import os, pathlib, subprocess, sys, tempfile
R = pathlib.Path(sys.argv[1]).resolve(); W = R / "tools/ci/selftest_step.sh"; src = W.read_text()
L = src.split("\n"); idx = [i for i, l in enumerate(L) if "-eo pipefail" in l and not l.lstrip().startswith("#")]
unt, tra = [i for i in idx if "exec bash" in L[i]], [i for i in idx if "exec bash" not in L[i]]
assert len(unt) == 1 and len(tra) == 1, idx
def edit(i): M = list(L); M[i] = M[i].replace("-eo pipefail", "-o pipefail"); return "\n".join(M)
def step(body, trace):
    d = tempfile.mkdtemp(); f = pathlib.Path(d, "s.sh"); f.write_text(body); e = {k: v for k, v in os.environ.items() if k != "SELFTEST_TRACE"}
    e.update(RUNNER_TEMP=d, GITHUB_ACTION="x"); e.update({"SELFTEST_TRACE": "1"} if trace else {})
    return subprocess.run(["bash", str(W), str(f)], cwd=R, env=e, capture_output=True).returncode
C = {"selftest_scope": "python3 tools/ci/selftest_scope.py --self-test", "scope_mutants": "sh tools/ci/selftest_scope_mutants.sh --self-test", "wiring": "python3 -I tools/audit/seat/selftest_wiring.py --check", "shards": "python3 tools/ci/shards.py --self-test"}
def ctl(): 
    P = {k: subprocess.Popen(["bash", "-c", c], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={k: v for k, v in os.environ.items() if k != "SELFTEST_TRACE"}) for k, c in C.items()}
    return {k: p.wait() for k, p in P.items()}
print("INFO files naming the wrapper:", subprocess.run(["git", "grep", "-l", "selftest_step"], cwd=R, capture_output=True, text=True).stdout.split())
try:
    for nm, t in (("unmodified", src), ("null-comment", src + "\n# null\n"), ("untraced-e-dropped", edit(unt[0])), ("traced-e-dropped", edit(tra[0]))):
        W.write_text(t); r = ctl()
        print(f"RESULT {nm}: `false;true` untraced rc={step('false'+chr(10)+'true'+chr(10), 0)} traced rc={step('false'+chr(10)+'true'+chr(10), 1)} null `true` rc={step('true'+chr(10), 0)}; controls {r}; red={sum(v != 0 for v in r.values())}")
finally: W.write_text(src)
