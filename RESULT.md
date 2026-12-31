Fix review: changes needed d4af157ba4962ca9453648bd744310b38a66dcc2

Round 3, over 9ef04ece79fd4295f4bab41732f5dc1e4e64cc00; the difference only. No pull request, so no body, CI run or bus nonce was read. Linux, 4 cores. The earlier review refs hold no harness file, so the rows were rebuilt from the second verdict's text: `harness/rep.py TREE WORKDIR`, `harness/mut.py ROOT WORK L|T WORKERS`. Both are this reviewer's; the writer's scripts were read and not run.

N1, N3, N4 and N5 are repaired. N2 is repaired in the two replayed cases and open in a third (F2). The difference adds two faults (F1, F3).

## 1. N1 to N5

| replay | 9ef04ece79 | d4af157ba4 |
|---|---|---|
| N1: the arm cut out, run alone, 4 times | 4 failed | 4 passed; it now needs the stub child's mark |
| N2: origin away for 7 s, pinned | ended, `head unreadable` | 3 of 3 alive, logged |
| N2: lease file half written for 6 s | ended, `JSONDecodeError` | 3 of 3 alive, logged |
| N2 null: pinned, undisturbed 18 s | alive | alive |
| N3: pin beside `--lease FILE`, origin moved | 3 of 3 alive, nothing logged | launch refused, `not both` |
| N3 null: pin inside the file, origin moved | ended, `head moved` | the same |
| N4: TERM after the watchdog was reaped, its number taken | stranger killed | stranger alive, rc 0 |
| N4: second TERM inside `stop()`, number taken | stranger killed | stranger alive, rc 143 |
| N4: loop killed, its number taken, end time passes | stranger ended (-15) | stranger alive, watcher gone |
| N5 | 14 and 2 removals green (second verdict) | section 3 |

The N1 arm was not repeated beside busy loops.

## 2. Blocking

**F1. A refused start removes a live train's `train.pid`, and a second train then runs beside it.** New in this difference. `train.sh` now sets the exit trap, which removes `$pidfile`, before `lease_take` can refuse. Before, `lease_check` refused ahead of the trap.
Replayed: start B passes the pid check and waits 4 s on origin; train A starts and writes `train.pid`; B's lease is refused (its pin has moved).

| 3 of 3 runs per head | 9ef04ece79 | d4af157ba4 |
|---|---|---|
| A alive, its `train.pid` after B's refusal | there | gone |
| a third start | refused, rc 2 | runs beside A |

The window is B's lease check, up to about 20 s when origin hangs. The pid rule is one train per state dir.
Fix: until `echo $$ > "$pidfile"` the trap removes only the registration; the pidfile joins it after that line. Add this row to the self-test.
Carry: R13-LOOPS-end

**F2. N2 is still open: one failed `git remote get-url` ends a healthy train.** `_resolve_head_ref` reads every non-zero code as "no origin", a timeout (5 s) and a failed start of git included. For `refs/heads/...` it then answers from the local ref, and a local branch behind origin reads as `head moved`, which ends the train on that one reading.

| `--head-ref refs/heads/main`, pin is origin's head, the clone's main one commit behind | both heads |
|---|---|
| `get-url` fails once (3 of 3 runs) | 0 of 3 alive, `head moved` |
| `get-url` hangs 8 s once (1 run) | 0 of 3 alive, `head moved` |
| null: no fault (1 run) | 3 of 3 alive |

The fault was injected by a `git` wrapper; how often it occurs in use was not measured. `origin/...` refs are not affected. The function's own text says that only origin answers where origin can hold the ref. In the other direction, a stale local ref equal to the pin would hide a move.
Fix: only git's own "no such remote" (rc 2) means no origin; any other code is a failed reading.
Carry: R13-LOOPS-end

**F3. A lease file with `"repo": null` passes the start check, and its healthy train is ended after 60 failed readings.** New in this difference. The start check falls back to `--repo`; `load_lease` and the registration lay the file's null over the registered repo, so every later reading says `no repo`. The code reads null as absent for `pinned_head`, `live_head` and, at the start check, `repo`.

| pinned lease file, polling set to 0.2 s, 28 s | 9ef04ece79 | d4af157ba4 |
|---|---|---|
| `"repo": null` (3 of 3 runs) | 3 of 3 alive | 0 of 3 alive, `head unreadable (origin/main: no repo)` |
| null: no `repo` field (1 run) | 3 of 3 alive | 3 of 3 alive |

At the default 5 s polling that is 5 minutes after the start.
Fix: the registered `repo` stands unless the file's own is a non-empty text; one check.
Carry: R13-LOOPS-end

## 3. Removals at d4af157ba4

One copy per removal, only that file's own self-test run. The null control was green in 3 of 3 runs.
- `liveness.py`: 28 of 29 red.
- `train.sh`: 6 of 6 red.
- `pr_args.sh`: its self-test deletes the two new `# mut:` lines itself; both checks passed.

The green one drops `last_wall < end` from the grace condition. It is no refusal: it only decides whether a second sleep inside the grace grants it again. See the notes.

Deleted refusals:
- `--last-check`: the option is gone and is now refused as unknown.
- `now` not finite: `--now` is still refused; every other caller passes the clock.
- Registration without fields or with a bad pid: registration is part of the check, and the only caller passes `$$`.
- `train.sh`'s "not both" and "no loopguard": refused one step later, before a pidfile or child; its self-test drives both.
- `--watch-lease --pid 0` or `-5`: was rc 2, now rc 0 with no line. Reachable by hand only; `train.sh` passes `$$`. No signal was sent.

## 4. The watcher and the bound

- The watcher signals only `os.getppid()`, compared directly before the signal. The bound signals no reaped number in the rows above.
- Nothing in the difference finds a process by name or signals a group.
- A train with a silent log and a valid lease stayed alive in every null row.

## 5. macOS

`bare_array.py` and `shell_hazard.py`: `--check` and `--self-test` rc 0. The difference adds no `timeout`, `setsid` or `/proc` use. No macOS machine was used, so this is no macOS pass.

## 6. Self-tests at d4af157ba4, separate parallel jobs

| script | result |
|---|---|
| `liveness.py` | rc 0, 58 checks, 0 failed, 11 s |
| `train.sh` | rc 0, 50 s |
| `merge_train.py` | rc 0, 1003 checks, 0 failed, 90 s |
| `hooks_setup.py` | rc 0, 82 checks, 0 failed, 287 s |
| `pr_args.sh` | rc 0, 319 checks, 0 failed, 417 s |

Replays and removals ran beside them, so the times are loaded ones. None of the five covers F1, F2 or F3.

## 7. Notes

Note: no check holds the statement that a second sleep does not use the grace anew (the green removal in section 3).
Carry: R13-LOOPS-end

Note: a watcher whose `--pid` is not its parent ends with rc 0 and no line, so a launch that put a process between the two would leave the lease unwatched without a trace. `train.sh` does not do so today. One log line would show it.
Carry: R13-LOOPS-end
