"""The reviewer's mutants of headroom_s and its use. main() runs whole with run_harness stubbed; a mutant is killed by a red the unbroken tree lacks."""
import contextlib, io, re, sys, types
from pathlib import Path
sys.path.insert(0, "tests")
ROOTNOTE = "run from the head tree, PYTHONPATH=tests/hastub:custom_components:tests"
P = Path("tests/harness_headers.py").resolve(); SRC = P.read_text()
def reds(src, probe=None):
    import os
    os.environ.pop("HPO_PROBE_S", None)
    if probe: os.environ["HPO_PROBE_S"] = probe
    m = types.ModuleType("hh_m"); m.__file__ = str(P); sys.modules["hh_m"] = m
    exec(compile(src, str(P), "exec"), m.__dict__)
    m.run_harness = lambda rel: ""; m.check_repo_roots = lambda: None
    b = io.StringIO()
    with contextlib.redirect_stdout(b): m.main()
    return {re.sub(r"\s+\[.*", "", l.strip()[5:]) for l in b.getvalue().splitlines() if l.strip().startswith("FAIL ")}
M = {"revert: fixed 240": ("return True, cpu <= headroom_s(bound, env, py)", "return True, cpu <= bound * CPU_HEADROOM"),
 "cap gone": ("min(factor, PROBE_FACTOR_CAP)", "factor"), "cap 1.95": ("PROBE_FACTOR_CAP = 1.9\n", "PROBE_FACTOR_CAP = 1.95\n"), "cap 2.2": ("PROBE_FACTOR_CAP = 1.9\n", "PROBE_FACTOR_CAP = 2.2\n"),
 "impossible probe widens": ("        factor = 1.0\n", "        pass\n"),
 "always the cap": ("min(factor, PROBE_FACTOR_CAP)", "PROBE_FACTOR_CAP"),
 "squared": ("min(factor, PROBE_FACTOR_CAP)", "min(factor * factor, PROBE_FACTOR_CAP)"),
 "inverse": ("min(factor, PROBE_FACTOR_CAP)", "min(1 / factor, PROBE_FACTOR_CAP)"),
 "headroom 0.6": ("CPU_HEADROOM = 0.5\n", "CPU_HEADROOM = 0.6\n"),
 "reads os.environ, not env": ("host_probe.env_probe_s(env)", "host_probe.env_probe_s()")}
base = reds(SRC); print("RESULT unbroken_reds_of_stubbing", len(base))
print("RESULT unbroken same reds with a slow and an absurd probe set:", reds(SRC, "41.3") == base, reds(SRC, "1000") == base)
def one(kv):
    n, (a, b) = kv
    assert SRC.count(a) == 1, (n, SRC.count(a))
    return f"RESULT mutant[{n}] {sorted(reds(SRC.replace(a, b)) - base) or 'SURVIVED'}"
import multiprocessing as mp
with mp.get_context("fork").Pool(3) as p: print(*p.map(one, M.items(), chunksize=1), sep="\n")
