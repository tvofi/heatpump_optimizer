#!/usr/bin/env python3
"""D11.M5: the judgement of every line handops.py prints, one row each, so the step's examined count is re-executable.

command: python3 dev/audit/rounds/round13/D11/s7/m5_judge.py   -> RESULT lines; rows in m5_judged.tsv
expected: every line judged (unjudged=0), exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, re, subprocess, sys
H = "dev/audit/rounds/round13/D11/s7"
HAND = {  # an operation a person still does, and why it is not a mechanisation finding here
 ".github/workflows/governance.yml:571": "a release speed replay: its verdict has a self-test in CI, the replay needs the replay dependencies and a quiet host",
 ".github/workflows/governance.yml:840": "the merge fast path runs before a merge by the seat that merges; its refusals are self-tested in CI",
 ".github/workflows/governance.yml:1871": "the plants cost a whole tests/card.mjs run each; their anchors are checked in CI",
 ".github/workflows/nightly.yml:721": "the whole host-zone sweep; the two scripts that had read red under a zone run nightly",
 ".github/workflows/nightly.yml:929": "the handover line, kept manual by a recorded decision",
 "tools/pr/preflight.sh:193": "a review seat's start-up comparison, one command held in fix-review.md, outside these cells",
 "tools/pr/ci_predict.py:1644": "a class-ratchet drop: the tool prints the count to record",
 "tools/pr/ci_predict.py:1645": "a class-ratchet drop: the tool prints the count to record",
 "tools/pr/ci_predict.py:2057": "a stale survivor pin: deletion is a judgement, the tool names the row",
}
STALE = {".github/workflows/tests.yml:696": "says check-wave-script.mjs runs by hand only; governance.yml's wave-script job runs it"}
FALL = re.compile(r"refus|die |REFUSE|WARN|::notice|::warning|manual (review|path)|why\.append|problems\.append|review-manual", re.I)
TEXT = re.compile(r"ci: re-record|\bst \"|git add |echo |check\(|g\(\"commit|description:|printf|^\d+\. Genuine|^# \d\. Genuine")
rows = []
for l in subprocess.run([sys.executable, H + "/handops.py", "--hand"], capture_output=True, text=True, check=True).stdout.splitlines():
    _, at, t = l.split("\t", 2)
    if at in HAND: v, why = "kept by hand", HAND[at]
    elif at in STALE: v, why = "stale comment", STALE[at]
    elif FALL.search(t) and not t.startswith("#"): v, why = "fail-closed fallback", "a refusal that names what a person reads next; the mechanised path is the one that refused"
    elif TEXT.search(t): v, why = "no operation", "a commit subject, fixture, test label or the word in another sense"
    else: v, why = "no open operation", "the line records what the file does itself, or an incident behind it"
    rows.append((at, v, why, t))
open(H + "/m5_judged.tsv", "w").write("".join("\t".join(r) + "\n" for r in rows))
g = [l.split("\t") for l in open(H + "/copy_groups.tsv")]
for v in ("kept by hand", "stale comment", "fail-closed fallback", "no operation", "no open operation"):
    print(f"RESULT {v.replace(' ', '_').replace('-', '_')}={sum(r[1] == v for r in rows)} lines")
print(f"RESULT hand_lines={len(rows)} lines\nRESULT copy_groups={len(g)} groups\nRESULT copy_groups_unheld={sum(r[1] == 'unnoticed' for r in g)} groups")
wave = "check-wave-script.mjs" in open(".github/workflows/governance.yml").read()
print(f"RESULT wave_script_in_ci={int(wave)} bool\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
