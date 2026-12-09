R11-CI-RATE-BUDGET-P2: churn_guard backs off a rate-limit refusal until its reset (part 2 of R11-CI-RATE-BUDGET, part 1 merged as #4177; carry item b3addf43).

Re-measured at merge base 0f62c9d2cc74fede129f514a484e58f5d0f5da92: `git grep -n -iE "rate|403|429" 0f62c9d2cc -- tools/audit/seat/churn_guard.py` prints only `pushes`' `enumerate` line (110), so no back-off existed.

Change: `gh_pages`, the guard's one gh read path (the open-pull-request list and each main merge's check-runs), hands a failed read's output to `gh_read.refusal_wait` (part 1's owner of the rate rule: a 429 or a 403 naming a rate limit; its reset from the response, else the free `rate_limit`; 60 s for a secondary limit). A refusal raises `RateLimited` (an `Unreadable`), which ends the pass at that read: `scan` prints one `churn: UNREADABLE <what>: rate limited, no read before <UTC>` line, rc 2, and writes only `not_before` into the memory, every other key as loaded. A pass before `not_before` prints `churn: UNREADABLE held: rate limited, no read before <UTC>`, rc 2, with zero reads; the first pass at or past it reads and drops the key. Any other failure is today's UNREADABLE line with no memory written. The beat row (`beat_jobs.py` `churn`) and `owed_unactioned.py --churn` key on the `churn: UNREADABLE` prefix and rc, so both new lines reach them unchanged.

Alternatives: (a) sleeping until the reset inside the pass loses to the beat row's 300 s timeout (a primary reset is up to an hour away), and no caller loops in-process (`grep -rn churn_guard` finds one runtime caller, `beat_jobs.py`'s churn row, every 900 s), so nothing sleeps; (b) a second classifier in churn_guard would copy gh_read's rule; (c) classifying `owed-reds`' failure is unreachable: `merge_train.py owed-reds` prints `REFUSE proof: could not read ... required contexts` with no gh status line, so `refusal_wait` reads None there (a site added for it was removed as dead code).

## Head

6e002f13a48230553fb23ee1988ca4a60f08fc7e, measured against origin/main 0f62c9d2cc74fede129f514a484e58f5d0f5da92 (2026-12-09 UTC).

## Mutation proof

`python3 -I tools/audit/seat/mutant_run.py --probe --diff 0f62c9d2cc...HEAD --mutant '<site>' --cmd 'python3 -I tools/audit/seat/churn_guard.py --self-test'` (every production line is added, so `--list` draws no LINE_REVERT; the classification, the hold comparison and the refusal call are mutated):

    PROOF tools/audit/seat/churn_guard.py:302 CALL_DEL: killed by tools/audit/seat/churn_guard.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/churn_guard.py:427 CMP_BOUND: killed by tools/audit/seat/churn_guard.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/churn_guard.py:114 STMT_DEL: killed by tools/audit/seat/churn_guard.py, which the diff changed; green on the head and on an inert edit

Every drawn mutant of the production file: `mutant_run.py --diff 0f62c9d2cc...HEAD --path tools/audit/seat/churn_guard.py --cmd <the self-test's cases alone, without its MUTANTS loop>` draws 22 and prints no `SURVIVED`, rc 0. The first run left one survivor, `426 CONST_SWAP held = mem.pop(NOT_BEFORE, 1)` (the literal default 0 was equivalent for any real clock); the default is now `now`, which holds nothing and has no literal.

The self-test's in-tree harness adds six mutants, each killed by its named case: `rate_classify` (the raise dropped), `rate_reset_arith` (`until = now`), `rate_held` (the hold off), `rate_held_boundary` (`<=`), `rate_cleared` (`pop` to `get`), `rate_persisted` (the not_before write dropped).

Failing first: the head's `churn_guard_selftest.py` against main's `churn_guard.py` (a `git archive origin/main` copy) prints `churn_guard self-test: 159 checks, 18 failed`: 12 back-off cases (each rate-limit pass's line, not-before, the held pass's zero calls, the check-runs refusal, both reset-boundary passes) and the 6 new mutants whose sites are absent; at the head, `159 checks, 0 failed`.

