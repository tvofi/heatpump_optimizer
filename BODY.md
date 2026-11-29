Refs #3885

This PR leaves #3885 open.

R11-CI-CASE-SELECT, part P2 of the approved design (`design/R11-CI-CASE-SELECT` 25fa1f76, verdict b7e7f57f). P1 merged as #3896 (658fcae30b). This part adds the plan, the selection rule, the fail-safes, the `tests/run.sh` wiring and the seeded sample, and it re-records the per-span table on Linux. On a scoped pull-request run, `features.py` and `entities.py` now run only the spans the plan selects.

- **Plan** (`tests/case_select.py` `plan`). It applies the design's rules: (i) recorded `files` meet the changed units; (ii) the span is new, or its text hash moved; (iii) forward, the span needs a span from (i) or (ii), transitively; (iv) the sample; (v) backward, every producer of a running span. `needs` is the head's static rule plus the table's recorded edges. The plan logs one `CASE <script> <rule> <id>` line per selected span, plus `CASE-WIDE` spans (over half of `custom_components/`) and `CASE-FANOUT` per direct span. Then comes one key line, `CASES: SCOPED <script> -- k of n spans (d diff, s sample, k needed)` or `CASES: FULL <script> -- <reason>`.
- **Fail-safes.** These give FULL: an event other than `pull_request`; a changed `tests/harness.py`, `tests/hastub/`, `tests/case_select.py`, `tests/case_sample.py`, `tests/case_closures.json`, `tests/run.sh` or `tests/closure.py`; a missing, unparseable or wrong-version table, or no entry; a head header hash that differs from the table's, whatever the blob says; a table blob matching neither the merge base nor the head; no span; two moved spans of one title; and an opaque span. Opaque means an `exec`/`eval` without its own globals, a write through `globals()`/`vars()`, a module-scope `global`, or a process-state setter or container bound to a plain name (`env = os.environ`).
- **`gate <script> --base REF`.** It reads the diff through `closure.changed_files`, plans the script, and runs the plan span-wise. On FULL it prints the line and execs `python3 <script>`, so the unscoped path is the plain script.
- **`tests/run.sh`.** `run` sends a `case_select.py scripts` member through the gate only when the run is scoped (`SCOPE_RUN` non-empty). `scope_script` skips `tests/case_select.py`, so leasing, sharding and the accounting still key on the case script. The `run "$PYTHON" tests/features.py` lines are unchanged, because `shards.py`, `entities.py` and run.sh's wiring check parse them.
- **Sample** (`tests/case_sample.py`). It provides `pick(ids, *, seed, fraction)`, the design's shape, with sha256(seed, id) under `FRACTION` = 0.3. The seed is `CLAIM_HEAD` (the PR head, which tests.yml already sets on `pull_request`), falling back to `git rev-parse HEAD`. #3885's own `case_sample` left with #3893's re-cut (d09793a86d), so this module is new here. It is a gate file, on `NOT_A_TEST` and on run.sh's two skip lists.
- **Static rule narrowed to Python's scoping** (the carry "selectivity as recorded"). A name a def, lambda or comprehension binds is local there. A top-level read after the span's own definite binding reads its own value, and so does a read of a `for`/`with` target inside that statement's body. P1's walk counted every loaded name anywhere: `i` alone made 592 of features.py's 5081 static edges and `self` 100. `x += 1` now reads `x`, which P1's walk missed.
- **The table holds recorded edges only.** `record` no longer writes static edges, which `plan` derives from the head, so an old rule's edges do not outlive it.
- **`tests/case_closures.json`** is re-derived on Linux at 395ab196, whose script texts are this base's. The P1 table's header hashes matched neither script at a59a1b0d, so every plan would have been FULL.

Departure from the design, raised here: evidence 5 asked for a dynamic replay of at least 200 pins. At this table's width it is a static replay of 200 pins plus a dynamic replay of the six pins whose plans leave the most spans out (`## Figures`). The static result is that every drawn pin plans at least 99.9% of its script's seconds, so a dynamic replay of the others would rerun the whole script to learn nothing about selection.

