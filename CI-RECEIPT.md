PR: #4951
Head: f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf
Main: 5316ce35843dce194572cc44c6ccf5796ab4b40a
Status: FAIL
Gate-Status: FAIL
Gate-Checks: tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / mutation
bus-nonce: f8c4c917
Failed-Checks: tests / mutation
Mutation-Check: mutation_table.py --base 4b559714ef6ed1d2aa1876036241ed89a947bfb3 FAIL

## Scoped Checks

- `PYTHONPATH=tests/hastub python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`; 115 counting rules hold, 25 ratchet metrics ok vs `4b559714ef6e`) -> `logs/structure.log`
- `python3 tests/closure.py no-copies`: exit 0 (`closure: no test file defines a symbol production also defines`) -> `logs/closure.log`
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 4b559714ef6ed1d2aa1876036241ed89a947bfb3 --max 0`: exit 1 (`MUTATION TABLE REFUSED -- 805 unpinned site(s) against 247 at the ratchet base 4b559714ef6ed1d2aa1876036241ed89a947bfb3, 564 of them added by this diff.`) -> `logs/mutation.log`

## Context

- Target branch: `refs/heads/handoff/r12-pr4951-r4-on-4970r9`
- Merge base (`git merge-base origin/main HEAD`): `4b559714ef6ed1d2aa1876036241ed89a947bfb3`
- Note: `tests / fast (3.14, 1/4..4/4)` listed in `Gate-Checks` were not executed in this scoped receipt; only the three scoped checks above were run.
