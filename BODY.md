#3885 item 2 (owner, 11-25, #3394 comment 7157667401): on a pull request, tests/features.py and tests/entities.py run a seeded 30% sample of their cases; pushes to main and the nightly run every case. Refs #3885.

**Measured result: the sample saves nothing at today's table.** That matches the stop rule in the design note on `design/r11-ci-3885-rest` (f139601cee, §5). entities.py on #3936's file list ran in 612.6 s whole, and in 588.2 s and 619.6 s sampled. The `needs` closure adds back almost every span the draw drops (61 of 65 ran). The plan, draw, seed and routing stand, and P2a/P2b own the gain. Whether to merge before them is the orchestrator's call (§5 stop rule) and the owner's (the tests.yml line, below).

What changed:
- `tests/case_select.py` gains `plan`, `draw` and `sampled`. Its CLI gains `plan <script>` and `run <script> --sample`. The run set is back*(diff ∪ edited ∪ forward(diff ∪ edited) ∪ sample(rest)), with rules (i)-(v) as `design/R11-CI-CASE-SELECT` 25fa1f76 defines them. The draw keeps a span when sha256(seed NUL span id) is below 0.3·2⁶⁴. It is keyed on the id, never the ordinal. A span the diff reaches is labelled before the draw and is never drawn. `sampled` takes `fraction`, `table`, `scope` and `closures` through to `plan`, so the self-test drives it over its fixture.
- The seed is `HPO_CASE_SEED` = `<PR number>-<head sha>`. `tests.yml` exports it on `pull_request` only, never from `github.sha`. The plan prints it in its `CASES: PLAN` line, along with the base and one `case <rule> <id>` line per span. The `CASES: SCOPED|FULL ... k of n spans (...)` line carries the same seed. To replay a red locally: `python3 tests/case_select.py run <script> --sample --seed <seed> --base <base>`.
- `tests/run.sh`: `run` sends the two scripts through `case_select.py run --sample` only when `HPO_CI_EVENT=pull_request`, `GATE_SCOPE=auto` and the run line has exactly two arguments. Every other event and scope runs `python3 <script>` unchanged. `scope_script` skips `tests/case_select.py`, so the shard and lease key on the script; `tests/entities.py`'s `_csel_keys` pins both.
- Fail-safes (FULL, with the reason printed):
  - no seed, or a seed of the wrong shape
  - no table entry, or a header_hash mismatch
  - no spans, or no changed files
  - a gate file (other than `tests/closures.json`), `tests/harness.py` or `tests/hastub/` changed
  - the script-level scope is FULL
  - a repeated title has a moved instance
  - and two arms beyond the approved list, both tightenings: a changed unit that the header reads (other than the script itself), and a changed unit that is in the script's closure but in no span's recording.
- `tests/case_closures.json` was re-recorded on Linux at ac9045c223 (`tests/derive_closures.sh --cases`). The table from f184477ba8 matched neither script's header, so every plan read FULL. features.py gains its 4 unrecorded spans (252).
- `dev/audit/harnesses/ci3885_sampling.py` holds this body's mutants, routes, null controls and census.

Departures from the design note, each decided by the brief:
- The seed includes the PR number ("Derive it from the PR number and the head").
- Rules (i) and (iii) ship now, not in P2d ("a case the diff reaches is never sampled out").
- The approved "blob matches neither base nor head" arm is not built. Per-span hashes and the header hash already cover staleness span by span, and the blob arm would read FULL on every PR (both blobs differed from the table at the base).

