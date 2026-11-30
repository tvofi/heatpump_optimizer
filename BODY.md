R11-CI-CASE-SELECT-P3, part A of the approved design `design/R11-CI-CASE-SELECT-P3` 708c6fc73c (verdict
`design-verdict/R11-CI-CASE-SELECT-P3` 723dcd9c39). Outside item #3885, P3 of `design/R11-CI-CASE-SELECT` 25fa1f763e.
No finder harness: owner report (tvofi, 2026-11-25, quoted in the approved note).

- **An entry is one recording of one text.** `case_select.py record` replaces a script's whole entry and stamps it
  with `at` (HEAD). It keeps the committed entry when the script exits non-zero (carry recorder-rc). `--union` and
  `union_entry` are deleted. `derive_closures.sh --cases --single S` replaces, and every `--cases` arm refuses off
  Linux.
- **The `at` fail-safe, read on every plan.** `plan` runs every span unless the entry's `at` is a 40-hex commit
  that is an ancestor of HEAD and whose blob of the script is the entry's `blob` (`case_select.ancestry_problem`).
  `merge_tables` clears `at` on an entry both sides moved, so a mixed entry also reads FULL.
- **`stale` and `underscoped`** (section 2 items 1-2). `stale` adds an arm the note does not list: an entry whose
  blob is current but whose `at` fails the check is STALE. Without that arm, every pre-P3 entry (none has an `at`)
  with an unmoved blob would print FRESH, its plans would read FULL, and nothing would say why.
- **Section 3, the table out of `GATE_FILES`.** The owner has not answered. Under the orchestrator's ruling
  (mandate 6893738184) this takes the note's default, option P, with section 3 in force. `tests/case_closures.json`
  is now on `INERT`, so a table-only diff selects no script, and `inert_closure_violations` refuses any closure that
  reads it. A plan over a diff that moves the table still runs whole (`case_select.TABLE_REL`). This departs from
  25fa1f76 ("The table is a gate file"), as the note states.
- **No policy file changes.** The note's gate-scoping.md line (carry key-line) is withdrawn. At the base the file
  is exactly at its `files_tokens` cap, and the shortest form tried, one 24-token line, read `about 818 tokens across
  its lines exceeds its cap of 794` (`node tools/policy/policy_lint.mjs`). The longer first draft also pushed the
  fixer role's load from 6352 to 6398 tokens, over its cap. Landing the line needs a payment out of other policy
  prose or a raise, and either is the owner's call. Until then, `derive_closures.sh`'s refusal names Linux, and
  `plan_lines`/`stale` print the `CASES:` key lines. `tests/closure.py`, `tests/derive_closures.sh` and
  `tests/entities.py` are code-owned (@tvofi).
