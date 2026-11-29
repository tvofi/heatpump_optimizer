# Design note: R11-CI-CASE-SELECT-P3, revision 2: repair by whole-script re-record

- Code read at #3956's head `68b9c9b5cd3c8298a91be292d5624c8e68d74dd0` (the predecessor handoff, open) and at
  `origin/main` `b34a7a2386fce8a0d095fdcbfb2768c8f36d2356`. Neither has moved since revision 1. Inputs: approved
  `design/R11-CI-CASE-SELECT` 25fa1f76 (verdict b7e7f57f), `design/R11-CI-CASE-SELECT-P2` b8546515 section 3, P2's
  BLOCKED.md at e5449564, #3958. **No finder harness: owner report** (tvofi, 2026-11-25, quoted in the approved note).
- Revision 2 answers `design-verdict/R11-CI-CASE-SELECT-P3` 2921632b3c (revise 8b8bc38c). Point 1 is in sections 3
  and 4; point 2 in section 6; point 3 in section 6; point 4 in section 2; point 5 in sections 4 and 7; point 6 in
  section 1. The verdict's four carries are designed in, as named under "Notes for the fixer".
- This note replaces the approved note's section "CI re-recording" and its part P3. The per-span union is gone.

## 1. Why the approved P3 cannot ship as written (measured, reproduced by the review)

- **A union describes no text.** #3956's table is `merge_tables` over its Linux recording (ac9045c223) and main's
  Darwin `--cases --single` union for tests/features_plan.py (aee04b9c6b). Its `recorded_at`, dc73afe7b4, is an
  ancestor of neither head. Against that text at both `68b9c9b5` and `b34a7a23`, features.py has 14 of 253 spans
  moved and entities.py 6 of 66; both have their blob moved and their header equal. Even at dc73afe7 itself the table
  differs by 7 of 252 and 3 of 66. tests/features_plan.py has its header moved, so it reads FULL today.
- **The table is a gate file.** `tests/closure.py` `GATE_FILES` (line 534) lists `tests/case_closures.json`.
  `tools/ci/prelude.py` (lines 679-686) grades a light push to main "as a pull request over it would be". So any
  commit of the table runs FULL, wherever it lands: 7756.5 script-seconds over 36 scripts at `b34a7a23`.
- **PR-side span recording is over budget.** #3958 measured +11.4% on entities.py (850 s against 763 s, a local
  Linux pair) against the approved 10% cap. Carry overhead-ci re-measures it on a runner. Until then, recording
  stays nightly-only.
- **Edit rate.** 45 of 104 first-parent commits on main in the 7 days to 2026-11-29 touch features.py or
  entities.py: **0-13 a day** (UTC 11-22..29: 4, 0, 0, 13, 12, 5, 6, 5), from
  `git log --first-parent --since='7 days ago' origin/main -- tests/features.py tests/entities.py`.

## 2. Owning seam, shape and the invariant (point 4)

**Owner: `tests/case_select.py`**, the table's only writer and reader. Callers only: `tests/derive_closures.sh`
(the `--cases` arms), `.github/workflows/nightly.yml` (one new job), `tests/nightly_status.py` (registers the lane),
`tests/closure.py` (moves the table out of `GATE_FILES`, section 3), and `tools/ci/shards.py` (reads span seconds,
unchanged). tests.yml, `closures-autofix` and run.sh are not edited. No pull request ever writes the table.

**Invariant, restated to the weaker form, and enforced at read time.** Every entry is one whole-script `record`
(replace) of a single text: the blob of the script at commit `at`, an ancestor of the commit that reads it.
- Each entry gains `"at": <sha>`. `plan` adds one fail-safe: FULL `entry describes no ancestor text` unless
  `git merge-base --is-ancestor <at> HEAD` holds and `git rev-parse <at>:<script>` equals the entry's `blob`.
  Because this runs on every plan, it holds whenever and however the entry landed, so P's merge time needs no check
  of its own.
- **Why the weaker form is enough.** An entry recorded at an ancestor T and read at head H is the case #3956's plan
  already reads:
  - a span whose text moved since T runs as `edited`, its static `needs` taken from H's AST;
  - a header move gives FULL;
  - a changed unit in the script's closure that no span recorded gives FULL;
  - a span whose text is unchanged keeps the files and needs observed on T's text.
  The ec124bc293 counter-example needs one entry to mix edges from two texts. Whole-entry replace by one writer
  rules that out, and the `at` check refuses a hand-mixed entry.
