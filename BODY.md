Lets #4885 pass the policy-docs lane, which grades its head with main's copy of `field_coverage.mjs`.

#4885 gives `tests/structure.py` an owner in `.github/CODEOWNERS`, so the file leaves the derived PINNED set and main's declaration of it reads as a DEAD entry. This change adds the registry's own `pending` key to that one declaration. Until #4885 lands the declaration is graded as before; after it, an absent key prints `pending` instead of refusing. #4885 deletes the declaration, so its merge of main after this one conflicts on this line, and the resolution is the deletion.

No issue is closed. `field_coverage.mjs` is a pinned grader; `.github/CODEOWNERS` names no owner for it.

## Head

`f0694383d8ab1f0cfb9547398012e40c502c6a31` (merge-base `origin/main` = `d92805c868dc0cd558f0b95c643a9781fc9f41a7`, measured `2026-12-23T19:50:13Z`).

## Mutation proof

The line's own revert, main's copy, grading #4885's head `e933983124f4` with `node tools/policy/field_coverage.mjs --only registry`:

```text
  DEAD     registry: DECLARED `pinned tests/structure.py` is no longer in the derived set
RESULT read=3 ignored=0 declared_none=39 blind=0 dead=1 refused=0 runs=0
FIELD COVERAGE REFUSED: a BLIND field, a DEAD entry or a REFUSED run above
```

With this line the same run exits 0 with `dead=0` and prints `pending  registry: DECLARED `pinned tests/structure.py` awaits its check in the derived set`.

## Null control

On main with this line `tests/structure.py` is still unowned and still derived, and the same command answers `declared_none=40 dead=0`, exit 0: the key silences nothing while the check is present. The self-test holds both sides (`a pending DECLARED key the set yields is graded like any other, not printed pending`).

## Figures

- `node tools/policy/field_coverage.mjs --only registry`: this head `read=3 declared_none=40 blind=0 dead=0 refused=0`; #4885's head graded by main's copy `dead=1`, by this copy `dead=0`.
- `node tools/policy/field_coverage.mjs --self-test`: `FIELD COVERAGE SELF-TEST ok`.
- `tests/entities.py`, the one script `tests/closure.py select` names: `ALL 3259 ENTITY CHECKS PASSED`.

## Red checks

`none`

## Forward-carry

n/a: #4885 deletes this declaration when it lands.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