- **Part B (the nightly `case-closures` job, the section 4 writer, `automerge-check`) is not built here.** Section 6
  ships part B only if `gain_day > cost_day`. Its census needs a Linux `day` recording per window day (7, each
  about 1.1 × 4964 s of script seconds by the note's own figures) and every window `pull_request` run's `fast`
  logs. This seat did not take it. The note expects part B to fail today, and part A "always ships". So
  `tests/case_closures.json` stays as committed: every entry lacks `at`, and every case-script plan reads FULL
  until a Linux recording replaces it (section 8, first case). This PR does not edit tests.yml,
  `dev/governance/rules/ci-autofix.md`, `nightly.yml` or `tests/nightly_status.py`, because their rows belong to
  part B.

## Head

305cf8ea5012301ded10ae47ac610eb35fb72a6b, cut from origin/main fd489d1698a7aad62c845798ad80dc31ef24e2f9, measured
2026-11-30T09:05Z. After b6a4927d the fixture repository moved to `throwaway_git_init`, which the raw-git check
requires, and its `git add` takes absolute paths. At 71f65f97, `tools/pr/ci_predict.py` predicted
`SELF-TEST READS INERT tests/entities.py: tests/case_closures.json`, because the relative argv path was filed as a
read of the real table. At this head, `closure._exec_record('tests/case_select.py', OUT, ['--self-test'])` records
`inert_reads []`. The self-test, the mutant harness and `python3 -I tests/throwaway_git.py --check` (0 sites refused)
were re-run at this head.

## Mutation proof

`python3 dev/audit/harnesses/case_select_p3_mutants.py` at the head. Each mutant replaces one fix line in place,
runs the pinning check (`tests/case_select.py --self-test`, or for M15 the one `tests/entities.py` span
"The per-span table is INERT (R11-CI-CASE-SELECT-P3)" run alone through `case_select.py run --plan`), and restores
the file. Each line below is the mutant, then the red checks.

- M0-null (comment edit): exit 0, SURVIVED, as a null must.
- M1-derive-single-unions (base line 200's `--union` back): `derive --cases --single on Linux replaces: one
  `record S` call, no --union`. This is the failing-first fixture: the base's line reads the union.
- M2-record-unions: `record replaces: an unmoved span's file and need the new text no longer reads are dropped (no union)`.
- M3-record-writes-on-nonzero-exit: `record over a run that exits non-zero writes nothing: the committed entry is kept byte for byte`.
- M4-off-linux-allows-single (the base's guard): `derive --cases --single tests/features.py off Linux refuses before it records`.
- M5-plan-skips-at-check: `fail-safe: an entry with no at / a foreign at / an at whose blob of the script differs
  describes no ancestor text and runs every span` (3 rows).
- M6-at-ancestry-arm-dropped: `at: an entry whose at is a descendant of the head (or foreign) describes no ancestor text`.
- M7-at-blob-arm-dropped: `at: an entry whose blob is not the script's at its at describes no ancestor text`, plus the plan row.
- M8-at-missing-arm-dropped (shape test weakened to `if not at`): `at: an entry with no at, or an at that is a
  moving ref name and no commit, describes no ancestor text`. On the first run this mutant SURVIVED, because the
  row tested an empty `at` only. The `at: "HEAD"` arm was added and the mutant is now killed.
- M9-stale-no-entry-arm-dropped: the self-test raises `TypeError: 'NoneType' object is not subscriptable`.
- M10-stale-blob-arm-dropped: `stale: a moved blob with the header unmoved names the spans moved and lists the
  script`, and `stale: a moved blob with the header moved says so`.
- M11-stale-at-arm-dropped: `stale: an entry with the blob but no at (a pre-P3 or merged entry) is stale`.
- M12-underscoped-inverted: `underscoped: a unit and a need the new table adds to an unmoved span are each a line,
  exit 1`, and `underscoped: an edge the new table drops, or adds to a span whose text moved, is no line`.
- M13-merge-keeps-at-of-mixed-entry: `ledger arm: an entry one side moved keeps that side's at; one both sides moved loses it`.
- M14-plan-ignores-a-moved-table: `fail-safe: a changed gate or runner file runs every span`.
- M15-table-back-in-GATE_FILES: `a diff touching only tests/case_closures.json scopes to no script (the table is
  INERT, no gate file), while the same diff with tests/case_select.py runs every script`.

The harness ends `CASE-SELECT-P3 MUTANTS: ALL AS EXPECTED`. `prepr.sh`'s mutant draw covers only added `.py` lines
outside `tests/` and `dev/`, and this diff adds none.

## Null control

- `closure.select(["tests/case_closures.json"])` at the merge base fd489d16 returns `full` ("tests/case_closures.json
  changes the gate itself, so every closure is suspect"). At the head it returns `scoped` with `run == []`. The same
  call with `tests/case_select.py` added stays `full` at the head (the entities row's own null).
- `stale` on a fixture table recorded at the same text prints `CASES: FRESH` and lists nothing (the self-test row
  `stale null`). `underscoped` on equal tables prints nothing and exits 0 (`underscoped null`).
- The plan fixture with a valid `at` plans scoped (`fail-safe null: the same inputs with no trigger plan scoped`).

## Figures

- Self-test: `PYTHONPATH=tests/hastub python3 tests/case_select.py --self-test` at the head ends
  `CASE-SELECT SELF-TEST: PASSED (82 checks)`.
- `python3 tests/case_select.py stale --ref origin/main` (fd489d16) prints STALE for all four `SCRIPTS` members:
  features.py `blob moved, header ok, 20 of 253 spans moved`; entities.py `10 of 66`; features_plan.py
  `header moved, 2 of 2`; features_surface.py `1 of 2`. At the head, entities.py reads `11 of 67`, which is this
  PR's new span.
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir D` prints
  `MODE: FULL` (tests/case_select.py is a gate file). Run locally with `PYTHONPATH=tests/hastub`, all rc 0:
  `tests/closure.py selftest` (`ALL 118 closure shrink pins PASSED`), `tests/layout.py`,
  `tests/env_drift.py --claims-only fd489d16`, `tests/harness_headers.py`, `tests/structure.py`
  (`STRUCTURE RATCHET PASSED`), and the new entities span alone (`ALL 1 ENTITY CHECKS PASSED`). The whole
  `tests/entities.py` and `tests/features.py` are left to CI.
- Edit rate (carry edit-rate): `git log --first-parent --since='7 days ago' --oneline origin/main --
  tests/features.py tests/entities.py | wc -l` printed 47, against 103 for the same command with no paths, at
  2026-11-30T07:47Z. Part B's `N_S` and gain census were not taken (see above).
- Architecture score: `python3 tools/audit/archscore/score.py --diff fd489d1698a7` prints `Architecture score: dS
  +0.0000 NULL`.

## Red checks

none

## Forward-carry

- Part B (section 2 item 4 and section 4: the nightly `case-closures` job, its `REQUIRED_LANES` entry, the record
  writer and `automerge-check`, and the ci-autofix.md and standing-dispatch.md rows) is unbuilt, as is the
  section 6 gain census that gates it. Until a Linux recording replaces the table, every case-script plan reads
  FULL. Carry: R11-CI-CASE-SELECT-P3
- The gate-scoping.md line (design section 7, carry key-line: seats key on `CASES:` as on `MODE:`; `--cases` runs
  on Linux only and replaces; no seat writes `tests/case_closures.json`) waits for the owner to choose a payment or a
  `files_tokens` raise for that file. Carry: R11-CI-CASE-SELECT-P3
- Section 3 is built under the orchestrator's ruling, not the owner's answer. If the owner refuses it, revert
  `tests/closure.py`'s INERT entry and the entities row, and part B
  prices the right column of section 4. Carry: #3885

Roster carries of R11-CI-CASE-SELECT-P3 (origin/handoff/audit-r11-roster), by index:

- Carry 0 (7e76f77d, the table goes stale on every script edit): answered by the note's design, not by per-push
  recording (section 5 rejects that). With `at`, an entry recorded at an ancestor stays usable after an edit: a
  moved span runs as `edited`. Only a header move, a stray unit or an entry without a valid `at` gives FULL. The
  nightly re-record is part B, unbuilt. Re-measured edit count: `git log --first-parent --since='7 days ago' --oneline
  origin/main -- tests/features.py tests/entities.py | wc -l` printed 47 at fd489d16. Carry: R11-CI-CASE-SELECT-P3
- Carry 1 (f21fcf14, recorder overhead): nothing records on a pull request in this diff, and `record` is unchanged
  in cost. The runner re-measurement is still owed before part B's writer or any budget breach is cited.
  Carry: R11-CI-CASE-SELECT-P3
- Carry 2 and Carry 3 (FRACTION 0.3, pending owner ruling, one finding carried twice): this diff leaves `FRACTION`
  at 0.3. The ruling is still pending and decides part B's `g_S` (note section 8). Carry: R11-CI-CASE-SELECT-P3
- Carry 4 (c4718efc, part B unbuilt): this diff builds none of part B; the nightly `case-closures` job, its
  `REQUIRED_LANES` entry, the record writer, `automerge-check`, the two policy rows and the section 6 gain census stay
  with the carry. Carry: R11-CI-CASE-SELECT-P3

## Friction

- dispatch.step-ref: contradiction: the brief requires fast-forward-only pushes to the step ref, which held the
  previous seat's BLOCKED commit 98e2884f29 on another base, and deleting that ref was refused. The step was pushed
  as a checkpoint merge commit (parents 98e2884f29 and the code head, with the code head's tree). That commit is not
  on handoff/r11-ci-case-select-p3. Carry: dismissed: one-time for a re-dispatched topic
