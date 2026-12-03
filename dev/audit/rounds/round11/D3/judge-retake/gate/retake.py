#!/usr/bin/env python3
# Metric: full-gate verdict of one D3 wave mutant against this box's own null -- KILLED (run.sh
#   exits non-zero and names a failing script the null did not fail, or more failing checks in one),
#   SURVIVED (exit 0), RED-AS-NULL (red, nothing beyond the null).
# Command: python3 dev/audit/rounds/round11/D3/judge-retake/gate/retake.py --tree <worktree at BASE> null
#          python3 dev/audit/rounds/round11/D3/judge-retake/gate/retake.py --tree <worktree at BASE> run --key <key>
# Expected: null -> gate_rc=0 (the carry's precondition: a green null); a mutant -> one verdict line.
# Baseline: 92d38ecb640bd462f2e19c0814d0f0b7df1ee692, an unstripped `git worktree` of it (no D3 evidence
#   copied in: an untracked file under dev/ is read by harness_headers.py and entities.py).
# Instrumented symbol: the production line mutants/<key>.json names (file:line old->new), taken verbatim
#   from the wave's own gate record s1/wave/<box>/gates/<key>.json at handoff/audit-r11-verify-D3W 4bf6706bf7.
# Perturbation: the one-line mutant edit; null control: a trailing comment on tariff.py, as the wave's
#   fullgate.py null (s1/fullgate.py), whose gate it reproduces: same command, same lease, same parse.
# Writes null.{json,log} beside this file and each key's <key>.{json,log} into ../gates/, the shared
#   record the other seat on this topic writes with s1/fullgate.py (same command, same parse).
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, re, subprocess, sys, time
from pathlib import Path

BASE = "92d38ecb640bd462f2e19c0814d0f0b7df1ee692"
HERE = Path(__file__).resolve().parent
LABEL = "D3-judge-retake"
GATES = HERE.parent / "gates"
CMD = "GATE_SCOPE=full GOLDEN_MODE=drift GOLDEN_REF=%s GATE_JOBS=1 ./tests/run.sh" % BASE


def sh(root, *a, check=True):
    return subprocess.run(a, cwd=root, check=check, text=True, capture_output=True)


def apply(root, m):
    p = root / m["file"]
    lines = p.read_text().split("\n")
    i = int(m["line"]) - 1
    if lines[i] != m["old"]:
        raise SystemExit(f"REFUSE {m['file']}:{m['line']} is {lines[i]!r}, not {m['old']!r}")
    lines[i] = m["new"]
    p.write_text("\n".join(lines))


def parse(text):
    failed = sorted(set(re.findall(r"^>>> (?:FAILED|ENDED BEFORE ITS SUMMARY): ([^\n(]+?)\s*(?:\(|$)", text, re.M)))
    summary = [ln for ln in text.splitlines() if re.search(r"TEST SCRIPT\(S\)|ALL TEST SCRIPTS PASSED", ln)]
    fails, cur = {}, None
    for ln in text.splitlines():
        mm = re.match(r"^#{10} (.+?) #{10}$", ln)
        if mm:
            cur = mm.group(1)
            continue
        sm = re.match(r"^\s*(\d+) of \d+ .*FAILED", ln) if cur else None
        if sm:
            fails[cur] = max(fails.get(cur, 0), int(sm.group(1)))
    return failed, fails, summary[-1:]


def gate(root, key, mutant):
    if sh(root, "git", "rev-parse", "HEAD").stdout.strip() != BASE:
        raise SystemExit("REFUSE worktree HEAD is not the baseline")
    if sh(root, "git", "status", "--porcelain", "--untracked-files=all").stdout.strip():
        raise SystemExit("REFUSE worktree is not clean")
    if mutant is None:
        files = ["custom_components/heatpump_optimizer/tariff.py"]
        p = root / files[0]
        p.write_text(p.read_text() + "# D3 judge re-take null-control marker\n")
        msg = "D3 judge re-take null control (comment-only marker)"
    else:
        apply(root, mutant)
        files = [mutant["file"]]
        msg = f"D3 judge re-take mutant {key} {mutant['file']}:{mutant['line']}"
    sh(root, "git", "commit", "-q", "-m", msg, "--", *files)
    sh(root, "python3", "tests/gate_lock.py", "take", "--label", LABEL, "--lease-seconds", "43200",
       "--owner-pid", str(os.getpid()))
    env = dict(os.environ, GATE_SCOPE="full", GOLDEN_MODE="drift", GOLDEN_REF=BASE, GATE_JOBS="1",
               HPO_GATE_LOCK_LABEL=LABEL)
    log = (HERE if key == "null" else GATES) / f"{key}.log"
    l0, t0, c0 = round(os.getloadavg()[0], 2), time.time(), os.times()
    try:
        with open(log, "w") as fh:
            rc = subprocess.run(["./tests/run.sh"], cwd=root, env=env, stdout=fh, stderr=subprocess.STDOUT).returncode
    finally:
        wall, c1, l1 = time.time() - t0, os.times(), round(os.getloadavg()[0], 2)
        sh(root, "git", "reset", "-q", "--hard", BASE)
        sh(root, "python3", "tests/gate_lock.py", "release", "--label", LABEL, check=False)
    failed, fails, summary = parse(log.read_text(errors="replace"))
    return {"key": key, "mutant": mutant, "gate_rc": rc, "failed_scripts": failed, "fail_lines": fails,
            "summary": summary, "wall_s": round(wall, 1),
            "child_cpu_s": round((c1.children_user + c1.children_system) - (c0.children_user + c0.children_system), 1),
            "load1_start": l0, "load1_end": l1, "baseline": BASE, "command": CMD}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("cmd", choices=["run", "null"])
    ap.add_argument("--key")
    a = ap.parse_args()
    root = Path(a.tree).resolve()
    if a.cmd == "null":
        rec = gate(root, "null", None)
        (HERE / "null.json").write_text(json.dumps(rec, indent=1) + "\n")
        print(f"VERDICT null gate_rc={rec['gate_rc']} failed={','.join(rec['failed_scripts'])}")
        return 0
    null = json.loads((HERE / "null.json").read_text())
    if null["gate_rc"] != 0:
        raise SystemExit("REFUSE the null is red: the carry's precondition is a green null")
    m = json.loads((HERE / "mutants" / f"{a.key}.json").read_text())
    rec = gate(root, a.key, m)
    nf = null.get("fail_lines", {})
    more = sorted(c for c, n in rec["fail_lines"].items() if n > nf.get(c, 0))
    new = sorted(set(rec["failed_scripts"]) - set(null["failed_scripts"]) | set(more))
    rec["killed_by"] = new
    rec["verdict"] = "KILLED" if (rec["gate_rc"] != 0 and new) else ("SURVIVED" if rec["gate_rc"] == 0 else "RED-AS-NULL")
    (GATES / f"{a.key}.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(f"VERDICT {a.key} {rec['verdict']} {','.join(new)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
