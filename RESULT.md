Fix done: e11e359b2c194ffe5183029f801e886e6989554d on refs/heads/handoff-wip/r13-loops-end

One commit on d4af157ba4962ca9453648bd744310b38a66dcc2. Answers F1 to F3 and both notes of 0edcedae9e2fe61b714de2a75ab527edad6941c7. No pull request. Linux, 4 cores; no macOS machine was used.

**Decision asked for:** the tool is cut down to what is proven, and F1 to F3 cannot recur in the form found, because the code they lived in is gone. It has not been reviewed at this head.

## 1. What the tool had, and what stayed

| state, source or refusal | protects | now |
|---|---|---|
| `train.pid` | one train per state dir | kept; removed only by the start that wrote it |
| registration `leases/train-<pid>.json` | the watcher and the hook have one record to read | kept; written before the check, and it is what is checked |
| `.state/<name>.state` | the hook's own one-pass grace after a sleep | removed; the hook only prints, the watcher holds the grace |
| watcher: last good end time, failed readings, one grace | a healthy train against one bad reading or a sleep | kept |
| lease as flags, `--lease FILE` | the two ways an owner gives one | kept, never both |
| `HPO_LOOP_*` | callers that cannot pass flags | kept, read in `train.sh` only (was there and in `merge_train.py`) |
| head from origin | a move nobody has fetched | kept, the only source |
| head from a local ref, `remote get-url` probe | nothing: it could hide a move or invent one (F2) | removed |
| `live_head` | nothing: a constant, never read again | removed |
| repo from the file, from the registration | two answers to one question (F3) | the registered one; a file's own is not read |
| `--check-leases`, `--now`, `--name` | no caller in the tree | removed; the hook uses the function behind the first |
| hand-written option parser and its refusals | unknown option, missing value | `argparse`, rc 2 |
| fields missing, bad end time, too far, bad pin, no `head_ref`, unreadable, not both, not registered | a lease that would never end, or never be watched | kept |

## 2. F1 to F3

| finding | repair |
|---|---|
| F1 | `train.sh` judges the lease first, then looks at `train.pid`, then writes it. The exit trap removes the registration, and `train.pid` only from the line on that wrote it. |
| F2 | `origin_head` asks `ls-remote` and nothing else. No answer, for any reason, is a failed reading. |
| F3 | The start registers the lease and judges that record, so the start and the watcher cannot read different ones. |

F1 had a second half the verdict did not name: a start whose lease was valid but slow to read passed the pid check before the other train existed, then overwrote its `train.pid`. The new order refuses it.

The reviewer's rows (`harness/rep.py`), 1 run per head:

| row | d4af157ba4 | e11e359b2c |
|---|---|---|
| F1 the live train's `train.pid` after a refused start | gone | there |
| F1 a third start | runs beside it | refused, rc 2 |
| F2 `get-url` fails once; hangs 8 s once | 0 of 3 alive, `head moved`, both | 3 of 3 alive, both |
| F2 null: no fault | 3 of 3 alive | 3 of 3 alive |
| F3 `"repo": null` | 0 of 3 alive, `no repo` | 3 of 3 alive |
| F3 null: no `repo` field | 3 of 3 alive | 3 of 3 alive |

The new code never calls `get-url`, so at the new head the two fault rows show only that the fault no longer has anything to hit.

Self-test checks for them: `train.sh` arm 15 (F1, both halves), `without an origin no local ref stands in for it` (F2), four `registered repo` checks (F3). Each goes red when the old behaviour is put back (section 4).

## 3. Earlier findings at the new head

`harness/replay.py` (the last fixer's) and `harness/rep.py` (the reviewer's), 1 run each at e11e359b2c. The refs of the first two reviews hold no harness, so their rows are run in these rebuilt forms.