## Null control

- With no refusal the fix changes no output: `churn_guard.py replay --fixture tools/audit/seat/fixtures/churn_3907 --now <t>` at main's copy and the head's, `cmp` of the two outputs: identical at 2026-12-04T21:00:00Z (2 lines, sha1 cdc3005f07f6) and 2026-12-05T19:55:00Z (2 lines, sha1 8f3e122d5dc0).
- Every other failure is today's path: the cases `backoff null: <x> is today's UNREADABLE line, no rate_limit read, no memory` for a permission 403, a 404, a 502, a transport error and no output (1 read each, no memory file), and an rc 0 page whose body quotes a rate-limit status line is read, not refused (`gh_read.GH_STATUS` is anchored at a line's start).
- The pre-existing 132 checks pass unchanged at the head.

## Figures

- Reads per pass under a primary-limit 403 on the first read, two scans 60 s apart (scratch driver: `calls_probe.py <seat dir> limit|null`, one-off, not tracked): main: pass 1 1 read, pass 2 1 read (re-calls); head: pass 1 2 calls (the read, then the free `rate_limit`), pass 2 0 calls, one held line. Null control (a permission 403): 1 and 1 at both ends.
- `churn_guard self-test`: 159 checks, 0 failed at the head (132 at main plus 21 back-off cases and 6 mutants).
- Class enumeration (fixer.md step 8), `grep -rn -E "rate_limit|RateLimited|rate_wait|below_floor|X-RateLimit" tools/audit/seat tools/ci`, every seam by file:
  - `tools/audit/seat/churn_guard_selftest.py`: closed in this diff (its cases).
  - `tools/audit/seat/gh_read.py`: the rule's owner (`rate_limited`, `rate_wait`, `refusal_wait`, `budget`, `below_floor`), consumed here, unchanged.
  - `tools/audit/seat/cloud_dispatch.py` and `instruments/cloud_dispatch.py.md`: already guarded (part 1's pacer, #4177).
  - `tools/audit/seat/corpus_mirror.py` and its doc: already guarded (`below_floor` before each batch, `rate_wait` on a refusal).
  - `tools/audit/seat/sweep_driver.py`, `sweep_driver_selftest.py` and its doc: already guarded (reads `/rate_limit` before each poll, backs off below 20 % and on a 403).
  - `tools/audit/seat/ci_probe.py` and its doc: already guarded (refuses below 20 % or on an unread `/rate_limit`).
  - `tools/audit/seat/orchestrator_tick.py`: already guarded (its `RATE_FLOOR` on `rate_limit`).
  - `tools/audit/seat/gh_calls.py`: a counter (`rate_limit` classed free); makes no read loop.
  - `tools/ci/ghapi.py` and its callers `gate.py`, `prelude.py`, `codescan_wait.py`, `sweep.py`, `sweep_selftest.py`, `alert_list.py`, `alert_list_mutants.sh`: already guarded (`RateLimited` carries `X-RateLimit-Reset` and propagates).
  - `tools/ci/selftest_closures.json`: the entry `dev/audit/harnesses/r10_dead_rate_limit.py`, a closure record, no read.
- Predicate domain (`refused` via `refusal_wait`), the self-test's corpus at the head: 3 refusals (primary 403, 429, secondary 403) and 6 non-refusals (permission 403, 404, 502, transport error, empty output, an rc 0 body quoting a status line): 9 inputs, each with its expected answer.
- Gate scope: `python3 tests/closure.py select --diff 0f62c9d2cc`: `MODE: SCOPED -- 0 script(s) run, 40 scoped out`. `run_always`: `env_drift.py --claims-only`, `closure.py selftest`, `layout.py`, `harness_headers.py`, each rc 0. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff 0f62c9d2cc`: `Architecture score: dS +0.0000 NULL`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
