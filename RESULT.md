Fix review: blocked 947d39862bffb4ce0533d3b949aa124ab808b6d1 class-open: merge_train.py add and sweep start no train; a started loop is never ended

Round 1. Base dfbf802919299ce411797f86236c64797bddbb83, equal to origin/main and to the merge base. No pull request, so no body, CI run or bus nonce was read. Linux, Python 3.14.7. All replays and mutants below are the reviewer's own; the writer's scripts were not used. One exception: the two new `pr_args.sh` arms were cut out verbatim to run them against mutated copies.

## Blocking

**B1. The merge train's normal start is refused.** `merge_train.py` starts `train.sh` detached through `auto_train_argv` (line 6487), which carries no lease. Measured with the tree's own `launch_detached` and a stub train:

| | base | head |
|---|---|---|
| `add --auto` / `sweep` launch | started | NOT started, rc 2, `LEASE REFUSE train: missing/invalid owner_session, end_time, sign_of_effect` |
| the same with `HPO_LOOP_OWNER`, `HPO_LOOP_END_TIME`, `HPO_LOOP_EFFECT` set | not run | started |

`add` reports it (`ADD REFUSED ... train.sh did not start`, rc 2). No self-test covers it: the train's own arms launch `--queue` with a lease, and `add` with a stub.
Fix: `auto_train_argv` and its callers pass a lease; an arm drives `launch_detached` into the real `train.sh`.
Carry: R13-LOOPS-end

**B2. An end time or a moved head does not end a running loop.** The order asks for "refused or ended". `lease_check` runs once, before the launch. A train started with an end time 4 s ahead was still running, launcher and child, 5 s after that time. Nothing writes its lease into `leases/`, so the hook cannot name it either. For a lease that is in `leases/`, the hook prints `END loop ...` and stops nothing. The writer's replay 2a shows that printed line, not an ended loop.
Fix: the train ends its own tree at its end time and on a moved head, through its existing exit trap, and registers its lease while it runs.
Carry: R13-LOOPS-end

**B3. A timed-out mutant run in `hooks_setup.py` leaves its hook child running.** `_run_pg` gives every child a new session, and the mutant runner is itself run through `_run_pg`, so the outer kill reaches only the outer group. Replayed with an outer limit of 2 s and an inner `_run_pg`: rc 124, inner child alive, parent 1. The inner 30 s limit ended with the process that enforced it. The writer's arm tests one level only, and that level works (grandchild gone).
Fix: the nested run stays in the outer group, or the outer kill walks the tree.
Carry: R13-LOOPS-end

**B4. The added `os.killpg` in `pr_args.sh` can end a process it did not start, and does nothing measured.** `end()` now also signals the group when the session is already empty, after the leader was reaped, when its number is free. With the number taken again by hand in a process-number namespace:

| stranger holding the number | base | head |
|---|---|---|
| leader of a group of its own | alive | killed |
| leader of a session of its own | killed | killed |

The window is short in practice; it was opened by hand here. With both `killpg` calls removed, both new arms stay green; the new "SIGTERM-ignoring grandchild" arm also passes on base code, so it shows no change.
Fix: remove both calls. The second row is older than this diff; checking the session before the reap would close it too.
Carry: R13-LOOPS-end

**B5. mutation-vacuous: refusals whose removal turns no test red.**
- `liveness.py`: lease is not an object (only `None` and `{}` are tested, not a list); unknown option; flag without a value; invalid `--now` (both modes); `--check-leases` without a state folder; invalid `--live-head`.
- `train.sh`: guard file missing; `--lease` given together with inline fields. With the second removed, the inline fields are dropped silently. With the first removed, Python's own rc 2 for a missing file should still refuse; that was not run.
- `pr_args.sh`, tested by the two new arms only, not by the full run per mutant: the exec-failure branch (rc 127). No arm names the `ps` fallback.

Turned red as they should: owner, end time and effect missing; expired; moved head; bad pin; unreadable head; naive, boolean and non-finite time; unreadable file; file and inline mixed in `liveness.py`; multi-line text; both hook lines; and in `train.sh` the refusal itself, the call, the order before the pidfile and `trainbound`; the `PR_SELFTEST_SECONDS` check. The two new `hooks_setup.py` mutants are red in its own run.
Carry: R13-LOOPS-end

## 1. The five replays

| replay | base | head |
|---|---|---|
| `pr_bounded`, hanging self-test with a TERM-deaf child | rc 124, child gone | the same |
| `hooks_setup` runner, hanging child with a grandchild | no limit exists | rc 124, grandchild gone; nested: alive (B3) |
| invalid `PR_SELFTEST_SECONDS` (0, -1, abc, nan) | not refused with rc 2 | rc 2, child not run |
| lease on a moved head | no line | `END loop` printed, nothing ended (B2) |
| `train.sh --queue` without a lease | started | rc 2, not started |

