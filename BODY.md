Part of #3885 (carry 2 of `dev/programme/carries/carry-3885.json`): a pull request forked at a light main commit looked its drift baseline up under that commit's key alone. A light push stands `tests/env_drift.py` down, so it never warms an entry, and every such fork captured its baseline cold.

The lookup now resolves the fork point to the nearest first-parent ancestor that warmed one. `env_drift.baseline_candidates` walks back from the fork point, nearest first, for as long as `env_drift.capture_reaches` says the files changed since then do not reach the capture. `capture_reaches` is `tests/closure.py`'s own `select`, given the older commit's closures the way `run.sh` gives them, which is the same rule that stood env_drift down on those pushes. `env_drift.cache_resolve` takes the nearest candidate whose entry loads, under the key that push wrote. `env_drift.cache_lookup` is the run's lookup: `main()` calls it, and it keeps the hit's key inputs, so `print_cache_hit` reports the commit the entry was written under. `env_drift.py --cache-keys` prints the candidates' keys, and `tests.yml` passes them as `restore-keys`. The walk stops after `BASELINE_KEYS_MAX` (10) commits, the most keys actions/cache accepts in one restore. It does not start when the checkout's closure entry for env_drift differs from the fork point's.

What env_drift asserts is unchanged. On a hit, the baseline it compares against is a capture the gate already treats as equal to the fork point's, and on a miss it captures the fork point and stores it under that commit's own key, as before. Warm-side and push-side behaviour are untouched.

Alternatives considered. Carrying the range base's entry forward on each light push (the carry's suggestion) would need a restore, a re-key and a save on every light push, and it would write entries whose recorded commit is not the commit they were captured from. Resolving on the reading side writes nothing new, keeps `cache_load`'s key re-check strict, and needs no change on the push side.

## Head

`4ff3ef7e8b55a34a49cebb911f042d570e29730f` is this PR's head: the review/3950 block (mutation-vacuous, M6-M10) answered on top of 02f40172573b. No merge of origin/main: `git merge-tree --write-tree origin/main HEAD` reports no conflict. Merge base b0a4ae22dee6; origin/main 1059c04a8b69 at 2026-11-29T02:51Z.

## Mutation proof

The fix review's block: the lines that carry the fix to CI and to the run were unpinned. This head moves `main()`'s lookup into `env_drift.cache_lookup` (main calls it, unchanged in effect) and adds five checks to the PR's `tests/entities.py` block (`# #3885 carry 2:`):
- `--cache-keys` and `--cache-key` driven through `env_drift.main()`, in a throwaway repository whose `tests/closures.json` is the checkout's, so the default `capture_reaches` rule is the one CI uses. The light commits touch a file in another script's closure, and the heavy one touches `tests/golden/claimed_drift.txt`.
- `cache_lookup` run to a hit under the heavy push's key from a light fork point, with an empty cache as the control.
- a walk over core 1 -> 2 -> 1 -> notes, which must stop at the reverting commit.
- `capture_reaches(["tests/closures.json"], base)` with base equal to the checkout's closures (does not reach) and with a moved env_drift entry (reaches).

