Fix review: changes needed e11e359b2c194ffe5183029f801e886e6989554d

Round 4, over d4af157ba4962ca9453648bd744310b38a66dcc2; base dfbf802919. The lease tool was read whole at the new head. No pull request, so no body, CI run or bus nonce was read. Linux, 4 cores.

F1, F2 and F3 are repaired, and the cut removed nothing that has a caller. One fault still blocks (F4). It is older than this difference: both heads show it.

## 1. Blocking

**F4. One log line that cannot be written ends the watcher, and the train then runs on past its end time.** `watch_lease` prints before it signals, and nothing catches a failed write. A full disk under `train.log` raises `OSError`, the watcher exits, and nothing starts another.

`harness/disk4.py`, the real `train.sh`, state dir on a small tmpfs, end time 16 s ahead, 1 run per head; d4af157ba4 and e11e359b2c read the same:

| row | 8 s after the end time |
|---|---|
| E1 disk full at the end time | train and child alive |
| E2 disk full for 1.5 s during one failed reading, then free again | train and child alive; the watcher was already gone before the end time |
| E3 null: the same failed reading, disk free | ended |
| E4 null: nothing done | ended |

In E2 a fault of 1.5 s disables the lease for the rest of the train's life, and the traceback goes to the same full log.

What limits it: the session hook still prints `END loop train-<pid>: lease expired`, but only at the next session start or compaction. A child that prints meets the same full disk and ends by itself (E5), so what is left running is a silent child: the hung train the lease is for. How often the disk fills in use was not measured. I read "running unseen" as met between two hook runs; if the hook's line is held to be enough, this is a note and nothing else here blocks.

Fix, tried in a scratch copy: print through a helper that ignores `OSError`. E1 and E2 then end the train, both nulls stay as they were, and the `liveness.py` self-test passes (42 checks, 0 failed). Add E2 to the self-test.
Carry: R13-LOOPS-end

## 2. What was removed

A search of the tree, the workflows and the instrument pages finds no use of `--check-leases`, `--live-head`, `HPO_LOOP_LIVE_HEAD`, `HPO_LOOP_HEAD_POLL_S` or the old head resolver. Other hits for `live_head` are unrelated names. `HPO_LOOP_*` has two readers: `train.sh`, and `auto_train_argv` in `merge_train.py`, which only checks which fields are set.

## 3. Earlier rows

`harness/rep.py` at both heads and `harness/replay.py` at the new head, 1 run each.

| row | d4af157ba4 | e11e359b2c |
|---|---|---|
| F1 live train's `train.pid` after a refused start; a third start | gone; runs beside it | there; refused, rc 2 |
| F2 `get-url` fails once; hangs 8 s once | 0 of 3 alive, both | 3 of 3 alive, both |
| F3 `"repo": null` | 0 of 3 alive | 3 of 3 alive |
| F2 and F3 nulls | 3 of 3 alive | 3 of 3 alive |
| N1 the arm alone, 4 times | 4 passed | 4 passed |
| N2 origin away 7 s; lease file half written 6 s; null | 3 of 3 alive | 3 of 3 alive |
| N3 pin beside a lease file | refused | refused |
| N3 null: pin inside the file, origin moved | ended, `head moved` | the same |
| N4 number reused, three rows | stranger alive | stranger alive |
| B1 `launch_detached` into the real `train.sh` | not run | child ran, 0 alive after TERM |
| B2 end time passed; origin's head moved | not run | 0 of 3 alive, both |
| B3 child of a nested `_run_pg` | not run | child gone, bystander alive |
| B4 signals to a reaped number | not run | 0 |

The new code never calls `get-url`, so its F2 rows show only that the fault has nothing left to hit. B5 and N5 are removals (section 5).

## 4. New faults

`harness/new4.py`, 1 run per head unless said.

