# Design: R11-CARRY-RELAY-P12 (revision 2)

Base: `origin/main` 60bf20fb40194468d6edf4f81dba2632449dd37d. Revision 1 (c30d194e72) was read at 180261f94a;
`git diff --stat 180261f94a 60bf20fb40 -- tools/` is empty, so every pin below holds at both. Predecessor
R11-INSTR-prepr-once is unmerged: handoff head 235009868045930068b485d55b97bc7dc1f461f0, unchanged. It touches
`tools/audit/seat/update_pr.sh` only at the argument check and the two merge sites; re-pin update_pr.sh against
its merged tree before building. Size L. This revision answers verdict 87da98fead (section 8).

## 1. Owning seam

`tools/audit/seat/cloud_relay.sh` owns the change: the pass, the handoff arm's launch, stuck_arm's bound and the
no-return arm. `tools/audit/seat/update_pr.sh` owns its holder loop and its conflict exit, which the relay reads.
`tick_loop.sh`, `open_driver.py` and `ledger.py` only call or read the relay: no change. `tests/seam_map.json` maps
no instrument path, so the seam follows `fixer.md` step 17. update_pr.sh is called only by the relay's launch and
by hand: one concern, no two-owner split.

## 2. Re-measured carries at the base

| carry | at base | disposition |
|---|---|---|
| 0 NOBODY-OWED | noreturn_arm counts a moved handoff/ or handoff-wip/ ref as a return (cloud_relay.sh:871, `mut:noreturnmoved`); ledger.py's `no body ref` waits `AGING_DEFAULT` | build (§3d) |
| 1, 2 holder loop | update_pr.sh:64 greps `^$P/` only; :69 exits BUSY via pr_busy (pr_args.sh:72) | build (§3e) |
| 3, 5, 6a serial stall | handoff_arm waits on each update (cloud_relay.sh:734); probe_arm runs once per pass, before it (:1028) | build (§3a) |
| 4 tick self-test HEAD | not reproduced (revision 1, run at 180261f94a; tools/ unchanged since): from a worktree on a local branch, rc=0, 48 ok / 0 FAIL, HEAD and branch unchanged (0 of 1 runs). The detached case is pinned at the base by the rows at tick_loop.sh:505 ("from a detached checkout behind origin/main passes and does not move its HEAD") and :507 (the GIT_DIR variant) | dismissed; the fixer re-runs the detached case once and cites both rows beside the run |
| 5 conflict retried | a conflict is retry class: 3 tries at 30 min backoff (:746-747), not keyed on main | build (§3c) |
| 5 bound line | stuck_arm (:799) prints `push-stuck` past `HPO_PUSH_STUCK_SECS` (900 s) for any held `upd-*.lock` | build (§3f): a bound of its own for a relay job |
| 6b stale BLOCKED verdict | probe-refused carries the HELD-STALE verdict with its re-dispatch command; `git grep -n probe-refused -- tools` names only cloud_relay.sh and ledger.py's kind table (:109): no reader routes it to a fixer | why names the verdict kind (built); routing to the fixer queue stays **owed** (§7) |
| 6c merge-tree first | update_pr.sh:88 reads merge-tree before app_push's prepr | dismissed: built at :88 |
| 6d disposed refusal re-run | dispose (:344) clears the level line; handoff_arm never asks `disposed` for a handoff key | build: a disposed key at that sha is skipped |
| 6e level once per pass | caused by the stall | built by §3a; open_driver.py's `BOARD_RE` unchanged |
| 7 check prototype | not in the tree; the orchestrator's dispatch-s15 STATE-HANDOFF files hold it | precondition, §5 |

Carried figures with no in-tree enumerator (124 of 628 fires, the stall durations, 5729 s) are snapshots from
the orchestrator's relay log. The fixer cites them as the RCA does and never restates them as measured here.

## 3. Shape

