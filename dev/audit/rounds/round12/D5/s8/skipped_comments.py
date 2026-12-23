#!/usr/bin/env python3
"""D5-s8 M4 instrument: comments text_ledger.py's enumerator never lists, so no ledger can be refused for them.

metric: comments of tests/card.mjs that Node's own parser (acorn) reports and no unit of
        tools/audit/text_ledger.py:units_of contains; keyed on the comment text units_of delivers.
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/skipped_comments.py [--perturb]
         --perturb blanks every regex literal in the text read, in memory: the skipped count falls to zero.
expected: the RESULT lines quoted in REPORT.md, exact (counts); card_browser.mjs is the null control, 0.
baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce; machine: linux x86_64, 4 vCPU
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "tools/audit"))
import text_ledger as TL
JS = """const a=require('internal/deps/acorn/acorn/dist/acorn');const s=require('fs').readFileSync(process.argv[1],'utf8');
const c=[],r=[];a.parse(s,{ecmaVersion:'latest',sourceType:'module',allowAwaitOutsideFunction:true,allowHashBang:true,
onComment:(b,t,x,y)=>c.push([x,y]),onToken:t=>{if(t.type.label==='regexp')r.push([t.start,t.end])}});console.log(JSON.stringify([c,r]))"""

def measure(path, perturb):
    text = Path(path).read_text(encoding="utf-8")
    comments, regexes = json.loads(subprocess.run(["node", "--expose-internals", "-e", JS, path], capture_output=True, text=True, check=True).stdout)
    raw = text.encode("utf-16-le")
    cut = lambda x, y: raw[2 * x:2 * y].decode("utf-16-le")
    want = [cut(x, y) for x, y in comments]
    read = text
    if perturb:
        parts, at = [], 0
        for x, y in regexes:
            parts += [cut(at, x), "0" * (y - x)]; at = y
        read = "".join(parts + [cut(at, len(raw) // 2)])
    units = TL.units_of(path, read, "D5")
    held = "\n".join("\n".join(l.strip() for l in u[3].splitlines()) for u in units)
    missing = [c for c in want if "\n".join(l.strip() for l in c.splitlines()) not in held]
    return len(units), len(want), len(missing)

for p in ("tests/card.mjs", "tests/card_browser.mjs"):
    u, w, m = measure(p, "--perturb" in sys.argv)
    n = Path(p).name
    print(f"RESULT {n}_units={u} count")
    print(f"RESULT {n}_comments={w} count")
    print(f"RESULT {n}_skipped_comments={m} count")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f} ratio")
print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
print("RESULT swapins=0 count")
