Fix review: blocked 86ff6a50447dbb8c330605a4a15ddd5b3cded4e2 class-open: a handler that ends without raising is dropped when its helper's name is rebound by a `global` in a method or nested def, a star import, a match capture or an enclosing class's method, or when the helper is a generator by a nested def's default

bus-nonce: df57205bdb555a4268ab4cda33689d09
Round 1 of this review. Handoff review: measured at the handoff tip, which is the body's head; its parent is main's tip.

The count on today's tree is right. The block is on the resolver's domain: the dispatch and the rule's docstring both state that an unresolved name still counts, and eight shapes break that. The package holds none of the name-binding shapes today (`ev/census.txt`), so this is a gap for future code, not a wrong number now.

## Blocking

1. `class-open`: eight modules in `ev/attack.py` were executed. In each, the handler returns without raising and the head drops it (`ev/attack.txt`, misses=8 of 17 cases; three are controls).
   - `module_functions` says "whose name nothing else in the module binds". It misses `global f` with a rebinding inside a method or a nested function, a star import after the def, and a module-level `match` capture (`MatchAs.name` is a string, not a `Name`). `MatchStar`, `MatchMapping.rest` and a module-level `except ... as f` have the same form, by reading.
   - `bound_names` misses a `match` capture in the enclosing function.
   - `main` collects enclosing functions only. A handler in a class body whose class defines a method of that name resolves to the module function (two cases). An assignment in a top-level class body is already caught.
   - `raising_call` looks for `yield` with `walk_no_defs`, which skips a nested def's default expressions. A helper that is a generator by such a default is taken as raising.
   - A repair of about 15 lines closes all eight: `ev/suggested.patch`, results in `ev/suggested.txt` (misses 0; tree 54, null 0, returning 14, perturb 55). It is the reviewer's, offered as evidence. The missed shapes should join `RETURNING_SRC`, with `expect` raised to match.
   Carry: none, repaired in this pull request

## Verified

- Finder's enumerator, parent against head on the same product tree: 56 to 54, seams 209 to 207. Only `coordinator.py:6032` and `:6108` leave. Both call `_fail_update_held`, whose body ends in `_raise_update_failed`.
- `--null` 0, `--perturb` 55, `--returning` 14; `--controls` failed=0; `tests/class_ratchet.py N-swallowed-failure` ok at 54.
- Reviewer's 15 mutants: 14 killed. The survivor drops the `s.orelse` test and is equivalent, because `cannot_end([])` is already False (`ev/mutants.txt`).
- Two files change. `VERSION`, manifest, release notes, claim files, goldens and product code are untouched. The record stays 54.

## Not blocking

- Note: residue: a rebinding from another module (`mod.f = ...`) or through `globals()` is outside what one module's AST can show; the docstring could say so.
  Carry: none, a docstring line in this pull request
- Not run: the full gate, and the pull request's live checks (none matching this head was open when looked up).

RESULT misses=8 cases=17 survivors=1(equivalent) of 15 count_parent=56 count_head=54
