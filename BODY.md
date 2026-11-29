Part of #3885 (carry 2 of `dev/programme/carries/carry-3885.json`): a pull request forked at a light main commit looked its drift baseline up under that commit's key alone. A light push stands `tests/env_drift.py` down, so it never warms an entry, and every such fork captured its baseline cold.

The lookup now resolves the fork point to the nearest first-parent ancestor that warmed one. `env_drift.baseline_candidates` walks back from the fork point, nearest first, for as long as `env_drift.capture_reaches` says the files changed since then do not reach the capture. `capture_reaches` is `tests/closure.py`'s own `select`, given the older commit's closures the way `run.sh` gives them, which is the same rule that stood env_drift down on those pushes. `env_drift.cache_resolve` takes the nearest candidate whose entry loads, under the key that push wrote. `env_drift.cache_lookup` is the run's lookup: `main()` calls it, and it keeps the hit's key inputs, so `print_cache_hit` reports the commit the entry was written under. `env_drift.py --cache-keys` prints the candidates' keys, and `tests.yml` passes them as `restore-keys`. The walk stops after `BASELINE_KEYS_MAX` (10) commits, the most keys actions/cache accepts in one restore. It does not start when the checkout's closure entry for env_drift differs from the fork point's.

What env_drift asserts is unchanged. On a hit, the baseline it compares against is a capture the gate already treats as equal to the fork point's, and on a miss it captures the fork point and stores it under that commit's own key, as before. Warm-side and push-side behaviour are untouched.

Alternatives considered. Carrying the range base's entry forward on each light push (the carry's suggestion) would need a restore, a re-key and a save on every light push, and it would write entries whose recorded commit is not the commit they were captured from. Resolving on the reading side writes nothing new, keeps `cache_load`'s key re-check strict, and needs no change on the push side.

## Head

`b783a4c49b2c585cf31c184fcb81c6806916fedd`, two commits on `5d2d42552a8aed635971c140b4105891cf9f27b2` answering verdict/3950 round 3 (mutation-vacuous, M11 and M15). The delta (`git diff 5d2d42552a8a b783a4c49b2c`) touches `tests/entities.py` alone; no production line changes.
- `47f441a49d2d`: two checks in the `# #3885 carry 2:` block. One drives `env_drift.main()`'s run arm itself. The other walks across a tree-identical ancestor under the default `capture_reaches`.
- `b783a4c49b2c`: the block's comments split into sentences of at most 40 words, which `tests/doc_claims.py`'s comment ratchet refused at 5d2d4255.

No merge of origin/main: `git merge-tree --write-tree origin/main HEAD` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`). Merge base b0a4ae22dee6; origin/main dc6e593d50b4 at 2026-11-29T05:33Z.

## Mutation proof

The checks this head adds:
- M11's check runs `env_drift.main()` with ref = a light fork point and HEAD = an empty commit past it, in the throwaway repository whose `tests/closures.json` is the checkout's. `DRIFT_CACHE_DIR` holds only the heavy commit's entry. `add_baseline_worktree` is stubbed to refuse, so the run stops right after the lookup. It asserts `CACHE HIT`, `ref <fork> -> <heavy>` and `WORKTREE REFUSED`. Its control is an empty cache directory, which must print `CACHE MISS` under the fork point's own key.
- M15's check asserts `capture_reaches([])` (`closure.select([])` is mode full) and `baseline_candidates(repo, empty)` = [empty, light2, light1, heavy] under the default rule, where the empty commit's diff to its parent is empty.

Each mutant was applied in place to `tests/env_drift.py` and the block was run alone, from `# #3885 carry 2:` up to `R.section("The tests/features.py freeze`, with a minimal `R`. The file was restored after each one, sha256 equal (`restored True`):
- M11 `main()`'s `cache_lookup(repo, directory, ref_sha, everything)` replaced by the base's inline `cache_key_inputs` / `cache_key` / `cache_entry_path` / `cache_load` on `ref_sha`: KILLED, 10/11, FAIL `main()'s run from a light fork point hits the heavy push's entry, ref -> heavy commit; an empty cache misses under the fork point's key (#3885 M11)`
- M15 `files and reaches(files, _closures_at(repo, sha))` -> `reaches(files, _closures_at(repo, sha))`: KILLED, 10/11, FAIL `under tests/closure.py's rule a tree-identical ancestor continues the walk, it does not end it (#3885 M15)`
- Null control: the unmutated file, same driver: rc 0, `11/11 PASS`. A driver that always failed would have read both mutants as KILLED.
- M6-M10 and M12, M13 and M16 were killed at 5d2d4255 (verdict/3950 round 3) by checks this head leaves unchanged. M14 is equivalent, as that verdict measured.