## Head

`c98ab33c447a262d88f96ab1e38174115c47f4a2`, on merge base `a59a1b0d9ac782fabbe01eb84f4d4ff5a17aee43`. `git merge-tree --write-tree origin/main HEAD` reports no conflict against origin/main `b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba` (`2026-11-28T21:27Z`). The table's blobs are a59a1b0d's script texts. A main that has edited either script since then makes both plans FULL on this PR's own run by the blob or header arm, which is the fail-safe working and P3's freshness carry below.

## Mutation proof

`python3 dev/audit/harnesses/case_select_p2_mutants.py` copies `tests/` (and `tools/merge/`) to a temp directory per mutant, applies one substitution that must match exactly once, and runs that copy's `tests/case_select.py --self-test`. A mutant is KILLED only when an aimed check is among the FAIL lines. Each mutant, with the check it turned red:
- M0, the unmutated copy: PASS.
- M1, the `files ∩ changed` arm: `plan (i)`.
- M2, the hash-mismatch arm: `an edited span runs`.
- M3, the `header_hash` arm alone: `a header edit with the table's blob at the merge base`. This is the design's failing-first case.
- M4, forward closure off: `plan (iii) ... alpha#2, which reads x and whose files miss the diff`.
- M5, backward closure off: `plan (v) ... zeta needs eps`.
- M6, the table's recorded needs dropped: `a recorded need the static rule cannot see is followed`.
- M7, a draw no longer binds `@random`: `an RNG consumer pulls in every earlier consumer back to the seeder`.
- M8, in-place binding off: `the later span that reads what it binds (L.append)`.
- M9, the sample adds nothing: `plan (iv)`.
- M10 to M20, one per FULL trigger: event, changed gate file, changed table, no table, no entry, no span, blob, ambiguous id, `exec`, `globals()` write, setter alias. Each is killed by its own `fail-safe: ...` check.
- M21, run.sh's scoped branch off, and M22, `scope_script` keying on the gate's path: `run.sh: a scoped run sends a case script through the gate, keyed on the case script`. That check drives run.sh's own `run`, `in_scope` and `scope_script` with `run_always` and `skip` stubbed.
- M23, `pick` draws without a seed: `sample: one seed draws one set`.
- M24, function scope off, M25, the own-binding rule off, and M26, the `+=` read off: their three `static scoping` checks.

`RESULT survivors=0` over M0 to M26. Failing first: none of the plan checks could run at the merge base, where `plan`, `gate` and `case_sample` do not exist. The `+=` read (M26) was red on the first narrowing, which had dropped it.

## Null control

