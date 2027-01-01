#!/usr/bin/env python3
"""D14.M5: headroom in the class ratchet admits new seams of a barriered class.
Metric: (a) sum over ratcheted classes of recorded count minus the enumerator's count at the
baseline; (b) new seams planted in a copy of the package that tests/class_ratchet.py accepts (rc 0).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/ratchet_slack.py
Hooks: tests/class_ratchet.py:judge_count through its own command line, on a tree copy.
Null control: the unplanted copy passes with the same counts. Perturbation: re-record each count at
the enumerator's reading (tight record): every planted seam is refused, accepted falls to 0.
Baseline 9b111749abb5; 4-core Linux cloud box. Counts, contention-immune.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
CFG = "dev/audit/config/class_ratchet.json"; PKG = "custom_components/heatpump_optimizer"
rat = json.load(open(CFG))["classes"]
PLANT = {
 "P7": "from datetime import datetime\n\n\ndef planted(a: datetime, b: datetime) -> bool:\n    return a < b\n",
 "P1": "from typing import Any\n\n\ndef planted(raw: Any) -> float | None:\n    try:\n        pos = float(raw[\"position\"])\n    except (KeyError, TypeError, ValueError):\n        return None\n    return pos\n",
}
def gate(t, ids):
    env = {**os.environ, "PYTHONPATH": f"{t}/tests/hastub"}
    p = subprocess.run([sys.executable, "tests/class_ratchet.py", *ids], cwd=t, env=env, capture_output=True, text=True)
    got = {m[1]: (int(m[2]), int(m[3])) for m in re.finditer(r"^(?:ok  |FAIL) (\S+): \S+?=(\d+) (?:at its|below its|above its) recorded (\d+)", p.stdout, re.M)}
    return p.returncode, got, p.stdout
with tempfile.TemporaryDirectory(prefix="d14s2-sl-") as tmp:
    base = Path(tmp)/"base"; base.mkdir(); subprocess.run(f"git archive HEAD | tar x -C {base} && cd {base} && git init -q && git add -A -f && git -c user.name=x -c user.email=x@x commit -qm copy", shell=True, check=True)  # two enumerators list files through git
    ids = sorted(rat); halves = [[c for c in ids if c != "P2"], ["P2"]]
    with ThreadPoolExecutor(2) as ex: res = list(ex.map(lambda h: gate(base, h), halves))
    got = {**res[0][1], **res[1][1]}
    slack = {c: r - g for c, (g, r) in got.items() if r > g}
    print("UNREAD", sorted(set(rat) - set(got)), [l for r in res for l in r[2].splitlines() if l.startswith("FAIL")][:3])
    print("SLACK", json.dumps(slack)); print(f"RESULT base_rc={max(r[0] for r in res)} status\nRESULT classes_read={len(got)} count")
    print(f"RESULT recorded_slack={sum(slack.values())} seams\nRESULT classes_with_slack={len(slack)} count")
    acc = tight = 0
    for c, src in PLANT.items():
        f = base/PKG/"zz_planted.py"; f.write_text(src); rc, g, out = gate(base, [c])
        up = g[c][0] - got[c][0]; acc += rc == 0 and up > 0
        d = json.loads((base/CFG).read_text()); keep = d["classes"][c]["count"]; d["classes"][c]["count"] = got[c][0]
        (base/CFG).write_text(json.dumps(d)); rc2, *_ = gate(base, [c]); tight += rc2 == 0
        d["classes"][c]["count"] = keep; (base/CFG).write_text(json.dumps(d)); f.unlink()
        print(f"PLANT {c}: count {got[c][0]}->{g[c][0]} recorded {g[c][1]} rc={rc}; with a tight record rc={rc2}", [l for l in out.splitlines() if "planted" in l][:2], flush=True)
print(f"RESULT planted_accepted={acc} of {len(PLANT)}\nRESULT perturbed_accepted={tight} of {len(PLANT)}\nRESULT load1={os.getloadavg()[0]:.2f}")
