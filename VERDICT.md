Fix review: merge 3893be1c682651a0623a5206f6c4b56ebc641ff4

Delta review of `handoff/r12-batch-h-v1131` from prior reviewed head `baae033c6d56` (carried review `b0507b39e0f3` on `probe/pre-batch-h-baae033c-local`) to `3893be1c682651a0623a5206f6c4b56ebc641ff4` (PR body `0aaaeeb470c67198808ad567f524cc132f73b48e`).

## Delta review
- Scope (`git diff --name-only baae033c6d56..3893be1c682651a0623a5206f6c4b56ebc641ff4`): touches only `dev/audit/harnesses/r12_process_view_score.mjs` and `tests/card.mjs`. Zero changes to `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json`.
- Change verification: `tests/card.mjs` extracts `pvTextHits(net, g, svg)` (matching the prior inline SVG text-vs-pipe collision loop) and `dev/audit/harnesses/r12_process_view_score.mjs` drops its duplicate `r2` helper and imports `pvTextHits` via `grab("pvTextHits")`, formatting hits identically as `text ${h.txt} x ${h.from}->${h.to}`.

## Verification at 3893be1c682651a0623a5206f6c4b56ebc641ff4
- `node tools/policy/agreement.mjs --only discovery`: exit 0 (`discovery: 966 governance code files, 3437 distinct grammars, 54 shared by two or more files`; `RESULT divergent=0 unregistered=0 dead=0 refused=0 seconds=66.2`; `AGREEMENT ok`)
- `python3 tools/pr/ci_predict.py --base origin/main --only agreement`: exit 0 (`CI PREDICT: no closures, fast, governance or instrument red predicted against aa618b5ad146 (a data-file read is not seen)`)
- `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`, 115 counting rules hold, zero budget raises)
- `node --check tests/card.mjs` and `node --check dev/audit/harnesses/r12_process_view_score.mjs`: exit 0; `grab("pvTextHits")` evaluates to a function
- `git merge-tree --write-tree origin/main HEAD`: exit 0
