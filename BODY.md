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

`82998df80ba179044a3891a7dd7ffac1ff523562` is this PR's head. It is one commit on `7f41ba584d7cbce922526c5d720e13c4dcda775a`, the head that `verdict/3956` e89f62ec5a (review/3956 e89f62ec5a) blocked as ci-red. Merge base `b34a7a2386`, unchanged. No main merge in this delta. Body written 2026-11-29T17:20Z (UTC).

The delta (`git diff 7f41ba584d 82998df80ba179044a3891a7dd7ffac1ff523562`) is two files, neither a production or gate file:
- `tests/case_select.py`: a new `_write_mod(path, text)` writes the fixture module and unlinks `importlib.util.cache_from_source(path)`. All three `cs_mod.py` writes in `_sampled_rows` go through it: the first write, the `LIMIT = 4` edit, and the restore in `finally`.
- `dev/audit/harnesses/ci3885_sampling.py`: `mutants` runs the unmutated self-test first, prints `BASELINE RED ...` and exits 1 without counting kills when that baseline fails, and runs the baseline and every mutant with `PYTHONDONTWRITEBYTECODE` removed from the child environment, as CI runs.

## The block in verdict/3956 e89f62ec5a

**Item 1 (stale cs_mod bytecode).** Cause: a child that imported `cs_mod.py` left a `.pyc` keyed on the source's mtime and size. `LIMIT = 3` -> `LIMIT = 4` keeps the size, and the rewrite lands within the same mtime second, so the next child validated the stale `.pyc`. The restore in `finally` has the same race in reverse. When the `LIMIT = 4` write happened to read fresh, the restore to `LIMIT = 3` read stale, the beta span failed under the two CLI rows, and those rows failed instead (seen locally, below). The fix removes the cached bytecode at each write, so no child can validate a `.pyc` older than the text. It does not depend on timing or on the environment.

Red before, green after, bytecode on (`env -u PYTHONDONTWRITEBYTECODE python3 tests/case_select.py --self-test`, Python 3.14.7, macOS):
- At 7f41ba584d, 5 runs: `2 FAILED (61 checks)` on all 5. In 3 runs the failing rows were "sampled: a FULL|SCOPED plan over a failing span returns the script's exit status 1" (rc 0). In 2 runs they were "CLI: run --sample ..." and "CLI null: ...", from the restore race.
- At 82998df80ba179044a3891a7dd7ffac1ff523562's code, 11 runs: `PASSED (61 checks)` on all 11.
- Mutation: with the `unlink` line deleted, 3 of 3 runs print `2 FAILED (61 checks)`, the same two row pairs as before the fix. Restored, the runs pass.
- Null control: with `PYTHONDONTWRITEBYTECODE=1` the fixed tree also prints `PASSED (61 checks)` (1 run). So the fix does not pass only by writing no bytecode.

Process cause, which the verdict asked the fixer to confirm: the fixer's shell exports `PYTHONDONTWRITEBYTECODE=1`. So the `PASSED (61 checks)` at 47ef143844 was measured with bytecode off, and CI runs with it on: a (c), process followed, did not produce the intended result. The countermeasure is item 2's: the committed harness now strips the variable, so its baseline measures CI's mode wherever it runs.

