Fix review: merge d57bf754fcf080ce8a8ca60c53717dbe3af79f83

bus-nonce: a39b82f73b57129decaf1727534e46ef

pending-ci: gate

This head is 0bab94530b21 put on the branch by a merge commit over the blocked 6dd7579000d7. Its tree is the same, byte for byte, as the tree of 0bab94530b21, which I reviewed; every result below is of that tree.

A delta from 6dd7579000d7, which I blocked (`probe/rev-4887-d9b98848`). The block is resolved. Nothing blocks on code, tests or harness.

## The repair

One commit, one file. `scan_c_like` in `tools/audit/text_ledger.py` counts each newline once again: main's lines are kept and this branch's second count is gone. Both sides' self-test rows stay. Against main d46b45d39808 this pull request now only adds test rows to that file.

| `text_ledger.py` of | `--self-test` | misplaced comment units of 6612 |
|---|---|---|
| 6dd7579000d7, blocked | 23 checks, 2 failed | 2937 |
| 0bab94530b21, same tree as this head | 23 checks, 0 failed | 0 |

The same driver, unchanged, at both heads (`ev/drive_scan.py`). Its null control, a plain string, reads right at both.

## The rest

No other file changed, so these runs of mine at 6dd7579000d7 carry: `agreement.mjs --self-test` 253 of 253, `agreement_py.py --run`, `shell_hazard.py` over all files and its self-test, `selftest_scope.py static` with 0 problems and `policy_lint.mjs`, all rc 0. The budget files equal main's, and the head merges into main without a conflict.

`fold_ledger.py check` gave rc 1 there, with one violation. That is main's own red, which #4904 has repaired on main since.

Not run: `bus.sh --self-test`, `tests/entities.py`, `tests/class_ratchet.py`, the closure derivation, the full gate.

## Notes

- Note: the note of the verdict on a9eca8bb69fc, a `bus.sh` self-test check that failed once in four runs, stands unchanged. Carry: dismissed: already carried by the verdict on a9eca8bb69fc
