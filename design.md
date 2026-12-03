# Design: R11-CARRY-RELAY-P12

Base: `origin/main` 180261f94a3212996580a1c5b39755ccaf406769. Predecessor R11-INSTR-prepr-once:
handoff head 235009868045930068b485d55b97bc7dc1f461f0 (design approved at 55e771a125). It touches
`tools/audit/seat/update_pr.sh` only at the argument check (a `handoff/` branch refused, a merged PR refused)
and the two merge sites (main merged through its merge drivers). It moves no line this note relies on except
a one-line shift below the usage line. Every pin is at the base. Before building, re-pin
update_pr.sh against the predecessor's merged tree. Size L.

## 1. Owning seam

`tools/audit/seat/cloud_relay.sh` owns the change: the pass, the handoff arm's update launch,
and the no-return arm. `tools/audit/seat/update_pr.sh` owns its holder loop (carry 1/2) and the
conflict exit (§3c), which it reports and the relay reads. `tools/audit/seat/tick_loop.sh`,
`tools/audit/seat/open_driver.py` and `tools/audit/seat/ledger.py` only call or read the relay: no
change. `tests/seam_map.json` maps no instrument path, so the seam follows `fixer.md` step 17's
file ownership. The two files form one concern: update_pr.sh is called only through the relay's
launch line and by hand. No two-owner split.

## 2. Re-measured carries at the base

| carry | at base | disposition |
|---|---|---|
| 0 NOBODY-OWED | noreturn_arm counts a moved handoff/ or handoff-wip/ ref as a return (cloud_relay.sh:871, `mut:noreturnmoved`). The ledger's `no body ref` (ledger.py:623) waits `AGING_DEFAULT` | build (§3d) |
| 1, 2 holder loop | update_pr.sh:64 greps `^$P/` only; :69 exits BUSY via pr_busy (pr_args.sh:72) | build (§3e) |
| 3, 5, 6a serial stall | handoff_arm waits on each update (cloud_relay.sh:734). probe_arm runs once per pass, before it (:1028) | build (§3a) |
| 4 tick self-test HEAD | **dismissed, does not reproduce**: tick_loop.sh --self-test from a worktree on a local branch at the base gave rc=0, 48 ok / 0 FAIL, and HEAD and branch were unchanged. Its rows "the self-test run from a detached checkout behind origin/main passes and does not move its HEAD" and the GIT_DIR variant pin the detached case | dismissed: 0 of 1 runs moved HEAD |
| 5 conflict retried | a conflicting update is classed as retry: 3 tries at 30 min backoff (:746-747). It is not keyed on main | build (§3c) |
| 5 bound line | stuck_arm (:799) already prints `push-stuck` past `HPO_PUSH_STUCK_SECS`, and the board carries that kind (ledger.py:109). It cannot run while the pass sits in :734 | built by §3a, no new line |
| 6b stale BLOCKED verdict | topic_verdict puts a HELD-STALE verdict on the level as probe-refused with its re-dispatch command. The why does not say whether the verdict blocks | build: the why names the verdict's first line kind (merge/blocked) |
| 6c merge-tree before heavy steps | update_pr.sh:88 already reads merge-tree before app_push's prepr. The predecessor's receipts remove most of the repeated prepr | dismissed: the check exists at :88; the wall is OPEN-PREPR-SLOW's (deferred) |
| 6d disposed refusal re-run | dispose (:344) removes the level line. handoff_arm never asks `disposed` for a handoff key, so a retry-class key re-runs | build: handoff_arm skips a key whose handoff ref at that sha is disposed |
| 6e level once per pass | caused by the stall: the level is rewritten each pass, and a pass no longer blocks (§3a) | built by §3a; open_driver.py's `BOARD_RE` unchanged |
| 7 the check prototype | not in the tree. Its text lives in the orchestrator's dispatch-s15 STATE-HANDOFF files | precondition, §5 |

Carried figures with no enumerator in the tree (124 of 628 fires, the stall durations) are snapshots
from the orchestrator's relay log. The fixer re-measures them from that log or cites them as the
RCA does, never restates them as measured here.

