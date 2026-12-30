#!/usr/bin/env bash
# retarget.sh: the 50 branches the round 12 roster on main names bare and the closeout would delete, each pointed at its archive tag.
# NOT RUN on any branch; tried on a copy only. Made from `closeout.py` (dry) at main dfbf802919 and roster 073e388475.
# Run it in a checkout of the branch that lands the roster on main, last of all roster edits, then commit the one file.
# The tag need not exist yet: closeout.py's refs step makes archive/<branch> at the branch's tip before it deletes the branch.
# A name is replaced only as a whole word, so handoff/r12-batch-b does not touch handoff/r12-batch-b-x.
set -euo pipefail
F=${1:-dev/programme/rosters/wave-r12-groups.json}
at() { # <branch> <archive tag> <tip when listed>
  python3 - "$F" "$1" "$2" <<'P'
import re, sys
f, old, new = sys.argv[1:]
s = open(f, encoding="utf-8").read()
s, n = re.subn(r"(?<![\w./-])" + re.escape(old) + r"(?![A-Za-z0-9_]|[./-]+[A-Za-z0-9_])", new, s)
open(f, "w", encoding="utf-8").write(s)
print(f"{n:3} {old}")
P
}
at handoff/eval-coverage-read-r2 archive/handoff/eval-coverage-read-r2 a6e7e8371f  # 1 place
at handoff/gov-inherited-red archive/handoff/gov-inherited-red 35456b78f3  # 1 place
at handoff/gov-ledger-tools archive/handoff/gov-ledger-tools 326e712f4c  # 1 place
at handoff/gov-metrics-r2 archive/handoff/gov-metrics-r2 13639a74de  # 1 place
at handoff/gov-scan-coverage archive/handoff/gov-scan-coverage fedb7f04fa  # 1 place
at handoff/gov-selftest-seat archive/handoff/gov-selftest-seat 7e9b187206  # 1 place
at handoff/owner-batch-builder archive/handoff/owner-batch-builder 3bd8e73bb3  # 1 place
at handoff/r12-archscore-c15-memo archive/handoff/r12-archscore-c15-memo 40ec1fc4a6  # 2 places
at handoff/r12-batch-b archive/handoff/r12-batch-b 663c82dd84  # 2 places
at handoff/r12-card-batch archive/handoff/r12-card-batch 2dd2457ef4  # 2 places
at handoff/r12-combi-layered-p0-text archive/handoff/r12-combi-layered-p0-text 9a4a86d05f  # 1 place
at handoff/r12-evaluation archive/handoff/r12-evaluation 15632f0f71  # 32 places
at handoff/r12-fix-act-wrong-first archive/handoff/r12-fix-act-wrong-first 3e7dd8f4b7  # 1 place
at handoff/r12-fix-actuation-feedback-p1 archive/handoff/r12-fix-actuation-feedback-p1 d3cb080479  # 1 place
at handoff/r12-fix-actuation-lifecycle archive/handoff/r12-fix-actuation-lifecycle 33b5aef4a5  # 1 place
at handoff/r12-fix-actuation-release-f archive/handoff/r12-fix-actuation-release-f 15307de952  # 1 place
at handoff/r12-fix-actuation-step-m1 archive/handoff/r12-fix-actuation-step-m1 3fc2b8a5dd  # 1 place
at handoff/r12-fix-config-validation-p2 archive/handoff/r12-fix-config-validation-p2 81c6c8d967  # 1 place
at handoff/r12-fix-cycle-lifecycle archive/handoff/r12-fix-cycle-lifecycle 99b7ade141  # 1 place
at handoff/r12-fix-entry-config-f-r2 archive/handoff/r12-fix-entry-config-f-r2 12d93629de  # 1 place
at handoff/r12-fix-eval-regret-installs-f archive/handoff/r12-fix-eval-regret-installs-f 0eccfb377e  # 1 place
at handoff/r12-fix-harn-d15-replay-r2 archive/handoff/r12-fix-harn-d15-replay-r2 5bb746c105  # 1 place
at handoff/r12-fix-inputs-freshness-f archive/handoff/r12-fix-inputs-freshness-f e586a2f4d4  # 1 place
at handoff/r12-fix-learners-admission-f-r2 archive/handoff/r12-fix-learners-admission-f-r2 ab86d4493b  # 1 place
at handoff/r12-fix-learners-sysid-f archive/handoff/r12-fix-learners-sysid-f 4549481ee7  # 1 place
at handoff/r12-fix-m1-input-boundary archive/handoff/r12-fix-m1-input-boundary f07477bfd7  # 1 place
at handoff/r12-fix-m2-p2 archive/handoff/r12-fix-m2-p2 274e7467c4  # 1 place
at handoff/r12-fix-m2-p5 archive/handoff/r12-fix-m2-p5 9d94d8cf0c  # 1 place
at handoff/r12-fix-m3-duplication archive/handoff/r12-fix-m3-duplication 6f7ec1d16a  # 1 place
at handoff/r12-fix-modes-f-r3 archive/handoff/r12-fix-modes-f-r3 f446439774  # 1 place
at handoff/r12-fix-money-settlement archive/handoff/r12-fix-money-settlement 4a90d7e9fd  # 1 place
at handoff/r12-fix-money-tariff-f archive/handoff/r12-fix-money-tariff-f d95f382e9e  # 1 place
at handoff/r12-fix-nzone-learner-p2 archive/handoff/r12-fix-nzone-learner-p2 f988e0f2ec  # 1 place
at handoff/r12-fix-nzone-physics-r2 archive/handoff/r12-fix-nzone-physics-r2 8a9f83efdd  # 1 place
at handoff/r12-fix-nzone-solver archive/handoff/r12-fix-nzone-solver 8c4cc0581d  # 1 place
at handoff/r12-fix-services-repairs-f-r3 archive/handoff/r12-fix-services-repairs-f-r3 307e469a09  # 1 place
at handoff/r12-fix-solver-dhw-legs-r2 archive/handoff/r12-fix-solver-dhw-legs-r2 a83ac26029  # 1 place
at handoff/r12-fix-test-gates-f archive/handoff/r12-fix-test-gates-f 41b7402ce6  # 1 place
at handoff/r12-gov-selftest-policy archive/handoff/r12-gov-selftest-policy e60a7d78d3  # 1 place
at handoff/r12-instr-stale-step-precision archive/handoff/r12-instr-stale-step-precision e782516aba  # 1 place
at handoff/r12-merge2-regret-installs archive/handoff/r12-merge2-regret-installs c93e036913  # 1 place
at handoff/r12-merge8-nzone archive/handoff/r12-merge8-nzone 875864e07b  # 1 place
at handoff/r12-move-m4-options-schema-r2 archive/handoff/r12-move-m4-options-schema-r2 3fa3a388d7  # 1 place
at handoff/r12-move-m4-options-schema-r3 archive/handoff/r12-move-m4-options-schema-r3 d802c2075e  # 1 place
at handoff/r12-outside-learn-freeze archive/handoff/r12-outside-learn-freeze 72f45c7790  # 1 place
at handoff/r12-outside-why-now archive/handoff/r12-outside-why-now 9a1f74428c  # 1 place
at handoff/r12-seam-test-barriers-r4 archive/handoff/r12-seam-test-barriers-r4 7ed69ac456  # 1 place
at handoff/r12-simplify-p04 archive/handoff/r12-simplify-p04 90ed982629  # 1 place
at handoff/seam-structure-counters-f archive/handoff/seam-structure-counters-f cdd6d94230  # 1 place
at handoff/text-tools-stable-r2 archive/handoff/text-tools-stable-r2 c49d43d021  # 1 place
python3 -c "import json, sys; json.load(open(sys.argv[1]))" "$F" && echo "roster parses"
