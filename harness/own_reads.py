"""Files of the tree each of the delta's three self-tests opens (strace -f -y: the kernel's own absolute path), against the entry of tests/entities.py.
usage: own_reads.py <recording.json> <scratch dir> <tool>..., from the tree's root"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tests"); import closure
root = os.getcwd() + "/"; d = json.load(open("tests/closures.json")); C, I = set(d["closures"]["tests/entities.py"]), set(d["inert_reads"]["tests/entities.py"])
miss = set(open(sys.argv[1] + ".missing").read().split("\n"))
def one(t):
    tr = f"{sys.argv[2]}/{t}.tr"
    rc = subprocess.run(["strace", "-f", "-y", "-e", "trace=open,openat", "-o", tr, sys.executable, f"tools/audit/seat/{t}.py", "--self-test"], capture_output=True, env={**os.environ, "PYTHONPYCACHEPREFIX": f"{sys.argv[2]}/pyc-{t}"}).returncode
    got, rel = set(), set()
    for l in open(tr, errors="replace"):
        m = re.search(r'= \d+<([^>]+)>\s*$', l)
        if not m or "O_DIRECTORY" in l: continue
        if m[1].startswith(root) and os.path.isfile(m[1]): got.add(m[1][len(root):])
        p = re.search(r'"([^"/][^"]*)"', l)
        if p and not m[1].startswith(root) and os.path.isfile(root + p[1]): rel.add(p[1])
    return t, rc, {f for f in got if not f.startswith(".git") and "__pycache__" not in f}, rel
with ThreadPoolExecutor(3) as ex:
    for t, rc, got, rel in ex.map(one, sys.argv[3:]):
        un = sorted(got - C - I)
        print(f"{t} rc={rc}: opens {len(got)} files of the tree; neither in the entry nor in inert_reads: {len(un)}; of those not INERT (under-scoped): {[f for f in un if not closure.is_inert(f)][:20]}; INERT: {[f for f in un if closure.is_inert(f)][:12]}")
        print(f"   of the recording's {len(miss)} extra files it opens {len(got & miss)}; same relative names opened in another directory: {len(rel)}")
