# r11-carries-open: merged groups hold their own carries and issues, and a round-12 group is named in round 11

Root-cause seat, `root-cause.md`, 2026-11-29. Measured on the round-11 roster
branch `handoff/audit-r11-roster` from `e29c218b4e` (2026-11-21T21:07+01:00,
the roster's landing) to `2a229c4189` (2026-11-29T12:51+01:00), 258 roster
commits, and at `origin/main` `b34a7a2386`. Every script and output named
below is under `dev/audit/rca/r11-carries-open/`. Scripts run from the
repository root with `python3 -I`. Nothing was written to the roster or to
GitHub.

**Tooling freeze.** Every tracked tool change below is a proposal for the
round-end instrument triage (`instrument-carries-to-round-end-triage`, tooling
freeze), with a local prototype allowed. It is not built in this round unless
the owner rules otherwise.

## 1. The defect, reproduced

At `2a229c4189`, `census.out` lists 9 groups at stage `carries-open`:

| group | PR | pending carries | open issues wired |
|---|---|---|---|
| R11-CLOSEOUT-CLEANUP | #3942 | 18 of 19 | 12 |
| R11-PRODUCT-TEXT-PINS | #3945 | 5 of 5 | 0 |
| R11-OWNER-MODE-LEGS | #3869 | 5 of 5 | 0 |
| R11-OWNER-STEP-KICK | #3883 | 5 of 5 | 0 |
| R11-SELFTEST-SCOPE-P3 | #3953 | 1 of 4 | 0 |
| R11-RCA-CLASS-I1 | #3952 | 1 of 1 | 2 |
| R11-SEAM-cycle-solve | #3738 | 0 | 6 |
| R11-SEAM-comments-tests | #3808 | 0 | 3 |
| R11-D3-PINS-money | #3927 | 0 | 2 |

That is 35 pending carries on 6 merged groups and 25 open issues on 6 merged
groups. All 25 issues are open (`gh api repos/.../issues/<n>`). 7 are `[policy]
recurring friction` issues, 17 are class issues (`[R11-...]`), and 1 is a
delivered per-group issue: #3918, the money seam's 40 surviving mutants, which
#3927 built and which has been open for 53.5 h. No merged PR of the nine closes
any of them. `closingIssuesReferences` is empty for #3927, #3738, #3808, #3952
and #3942, because each group wires its issues under `issues`, not `fixes`.

The R12 instance: `d31aebd826` (2026-11-28T17:16+01:00, `roster_edit
append-group R12-D0-CONTINUATION-GUARD`) created a round-12 group in the
round-11 roster. Its `next_step` read "next round's D0 stage per
carry-3881.json". It stayed `not-started` until `29040db038`
(2026-11-29T00:02+01:00), 6.8 h, when the owner's 2026-11-28 ruling (#3881 is a
product bug fixed in round 11) absorbed it into R11-CARRY-D0-CONTINUATION
(`r12_life.sh`).

## 2. The causes, tested

### 2a. The merge-time marker reads a grammar no writer is told to write

`postmerge.py`'s `marks` step is the one merge-time writer of carry marks. It
reads only body lines matching `DISPOSED`:

    ^[ \t]*(?:[-*][ \t]+)?Carry (\d+): (built here|dismissed)\b(?: \(([^)\n]*)\))?

No contract, template or instrument a fixer reads names that line.
`git grep "built here"` over `.github`, `dev/governance`, `tools/pr`,
`tools/policy`, `.claude/skills`, `tools/audit/briefs` and the instruments guide
finds nothing. The only other mention is a comment in `bus.sh` (P605,
`Carry N: not built here`). The PR template asks for `## Forward-carry` lines
ending `Carry: <dest>`, which `roster_sync` and `carry_audit` read. That is a
different grammar, and it routes findings to other groups. It does not dispose
of the group's own roster carries.

