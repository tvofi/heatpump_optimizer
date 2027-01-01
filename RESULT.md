Fix done: 6752fa39441151e440d574f1f1e9e590e5bd1187

Commits on refs/heads/handoff-wip/r13-numpy-typing-2, on top of 4ee90bafc7b884d12eed9d67ecac354da34f4f5d: the eight stale pins deleted, nine new pins added. Test ledger only; no production line and no budget changed, and the tool asked for no lowered budget. No pull request opened.

Review read at the start and again before finishing (request_changes, stale-pins): its one blocking item is the one repaired here.

| check | result |
|---|---|
| mutation_table --scope changed --max 0, at 4ee90baf | rc 1, eight stale dispositions |
| mutation_table --pin-killed, after deleting them | 9 pinned, 0 left unpinned, no survivor |
| mutation_table --scope changed --max 0, at the head | rc 0, 0 unpinned sites |
| tests/structure.py at the head | rc 0 |
| typing_ruler --mypy, main's pins, head and merged with 2c64fe34c450 | 10 of 10 checks pass |
| typing_ruler --mypy, pins of pull request 5056 (numpy 2.6.0), head | 10 of 10 checks pass |
| git merge-tree --write-tree origin/main HEAD | rc 0 |
| prepr.sh BODY.md, code and closure steps skipped | rc 0 |

Box note: the prebuilt typing venv of this box holds homeassistant-stubs 2026.9.3, which tests/requirements-typing.txt does not list. With it typing_ruler reads 29 errors at the base too, and the first pin run ended INCONCLUSIVE. The runs above used venvs installed from the locks with --require-hashes. Any other box using the prebuilt venv would likely read the same.

The red history of main was not read here (boxlint prints it UNCHECKED).
