Fix review: merge fedb7f04fae3213cbeea0944badaad4ff467c5d8
pending-ci: gate

First round of the fix review of R12-GOV-scan-coverage, part p1, against design 93919064ff. Base: the tools batch 99585f95dd, which must merge first. Read together with R12-GOV-selftest-seat at 7e9b187206, which merges before this one; this head then needs a rebase, so the verdict carries only if its own diff is unchanged, and otherwise the rebase is read as a delta.

## Merge order

The ruling (orchestrator, 2026-12-25) holds: this diff touches no workflow, so it adds no second `mutant_guard.py --self-test` step. Part p2 must not add one either.

## Measured

| check | base 99585f95dd | head |
|---|---|---|
| finder's `G3_1.sh`, `MODE=mutant`: self-tests with the refusal exit removed | both green | both red |
| the same, `MODE=null` | self-tests green, plants refused | the same |
| unknown name to `r10_plan_page_mutants.py`, `r10_carry_parser_mutants.py` | rc 0 | rc 2, named |
| unknown name to `case_select_p3_mutants.py` | runs, and a kill at 60 s leaves a mutant behind | rc 2, named |
| `timeout 12` on `r11_comments_ratchet_mutants.py` | tracked file left modified (read at main 638ef80fdb) | clean tree |

- The same kill on `r10_roster_sync_mutants.py` and `r10_mandate_guard_mutants.py` leaves a clean tree at the head.
- My mutants, each in its own clone, all red: `--check` always 0; the seat root dropped; the selector's refusal off; an import counted as a call; the pathspec back in `tmp_paths.py`. Null, a comment only: green.
- `mutant_guard.py --check` reads 517 files, 0 defects, 7 exempt. A separate reading of all 39 files that arm the guard found none that writes a tracked file it does not arm; the file list of `mutant_run.py` is known only at run time.
- The four detector self-tests print planted 2, 4, 1 and 1 with null 0. `fold_ledger.py check`: 0 violations. `N-staleness` runs with its corrected path: 46 seams, 14 flagged.
- `class_ratchet.py` passes, 27 classes and 0 failed, with the same summary at the base. The five new `--broken` rows refuse by file name. No count changed.
- The structure ratchet passes; no budget, version, notes, claim or policy file is touched.

Not settled here: `tests/entities.py` printed two failures in this box, `a3:roster` and `a3:orjson`, and was stopped before its end. Both are about the integration's entities, and this diff touches nothing under `custom_components/` or `tests/`. I read them as the box's and did not run the base to prove it; the gate decides.

## Findings

1. Note: conflict-unnamed: against selftest-seat, `git merge-tree` conflicts in three files. The body names none. The design names `r10_deeplink_mutants.py` and `r10_roster_sync_mutants.py`, not `dev/audit/harnesses/r10_seat_selftests_mutants.py`, where both branches add a refusal of an unknown name: keep the `mutant_guard.select` call and drop the other.
   Carry: R12-GOV-scan-coverage
2. Note: rebase-self-test: selftest-seat gives those two seat drivers a `--self-test` that calls `main()`. I resolved the conflict in the plain way, with `select` and `arm` in `main()`, and two things broke. The row "unknown exits 2" fails in both drivers, because the test turns the exit code of `select` into text. And with the card modified, the deep-link self-test ends early without its summary line, because the real `arm` runs inside it and refuses the tree. The design asks that each self-test still work in a modified tree, so stub `arm` in the drive checks. CI would show the first and not the second. After that resolution the rest was green: `mutant_guard.py --check`, `selftest_wiring.py --check`, `tmp_paths.py --check` and `selftest_scope.py static`.
   Carry: R12-GOV-scan-coverage
3. Note: closures-rerecord: this diff makes the guard's self-test read more, and the `dev-controls` step of selftest-seat was recorded with the old one. Record `dev-controls` and `mutant-driver-anchors` again after the rebase.
   Carry: R12-GOV-scan-coverage
4. Note: inherited-red: the body names two reds of the base, in `ci_predict.py --self-test` and `check_scopes.py`. I did not run either. They belong to the tools batch and must be settled before this pull request can be green.
   Carry: dismissed: the tools-and-tests batch owns both