Each mutant was applied in place to `tests/env_drift.py`, the block was run alone (`# #3885 carry 2:` up to `R.section("The tests/features.py freeze`, a minimal `R`), and the file was restored after each one (sha256 equal):
- M6 the walk's `break` -> `continue`: KILLED, FAIL `the walk stops at the first ancestor that reaches and never steps past it to one whose diff reverts the change (#3885 M6)`
- M7 `cache_lookup`'s `baseline_candidates(repo, ref_sha)` -> `[ref_sha]`: KILLED, FAIL `the run's lookup (main()) hits the heavy push's entry from a light fork point and reports the inputs it was written under; an empty cache keeps the fork point's (#3885 M7, M9)`
- M8 `shas = baseline_candidates(repo, ref_sha) if` -> `shas = [ref_sha] if`: KILLED, FAIL `--cache-keys prints the light fork point's key, then its light ancestor's and the heavy push's, nearest first; --cache-key and a heavy ref print one (#3885 M8)`
- M8b the arm's `if sys.argv[1] == "--cache-keys"` -> `if False`: KILLED, the same FAIL
- M9 `key_inputs = hit_inputs` -> `pass`: KILLED, FAIL `the run's lookup (main()) ... (#3885 M7, M9)`
- M10 `closure.select(files, base)` -> `closure.select(files)`: KILLED, FAIL `a change to tests/closures.json is measured against the older commit's closures: equal ones do not reach the capture, a moved env_drift entry does (#3885 M10)`
- Null control: the unmutated file, same driver: rc 0, `9/9 PASS`. Without it, a driver that always failed would have read every mutant as KILLED.
- M1-M5 (the earlier body's) pin lines this head does not change.

The production lines are under `tests/`, so prepr's `MUTANT_CMD` draws none of them. The drivers are scratch files (sha1 `run_block.py` d80ca54f576264eaa8ef551c078abdeba027f69d, `mutants.py` cc2abb9e362ee9ad51a980f8e8fac4759b562f33), modelled on review/3950's `drv/`.

## Null control

- A fork at a recording commit resolves to itself first, so its key and lookup are the same as before. `walk` checks this for every recording commit it lists and exits 1 if one does not resolve to itself; it passed at both refs below. The new `--cache-keys` check also asserts that a heavy ref prints exactly one key.
- The resolved baseline is the fork point's own capture. The entry captured at 265e061f65e4 (base code) and the one warmed at 7b0ddc205f25 hold identical payloads: 56 scenarios, compared by `json.loads` equality. This is the earlier head's figure, not re-taken here. This head changes only where the lookup lives.

## Figures

- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/ci3885_drift_fork.py walk --count 60 --ref <ref>` (sha1 c69cd6dff579538357a377658e3cf42f8e804569), run at this head. The figure depends on the checkout: the harness takes the closure rule from the working tree's `tests/closures.json`, so a checkout with other closures classifies the same commits differently.
  - `--ref ac9045c22372`: `14 fork point(s) recorded no baseline; hits before 46, after 60`; `null control: every recorded commit (46) resolves to itself first`. This matches review/3950's re-run. The earlier body's 18 / 42 / 60 was taken at 984536019dc8, whose closures differ. At this checkout, fd93aa3e9b16 classifies `recorded=yes`.
  - `--ref 1059c04a8b69` (origin/main at 2026-11-29T02:51Z): `18 fork point(s) recorded no baseline; hits before 42, after 60`; `null control: every recorded commit (42) resolves to itself first`.
  - Rule: a commit counts as recorded when its first-parent diff is not `prelude.light`, or when `capture_reaches` with its parent's closures says the diff reaches the capture. The nightly's warm of main's tip is not counted, so "before" is a lower bound.
- Timing, from the earlier head (not re-taken; the lookup's effect is unchanged): fork point 265e061f65e4, base code 347 s (`DRIFT BASELINE CACHE MISS`), with the fix 179 s (`DRIFT BASELINE CACHE HIT`, `ref 265e061f65e4 -> 7b0ddc205f25`). One host, 4 cores, OPENBLAS_CORETYPE=Haswell.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. No budget is raised.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: FULL`, because `.github/workflows/tests.yml` changes the gate, so CI runs the full suite. Run locally: the full `PYTHONPATH=tests/hastub python3 tests/entities.py` printed `3 of 2810 ENTITY CHECKS FAILED`. All three are the `tests/features.py` freeze checks (`105273 lines, above the 104695`), which is the inherited red under `## Red checks`. All nine `#3885` checks in the block print `ok`. The block run alone printed 9/9 PASS.

## Red checks

- `tests / fast (3.14)`: at the previous head, `tests / fast (3.14, 1/4)` failed (job 141179021250) on the `tests/features.py` freeze (`105273 lines, above the 104695 tests/features_frozen_budgets.json records`). The red comes from base b0a4ae22dee6. This PR touches neither file, and origin/main fixed it in #3946 (budget 105273). The merge with origin/main holds 105273 against 105273. It is main's red, which the train's re-proof on current main clears, so no root cause is owed by this PR.

## Forward-carry

none

## Friction

none