Measured over every merged round-11 group with a PR (`disposed_census.txt`):
104 groups, of which 66 hold carries. In those 66 bodies, 62 name `Carry N` in
some form and **2** contain a `DISPOSED` line: #3664 (5 lines) and #3633 (1
line). The other bodies dispose of each carry in prose. For example, #3945
writes `- **Carry 0 (b30f48ba), setpoint_check.py module docstring.** ...
is replaced`. The bold marker and the missing `: built here` mean `DISPOSED`
does not match it. None of the 14 bodies of the instances this record was
handed has a `DISPOSED` line (#3942, #3945, #3869, #3883, #3953, #3952, #3882,
#3955, #3954, #3951, #3940, #3738, #3808, #3927).

**And zero lines is read as nothing owed.** `postmerge()` (main `b34a7a2386`):

    queued = marks + ([f"set-stage {group} done --at-sha {sha}"] if code != 0 else [])
    if not queued:
        continue  # a clean sync and no mark: nothing to queue, nothing owed

The `roster_sync --apply` step then writes `carries-open`
(`roster_lib.closing_stage`) and exits 0, and postmerge prints
`postmerge #N <sha>: nothing owed`.

**Reproduction.** `replay_postmerge.py` drives main's `postmerge.postmerge()`
with a fake runner: no GitHub write and no push, with the merged body and the
roster at the parent of the transition commit. `build_cases.py` finds every
merge transition on the roster branch:

- 22 transitions to `carries-open` with a pending carry (`cases_defect.tsv`):
  main prints `nothing owed` on **22 of 22** (`replay_main_mod_defect.out`),
  #3945 included.
- 12 transitions straight to `done` (`cases_null.tsv`; the branch window holds
  only 12, not the 20 the contract's shadow asks for): main is clean on 12 of
  12 (`replay_main_mod_null.out`).

**Which side moved.** `postmerge.py`'s `marks` step and its grammar came first,
and the writers never adopted it: 2 of 66 bodies. It is a reader whose writer
was never wired. It is not a writer that drifted away from a reader.

### 2b. A merged group cannot forward, and nothing forwards for it

`roster_lib.CARRY_DEST_CLOSED` includes `carries-open`, "whose pull request
merged so no seat is left to build a carry parked there". `append-carry` and
`mark-carry moved` both refuse it as a destination. The refusal text in
`roster_sync.carry_plan` and `roster_edit.op_mark_carry` ends "a carry goes to
the live group owning the seam, else the producing group keeps the fix". So a
carry bound for a merged group stays on the producer. When the producer merges
in turn, the carry is parked on a second merged group.

R11-OWNER-MODE-LEGS shows this. Its five carries were appended while it was
live, from the bodies of `r11-owner-fault-hold`, `r11-owner-frost-hold`,
`r11-repair-3872`, `repair-3872` and `r11-repair-3882`. Each names MODE-LEGS as
the destination of a pin "owed on whichever lands second". #3869 merged second.
It built the frost pin, carry 1, item 8bcbefe1, writing it in prose as "Pin
built here (R11-OWNER-FROST-HOLD item 8bcbefe1)". Carry 3 restates the same
pin. The fault-hold pin, "the fault hold wins with a young leg latched"
(carries 0, 2 and 4), is not claimed built. R11-OWNER-FAULT-HOLD is live
(`in-progress`), but no line forwarded it there.

Two instruments disagree on what a `carries-open` group is owed.
`orchestrator_tick.undispatched` puts `carries-open` in `SEATLESS_STAGES` ("its
carries still owe a seat") and prints `UNDISPATCHED ... dispatch the next
part`. `roster_lib.CARRY_DEST_CLOSED` says no seat is left. `roster_sync`'s
docstring says "a person disposes the issue and sets `done`", and no role
contract names that person: `git grep carries-open` over `dev/governance` finds
nothing.

### 2c. Delivered issues stay open on the merged group

`roster_sync.hold_open` writes `carries-open` when the merge would orphan an
open issue. It is carry_audit's `orphaned` test, and it is right to refuse to
orphan an issue. But the hold is silent too: postmerge's stage step exits 0 and
owes nothing, so no seat is told. Two kinds sit under it at the tip:

- A per-group issue the PR delivered (#3918) but did not close, because the
  group wired it under `issues`. A `fixes` wire would have let the merge body
  close it.
- Class and friction issues (24) whose only owner is a merged group. They stay
  open for their class's barrier, but under no live owner.

### 2d. A round-12 name is a deferral, and the writer does not know it

`roster_lib.next_round_groups` and `round_roster` drop every group whose id
names a later round from this round's plan: `replan.py` (lines 1607-1634) and
`plan_page.py` (742) neither draw nor count it (owner, 2026-11-13). So
`R12-...` in the round-11 roster takes the work out of round 11's closure.
`op_append_group` checks the id is new, then lane, brief, source, savings,
hotfix, stage vocabulary, size vocabulary and `after`, but not the id's round
prefix. The orphan-carry rewire read carry-3881.json's `stage` ("D0 price
optimality, next round's finders") as a round, though finding-propagation.md
means a stage. RULINGS.md 2026-11-13 ("fold into the ongoing round if not
explicitly deferred by the owner or outsider") and the no-deferral ruling held
the opposite, and only the owner's absorption repaired it.

## 3. Named cause

**Instances of `N-vocabulary-drift` (#3766), a barriered class**: "a record's
writer holds one vocabulary and its reader holds another". Two pairs:

1. **The merged body → roster carry marks.** The reader (`postmerge.DISPOSED`)
   holds `Carry N: built here|dismissed (KEY)`. The writers (fixer.md, the PR
   template, the fixers) hold per-carry prose. The reader treats an empty match
   as nothing owed, so a merge with pending carries lands `carries-open` in
   silence. The grammar has no `moved <GROUP>` arm, so a fixer who knows the
   carry's owner cannot forward it at merge either.
2. **The group id → round membership.** The reader (`next_round_groups`, which
   the planner reads) holds "the `R<N>-` prefix is the round". The writer
   (`append-group`) holds the id as a free string.

**Why the class's barrier did not reach these.** The barrier is roster_lib's
`STAGE_KIND` registry and `sizes(durations)`, enforced by roster_edit at
set-stage, set-resume and append-group. Its unit is the roster's own field
vocabularies: stage and size. A PR body is not a roster field, and neither is a
group id's prefix. The countermeasure widens the unit; it does not add a
second barrier.

## 4. Process state: (c)

The process ran and did not produce the intended result:

- postmerge ran on every merge, a step the merge seat is bound to run
  (standing-merge.md: "`postmerge.py` runs after each merge: report its `OWED`
  lines, redo nothing by hand"). Its `marks` step was followed. It printed
  `nothing owed` on 22 of 22 merges that left carries pending, so the merge
  seat had nothing to report.
- roster_edit's schema barrier was followed on `d31aebd826`. It accepted the
  write because the round prefix is outside its unit.

This is not (b): no seat skipped a step. "Write the line" was never asked of
the fixer, and "forward the carry" was never asked of anyone. It is not (a):
both the marker and the barrier existed. It is not (d): nothing they relied on
changed. The grammar was unread from the start (2 of 66).

## 5. How far the class reaches

- **Earlier misses, same cause.** `timeline.out` covers 31 merges into
  `carries-open` in the window: 23 with pending carries and 8 held for issues
  only. 16 of the 23 were later discharged by hand. Their median time in
  `carries-open` was 24.9 h, and the longest were R11-PRE-SHARED-FILES
  (165.5 h) and R11-OUTSIDE-SELF-SETTING-PUMP (98.5 h). The hand marks on those
  groups were 46 `moved`, 40 `implemented` and 12 `dismissed` (`dwell.out`).
  The 40 `implemented` were work the merged PR had built and its body had
  stated, in prose.
- **The cadence the hand repair costs.** Runs of single `mark-carry` and
  `set-stage` commits on 11-28 and 11-29 average **4.66 min of seat wall-clock
  per op**, over 36 gaps (seven runs, 1.0 to 10.2 min mean).
- **The `Carry: <GROUP>` grammar** (`roster_sync.carry_plan`, `carry_audit`) is
  written: 62 bodies cite carries, and the template asks for it. It is not a
  second instance.
- **`orchestrator_tick` `UNDISPATCHED` against `CARRY_DEST_CLOSED`** is a
  third reading of the same stage, shown in 2b.
- **Later-round names.** The round-10 roster holds 31 `R11-` groups (16 by
  `append-group`). Those were the 2026-11-13 design: next-round pre-finder and
  intake groups, made before the cut-over. The round-11 roster has 1 `R12-`
  group from 25 `append-group` ops, which is this instance.

## 6. Countermeasures considered, in rung order

**Delete.** One option is to delete the `carries-open` stage and always write
`done`, auto-forwarding what is left. Rejected: `hold_open` exists so a merge
cannot orphan an issue (R10-RCA-ROSTER-SYNC-ORPHANS, eight issues lost), and
deleting the hold reopens that class. The stage is sound as a hold. What is
wrong is that it is silent and unowned. Deleting the `DISPOSED` step instead
leaves every mark by hand, the 4.66 min per op above.

**Self-repair: forward each open carry by file ownership at merge.** This was
the candidate in this record's brief. Prototyped as `carry_forward_proto.py`:
the one live receivable group whose `files` hold a path the carry cites. Run on
the 35 tip carries (`proto_tip.out`), it finds a unique owner for **6**. **3 of
those 6 are wrong**: R11-PRODUCT-TEXT-PINS carries 0, 2 and 4 were built by
#3945 (its body, carry by carry) and are owed `implemented`, not a move.
MODE-LEGS carry 0's real owner, R11-OWNER-FAULT-HOLD, is not found, because
the carry cites no file. **Rejected**: a file heuristic forwards the producer's
own built work away and misses the owner a seam names. Only the producer's PR
knows built from not built.

**Self-repair, accepted (proposal P1): postmerge owes every pending carry it
cannot mark, by name, with its op.** After a clean stage step, each pending
carry no `DISPOSED` line keyed is one
`OWED carry: <G> carry[i] has no disposition line: mark-carry <G> i
implemented <sha> | moved <GROUP> | dismissed <why>`. That opens the
`postmerge-owed` ledger event the merge seat already reads. Prototype:
`make_overlay.py` builds `overlay/postmerge.py` (one inserted block, and DISPOSED's pattern held in a variable so the copy is no second written grammar). Runs:

| run | main `b34a7a2386` | overlay |
|---|---|---|
| 22 defect merges (`cases_defect.tsv`) | 0 of 22 owed (all `nothing owed`) | **22 of 22 owed** |
| 12 null merges (`cases_null.tsv`) | 0 of 12 owed | **0 of 12 owed** |
| control: #3945 with 4 of 5 carries keyed (`cases_control.tsv`) | 4 marks queued, `nothing owed` | 4 marks queued, **only carry[4] owed** |

The control shows the overlay does not go green by skipping: a keyed carry is
marked and not owed, and the one unkeyed carry is owed. Standing cost: the
replay of 22 cases runs in 0.61-0.89 s on main and 0.77-1.14 s with the overlay
(3 runs each). That is not separable from noise, and the step makes no network
call. The same OWED line for a hold (`OWED issue-hold <G> #N`) covers 2c. The
overlay does not build that arm yet. It reads `hold_open`'s `held` tuple, which
the roster_sync step already computes.

**Narrow (proposal P2): give the writer the grammar, and let it forward.**
`DISPOSED` gains a `moved <GROUP>` arm (queued as `mark-carry <G> --match KEY
moved <GROUP>`, through `carry_receivable`), and its one definition moves to
roster_lib beside `CARRY_MARKS`. This is the barrier's unit widened: one
registry, the writer and the reader both importing it. The PR template's
`## Forward-carry` section names the line for a group's own roster carries:
`Carry N: built here (KEY)` | `moved <GROUP> (KEY)` | `dismissed (KEY,
reason)`. Fixers already dispose of carries one by one in 62 of 66 bodies; the
cost is the form, estimated under 1 min per carry and not measured. A fixer
who leaves a pin "owed on whichever lands second" then names that group at
merge, so no merged group holds it.

**New refusal, last (proposal P3): append-group refuses a later round's id.**
Why not an earlier rung: the planner deliberately reads the prefix as round
membership (2026-11-13), so the reader cannot be deleted or made to self-repair
without removing next-round pre-finder groups. `round_name_proto.py`'s
`round_name_why` refuses `R<M>-` with M > the roster's round
(`roster_lib.roster_round`) unless `--reason` cites a dated owner deferral. The
refusal prints its repair: `rename it R11-D0-CONTINUATION-GUARD, or pass
--reason citing the owner's dated deferral ruling`. Shadow run over the 25
`append-group` ops on the round-11 roster (`round_name_proto.out`): **1
refused**, the defect, and 24 healthy ops passed. Control: an owner-cited
reason ("tvofi 2026-11-18: the instrument-comment deferral to round 12")
passes.

**Not proposed:** a `policy_lint --pr-body` refusal of a body missing a
disposition line per pending carry. P1 owes the same carry at merge for
nothing, and P2 removes the cause. A refusal is held until P1 and P2 have run
for a round and the residue is counted.

## 7. Cost test

`cost(countermeasure, recurring) < cost(defect) x P(recurrence)`, in seat
wall-clock per merge of a group with carries.

- **cost(defect)**: 100 carries were pending across the 23 entries (`dwell.out`),
  4.35 per merge, at 4.66 min per hand op. With one `set-stage` that is about
  **25 min** of seat wall-clock per merge, not counting the median 24.9 h the
  group sits `carries-open`. During that time replan prices the group as work
  (HANDOVER.md, "A carries-open group does not read done at merge") and
  `UNDISPATCHED` asks for a seat. That last cost was not measured.
- **P(recurrence)**: measured, 64 of 66 merged bodies with carries lack the
  grammar (0.97). Over the window that came to 23 occurrences in 7.7 days.
- **cost(P1)**: under the noise floor of a 22-case replay, and no network
  call. Induced work: the OWED lines are the same discharge, moved to merge
  time and named, with nothing new added. Offspring: one ledger event kind
  reused (`postmerge-owed`), with no new artifact or pin.
- **cost(P2)**: under 1 min per carry for the fixer (estimate, from writing
  prose already), against 4.66 min per carry measured by hand later.
- **cost(P3)**: one regex per `append-group`. Defect side: 1 occurrence in the
  round, 6.8 h out of the plan, repaired by an owner ruling.

Verdict: P1 and P2 pass (under 1 + 4.4 min against 25 min x 0.97). P3 passes on
standing cost alone, because its cost is nil per op. P3 is owed in any case:
this is an instance of a barriered class, and `defect-root-cause.md` owes a
class-eliminating barrier for that.

## 8. What is owed, and by whom

- **Round-end instrument triage** (tooling freeze): proposals P1 (postmerge
  owes each undisposed carry and each held issue), P2 (one `DISPOSED` grammar
  in roster_lib with a `moved` arm, named in the PR template) and P3
  (append-group's round-prefix refusal with the owner-deferral exemption). The
  prototypes are `overlay/postmerge.py` (P1) and `round_name_proto.py` (P3),
  local only. P2 touches `.github/PULL_REQUEST_TEMPLATE.md`, which is policy,
  so the owner approves it before merging.
- **The orchestrator, now, by hand** (no tool change): dispose of the 35
  pending carries and 25 held issues at `2a229c4189`. Use `implemented <merge
  sha>` where the merged body states the carry built (all five of #3945's, and
  MODE-LEGS carries 1 and 3), `moved R11-OWNER-FAULT-HOLD` for the fault-hold
  pin (MODE-LEGS carries 0, 2 and 4, once read unbuilt at main), and close
  #3918 as delivered by #3927. The overlay's OWED lines, run as a local
  instrument overlay at each merge until P1 lands, name each carry with its op.
- **The class record**: `dev/audit/config/bugclasses.json`'s
  `N-vocabulary-drift` gains these two instances and `rca` cites this file. The
  orchestrator lands that on its records branch. This seat opens no PR.
- **The two-reader contradiction** on `carries-open` (`SEATLESS_STAGES` against
  `CARRY_DEST_CLOSED`) goes into P1's triage entry. Once P1 owes the carries at
  merge, `UNDISPATCHED` should read a `carries-open` group as owed a
  disposition, not a fixer.

## 9. Files

`dev/audit/rca/r11-carries-open/`:

- `census.py`, `census.out`: the carries-open table at the tip.
- `timeline.py`, `timeline.out`: every stage transition into and out of
  `carries-open`.
- `dwell.py`, `dwell.out`: dwell, entries and mark kinds.
- `disposed_census.txt`: per merged group, its carries, its `DISPOSED` lines
  and its `Carry N` mentions.
- `build_cases.py`, `cases_*.tsv` (scratch paths shown as `<scratch>`):
  replay cases.
- `replay_postmerge.py`, `make_overlay.py`, `overlay/postmerge.py`,
  `replay_*.out`: the P1 runs.
- `carry_forward_proto.py`, `run_proto.sh`, `proto_tip.out`: the rejected
  file-ownership forward.
- `round_name_proto.py`, `round_name_proto.out`: the P3 shadow.
- `r12_life.sh`: the R12 group's lifetime.
