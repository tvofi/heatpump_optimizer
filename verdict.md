Design review: approve 708c6fc73ce6bef3c24f85f51ab28f2282e30ed8

Group R11-CI-CASE-SELECT-P3 (#3885), round 2. This review covers only the delta, `git diff 8b8bc38c 708c6fc7`,
which is a fast-forward. Round 1 was revise 8b8bc38c (2921632b3c). Code was read from detached worktrees at
origin/main b34a7a2386 and at #3956's head 68b9c9b5cd. Neither has moved since round 1.

## Round-1 points

1. W/P cost: resolved. Section 4 prices both writers in two cases, with the table out of `GATE_FILES` and with it
   still in. P costs rec plus 2 FULL (1 when batched), W costs rec plus 1 FULL, and the lever brings both down to
   rec plus a scoped run that selects no script.
2. Gain baseline and per-day scale: resolved. Section 6 compares against a `day` table recorded at main@(T-24h).
   The run rate `N_S` comes from tests.yml `pull_request` runs whose `fast` log runs S, over the same 7 days.
3. Positive control: resolved. Planted foreign hashes plus one dropped unit, with the expected value computed from
   `plan`'s labels rather than from the census, so a harness that ignores its table fails it. A wording carry is
   below.
4. Invariant under P: resolved, and more strongly than asked. The `at` fail-safe runs on every plan: `merge-base
   --is-ancestor <at> HEAD`, and `rev-parse <at>:<script>` must equal `blob`. So it holds however and whenever an
   entry lands. The `fast` job checks out with `fetch-depth: 0` (tests.yml line 266), so `at` is resolvable on CI.
5. Policy list: resolved. The 0011 amendment comes under W only, together with `push_problems()` and the ledger
   pins. The P fix-review predicate goes in `standing-dispatch.md` and follows the record-autofix precedent.
6. Edit rate: resolved. The note now says 0-13 a day, using my UTC series.
Carries rules-sync, land-onto-main, record-writer-reach and overhead-ci are designed in at the places the note
names.

## The new lever: `tests/case_closures.json` leaves `GATE_FILES` (section 3)

- **No closure reads it at b34a7a23.** This is measured and also holds at 68b9c9b5. Across all 35 entries of
  `tests/closures.json` `closures`, no entry contains `tests/case_closures.json`, and `inert_reads` holds no
  `case_` path. The trace does record JSON gate files: 2 scripts read `tests/closures.json` and 3 read
  `tests/run.sh`. So the zero is a real reading, not a filter artefact. `entities.py` and `doc_claims.py` list
  `tests/case_select.py` only. `entities.py` runs `case_select.py --self-test` as a child process. The self-test
  opens `ROOT/<script>` (the span-count rows) and fixture tables, never the committed table. The Linux recording
  follows children (`strace -f`, closure.py lines 15-19). Today the file classifies as gate and not inert.
- **Can a table-only commit change a test outcome on any event?** Only through how many spans a later PR samples.
  The commit's own run has nothing in it that depends on the table.
  - `pull_request` with `auto`: today a table-only diff runs everything, through GATE_FILES at script level and
    `plan`'s "changes how every span runs" at span level. That run executes unchanged code, so it tests nothing
    that depends on the table.
  - push, a light push graded as a pull request, dispatch, nightly: `run.sh` `cases_sampled` needs
    `HPO_CI_EVENT=pull_request` and `GATE_SCOPE=auto`, and tests.yml line 461 exports `HPO_CASE_SEED` only on
    `pull_request`. A missing seed is a fail-safe, so every span runs and the script runs whole.
  - A malformed table, or one at another version, `load`s as None, so FULL.
  - The other reader is `tools/ci/shards.py` (line 223). It uses span seconds only to pack shards. Each script is
    assigned to exactly one shard, and each shard runs only the scripts run.sh's own scope plan selects, so the
    union of what runs is unchanged. A residue is carried below.
  The claim is sound.

## Notes for the fixer (carried)

- Carry: R11-CI-CASE-SELECT-P3 (item inert-wording) -- closure.py's docstring defines `INERT` as "nothing in the
  gate reads it", but `case_select.plan` and `tools/ci/shards.py` do read the table. The `INERT` entry's comment must
  name both readers, and say that the table is an input to selection and packing and to no test outcome. Otherwise
  use a class `tests/entities.py` accepts with that meaning.
- Carry: R11-CI-CASE-SELECT-P3 (item shard-timeout) -- once the table is out of `GATE_FILES`, a table whose span
  seconds under-price features.py or entities.py first meets packing on the next run. One shard could then pass the
  `fast` job's 100-minute timeout (tests.yml line 249). Either have `automerge-check` refuse a re-recorded entry
  whose span-second sum moved more than a stated share from the committed one, or record why no such bound is needed.
- Carry: R11-CI-CASE-SELECT-P3 (item control-precondition) -- section 6's "k = 5 seeded spans that no plan on `day`
  selects" cannot be met across the whole window. At FRACTION 0.3 over about 100 merges, a span left out of every
  merge's plan has probability about 0.7^100. Read it as per merge m: plant among the spans m's plan on `day` leaves
  out.
