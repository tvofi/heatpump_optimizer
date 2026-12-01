"""Reviewer's own instrument: for each part-C patch, apply it in a copy and report which
_lrn_pins() keys go False. Usage: python3 attrib.py <copy-root> <spec.json>"""
import json, os, subprocess, sys

root, spec = sys.argv[1], sys.argv[2]
probe = ("import sys,json;sys.argv=['g'];import os;os.environ['PYTHONPATH']='tests/hastub';"
         "sys.path.insert(0,'tests/hastub');import guard_pins as g;"
         "r=g._lrn_pins();print(json.dumps(sorted(k for k,v in r.items() if not v)))")
def run():
    p = subprocess.run([sys.executable, "-c", probe], cwd=root, capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": "tests/hastub:tests"})
    out = p.stdout.strip().splitlines()
    return out[-1] if out else "ERR " + p.stderr[-300:]
print("NULL", run(), flush=True)
for m in json.load(open(spec)):
    path = os.path.join(root, m["file"])
    src = open(path).read()
    assert src.count(m["old"]) == 1, m["name"]
    open(path, "w").write(src.replace(m["old"], m["new"]))
    try:
        res = run()
    finally:
        open(path, "w").write(src)
    own = m["name"] in res
    print(("OWN " if own else "OTHER ") + m["name"], res, flush=True)
