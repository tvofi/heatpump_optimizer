Fix review: merge 0279b5fcaf6012156a0341496c060f871e64d582

bus-nonce: b04ac1beed5bdd72514276e5d7601163
Round 3 of this review, delta only, redirected by inbox command 1. The authored delta is 8093cbad2f1ec075301d4c07fe4e84fe2bdbc4e2, on top of 91866486 (the merge of 50d311e2). 0279b5fc's files under review are identical to 8093cbad's, and against the merge base the pull request changes three files.

This replaces the `blocked 50d311e24645f5a6a0e562ab1a787a48b518764a class-open` verdict of round 2, commit 3f2aa0b67281d7e7f58f46e9b7eeba4e7fa35f6a.

## Previous findings

- Round 2, finding 1 (four rebinding shapes dropped and not in the stated residue): resolved in code, all four. Attribute stores, call keywords and every word inside a string or bytes now count, and a name holding `__` is never resolved. The four are planted in `--returning`, which goes from 24 to 30.
  Carry: none, repaired in this pull request
- Round 2, note stale-body: resolved. The body's figures are those of this head.
  Carry: none, repaired in this pull request
- Round 1, eight shapes: still closed at this head.
  Carry: none, repaired in this pull request

## Verified

- `ev/attack.txt`: 43 modules executed, one miss: a name computed at run time (`'_' + 'fail'`), which the docstring and the body state as residue ("one that never spells the name in this one"). Six cases are new this round: executed bytes, an executed f-string, a star import inside a `try`, a loop storing to a module attribute, a lambda parameter, and a control.
- Tree 54, seam list identical to 50d311e2's. Main's enumerator on the same tree reads 56 (209 seams against 207); the only two that leave are `coordinator.py:6032` and `:6108`, the two handlers the body names (`ev/main-enumerator.txt`, `ev/head.txt`).
- `--controls`: null 0, perturb 55, returning 30, star 4, failed=0. `tests/class_ratchet.py N-swallowed-failure`: ok at 54, rc=0.
- Reviewer's 31 mutants of the rule at this head: 31 killed (`ev/mutants.txt`). The fixer's own 32 were not re-run.
- `VERSION`, manifest, release notes, claim files, goldens and product code are untouched, and the record stays 54. The head merges with main without conflict.

## Not blocking

- Note: residue: bytes are read as latin-1, so a helper with a non-ASCII name rebound by executed UTF-8 bytes would not match. By reading, not run.
  Carry: dismissed: no helper in the package has a non-ASCII name
- Note: the body answers code-scanning alert 85 as already on main. This review did not check that alert; the file it names is not in the diff.
  Carry: dismissed: the file it names is not in this diff
- pending-ci: gate. The checks on this head were queued or in progress when read; none had failed.
  Carry: dismissed: every check run on this head has since completed and none failed

RESULT misses=1 (stated residue) cases=43 survivors=0 of 31 count_main_enumerator=56 count_head=54
