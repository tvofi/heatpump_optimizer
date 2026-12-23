Fix review: merge f3af3930010eddd4ee75bc3bc958537b9a0eec2f

Round 3, a delta over 2e6ed66cae3ba1454b24a7c5c595410ab3b34b73. The pull request's own diff touches no custom_components/ file, so the scope is not widened.

Heads: f3af3930010eddd4ee75bc3bc958537b9a0eec2f is an automatic merge of main 3938f8d7d18771a3200b4f18f1765b1f9e280caf over the code head be04001e97984e912d519e97ac780aefd1b265ef. The pull request's own diff is line for line the same at both, and `review_carry.py` prints `CARRY`. The live probes, mutants, shapes, `doc_claims.py`, `entities.py`, `class_ratchet.py`, `structure.py`, `selftest_wiring.py` and `tmp_paths.py` ran at be04001e97984e912d519e97ac780aefd1b265ef; the self-test, `scan`, `run`, `verify`, `write-seed`, the layout guard and `ci_predict` were run again at f3af3930010eddd4ee75bc3bc958537b9a0eec2f (`ev/new-*.txt`) with the same results. At f3af3930010eddd4ee75bc3bc958537b9a0eec2f the check runs were still queued.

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
2. Note (unpinned-sites): resolved. The body now lists each drawn survivor by line under `## Unpinned sites`.

Round 2's other live probes give the same totals at this head (`ev/live-r2-head.txt`); only the one blocked on moved, 12 to 44.

## Merge resolution

The dropped records (`ev/dropped18.txt`): the seed ledger goes from 204 to 186. Exactly 18 left and none was added: six states each of `_async_update_data`, `_async_first_refresh_light` and `_fail_update_held`. All 18 were `hold_latch` records reading `not_run`, so no measured verdict is lost, and #4860 deleted the `log_held` calls they described. `verify` accepts the ledger with 31 sites.

The merged `product_reads.py` self-test: the conflict sat where both sides appended arms. Both are kept, this pull request's symbol, lifecycle and runner arms and main's `HOLD_MODULES` arm, with main's wider `HOLD_MODULES`. It passes with 634 arms.

## Findings

- Note: unpinned-sites: four of this reviewer's 31 mutants of the new code survive the self-test (`ev/mutants3.txt`) and are wider than the one-step bounds the body lists: `multi-binding-accepted` (`constant` taking the first of several assignments), `walk-untracked-kept` (`Flow.walk` keeping a parameter that a nested function rebinds), `stopped-ignored` (the `fn not in stopped` filter in `discover_holds`) and `depth-1` (arguments followed through one caller instead of four). The code is right at each as read; no arm holds it there. Carry: dismissed: test strength of an audit instrument, no wrong reading found.
- Note: body-figures: the body's `## Figures` still quote the tree before the main merge (633 arms, 34 sites, 49 call sites, 204 cells); at this head they are 634, 31, 46 and 186. The body's head section states the drop to 186 records. Carry: dismissed: paperwork on this PR's own body.
- Note: residual-shapes: three shapes still count as a release that they are not (`ev/shapes.txt`): a False argument passed through five or more callers, a constant comparison such as `1 == 2`, and `if off: return` followed by `async_cycle(off, ...)`. The body states the caller bound, the module docstring the rule that an undecided argument counts as set, and neither live call has any of these shapes. Carry: dismissed: stated residue of the runner, with no live instance.
- Note: ledger-lines: `write-seed` at this head differs from the committed ledger only in `line` values, by 3 lines, for two coordinator functions. `line` is metadata and no part of a cell's identity. Carry: dismissed: cosmetic, corrected by the next `write-seed`.
- Note: main-ledger-refused: main's re-keyed `operation.tsv` cites `pump_arbiter.py:1647`, while the enumerator prints 1650, so `product_reads.py operation` refuses it (rc 2). Main 3938f8d7d18771a3200b4f18f1765b1f9e280caf alone refuses it the same way (`ev/main-read.txt`, `ev/new-read.txt`). It is the line-key drift this pull request's symbol keys avoid. Carry: dismissed: main's own ledger, not introduced by this diff.
- Note: inherited-red: `tests/class_ratchet.py` fails here with `N-swallowed-failure: seams_not_carried_not_narrow_parse=56 above its recorded 54`. Its output at main 6502411cdb458605dea7a4404789603bb46815ff is byte-identical, so this pull request does not cause it, but the gate can stay red until main is repaired. Carry: dismissed: main's own red, not introduced by this diff.

## Evidence

- Mutants: the null survives, 27 of 31 new ones are killed. Round 2's specs re-run at this head (`ev/mutants_r2.txt`): 13 killed; 2 no longer apply because their lines were rewritten, and `rooted-ignored` and `stale-ignored` in `ev/mutants3.txt` replace them, both killed.
- Shapes outside the PR's own tables (`ev/shapes.txt`): 24 of 30 read correctly, among them loops, try, augmented assignment, unpacking, `with`, `match`, dead code and two callers that disagree. The other 6 are the residual shapes above.
- Figures: self-test 634 arms; scan 31 sites, 46 call sites, 9 holds, 1 self-owned; `enumerate.py d16-writes` 46; run gaps=12 (rc 1), all `heat_curve`; selftest_wiring 174/174/0; tmp_paths 0 refused; layout guard 0 refusals; structure ratchet passed; closure select 3 scripts; ci_predict no red predicted.
- `tests/doc_claims.py` passed (478 checks). `tests/entities.py` was cut by its 1500 s cap here (rc 124) after 3294 `ok` lines; the `FAIL a*`/`hb:` lines it printed are the nightly module's planted controls, each followed by its `ok`. It is not a pass: the gate decides it. The body reports it passing on the tree before main was merged in.
- `VERSION`, the manifest, the release notes, the golden files and the claim files are untouched by the pull request's own diff.
- Merge: `git merge-tree --write-tree` of main 7669b3f807d3f3c0d41a5a8dde7d70ba51e1fca4 and this head exits 0.
- Not re-derived: the body's 830 and 99 drawn-mutant counts and the `migrate --format tsv` read.

The probe, shape and mutant scripts are this reviewer's own, in `ev/`.

RESULT runner=operation sites=31 call_sites=46 cells=186 gaps=12
RESULT probe=no-coordinator-async_cycle head_gaps=44 clean_gaps=12 want=greater