| row | d4af157ba4 | e11e359b2c |
|---|---|---|
| two starts released at one instant, 15 rounds: both children ran | 15 | 0 (0 again in a second 15) |
| the same, the child taking `merge_train.py`'s repository lock | 0 | 0 |
| six refusals beside a live train | train, `train.pid` and registration untouched | the same |
| the fetch refuses | nothing left behind | the same |
| start killed on its lease reading beside a live train (TERM, KILL) | train untouched | train untouched; KILL leaves the dead start's registration |
| start killed in the fetch (TERM, KILL) | the next start runs | the same |
| `train.pid` holds a stranger's number | refused, stranger alive | the same |
| origin away at a pinned start | refused, rc 2 | the same |
| origin away for good, polling at 0.2 s: pinned; not pinned | ended after 60 readings; alive | the same |
| the session stopped for 66 s, end time inside; ahead | alive with 600 s to renew; alive | the same |

At dfbf802919 both children ran in 0 of 15 rounds, so the new order brings back the base's behaviour. The window between the pid check and the write remains; the repository lock covers it.

In the first 15 rounds at the new head, 2 read "no child". The harness stopped reading 0.3 s after the refused start had ended; with 4 s it was 0.

The stop of 66 s is a stopped process group. No machine was put to sleep.

`harness/hang4.py`: with origin hanging 25 s once, or the lease file being a list for 1.5 s, the watcher and the train stay alive.

## 5. Removals at e11e359b2c

- `harness/mut.py` (the list the writer re-pointed): `liveness.py` 33 of 33 red, `train.sh` 9 of 9 red, nulls green.
- `harness/mutx.py` (my additions): 3 of 8 red. The five green ones are the notes below.

## 6. Self-tests at e11e359b2c, run side by side

| script | result |
|---|---|
| `liveness.py` | rc 0, 42 checks, 0 failed, 11 s |
| `train.sh` | rc 0, 54 s |
| `merge_train.py` | rc 0, 1003 checks, 0 failed, 97 s |
| `hooks_setup.py` | rc 0, 82 checks, 0 failed, 288 s |
| `pr_args.sh` | rc 0, 319 checks, 0 failed, 414 s |

Replays ran beside them. `bare_array.py` and `shell_hazard.py`: `--check` and `--self-test` rc 0. No bash 3.2 and no macOS machine was used, so this is no macOS pass.

## 7. Notes

Note: two handlers that keep the watcher alive have no check. Without the `TimeoutExpired` catch in `origin_head`, one hang of origin ends the watcher; without the `TypeError` catch in `load_lease`, a lease file that is a list does. Both removals leave the self-test green, and `harness/hang4.py` shows the watcher gone in each. The code at the head is right. The repair of F4 should add both checks, since the harm is the same.
Carry: R13-LOOPS-end

Note: three more removals stay green: the 15 s limit on `ls-remote`, `kill -0` before a start is refused for a held `train.pid`, and `allow_abbrev=False`. The second only refuses more starts. The first would let a hanging origin hold up a reading without limit.
Carry: R13-LOOPS-end

Note: a lease file rewritten with a NUL character in `head_ref` also ends the watcher (`ValueError`), at both heads. It takes a damaged file that is still valid JSON. Treating any exception of a reading as a failed reading would close it.
Carry: R13-LOOPS-end

Note: `launch_detached` waits 10 s for `train.pid`, and a pinned lease reading may take 15 s. With origin answering after 12 s it reports that no train started, and the train then runs, at both heads. It has its `train.pid`, and only a pin set through `HPO_LOOP_*` or handed to `add` reaches this.
Carry: R13-LOOPS-end

Note: this was the fourth round, from which the reviewer's contract says a re-cut is owed. F4 and its two missing checks sit in one function and its two readers.
Carry: dismissed: the orchestrator decides the form of the next round

## 8. Harnesses

`rep.py`, `replay.py` and `mut.py` are copies from the earlier refs. `new4.py`, `disk4.py`, `hang4.py` and `mutx.py` are this reviewer's. `disk4.py` needs root, as it mounts a tmpfs. Its first version left room in the log's last page, so no write failed and all rows ended normally; that run is discarded and the version here pads the log first.
