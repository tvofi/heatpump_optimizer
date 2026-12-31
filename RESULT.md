Fix done: d4af157ba4962ca9453648bd744310b38a66dcc2 on refs/heads/handoff-wip/r13-loops-end

One commit on the base 9ef04ece79fd4295f4bab41732f5dc1e4e64cc00. Answers N1 to N5 and the wake note of ce5df1049de44399cea4f3ed370e75f0b3160acc. No pull request. Linux, 4 cores; no macOS machine was used.

## 1. What changed

| finding | repair | where |
|---|---|---|
| N1 | The fixture holds `toolchain.py` and `pr_args.sh`. Its stub child leaves a mark, and the check needs that mark. | `merge_train.py` self-test |
| N2 | A failed reading is logged and read again. A train ends when its end time has passed, when its head reads as moved, or after 60 failed readings in a row. | `liveness.py` `watch_lease` |
| N3 | Refused: any field beside `--lease FILE`, the three head flags included. The file itself may hold the pin. | `liveness.py` `--check-lease` |
| N4, watcher | It runs only while `os.getppid()` is the train, and compares again right before the signal. | `liveness.py` `watch_lease` |
| N4, bound | Stop signals are ignored from the first reap on, both when the self-test ends and inside `stop()`. | `pr_args.sh` `PR_BOUND_PY` |
| N5 | See section 3. | |
| wake note | 600 s awake to renew, was one pass of 1 s. | `WAKE_GRACE_S` |

Figures and their reasons:
- **60 failed readings**: one reading every 5 s, so 5 minutes at least. A reading that hangs adds up to 20 s. Until then the end time last read still holds.
- **600 s after a wake**: an owner acts only when its own wake loop fires, at most about 5 minutes apart, so the grace holds two passes. It counts time awake, so a second sleep does not use it up.

## 2. Simplified on the way

- Check and registration are one call (`--check-lease ... --register OUT`), so the file is read once. `--register-lease` and its parser are gone.
- The registration names the lease file. The watcher and the session hook both read the lease there, so no source is handed over and a renewed file is not reported as ended.
- The watcher has one reading rate (5 s) where it had two, and takes only `--pid`.
- Deleted refusals, with no caller that could reach them or a second one behind them: `--last-check`; `now` not finite in `evaluate_lease`; missing flags, invalid pid and second file reading at registration; `train.sh`'s own "not both" and "no loopguard" (python's failure to open the file refuses the launch, naming it).
- Where a repository has an origin, only origin answers for a branch, tag or pull ref. Before, a branch missing on origin was read from the local ref.
- `liveness.py` no longer spells the short-SHA pattern as a regex. `audit-plan.js` holds the same one, and the wave-script check refused the pair; CI reads that register from the base, so an entry in this branch would not have helped.

## 3. N5: removals

Each removal was made in a copy, with only that file's self-test run. Null controls green, every removal red: 20 of 20 in `liveness.py`, 6 of 6 in `train.sh`. In `pr_args.sh` the two new lines are `# mut:` lines whose removal its self-test runs itself; both signal a reaped number when removed.

| refusal named in N5 | now |
|---|---|
| `--last-check` invalid; `now` not finite | deleted |
| origin unreadable; no origin remote | one check each |
| register: flags missing, invalid pid | deleted |
| register: unreadable lease; failed write | one check each |
| watch: no lease file, no pid, invalid pid | argparse; one check, for the missing pid |
| watch: lease not an object, no end time, end time too far | a failed reading; one check each |
| watch: renewal after sleep | two checks: renewed, not renewed |
| `train.sh`: failed registration; source lease not watched | one check each |

## 4. The reviewer's replays, both heads

The review ref holds no harness, so the rows were rebuilt from its text: `harness/replay.py TREE NEWDIR` and `harness/n1.py TREE`. Default polling, one run per head beside other jobs.

| row | 9ef04ece79 | d4af157ba4 |
|---|---|---|
| B1 `launch_detached` into the real `train.sh` | started, child ran, 0 alive after TERM | the same |
| B2 5 s after the end time | 1 registered, 0 of 3 alive | the same |
| B2 12 s after origin's head moved | 0 of 3 alive, `head moved` | the same |
| B3 child of a nested `_run_pg`, limit 3 s | rc 124, child gone, bystander alive | the same |
| B4 signals to a reaped number, child left behind | 0 | 0 |
| N1 the arm alone, idle | 4 of 4 failed | 4 of 4 passed |
| N1 the arm beside 8 busy loops | 4 of 4 passed | 4 of 4 passed (at 11dc70ac57, the same arm) |
| N2 origin unreadable for 7 s, pinned | ended, `head unreadable` | 3 of 3 alive, logged |
| N2 lease file half written for 6 s | ended, `JSONDecodeError` | 3 of 3 alive, logged |
| N2 null: pinned, undisturbed 18 s | alive | alive |
| N2 null: lease file rewritten whole | alive | alive |
| N3 pin beside a lease file, origin moved | 3 of 3 alive, nothing logged | launch refused, `not both` |
| N4 TERM after the watchdog was reaped | 2 signals to a reaped number, rc 143 | 0, rc 0 (the self-test's own) |
| N4 second TERM during `stop()` (new row) | 2 signals to a reaped number | 0 |
| N4 loop killed, its number taken again | stranger ended (-15) | stranger alive |
| wake 3 h later, past the end time | ended 1.2 s after `LEASE RENEW` | alive 40 s after it, `600 s to renew` |

- The half-written row lasts 6 s, not the reviewer's 1.5 s: with one reading in 5 s a shorter fault could pass unread.
- B5 was not replayed as a row; section 3 is its reading at the new head only.
- The grace was run to its end only with a 5 s limit, in the self-test; 600 s was not waited out.

## 5. Self-tests at d4af157ba4, separate parallel jobs

| script | result |
|---|---|
| `liveness.py` | rc 0, 58 checks, 0 failed, 11 s |
| `train.sh` | rc 0, 49 s |
| `merge_train.py` | rc 0, 1003 checks, 0 failed, 95 s |
| `hooks_setup.py` | rc 0, 82 checks, 0 failed, 293 s |
| `pr_args.sh` | rc 0, 319 checks, 0 failed, 403 s |

`prepr.sh` at the same head, scoped: rc 0, code-keyed steps skipped as ruled, no red predicted. `check scopes` passed, so `scopes.json` is untouched. The scoped gate was not run.

## 6. Left open

- A process can still end, and its number be taken, between the watcher's comparison and its signal, which are two adjacent calls. Closing that needs a pidfd, which macOS lacks.
- A lease file deleted under a running train now counts as a failed reading, so the train ends after 60 of them. Before, the train went on under its registered copy. The `train.sh` page says so.
- `HPO_LOOP_LEASE` set together with `HPO_LOOP_PINNED_HEAD` now makes an automatic start refuse, by the same rule as N3.
- `train.sh` writes `train.pid` before `checkout_fresh` can refuse, so `launch_detached` can still report a start that is refused a moment later. Not changed: running the fetch first would widen the window in which two launches pass the pid check.
- Not repaired, as the brief does not name them: the fixed owner text `merge-train-auto`, and the `.state` files that stay after a train.
