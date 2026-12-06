Fix review: merge 6b89086300e84f38d0a83b1767a189dad6eab6e7

bus-nonce: fd12620fb9f83494336808984360ee5f

Round 1 (first review, full scope). The diff is test-only: one new `R11-MUTPIN-legionella` section in `tests/guard_pins.py`, ten `killed_by` ledger rows for `legionella.py`, and one delivery row. No `custom_components/`, `www/`, golden, claim, budget, `VERSION`, manifest or release-notes path is touched.

## Evidence

- RESULT mutation proof (step 1), at the head: `mutant_run.py --spec ev/spec-guard_pins.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'` gives NULL SURVIVED and KILLED for all seven of 20ba716f, 44ac87d4, 667a5f81, bb4d484e, dc140971, d21ebba6 and 6a65d5f8 (ev/head-guard_pins-mutants.txt). The spec is built from the ledger rows' own `old` and mutated text.
- RESULT failure reason: each of the seven, applied alone to a copy of the head, fails exactly one check, its own named `R11-MUTPIN-legionella <id> ...` check (`1 of 458 GUARD PIN CHECKS FAILED`), matching each ledger row's `failing only` text (ev/head-guard_pins-fail-names.txt).
- RESULT both ends (step 3 and step 14): the same spec at the merge base f6ac703681 leaves all seven SURVIVED (ev/base-guard_pins-mutants.txt). With the new section absent, the kills are gone, so the ledger movement comes from the new checks and not from the instrument.
- RESULT drained pins: `tests/finite_boundary.py` kills 20cf814b BOOLOP and 7873d025 GUARD_OFF at the head, with NULL surviving (ev/head-finite_boundary-mutants.txt). I did not re-derive the a193348e RETURN_DEL kill in `tests/features.py` here. The unmutated `features.py` baseline alone ran for more than 16 minutes on this host, so I stopped it. That row is the mutpin box's drain measurement, which the body cites, and CI's `tests / mutation` is green at this head. `tests/features.py:869` reads `due_in_hours()` directly. I cite this figure; I did not re-take it.
- RESULT null control: the unmutated head prints `ALL 458 GUARD PIN CHECKS PASSED`, and all 14 new checks are `ok`, including the seven null rows (ev/head-guard_pins-clean.txt).
- RESULT figures (step 8), re-derived by the body's own rule, `mutation_table.py --list <OP> | grep -c '^  UNPINNED .../legionella.py:'`:
  - At the base: CMP_BOUND 5, GUARD_OFF 2, CLAMP_DROP 1, RETURN_DEL 1, BOOLOP 1, RAISE_DEL 0 and CONST 0, for 10 in total.
  - At the head: 0 for every operator.
  - Survivor-register rows for legionella.py: 0 at both ends (ev/unpinned-figures.txt).
  - These match the body.
- RESULT scope and structure: `closure.py select --diff f6ac703681` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`, and `structure.py` prints `STRUCTURE RATCHET PASSED` (ev/structure-closure.txt).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt).
- RESULT merge with main (step 13): `git merge-tree --write-tree origin/main <head>` exits 0 with no conflict (ev/merge-tree.txt).
- RESULT CI: `merge_train.py classify 6b89086300e84f38d0a83b1767a189dad6eab6e7 --pr 4134` prints `GREEN 6b89086300e84f38d0a83b1767a189dad6eab6e7 pending: none red: none` (ev/classify.txt). There is no red, so no `## Red checks` answer is owed.
- Step 5: `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched. No golden or claim file moved, so step 4 has nothing to compare.
- Step 6 and D12 (owner order): the diff changes no `custom_components/` or `www/` line, so the D12 combination matrix is not owed. The class is the base's UNPINNED legionella.py sites, and the body's enumeration rule returns 0 at the head.
- Step 7: the body's measurement commit is c5beae7e4a. It differs from the head 6b89086300 only by the delivery row (`git diff --stat c5beae7e4a 6b89086300 -- custom_components tests` is empty). I measured at 6b89086300.
- The 20ba716f CLAMP_DROP pin works by patching `DHW_LEGIONELLA_HOLD_MINUTES` to 120 for that check. At the shipped 20-minute hold the cap is not observable, because `hold_minutes` is neither persisted nor published. The body discloses this, and the pin holds the cap's stated contract wherever the cap decides anything.
- Steps 9 and 10: the finder's harness is the mutation table's UNPINNED listing, which is committed, and I re-ran it at both ends. The forward-carry is `none`, and this PR leaves no residue to carry.

## Findings

none
