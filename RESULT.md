COMPLETE: design/r13-help-page, `design.md`

Job design-r13-help-page. Ground d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc. No production code, no pull request.

- 50 checks for 10 symptoms, table in section 2. 48 have a value in the program today; 2 are wholly new (last commands with their reason, what was refused). 6 pieces of new evidence, section 3.
- Every payload key and function in the table exists at the ground SHA (`spike/verify.py`, output in `spike/output.txt`).
- Cost measured on a solved fixture: about 0.8 ms (medians added) on this host for the parts timed; how the release measurement is made is section 6. No Raspberry Pi was used: factor 5 is the repository's assumption.
- Order and size: seven steps after the removal of the assistant, each at or under about 400 production lines without translation lines, section 7. Line counts are estimates.

Open for the owner or the dispatcher (section 11 and 7):
1. The order says six languages besides English; the tree has five.
2. `fixer.md` does not say whether translation lines count toward its 400.
3. The page is for administrators only.
4. `tests/structure.py` at the ground SHA already refuses two budgets (`functions_cc_over_15`, `module_excess_loc`), before any of this work.
5. The contract's two pages are exceeded, because the order asks for the full table of checks.

Not run: the gate and the body lint (a design note, nothing to merge). `brief_lint.mjs` does not read design notes; paths were checked by a file-exists pass.
