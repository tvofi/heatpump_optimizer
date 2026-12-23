Fix review: blocked 50d311e24645f5a6a0e562ab1a787a48b518764a class-open: a helper named `_K__f` that class K rebinds with `global __f` is dropped, and so is one rebound by an attribute store, `globals().update(f=...)` or exec of a source string, none of them in the stated residue

Round 2 of this review, delta only: 86ff6a50 to 50d311e2, plus the previous verdict's findings.

The count on today's tree is right, every shape of round 1 is closed, and the package holds none of the shapes below as a rebinding. The block is again on the rule's domain, not on a wrong number. The repair is two expressions and a docstring sentence (`ev/suggested.patch`).

## Blocking

1. `class-open`: the body says a handler is dropped only if its function "is named once in the whole module (any scope, any binding form)" and "everything else counts". Four executed modules break that: the handler returns without raising and the head drops it (`ev/attack.txt`, misses=5 of 37; the fifth, a computed name, is stated residue and is no finding).
   - Mangled store: module function `_K__f`; in a method of class `K`, `global __f; __f = print` rebinds it. `module_functions` refuses only names that start with `__`, the opposite direction.
   - Attribute store: `m._fail = print` where `m` is the module's own namespace. `mentions` skips every `Attribute`, stores included; only reads need skipping.
   - `globals().update(_fail=print)`: `mentions` skips call keywords, and the null fixture needs that. The name is literal and the module is this one, so neither residue category of the docstring holds it.
   - `exec('_fail = print')`: the string is not equal to the name. "A name computed at run time" does not clearly cover it.
   - Suggested repair: refuse any name holding `__`, count attribute stores, and name the keyword and the executed string in the residue sentence. With it the first two are closed and the other two are stated residue; tree 54 with an identical seam list, null 0, perturb 55, returning 24, star 4 (`ev/suggested.txt`). It is the reviewer's, offered as evidence. The first two shapes belong in `RETURNING_SRC`, with `expect` raised to match.
   Carry: none, repaired in this pull request

## Previous findings

- Finding 1 (eight shapes): resolved. All eight count at this head, re-run with the previous harness; only the dropped argument of `cannot_end` was adapted. They are planted in `--returning` and `--star`.
  Carry: none, repaired in this pull request
- Note on residue (another module, `globals()`): partly resolved. The docstring names another module and computed names; the keyword form is item 1.
  Carry: none, repaired in this pull request

## Verified

- Tree 54 at the head, seam list identical to 86ff6a50's. `--controls`: null 0, perturb 55, returning 24, star 4, failed=0. `tests/class_ratchet.py N-swallowed-failure`: ok at 54, rc=0.
- Reviewer's 26 mutants of the rule at this head: 26 killed (`ev/mutants.txt`). The fixer's own 26 were not re-run.
- Two files change in the authored commit; the delivery row came with its parent. `VERSION`, manifest, release notes, claim files, goldens and product code are untouched, and the record stays 54.
- The head merges with main without conflict.

## Not blocking

- Note: stale-body: "Mutation proof", "Null control" and "Figures" still say fourteen. The Head section says its figures replace them.
  Carry: none, this pull request's body
- Pull request head at review time: 91866486665bea8a36c88bb25660f3a5c2dda83d, a merge of this commit whose three files are identical to it.
- pending-ci: gate. The checks on 91866486 were queued when read; 50d311e2 itself has no check runs.

RESULT misses=5 (stated residue 1) cases=37 survivors=0 of 26 count_previous=54 count_head=54