- **The residual, stated.** A span unchanged since T may read a unit through production code edited after T. That
  ageing was present in the approved design too, where it had no bound. The nightly bounds it to one day.
  `CASE UNDER-SCOPED` measures it every night, and FULL main pushes catch any test it would hide.

1. `case_select.py stale [--ref R] [--out F]` (new). One line per `SCRIPTS` member:
   `CASES: STALE <script> -- blob moved, header ok|moved, <k> of <n> spans moved` or `CASES: FRESH <script>`. It
   writes the scripts to record into F.
2. `case_select.py underscoped --old T0 --new T1` (new). For each span with an equal `hash` in both tables, it prints
   `CASE UNDER-SCOPED <script> <span> -- <unit>|needs <id>` for each item that is in T1 and missing from T0. It
   exits 1 on any such line, and it never writes.
3. `derive_closures.sh --cases --single S` replaces the entry (line 200 drops `--union`). Off Linux, every `--cases`
   arm refuses. `record --union` (line 871) and `union_entry` (lines 720, 1364) are deleted. `merge_tables` stays.
   `record` keeps the committed entry when the script exits non-zero (carry recorder-rc).
4. **nightly.yml job `case-closures`** (schedule and workflow_dispatch on main, never `lanes=beat`, Linux, 120 min).
   - Run `stale` at main@T, record each stale script into a copy, and write `underscoped --old committed --new copy`
     to the job summary.
   - Then, per landing try: fetch main@T'; drop any script whose blob moved between T and T' (`skip-moved`); and
     write **only the re-recorded entries** onto T''s table, never the whole copy (carry land-onto-main).
   - Status: `CASE CLOSURES: changed|skip-fresh|skip-moved <script>|skip-failed-recording|skip-no-writer|
     skip-push-refused`. The job goes red on any status that leaves a repair owed and undone.

```
nightly (main @ T) -> stale -> record S (Linux, replace, at=T) -> underscoped(old, new) -> summary
   -> per try: fetch main @ T'; drop S if blob(T':S) != blob(T:S); write re-recorded entries onto T''s table
   -> land [P: record/case-closures PR, guard, approver App, author App merges | W: push main]
PR: run.sh -> case_select run --sample -> plan: at-check; moved span = edited; header moved = FULL
```

## 3. The table out of `GATE_FILES` (point 1's lever, BLOCKED.md section 5)

Classify `tests/case_closures.json` as unread by any test script (`INERT`, or whichever class `tests/entities.py`
accepts for such a file), and stop listing it in `GATE_FILES`.
- **Soundness.** The table is read only by `case_select.plan`, and the plan runs only on `pull_request` under
  `GATE_SCOPE=auto`. On every other event every span runs whatever the table says. So a commit that changes only the
  table cannot change any script's outcome on any run, and running scripts on it tests nothing.
- **What can be wrong is the table, not a test.** That is checked at read time (the `at` fail-safe, section 2) and
  nightly (`underscoped`).
- `tests/closures.json` at `b34a7a23` shows no script's closure reading the table (`closures` filtered on
  `tests/case_closures.json` is empty). The fixer re-checks that at the merge base, and adds an `INERT READS` check
  that keeps it that way.
