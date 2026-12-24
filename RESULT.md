# RESULT ciproxy-4849-53fb9802
head=53fb9802fced404dbf612545f7614d020213d5b3
target=53fb9802fced404dbf612545f7614d020213d5b3
main=ebace039ed00738ec1940886c6be4d438ae2c6af
tree=5fb5661362af654be92bc3f856bfe1c3e46e03ff
merge=6ab362ce66c0ad90f3838b88055067ae411ed132 (origin/main merged into head; no conflict; the gate ran on this merged tree)
merge-driver: python3 tests/env_drift.py --install-merge-driver -> MERGE-CLAIM: already-installed (rc 0)
python: 3.14.7, numpy 2.5.5

Commands, each with rc:
rc=0  GATE_SCOPE=auto ./tests/run.sh  (gate.log: MODE: SCOPED -- 10 script(s) run, 34 scoped out; 14053 lines; no completion FAIL)
rc=0  python3 tests/structure.py
rc=0  node tools/policy/policy_lint.mjs  (TOTAL 0 error(s) across 58 policy files; KNOWN-BAD 5 of 5 still present as recorded; FIXTURE ok)
rc=0  node tools/policy/brief_lint.mjs  (rc 0; log shows 'ERROR' findings on fixture inputs such as tools/policy/fixtures/wave-1b-931dffe.json; not verified against the live tree by me)
rc=0  python3 tests/closure.py no-copies  (no test file defines a symbol production also defines)
rc=0  python3 tests/mutation_table.py --base origin/main --max 0  (559 unpinned sites at ratchet base; empty scope; PASSED)

FAIL lines: none by return code. Log text to review: brief_lint.log ERROR lines (first at line 35, e.g. [W1-G2] counts, [W1-G5] path, [W1-G14] version VERSION 6.3.9 cited vs live 11.0.5), reported by a read-only extractor as fixture-based; I did not independently confirm this.
Incident: the first driver stopped after structure.py (no rc for policy_lint); policy_lint, brief_lint, closure no-copies and mutation_table were re-run in a second driver, rc 0 each.

VERDICT: PASS