The production lines are under `tests/`, so prepr's `MUTANT_CMD` draws none of them. The drivers are scratch files: `run_block.py` sha1 ef8757ccebc81b2903c251f01a3fa59705d4081c, `mutants.py` sha1 9fda1fcfdc0942dd3e293c7512ac55319a7c3711.

## Null control

- A fork at a recording commit resolves to itself first, so its key and lookup are the same as before. `walk` checks this for every recording commit it lists and exits 1 if one does not resolve to itself. The `--cache-keys` check also asserts that a heavy ref prints exactly one key.
- The resolved baseline is the fork point's own capture. The entry captured at 265e061f65e4 (base code) and the one warmed at 7b0ddc205f25 hold identical payloads: 56 scenarios, compared by `json.loads` equality. This figure is from an earlier head and was not re-taken: no head since has changed what the lookup returns.

## Figures

- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/ci3885_drift_fork.py walk --count 60 --ref <ref>` (sha1 c69cd6dff579538357a377658e3cf42f8e804569), taken at 4ff3ef7e8b55 and not re-taken here, because this head changes no production line. The figure depends on the checkout: the harness takes the closure rule from the working tree's `tests/closures.json`.
  - `--ref ac9045c22372`: `14 fork point(s) recorded no baseline; hits before 46, after 60`; `null control: every recorded commit (46) resolves to itself first`.
  - `--ref 1059c04a8b69`: `18 fork point(s) recorded no baseline; hits before 42, after 60`; `null control: every recorded commit (42) resolves to itself first`.
  - Rule: a commit counts as recorded when its first-parent diff is not `prelude.light`, or when `capture_reaches` with its parent's closures says the diff reaches the capture. The nightly's warm of main's tip is not counted, so "before" is a lower bound.
- Timing, from an earlier head (not re-taken): fork point 265e061f65e4, base code 347 s (`DRIFT BASELINE CACHE MISS`), with the fix 179 s (`DRIFT BASELINE CACHE HIT`, `ref 265e061f65e4 -> 7b0ddc205f25`). One host, 4 cores, OPENBLAS_CORETYPE=Haswell.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` at this head: `ALL 445 checks PASSED`. On CI at 5d2d4255 it printed `1 of 445 checks FAILED` (the comment ratchet, `long units 406 -> 407`); locally with only `47f441a49d2d` applied it printed `406 -> 409`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at this head: `3 of 2812 ENTITY CHECKS FAILED`. All three are the `tests/features.py` freeze checks (`105273 lines, above the 104695` the base's `tests/features_frozen_budgets.json` records), inherited from base b0a4ae22dee6 and fixed on origin/main by #3946 (budget 105273). This PR touches neither file. All eleven `#3885` checks in the block print `ok`.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. No budget is raised.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: FULL`, because `.github/workflows/tests.yml` changes the gate, so CI runs the full suite.

## Red checks

- `tests / fast (3.14)`: at 5d2d4255, `tests / fast (3.14, 4/4)` failed (job 141227342293) on `tests/doc_claims.py`'s comment ratchet: `REFUSE tests/entities.py: long units 406 -> 407; new: "`--cache-keys` as CI calls it, through main() and the default (closure.py) rule, ..."`. The PR's own comment caused it, and `b783a4c49b2c` repairs it. Cheaper detector: `tests/doc_claims.py` itself, 38 s on CI's lane (its wall-clock line) and the same locally. It already existed and the scope was `MODE: FULL`, so it was in what the seat should have run. Process state (b): the earlier round ran `tests/entities.py` and the block, not every script the full scope names. No new countermeasure: the existing rule (`fixer.md` step 5, run what `scope.run` names) covers it, and this head ran `doc_claims.py`.

## Forward-carry

none

## Friction

none