The writer's 1b' (`pr_args.sh` missing) was covered through the `trainbound` mutant, not replayed separately.

## 2. Healthy cases, at head, through the hook

These replays read a lease; no real relay or watcher process was run.

| case | result |
|---|---|
| relay loop | no line |
| watcher silent for 24 h | no line |
| machine slept 3 h, end time still ahead | no line |
| machine slept 3 h, end time passed meanwhile | `END`, lease expired: a working loop is reported when its end time passes during sleep |
| clock: end time with a +05:30 offset | no line, read correctly |
| owner session renewed under a new id | no line, stays alive |

A stepped system clock was not simulated; the end time is compared with wall time, so a forward step acts like the sleep row.

## 3. Processes not its own

A bystander in the caller's group stayed alive at both ends. Nothing in the diff finds a process by name. `_run_pg` signals before it reaps, so its number cannot have been taken again. The one finding is B4. A child that makes its own session escapes the limit at both ends, as `pr_args.sh` documents.

## 4. Started today without a lease

Refused after this merge:

| caller | must add |
|---|---|
| `merge_train.py` `add --auto` and `sweep` (`auto_train_argv`, 6487; used at 14943 and 14995) | owner, end time, effect, or `--lease` |
| `bus.sh` 748 `train_add` (only with `HPO_BUS_TRAIN_STATE`) | the three `HPO_LOOP_*` values, or a lease handed to `add` |
| `tick_loop.sh` 205 `sweep_pass` (only with `--sweep`) | the same |
| `train.sh add` with no live train | the three flags after the verdict; they are handed on to `train.sh` |
| `tools/policy/platform_antigravity.md` 61, a printed `--queue` command | the three flags in the text |

Not refused, and with no lease check: `tick_loop.sh` 592, `cloud_relay.sh` 1244 (`--loop`), `bus.sh` 1277 (watch), `ci-watch.sh` 299, `ci_supersede.sh` 32 (ends on a stop file only), `roster_queue.py` 517, `state_docs.py` 462. No end time was found in any of them. Each must call `liveness.py --check-lease` before its first pass and again on each pass, and write its lease under `leases/`. `sweep_driver.py` 131 has an idle exit and no lease. `beatd.py` has none either.

This list came from a search by a helper seat; the `merge_train.py` launch path was read and run by the reviewer, the other lines were not opened. Not settled: `proof_watch.py` 156, `mutant_run.py` 300, `merge_train.py` 5678 and 5975, `beatd.py` 921.

Note: class-open: "every background loop" holds for one launcher only; the order limited the files, so the seven loops above need a group of their own.
Carry: R13-LOOPS-end

## 5. Full self-tests, base and head running at the same time on 4 cores

| script | base | head |
|---|---|---|
| `pr_args.sh` | rc 0, 307 checks, 0 failed, 394 s | rc 0, 312 checks, 0 failed, 396 s |
| `train.sh` | rc 0, 39 s | rc 0, 40 s |
| `hooks_setup.py` | rc 0, 135 s | rc 0, 80 checks, 0 failed, 201 s |
| `liveness.py` | has none | rc 0, 21 checks, 0 failed |

`pr_args.sh` is not slower: no finding.

Note: `hooks_setup.py --self-test` took 66 s longer in this one run, under load; two mutants and new cases were added. Not repeated.
Carry: dismissed: single loaded run

## 6. macOS

`bare_array.py` and `shell_hazard.py`: `--check` rc 0 and `--self-test` ok at head. The diff adds no `timeout`, `setsid` command or new `/proc` read. The `ps` fallback, run on Linux with `/proc` hidden and a failing `pgrep`, found 3 of 3 processes. No macOS machine was used, so nothing here is a macOS pass.

Note: the `ps` fallback has no arm of its own.
Carry: R13-LOOPS-end

## Further notes

Note: a moved head is seen only once the local ref moves. With `head_ref` on `refs/remotes/origin/main` and origin ahead, the lease reads as valid until a fetch.
Carry: R13-LOOPS-end

Note: `owner_session` is compared with nothing, so an owner that never existed passes; that also keeps a renewed owner's loop alive. End times in the year 9999, at 1e300 or in milliseconds pass, so the end time has no upper limit.
Carry: R13-LOOPS-end

`VERSION`, the manifest, `RELEASE_NOTES.md`, claim files and budgets are not in the diff.