| row | reading |
|---|---|
| B1 `launch_detached` into the real `train.sh` | started, child ran, 0 alive after TERM |
| B2 5 s after the end time | 1 registered, 0 of 3 alive |
| B2 12 s after origin's head moved | 0 of 3 alive, `head moved` |
| B3 child of a nested `_run_pg` | rc 124, child gone, bystander alive |
| B4 signals to a reaped number | 0 |
| N1 the arm alone, 4 times | 4 passed |
| N2 origin away 7 s; lease file half written 6 s | 3 of 3 alive, logged, in both harnesses |
| N2 nulls: undisturbed 18 s; file rewritten whole | 3 of 3 alive |
| N3 pin beside a lease file | refused, `not both` |
| N3 null: pin inside the file, origin moved | 0 of 3 alive, `head moved` |
| N4 TERM after the watchdog was reaped; second TERM in `stop()` | stranger alive, 0 signals to a reaped number |
| N4 loop killed, its number taken | stranger alive |
| wake 3 h later, past the end time | alive 40 s after it, `600 s to renew` |

B5 and N5 are the removals in section 4.

## 4. Removals

`harness/mut.py ROOT WORK L|T WORKERS [names]`: the reviewer's harness, its list re-pointed at the new code. One copy per removal, only that file's self-test run.

- `liveness.py`: 33 of 33 red, nulls green.
- `train.sh`: 9 of 9 red, null green.

The first pass left three green in `liveness.py`: a naive end time, a non-finite one, and failed readings never reset. The checks were tightened and those three run again, red. The full list ran on the commit before that; only test lines changed after it.

The reviewer's green removal, a second sleep taking a new grace, now has a check and is red.

## 5. Size

| lines | d4af157ba4 | e11e359b2c |
|---|---|---|
| whole change against dfbf802919 | +1686 -78 | +1194 -86 |
| `liveness.py`, lease code without self-test | 442 | 229 |
| `liveness.py`, self-test | 447 | 284 |
| `train.sh`, without self-test | 275 | 261 |
| `train.sh`, self-test | 532 | 429 |

`pr_args.sh` is not touched. In `hooks_setup.py` one case and one mutant were re-pointed, since they used `live_head`.

## 6. Self-tests at e11e359b2c, separate parallel jobs

| script | result |
|---|---|
| `liveness.py` | rc 0, 42 checks, 0 failed, 11 s |
| `train.sh` | rc 0, 54 s |
| `merge_train.py` | rc 0, 1003 checks, 0 failed, 88 s |
| `hooks_setup.py` | rc 0, 82 checks, 0 failed, 287 s |
| `pr_args.sh` | rc 0, 319 checks, 0 failed, 410 s |

`liveness.py` had 58 checks; the 42 fold several inputs into one check, and those for removed inputs are gone.

`prepr.sh`, scoped: rc 0, code-keyed steps and closures skipped as ruled, no red predicted; `check scopes` passed, so `scopes.json` is untouched. No body was passed, so no body check ran. The scoped gate was not run. `bare_array.py` and `shell_hazard.py`: `--check` and `--self-test` rc 0; this is no macOS pass.

## 7. What behaves differently

- After a sleep past the end time the session hook prints `END loop ...: lease expired`, where it first printed `RENEW loop` once. It stops nothing; the train still has its 600 s, and its log says so.
- `--live-head` and `HPO_LOOP_LIVE_HEAD`: the flag is refused as unknown, the variable is not read.
- In a repository without an origin a pinned head is unreadable, so the start is refused. Before, a local branch answered.
- A second start beside a live train now first reads its lease, up to 15 s when origin hangs, and is then refused.
- An empty flag value is refused as a missing field; before, it was dropped.

## 8. Left open

- Two starts that finish their lease check at the same moment can both pass the pid check; it now stands directly before the write, as it did at the base.
- A process can end, and its number be taken, between the watcher's comparison and its signal. Closing that needs a pidfd, which macOS lacks.
- A SIGKILLed train leaves its registration behind, and the hook then names it once it has expired.
- `train.pid` is still written before `checkout_fresh` can refuse, so `launch_detached` can report a start that is refused a moment later.
- The default owner `merge-train-auto` still names no session.
