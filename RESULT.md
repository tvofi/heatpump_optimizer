Fix review: changes needed 9ef04ece79fd4295f4bab41732f5dc1e4e64cc00

Round 2, over 947d39862bffb4ce0533d3b949aa124ab808b6d1. Base and merge base dfbf802919299ce411797f86236c64797bddbb83. No pull request, so no body, CI run or bus nonce was read. Linux, 4 cores. The first reviewer's ref holds no harness file, so its replays were rebuilt from its text and run the same way at both heads. The writer's scripts were not used; two pieces of the tree's own self-tests were cut out verbatim where named.

## 1. B1 to B5: four readings moved, B5 in part

| replay | old head | new head |
|---|---|---|
| B1: `launch_detached` with `auto_train_argv` into the real `train.sh` | not started, `LEASE REFUSE` | started, child ran, ended on TERM (2 of 2) |
| B2: 5 s after the end time | launcher, child, grandchild alive; no lease registered | all three gone; 1 lease registered |
| B2: 12 s after origin's head moved, no local fetch | all alive | all gone, `head moved` |
| B3: child of a nested `_run_pg`, outer limit 3 s | rc 124, child alive | rc 124, child gone; bystander alive |
| B4: stranger leading a group under the number | killed | alive; no `killpg` left in the bound |
| B5: refusals the first verdict named | no test red | red, each one removed in turn |

## 2. Blocking

**N1. `merge_train.py --self-test` is red at this head.** rc 1, 1003 checks, 1 failed, in 2 of 2 full runs: `FAIL B1 launch_detached -> real train.sh`. The arm's fixture holds no `toolchain.py`, so `train.sh` always refuses in `checkout_fresh`. `launch_detached` calls it started only if it reads `train.pid` in the moment before that refusal. The arm cut out and run alone: 4 of 4 failed idle, 4 of 4 passed beside 8 busy loops. A pass therefore shows no running train.
Fix: put the files `checkout_fresh` needs in the fixture, and check that the stub child ran.
Carry: R13-LOOPS-end

**N2. One failed reading ends a healthy train.** The watcher sends TERM on the first reading it cannot make.

| train, lease valid for 1 h | old head | new head |
|---|---|---|
| origin unreadable for 7 s, head never moved (`--pinned-head`, `--head-ref`) | alive | ended, `head unreadable` |
| `--lease` file half written for 1.5 s, then whole again | alive | ended, `unreadable lease (JSONDecodeError)` |
| null: pinned, nothing disturbed, 18 s | alive | alive |
| null: `--lease` file rewritten whole | alive | alive |

A pinned train asks origin about every 5 s for its whole life, so one network fault is enough. Trains without a pin are not affected by the first row.
Fix: an unreadable head or file while running is logged and read again; only a head read as moved, an end time read as passed, or a stated number of failures in a row ends the train.
Carry: R13-LOOPS-end

**N3. `--pinned-head` beside `--lease FILE` is accepted, then not watched.** The start check reads the pin. The registered lease holds it too, but the watcher reads the source file instead, which has none. Replayed: origin moved, 12 s later launcher, child and grandchild were alive and nothing was logged. This is B2 still open for that input.
Fix: the watcher lays the source file's fields over the registered lease, or the pair is refused.
Carry: R13-LOOPS-end

**N4. A reused process number can be ended, in two new places.** Both windows were opened by hand by taking the number again; they are short in practice.

| case | old head | new head |
|---|---|---|
| `pr_args.sh` `stop()`: TERM arrives after the watchdog was reaped; `os.kill(dog, SIGKILL)` | stranger alive | stranger killed |
| `liveness.py --watch-lease`: the loop was killed between two passes, its number taken again, then the end time passed | no watcher | stranger ended by TERM (-15) |

The first window lasts as long as `end(kid)` runs after the watchdog is reaped. In the second, the alive test and the signal can be a whole `ls-remote` apart (limit 15 s).
Fix: forget `dog` once it is reaped, with the stop signals held over the reap. The watcher is the train's own child, so it can compare `os.getppid()` with the pid before each signal and end when they differ.
Carry: R13-LOOPS-end

**N5. mutation-vacuous: new refusals whose removal leaves the self-test green.** The null control is green for both files. All the ones the first verdict named are red now.
- `liveness.py`, 14 of 22 removals green:
  - `--last-check` invalid; `now` not finite in `evaluate_lease`
  - origin unreadable (falls back to the local ref); no origin remote (the same)
  - `--register-lease`: flags missing, invalid pid, unreadable lease, failed write
  - `--watch-lease`: no lease file, no pid, invalid pid, lease not an object, end time invalid or too far, the renewal after sleep
- `train.sh`, 2 of 7 green: a failed registration; the source lease not handed to the watcher.

Only each file's own self-test was run per removal. The two origin fallbacks matter most: without them a pinned lease reads a stale local ref as current.
Carry: R13-LOOPS-end

## 3. Self-tests at the new head, separate parallel jobs

| script | result |
|---|---|
| `liveness.py` | rc 0, 37 checks, 0 failed, 2 s |
| `train.sh` | rc 0, 46 s |
| `hooks_setup.py` | rc 0, 82 checks, 0 failed, 293 s |
| `pr_args.sh` | rc 0, 315 checks, 0 failed, 404 s |
| `merge_train.py` | **rc 1**, 1003 checks, 1 failed, 88 s and 86 s |

The replays and removals ran beside them, so the times are loaded ones. `hooks_setup.py` runs its own mutants, the two for `_run_pg` among them. The three new `pr_args.sh` arms, cut out, turn red with `killpg` put back, with the leader reaped first, with a wrong exec rc and with an empty `ps` fallback. `pr_args.sh` was not run in full per removal.

## 4. macOS

`bare_array.py` and `shell_hazard.py`: `--check` and `--self-test` rc 0. The difference adds no `timeout` or `setsid` command; its `/proc` reads have a `ps` path. With `os.waitid` removed, and then `/proc` hidden as well, the bound still returned rc 3 for a child that exits 3 and rc 124 at a 2 s limit. No macOS machine was used, so this is no macOS pass. Nothing in the difference finds a process by name.

## 5. Notes

Note: after a sleep past the end time the watcher grants one pass, and that pass lasts 1.0 s by default (measured from `LEASE RENEW` to `LEASE END` with a wall clock moved 3 h). An owner can hardly renew in that time, so a working train ends about a second after the machine wakes.
Carry: R13-LOOPS-end

Note: `train.sh add` by hand without lease flags still refuses when no train is live; only `--auto` and `sweep` carry the default lease. Its message names the missing fields.
Carry: dismissed: refusal is the ordered behaviour

Note: the default owner of an automatic start is the fixed text `merge-train-auto`, which names no session, so that lease is bounded by its 12 h end time only.
Carry: R13-LOOPS-end

Note (read, not run): the hook writes `leases/.state/<name>.state` per lease, and the train's exit removes only its registration, so these files stay.
Carry: R13-LOOPS-end
