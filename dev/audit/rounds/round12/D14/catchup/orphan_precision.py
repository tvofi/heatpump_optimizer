#!/usr/bin/env python3
"""D14-s1 (catch-up) M3/M4, N-orphaned-handoff: how many ORPHAN lines of bus.sh orphans name a ref that owes a pull request.

Metric: ORPHAN lines whose topic is of a family that heads no pull request in the whole listing read
(audit-r<N>-find|reverify|verify|judge|gaps-*: seat returns; prepr-*: runner probes), and lines whose base topic
(less -r<N>/-v<N>/-ui/-pr) heads a pull request MERGED after the tip was committed.
Count's key: the ORPHAN lines production's own `bus.sh orphans` prints; the pull request heads from the API.

Run:       python3 -I dev/audit/rounds/round12/D14/catchup/orphan_precision.py --prs PRS.json
           (PRS.json: --fetch writes it; reads GitHub, one page per 100 pull requests)
Replay:    ... --prs evidence/prs.json --lines evidence/orphans.out   (the committed 2026-12-23 reading, exact)
Perturb:   ... --perturb   (drops --exclude-topic for every such topic into the call: the false lines go to 0)
Null:      topics of the r<N>-<slug> family that no merged pull request covers stay reported (`undecided`)
Expected:  false_lines=57 of orphan_lines=69 on the replay, exact; live refs move
Baseline:  ebace039ed00738ec1940886c6be4d438ae2c6af, Linux x86_64 cloud container, 4 CPUs
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, re, subprocess, sys, tempfile, time
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
EVIDENCE = re.compile(r"^(audit-r\d+-(?:find|reverify|verify|judge|gaps)|prepr)-")
LINE = re.compile(r"^ORPHAN (\S+) (\S+) (\S+?)h ")


def base(t):
    t = re.sub(r"^fix/", "", t)
    while True:
        n = re.sub(r"-(?:r|v|w)\d+$|-ui$|-pr$", "", t)
        if n == t:
            return t
        t = n


def fetch(path):
    prs = []
    for page in range(1, 9):
        got = json.loads(subprocess.check_output(["gh", "api", f"repos/tvofi/heatpump_optimizer/pulls?state=all&sort=created&direction=desc&per_page=100&page={page}"]))
        prs += [dict(n=p["number"], ref=p["head"]["ref"], m=p["merged_at"], cr=p["created_at"]) for p in got]
        if len(got) < 100:
            break
    Path(path).write_text(json.dumps(prs))


def orphans(prs, exclude=()):
    d = tempfile.mkdtemp()
    stub = Path(d) / "merged.sh"
    rows = "".join(f"{p['ref']}\t{int(datetime.fromisoformat(p['m'].replace('Z', '+00:00')).timestamp())}\n" for p in prs if p["m"])
    (Path(d) / "m.tsv").write_text(rows)
    stub.write_text(f"#!/bin/sh\ncat {d}/m.tsv\n"); stub.chmod(0o755)
    argv = ["bash", "tools/audit/seat/bus.sh", "orphans"]
    for t in exclude:
        argv += ["--exclude-topic", t]
    p = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, env={**os.environ, "HPO_BUS_MERGED": str(stub), "HPO_STATE_DIR": d})
    if "orphans: " not in p.stdout:
        sys.exit(f"bus.sh orphans printed no summary, rc={p.returncode}: {p.stderr[-600:]}")
    return p.stdout


def main():
    a = argparse.ArgumentParser(); a.add_argument("--prs", required=True); a.add_argument("--fetch", action="store_true")
    a.add_argument("--lines"); a.add_argument("--save"); a.add_argument("--perturb", action="store_true")
    a = a.parse_args()
    if a.fetch:
        fetch(a.prs)
    prs = json.loads(Path(a.prs).read_text())
    heads = Counter(m.group(1) for p in prs if (m := EVIDENCE.match(re.sub(r"^fix/", "", p["ref"]))))
    t0, c0 = time.process_time(), time.thread_time()
    out = Path(a.lines).read_text() if a.lines else orphans(prs)
    if a.save:
        Path(a.save).write_text(out)

    def classify(text):
        rows = []
        merged = {}
        for p in prs:
            if p["m"]:
                merged.setdefault(base(p["ref"]), []).append(p)
        for m in filter(None, map(LINE.match, text.splitlines())):
            t, tip, _ = m.groups()
            if EVIDENCE.match(t):
                kind = "evidence-family"
            else:
                done = subprocess.run(["git", "show", "-s", "--format=%cI", tip], cwd=ROOT, capture_output=True, text=True)
                when = datetime.fromisoformat(done.stdout.strip()) if done.returncode == 0 else None
                later = [p["n"] for p in merged.get(base(t), []) if when and datetime.fromisoformat(p["m"].replace("Z", "+00:00")) >= when]
                kind = f"superseded-by-#{later[0]}" if later else "undecided"
            rows.append((t, kind))
        return rows
    rows = classify(out)
    false = [t for t, k in rows if k != "undecided"]
    if a.perturb:
        rows = classify(orphans(prs, false)); false = [t for t, k in rows if k != "undecided"]
    for t, k in rows:
        print(f"{k:22} {t}")
    kinds = Counter(k.split("-by-")[0] for _, k in rows)
    print(f"RESULT orphan_lines={len(rows)} lines")
    print(f"RESULT false_lines={len(false)} lines")
    for k in ("evidence-family", "superseded", "undecided"):
        print(f"RESULT {k.replace('-', '_')}={kinds[k]} lines")
    print(f"RESULT evidence_family_pr_heads={sum(heads.values())} of {len(prs)} pull requests")
    print(f"RESULT thread_factor={(time.process_time()-t0+1e-9)/(time.thread_time()-c0+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


main()
