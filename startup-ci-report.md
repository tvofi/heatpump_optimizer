# R12 Startup PRs CI Report

Base SHA (`v11.0.0`): `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`

## Merge-Tree Clean Check
All candidate refs were merged against the base SHA using `git merge-tree --write-tree` and exited cleanly with status `0`:
- `plan/r12` (`19d54725f2ef1e3f1dcbcdb7019294dd63e68a5b`): Tree SHA `88b69f3534026ff505f599ab7cdec2ac70abae29` — Exit `0`
- `handoff/r12-evaluation` (`15632f0f71975a2fe9669d28093c2898ea54290e`): Tree SHA `4709006e2a9be5c17b802c8e449866b938ba4d26` — Exit `0`
- `handoff/r12-finder-cut` (`1653a5e63b17c58cac1b52703b826087567c9d8b`): Tree SHA `5f4513e645015e310356f405830d20a5cbd8c320` — Exit `0`
- `handoff/r12-scopes-resplit` (`8c3f66df9c189cf2afea077d52b6abdaf4d5cb29`): Tree SHA `152da4f3f12f6e2dcc5cc273e672b1dda83dfcff` — Exit `0`

## Test Suites & Audits on Base / Merged Trees
- `python3 tests/entities.py`: PASS (Exit `0`)
- `python3 tests/structure.py`: PASS (Exit `0`)
- `node tests/md_tables.mjs`: PASS (Exit `0`)
- `python3 -I tools/audit/seat/plan_phases.py --check dev/programme/round12/phases.json` (evaluated against `plan/r12` content): PASS (Exit `0`)

## Summary
Status: **PASS**
