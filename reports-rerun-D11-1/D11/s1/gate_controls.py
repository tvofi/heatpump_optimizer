#!/usr/bin/env python3
"""Metric: verdict-level refusals of the gates that carry no `--self-test` which can be neutered while
every program that names the gate stays exactly as green as before (FAIL lines and exit status equal).

Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/gate_controls.py ARM [...]
  ARM is `null`, a key of ARMS, or `everything` (every arm but structure, plus hand_only.py's planted crashes: green there
  means each is green alone), or `survivors` (uncovered.txt, which classify.py writes). Drivers: tests/entities.py, tests/doc_claims.py, tests/harness_headers.py,
  tests/closure.py selftest, tests/ci_ratchet.py --self-test, tools/policy/check-wave-script.mjs, and the gate itself.
Hooks: the refusal named in ARMS (file:condition). Perturbation: a driver case that feeds the gate the bad
input -> the arm's `new_fails` goes from 0 to >0 (up).
Null control: arm `null` changes nothing; arm `structure` neuters a refusal known to be driven and must report new_fails>0.
Expected: see REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C, refusals as R

ARMS = {  # arm: (file, predicate on the site's (line, kind, test, body))
    "coverage_floor": ("tests/coverage_ratchet.py", lambda s: s[2] in ("raw < floor", "below", "raw_cf < cf_recorded")),
    "coverage_all": ("tests/coverage_ratchet.py", lambda s: s[2] != "malformed"),
    "cycle_lane": ("tests/cycle_lane.py", lambda s: s[2] == "bad"),
    "nightly_status": ("tests/nightly_status.py", lambda s: True),
    "nightly_gate": ("tools/ci/nightly_gate.py", lambda s: True),
    "ha_typing_bump": ("tools/ci/ha_typing_bump.py", lambda s: s[1] == "append" and s[2] != "why"),
    "host_probe": ("tests/host_probe.py", lambda s: "CHECKSUM" in s[2]),
    "setup_outcomes": ("tests/setup_outcomes.py", lambda s: s[1] == "append" and s[3].startswith(("errs", "fails"))),
    "codescan_verdict": ("tools/ci/codescan_wait.py", lambda s: s[2] == "not ok"),
    "prelude_verdict": ("tools/ci/prelude.py", lambda s: s[2] == "why"),
    "gate_title": ("tools/ci/gate.py", lambda s: s[2] == "t is None" and "unreadable title" in s[3]),
    "ci_ratchet_verdict": ("tests/ci_ratchet.py", lambda s: s[2] == "grew" or s[2] == "problems"),
    "plan_audit_verdict": ("tools/audit/seat/plan_audit.py", lambda s: s[2] == "bad" and s[0] > 900),
    "ruleset_cutover": ("tools/ci/ruleset_cutover.py", lambda s: s[2] in ("not same(after, want)", "not same(six(live), six(rollback))", "rc != 0")),
    "structure": ("tests/structure.py", lambda s: True),
}
DRIVERS = {
    "entities": ["python3", "tests/entities.py"], "doc_claims": ["python3", "tests/doc_claims.py"],
    "harness_headers": ["python3", "tests/harness_headers.py"], "closure": ["python3", "tests/closure.py", "selftest"],
    "ci_ratchet": ["python3", "-I", "tests/ci_ratchet.py", "--self-test"], "wave": ["node", "tools/policy/check-wave-script.mjs"],
}


def neuter(root, rel, pick):
    """Neuter every picked site; sites are re-derived after each edit, so spans stay right."""
    p = root / rel; n = 0
    want = [s for s in R.py_sites(p.read_text()) if pick(s)]
    for ln, kind, test, body, _ in want:
        for s in R.py_sites(p.read_text()):
            if s[0] == ln and s[2] == test and s[3] == body:
                p.write_text(s[4]); n += 1; break
    return n


def drive(d, only=None):
    out = {}
    os.environ["PYTHONPATH"] = "tests/hastub"
    order = sorted(DRIVERS, key=lambda k: k == "entities")
    for k in order:
        cmd = DRIVERS[k]
        if only and k not in only:
            continue
        rc, s, o = C.run(d, cmd, limit=7200)
        fails = sorted({re.sub(r"\d+(\.\d+)?", "#", l.strip())[:160] for l in o.splitlines() if re.match(r"\s*(FAIL|not ok|✗|Traceback|\w*Error\b)", l)})
        out[k] = dict(rc=rc, secs=round(s), fails=fails, tail=o[-300:], summary=[l.strip()[:160] for l in o.splitlines() if re.search(r"(ALL|FAILED) \d+.*(PASSED|CHECKS)|\d+ (checks|passed), \d+ failed|self-?test.*(ok|pass)", l, re.I)][-3:])
        print("  driver", k, "rc", rc, "secs", round(s), "fails", len(fails), flush=True)
    return out


def main():
    res = C.HERE / "gate_controls.json"
    for arm in sys.argv[1:]:
        d = C.clone("g_" + arm); subprocess.run(["git", "checkout", "-q", "."], cwd=d, check=True)
        n = 0
        if arm in ("bombs", "everything"):                       # crash the hand-only controls: green means no driver reaches them
            import hand_only as H
            for rel in H.CASES:
                if rel not in H.NULLS:
                    H.plant(d, rel); n += 1
        if arm == "survivors":                   # every judging refusal its own self-test missed, neutered at once
            for l in (C.HERE / "uncovered.txt").read_text().split():
                rel, ln = l.rsplit(":", 1)
                n += neuter(d, rel, lambda s: s[0] == int(ln)) if rel.endswith(".py") else 0
            print("  neutered", n, flush=True)
        # `all` neuters every arm but `structure` in one clone: green there means every arm is green
        for a in ([] if arm in ("null", "bombs", "survivors") else [x for x in ARMS if x not in ("structure", "coverage_floor")] if arm in ("all", "everything") else [arm]):
            rel, pick = ARMS[a]; k = neuter(d, rel, pick); n += k; print("  neutered", a, k, flush=True)
        got = drive(d)
        data = json.loads(res.read_text()) if res.exists() else {}
        data[arm] = dict(sites=n, drivers=got); res.write_text(json.dumps(data, indent=1))
        if "null" in data:
            new = {k: sorted(set(v["fails"]) - set(data["null"]["drivers"][k]["fails"])) + (["rc"] if v["rc"] != data["null"]["drivers"][k]["rc"] else []) for k, v in got.items()}
            print(f"RESULT {arm}_sites={n} count\nRESULT {arm}_new_fails={sum(map(len, new.values()))} count", {k: v[:3] for k, v in new.items() if v}, flush=True)
    C.footer()


if __name__ == "__main__":
    main()