## 3. Shape

**(a) Detached updates.** handoff_arm launches update_pr.sh exactly as now: pr_own_group, the
levelled tools tree, and the same output capture. It no longer waits. Each launch is a job
directory under the state dir, named for its key (`<topic> <hs> <bs>`). It holds the pid, the
start epoch, the PR, the bonly flag, the output and an exit-status file. A small wrapper writes the
status file when the run ends. At its start, each handoff_arm pass first reaps finished jobs.
For each, it runs today's post-update tail unchanged (:736-765): the BUSY skip, the
content/retry classing, the applied-body record, approve-held-runs and the reviewer dispatch.
Then it launches new updates up to a slot bound, a new relay environment knob the fixer names
(default 1, today's load). A key with a live job is not launched again. It goes on the level as
handoff-skipped `#<pr> UPDATING pid=<p> <age>s`, the kind BUSY already uses (#3358: no silent
skip). Each slot has its own tools tree (relay-tools-<slot> with its lock), released by the
wrapper at exit, not by the pass. :735 moves into the wrapper. tools_level still refuses
re-levelling a tree whose lock names a live pid.

```
before: pass ─probe─confirm─handoff[update_pr ……… 35-94 min ………]─fold─stuck─noreturn─ sleep
after:  pass ─probe─confirm─handoff[reap; launch ⇢ job]─fold─stuck─noreturn─ sleep 120 ─ pass ─probe …
                                     job: update_pr ……… (own pgid, own lock) ……… status file
```

Invariants kept: one update per branch (pr_branch_lock); a stopped pass no longer TERMs an update
(the job outlives it under update_pr.sh's own `pr_bounded`, and stuck_arm reports it). The reap
lead (PR_REAP_LEAD) now covers only the wrapper's launch. Ordering kept: an applied body is recorded
only after its job's status reads 0.

**(b) Verdicts.** No change to probe_arm or confirm_arm. They run every pass, and a pass now ends in
seconds, so a verdict returning during an update posts within one `--interval`. tick_loop.sh's
`pass --confirm` launch and its no-overlap check are unchanged.

**(c) Conflict.** update_pr.sh exits a status of its own when merging the code head or origin/main
conflicts. The fixer names it; it is neither 75 nor 2. It prints the conflicted paths and origin/main's
sha. The relay records the key with that main sha in a conflict file and does not launch it again
until the handoff tip, the body or origin/main moves. Meanwhile it is owed on the level as handoff-update
`CONFLICT main=<sha12>: fixer reconcile`, not counted as a retry.

**(d) No body owed.** In noreturn_arm's fixer branch, before the dispatch-age gate (:863), when
handoff/ or handoff-wip/ moved after the fire and handoff-body/ did not: if the newest code commit is older
than a new relay knob (default 3600 s), it is owed as seat-no-return (a kind the tick already keys) with
why `NO BODY <topic> code <tip12> <age>min continuation`. When the topic's handoff-wip BLOCKED.md names
CARRY-LANDED alone, the why says `pending fold` instead. The ledger's 4 h `no body ref` stays as the backstop.

**(e) Holder loop.** update_pr.sh:64 takes every worktree on $BR under $PR_STATE, not only `$P/`. It
keeps both guards (clean; HEAD an ancestor of origin/$BR) and adds a third for one outside $P: worktree_gc.sh's
cwd_inside (:719) reads no live holder (cwd, argv, open file). Exit 2 (unreadable) keeps it: BUSY as today.
The function is sourced or copied by the fixer's choice. The trace below applies to whichever reads it. The
two holders carry 1 names: the fixer takes their paths from the orchestrator. One outside the state dir is
stated in the body, not widened to.

## 4. Alternatives

- **A second watch-mode relay (the local workaround).** It lost because two writers of the same `<log>.level`
  and ledger race on level_set, and it is out of tree. §3a keeps one writer.
- **Concurrent updates with the pass still waiting on all of them.** It lost because the pass still
  blocks on the slowest update, so stuck_arm and probe_arm still wait.
- **Probing inside the wait loop (poll probe_arm while waiting).** It lost because it interleaves two
  arms' level_set calls mid-pass and keeps the stuck and no-return arms blocked.

## 5. Sibling sites and traces

`git grep -n 'wait "\$PR_REAP_LEAD"\|update_pr.sh' -- tools/audit/seat/*.sh tools/pr/*.sh`: every blocking
update launch. Only cloud_relay.sh:733-734 is the relay's; open_pr.sh and handoff_push.sh are seats
run by hand, out of scope. `git grep -n 'grep "^\$P/"' tools/audit/seat`: holder loops (update_pr.sh:64 alone
expected). Trace cwd_inside to its tail: it reads lsof and ps, then open files (:719-731). Run the
bugclasses.json class checks for N-relay-handoff-starvation and N-orphaned-handoff on the new launch.
**Carry 7 precondition**: the fixer takes the dispatch seats' check-script prototype from the orchestrator. For
each behaviour it has, the fixer adds a self-test row in cloud_relay.sh or dismisses that behaviour by name.
Its session paths are never tracked. The detached watch-mode relay retires with §3a. The tracked
`watch` subcommand stays: it is the orchestrator's poll, and no finding names it.

## 6. Evidence, by file

- `tools/audit/seat/cloud_relay.sh` self-test, rows that fail at the base and pass on the fix:
  (i) a stub update that sleeps past one pass, with a probe ref pushed after launch. Each of the five
  stall instances is a row whose stub reproduces its shape: hold-all, long prepr, conflict on main.
  The verdict is POSTED on the next pass while the job runs. (ii) The UPDATING level line during the job,
  and the tail (bodied record, dispatch) only after its status reads 0. (iii) A conflict-status stub is
  not relaunched with the tip and main unmoved, and is relaunched after main moves. (iv) No body: a body
  at 30 min is silent, code without a body at 61 min owes, a body older than the fire is not a return,
  and CARRY-LANDED alone says pending fold. (v) A disposed retry key is not re-run. (vi) A HELD-STALE
  blocked verdict's why names blocked.
  **Null control** (brief): revert §3a only and each of (i)'s five rows fails, with the verdict unposted
  until the stub ends.
- update_pr.sh self-test (today it only delegates, :36-38): add rows. A clean seat worktree at the origin
  head under the state dir is detached and the run proceeds (BUSY at the base). Controls: a live cwd
  inside stays BUSY; a commit origin lacks stays BUSY; unreadable lsof stays BUSY.
- Mutation targets: the reap-before-launch line, the slot bound, the conflict key's main sha, the
  no-body gate's placement before :863, the third holder guard and the disposed skip. Each gets a
  `mut:` tag the self-test kills.
- No goldens move, and neither claim file changes. Instruments pages: `tools/audit/seat/instruments/cloud_relay.sh.md`
  and `tools/audit/seat/instruments/update_pr.sh.md`. Land the NOBODY RCA in dev/audit/rca under the name
  R10-RCA-FIXER-NOBODY-STALL (carry 0), passing the ref_privacy.py guard, and classify the new file.

## 7. Hot files, serial position, carries

Hot: cloud_relay.sh (shared with R11-CARRY-FOLD-ARM and R11-CARRY-TICK-OWED, both deferred: the second
to land rebases) and update_pr.sh (the predecessor's). Serial after R11-INSTR-prepr-once merges. Owes
carries 0-3 and 5-7 as built above. Carry 4 is dismissed with its number. No p1/p2 split: no pinned
grader in a restoring job gains a registration.

## Notes for the fixer

- Write the job's status file atomically (temp file, then mv). A reap reading a partial file keeps the job.
- Count the slot bound from live job pids, not from the directories: a dead job with no status is reaped as
  rc 1, retry class, with why `update ended without status`.
- The roster's `resume.stage` is `deferred` (owner ruling 2026-11-17, R12). The dispatch that runs this design
  is the orchestrator's. Check the stage before building.
