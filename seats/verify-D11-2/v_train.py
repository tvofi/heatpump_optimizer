"""D11-s5-07, own harness. Run from the s5 worktree root: unshare -n python3 ~/verify-D11-2/v_train.py
Metric: of single-line deletions in train.sh of the refusals its self-test's arms 1-3 and 5 name, those after which `train.sh --self-test` exits 0."""
import os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
S = (ROOT / SEAT / "train.sh").read_text(); i = S.index('[ -n "$queue" ] || usage\n')
def cut(old, new=": ;"):
    assert S[i:].count(old) == 1, old; return S[:i] + S[i:].replace(old, new)
g = '''  [ -n "$held" ] && kill -0 "$held" 2>/dev/null &&
    die "a live train holds $pidfile (pid $held); one train per state dir"'''
v = S[S.index('  die "no seat venv at $_HPO_STATE', i):].split("\n")[0]
M = {"null_comment": S + "\n# c\n", "arm2_live_pid": cut(g), "arm1_repo": cut('[ -n "$repo" ] || usage'), "arm1_state": cut('[ -n "$state" ] || usage'), "arm5_no_venv": cut(v)}
def go(kv):
    k, s = kv
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        c = clone(t + "/c"); p = c / SEAT / "train.sh"; p.write_text(s); rc, o = run(["bash", f"{SEAT}/train.sh", "--self-test"], c, 600); return k, rc, o.strip().split("\n")[-1][:110]
with ThreadPoolExecutor(2) as ex: r = list(ex.map(go, M.items()))
for k, rc, o in r: print(f"RESULT selftest_rc_{k}={rc}  # {o}")
print("RESULT arms_vacuous=%d of 4" % sum(rc == 0 for k, rc, _ in r if k != "null_comment")); tail()
