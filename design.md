# Design note: R11-CI-CASE-SELECT-P4 (part B of design/R11-CI-CASE-SELECT-P3 708c6fc7): the section 6 census refuses it

- **Outcome: stop.** Section 6 of the approved note (verdict 723dcd9c39) ships part B only if gain_day > cost_day.
  Measured below: **gain_day <= 160 s/day** (upper bound, a table with no moved span) and **0 s/day** on a 38-commit
  old table, against **cost_day >= 1599 s/day**. Part B is not built. The figures go to the orchestrator, part B
  waits as section 6 says, and part A (#3980, 4ef8f59891) stands alone. No fixer dispatches on this note.
- Code read at `origin/main` da4b59e381 (part A merged; `after` is empty, so there is no predecessor handoff).
  origin/main moved to bcdc0fd21b while the census ran. Neither tests/case_select.py nor tests/run.sh changed
  between the two. Inputs: P3's note and verdict, #3885's carry file, the five carries this group holds.
  **No finder harness: owner report**, as in P3.

## 1. State after part A (why aged = FULL)

- No entry in tests/case_closures.json carries `at`, so `ancestry_problem` makes every plan FULL. Evidence:
  run 46461587341, job 142000634460, prints `CASES: PLAN tests/features.py -- FULL (entry describes no ancestor
  text: the entry carries no recording commit `at`)`. `case_select.py stale` at da4b59e381 prints STALE for all
  four case scripts (features.py 28 of 253 spans moved, entities.py 22 of 67).
- Without part B nothing writes `at`, so `aged` in section 6 is FULL on every run. This is the largest gain part B
  could ever be credited with.

## 2. The census (section 6, as run), and two departures from it

**Window.** 2026-11-23T17:23:10Z to 2026-11-30T17:23:10Z, 111 first-parent commits on main.

**Departure 1: the run source.** Section 6 names tests.yml `pull_request` runs. tests.yml has had none since
2026-10-24, because it is now a `workflow_call` unit that .github/workflows/ci.yml calls as job `tests` (ci.yml
line 237). The census therefore reads ci.yml `pull_request` runs: 1317 in the window (679 `CI edit`, which have no
`fast` job, 4 `CI label`, 2 unnamed, 632 `CI code`, 966 attempts).

**Departure 2: `day` from proxies, not 7 Linux recordings.** A seat off Linux cannot record (`--cases` refuses).
The census brackets `day` with two proxies:
- `fresh` (upper bound) is the committed table with `at`, `blob` and `header_hash` set to HEAD's and every span hash
  set to HEAD's text, so no span reads `edited`. No nightly can deliver this, because both scripts are edited every
  window day.
- `aged` is the committed Darwin table (recorded_at dc73afe7, 38 first-parent commits old) with only
  `at`/`blob`/`header_hash` set to HEAD, so its moved spans read `edited`.

A Linux recording changes the `files`/`needs` edges. It cannot lift the bound below, because a plan's FULL arms
are table-independent and `fresh` already has no moved span.

**Per run.** For each `CI code` run (pr, sha, created):
1. main@T is main's first-parent commit at `created`, and mb is merge-base(main@T, sha);
2. the changed files are `git diff --name-only mb sha` (three-dot);
3. scope is `closure.select` over those files, with the closures committed at mb;
4. S counts in N_S unless that scope is scoped and skips S;
5. `case_select.plan(S, files, "<pr>-<sha>", FRACTION, table, scope)` is run on each proxy;
6. g = (1 - planned share of span seconds) x the runner seconds of S.

Runner seconds are taken from job logs 142000634460 (`run tests/features.py --sample (718s)`, FULL) and its
sibling shard (`run tests/entities.py --sample (881s)`).

| at FRACTION 0.3 | N_S (runs) | runs with any saving | sum g, `fresh` | sum g, `aged` |
|---|---|---|---|---|
| tests/features.py | 510 | 24 | 861 s | 0 s |
| tests/entities.py | 561 | 40 | 256 s | 0 s |

**gain_day <= (861 + 256) / 7 = 160 s** on `fresh` and **0 s** on `aged`. The bound would scale to 244 s if
every re-attempt (966/632) also paid the same plan.

**Why so little.** At least 525 of the 1071 script-runs are FULL whatever the table says:
- 142: the header reads custom_components/heatpump_optimizer/coordinator.py;
- 114: tools/ci/selftest_closures.json is a span-level gate file;
- 88: the diff moves tests/case_closures.json;
- 80: the script-level scope is FULL;
- 57: the header reads custom_components/heatpump_optimizer/const.py;
- 44: .github/workflows/ci.yml.
These are the six largest reasons. On `fresh`, the scoped plans saved at most 13.2% of seconds (features.py) and
1.4% (entities.py), through the 0.3 draw and its `needed` producers. The mean per-run upper g is 1.7 s and 0.5 s.

**cost_day.** One landing a day, writer P, section 3 in force (the table is `INERT` at da4b59e381):
- rec >= the plain runner seconds of the two stale scripts, 718 + 881 = **1599 s**;
- both scripts are stale every day: first-parent edits to them per UTC day were 0, 0, 13, 12, 5, 6, 7, 8
  (11-23..30), from `git log --first-parent --since=<window start> origin/main -- tests/features.py tests/entities.py`;
- with carry f21fcf14's local overhead (+6.8%, +11.4%) the point figure is 1748 s;
- the record PR's scoped run and one light push only add to it.

**Verdict: 160 < 1599, stop.** The bound sits about ten times under the cost.

**Null control.** `fresh` against itself gives g = 0 by construction. `stale` at da4b59e381 printed no `FRESH`
(the table was recorded at another commit), which is the expected reading.

**Positive control.** The `fresh` and `aged` proxies differ only in span hashes, and they move g from 1117 s to
0 s over the same runs and seeds, so the census reads its table. Section 6's planted-span control stays with the
fixer's harness (P3 verdict carry control-precondition).

**FRACTION, pending owner ruling (not decided here).** The same census at FRACTION 0, as information for the
ruling. Same runs, seeds and tables:
- features.py: sum g on `fresh` is 15230 s (24 runs save anything; 1.0 at most), on `aged` 0 s;
- entities.py: 426 s on `fresh`, 0 s on `aged`;
- so gain_day <= (15230 + 426) / 7 = **2237 s** on `fresh` and **0 s** on `aged`.
At 0.3 the stop holds at both ends of the bracket. At 0 the bracket straddles cost_day (0 < 1599 < 2237), so the
census can no longer decide on proxies. It would need section 6's seven Linux `day` recordings. The ruling decides
whether that measurement is worth running; it does not by itself ship part B.

## 3. What would reopen part B

- Part B re-gates when the owner rules FRACTION (then with the Linux `day` recordings, section 2), or when the FULL
  arms above shrink. The two largest arms are the
  header reading the coordinator and const modules and tools/ci/selftest_closures.json as a gate file. That is P2a/P2b's
  ground, and each is a design question of its own.
- Re-run this census at that merge base. The census is the five steps above, applied to the window's ci.yml `CI
  code` runs; the seat that re-runs it lands it as section 6's harness under dev/audit/harnesses/.
- The ship condition is unchanged: sum over S of (mean g_S x N_S / 7) > rec. In the window, that needed a mean g
  of about 10 s per script-run, against the 0.5-1.7 s measured.

## Notes for the fixer

- Carry: R11-CI-CASE-SELECT-P3 (items 7e76f77d) -- re-measured: 51 of 111 first-parent commits in the window edit
  tests/features.py or tests/entities.py, 0-13 a UTC day. The per-edit re-record stays rejected (P3 section 5).
  The nightly shape stands, and part B is refused by section 2's census.
- Carry: R11-CI-CASE-SELECT-P3 (items f21fcf14) -- not re-measured on a runner: nothing records, on a pull request
  or nightly, while part B is refused. The cost bound above does not use the overhead; the point figure does.
  Re-measure before part B is next priced.
- Carry: R11-CI-CASE-SELECT-P3 (items b8ee0927) -- pending owner ruling: the case sample fraction, 0.3 is the
  design's figure (`case_select.FRACTION`). Section 2 gives the FRACTION 0 census as information only. This note
  does not decide it.
- Carry: R11-CI-CASE-SELECT-P3 (items c4718efc) -- the section 6 census is run (section 2) and refuses part B. The
  nightly `case-closures` job, its REQUIRED_LANES entry, the record writer, automerge-check and the ci-autofix.md
  and standing-dispatch.md rows stay unbuilt. Every case-script plan reads FULL until they ship, as today.
- Carry: R11-CI-CASE-SELECT-P3 (item shard-timeout) and (item control-precondition) -- both bind automerge-check
  and section 6's harness, so they ride with part B unchanged.
