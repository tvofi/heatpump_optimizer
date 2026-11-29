# Design note: R11-CI-CASE-SELECT-P3, revision 1: repair by whole-script re-record

- Code read at #3956's head `68b9c9b5cd3c8298a91be292d5624c8e68d74dd0` (the predecessor handoff, open) and at
  `origin/main` `b34a7a2386fce8a0d095fdcbfb2768c8f36d2356`. Inputs: approved `design/R11-CI-CASE-SELECT` 25fa1f76
  (verdict b7e7f57f), `design/R11-CI-CASE-SELECT-P2` b8546515 section 3, P2's BLOCKED.md at e5449564, #3958 (closed
  unshipped). **No finder harness: owner report** (tvofi, 2026-11-25, quoted in the approved note).
- This revision replaces the approved note's section "CI re-recording" and its part P3. The per-span union is gone.

## 1. Why the approved P3 cannot ship as written (measured)

- **A union describes no text.** P2 b8546515 section 3: edges recorded on two texts, united, are not a recording of
  the merged text. #3956's own head shows it: its table is `merge_tables` over its Linux recording (ac9045c223) and
  main's Darwin `--cases --single` union for tests/features_plan.py (aee04b9c6b). `recorded_at` is dc73afe7b4, an
  ancestor of neither `68b9c9b5` nor `b34a7a23`. Against that table, both at `68b9c9b5` and at `b34a7a23`:
  features.py has its blob moved, header equal, and 14 of 253 spans moved; entities.py has its blob moved, header
  equal, and 6 of 66 spans moved (`case_select.split` over `git show <ref>:<script>`, comparing each span's `hash`).
- **A PR-side recording costs a FULL rerun.** `tests/case_closures.json` is in `tests/closure.py` `GATE_FILES`, so a
  bot commit of it makes the PR's next run FULL (BLOCKED.md section 1). At `b34a7a23` FULL is 7756.5 script-seconds
  over 36 scripts (`tests/closures.json` `recorded`).
- **PR-side span recording is over budget.** Overhead +11.4% on entities.py (carry f21fcf14). The approved note's
  own rule then applies: "≤10% of script seconds, or recording moves to the nightly alone".
- **Edit rate.** 45 of 104 first-parent commits on main in 7 days (2026-11-22..29) touch features.py or entities.py,
  2-15 a day (`git log --first-parent --since='7 days ago' origin/main -- tests/features.py tests/entities.py`).

## 2. Owning seam and shape

**Owner: `tests/case_select.py`**, the table's only writer and reader. Callers only: `tests/derive_closures.sh`
(`--cases` arms), `.github/workflows/nightly.yml` (one new job), `tests/nightly_status.py` (registers the lane),
`tools/ci/shards.py` (reads span seconds, unchanged). `tests/closure.py` changes only if `tests/entities.py` asks for a
new file's classification. tests.yml, `closures-autofix` and run.sh are **not edited**: no PR ever writes the table.

**Invariant (new): one writer, one text.** Every entry in `tests/case_closures.json` comes from one whole-script
`record` (replace, never `--union`), run on Linux, of exactly the blob `origin/main` holds for that script when the
entry lands. Between recordings the table only ages. #3956's plan reads an aged table conservatively: a moved span
is `edited`, its static `needs` come from the head's AST, and a header move or an unrecorded closure file gives FULL.

1. `case_select.py stale [--table T] [--ref R]` (new). Per `SCRIPTS` member, one line:
   `CASES: STALE <script> -- blob moved, header ok|moved, <k> of <n> spans moved` or `CASES: FRESH <script>`. Exits 0.
   It prints the scripts to record, one per line, into `--out F`.
2. `case_select.py underscoped --old T0 --new T1` (new). For each span whose `hash` is equal in both tables, it prints
   `CASE UNDER-SCOPED <script> <span> -- <unit>` for each unit in T1's `files` missing from T0's, and
   `... needs <id>` for each missing need. It exits 1 on any such line. It reports and never writes.
3. `tests/derive_closures.sh --cases --single S` **replaces** S's entry (line 200 drops `--union`). Off Linux, every
   `--cases` arm refuses, not only the full one. `record --union` and `union_entry` are deleted: no caller is left.
   `merge_tables` (the `ledgermerge` arm) stays. With one writer it meets only its own branch.
4. **nightly.yml job `case-closures`**: schedule and workflow_dispatch on main, never `lanes=beat`, Linux, timeout
   120 min. Steps: run `stale` against the head; record each stale script with `record` (replace) into a copy;
   `underscoped --old committed --new copy` into the job summary; then land the copy (section 3). A script whose
   recording exits non-zero keeps its committed entry, and the job's status is `skip-failed-recording`. Status line:
   `CASE CLOSURES: changed|skip-fresh|skip-moved <script>|skip-failed-recording|skip-no-writer|skip-push-refused`.
   It goes red on every status that leaves a repair owed and undone, in ci-autofix.md's grammar.

```
nightly (main @ T) -> stale -> record S (Linux, replace) -> underscoped(old, new) -> summary
   -> fetch main @ T'; blob(T':S) != blob(T:S) ? drop S (skip-moved) : keep
   -> land table [W: push main | P: record/case-closures PR -> train]
PR: run.sh -> case_select run --sample -> plan(table aged since T): moved = edited, header moved = FULL
```

## 3. Landing: one code path, two writers (decision: owner, before build)

- **W, the main-side writer** (preferred; P2 b8546515 section 3 left it "decision: owner"). The `ledger` environment's
  App pushes to main fast-forward, as `mutation-ledger-push` does. Its write set is `{tests/case_closures.json}`,
  checked as `drain_write_set_problems` checks its own (three tries, re-fetch, the moved-blob drop per try). Cost:
  the recording only. A table-only push to main is light (`tools/ci/prelude.py`). This extends a writer's grant, so
  it is decision 0011's: owner.
- **P, the fallback** (no identity change). The `record-writer` App (hpo-author) pushes `record/case-closures` with
  a lease and opens or updates one pull request, as `record-autofix` does. The train merges it. Its CI is FULL once
  per landing (7756.5 s at `b34a7a23`). Whether a generated table pull request needs a fix review is decided with the
  policy edit (section 6).

## 4. Alternatives, and why they lost

- **The approved per-span union in `closures-autofix`.** It is unsound by section 1, it costs a FULL rerun per
  repaired PR, and it needs per-span recording on PRs, which is over budget.
- **Whole-script record in `closures-autofix` on each editing PR** (P2's recorder). P2's stop rule failed for both
  scripts: the upper bound on `saved` was 21,342 s and 51,405 s, against a lower bound on `cost` of 99,550 s and
  80,885 s (BLOCKED.md section 3). Two recorders on two texts also bring back ec124bc293's counter-example.
- **Record on every main push that edits a case script** (carry 7e76f77d). At 2-15 edits a day, under P that is up
  to 15 FULL record PRs a day. Under W it is up to 15 recordings a day, each about 1.1 × 4964 s. The nightly records
  at most once per script per day, and the plan's aged reading is sound in the meantime.
- **Restore the approved blob arm** (FULL when the blob matches neither merge base nor head). At this edit rate every
  plan would read FULL for most of each day. #3956 dropped it for that reason, and the one-writer invariant makes the
  per-span arms sufficient.

## 5. Stop rule and null control

Over `ci3885_sampling.py census 30` at the fixer's merge base, on the same diffs and seeds, with the table freshly
recorded (`fresh`) and as it would have aged without P3 (`aged`, the committed one):
`gain = Σ (seconds(aged plan) − seconds(fresh plan))`, scaled to per day; `cost = recording seconds per day`, plus,
under P, one FULL run per landing. **Part B (sections 2.4 and 3) ships only if gain > cost.** Otherwise the figures go
to the orchestrator, part B waits behind P2a/P2b or the owner's FRACTION ruling, and part A ships alone.
- **Null control:** the census with `fresh` against itself prints identical plans, so `gain = 0`. That shows the
  harness does not invent a gain. Second null: `stale` over a table recorded at the same head prints FRESH for every
  script.
- **Expected:** #3956 measured no saving even on a fresh table (61 of 65 spans, lowest scoped plan 0.93 of seconds).
  So part B is expected to fail today and to pass once P2a/P2b land or FRACTION is ruled 0 (carry b8ee0927).

## 6. Parts, evidence, policy

- **Part A (always ships):** items 1-3, tests, and the policy text. **Part B:** item 4 plus section 3, gated by
  section 5.
- **Failing first:** a fixture run of `derive_closures.sh --cases --single` on a script whose new text no longer reads
  file X. The entry must lose X. At `68b9c9b5` it keeps X (the `--union` on line 200).
- **Self-test rows** in `tests/case_select.py --self-test`, each with a mutant in a new
  `dev/audit/harnesses/case_select_p3_mutants.py`:
  - the replace (mutant: union);
  - each `stale` arm: blob, header, span (mutant: drop the arm);
  - `underscoped`'s subset test (mutant: invert it), with the null that equal tables print nothing;
  - the off-Linux refusal (mutant: allow the `--single` arm);
  - the moved-blob drop and the write-set check (mutant: skip each), on a fixture repo whose main moves S between
    record and land.
- **Nightly coupling:** `case-closures` joins `REQUIRED_LANES`, and `tests/entities.py`'s derived pin moves with it.
- **Policy, owner approves before merge:**
  - `dev/governance/rules/ci-autofix.md`: a row for `CASES: STALE` / `CASE UNDER-SCOPED` (job `case-closures`,
    subject `ci: re-record case closures`), and "no seat writes `tests/case_closures.json`; wait for the nightly or
    dispatch it".
  - `dev/governance/rules/gate-scoping.md`: key on `CASES:` lines as on `MODE:` (carry key-line), and `--cases` runs
    on Linux only, replacing.
  - `.cursor/rules/` regenerated by `node tools/policy/rules_sync.mjs`.
- **Code-owned (@tvofi review), not policy:** `.github/workflows/nightly.yml`, `tests/nightly_status.py`,
  `tests/derive_closures.sh`. tests.yml is untouched, so the roster's `files` drop it and add these.

## 7. If #3956 merges differently

- **Merged as at `68b9c9b5`:** this note as written. The first nightly replaces #3956's merged table.
- **Merged with the blob arm restored:** the aged reading becomes FULL from the first main edit. A nightly landing
  then scopes only until main's next edit (2-15 a day), so part B needs W with a per-edit trigger, re-priced under
  section 5.
- **FRACTION ruled 0 before merge:** `gain` rises (features.py plans 0 spans on non-production diffs, P2's `prs`
  rows). Re-run section 5 first.
- **Closed unshipped:** no plan reads the table. Part A still ships, because it removes the union path that wrote
  main's table. Part B does not ship (`gain = 0`).
- **Its table re-recorded again before merge:** no change. `stale` reads whatever lands.

## Notes for the fixer

- Carry: R11-CI-CASE-SELECT-P3 (item new-script) -- a new `SCRIPTS` member has no entry, so #3956's plan reads FULL
  "has no entry" until the nightly records it. Never `--cases --single` it from a seat.
- Carry: R11-CI-CASE-SELECT-P3 (item recorder-rc) -- `record` writes the entry even on a non-zero script exit (it
  returns `rc` after `save`). Part A makes it keep the committed entry on a non-zero exit. Mutant: write anyway.
- Carry: R11-CI-CASE-SELECT-P3 (item edit-rate) -- re-measure the 7-day edit count and the header-move count at the
  merge base; never carry the figures in section 1.
- Carry: #3885 (item writer-decision) -- W or P is the owner's call, asked before the build. Unanswered at build
  time means P.