- Rule (i)'s null: a diff that no span reads selects no span at fraction 0 (`plan: a diff no span reads runs no span`). An `exec` into its own fresh globals is not opaque (`fail-safe null`). The scoping rule's null: an augmented assignment and a bare read still need their binders.
- Runner on the real scripts, through `case_select.py gate` (`HPO_CI_EVENT=pull_request`) on a scratch docs-only commit over ca14524187. For entities.py, `CASES: SCOPED tests/entities.py -- 66 of 66 spans (65 diff, 0 sample, 1 needed)`, `3 of 2800 ENTITY CHECKS FAILED`, with FAIL names identical to a plain `python3 tests/entities.py` at the same text (`diff` of the sorted names, empty). For features.py, `CASES: SCOPED tests/features.py -- 213 of 252 spans (0 diff, 80 sample, 133 needed)`, `ALL 5873 FEATURE CHECKS PASSED`, and its ok/FAIL lines are an in-order subsequence of the plain run's.
- The recorder-overhead null is the plain script on the same host at the same two-job load (`## Figures`).
- The P1 table at this base, the case for re-recording: header hashes and blobs matched neither script (64 of 252 and 17 of 66 span hashes moved), so `plan` gave FULL for both.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/case_select.py --self-test`: `CASE-SELECT SELF-TEST: PASSED (55 checks)`.
- `python3 dev/audit/harnesses/case_select_p2_mutants.py`: `RESULT survivors=0`, M0 to M26.
- `python3 tests/case_select.py stats tests/features.py` and `... stats tests/entities.py`, re-recorded at 395ab196 (case_select record per script, replacing entries, on Linux): the selectivity enumerator, files/span, needs/span and wide-span count.
- Measurement table, `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/case_select_p2_measure.py prs dc2b2bab31 9e8400505a 6abf88e617`. Each row is the plan at this head with the PR's three-dot diff, and the spans its diff edited are planned as edited. Seconds are the table's span seconds, beside the sum over every span of the same recording as the null:
  - #3875 (production): both scripts 252 of 252 and 66 of 66, with and without the sample, 100% of seconds. The design estimated 40-60%.
  - #3887 (`.github/workflows/governance.yml`): features.py 0 spans at fraction 0, 210 of 252 (67 sample, 143 needed) at 0.3, 971 of 1051 s; entities.py 57 of 66 at 0, 59 of 66 at 0.3, 791 of 809 s. The design estimated 450-550 s.
  - #3596 (docs): features.py 0 at fraction 0, 210 of 252 (82 sample, 128 needed) at 0.3, 1034 of 1051 s; entities.py 66 of 66 (65 diff), 809 of 809 s. The design estimated 450-550 s.
- The width is the recorded `files`: 229 of 252 features.py spans read over half of the 112 `custom_components/` files the table holds (the `stats` line). On a non-production diff the 30% sample's backward closure brings features.py to 92-98% of its seconds.
- Static replay, `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/case_select_p2_replay.py plans --seed r11-case-select-p2 --n 200`. The population is every `tests/mutation_ledger/killed_by/` pin naming a case script, counted at run time, and the draw is stratified by production file. features.py: 178 pins over 93 files, 152 planning every span, the smallest plan 240 of 252, at least 0.999 of seconds. entities.py: 22 pins over 15 files, every plan 66 of 66.
- Dynamic replay, `... replay.py run --script tests/features.py --anchors <file>`. The file holds the six drawn features.py anchors with the smallest plans in the `plans` output (240-244 of 252 spans). Each mutant is regenerated by `mutation_table.candidates` from its anchor. Each distinct plan first runs on the unmutated tree, which must print no FAIL (the second null). The mutated plan stops at its first FAIL. The null plan is the left-out spans plus their producers, and a plan that does not kill is run whole. Result: `RESULT KILLED=5 DEFECT=0 STALE=1 UNAPPLIED=0 UNMUTATED-RED=0 null-killed=0`. The two `repairs.py` pins, both `services.py` pins, the `switch.py` pin and the `notifier.py` pin were run; each kill is its own mutant's check (`async_create_fix_flow returns the DHW consistency flow`, `clear_manual_plan with an unknown entry_id ...`, `every entity action's state survives a restart ...`, `UX-4 a plan with no readable room temperature fires nothing ...`). The STALE pin (`repairs.py` `async_step_confirm` RETURN_DEL) is killed neither by the plan nor by the whole script at this head. Every null plan (12-28 spans) passes, and no plan prints a FAIL unmutated.
- A disclosed self-correction in that replay: a first run, stopped at the 30-minute background limit mid-pin, left its `services.py` mutant (`if not loaded:` to `if False:`) in the replay worktree. The next run read that mutant as the original, so its five KILLs all failed the same `clear_manual_plan` check, a `notifier.py` constant's included. That run is discarded. The harness now refuses a tree with changes under `custom_components/` or `tests/` (null: one planted line gives `REPLAY REFUSED`, rc 2), restores the file on SIGTERM, and runs each plan unmutated first.
- Plan cost per pull request, `plan` on a docs diff at load average 4.3: features.py 11.5 s, entities.py 3.2 s.
- Recorder overhead, Linux, two jobs in parallel for both the recorded and the plain pair. features.py: 1135 s recorded (`case_select.py record`) against 1063 s plain (`python3 tests/features.py`), +6.8%. entities.py: 850 s against 763 s, +11.4%, above the design's 10% budget.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tests/closure.py selftest`: `ALL 118 closure shrink pins PASSED`. `python3 tools/ci/shards.py --self-test`: `28 checks, 0 failed`. `bash -n tests/run.sh` passes. `tools/pr/ci_predict.py` predicts no red after `--apply-inert`, which wrote the three new harnesses' `inert_reads` entries.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at this head: `3 of 2800 ENTITY CHECKS FAILED`, the same three FAIL names as the base's plain run. They are the features.py freeze check and its two nulls: `tests/features.py` has more lines than `tests/features_frozen_budgets.json`'s `lines` at a59a1b0d itself.
- Scope: `tests/closure.py select` prints `MODE: FULL` (the diff touches `tests/run.sh` and `tests/closure.py`, both gate files), so the run is left to CI. The scripts this diff reads through were run above.

