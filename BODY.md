R11-CI-RATE-BUDGET (owner order, tvofi 2026-12-06). On 2026-12-06 the shared token's core bucket was spent by cloud seats started in a burst, and every REST-only seat stopped until the reset. This pull request paces fires against that bucket in `cloud_dispatch.py`, the one place a seat is minted, with the rate rule kept in `gh_read.py`.

**(1) The fire pacer.** Every mint (`dispatch_group`, and the flag path's `--publish`) reads `gh api rate_limit` once through `gh_read.budget` and refuses in one `PACED:` line naming core remaining, the floor and the reset UTC when core remaining is below `core_floor(limit)`. The comparison is `gh_read.below_floor`. An unreadable answer, or one with no core bucket, holds, following `gh_read`'s rule. A fire log under `$HPO_STATE_DIR` caps fires at `FIRES_PER_WINDOW` per `PACE_WINDOW_S`. With no `HPO_STATE_DIR` (a cloud seat) the window is reported on stderr and is not a reason to refuse, the same way `stage_refusal` treats the drain queue. The orchestrator fires from outside the tree, so it runs `cloud_dispatch.py pace --record <label>` immediately before each fire: exit 0 fires and logs one line; exit 3 holds and prints the earliest fire UTC (`instruments/cloud_dispatch.py.md`).

The floor's terms, each derived beside its constant:
- seat cost: `SEAT_CORE_CALLS` = (4760 − 1400 × 29/60) / 12 = (4760 − 677) / 12 = 340 core calls per cloud seat in its first half hour;
- burst size: `FIRES_PER_WINDOW` = 3 per `PACE_WINDOW_S` = 1800 s. That is 6 fires an hour, and 6 × 340 + 1400 = 3440 calls an hour, under the 4000 a 5000-call bucket allows before the refusers' trip;
- train reserve: `TRAIN_RESERVE_CALLS` = 1400 × 1800 / 3600 = 700, the train and beat rows' baseline over one window;
- refuser trip: `REFUSER_FLOOR` = 20 % of the limit, where `orchestrator_tick.RATE_FLOOR`, `ci_probe` and `sweep_driver` stop.

The floor is therefore 1000 + 700 + 1020 = 2720 on a 5000-call bucket, and 4720 on the 15000-call bucket this seat's token reads.

**Reconciling the 340 from inside this seat.** `cloud-setup.sh` and `role_pack.py` make no `gh` call (both name none), so a fixer's own setup costs 0 core calls. Over the 79 s of setup the bucket moved 121 → 161 used. That is other holders of the token, since `rate_limit` is free and this seat issued no other call; a cloud seat cannot attribute a bucket delta to itself. Counting with a `gh` shim on PATH found one real cost in this seam: `cloud_dispatch.py --self-test`, documented as offline, made 8 core calls per run at the merge base. Its group path's `bus.sh dispatch` read `pulls/7` and two check-runs lists over the real `gh`. Any seat that runs it under a mutant loop multiplies that: `prepr.sh`'s `MUTANT_CMD` draws 40 mutants, and 40 × 8 = 320, close to the 340 per seat. Step 1 therefore also points the self-test's bus reads at a recording stand-in, which brings it to 0 calls a run.

**(2) churn_guard back-off: not in this head.** `tools/audit/seat/churn_guard.py` lands with R11-CHURN-GUARD (PR 4127), the brief's after-edge, and origin/main did not carry it at f119b8260f (git fetch every 75 s, 14:59Z to 20:57Z; main itself was idle from 18:25Z). Nothing is stacked on `fix/r11-churn-guard`. This seat built and verified (2) off-branch against 4127's head `6235dda2dd`, with this branch's `gh_read.py`. Results there: `churn_guard self-test: 151 checks, 0 failed`, its 7 new in-tree mutants killed, and `replay` over `fixtures/churn_3907` at both fixture times byte-identical with and without the change.

Its shape, for the seat that lands it on main:
- `gh_pages` (4127's one paginated read) and the owed-reds call run `halt_if_limited`, which raises `RateLimited(Unreadable)` with `not_before = now + gh_read.refusal_wait(...)` when the failure is a 429 or a rate-limit 403.
- `scan` prints `churn: UNREADABLE RATE-LIMITED <what>; no read before <UTC>`, rc 2, and saves the memory with `not_before`.
- A pass before `not_before` prints `churn: UNREADABLE RATE-LIMITED held until <UTC>: no read before the reset`, rc 2, and makes zero calls. Today's code makes 1 gh call on that pass and prints the same UNREADABLE line again.
- A readable pass drops `not_before`. Any other failure keeps today's UNREADABLE path and writes no memory.

`gh_read.refusal_wait`, which (2) reads, is in this head. The `beat_jobs.py` churn row needs no change, because both new lines start `churn: UNREADABLE`.

## Head

8da8d6674beed590e21af0e281cfe37ccc30afde

## Mutation proof

The pacer's lines are added lines (HAND-OWED). Each was mutated by hand with `python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd '<both self-tests>'`, which runs `cloud_dispatch.py --self-test` and `gh_read.self_test()`:

```
SURVIVED NULL
KILLED oserror_note
KILLED pace_env_default
KILLED secondary_120
KILLED floor_cmp_window
KILLED floor_sum
KILLED window_edge
KILLED mint_gate
KILLED plain_classify
KILLED reset_arith
```

- `floor_sum` drops the train reserve from the floor; `floor_cmp_window` makes the window count `>`; `window_edge` makes the window age `<=`; `mint_gate` deletes the mint's `pace_refusal`.
- `plain_classify` drops the 403/429 classification in `refusal_wait`; `reset_arith` drops `now` from the reset arithmetic.
- `pace_now_default` survived; it was answered by deleting the default, since `pace` now takes `now` from `main`.
- The self-test's bus stand-in: `KILLED bus_stand_in` (spec2: the `env["HPO_BUS_GH"]` line deleted).

`mutant_run.py --diff 0718b3c629...HEAD --report-only` with the same command left these production survivors, each answered under Unpinned sites: `cloud_dispatch.py` `TRAIN_RESERVE_CALLS = 1401 * ...` (CONST_SWAP) and `return None` at `pace_hold`'s end (RETURN_DEL). Every other survivor is on a self-test line, either the oracle's own `check(...)` call or a stub literal.

## Unpinned sites

- `cloud_dispatch.py` `TRAIN_RESERVE_CALLS = 1400 * PACE_WINDOW_S // 3600`, CONST_SWAP 1401: equivalent. 1401 × 1800 // 3600 = 700, the same value under integer division.
- `cloud_dispatch.py` `pace_hold`'s final `return None`, RETURN_DEL: equivalent, since a Python function falling off its end returns None.

## Null control

- With ample quota (a stubbed 14000 remaining), every mint and fire in the self-test passes. The base self-test's 227 checks all still pass at the head, which runs 247 (`cloud_dispatch self-test: 247 checks, 0 failed`; at the merge base `227 checks, 0 failed`).
- `pace --record` writes only its one fire-log line: the self-test asserts the state directory then holds exactly `cloud_fires.log`.
- `pace` without `HPO_STATE_DIR` writes nothing.
- Floor boundary: remaining equal to the floor fires, and one below holds.
- Window boundary: 2 fires in the window fire, 3 hold. A fire 1800 s old has left the window, and one 1799 s old counts.
- `refusal_wait` null set: a permission 403, a 404, a 502, a transport error and empty output each return None.

## Figures

- `python3 -c "print((4760-1400*29/60)/12)"` → 340.28, the per-seat cost; its terms are the brief's orchestrator-measured 4760 calls, the 1.4k/h baseline, 29 minutes and 12 starts.
- `python3 -I -c "...cloud_dispatch.core_floor(5000), core_floor(15000)"` → 2720, 4720.
- `gh api rate_limit` (free) at seat start, 14:41:10Z, then after `cloud-setup.sh --check` and `role_pack.py render`, 14:42:29Z: core used 121 → 161, limit 15000. This seat made no other call in between; control: `grep -n "gh api\|gh pr" tools/audit/seat/cloud-setup.sh` prints nothing.
- `cloud_dispatch.py --self-test` under a logging `gh` shim on PATH: 8 calls at the merge base (`cd_base`, the 0718b3c629 copy), 0 at the head.
- `python3 -I tools/audit/seat/cloud_dispatch.py pace` live at 15:57:45Z: `pace: fire`, rc 0.
- `python3 tests/structure.py` → `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py select --diff 0718b3c629` → `MODE: SCOPED -- 2 script(s) run`; `tests/doc_claims.py` → `ALL 449 checks PASSED`; `tests/entities.py` → `ALL 2896 ENTITY CHECKS PASSED`.

Class enumeration, using the brief's command (`grep -rn -E "rate_limit|RateLimited|rate_wait|below_floor|X-RateLimit" tools/audit/seat tools/ci`), dispositioned by file:
- `cloud_dispatch.py`: closed in this diff.
- `gh_read.py`: the owner, reused, with `refusal_wait` added.
- `corpus_mirror.py`: already guarded (`budget`, `below_floor`, `rate_wait`).
- `ci_probe.py`, `sweep_driver.py`, `orchestrator_tick.py`: already guarded (their 20 % refusers).
- `gh_calls.py`: a counter, rate_limit counted as free; no read path.
- `tools/ci/ghapi.py`, `gate.py`, `prelude.py`, `sweep.py`, `codescan_wait.py`, `alert_list.py`: already guarded by `ghapi.RateLimited`, which carries `X-RateLimit-Reset`. These read the workflow's `GITHUB_TOKEN`, not the shared seat token.
- `churn_guard.py`: (2), held (above).

## Red checks

none

## Forward-carry

- Carry 0: `dev/programme/rosters/wave-r11-groups.json`, group R11-CI-RATE-BUDGET: (2), the churn_guard rate-limit back-off, is owed once PR 4127 merges: it is built from main in the churn guard and its self-test that R11-CHURN-GUARD adds, to the shape above. Carry: R11-CI-RATE-BUDGET

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