**(a) Detached updates.** handoff_arm launches update_pr.sh as now (pr_own_group, a levelled tools tree, the same
output capture) and no longer waits. Each launch is a job directory under the state dir, keyed `<topic> <hs> <bs>`,
holding the wrapper pid, the start epoch, the PR, the branch-lock name, bonly, the output and a status file the
wrapper writes atomically at exit. Each handoff_arm first reaps finished jobs through today's tail unchanged
(:736-765: BUSY skip, content/retry, applied-body record, approve-held-runs, reviewer dispatch) and logs
`REAPED #<pr> rc=<n> after <s> s`; then it launches up to a slot bound (new relay knob, default 1). A key with a
live job goes on the level as handoff-skipped `#<pr> UPDATING pid=<p> <age>s` (#3358). Slot k has tree
`relay-tools-<k>` with its own lock, released by the wrapper (:735 moves there). No bound kills a job, before or
after: `pr_bounded` covers `--self-test` alone (update_pr.sh:36). A stopped pass leaves its jobs; each job's
update ends its own children (pr_own_group, R10-PUSHER-REAP), so none survives the job.

```
before: pass ─probe─confirm─handoff[update_pr ……… 35-94 min ………]─fold─stuck─noreturn─ sleep
after:  pass ─probe─confirm─handoff[reap; launch ⇢ job]─fold─stuck(job bound)─noreturn─ sleep 120 ─ pass ─probe …
                                     job: wrapper → update_pr (own pgid, own lock, own tools slot) → status file
```

**(b) Verdicts.** probe_arm and confirm_arm unchanged; a pass now ends in seconds, so a verdict returning during an
update posts within one `--interval`.

**(c) Conflict.** update_pr.sh exits a status of its own (neither 75 nor 2; the fixer names it) when merging the
code head or origin/main conflicts, printing the paths and main's sha. The relay keeps the key with that sha in a
conflict file and does not relaunch it until the handoff tip, the body or origin/main moves; it is owed as
handoff-update `CONFLICT main=<sha12>: fixer reconcile`, not a retry.

**(d) No body owed.** A separate check in noreturn_arm's fixer branch, beside the dispatch-age gate (:863), reads
its own `ls-remote` of handoff/, handoff-wip/, handoff-body/ (it does not reuse :864-872, which run only past `lim`).
It keeps the `win` fall-off (`age <= win`). When code moved after the fire, the body did not, and the newest code
commit is older than a new knob (default 3600 s): seat-no-return with why `NO BODY <topic> code <tip12> <age>min
continuation`, or `pending fold` when the wip BLOCKED.md names CARRY-LANDED alone. ledger.py's 4 h line stays.

**(e) Holder loop.** update_pr.sh:64 takes every worktree on $BR under $PR_STATE, keeps both guards (clean; HEAD
an ancestor of origin/$BR) and adds, outside $P, worktree_gc.sh's cwd_inside (:719): no live holder. Exit 2
(unreadable) keeps it BUSY. The two holders of carry 1: paths from the orchestrator; one outside the state dir
is stated in the body, not widened to.

**(f) The job bound (verdict point 1).** stuck_arm keeps 900 s for every lock no relay job holds (hand runs,
seats). A lock whose name is a live relay job's branch-lock name gets a new relay knob (the job-stuck knob; the fixer names it),
default 7200 s: above the longest single update the carries record (5729 s, carry 6c; carry 6 puts a local prepr
at 60-110 min, 6600 s at the top). STUCK_PY takes that bound and the live jobs' lock names as two more arguments;
the line stays kind `push-stuck` (the board carries it, ledger.py:109), why `STUCK <branch> <pid> <age>s relay-job`.
That line is carry 5's "longer than a bound" line. The enumerator from the fix on:
`grep -o 'REAPED #[0-9]* rc=[0-9]* after [0-9]* s' <relay log> | awk '{print $4}' | sort -n` gives n, p90 and max;
the fixer re-sets the default when max exceeds it.

## 4. Alternatives

- **A second watch-mode relay** (the local workaround): two writers of `<log>.level` and the ledger race on
  level_set, and it is out of tree. §3a keeps one writer.
- **Concurrent updates the pass still waits on**: the pass blocks on the slowest; stuck and probe still wait.
- **probe_arm polled inside the wait**: interleaves two arms' level_set calls mid-pass; stuck and no-return stay blocked.
- **§3f: keep 900 s and silence every relay-job lock**: the bound line carry 5 asks for would never print.

## 5. Sibling sites and traces

`git grep -n 'wait "\$PR_REAP_LEAD"\|update_pr.sh' -- tools/audit/seat/*.sh tools/pr/*.sh`: cloud_relay.sh:733-734
is the relay's only launch; open_pr.sh and handoff_push.sh are run by hand, out of scope.
`git grep -n 'grep "^\$P/"' tools/audit/seat`: update_pr.sh:64 alone. `git grep -n 'HPO_PUSH_STUCK_SECS' -- tools`:
every reader of the old bound gets the job bound or is named out of scope. cwd_inside traced to its tail (lsof, ps,
open files, :719-731). Run the bugclasses.json checks for N-relay-handoff-starvation and N-orphaned-handoff on the
new launch. **Carry 7 precondition**: the fixer takes the check-script prototype from the orchestrator; each of
its behaviours becomes a cloud_relay.sh self-test row or is dismissed by name; its session paths are never
tracked. The watch-mode relay retires with §3a; the tracked `watch` subcommand stays.

## 6. Evidence, by file

- `cloud_relay.sh` self-test, rows failing at the base and passing on the fix: (i) one stub per stall instance of
  carry 5 (hold-all, long prepr, conflict on main), a probe ref pushed after launch: POSTED on the next pass while
  the job runs. (ii) UPDATING on the level during the job; the tail only after status 0. (iii) a conflict stub not
  relaunched with tip and main unmoved, relaunched once main moves. (iv) no body: a body at 30 min silent; code
  without a body at 61 min owes; a body older than the fire is not a return; CARRY-LANDED alone says pending fold;
  a fire older than `HPO_RELAY_NORETURN_WINDOW_SECS` stays silent. (v) a disposed retry key is not re-run.
  (vi) a HELD-STALE blocked verdict's why names blocked. (vii) §3f: a live relay job's lock at 20 min is silent;
  one past the job-stuck knob is push-stuck with `relay-job`; a hand-run lock at 20 min is push-stuck as today
  (null control). A job-bound mutant (the job bound replaced by the 900 s bound) fails the 20-min row.
- **Null control** (brief): revert §3a alone and each of (i)'s rows fails, the verdict unposted until the stub ends.
- Flipped rows, rewritten and never deleted, each named in the PR body with its finding: :1994 "a relay TERMed
  mid-update TERMs the update alone first" and :2004 "with no stub, the relay runs update_pr.sh beside it as the
  lead" (R10-PUSHER-REAP), and the #2549 group-signal rows after :2006. New contract: a stopped pass leaves the job,
  and no process of the job survives its end.
- update_pr.sh self-test (today it delegates, :36-38): a clean seat worktree at origin head under the state dir is
  detached and the run proceeds (BUSY at the base); a live cwd inside, a commit origin lacks, unreadable lsof: BUSY.
- Mutation targets, each with a `mut:` tag killed: reap-before-launch, the slot bound, the conflict key's main sha,
  the no-body `win` fall-off, the third holder guard, the disposed skip, the job bound.
- No goldens move; neither claim file changes. Instruments pages: `tools/audit/seat/instruments/cloud_relay.sh.md`
  and `tools/audit/seat/instruments/update_pr.sh.md`.

## 7. Hot files, serial position, carries, siblings

Serial after R11-INSTR-prepr-once merges. Owes carries 0-3 and 5-7 as built above; carry 4 dismissed with its
number; carry 6b's fixer-queue routing stays owed and is carried to the group that owns the fixer queue's reader.
No p1/p2 split: no pinned grader in a restoring job gains a registration.
Hot `cloud_relay.sh` siblings: R11-CARRY-FOLD-ARM and R11-CARRY-TICK-OWED (deferred; the second to land rebases),
and **design/r11-carry-toolchain** (19ccdd8060, open):
- **The RCA file** R10-RCA-FIXER-NOBODY-STALL under dev/audit/rca (absent at the base), named by both notes (this
  group's carry 0; toolchain part C). The first of the two groups to merge writes it from the orchestrator's
  root-cause result, passing `ref_privacy.py guard`, with a closure or INERT entry; the second cites it at its path
  and re-pins to it, writing nothing. A seat without the result pushes BLOCKED with a `Question:` line and never
  invents the file.
- **tools_level's shape.** Toolchain part A owns the ref (origin/toolchain/stable) and the RELAY-STALE gate before
  probe_arm. This group owns only the slot count and the lock's release. Every `relay-tools-<k>` is levelled to
  the one ref tools_level levels to: origin/main until part A lands, origin/toolchain/stable after. On a
  RELAY-STALE pass handoff_arm does not run, so no reap and no launch; status files wait for the next fresh pass,
  and running jobs finish from the tree they launched from. Whichever lands second rebases onto the other's
  tools_level.

## 8. Answers to verdict 87da98fead

1. product-tradeoff-regression: §3f gives a relay job its own bound, sourced and enumerated, with row (vii) and
   a job-bound mutant; §4 adds the alternative that lost.
2. architecture-unsound: §7 names design/r11-carry-toolchain, which group writes the RCA and which cites it, and
   the ref every slot tree is levelled to before and after part A.
- dr-term-rows: §6, flipped rows. Revision 1's "bounded by its own pr_bounded" was wrong; §3a corrects it.
- dr-nobody-gate: §3d reads its own refs and keeps `win`; row (iv) includes the fire past the window.
- dr-carry4-detached: §2 carry 4 cites :505 and :507; the fixer runs the detached case.
- dr-6b-queue: §2 and §7 keep the routing owed and name the missing reader.

## Notes for the fixer

- A reap that reads a partial status file keeps the job. Count slots from live wrapper pids; a dead job with no
  status is reaped as rc 1, retry class, why `update ended without status`.
- The roster's `resume.stage` is `deferred` (owner ruling 2026-11-17, R12); check the stage before building.
