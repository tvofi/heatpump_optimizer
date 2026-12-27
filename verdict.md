Fix review: merge ceb0be114a5c7f3bb9721054276f210c92d97266

Fast delta review of PR #4954 (`fix/r12-batch-tools-3`) from `24577600396957320f4ee8c00bdc6c3d5ec64cab` to `ceb0be114a5c7f3bb9721054276f210c92d97266` (`refs/heads/handoff/r12-fix-pr4954-barrier`):

- `git diff 24577600396957320f4ee8c00bdc6c3d5ec64cab..ceb0be114a5c7f3bb9721054276f210c92d97266`: 1 file changed (`tests/coverage_ratchet.py`, 2 insertions, 2 deletions on lines 193-194). 0 production files, 0 budget files, 0 version files changed.
- `tests/coverage_ratchet.py` `cap_problem` docstring matches `tests/structure.py` character-for-character (`RAW_BLOCK_MATCH_STRUCT_VS_COVRATCHET: True`), and AST `ast.get_docstring` matches across `tests/structure.py`, `tests/mutation_table.py`, `tests/coverage_ratchet.py`, and `tests/typing_ruler.py` (`ALL_EQUAL: True`).
- `python3 -m py_compile tests/coverage_ratchet.py`: exit 0.
- `python3 tests/coverage_ratchet.py`: exit 0 (`COVERAGE RATCHET PASSED`, pragmas 10 <= 10, coverage skipped without `--coverage`).
