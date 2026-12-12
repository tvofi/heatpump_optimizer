Fix review: merge ef616f855294983ff9e23b237aabcc79671669a3

bus-nonce: d63dbb7b700c041680e746bb1e6ae226
pending-ci: gate, tests / closures, tests / fast (3.14, 2/4), tests / fast (3.14, 1/4), tests / fast (3.14, 3/4), tests / typing, tests / arch-instrument, tests / replay, tests / fast (3.14, 4/4), tests / coverage, governance / instrument-self-tests, tests / mutation

## Round

Round 5 (delta) over f46f0f2a22084ddf792aca4487dd3081b693e6c1, re-measuring verdict af53ae46's carried block (`class-open: axis shipped-language unenumerated (e.g. da.json:comfort_band_contradiction)`). review_packet's scope line reads `full` because no verdict ref names f46f0f2a; the dispatch brief names the delta, and this review follows the brief: `review_carry.py f46f0f2a ef616f85` prints FRESH-REVIEW (the delta is a test commit plus two merges). Round four or later: a re-cut is owed by fix-review.md; the body's `## Re-cut` section records one (round 4 history deleted, figures re-taken).

## Evidence

- Delta: the authored change is one commit, 895f7617e, `tests/features_surface.py` only (+4/-3): `_sp_bare_templates` predicate `n in ("sv.json", "de.json")` -> `n not in ("strings.json", "en.json")`, docstring and check name updated. 2164a8ea82 adds the in-run null-control check over `_SP_TRANSLATED = sorted(set(_SP_DOCS) - {"strings.json", "en.json"})`, with `_SP_DOCS` built from `strings.json` plus the `translations/*.json` glob. The arm no longer names a literal subset of languages.
- Production delta: the PR's own three-dot `custom_components/` diff gives the same +/- line md5 at f46f0f2a and at the head (fe2e16c1118ea7a82c3af06b3136ae3f). The `custom_components/` changes in f46f0f2a..35acaa94 are main's own (16 files, mirrored by the reverse stat against 15612092bf), and 62c77132..ef616f85 changes 2 main files. Scope is not widened (fix-review.md step 12).
- Carried perturbation at the head, in a detached worktree; each file was restored afterwards and `git status` was clean. `issues.comfort_band_contradiction.description = "{problem}"`, then `PYTHONPATH=tests/hastub python3 tests/features_surface.py`:
  - da.json: rc 1, `FAIL no template of a translation but en is only placeholders, prose spliced whole into it (#3798)  [['da.json:comfort_band_contradiction']]` (ev/mut_da.log)
  - fi.json: rc 1, same check, `[['fi.json:comfort_band_contradiction']]` (ev/mut_fi.log)
  - nb.json: rc 1, same check, `[['nb.json:comfort_band_contradiction']]` (ev/mut_nb.log)
  - sv.json null control: rc 1, same check, `[['sv.json:comfort_band_contradiction']]` (ev/mut_sv.log). The language the old literal pair already covered stays refused.
  - unmutated head: rc 0, `ALL 656 FEATURE CHECKS (surface) PASSED` (ev/base.log). The body's 647 was taken at 35acaa94, before the main merge into ef616f85 added checks.
- Mutants on the predicate line, run at the head:
  - Reverting to `n in ("sv.json", "de.json")`: rc 1. The null-control check fails with `{'da.json': False, 'de.json': True, 'fi.json': False, 'nb.json': False, 'sv.json': True}`, which matches the body's quoted line.
  - Excluding only da (`n not in ("strings.json", "en.json", "da.json")`): rc 1. The null-control check fails with `da.json: False`. (ev/mutant.log holds the second run.)
- Check name and body: the code's check name "no template of a translation but en is only placeholders, prose spliced whole into it (#3798)" matches the body's 895f7617ef bullet. The body's Arm 2 text ("every `translations/*.json` but `en.json`, derived from the glob") matches `_SP_TRANSLATED` and the predicate.
- Round-note vacuous probe (`vacuous_probe.py --head ef616f85 --base <merge-base>`): `VACUOUS-PROBE: PASS -- 9 changed production file(s); rule A 0, B 0, C 0 (25 line revert(s), 0 hand-owed)` (ev/vp.log).
- `git merge-tree --write-tree origin/main ef616f85`: rc 0, no conflict.
- `VERSION`, the manifest, `RELEASE_NOTES.md`, `tests/golden/`: three-dot diff empty.
- `tests/structure_budgets.json`: lowered only (class_excess_loc 16855->16845, max_class_loc 7568->7558). The three-dot diff is identical at f46f0f2a and at the head, so this is no raise.
- D12 matrix: the delta is test-only and reaches no D12 axis.
- CI: `merge_train.py classify` printed `WAIT ... pending: gate red: none` on every run from 17:31 to 17:59 UTC (rc 3, about 28 min); the review is complete, so the verdict returns with `pending-ci` (ev/check_runs.tsv, ev/classify_last.txt). Owed reds (`merge_train.py owed-reds`): ev/owed_reds.txt. A red check was neither observed nor answered at review time.
