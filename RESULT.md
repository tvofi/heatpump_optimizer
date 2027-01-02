# R12-TEXT-comments-tooling (G2) result
Base: `463533c559bff0b71d7bbfaf04ce4f56f1624565`
Code ref: `refs/heads/handoff-wip/r12-text-comments-tooling-agy` @ `92ac94dc1a83c00c4af315f7b0cd9bfe6594b2c9`
Commits (4, each <=40 passages): `289a2c78b5` (35), `6718a5a4d8` (28), `b034262e2b` (31), `92ac94dc1a` (6) -> 78 files, 100 passages.
Bundle exclusion: `refs/heads/handoff-wip/r13-tooling-bundle` does not exist on origin (0 files excluded).
TABLE.tsv: 348 rows (corrected: 79, cut: 1, already true at the base: 63, not reached: 205).
a point for the lead: `#5515` (`D6-s7-15`) and `tools/replay/debug_replay.py` (`D5-k3-134`) were left untouched.
Policy, generated, markdown, YAML, and runtime string-literal items were left untouched.
Summary-only R13 items whose passage list is absent from the issue body and main are marked `not reached`.
AST / comment-only proof: `python3 ast_check.py 463533c559bf HEAD` -> `rc=0` | `Checked 78 file(s): PASS`
`node tools/policy/rules_sync.mjs --check` -> `rc=0` | `RULES-SYNC ok: every generated rule is the generated form of its source`
`node tools/policy/policy_lint.mjs --budgets` -> `rc=0` | `The working band applies to the five aggregate caps only; every per-file cap above is compared exactly. Re-record an aggregate down when it falls more than 500 below its cap, and on any reclassification.`
`PYTHONPATH=tests/hastub python3 tests/closure.py selftest` -> `rc=0` | `ALL 188 closure shrink pins PASSED`
`PYTHONPATH=tests/hastub python3 tests/structure.py` -> `rc=0` | `STRUCTURE RATCHET PASSED`
Not run to completion: `PYTHONPATH=tests/hastub python3 tests/entities.py` (whole run killed by ~590 s wrapper cap, exit `-1`, 0 FAIL lines logged; partial output in `logs/entities_timed_out.log`).
Logs and proof script: `ast_check.py`, `TABLE.tsv`, `logs/`.