## Red checks

- The predicted red is `tests / fast (3.14)`, from `tests/entities.py`'s features.py freeze check, which fails at the merge base a59a1b0d on a plain run with no part of this diff. It belongs to main's text, not to this diff, and the cheapest detector is the check itself.
- A local red repaired before the handoff: the first head's `tests/entities.py` failed `every bash -c / sh -c a check runs carries errexit` at `tests/case_select.py:_plan_checks`. It was fixed by `["bash", "-e", "-c", ...]`. The cheaper detector is the same reader run alone, which I ran (its `_shell_c_defects` on the file, empty). A pre-push hook for it would cost entities.py's 13 minutes or a new extraction of that check, against one red found locally before any push, so none is built.

## Forward-carry

- R11-CI-CASE-SELECT-P3: the table goes stale on every script edit on main. #3896's table, recorded at f184477b, gave FULL for both scripts at a59a1b0d, with 64 of 252 and 17 of 66 span hashes moved and both header hashes moved. The header and blob arms make every pull request FULL until the table is re-recorded at a main that holds its fork's script text. So P3's `closures-autofix` union is not enough by itself, and the table also needs a re-derive on each main push that edits a case script. Control: `plan` on the P1 table gives FULL, and on this re-recorded table at the same text it gives SCOPED. Re-measure: count main's first-parent commits touching `tests/features.py` or `tests/entities.py` per day after this merges. Carry: R11-CI-CASE-SELECT-P3
- R11-CI-CASE-SELECT-P3: recorder overhead is measured on Linux at +6.8% (features.py) and +11.4% (entities.py), against the plain script at the same load. entities.py is over the design's 10% budget, under which recording moves to the nightly alone. Re-measure on a CI runner before P3 records on pull requests: the `fast` shard's script seconds, recorded against unrecorded. Carry: R11-CI-CASE-SELECT-P3
- R11-CI-CASE-SELECT-P3, pending owner ruling: `case_sample.FRACTION` = 0.3 is the design's figure. Measured here, it turns a features.py plan of 0 spans on a tooling or docs diff into 210-213 of 252 (92-98% of seconds), because each drawn span pulls in its producers. A fraction of 0 would save features.py whole on such a diff. The sample decides cost and never soundness. Control: the `prs` rows at fraction 0 and at 0.3, same table and diff. Carry: R11-CI-CASE-SELECT-P3

## Friction

- finding-propagation: unenforced: the brief says #3896's three P2 items are in `dev/programme/carries/carry-3885.json`, and #3896's body says each "lands in" that file. Neither main nor `handoff/audit-r11-roster` holds them (`git show origin/main:dev/programme/carries/carry-3885.json` has the two light-grading carries only). They were read from #3896's body and are answered by this PR's figures. Carry: dismissed: answered in this PR's Figures; the carry_audit gap is a check that "lands in <file>" landed, which belongs to that tool's owner