**Item 2 (no baseline control in the harness's `mutants` arm).**
- With the fix's `unlink` line deleted, `PYTHONDONTWRITEBYTECODE=1 python3 dev/audit/harnesses/ci3885_sampling.py mutants` prints `BASELINE RED: the unmutated self-test exits 1 with 2 failing: [...]; no kill is counted over a red baseline`, rc 1. The caller's variable is set, and the refusal still appears, which shows the arm strips it.
- At this head it prints `BASELINE: the unmutated self-test passes`, then `MUTANTS: 23 of 23 killed`, rc 0. Each of the two swallow mutants is now killed by its own row alone (1 failing each), where the verdict's bytecode-on run killed them over the baseline reds.

Earlier heads: `47ef1438446d9dd13ba933ff076efea875f4612c` merges origin/main `b34a7a2386fce8a0d095fdcbfb2768c8f36d2356` (the v10.1.9 stamp) into the authored code head `2ee503c8edc8d50381432118a7cfbc606a2705d1`. The `claimnotes` and `ledgermerge` drivers are installed. `tests/golden/claimed_drift.txt` merged with no conflict. The one conflict, in `tests/entities.py`, was two appended sections (`_csel_routes`/`_csel_keys` here, the #3885 carry-2 drift-baseline walk on main), and both are kept. `git diff --stat 2ee503c8ed 47ef143844 -- tests/case_select.py tests/run.sh dev/audit/harnesses/ci3885_sampling.py tests/case_closures.json` is empty, so the mutation figures below, taken at 2ee503c8ed, describe this head's code under test. `python3 tests/case_select.py --self-test` re-run at 47ef143844 prints `PASSED (61 checks)`. Merge base `b34a7a2386`. Body written 2026-11-29 (UTC).

`2ee503c8ed` is one commit on `68b9c9b5cd3c8298a91be292d5624c8e68d74dd0` (merge-main.yml's "ci: merge main" on the reviewed head `12c87ed6ff66a5a4d594553320756d553c04a1e2`). It repairs the block in `verdict/3956` 32a15ae2db (mutation-vacuous).

The delta from 68b9c9b5cd (`git diff --stat 68b9c9b5cd 2ee503c8ed`) is three files. None is a production or gate file:
- `tests/case_select.py`, in `_sampled_rows`: `cs_mod`'s LIMIT is moved so the beta span fails. That span is in every plan as the diff's span. `sampled` then runs on the FULL path (no seed) and on the scoped path (seed, fraction 0), and each row asserts returncode 1 with the beta heading printed and one `CASES: FULL` or `CASES: SCOPED` line. A new `_cli_rows` runs `_main(['run', <fixture>, '--sample', '--base', 'HEAD', '--files', <list>])` in a child. The seed is only in `HPO_CASE_SEED`, and there is no `--seed`. `plan` is wrapped to read the fixture's table, scope and closures. The row asserts a `CASES: PLAN ... spans (seed <seed>,` line and a `CASES: SCOPED ... (seed <seed>,` line. Its null control runs the same command with `HPO_CASE_SEED` unset and asserts `CASES: FULL ... (no seed`.
- `tests/entities.py`: the `_csel_keys` docstring sentence that the comment ratchet refused is split into three. No code changed.
- `dev/audit/harnesses/ci3885_sampling.py`: the reviewer's four survivors are added to `MUTANTS`.

Earlier history: `12c87ed6ff` merges the authored code head `8ab9044f0e`, on `8a72d142a4`, which merges `6ac853e638`, on `3e987f2e6c`, which merged origin/main a59a1b0d9a into d928f6ad98. The table and the timings below were measured at d928f6ad98 on ac9045c223.

## Mutation proof

**The reviewer's harness at both ends.** It is verdict/3956's `evidence/rev_mutants.py` (sha1 89229ebfb96497e6bd358a90437462f0e26e077d), run as `python3 rev_mutants.py <worktree>`. It applies each of seven edits to `tests/case_select.py`, runs `--self-test`, and restores the file.
- At 12c87ed6ff (before): 4 SURVIVED (FULL path swallows the exit status, scoped path swallows the exit status, CLI ignores HPO_CASE_SEED, CLI --sample runs whole) and 3 KILLED, rc 0. This matches verdict/3956's `rev_mutants.txt`.
- At 2ee503c8ed (after): 7 KILLED, 0 SURVIVED. The killing rows:
  - FULL path swallows the exit status: "sampled: a FULL plan over a failing span returns the script's exit status 1" (under the mutant, rc 0)
  - scoped path swallows the exit status: "sampled: a SCOPED plan over a failing span returns the script's exit status 1"
  - CLI ignores HPO_CASE_SEED: "CLI: run --sample with the seed only in HPO_CASE_SEED plans and runs scoped"
  - CLI --sample runs whole: that row, and "CLI null: ..." (the mutant prints `CASES: FULL ... no plan`, not `(no seed`)
  - scoped path runs every span, scoped path drops one span, sampled ignores fraction: the existing `sampled: a scoped plan at fraction ...` rows, as before

The new rows are failing tests first: at 12c87ed6ff each of the four mutants passed the self-test, and at 2ee503c8ed each one fails a named new row.

`python3 dev/audit/harnesses/ci3885_sampling.py mutants` edits one predicate of `plan`/`draw`/`sampled`/`_main` at a time, runs `tests/case_select.py --self-test`, and restores the file after each. At 47ef143844 it printed `MUTANTS: 23 of 23 killed`, but over a red baseline when bytecode is on (verdict/3956 e89f62ec5a item 2); for the figure at 82998df80ba179044a3891a7dd7ffac1ff523562, over a green baseline, see above. The kills are: the 19 from 12c87ed6ff plus the reviewer's four. Each of the 19 is killed by the row named for it at 12c87ed6ff:
- draw keyed on the ordinal: "draw: an inserted id moves no other id's draw"
- rule (i) removed: "rule (i): a span whose recorded files meet the diff runs as diff"
- rule (ii) removed, and rule (iii) removed: "rule (ii)+(iii): an edited span runs as edited and the span reading what it binds runs as forward"
- rule (v) removed: "rule (v): alpha#2 alone in the diff pulls in alpha as needed"
- draw over the diff's spans too: "rule (iv): at fraction 1 every other span is drawn, and the diff span stays diff"
- each fail-safe arm removed (header-files, closure-not-recorded, gate/runner, header-hash, seed shape, script scope, repeated title, no spans): that arm's "fail-safe: ..." row
- closures.json exclusion removed, and the script's own file kept in the header arm: the matching "fail-safe null: ..." row
- unit_of dropped: "rule (i): a file under a unit dir meets a span recording that unit (tests/mutation_ledger/)"
- sampled FULL path runs nothing, and sampled scoped path runs no span: the `sampled:` rows

`python3 dev/audit/harnesses/ci3885_sampling.py routes` at this head prints `ROUTES at the tree: PASS (2)` and `ROUTE MUTANTS: 3 of 3 killed` (the event test, scope_script's skip, and the argc test, each against `_csel_routes`/`_csel_keys`).

No added line is outside `tests/` and `dev/`, so prepr's `MUTANT_CMD` draw has no site.

## Null control

- **Exit status.** The same `child()` over the passing fixture asserts returncode 0 on the FULL path and at fractions 0 and 0.3. These rows are unchanged and pass at this head. So the new rows' rc 1 comes from the failing span, not from the harness. Under the two swallow mutants the failing-span rows read rc 0 and FAIL.
- **CLI seed.** "CLI null: the same command with HPO_CASE_SEED unset runs every span (no seed)" runs the same `_main` argv in the same wrapped child with only the environment variable removed. It passes, so the seed row's `CASES: SCOPED` comes from `HPO_CASE_SEED`.
- **Every case runs off a pull request** (unchanged since 12c87ed6ff). The routing pin covers 8 (event, scope) pairs × 3 scripts. Only `pull_request`/`auto` routes the two scripts through `--sample`. `ci3885_sampling.py count` at d928f6ad98: features.py printed 252 of the 252 span titles as headings, and the sampled entities.py ran 61 of 65.
- **Byte-stable** (unchanged since 12c87ed6ff): `ci3885_sampling.py stable` printed "byte-identical" for both scripts, two runs each, at 3e987f2e6c.
- **Draw null:** a different seed draws a different set, fraction 0 draws nothing, and fraction 1 draws everything (self-test rows).

## Figures

- `env -u PYTHONDONTWRITEBYTECODE python3 tests/case_select.py --self-test` at 82998df80ba179044a3891a7dd7ffac1ff523562: `CASE-SELECT SELF-TEST: PASSED (61 checks)` (11 of 11 runs, above; 2 FAILED on 5 of 5 at 7f41ba584d). That is 56 at 12c87ed6ff, plus this delta's four rows (two failing-span rows, the CLI row and the CLI null), plus one span-count row for `tests/features_plan.py`. The main merge added that script to `SCRIPTS` (`git diff 12c87ed6ff 68b9c9b5cd -- tests/case_select.py`).
- The reviewer's `rev_mutants.py`: 4 SURVIVED / 3 KILLED at 12c87ed6ff, and 7 KILLED at 2ee503c8ed (above).
- `ci3885_sampling.py mutants` at 82998df80ba179044a3891a7dd7ffac1ff523562: `BASELINE: the unmutated self-test passes`, then `MUTANTS: 23 of 23 killed`. With the fix line deleted it prints `BASELINE RED` and exits 1 (above). `routes`: `ROUTES at the tree: PASS (2)`, `ROUTE MUTANTS: 3 of 3 killed`.
- `python3 tests/comment_ratchet.py`: `comment_ratchet: OK` at 2ee503c8ed (`long_units_base=2294 long_units_head=2294`) and at 47ef143844.
- `python3 tests/structure.py` at 47ef143844: `STRUCTURE RATCHET PASSED`.
- `PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` at 47ef143844 passed every step it reached: gate mode, policy_lint, mutants, rules_sync, fragments, hooks, codeowners_gap and the machinery ratchet. It was stopped after the machinery ratchet, under the owner's heavy-local-seat cap (2026-11-29), so CI grades the rest.
- Scope: `tests/closure.py select --diff <merge base>` printed `MODE: FULL` (`.github/workflows/tests.yml` changes the gate itself), so CI's full run is the gate. The delta's scripts were run locally as above. `tests/entities.py` was not re-run whole, because its delta is a docstring only; `routes` drives its two `_csel_*` pins.
- Not re-taken at this head, because the delta moves no line that `plan` or `run` executes: the census, the table re-record (252 and 65 spans at ac9045c223), and the #3936 wall times (612.6 s whole; 588.2 s and 619.6 s sampled, 61 of 65 spans), measured at d928f6ad98 on a 4-core container with `OMP_NUM_THREADS=1`.
- `env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests/hastub python3 tests/entities.py` at 82998df80ba179044a3891a7dd7ffac1ff523562's code (before the docstring split only): `2 of 2822 ENTITY CHECKS FAILED`. "the case runner's self-test passes ..." is `ok`. The two reds are "hb:positive_control survives one hung py-spy sample ..." and "a measured script's late-writing descendant is waited for, not recorded as nodata". Both are timing checks over a py-spy stub and the coverage stage's wait, and neither reads `tests/case_select.py` or the harness. The run took 20 min on a box shared with other gate seats. At 7f41ba584d, CI's shard 1/4 printed `1 of 2823`, and that one red was the case-runner row, so both timing checks passed there on code this delta leaves unchanged. CI is the authority on them.
- Not run at 82998df80ba179044a3891a7dd7ffac1ff523562, by the seat brief: `tests/structure.py`, `tests/comment_ratchet.py`, `prepr.sh`, `ci3885_sampling.py routes`, closure select. The `_write_mod` docstring is split into sentences under 40 words for the comment ratchet. The comment ratchet and structure.py figures above are from 47ef143844.

## Red checks

- `tests / fast (3.14)` shard 1/4 (job 141377279201) was red at 7f41ba584d: `CASE-SELECT SELF-TEST: 2 FAILED (61 checks)` under `tests/entities.py`'s case-runner row, `1 of 2823 ENTITY CHECKS FAILED`. Cause: the stale `cs_mod` bytecode (item 1, above). The fix is in this head, and the self-test passes with bytecode on. CI has not run at 82998df80ba179044a3891a7dd7ffac1ff523562 when this body was written.
- Earlier: shard 3/4 (job 141279078171) was red at 12c87ed6ff on the comment ratchet, repaired at 2ee503c8ed.
- `tests / nightly-status` is not in owed-reds.

## Forward-carry

- The measured null gain and the §5 stop rule, for P2a/P2b/P2d, land in `dev/programme/carries/carry-3885.json`. Carry: #3885
- The header-hash arm turns sampling off from the first header edit after a recording, so P3's autofix must re-record on a header_hash move. Lands in `dev/programme/carries/carry-3885.json`. Carry: #3885
- The header-files and closure-not-recorded arms make every production diff FULL; narrowing them belongs with P2b and the soundness replay. Lands in `dev/programme/carries/carry-3885.json`. Carry: #3885

## Friction

none

