Fix review: merge 5642c5968896904469667c4074ef6b0db3cd7157

Delta review of `handoff/r12-d2-combi-v1133` at `5642c5968896904469667c4074ef6b0db3cd7157` over previously reviewed head `4f1d612c640a2c7253949017b23bd84732645981` (carried review `fc2dc9a9e3a183b10bf5437208007608d419b658` on `origin/probe/pre-d2-combi-v1133-4f1d612c-local`).

## Delta verification (`4f1d612c640a..5642c5968896`)

- Files changed in delta: `tests/closures.json` only (+5 lines adding `custom_components/heatpump_optimizer/published_plan.py` to the 5 under-scoped closures; zero production, test, or version files modified).
- Protected files untouched vs `origin/main`: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `dev/governance/roles/` have empty diffs vs `origin/main`.
- Mergeability vs `origin/main` (`df1b732a1bc4`): `git merge-tree --write-tree origin/main 5642c5968896904469667c4074ef6b0db3cd7157` exited 0 (`4e6b6e9adf8e`).

## Checks (detached worktree at `5642c5968896`)

- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main --only under-scoped`: exit 0 (`CI PREDICT: no closures, fast, governance or instrument red predicted against aa618b5ad146 (a data-file read is not seen)`).
- `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`, 25/25 metrics <= budget).