- This departs from the approved 25fa1f76 ("The table is a gate file … a change to it runs the spans whose entry
  moved"). Running a moved entry's spans exercises the old table's selection, which no outcome depends on.
- `tests/closure.py` is code-owned (@tvofi). The edit is part A.

## 4. Landing and its price (points 1 and 5)

`rec` is the Linux recording of the stale scripts: about 1.1 × 4964 s (features.py 2235.0 + entities.py 2725.0)
when both are stale. Carry overhead-ci replaces the 1.1.

| writer | with section 3 | if section 3 is refused |
|---|---|---|
| **P** (primary) | rec + the record PR's scoped run, which selects no script + one light merge push | rec + 2 FULL (2 × 7756.5 s); 1 FULL only if the train lands it inside a batch whose push already runs FULL |
| **W** | rec + one light push | rec + 1 FULL |

- **P** is primary because, with section 3 in place, it costs about what W costs and needs no change to any
  identity. The `record-writer` environment's hpo-author App pushes `record/case-closures` under a lease and opens
  or updates one pull request, as `record-autofix` does.
- **Fix review under P, settled as a predicate** (the record-autofix precedent, nightly.yml lines 605-612). A record
  case pull request needs no fix review when `case_select.py automerge-check --pr N` passes at its live head. The
  check passes when:
  - the head branch is `record/case-closures`, authored by the hpo-author App;
  - the diff against its merge base is exactly `tests/case_closures.json`;
  - each changed entry passes the `at` check at the head;
  - only the job's re-recorded entries changed.
  A passing head is approved by the approver App and merged by the author App, pinned to that head, once its
  required checks pass. A refused head keeps the manual review. The rule text goes into
  `dev/governance/roles/standing-dispatch.md` beside "A `record/autofix` pull request is never dispatched a
  reviewer".
- **W**, chosen only by the owner, amends `dev/governance/decisions/0011-app-authored-identity.md` "Amendment: the
  ledger-writer App". That amendment fixes hpo-ledger's write set (`tests/mutation_ledger/killed_by/` "and nothing
  else"), its subject and its commit-set check (`drain_push_problems`). W widens all three:
  - the write set gains `tests/case_closures.json`;
  - a second subject, `ci: re-record case closures`;
  - a new `case_select.push_problems()` beside the write-set check: exactly one commit on main's tip, touching only
    the table.
  `tests/entities.py`'s `ledger` environment pins (around line 38972) extend with it. W is policy and the owner's.
  Unanswered means P.

## 5. Alternatives, and why they lost

- **The approved per-span union in `closures-autofix`.** It is unsound (section 1). It costs a FULL rerun per
  repaired PR while the table is a gate file, and it needs PR-side span recording.
- **Whole-script record on each editing PR** (P2's recorder). It failed P2's stop rule (BLOCKED.md section 3:
  `saved` was at most 21,342 s and 51,405 s, `cost` at least 99,550 s and 80,885 s). Two recorders on two texts
  also bring the counter-example back.
- **Record on every main push that edits a case script** (carry 7e76f77d). It means up to 13 landings a day (section
  1). Each costs rec (about 5460 s), plus up to 2 FULL runs if section 3 is refused. The nightly lands at most once a
  day.
- **Restore the blob arm.** At 0-13 edits a day a plan would read FULL for most of each day. The `at` check gives
  the same guarantee for any ancestor text instead of the merge base's alone.
- **Keep the table in `GATE_FILES` and price the FULL runs.** That is the table's right column. It stays as the
  fallback if section 3 is refused.

## 6. Stop rule, positive control, null control (points 2 and 3)

**Window and source.** The same 7 days as section 1. `N_S` is the number of tests.yml `pull_request` runs created
in the window (every attempt counts, because each one pays) whose `fast` job logs run script S rather than `SKIP` it.
Source: `gh api 'repos/tvofi/heatpump_optimizer/actions/workflows/tests.yml/runs?event=pull_request&created=<window>'`,
then each run's `fast` job logs. The harness is a new `dev/audit/harnesses/case_select_p3_gain.py`.

**Gain.** For each first-parent merge m in the window, plan S at m's own merge base and head, with m's three-dot
diff and its `HPO_CASE_SEED`, twice:
- on `aged`, the table as committed at m's merge base, which is what PRs read without P3;
- on `day`, a table recorded at main@(T−24h), with T the time of m's PR run: the oldest table P3 can hand a PR.
`g_S = mean over m of (seconds(plan on aged) − seconds(plan on day))`, using `day`'s span seconds.
`gain_day = Σ_S g_S × N_S / 7`. `cost_day` is the section 4 price of one landing a day for the writer and the
column in force. **Part B (section 2 item 4 plus section 4) ships only if gain_day > cost_day.** Otherwise the
figures go to the orchestrator, part B waits behind P2a/P2b or the owner's FRACTION ruling (carry b8ee0927), and
part A ships alone. At most one `day` recording per window day is needed (7 Linux recordings): the fixer records
them once and keeps them as an artifact.

**Positive control (must move).** Build `day_k` from `day` by planting k = 5 seeded spans that no plan on `day`
selects:
- each planted span gets a foreign `hash`, so it reads as `edited`;
- one further span loses one `files` unit that a window diff reaches.
`Σ(seconds(plan on day_k) − seconds(plan on day))` must equal the seconds of the spans that `plan` on `day_k` labels
`edited`, `forward` or `needed` beyond `day`'s plan, computed from the rule labels and not from the census. The
dropped-unit span must turn a window plan's `diff` row into no row. A harness that ignores its table prints 0 and
fails this control.

**Null controls (must not move).** The census with `day` against itself gives `gain = 0`. `stale` on a table
recorded at the same head prints `FRESH` for every script.

**Expected.** #3956 measured no saving on a fresh table (61 of 65 spans, lowest scoped plan 0.93 of seconds), so
part B is expected to fail today. It should pass once P2a/P2b land or FRACTION is ruled 0.

## 7. Parts, evidence, policy

- **Part A (always ships):**
  - items 1-3 and the `at` fail-safe;
  - section 3;
  - the tests and the policy text.
  **Part B:** item 4 plus the section 4 writer, gated by section 6.
- **Failing first:** a fixture `derive_closures.sh --cases --single` on a script whose new text no longer reads file
  X must drop X. At `68b9c9b5` it keeps X, because of the `--union` on line 200.
- **Self-test rows**, each with a mutant in a new `dev/audit/harnesses/case_select_p3_mutants.py`:
  - the replace (mutant: union);
  - `record` on a non-zero exit (mutant: write anyway);
  - each `stale` arm (mutant: drop the arm);
  - `underscoped`'s subset test (mutant: invert it; null: equal tables print nothing);
  - the off-Linux refusal (mutant: allow `--single`);
  - the `at` fail-safe: a foreign `at`, and an `at` whose blob differs (mutant: skip the check);
  - land-onto-main: main changes another entry between T and T' (mutant: write the whole copy);
  - the moved-blob drop (mutant: keep S);
  - `automerge-check`, one row per predicate clause (mutant: drop the clause).
  `tests/entities.py` gets a row: a table-only diff selects no script, which is section 3 and its mutant
  (re-list the table in `GATE_FILES`).
- **Nightly coupling.** `case-closures` joins `REQUIRED_LANES`. `tests/entities.py`'s record-writer pins (lines
  31851 and 31877) extend to the second job that mints that environment (carry record-writer-reach).
- **Policy (the owner approves before merge):**
  - `dev/governance/rules/ci-autofix.md`: a row for `CASES: STALE` and `CASE UNDER-SCOPED` (job `case-closures`,
    subject `ci: re-record case closures`), plus "no seat writes `tests/case_closures.json`; wait for the nightly,
    or dispatch it";
  - `dev/governance/rules/gate-scoping.md`: seats key on `CASES:` lines as on `MODE:` (carry key-line), and
    `--cases` runs on Linux only, replacing;
  - `dev/governance/roles/standing-dispatch.md`: the section 4 predicate;
  - `dev/governance/decisions/0011-app-authored-identity.md`, under W only;
  - `node tools/policy/rules_sync.mjs` regenerates `.claude/rules/*.md` and `.cursor/rules/*.mdc` (carry
    rules-sync).
- **Code-owned (@tvofi review), not policy:** `.github/workflows/nightly.yml`, `tests/nightly_status.py`,
  `tests/derive_closures.sh` and `tests/closure.py`. The roster's `files` drop tests.yml and add these, plus
  `tests/case_select.py` and `tests/entities.py`.

## 8. If #3956 merges differently

- **Merged as at `68b9c9b5`:** this note as written. The first nightly replaces #3956's merged table. Its entries have
  no `at`, so they read FULL until then.
- **Merged with the blob arm restored:** the `at` check makes it redundant. With it, the aged reading turns FULL at
  main's first edit, so `g_S` falls to the hours between a landing and the next edit (0-13 a day). Re-price under
  section 6, where W with a per-edit trigger is the only shape left.
- **FRACTION ruled 0 first:** `aged` and `day` both plan fewer spans, and `g_S` rises. Re-run section 6.
- **Closed unshipped:** no plan reads the table. Part A still ships (it removes the union path that wrote main's
  table), and part B does not (`gain = 0`).

## Notes for the fixer

- Carry: R11-CI-CASE-SELECT-P3 (item new-script) -- a new `SCRIPTS` member has no entry and reads FULL "has no entry"
  until the nightly records it. Never `--cases --single` it from a seat.
- Carry: R11-CI-CASE-SELECT-P3 (item recorder-rc) -- designed in, section 2 item 3; its mutant is in section 7.
- Carry: R11-CI-CASE-SELECT-P3 (item edit-rate) -- re-measure the 7-day edit count, the header-move count and `N_S`
  at the merge base; never carry section 1's figures.
- Carry: R11-CI-CASE-SELECT-P3 (item rules-sync) -- designed in, section 7.
- Carry: R11-CI-CASE-SELECT-P3 (item land-onto-main) -- designed in, section 2 item 4; its mutant is in section 7.
- Carry: R11-CI-CASE-SELECT-P3 (item record-writer-reach) -- designed in, section 7 (entities.py lines 31851, 31877).
- Carry: R11-CI-CASE-SELECT-P3 (item overhead-ci) -- re-measure the recorder overhead on a runner (the `fast` shard's
  script seconds, recorded against unrecorded) before section 4's 1.1 or any budget breach is cited.
- Carry: #3885 (item writer-decision) -- W, and whether section 3 is accepted, are asked before the build. W
  unanswered means P. Section 3 refused means the right column of section 4.
