# R12-FRICTION-CLASS-OPEN: what the merged countermeasures still miss (#3313)

Follows `R11-FRICTION-CLASS-OPEN.md`. Measured at `origin/main` `771c3df737` with
`node tools/policy/policy_lint.mjs --stats --since v11.0.0`: 107 merged pull
requests in four days, 112 `merge` verdicts.

## 1. The count

`class-open` is 3 pull requests, 3 entries: 2.7 per 100 `merge` verdicts, against
16.3 in the second half of round 11. It is still at the threshold of three pull
requests in a week, so #3313 stays open.

| block | what was left open |
|---|---|
| #4830 | the selector returns no class for `class_ratchet.json` itself, and misses `tests/hastub/**` |
| #4834 | quadratic backtracking repaired for some runs, alive on `%` and `[` runs |
| #4872 | a cache key omits the horizon, the thermal parameters and the solve config |

None is an `axis` block; round 11 had 32 of those.

## 2. Cause

One cause in all three: a predicate shipped with a domain narrower than the set its
claim names. A selector's paths, a pattern's characters and a key's fields are each a
set the diff wrote down by hand, and no step compared it with the set that is read.
The merged countermeasures cover other sets: the D12 matrix covers configuration
axes, and `lang_subsets.py` covers language sets.

## 3. Process state

(c): `fixer.md` step 8 already asks for the input domain of a changed predicate, and
each body carried a domain. The step does not say who supplies the members the
author did not think of, so the reviewer did.

## 4. Countermeasure

None is built here. Three blocks of three shapes give no common syntax to scan for,
and the rate fell to a sixth. Refused: a check that a body names a domain, since all
three named one. The next record decides on the key-omission shape (#4872) if it
recurs, because the fields a function reads can be listed mechanically.
