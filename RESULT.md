Fix done: fe00529166531c6a13379fa2a11ebad5cd8905b5

On refs/heads/handoff-wip/r13-hotfix-two-floor-valve. Pull request 5792 holds 99502b7ddf, which is red on tests/doc_claims.py: a docstring sentence over 40 words in the new test. The one commit after it repairs that and touches nothing else. **Join fe00529166.**

- Cause: the steady house the saving is measured from combined one value per emitter circuit (3 or more) with one per floor (2).
- Process state: (c), followed without the intended result. Several emitters a floor and the move of two floors onto the zone-group balance each had checks; no check solved a house with both.
- Since: 12.0.0. 11.3.4 and 11.3.5 plan the same house. First bad merge 3e0d92eee2 (#5033).
- Hit: two floors, a mixing valve mode other than none, two or more emitters on at least one floor.
- Cost test: the detector costs about 6 s in tests/features_model.py, which the gate already runs. Built here.
- Null control: 68 houses, 44 planned before and 68 after, 0 of the 44 moved by a bit.
- Mutants: 28 of 29 killed, the last changes nothing. The six new sites are pinned.
- Gate at 99502b7ddf, scoped, 41 scripts: 3 red. tests/doc_claims.py is repaired and passes at the head. tests/golden.py (strict mode) and tests/typing_ruler.py give the same red output at the base; golden in drift mode passes, 57 scenarios unmoved.
- After the last commit only tests/doc_claims.py and the three new checks ran again, not the whole gate.
- The finder's harness, 51 installs: two kinds on a floor without a plan 20 of 30 before, 0 of 30 after; the 31 planned in both are equal.
- The body lint ran without the red history, which a box does not read (UNCHECKED).