Policy: the `.github/workflows/tests.yml` line is a gate-file and policy change (the design note's carry item policy-tests-yml). It needs the owner's approval before merging.

## Head

`8ab9044f0eb4e7cba524a81618ac4c48b0f26442`, one commit on the reviewed head `8a72d142a4b45756f92ef69a968ecef92c575fe4`, repairing the block in `verdict/3956` (mutation-vacuous). Merge base `1059c04a8b693920217315c9ca6d52fd6fc25990`; `git merge-tree --write-tree origin/main HEAD` against origin/main `dc6e593d50b45c2e0c6c5fa4426619d6b2c2460e` reports no conflict, so main is not merged. Body written 2026-11-29 (UTC).

The delta, three files, no production or gate file:
- `tests/case_select.py`: `sampled` passes `fraction`, `table`, `scope` and `closures` through to `plan` (defaults unchanged). New self-test rows: `_sampled_rows` runs `sampled` in a child over the fixture — a fail-safe FULL plan (no seed) runs every span with `-- 13 of 13 spans (no seed` in its `CASES:` line, and a scoped plan at fraction 0 and at 0.3 runs exactly the plan's spans (the `-- ` headings equal the plan's titles, and the `CASES:` count equals `len(rules)`). A row with a span recording `tests/mutation_ledger/`, changed as a file under it, plans that span as `diff`. A script the splitter cuts no span from plans FULL with the reason "finds no span" even with a matching table entry.
- `tests/entities.py`: `_csel_keys` sources run.sh's own functions and, under `pull_request`/`auto`, per script (features.py, entities.py): the lease file `leased()` writes names the script; with a shard table placing the script in shard 2, shard 1 skips it by name (`#skip tests/<script>` in the manifest) and runs nothing; a run line with a third argument runs the script whole.
- `dev/audit/harnesses/ci3885_sampling.py`: four `MUTANTS` rows (the reviewer's) and `RUN_SH_MUTANTS`, three run.sh mutants `routes` drives against both pins.

Earlier history: `8a72d142a4` merges the authored code head `6ac853e638`, which split three over-long comment sentences; `3e987f2e6c` merged origin/main a59a1b0d9a into d928f6ad98 with one `tests/entities.py` conflict resolved by keeping both appended sections. The table and the timings below were measured at d928f6ad98 on ac9045c223.

## Mutation proof

`python3 dev/audit/harnesses/ci3885_sampling.py mutants` edits one predicate of `plan`/`draw`/`sampled` at a time, runs `tests/case_select.py --self-test` and restores the file after each. Result at this head: `MUTANTS: 19 of 19 killed`. Each mutant and the self-test row it fails:
- draw keyed on the ordinal: "draw: an inserted id moves no other id's draw"
- rule (i) removed: "rule (i): a span whose recorded files meet the diff runs as diff"
- rule (ii) removed, and rule (iii) removed: "rule (ii)+(iii): an edited span runs as edited and the span reading what it binds runs as forward"
- rule (v) removed: "rule (v): alpha#2 alone in the diff pulls in alpha as needed"
- draw over the diff's spans too: "rule (iv): at fraction 1 every other span is drawn, and the diff span stays diff"
- each fail-safe arm removed (header-files, closure-not-recorded, gate/runner, header-hash, seed shape, script scope, repeated title): that arm's "fail-safe: ..." row. Each row asserts its own reason string, not only FULL.
- the closures.json exclusion removed, and the script's own file kept in the header arm: the matching "fail-safe null: ..." row.
- New, the reviewer's survivors:
  - no-spans arm removed (`if not spans` → `if False`): "fail-safe: a script the splitter cuts no span from runs whole, even with a table entry"
  - unit_of dropped (`units = set(changed)`): "rule (i): a file under a unit dir meets a span recording that unit (tests/mutation_ledger/)"
  - sampled FULL path runs nothing (`return 0`): "sampled: a fail-safe FULL plan runs every span, and its CASES: line counts them with the reason"
  - sampled scoped path runs no span (`run(script, set(), ...)`): both "sampled: a scoped plan at fraction 0.0 / 0.3 runs exactly the plan's spans" rows

`python3 dev/audit/harnesses/ci3885_sampling.py routes` runs entities.py's `_csel_routes` and `_csel_keys` pins (sourced from the script) against run.sh, then against each run.sh mutant. At the tree both PASS (`ROUTES at the tree: PASS (2)`); `ROUTE MUTANTS: 3 of 3 killed`:
- the `HPO_CI_EVENT = pull_request` test removed: `_csel_routes` FAIL (push/auto and workflow_dispatch/auto route through `--sample`)
- scope_script's `tests/case_select.py) ;;` arm removed: `_csel_keys` FAIL (lease key `tests/case_select.py`; shard 1 runs the shard-2 script)
- cases_sampled's `[ "$#" -eq 2 ]` removed: `_csel_keys` FAIL (the three-argument line routes through `--sample`)

Each new row was written against a survivor: before it, its mutant passed the self-test or the pins (verdict/3956's driver, and this seat's own rerun of the four case_select mutants, killed only once the rows landed).

No added line is outside `tests/` and `dev/`, so prepr's `MUTANT_CMD` draw has no site.

## Null control

- **Null control 1 (every case runs off a pull request).** The routing pin gives the run.sh path for 8 (event, scope) pairs × 3 scripts. Only `pull_request`/`auto` routes the two scripts through `--sample`. `push` (auto and full), `schedule`/full, `workflow_dispatch`, `merge_group`, `pull_request`/full and local all run `python3 <script>`. Count against the unsampled run (`ci3885_sampling.py count`):
  - `python3 tests/features.py` at d928f6ad98's merge: 252 of the 252 span titles that split cuts printed as headings (exit 0). The log has more headings than titles, because a nested `section` call prints one too, which is why titles are counted rather than headings.
  - The sampled entities.py run at d928f6ad98 (the would-be-false arm): 61 of 65, beside `CASES: SCOPED tests/entities.py -- 61 of 65 spans`.
- **Null control 2 (byte-stable).** `ci3885_sampling.py stable <script> 3936-5a8b4e65fa92e3ddd3123b8d69b6ffd39438df73 <#3936 files>` printed "byte-identical" for entities.py and features.py, two runs each, at 3e987f2e6c.
- **Null control 3 (the new rows are not vacuous).** Each new row is the killing row of a named mutant above: the mutant is the would-be-false arm, and the row reads FAIL under it. The `sampled` scoped rows compare against `plan`'s own output for the same inputs, so a plan that ran more or fewer spans than it named fails them in both directions.
- **Draw null.** A different seed draws a different set, fraction 0 draws nothing, and fraction 1 draws everything (self-test rows).

## Figures

- `python3 tests/case_select.py --self-test` at this head: `CASE-SELECT SELF-TEST: PASSED (56 checks)` (51 at 8a72d142a4, plus the five rows above).
- `python3 dev/audit/harnesses/ci3885_sampling.py mutants` at this head: `MUTANTS: 19 of 19 killed`. `routes`: `ROUTES at the tree: PASS (2)`, `ROUTE MUTANTS: 3 of 3 killed`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at this head: `ALL 2803 ENTITY CHECKS PASSED`, exit 0, both `_csel_routes` and `_csel_keys` ok. Its `  FAIL` lines are the nested negative-control fixtures' own output, not checks of the script.
- `python3 dev/audit/harnesses/ci3885_sampling.py census 30 --ref origin/main` (origin/main dc6e593d50, main's last 30 first-parent merges, replayed against this head's table, with each merge's first-parent closures as select's base), re-taken at this head per the review's figure-stale note: `CENSUS: entities.py full 15, entities.py not selected 4, entities.py scoped 11, features.py full 15, features.py not selected 10, features.py scoped 5`; the lowest scoped plan ran 0.93 of its script's recorded span seconds (the minimum of the `of seconds` cells, `sort -n | head -1`). The measured result (no saving) holds.
- Table re-record: `PYTHONPATH=tests/hastub bash tests/derive_closures.sh --cases` at ac9045c223 → `recorded 252 span(s) of tests/features.py`, `recorded 65 span(s) of tests/entities.py`, both exit 0.
- Wall time, one representative PR head (#3936, merge aee9548a47, tooling only, file list `git diff --name-only aee9548a47^1 aee9548a47`), at d928f6ad98, sequential on a 4-core container with `OMP_NUM_THREADS=1`:
  - `python3 tests/entities.py`: 612.6 s
  - `python3 tests/case_select.py run tests/entities.py --sample --seed 3936-5a8b4e65fa92e3ddd3123b8d69b6ffd39438df73 --files <list>`: 588.2 s, then 619.6 s. Plan: 61 of 65 spans (2 diff, 1 edited, 13 forward, 10 sample, 35 needed).
  - features.py is not in that diff's script-level scope. No saving above the run-to-run spread. Not re-taken at this head: the delta moves no line `plan` or `run` executes on that path.
- `python3 tests/structure.py` at this head: `STRUCTURE RATCHET PASSED`.
- Scope: `tests/closure.py select --diff 1059c04a8b` prints `MODE: FULL` (`.github/workflows/tests.yml` changes the gate itself), so CI's full run is the gate; the scripts the delta touches were run locally as above.

## Red checks

- `tests / fast (3.14)` shard 3/4 was red at 362356a680 on `tests/doc_claims.py`'s comment ratchet: three comment sentences in `tests/case_select.py` and `tests/run.sh` ran over 40 words. The sentences are split and no code changed; `python3 tests/comment_ratchet.py` is the seconds-long detector and passes.

## Forward-carry

- The measured null gain and the §5 stop rule, for P2a/P2b/P2d, land in `dev/programme/carries/carry-3885.json`. Carry: #3885
- The header-hash arm turns sampling off from the first header edit after a recording, so P3's autofix must re-record on a header_hash move. Lands in `dev/programme/carries/carry-3885.json`. Carry: #3885
- The header-files and closure-not-recorded arms make every production diff FULL; narrowing them belongs with P2b and the soundness replay. Lands in `dev/programme/carries/carry-3885.json`. Carry: #3885

## Friction

none
