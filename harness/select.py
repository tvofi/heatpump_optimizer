import json, subprocess, sys, re
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tests"); import closure
files = [l for l in subprocess.run(["git","diff","e5a548d3ad","1a055a25e7","--","tests/closure.py"],capture_output=True,text=True).stdout.splitlines() if re.match(r'\+    "',l)]
files = [re.search(r'"(.*)"', f)[1] for f in files]
data = json.load(open("tests/closures.json")); C, I = data["closures"], data.get("inert_reads", {})
old = json.loads(subprocess.run(["git","show","e5a548d3ad:tests/closures.json"],capture_output=True,text=True).stdout)["closures"]
def one(f):
    r = subprocess.run([sys.executable,"tests/closure.py","select","--files",f],capture_output=True,text=True)
    return f, sorted(s for s in C if f in C[s]), sorted(s for s in old if f in old[s]), sorted(s for s in I if f in I[s]), [l for l in (r.stdout+r.stderr).splitlines() if l.strip()][:1]+[l for l in (r.stdout+r.stderr).splitlines() if "MODE" in l]
with ThreadPoolExecutor(3) as ex:
    for f, now, was, inert, sel in ex.map(one, files): print(f, "| in", now, "| before", was, "| inert_reads", inert, "|", sel[-1][:200] if sel else "")
