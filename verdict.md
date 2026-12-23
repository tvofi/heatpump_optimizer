Fix review: merge be04001e97984e912d519e97ac780aefd1b265ef

Round 3, a delta over 2e6ed66cae3ba1454b24a7c5c595410ab3b34b73. The pull request's own diff touches no custom_components/ file, so the scope is not widened. Measured at the head above, before it carries its delivery row: the live pull request head was still 2e6ed66cae3ba1454b24a7c5c595410ab3b34b73, and this head has no check runs.

pending-ci: gate

## Previous findings

1. Block (an `async_cycle` call with literal `off=False, stale=False` counted as every release): resolved. On temporary copies of the live tree (`ev/live-args.txt`), against 12 cells for the clean tree:

| edit | cells at round 2's head | cells now |
|---|---|---|
| the coordinator's cycle call removed | 12 | 44 |
| its `stale` passed as False | 12 | 24 |
| its `off` and `stale` passed as False | 12 | 44 |
| its `off` passed as False | not taken | 32 |
| both cycle calls removed | 44 | 44 |
| only the cooling call removed (control) | 12 | 12 |

   The first three are the numbers round 2's sketch gave. The self-test now plants a tree whose only cycle is the cooling one, and the clean plant passes undecided arguments. The same reading was added to `async_mode_change`: a new mode of `'auto'`, or an old mode of `MODE_OFF`, in the live call gives 52.
2. Note (unpinned-sites): still open, see the first note below.

Round 2's other live probes give the same totals at this head (`ev/live-r2-head.txt`); only the one blocked on moved, 12 to 44.

## Merge resolution

The conflict was `tools/audit/product_reads.py`, resolved by keeping both sides' self-test arms. The seed ledger goes from 204 to 186 records: exactly the 18 of `_async_update_data`, `_async_first_refresh_light` and `_fail_update_held`, whose `log_held` calls #4860 deleted. No record was added, and `verify` accepts it with 31 sites.

## Findings

- Note: unpinned-sites: the pull request body still describes the previous head. It names no survivor line, and its figures (563 arms, 34 sites, 49 call sites, 204 cells) are now 634, 31, 46 and 186. Four of this reviewer's 31 mutants of the new code survive the self-test (`ev/mutants3.txt`): `multi-binding-accepted` (`constant` taking the first of several assignments), `walk-untracked-kept` (`Flow.walk` keeping a parameter that a nested function rebinds), `stopped-ignored` (the `fn not in stopped` filter in `discover_holds`) and `depth-1` (arguments followed through one caller instead of four). The code is right at each as read; no arm holds it there. List them under `## Unpinned sites`. Carry: dismissed: paperwork on this PR's own body, answered when the body is set for this head.
- Note: residual-shapes: three shapes still count as a release that they are not (`ev/shapes.txt`): a False argument passed through five or more callers, a constant comparison such as `1 == 2`, and `if off: return` followed by `async_cycle(off, ...)`. The module docstring states the rule that an undecided argument counts as set, and neither live call has any of these shapes. Carry: dismissed: stated residue of the runner, with no live instance.
- Note: ledger-lines: `write-seed` at this head differs from the committed ledger only in `line` values, by 3 lines, for two coordinator functions. `line` is metadata and no part of a cell's identity. Carry: dismissed: cosmetic, corrected by the next `write-seed`.
- Note: inherited-red: `tests/class_ratchet.py` fails here with `N-swallowed-failure: seams_not_carried_not_narrow_parse=56 above its recorded 54`. Its output at main 6502411cdb458605dea7a4404789603bb46815ff is byte-identical, so this pull request does not cause it, but the gate can stay red until main is repaired. Carry: dismissed: main's own red, not introduced by this diff.

## Evidence

- Mutants: the null survives, 27 of 31 new ones are killed. Round 2's specs re-run at this head (`ev/mutants_r2.txt`): 13 killed; 2 no longer apply because their lines were rewritten, and `rooted-ignored` and `stale-ignored` in `ev/mutants3.txt` replace them, both killed.
- Shapes outside the PR's own tables (`ev/shapes.txt`): 24 of 30 read correctly, among them loops, try, augmented assignment, unpacking, `with`, `match`, dead code and two callers that disagree. The other 6 are the residual shapes above.
- Figures: self-test 634 arms; scan 31 sites, 46 call sites, 9 holds, 1 self-owned; `enumerate.py d16-writes` 46; run gaps=12 (rc 1), all `heat_curve`; selftest_wiring 174/174/0; tmp_paths 0 refused; layout guard 0 refusals; structure ratchet passed; closure select 3 scripts; ci_predict no red predicted.
- `tests/doc_claims.py` passed (478 checks). `tests/entities.py` was cut by its 1500 s cap here (rc 124) after 3294 `ok` lines; the `FAIL a*`/`hb:` lines it printed are the nightly module's planted controls, each followed by its `ok`. It is not a pass: the gate at the pushed head decides it.
- `VERSION`, the manifest, the release notes, the golden files and the claim files are untouched by the pull request's own diff.
- Merge: `git merge-tree --write-tree` of main d4a8d0ed0380527c1f5c73e6a931d18f5d066a93 and this head exits 0; LEDGER-MERGE resolved tests/closures.json.
- Not re-derived: the body's 756 and 101 drawn-mutant counts and the `migrate --format tsv` read.

The probe, shape and mutant scripts are this reviewer's own, in `ev/`.

RESULT runner=operation sites=31 call_sites=46 cells=186 gaps=12
RESULT probe=no-coordinator-async_cycle head_gaps=44 clean_gaps=12 want=greater
