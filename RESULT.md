head=f446f34269da02ce487dd7f3a4bf68b77e5f7ac3
target=f446f34269da02ce487dd7f3a4bf68b77e5f7ac3
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=3fe3944f71de9fdba646dcec44f733dd692ddec8
carried-from=ciproxy/4839-992ff1e9-r3: the closure check of the 44 scripts other than tests/entities.py (no refusal there); their closures.json entries and every file outside tests/closures.json are identical in the two merged trees
run.sh rc=0 MODE: SCOPED -- 7 script(s) run, 37 scoped out.
closure-check rc=0
closure-no-copies rc=0
VERDICT: PASS

## Read this first: one recording was discarded

tests/entities.py was recorded three times here. The first recording failed the check (rc=1); the second and third passed (rc=0). The closure-check rc above is that of the second and third.

| recording | tree | kernel.pid_max | check rc | inert reads | files not in the closure |
|---|---|---|---|---|---|
| 1, discarded | worktree | 32768 (default) | 1 | 10030 (9964 not listed) | not reached by the check; 354 by the same comparison |
| 2 | same worktree | 4194304 | 0 | 9 | 0 |
| 3 | plain clone | 4194304 | 0 | 9 | 0 |

- All three recorded runs of entities.py exited 0. Recordings 2 and 3 read the four enumerators the repair adds, and so did 1.
- Recording 1's extra reads include PNG files and 10030 of the 11336 tracked INERT files. Its git index was settled before it started, so a racy index alone does not explain it.
- Likely cause: PID reuse in `strace_files` (tests/closure.py). When a process git starts gets a PID that an exited Python process had, the PID is still in the Python set, so git's content scan is counted as Python reads. A six-line synthetic trace reproduces this: a git thread with a fresh PID yields no inert read, with a reused PID it yields the file. Recordings 2 and 3 passed 32768 PIDs while running.
- Not proven for recording 1 itself: its trace is deleted by the recorder. The PID limit was not the only difference: the gate ran beside recording 1, and recordings 2 and 3 ran beside each other.
- The PID limit was raised in this container only. No repository file was changed. main has the same `strace_files`, so this is not from this pull request, and it can produce the same false red for any long recording.

## Delta proof

- `git diff --name-only 992ff1e9..f446f342`: tests/closures.json only (four added lines in the tests/entities.py entry). The delivery row did not change, and nothing came from main.
- r3's merged tree was rebuilt from 992ff1e9 and the same main; its hash equals r3's a97340ec. It differs from this merged tree by those four lines only.
- origin/main moved to a1e6856484 during the run. Everything here was measured against c2f41ca8.

## Gate

- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge-base = c2f41ca8> ./tests/run.sh`: 11 test scripts passed, 35 scoped out. tests/stress.py was scoped out, so no lone re-run was owed.
- The `FAIL a3:` and `FAIL a4:` lines in its log are planted controls in entities.py, followed by the `ok` that asserts them.
- The gate and recording 1 ran at the same time on 4 cores.

## closure-check

Command, for each recording: `python3 tests/closure.py check --in-dir D --partial` (`--partial` because only one script was re-recorded). Output of 2 and 3:

    note: tests/entities.py lists 2 file(s) this run did not touch (safe: over-scoped)
    closure: committed closures cover every file this run touched

Recording 1: `INERT READS UNDER-APPROXIMATED`, then 9964 paths, all under tests/entities.py; the list is left out here.

Python here is 3.14.7; the workflow records on 3.13. The model field below is withheld, as in r3.

TOKENS input_tokens=50 output_tokens=18578 cache_creation_input_tokens=118387 cache_read_input_tokens=2839872 turns=27
METER started=2026-12-23T04:06:27Z finished=2026-12-23T05:29:56Z wall_s=5009 logs_bytes=2504808 model=withheld
