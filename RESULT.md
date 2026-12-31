Fix review: merge ac55a8396f0b96488f049d38b45af8a8a79f1280

Round 5, over e11e359b2c194ffe5183029f801e886e6989554d; only that difference was read. No pull request, so no body, CI run or bus nonce was read. Linux, 4 cores. Nothing merges before v12.0.0.

F4 is repaired. No blocking finding. Six notes, of which the first two are worth a line of code each.

## 1. F4

`harness/disk4.py` of verdict 38b45275a7, the real `train.sh`, end time 16 s ahead, 1 run per head; the state 8 s after the end time:

| row | e11e359b2c | ac55a8396f |
|---|---|---|
| E1 disk full at the end time | train and child alive | ended |
| E2 disk full for 1.5 s during one failed reading | train and child alive, watcher gone before the end time | ended |
| E3 null: the same failed reading, disk free | ended | ended |
| E4 null: nothing done | ended | ended |
| E5 a child that prints | ended, 1 process alive | the same |

`harness/renew5.py`, in process, the log full at the wake after a sleep past the end time: the old watcher raised `OSError` and signalled nothing; the new one signals the loop. Null: signalled at both.

**Does a line still bypass the helper?** No. `watch_lease` has four writes and all go through `_say`; the functions it calls print nothing.

**Can the helper hide something the owner has to see?** Not from the session hook. The hook does not use `_say`; it reads the registrations itself. `harness/hook5.py` at the new head: the hook named an expired, a half-written, a list and a NUL registration (`END loop` or `REFUSE loop`), and not the healthy one. What is lost is log text: of 300 lines written over a full disk and one after it was freed, only the last was in the log. See note 3.

## 2. The small repairs

| repair | e11e359b2c | ac55a8396f |
|---|---|---|
| NUL in `head_ref` for one reading (`uni5.py`) | watcher gone, loop alive 4 s after its end time | watcher alive, loop ended |
| the hook beside a NUL registration (`hook5.py`) | names no loop | names every bad one |
| `hang4.py`: origin hangs 25 s; lease file a list for 1.5 s | not run again | watcher and train alive, both |

Settle time, `harness/settle5.py`: `launch_detached` over the real `train.sh`, 1 run per head:

| row | 10 s (old) | 30 s (new) |
|---|---|---|
| origin answers at once | started, 0.2 s | started, 0.2 s |
| origin answers after 12 s | reports no start after 10.0 s, and the train runs | started, 12.2 s |
| refused lease | rc 2 with its reason, 0.2 s | the same |
| a start that never takes `train.pid` | reports no start, 10.0 s | reports no start, 30.0 s |

So the longer time removes a false "did not start". It slows only a start that hangs, or a closing train that does not go; no reason is hidden. The two waits can follow each other, so `add` may hold the queue lock for 60 s by these constants (read, not run). The one caller found with a limit of its own, `churn_guard.py`, allows 240 s.

## 3. Removals

`harness/mut5.py` at the new head: null green, 13 of 16 red. Red: the catch in `_say`, its print, the bare print for REFUSE and for END, each of the four lines not said, and the five checks for the older handlers (NUL, hang, 15 s limit, list, abbreviated option). Three stay green: notes 1 and 4.

## 4. Self-tests at the new head, side by side

| script | result |
|---|---|
| `liveness.py` | rc 0, 46 checks, 0 failed |
| `merge_train.py` | rc 0, 1003 checks, 0 failed |
| `train.sh` (unchanged; it runs the watcher) | rc 0 |

`hooks_setup.py` and `pr_args.sh` are not changed here and were not run again. No macOS machine was used.

## 5. Notes

Note 1: the RENEW line put back to a bare print leaves the self-test green, and the harm is F4's own: a disk full at the wake would end the watcher. The code at the head is right (`renew5.py`). A third row beside E1 and E2 would hold it. I do not block on it, because the helper and its two shown failures are pinned and this line is correct.
Carry: R13-LOOPS-end

Note 2: the NUL repair does not reach a lone surrogate in `head_ref` (`"main\ud800"`, valid JSON). The reading now fails cleanly, but printing the reason raises `UnicodeEncodeError`, which is a `ValueError` and not an `OSError`, so `_say` lets it through: the watcher ends and the loop outlives its end time, at both heads. The hook got worse in this one case: the old head printed `UNREADABLE liveness hook: UnicodeEncodeError`, the new head ends in a traceback and prints none of its lines, those of other loops included. The same crash from a surrogate in `name` is older than this difference (`renew5.py`, both heads). It takes a file damaged into exactly such an escape, the reach at which the NUL was a note, so this is one too. Fix: catch `ValueError` in `_say`, and have the hook's own print replace what it cannot encode. Not tried.
Carry: R13-LOOPS-end

Note 3: when the disk is still full as the watcher ends the train, the reason is written nowhere, and the hook has no line either, since the registration goes with the train. Before the repair the train ran on instead, so this is the better of the two.
Carry: dismissed: a log on a full disk cannot hold it

Note 4: two more removals stay green: `flush=True` in `_say`, and the bare print for UNWATCHED. The first was unchecked before; without it a line reaches the log late. The second ends a watcher that is ending anyway.
Carry: dismissed: neither lets a loop outlive its lease

Note 5: no self-test holds the 30 s. `merge_train.py` reads 1003 checks, 0 failed with 10 (the last verdict) and with 30.
Carry: dismissed: a tuning constant, measured in section 2

Note 6: this was the fifth round; from the fourth the reviewer's contract says a re-cut is owed.
Carry: dismissed: the orchestrator decides the form of the next round

## 6. Harnesses

`disk4.py`, `hang4.py`, `new4.py`, `rep.py` and `mutx.py` are copies from verdict 38b45275a7. `mut5.py`, `uni5.py`, `hook5.py`, `settle5.py` and `renew5.py` are this reviewer's. `disk4.py` and `hook5.py` need root, as they mount a tmpfs. Discarded: a first `disk4.py` start refused because its work folder existed, and a first `uni5.py` run that resolved the tree's path wrongly, so that its null failed too.
