# Review packet #3965
head: c443a1bc9e56200eb0272f671a678c5931f6551e
base: 456613c0cfa0b800cc1f82488e13e28901cadc49

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141467336978 success
arch-score / arch-score id=141476180470 success
arm id=141466743369 skipped
budget-raise-gate / budget-raise-gate id=141476180511 success
cancel-superseded id=141476180084 success
codeql id=141476180104 skipped
codeql / Analyze (actions) id=141467081516 success
codeql / Analyze (javascript-typescript) id=141467081492 success
codeql / Analyze (python) id=141467081527 success
gate id=141476179555 success
governance id=141476199628 skipped
governance / env-matrix id=141467081654 success
governance / instrument-self-tests id=141467081622 success
governance / policy-docs id=141467081662 success
governance / record id=141467083789 skipped
governance / wave-script id=141467081624 success
hassfest id=141476206971 skipped
hassfest / hassfest id=141467081554 success
kernel-points id=141476180143 skipped
pr-contract id=141476180810 skipped
pr-contract / pr-contract id=141474148396 success
prelude id=141476179508 success
sweep-self id=141476755335 skipped
tests id=141476219455 skipped
tests / arch-instrument id=141467593937 success
tests / briefs id=141467081579 success
tests / browser id=141467593911 success
tests / ci-ratchet id=141473941056 skipped
tests / claims-autofix id=141468793085 skipped
tests / closure-scope id=141467081633 success
tests / closures id=141467593888 success
tests / closures-autofix id=141473940822 skipped
tests / coverage id=141467593913 success
tests / coverage-ratchet id=141467971736 success
tests / fast (3.14, 1/2) id=141467594005 success
tests / fast (3.14, 2/2) id=141467593900 success
tests / graders-head-copy id=141467971655 success
tests / lane-proofs id=141468791739 success
tests / mutation id=141467081613 success
tests / mutation-autofix id=141467805782 skipped
tests / mutation-pins id=141467805631 skipped
tests / nightly-ha id=141467595408 skipped
tests / nightly-status id=141467081587 failure
tests / replay id=141467595782 skipped
tests / typing id=141467593837 success
validate id=141476180418 skipped
validate / validate-hacs id=141467081533 success

## Refusals
none

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I dev/audit/rca/r11-carries-open/census.py
             `dev/audit/rca/r11-carries-open/census.py` is in the tree at this head
  ok         python3 -I dev/audit/rca/r11-carries-open/timeline.py
             `dev/audit/rca/r11-carries-open/timeline.py` is in the tree at this head
  ok         python3 -I dev/audit/rca/r11-carries-open/dwell.py
             `dev/audit/rca/r11-carries-open/dwell.py` is in the tree at this head
  ok         bash dev/audit/rca/r11-carries-open/run_proto.sh
             `dev/audit/rca/r11-carries-open/run_proto.sh` is in the tree at this head
  ok         bash dev/audit/rca/r11-carries-open/r12_life.sh
             `dev/audit/rca/r11-carries-open/r12_life.sh` is in the tree at this head

FIGURES: 5 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/config/bugclasses.json b/dev/audit/config/bugclasses.json
index e9bab05b01..cad8b1bf27 100644
--- a/dev/audit/config/bugclasses.json
+++ b/dev/audit/config/bugclasses.json
@@ -5883,6 +5883,24 @@
       "doc": [
         "dev/audit/rca/R11-RCA-BOTMERGE-ROW.md"
       ]
+    },
+    "r11-carries-open": {
+      "class": "N-vocabulary-drift",
+      "level": "instance-or-process",
+      "subject": "a merged group's pending carries and wired open issues land carries-open in silence: postmerge's DISPOSED grammar is read by no writer, and a round-12 group id is read as round 11; 22 of 22 merges with pending carries printed nothing owed",
+      "trigger": "class: instance of N-vocabulary-drift (#3766), a barriered class; 23 carries-open entries in 7.7 days",
+      "date": "2026-11-29",
+      "status": "proposed",
+      "parts_missing": [
+        "barrier not built: P1 (postmerge owes each undisposed carry and held issue), P2 (one DISPOSED grammar with a moved arm), P3 (append-group round-prefix refusal); tooling freeze, round-end instrument triage"
+      ],
+      "process_state": "(c) postmerge ran on every merge and printed nothing owed; the roster schema barrier was followed and its unit excludes a PR body and a group id's prefix",
+      "countermeasure": "proposed P1-P3: owe each carry at merge, one grammar in roster_lib, a round-prefix refusal at append-group; under 1 + 4.4 min against about 25 min x 0.97 per merge of a group with carries",
+      "landed": null,
+      "in_tree_home": "dev/audit/rca/r11-carries-open.md",
+      "doc": [
+        "dev/audit/rca/r11-carries-open.md"
+      ]
     }
   },
   "N-registry-leak": {
@@ -6410,7 +6428,8 @@
     "non_round_note": "Process defect recorded beside the class (R10-ORCH-ROSTER-SCHEMA's body): a triage verdict deferred the size check by citing carry 6 of R10-FLOW-TOOLKIT-MODEL as an existing control while that carry was not-started, so a pending carry was read as a landed one. Not an audit finding and not counted",
     "non_round_instances": [],
     "rca": [
-      "R10-N-vocabulary-drift"
+      "R10-N-vocabulary-drift",
+      "r11-carries-open"
     ],
     "rules": [],
     "rca_planned": [],
diff --git a/dev/audit/rca/r11-carries-open.md b/dev/audit/rca/r11-carries-open.md
new file mode 100644
index 0000000000..f993920c60
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open.md
@@ -0,0 +1,359 @@
+# r11-carries-open: merged groups hold their own carries and issues, and a round-12 group is named in round 11
+
+Root-cause seat, `root-cause.md`, 2026-11-29. Measured on the round-11 roster
+branch `handoff/audit-r11-roster` from `e29c218b4e` (2026-11-21T21:07+01:00,
+the roster's landing) to `2a229c4189` (2026-11-29T12:51+01:00), 258 roster
+commits, and at `origin/main` `b34a7a2386`. Every script and output named
+below is under `dev/audit/rca/r11-carries-open/`. Scripts run from the
+repository root with `python3 -I`. Nothing was written to the roster or to
+GitHub.
+
+**Tooling freeze.** Every tracked tool change below is a proposal for the
+round-end instrument triage (`instrument-carries-to-round-end-triage`, tooling
+freeze), with a local prototype allowed. It is not built in this round unless
+the owner rules otherwise.
+
+## 1. The defect, reproduced
+
+At `2a229c4189`, `census.out` lists 9 groups at stage `carries-open`:
+
+| group | PR | pending carries | open issues wired |
+|---|---|---|---|
+| R11-CLOSEOUT-CLEANUP | #3942 | 18 of 19 | 12 |
+| R11-PRODUCT-TEXT-PINS | #3945 | 5 of 5 | 0 |
+| R11-OWNER-MODE-LEGS | #3869 | 5 of 5 | 0 |
+| R11-OWNER-STEP-KICK | #3883 | 5 of 5 | 0 |
+| R11-SELFTEST-SCOPE-P3 | #3953 | 1 of 4 | 0 |
+| R11-RCA-CLASS-I1 | #3952 | 1 of 1 | 2 |
+| R11-SEAM-cycle-solve | #3738 | 0 | 6 |
+| R11-SEAM-comments-tests | #3808 | 0 | 3 |
+| R11-D3-PINS-money | #3927 | 0 | 2 |
+
+That is 35 pending carries on 6 merged groups and 25 open issues on 6 merged
+groups. All 25 issues are open (`gh api repos/.../issues/<n>`). 7 are `[policy]
+recurring friction` issues, 17 are class issues (`[R11-...]`), and 1 is a
+delivered per-group issue: #3918, the money seam's 40 surviving mutants, which
+#3927 built and which has been open for 53.5 h. No merged PR of the nine closes
+any of them. `closingIssuesReferences` is empty for #3927, #3738, #3808, #3952
+and #3942, because each group wires its issues under `issues`, not `fixes`.
+
+The R12 instance: `d31aebd826` (2026-11-28T17:16+01:00, `roster_edit
+append-group R12-D0-CONTINUATION-GUARD`) created a round-12 group in the
+round-11 roster. Its `next_step` read "next round's D0 stage per
+carry-3881.json". It stayed `not-started` until `29040db038`
+(2026-11-29T00:02+01:00), 6.8 h, when the owner's 2026-11-28 ruling (#3881 is a
+product bug fixed in round 11) absorbed it into R11-CARRY-D0-CONTINUATION
+(`r12_life.sh`).
+
+## 2. The causes, tested
+
+### 2a. The merge-time marker reads a grammar no writer is told to write
+
+`postmerge.py`'s `marks` step is the one merge-time writer of carry marks. It
+reads only body lines matching `DISPOSED`:
+
+    ^[ \t]*(?:[-*][ \t]+)?Carry (\d+): (built here|dismissed)\b(?: \(([^)\n]*)\))?
+
+No contract, template or instrument a fixer reads names that line.
+`git grep "built here"` over `.github`, `dev/governance`, `tools/pr`,
+`tools/policy`, `.claude/skills`, `tools/audit/briefs` and the instruments guide
+finds nothing. The only other mention is a comment in `bus.sh` (P605,
+`Carry N: not built here`). The PR template asks for `## Forward-carry` lines
+ending `Carry: <dest>`, which `roster_sync` and `carry_audit` read. That is a
+different grammar, and it routes findings to other groups. It does not dispose
+of the group's own roster carries.
+
+Measured over every merged round-11 group with a PR (`disposed_census.txt`):
+104 groups, of which 66 hold carries. In those 66 bodies, 62 name `Carry N` in
+some form and **2** contain a `DISPOSED` line: #3664 (5 lines) and #3633 (1
+line). The other bodies dispose of each carry in prose. For example, #3945
+writes `- **Carry 0 (b30f48ba), setpoint_check.py module docstring.** ...
+is replaced`. The bold marker and the missing `: built here` mean `DISPOSED`
+does not match it. None of the 14 bodies of the instances this record was
+handed has a `DISPOSED` line (#3942, #3945, #3869, #3883, #3953, #3952, #3882,
+#3955, #3954, #3951, #3940, #3738, #3808, #3927).
+
+**And zero lines is read as nothing owed.** `postmerge()` (main `b34a7a2386`):
+
+    queued = marks + ([f"set-stage {group} done --at-sha {sha}"] if code != 0 else [])
+    if not queued:
+        continue  # a clean sync and no mark: nothing to queue, nothing owed
+
+The `roster_sync --apply` step then writes `carries-open`
+(`roster_lib.closing_stage`) and exits 0, and postmerge prints
+`postmerge #N <sha>: nothing owed`.
+
+**Reproduction.** `replay_postmerge.py` drives main's `postmerge.postmerge()`
+with a fake runner: no GitHub write and no push, with the merged body and the
+roster at the parent of the transition commit. `build_cases.py` finds every
+merge transition on the roster branch:
+
+- 22 transitions to `carries-open` with a pending carry (`cases_defect.tsv`):
+  main prints `nothing owed` on **22 of 22** (`replay_main_mod_defect.out`),
+  #3945 included.
+- 12 transitions straight to `done` (`cases_null.tsv`; the branch window holds
+  only 12, not the 20 the contract's shadow asks for): main is clean on 12 of
+  12 (`replay_main_mod_null.out`).
+
+**Which side moved.** `postmerge.py`'s `marks` step and its grammar came first,
+and the writers never adopted it: 2 of 66 bodies. It is a reader whose writer
+was never wired. It is not a writer that drifted away from a reader.
+
+### 2b. A merged group cannot forward, and nothing forwards for it
+
+`roster_lib.CARRY_DEST_CLOSED` includes `carries-open`, "whose pull request
+merged so no seat is left to build a carry parked there". `append-carry` and
+`mark-carry moved` both refuse it as a destination. The refusal text in
+`roster_sync.carry_plan` and `roster_edit.op_mark_carry` ends "a carry goes to
+the live group owning the seam, else the producing group keeps the fix". So a
+carry bound for a merged group stays on the producer. When the producer merges
+in turn, the carry is parked on a second merged group.
+
+R11-OWNER-MODE-LEGS shows this. Its five carries were appended while it was
+live, from the bodies of `r11-owner-fault-hold`, `r11-owner-frost-hold`,
+`r11-repair-3872`, `repair-3872` and `r11-repair-3882`. Each names MODE-LEGS as
+the destination of a pin "owed on whichever lands second". #3869 merged second.
+It built the frost pin, carry 1, item 8bcbefe1, writing it in prose as "Pin
+built here (R11-OWNER-FROST-HOLD item 8bcbefe1)". Carry 3 restates the same
+pin. The fault-hold pin, "the fault hold wins with a young leg latched"
+(carries 0, 2 and 4), is not claimed built. R11-OWNER-FAULT-HOLD is live
+(`in-progress`), but no line forwarded it there.
+
+Two instruments disagree on what a `carries-open` group is owed.
+`orchestrator_tick.undispatched` puts `carries-open` in `SEATLESS_STAGES` ("its
+carries still owe a seat") and prints `UNDISPATCHED ... dispatch the next
+part`. `roster_lib.CARRY_DEST_CLOSED` says no seat is left. `roster_sync`'s
+docstring says "a person disposes the issue and sets `done`", and no role
+contract names that person: `git grep carries-open` over `dev/governance` finds
+nothing.
+
+### 2c. Delivered issues stay open on the merged group
+
+`roster_sync.hold_open` writes `carries-open` when the merge would orphan an
+open issue. It is carry_audit's `orphaned` test, and it is right to refuse to
+orphan an issue. But the hold is silent too: postmerge's stage step exits 0 and
+owes nothing, so no seat is told. Two kinds sit under it at the tip:
+
+- A per-group issue the PR delivered (#3918) but did not close, because the
+  group wired it under `issues`. A `fixes` wire would have let the merge body
+  close it.
+- Class and friction issues (24) whose only owner is a merged group. They stay
+  open for their class's barrier, but under no live owner.
+
+### 2d. A round-12 name is a deferral, and the writer does not know it
+
+`roster_lib.next_round_groups` and `round_roster` drop every group whose id
+names a later round from this round's plan: `replan.py` (lines 1607-1634) and
+`plan_page.py` (742) neither draw nor count it (owner, 2026-11-13). So
+`R12-...` in the round-11 roster takes the work out of round 11's closure.
+`op_append_group` checks the id is new, then lane, brief, source, savings,
+hotfix, stage vocabulary, size vocabulary and `after`, but not the id's round
+prefix. The orphan-carry rewire read carry-3881.json's `stage` ("D0 price
+optimality, next round's finders") as a round, though finding-propagation.md
+means a stage. RULINGS.md 2026-11-13 ("fold into the ongoing round if not
+explicitly deferred by the owner or outsider") and the no-deferral ruling held
+the opposite, and only the owner's absorption repaired it.
+
+## 3. Named cause
+
+**Instances of `N-vocabulary-drift` (#3766), a barriered class**: "a record's
+writer holds one vocabulary and its reader holds another". Two pairs:
+
+1. **The merged body → roster carry marks.** The reader (`postmerge.DISPOSED`)
+   holds `Carry N: built here|dismissed (KEY)`. The writers (fixer.md, the PR
+   template, the fixers) hold per-carry prose. The reader treats an empty match
+   as nothing owed, so a merge with pending carries lands `carries-open` in
+   silence. The grammar has no `moved <GROUP>` arm, so a fixer who knows the
+   carry's owner cannot forward it at merge either.
+2. **The group id → round membership.** The reader (`next_round_groups`, which
+   the planner reads) holds "the `R<N>-` prefix is the round". The writer
+   (`append-group`) holds the id as a free string.
+
+**Why the class's barrier did not reach these.** The barrier is roster_lib's
+`STAGE_KIND` registry and `sizes(durations)`, enforced by roster_edit at
+set-stage, set-resume and append-group. Its unit is the roster's own field
+vocabularies: stage and size. A PR body is not a roster field, and neither is a
+group id's prefix. The countermeasure widens the unit; it does not add a
+second barrier.
+
+## 4. Process state: (c)
+
+The process ran and did not produce the intended result:
+
+- postmerge ran on every merge, a step the merge seat is bound to run
+  (standing-merge.md: "`postmerge.py` runs after each merge: report its `OWED`
+  lines, redo nothing by hand"). Its `marks` step was followed. It printed
+  `nothing owed` on 22 of 22 merges that left carries pending, so the merge
+  seat had nothing to report.
+- roster_edit's schema barrier was followed on `d31aebd826`. It accepted the
+  write because the round prefix is outside its unit.
+
+This is not (b): no seat skipped a step. "Write the line" was never asked of
+the fixer, and "forward the carry" was never asked of anyone. It is not (a):
+both the marker and the barrier existed. It is not (d): nothing they relied on
+changed. The grammar was unread from the start (2 of 66).
+
+## 5. How far the class reaches
+
+- **Earlier misses, same cause.** `timeline.out` covers 31 merges into
+  `carries-open` in the window: 23 with pending carries and 8 held for issues
+  only. 16 of the 23 were later discharged by hand. Their median time in
+  `carries-open` was 24.9 h, and the longest were R11-PRE-SHARED-FILES
+  (165.5 h) and R11-OUTSIDE-SELF-SETTING-PUMP (98.5 h). The hand marks on those
+  groups were 46 `moved`, 40 `implemented` and 12 `dismissed` (`dwell.out`).
+  The 40 `implemented` were work the merged PR had built and its body had
+  stated, in prose.
+- **The cadence the hand repair costs.** Runs of single `mark-carry` and
+  `set-stage` commits on 11-28 and 11-29 average **4.66 min of seat wall-clock
+  per op**, over 36 gaps (seven runs, 1.0 to 10.2 min mean).
+- **The `Carry: <GROUP>` grammar** (`roster_sync.carry_plan`, `carry_audit`) is
+  written: 62 bodies cite carries, and the template asks for it. It is not a
+  second instance.
+- **`orchestrator_tick` `UNDISPATCHED` against `CARRY_DEST_CLOSED`** is a
+  third reading of the same stage, shown in 2b.
+- **Later-round names.** The round-10 roster holds 31 `R11-` groups (16 by
+  `append-group`). Those were the 2026-11-13 design: next-round pre-finder and
+  intake groups, made before the cut-over. The round-11 roster has 1 `R12-`
+  group from 25 `append-group` ops, which is this instance.
+
+## 6. Countermeasures considered, in rung order
+
+**Delete.** One option is to delete the `carries-open` stage and always write
+`done`, auto-forwarding what is left. Rejected: `hold_open` exists so a merge
+cannot orphan an issue (R10-RCA-ROSTER-SYNC-ORPHANS, eight issues lost), and
+deleting the hold reopens that class. The stage is sound as a hold. What is
+wrong is that it is silent and unowned. Deleting the `DISPOSED` step instead
+leaves every mark by hand, the 4.66 min per op above.
+
+**Self-repair: forward each open carry by file ownership at merge.** This was
+the candidate in this record's brief. Prototyped as `carry_forward_proto.py`:
+the one live receivable group whose `files` hold a path the carry cites. Run on
+the 35 tip carries (`proto_tip.out`), it finds a unique owner for **6**. **3 of
+those 6 are wrong**: R11-PRODUCT-TEXT-PINS carries 0, 2 and 4 were built by
+#3945 (its body, carry by carry) and are owed `implemented`, not a move.
+MODE-LEGS carry 0's real owner, R11-OWNER-FAULT-HOLD, is not found, because
+the carry cites no file. **Rejected**: a file heuristic forwards the producer's
+own built work away and misses the owner a seam names. Only the producer's PR
+knows built from not built.
+
+**Self-repair, accepted (proposal P1): postmerge owes every pending carry it
+cannot mark, by name, with its op.** After a clean stage step, each pending
+carry no `DISPOSED` line keyed is one
+`OWED carry: <G> carry[i] has no disposition line: mark-carry <G> i
+implemented <sha> | moved <GROUP> | dismissed <why>`. That opens the
+`postmerge-owed` ledger event the merge seat already reads. Prototype:
+`make_overlay.py` builds `overlay/postmerge.py` (one inserted block, and DISPOSED's pattern held in a variable so the copy is no second written grammar). Runs:
+
+| run | main `b34a7a2386` | overlay |
+|---|---|---|
+| 22 defect merges (`cases_defect.tsv`) | 0 of 22 owed (all `nothing owed`) | **22 of 22 owed** |
+| 12 null merges (`cases_null.tsv`) | 0 of 12 owed | **0 of 12 owed** |
+| control: #3945 with 4 of 5 carries keyed (`cases_control.tsv`) | 4 marks queued, `nothing owed` | 4 marks queued, **only carry[4] owed** |
+
+The control shows the overlay does not go green by skipping: a keyed carry is
+marked and not owed, and the one unkeyed carry is owed. Standing cost: the
+replay of 22 cases runs in 0.61-0.89 s on main and 0.77-1.14 s with the overlay
+(3 runs each). That is not separable from noise, and the step makes no network
+call. The same OWED line for a hold (`OWED issue-hold <G> #N`) covers 2c. The
+overlay does not build that arm yet. It reads `hold_open`'s `held` tuple, which
+the roster_sync step already computes.
+
+**Narrow (proposal P2): give the writer the grammar, and let it forward.**
+`DISPOSED` gains a `moved <GROUP>` arm (queued as `mark-carry <G> --match KEY
+moved <GROUP>`, through `carry_receivable`), and its one definition moves to
+roster_lib beside `CARRY_MARKS`. This is the barrier's unit widened: one
+registry, the writer and the reader both importing it. The PR template's
+`## Forward-carry` section names the line for a group's own roster carries:
+`Carry N: built here (KEY)` | `moved <GROUP> (KEY)` | `dismissed (KEY,
+reason)`. Fixers already dispose of carries one by one in 62 of 66 bodies; the
+cost is the form, estimated under 1 min per carry and not measured. A fixer
+who leaves a pin "owed on whichever lands second" then names that group at
+merge, so no merged group holds it.
+
+**New refusal, last (proposal P3): append-group refuses a later round's id.**
+Why not an earlier rung: the planner deliberately reads the prefix as round
+membership (2026-11-13), so the reader cannot be deleted or made to self-repair
+without removing next-round pre-finder groups. `round_name_proto.py`'s
+`round_name_why` refuses `R<M>-` with M > the roster's round
+(`roster_lib.roster_round`) unless `--reason` cites a dated owner deferral. The
+refusal prints its repair: `rename it R11-D0-CONTINUATION-GUARD, or pass
+--reason citing the owner's dated deferral ruling`. Shadow run over the 25
+`append-group` ops on the round-11 roster (`round_name_proto.out`): **1
+refused**, the defect, and 24 healthy ops passed. Control: an owner-cited
+reason ("tvofi 2026-11-18: the instrument-comment deferral to round 12")
+passes.
+
+**Not proposed:** a `policy_lint --pr-body` refusal of a body missing a
+disposition line per pending carry. P1 owes the same carry at merge for
+nothing, and P2 removes the cause. A refusal is held until P1 and P2 have run
+for a round and the residue is counted.
+
+## 7. Cost test
+
+`cost(countermeasure, recurring) < cost(defect) x P(recurrence)`, in seat
+wall-clock per merge of a group with carries.
+
+- **cost(defect)**: 100 carries were pending across the 23 entries (`dwell.out`),
+  4.35 per merge, at 4.66 min per hand op. With one `set-stage` that is about
+  **25 min** of seat wall-clock per merge, not counting the median 24.9 h the
+  group sits `carries-open`. During that time replan prices the group as work
+  (HANDOVER.md, "A carries-open group does not read done at merge") and
+  `UNDISPATCHED` asks for a seat. That last cost was not measured.
+- **P(recurrence)**: measured, 64 of 66 merged bodies with carries lack the
+  grammar (0.97). Over the window that came to 23 occurrences in 7.7 days.
+- **cost(P1)**: under the noise floor of a 22-case replay, and no network
+  call. Induced work: the OWED lines are the same discharge, moved to merge
+  time and named, with nothing new added. Offspring: one ledger event kind
+  reused (`postmerge-owed`), with no new artifact or pin.
+- **cost(P2)**: under 1 min per carry for the fixer (estimate, from writing
+  prose already), against 4.66 min per carry measured by hand later.
+- **cost(P3)**: one regex per `append-group`. Defect side: 1 occurrence in the
+  round, 6.8 h out of the plan, repaired by an owner ruling.
+
+Verdict: P1 and P2 pass (under 1 + 4.4 min against 25 min x 0.97). P3 passes on
+standing cost alone, because its cost is nil per op. P3 is owed in any case:
+this is an instance of a barriered class, and `defect-root-cause.md` owes a
+class-eliminating barrier for that.
+
+## 8. What is owed, and by whom
+
+- **Round-end instrument triage** (tooling freeze): proposals P1 (postmerge
+  owes each undisposed carry and each held issue), P2 (one `DISPOSED` grammar
+  in roster_lib with a `moved` arm, named in the PR template) and P3
+  (append-group's round-prefix refusal with the owner-deferral exemption). The
+  prototypes are `overlay/postmerge.py` (P1) and `round_name_proto.py` (P3),
+  local only. P2 touches `.github/PULL_REQUEST_TEMPLATE.md`, which is policy,
+  so the owner approves it before merging.
+- **The orchestrator, now, by hand** (no tool change): dispose of the 35
+  pending carries and 25 held issues at `2a229c4189`. Use `implemented <merge
+  sha>` where the merged body states the carry built (all five of #3945's, and
+  MODE-LEGS carries 1 and 3), `moved R11-OWNER-FAULT-HOLD` for the fault-hold
+  pin (MODE-LEGS carries 0, 2 and 4, once read unbuilt at main), and close
+  #3918 as delivered by #3927. The overlay's OWED lines, run as a local
+  instrument overlay at each merge until P1 lands, name each carry with its op.
+- **The class record**: `dev/audit/config/bugclasses.json`'s
+  `N-vocabulary-drift` gains these two instances and `rca` cites this file. The
+  orchestrator lands that on its records branch. This seat opens no PR.
+- **The two-reader contradiction** on `carries-open` (`SEATLESS_STAGES` against
+  `CARRY_DEST_CLOSED`) goes into P1's triage entry. Once P1 owes the carries at
+  merge, `UNDISPATCHED` should read a `carries-open` group as owed a
+  disposition, not a fixer.
+
+## 9. Files
+
+`dev/audit/rca/r11-carries-open/`:
+
+- `census.py`, `census.out`: the carries-open table at the tip.
+- `timeline.py`, `timeline.out`: every stage transition into and out of
+  `carries-open`.
+- `dwell.py`, `dwell.out`: dwell, entries and mark kinds.
+- `disposed_census.txt`: per merged group, its carries, its `DISPOSED` lines
+  and its `Carry N` mentions.
+- `build_cases.py`, `cases_*.tsv` (scratch paths shown as `<scratch>`):
+  replay cases.
+- `replay_postmerge.py`, `make_overlay.py`, `overlay/postmerge.py`,
+  `replay_*.out`: the P1 runs.
+- `carry_forward_proto.py`, `run_proto.sh`, `proto_tip.out`: the rejected
+  file-ownership forward.
+- `round_name_proto.py`, `round_name_proto.out`: the P3 shadow.
+- `r12_life.sh`: the R12 group's lifetime.
diff --git a/dev/audit/rca/r11-carries-open/build_cases.py b/dev/audit/rca/r11-carries-open/build_cases.py
new file mode 100644
index 0000000000..4265ef7097
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/build_cases.py
@@ -0,0 +1,70 @@
+#!/usr/bin/env python3
+"""Build replay cases from the roster branch history: every merge transition
+(a group moving from in-progress/not-started to done or carries-open).
+
+    python3 -I build_cases.py <roster ref> <scratch dir>
+
+Writes <scratch>/cases_defect.tsv (transitions to carries-open with a pending
+carry) and <scratch>/cases_null.tsv (the last 20 transitions straight to done),
+the roster for each at the transition commit's parent under <scratch>/rosters/,
+and each body under <scratch>/bodies/ (fetched with gh api when missing)."""
+import json
+import subprocess
+import sys
+from pathlib import Path
+
+sys.path.insert(0, "tools/audit/seat")
+import roster_lib as rl  # noqa: E402
+
+REF, S = sys.argv[1], Path(sys.argv[2])
+P = "dev/programme/rosters/wave-r11-groups.json"
+(S / "rosters").mkdir(exist_ok=True)
+(S / "bodies").mkdir(exist_ok=True)
+
+
+def git(*a):
+    return subprocess.run(["git", *a], capture_output=True, text=True).stdout
+
+
+revs = git("log", "--reverse", "--format=%H", REF, "--", P).split()
+prev = None
+defect, null = [], []
+for sha in revs:
+    try:
+        cur = json.loads(git("show", f"{sha}:{P}"))
+    except ValueError:
+        continue
+    if prev is not None:
+        pg = rl.groups_of(prev)
+        for n, g in rl.groups_of(cur).items():
+            r = g.get("resume") or {}
+            was = (pg.get(n, {}).get("resume") or {}).get("stage")
+            if was in ("in-progress", "not-started") and r.get("stage") in ("done", "carries-open") \
+                    and isinstance(r.get("pr"), int) and r.get("commit"):
+                pending = len(rl.pending_carries(pg[n], {}))
+                row = (r["pr"], n, r.get("branch") or "", r["commit"], sha, pending)
+                if r["stage"] == "carries-open" and pending:
+                    defect.append(row)
+                elif r["stage"] == "done" and pending == 0:
+                    null.append(row)
+    prev = cur
+null = null[-20:]
+
+
+def full(c):
+    return git("rev-parse", c).strip() or c
+
+
+for name, rows in (("cases_defect.tsv", defect), ("cases_null.tsv", null)):
+    out = []
+    for pr, n, br, commit, tsha, pending in rows:
+        rp = S / "rosters" / f"{tsha[:12]}.json"
+        if not rp.exists():
+            rp.write_text(git("show", f"{tsha}^:{P}"))
+        bp = S / "bodies" / f"{pr}.md"
+        if not bp.exists() or not bp.stat().st_size:
+            bp.write_text(subprocess.run(["gh", "api", f"repos/tvofi/heatpump_optimizer/pulls/{pr}",
+                                          "--jq", ".body"], capture_output=True, text=True).stdout)
+        out.append("\t".join([str(pr), n, br, full(commit), str(rp), str(bp)]))
+    (S / name).write_text("\n".join(out) + "\n")
+    print(name, len(out))
diff --git a/dev/audit/rca/r11-carries-open/carry_forward_proto.py b/dev/audit/rca/r11-carries-open/carry_forward_proto.py
new file mode 100644
index 0000000000..48a5b07c75
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/carry_forward_proto.py
@@ -0,0 +1,74 @@
+#!/usr/bin/env python3
+"""PROTOTYPE (local, tooling freeze): what postmerge would do with a merged
+group's pending carries, instead of leaving the group `carries-open` in silence.
+
+    python3 -I carry_forward_proto.py <roster.json> <group> <body.md> <merge-sha>
+
+Run from the repository root (it imports tools/audit/seat/roster_lib and
+postmerge). Per pending carry (roster_lib.pending_carries), in order:
+  1. a body DISPOSED line (postmerge.derive_marks, unchanged) -> its mark;
+  2. else the one live receivable group (roster_lib.carry_receivable, not the
+     producer) whose `files` hold a path the carry text cites -> `moved <G>`;
+  3. else OWED -- printed, never silent.
+Prints one line per carry: MARK|FORWARD|OWED, then a TOTAL line. Exit 1 when
+any carry is OWED (postmerge's OWED contract), else 0."""
+import json
+import re
+import sys
+from pathlib import Path
+
+sys.path.insert(0, "tools/audit/seat")
+import roster_lib as rl  # noqa: E402
+import postmerge as pm  # noqa: E402
+
+PATH = re.compile(r"[\w./-]+\.(?:py|json|md|sh|mjs|yml|yaml|txt)\b")
+
+
+def owners(roster, producer, text):
+    cited = {p.lstrip("./`") for p in PATH.findall(text)}
+    out = set()
+    for g in roster["groups"]:
+        if g["group"] == producer or not rl.carry_receivable(g):
+            continue
+        files = set(g.get("files") or [])
+        if any(c in files or any(f.endswith("/" + c) for f in files) for c in cited):
+            out.add(g["group"])
+    return cited, sorted(out)
+
+
+def plan(roster, group, body, sha):
+    g = rl.groups_of(roster)[group]
+    ops, owed = pm.derive_marks(body, roster, group, sha)
+    keys = []
+    for o in ops:
+        m = re.search(r"--match ('([^']*)'|(\S+))", o)
+        keys.append(m.group(2) if m.group(2) is not None else m.group(3))
+    rows = []
+    for i in rl.pending_carries(g, {}):
+        c = g["carry"][i]
+        if any(k and k in c for k in keys):
+            rows.append(("MARK", i, "body disposition line"))
+            continue
+        cited, own = owners(roster, group, c)
+        if len(own) == 1:
+            rows.append(("FORWARD", i, f"mark-carry {group} {i} moved {own[0]}"))
+        else:
+            rows.append(("OWED", i, f"{len(own)} live owner(s) {own[:4]} for cited {sorted(cited)[:3]}"))
+    return rows, owed
+
+
+def main():
+    roster = json.load(open(sys.argv[1]))
+    rows, owed = plan(roster, sys.argv[2], Path(sys.argv[3]).read_text(), sys.argv[4])
+    for k, i, why in rows:
+        print(f"{k} {sys.argv[2]} carry[{i}]: {why}")
+    for o in owed:
+        print(f"OWED mark: {o}")
+    n = {k: sum(r[0] == k for r in rows) for k in ("MARK", "FORWARD", "OWED")}
+    print(f"TOTAL {sys.argv[2]} pending={len(rows)} mark={n['MARK']} "
+          f"forward={n['FORWARD']} owed={n['OWED']}")
+    return 1 if (n["OWED"] or owed) else 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/rca/r11-carries-open/cases_control.tsv b/dev/audit/rca/r11-carries-open/cases_control.tsv
new file mode 100644
index 0000000000..6305956597
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/cases_control.tsv
@@ -0,0 +1 @@
+3945	R11-PRODUCT-TEXT-PINS	fix/r11-product-text-pins	a07ed5fb1a783c8f59c8790b8f8d85181974dfa1	<scratch>/rosters/5962d1cb6a93.json	<scratch>/bodies/3945-disposed.md
diff --git a/dev/audit/rca/r11-carries-open/cases_defect.tsv b/dev/audit/rca/r11-carries-open/cases_defect.tsv
new file mode 100644
index 0000000000..9b2f2674bb
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/cases_defect.tsv
@@ -0,0 +1,22 @@
+3737	R11-CARRY-DRAWMAP	fix/r11-carry-drawmap	35402f78175090abecbac8859c50d4d816ccd95b	<scratch>/rosters/428c3f3f2a94.json	<scratch>/bodies/3737.md
+3728	R11-SEAM-kernel-step	handoff/r11-seam-kernel-step	4ebd430fbff9a7b19582ca530a817f34abbafa16	<scratch>/rosters/d89dd6e518de.json	<scratch>/bodies/3728.md
+3812	R11-SEAM-actuation-release	handoff/r11-seam-actuation-release	9276ddf6b122816149ecba82a607aedf38d87ba1	<scratch>/rosters/1609a8e97ec1.json	<scratch>/bodies/3812.md
+3825	R11-SEAM-tests	handoff/r11-seam-tests	3210fcd7334af9a870a8a7c23322fcaead7e14eb	<scratch>/rosters/1e4c4815a8d8.json	<scratch>/bodies/3825.md
+3738	R11-SEAM-cycle-solve	handoff/r11-seam-cycle-solve	f52e700df1d291e6d60ed7d29625ed301908a108	<scratch>/rosters/f19b546a3cb3.json	<scratch>/bodies/3738.md
+3871	R11-OWNER-CARD-EXTERNAL-HEAT	handoff/r11-owner-card-external-heat	34c7a3f6100322063f675672cfdf51662ef53959	<scratch>/rosters/079ac8dd9065.json	<scratch>/bodies/3871.md
+3838	R11-OUTSIDE-ROOMS-3B	handoff/r11-outside-rooms-3b	bdcfee6dcc966d9801d418c2425d88a7cf7a712c	<scratch>/rosters/f6b9be75d1f6.json	<scratch>/bodies/3838.md
+3906	R11-PRE-TOKEN-LEDGER	handoff/r11-pre-token-ledger	8f22a3b2842987bf6da13dedb08c4b99b7447f1f	<scratch>/rosters/58a3670d95c8.json	<scratch>/bodies/3906.md
+3835	R11-SEAM-learners	handoff/r11-seam-learners	d66452586467967848c7cd6012c43bc955f0f9dc	<scratch>/rosters/c6d758cca771.json	<scratch>/bodies/3835.md
+3908	R11-PREPR-STEP-TIMING	handoff/r11-prepr-step-timing	fd93aa3e9b161e92ead26e04ba8311b3fc0fc7e5	<scratch>/rosters/72195a670199.json	<scratch>/bodies/3908.md
+3914	R11-SEAM-wallclock-dst		cb2026c3b563d6e78c8ca0c7c9491de372fbe2b3	<scratch>/rosters/03595a34d1b2.json	<scratch>/bodies/3914.md
+3925	R11-LATE-P2-ZONE-GATE		98541868add741cd1967a82614d3b3b81b9178ef	<scratch>/rosters/8db83c06397e.json	<scratch>/bodies/3925.md
+3940	R11-OWNER-FEATURES-SPLIT	handoff/r11-owner-features-split	a59a1b0d9ac782fabbe01eb84f4d4ff5a17aee43	<scratch>/rosters/9c2da356a25b.json	<scratch>/bodies/3940.md
+3883	R11-OWNER-STEP-KICK	handoff/r11-owner-step-kick	b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba	<scratch>/rosters/db88404a10c2.json	<scratch>/bodies/3883.md
+3942	R11-CLOSEOUT-CLEANUP	fix/r11-closeout-cleanup	66464081cbb2fb07db21bf3be5dbd23a74affdd4	<scratch>/rosters/6bf280636f4e.json	<scratch>/bodies/3942.md
+3952	R11-RCA-CLASS-I1	handoff/r11-rca-class-i1	6050fc1ffac213c67c990db959c7ba3d164889bb	<scratch>/rosters/a36e0f0a8d95.json	<scratch>/bodies/3952.md
+3882	R11-OWNER-FROST-HOLD	handoff/r11-owner-frost-hold	6d57b453b2496799f874235108acc80738722f11	<scratch>/rosters/f8f2ab078a16.json	<scratch>/bodies/3882.md
+3953	R11-SELFTEST-SCOPE-P3	handoff/r11-selftest-scope-p3	59376231bf3c64b1791ab1c2ef2f04a1812fab0a	<scratch>/rosters/5ebc5e42d85e.json	<scratch>/bodies/3953.md
+3955	R11-NO-READ-BUILDERS-C	handoff/r11-no-read-builders-c	d33d125f6d4c12a100041afb96dec3a21d8f1a81	<scratch>/rosters/b041e780778f.json	<scratch>/bodies/3955.md
+3945	R11-PRODUCT-TEXT-PINS	fix/r11-product-text-pins	a07ed5fb1a783c8f59c8790b8f8d85181974dfa1	<scratch>/rosters/5962d1cb6a93.json	<scratch>/bodies/3945.md
+3869	R11-OWNER-MODE-LEGS	handoff/r11-owner-mode-legs	04c40aaed423bbfc946934a909a6b53792c9f226	<scratch>/rosters/d8ada35865f8.json	<scratch>/bodies/3869.md
+3954	R11-RECARRY-HEAD-RULE	handoff/r11-recarry-head-rule	46626b09d7830ed07c57fd7ce7d4a8c11be1fe08	<scratch>/rosters/85be170494f2.json	<scratch>/bodies/3954.md
diff --git a/dev/audit/rca/r11-carries-open/cases_null.tsv b/dev/audit/rca/r11-carries-open/cases_null.tsv
new file mode 100644
index 0000000000..1722621c1e
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/cases_null.tsv
@@ -0,0 +1,12 @@
+3729	R11-SEAM-ratchets	handoff/r11-seam-ratchets	f269ecccb5f1dfd21eca03a3d5dcc43b3a145603	<scratch>/rosters/5a7d1acaaebd.json	<scratch>/bodies/3729.md
+3735	R11-SEAM-ratchet-raise	handoff/r11-seam-ratchet-raise	59b17e97ae1b65bd86c6b5423c0a5e993031c9a0	<scratch>/rosters/66dc0ca5d964.json	<scratch>/bodies/3735.md
+3880	R11-HOTFIX-REPLAN-ROSTER-REF	handoff/fix-replan-roster-ref	5594a34a49404109b8e0f18bd5be18ddbb667cdf	<scratch>/rosters/cbadbf8623be.json	<scratch>/bodies/3880.md
+3875	R11-SEAM-store	handoff/r11-seam-store	dc2b2bab316419ced8f919c256908275a2cc3e25	<scratch>/rosters/1a9bbac4e36c.json	<scratch>/bodies/3875.md
+3877	R11-OUTSIDE-3849	handoff/r11-outside-3849	dc5face1f630d6e2994c40922d6dbd6a6c85cec9	<scratch>/rosters/079ac8dd9065.json	<scratch>/bodies/3877.md
+3873	R11-ARCH-cycle-surface	handoff/r11-arch-cycle-surface	91773476edb3c66e60296c8a3e471b6855ea5796	<scratch>/rosters/d83f75cca405.json	<scratch>/bodies/3873.md
+3879	R11-SEAM-two-zone-slab		d9100de781ec174960655fdab1a5af48c303d7bd	<scratch>/rosters/7ced771ac3de.json	<scratch>/bodies/3879.md
+3896	R11-OUTSIDE-CI-3885	handoff/ci-3885-dup-dispatch	d7065ccff86d97967358d684c896240e57b1ef9e	<scratch>/rosters/7c01363b92d8.json	<scratch>/bodies/3896.md
+3874	R11-OWNER-EXTHEAT-OVERRIDE	handoff/r11-owner-extheat-override	1d3077736d4a7ced6ec15d9aec29f6bcf40fbae8	<scratch>/rosters/a9e2546624d8.json	<scratch>/bodies/3874.md
+3910	R11-LATE-P2-REPLAY-FINITE		ac10d0d798e1ae78cd2574ffcc713557a7aa82c3	<scratch>/rosters/2437f6be99e0.json	<scratch>/bodies/3910.md
+3913	R11-LATE-P1-OPTIONS		e84856520dc4de8d70b68d67a206c6f2278351ad	<scratch>/rosters/faa2e255767e.json	<scratch>/bodies/3913.md
+3928	R11-D3-PINS-plant	handoff/r11-d3-pins-plant	6359567bc4727e17ca0d8039574dd8283918b253	<scratch>/rosters/be96922b7f76.json	<scratch>/bodies/3928.md
diff --git a/dev/audit/rca/r11-carries-open/census.out b/dev/audit/rca/r11-carries-open/census.out
new file mode 100644
index 0000000000..4fa879db28
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/census.out
@@ -0,0 +1,46 @@
+Counter({'done': 99, 'deferred': 18, 'not-started': 13, 'in-progress': 12, 'carries-open': 9, 'absorbed': 4, 'refused': 1})
+R11-CLOSEOUT-CLEANUP pr=3942 commit=66464081cb carries=19 pending=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18] issues=[3313, 3637, 3656, 3706, 3756, 3761, 3766, 3770, 3771, 3785, 3788, 3922] discharged=False
+    0 From r11-hotfix-tick-seat-window, body item dd8248c8: The merge-time undefined-name detector, lands in the round-end proposal set (`tools/audit/seat/merge_train
+    1 The merge-time undefined-name detector, lands in the round-end proposal set (`tools/audit/seat/merge_train.py`'s merge step is its candidate site), for the roun
+    2 Moved from R11-INTAKE-R10-RESIDUE carry 141 (0-based, round-11 roster on handoff/audit-r10-roster): that carry is marked moved to this group but no copy was eve
+    3 Moved from R11-PRE-MACHINERY-LIMITER carry 13 (0-based, round-11 roster on handoff/audit-r10-roster): that carry is marked moved to this group but no copy was e
+    4 Instrument residue left behind (carry census 2026-11-21), for the round-end instrument triage beside the deferred R11-CARRY-MERGE-TRAIN, which takes no carry (o
+    5 Instrument residue left behind (carry census 2026-11-21), for the round-end instrument triage beside the deferred R11-CARRY-PREDICT, which takes no carry (owner
+    6 Instrument residue left behind (carry census 2026-11-21), for the round-end instrument triage; each was marked moved to R10-ROUND-PLAYBOOK-FINAL, whose re-home 
+    7 Round-11 review residue left behind (carry census 2026-11-21), for the round-end instrument triage and the next round's evaluation revision; each was routed by 
+    8 Moved from the root-cause record dev/audit/rca/R11-RCA-ENOBUFS.md (handoff/rca-enobufs at 1fd53e32cf, section 6 forward-carry). The listing of tracked files on 
+    9 From rca-modex, body item 2252fa00: The record's open questions are proposal P-R11-99 for round-end triage and land in `dev/programme/rosters/wave-r11-groups.js
+    10 From PR 3841, body item a41d3d0f: `tests/hastub`'s `SensorDeviceClass.TEMPERATURE_DELTA` is above the 2025.2.0 floor the stub stands for, and the `nightly-ha (2
+    11 From PR 3841, body item 252ca3f2: dev/governance/roles/fixer.md: contradiction: the dispatch names `tools/audit/seat/bus.sh` for the two pushes. `bus.sh` has no
+    12 - Class N-vocabulary-drift (#3766, no round-11 group held a finding of it): a record's writer holds one vocabulary and its reader holds another, so the writer a
+    13 From #3848 (running-signal fallback), body item 9dd174d5: when the running signal is unsettled or missing, duty_switch.running_now falls back to the planned dra
+    14 From #3848 (what-if default), body item 28656f4b: the what-if path (_solve_hubs without a base) still uses the default True (items 28656f4b)
+    16 From r11-repair-3942, body item b2749276: Carry 0 and Carry 1 (merge-time undefined-name detector, `merge_train.py` merge step candidate site): a round-end prop
+    17 From r11-repair-3942, body item 94574098: Carry 4, re-measured at ac9045c223 by reading `tools/audit/seat/`: merge_pr.sh deferral read is answered (classify rc 
+    18 From #3942 (r11-closeout-cleanup), body item 3e628f26: Round-1 reviewer follow-up: `dev/programme/HANDOVER.md`'s closeout dry-run enumerator omits `--orch-root`
+R11-PRODUCT-TEXT-PINS pr=3945 commit=a07ed5fb1a carries=5 pending=[0, 1, 2, 3, 4] issues=[] discharged=False
+    0 Moved from R11-INTAKE-R10-RESIDUE carry 88 (0-based at 572d7d4c86) by the round-11 orchestrator's INTAKE re-scope (2026-11-16, an approved stop: split by seam, 
+    1 Moved from R11-INTAKE-R10-RESIDUE carry 89 (0-based at 572d7d4c86) by the round-11 orchestrator's INTAKE re-scope (2026-11-16, an approved stop: split by seam, 
+    2 Moved from R11-INTAKE-R10-RESIDUE carry 90 (0-based at 572d7d4c86) by the round-11 orchestrator's INTAKE re-scope (2026-11-16, an approved stop: split by seam, 
+    3 Moved from R11-INTAKE-R10-RESIDUE carry 106 (0-based at 572d7d4c86) by the round-11 orchestrator's INTAKE re-scope (2026-11-16, an approved stop: split by seam,
+    4 Moved from R11-INTAKE-R10-RESIDUE carry 107 (0-based at 572d7d4c86) by the round-11 orchestrator's INTAKE re-scope (2026-11-16, an approved stop: split by seam,
+R11-SEAM-cycle-solve pr=3738 commit=f52e700df1 carries=2 pending=[] issues=[3744, 3765, 3768, 3794, 3796, 3799] discharged=True
+R11-SEAM-comments-tests pr=3808 commit=9e7abae6bb carries=1 pending=[] issues=[3746, 3777, 3778] discharged=True
+R11-OWNER-MODE-LEGS pr=3869 commit=04c40aaed4 carries=5 pending=[0, 1, 2, 3, 4] issues=[] discharged=False
+    0 From r11-owner-fault-hold, body item 346bf281: Carry 0 (from R11-OWNER-MODE-LEGS, body item 411606ae, the pin "the fault hold wins with a young leg latched"): n
+    1 From r11-owner-frost-hold, body item 8bcbefe1: Carry 0 (roster item 71b98dc2, from R11-OWNER-MODE-LEGS): its precondition, `_kept_leg`, is not on main (`git gre
+    2 From r11-repair-3872, body item b41faa3f: Carry 0 (from R11-OWNER-MODE-LEGS, body item 411606ae, the pin "the fault hold wins with a young leg latched"): not bu
+    3 From r11-repair-3882, body item 4f3e2ffe: Carry 0 (roster item 71b98dc2, from R11-OWNER-MODE-LEGS): its precondition, `_kept_leg`, is not on main (`git grep -c 
+    4 From repair-3872, body item 6497127d: Carry 3 (from r11-repair-3869, body item 05701723, restating carry 0's pin "the fault hold wins with a young leg latched")
+R11-OWNER-STEP-KICK pr=3883 commit=b0a4ae22de carries=5 pending=[0, 1, 2, 3, 4] issues=[] discharged=False
+    0 From r11-owner-step-kick, body item c0547df3: Leg R (replay on a bundle's own swap passes) needs a per-pass series of inlet rungs, levels and first writes that 
+    1 From r11-owner-frost-hold, body item c22c0c0e: Carry 2 (roster item 50f1ee5c, from R11-OWNER-STEP-KICK, T11, design carry frost-entry): STEP-KICK's `swap_at` is
+    2 From r11-repair-3882, body item 3bb11bf7: Carry 2 (roster item 50f1ee5c, from R11-OWNER-STEP-KICK, T11, design carry frost-entry): STEP-KICK's `swap_at` is not 
+    3 From #3883 (r11-repair-3883), body item ba8f0ab3: T11 pin owed by R11-OWNER-FROST-HOLD's carry (roster item c22c0c0e): whether a frost-hold entry after hot wate
+    4 From #3883 (r11-repair-3883), body item f6ad2e1b: fixer.md: cost: two fixer seats built R11-OWNER-STEP-KICK. Their heads `58a605d3a6` (the other local seat's te
+R11-D3-PINS-money pr=3927 commit=a7a868dd3f carries=0 pending=[] issues=[3755, 3918] discharged=True
+R11-SELFTEST-SCOPE-P3 pr=3953 commit=59376231bf carries=4 pending=[1] issues=[] discharged=False
+    1 Moved from R11-PRE-SHARED-FILES carry 13 (0-based at roster 8db83c0639) by the orphan-carry rewire 2026-11-28 (owner ruling tvofi 2026-11-28: orphaned carries a
+R11-RCA-CLASS-I1 pr=3952 commit=6050fc1ffa carries=1 pending=[0] issues=[3314, 3369] discharged=False
+    0 Moved from R11-SEAM-tests carry 3 (0-based at roster 8db83c0639) by the orphan-carry rewire 2026-11-28 (owner ruling tvofi 2026-11-28: orphaned carries are wire
+R12 group: R12-D0-CONTINUATION-GUARD {'stage': 'absorbed', 'branch': 'handoff/r12-d0-continuation-guard', 'commit': None, 'last_step': 'created by the orphan-carry rewire 2026-11-28 (owner ruling tvofi 2026-11-28: orphaned carries are wired to unstarted or new groups)', 'next_step': "next round's D0 stage per carry-3881.json; landing step: move the carry file into this group and wire #3881", 'note': 'closed 2026-11-28 by owner ruling tvofi 2026-11-28 (#3881 is a product bug fixed in round 11): moved into R11-CARRY-D0-CONTINUATION, which now holds #3881 and the carry-3881.json carry; this group has no destination of its own', 'absorbed_into': 'R11-CARRY-D0-CONTINUATION'}
diff --git a/dev/audit/rca/r11-carries-open/census.py b/dev/audit/rca/r11-carries-open/census.py
new file mode 100644
index 0000000000..84542a0620
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/census.py
@@ -0,0 +1,12 @@
+import json,sys,collections,re
+sys.path.insert(0,'tools/audit/seat'); import roster_lib as rl
+d=json.load(open(sys.argv[1])); G={g['group']:g for g in d['groups']}
+print(collections.Counter((g.get('resume') or {}).get('stage') for g in G.values()))
+for n,g in G.items():
+    r=g.get('resume') or {}
+    if r.get('stage')=='carries-open':
+        p=rl.pending_carries(g,{})
+        print(f"{n} pr={r.get('pr')} commit={str(r.get('commit'))[:10]} carries={len(g.get('carry') or [])} pending={p} issues={g.get('issues')} discharged={rl.discharged(g,{})}")
+        for i in p: print("   ",i,g['carry'][i][:160].replace('\n',' '))
+for n in G:
+    if n.startswith('R12') or 'R12' in n: print("R12 group:",n,G[n].get('resume'))
diff --git a/dev/audit/rca/r11-carries-open/disposed_census.txt b/dev/audit/rca/r11-carries-open/disposed_census.txt
new file mode 100644
index 0000000000..441d2420d2
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/disposed_census.txt
@@ -0,0 +1,104 @@
+R10-START-COUNTER-EDGES 3598 4 0 4
+R10-GH-READ-RESIDUE-P3 3682 5 0 5
+R10-PREPR-DARWIN-SELFTEST-LANE 3639 7 0 1
+R10-NUDGE-RETIRE 3566 4 0 2
+R11-OUTSIDE-HONEST-STARTS-RUNS 3602 14 0 14
+R11-PRE-TOOLCHAIN-PIN 3654 13 0 7
+R11-PRE-MACHINERY-LIMITER 3627 14 0 3
+R11-PRE-ROUND-METRICS 3612 9 0 1
+R11-PRE-TOKEN-LEDGER 3906 7 0 5
+R11-PRE-RULINGS-FILE 3626 2 0 2
+R11-PRE-SHARED-FILES 3708 16 0 8
+R11-PRE-HANDOFF-BOOKKEEPING 3664 21 5 35
+R11-PRE-RELAY-REBUILD 3648 13 0 21
+R11-PRE-ACK-COMPLETION 3635 18 0 1
+R11-PRE-STANDING-SCRIPTS 3651 19 0 5
+R11-PRE-PLAN-RENDER 3622 7 0 2
+R10-COP-LEARNER-DRAW-FLOOR 3593 9 0 7
+R11-PRE-PARALLEL-PIPELINE 3675 21 0 10
+R10-DRAW-MAP-EVIDENCE 3659 21 0 4
+R11-OUTSIDE-CONTRIBUTOR-CYCLE-P3 3619 2 0 3
+R11-HOTFIX-FIGURE-BLOCK-BASE 3614 0 0 0
+R11-HOTFIX-POLICY-DOCS-TIMEOUT 3615 0 0 0
+R11-OUTSIDE-HONEST-STARTS-RUNS-P2 3693 3 0 5
+R11-OUTSIDE-HONEST-STARTS-RUNS-P3 3697 8 0 4
+R11-OUTSIDE-HONEST-METERED-FLOOR 3670 4 0 1
+R11-PRE-FINDER-CONTRACT 3621 4 0 3
+R11-PRE-BRIEFS-CENSUS 3625 1 0 1
+R11-PRE-BRIEFS-TEXT 3618 5 0 5
+R11-PRE-NEW-DIMENSIONS 3646 7 0 2
+R11-PRE-OWNER-CRITERIA 3641 2 0 0
+R11-PRE-NO-READ-BUILDERS 3683 1 0 1
+R11-PRE-RCA-LATCH-CLAUSES 3638 0 0 0
+R11-OWNER-GENERIC-CONTROL-TEXT 3663 0 0 0
+R11-PRE-ROUND-CHECK-GATE 3633 1 1 1
+R11-PRE-PRODUCT-READS 3665 4 0 2
+R11-OWNER-COMMUNITY-STANDARDS 3628 3 0 1
+R11-PRE-SECURITY-PRIVACY 3679 5 0 5
+R11-HOTFIX-CI-PREDICT-TIMEOUT 3624 0 0 0
+R11-OUTSIDE-SLAB-SEED-GUARD 3640 0 0 0
+R11-OUTSIDE-ROOMS-P1 3667 0 0 0
+R11-OUTSIDE-ROOMS-P2 3678 5 0 5
+R11-OUTSIDE-ROOMS-P3 3711 0 0 4
+R11-HOTFIX-MAIN-SELFTEST-RED 3629 0 0 0
+R11-CLOSEOUT-CLEANUP 3942 19 0 4
+R11-OUTSIDE-SELF-SETTING-PUMP 3662 8 0 6
+R11-OUTSIDE-APPLY-PLAN-CEILING 3649 0 0 0
+R11-HOTFIX-TICK-SEAT-WINDOW 3661 0 0 0
+R11-PREPR-STEP-TIMING 3908 2 0 2
+R11-SERVICE-SCHEMA 3677 4 0 4
+R11-PRODUCT-TEXT-PINS 3945 5 0 5
+R11-ADVISOR-MEASURES 3674 3 0 3
+R11-VALVE-REFERENCE 3685 7 0 6
+R11-POLICY-TOKEN-CAP 3673 1 0 1
+R11-START-EVALUATION-LAND 3669 0 0 0
+R11-HOTFIX-MAIN-SELFTEST-DRIFT 3671 0 0 0
+R11-RCA-SELFTEST-TABLE-DRIFT 3684 0 0 0
+R11-ARCH-OBJECTIVE 3703 1 0 1
+R11-CARRY-DRAWMAP 3737 16 0 15
+R11-CARRY-ROOM-LIFT 3803 2 0 2
+R11-SEAM-kernel-step 3728 1 0 1
+R11-SEAM-kernel-layering 3724 0 0 0
+R11-SEAM-dead-state 3931 0 0 0
+R11-SEAM-plant-model 3731 0 0 0
+R11-SEAM-inputs-guards 3734 0 0 0
+R11-SEAM-store 3875 2 0 1
+R11-SEAM-money 3726 0 0 0
+R11-SEAM-solver 3736 0 0 0
+R11-SEAM-actuation-release 3812 2 0 1
+R11-SEAM-cycle-solve 3738 2 0 2
+R11-SEAM-config 3742 0 0 0
+R11-SEAM-entity-service 3841 0 0 0
+R11-SEAM-card 3821 0 0 0
+R11-SEAM-tests 3825 4 0 1
+R11-SEAM-ratchets 3729 0 0 0
+R11-SEAM-ratchet-raise 3735 0 0 0
+R11-SEAM-governance-text 3727 0 0 0
+R11-SEAM-comments-production 3820 1 0 1
+R11-SEAM-comments-tests 3808 1 0 0
+R11-ARCH-cycle-surface 3873 0 0 0
+R11-SEAM-two-zone-slab 3879 0 0 1
+R11-SEAM-wallclock-dst 3914 1 0 0
+R11-OUTSIDE-ROOMS-3B 3838 2 0 2
+R11-OWNER-CARD-EXTERNAL-HEAT 3871 1 0 1
+R11-OWNER-FLOWCAP 3866 0 0 0
+R11-OWNER-FROST-HOLD 3882 6 0 4
+R11-OWNER-MODE-LEGS 3869 5 0 3
+R11-OWNER-STEP-KICK 3883 5 0 3
+R11-OWNER-COOLING-GUARD 3864 0 0 0
+R11-OWNER-EXTHEAT-OVERRIDE 3874 0 0 0
+R11-OUTSIDE-3849 3877 0 0 0
+R11-HOTFIX-REPLAN-ROSTER-REF 3880 0 0 0
+R11-LATE-P1-OPTIONS 3913 0 0 0
+R11-LATE-P2-ZONE-GATE 3925 1 0 0
+R11-LATE-P2-REPLAY-FINITE 3910 0 0 0
+R11-SEAM-store-p2 3932 5 0 2
+R11-OUTSIDE-CI-3885 3896 0 0 0
+R11-D3-PINS-money 3927 0 0 0
+R11-D3-PINS-plant 3928 0 0 0
+R11-OWNER-FEATURES-SPLIT 3940 1 0 1
+R11-NO-READ-BUILDERS-C 3955 1 0 1
+R11-SELFTEST-SCOPE-P3 3953 4 0 5
+R11-WHATIF-PAIR-SCATTER 3951 1 0 1
+R11-RCA-CLASS-I1 3952 1 0 1
+R11-RECARRY-HEAD-RULE 3954 1 0 1
diff --git a/dev/audit/rca/r11-carries-open/dwell.out b/dev/audit/rca/r11-carries-open/dwell.out
new file mode 100644
index 0000000000..dc136b9a4a
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/dwell.out
@@ -0,0 +1,41 @@
+R11-SEAM-comments-tests                  OPEN   pending_at_entry=  1 dwell_h= 183.7 ENTER-AT-START
+R11-PRE-SHARED-FILES                     closed pending_at_entry= 16 dwell_h= 165.5 ENTER-AT-START
+R11-PRE-HANDOFF-BOOKKEEPING              closed pending_at_entry=  1 dwell_h= 165.3 ENTER-AT-START
+R11-PRE-SECURITY-PRIVACY                 closed pending_at_entry=  4 dwell_h= 164.9 ENTER-AT-START
+R11-SEAM-comments-production             closed pending_at_entry=  1 dwell_h= 163.6 ENTER-AT-START
+R11-SEAM-cycle-solve                     OPEN   pending_at_entry=  2 dwell_h= 100.7 ENTER
+R11-OUTSIDE-SELF-SETTING-PUMP            closed pending_at_entry=  3 dwell_h=  98.5 ENTER-AT-START
+R11-SEAM-tests                           closed pending_at_entry=  1 dwell_h=  88.5 ENTER
+R11-OWNER-CARD-EXTERNAL-HEAT             closed pending_at_entry=  1 dwell_h=  67.8 ENTER
+R11-OWNER-COOLING-GUARD                  closed pending_at_entry=  0 dwell_h=  63.9 ENTER
+R11-PRE-TOKEN-LEDGER                     closed pending_at_entry=  7 dwell_h=  59.8 ENTER
+R11-D3-PINS-money                        OPEN   pending_at_entry=  0 dwell_h=  53.5 ENTER
+R11-SEAM-entity-service                  closed pending_at_entry=  0 dwell_h=  51.2 ENTER
+R11-SEAM-learners                        closed pending_at_entry= 16 dwell_h=  49.3 ENTER
+R11-OUTSIDE-ROOMS-3B                     closed pending_at_entry=  2 dwell_h=  47.3 ENTER
+R11-PREPR-STEP-TIMING                    closed pending_at_entry=  2 dwell_h=  40.8 ENTER
+R11-CARRY-DRAWMAP                        closed pending_at_entry= 16 dwell_h=  27.5 ENTER
+R11-SEAM-kernel-step                     closed pending_at_entry=  1 dwell_h=  24.9 ENTER
+R11-SEAM-store                           closed pending_at_entry=  0 dwell_h=  23.2 ENTER
+R11-OWNER-STEP-KICK                      OPEN   pending_at_entry=  5 dwell_h=  16.6 ENTER
+R11-WHATIF-PAIR-SCATTER                  closed pending_at_entry=  1 dwell_h=  14.0 ENTER
+R11-CLOSEOUT-CLEANUP                     OPEN   pending_at_entry= 18 dwell_h=  14.0 ENTER
+R11-SEAM-dead-state                      closed pending_at_entry=  0 dwell_h=  12.9 ENTER
+R11-RCA-CLASS-I1                         OPEN   pending_at_entry=  1 dwell_h=  12.1 ENTER
+R11-OWNER-FLOWCAP                        closed pending_at_entry=  0 dwell_h=   9.3 ENTER
+R11-SEAM-card                            closed pending_at_entry=  0 dwell_h=   8.6 ENTER
+R11-SEAM-wallclock-dst                   closed pending_at_entry=  1 dwell_h=   7.6 ENTER
+R11-SELFTEST-SCOPE-P3                    OPEN   pending_at_entry=  4 dwell_h=   6.8 ENTER
+R11-OWNER-FROST-HOLD                     closed pending_at_entry=  6 dwell_h=   6.2 ENTER
+R11-LATE-P2-ZONE-GATE                    closed pending_at_entry=  1 dwell_h=   4.5 ENTER
+R11-PRODUCT-TEXT-PINS                    OPEN   pending_at_entry=  5 dwell_h=   4.5 ENTER
+R11-NO-READ-BUILDERS-C                   closed pending_at_entry=  1 dwell_h=   3.8 ENTER
+R11-SEAM-inputs-guards                   closed pending_at_entry=  0 dwell_h=   2.4 ENTER
+R11-SEAM-actuation-release               closed pending_at_entry=  2 dwell_h=   2.3 ENTER
+R11-OWNER-MODE-LEGS                      OPEN   pending_at_entry=  5 dwell_h=   2.2 ENTER
+R11-RECARRY-HEAD-RULE                    closed pending_at_entry=  1 dwell_h=   1.4 ENTER
+R11-OWNER-FEATURES-SPLIT                 closed pending_at_entry=  1 dwell_h=   0.8 ENTER
+entered with carries: n=23 closed=16 median_closed_h=24.89611111111111 open=7 open_h=[100.7, 16.6, 14.0, 12.1, 6.8, 4.5, 2.2]
+issue-hold only: n=8 closed=7 median_closed_h=12.877777777777778 open=1 open_h=[53.5]
+marks on groups that left carries-open with carries: {'moved': 46, 'implemented': 40, 'dismissed': 12, 'unmarked': 17}
+total carries pending at tip on carries-open groups: 35
diff --git a/dev/audit/rca/r11-carries-open/dwell.py b/dev/audit/rca/r11-carries-open/dwell.py
new file mode 100644
index 0000000000..b152ca26f4
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/dwell.py
@@ -0,0 +1,29 @@
+"""From timeline.out: dwell in carries-open per group (closed and still open at
+the roster tip), split by whether it entered with pending carries or only an
+issue hold; and the marks the closed ones received, by kind."""
+import re,sys,json,datetime as dt,collections
+sys.path.insert(0,'tools/audit/seat'); import roster_lib as rl
+T=open(sys.argv[1]).read().splitlines(); tip=dt.datetime.fromisoformat(sys.argv[3])
+d=json.load(open(sys.argv[2])); G={g['group']:g for g in d['groups']}
+ent={}; rows=[]
+for l in T:
+    m=re.match(r'(\S+) (\S+) (ENTER|ENTER-AT-START|LEAVE) (\S+)(.*)',l)
+    if not m: continue
+    ts,sha,ev,g,rest=m.groups(); t=dt.datetime.fromisoformat(ts)
+    if ev.startswith('ENTER'):
+        p=int(re.search(r'pending=(\d+)',rest).group(1)); ent[g]=(t,p,ev)
+    elif g in ent:
+        t0,p,e=ent.pop(g); rows.append((g,'closed',p,(t-t0).total_seconds()/3600,e))
+for g,(t0,p,e) in ent.items(): rows.append((g,'OPEN',p,(tip-t0).total_seconds()/3600,e))
+for r in sorted(rows,key=lambda r:-r[3]): print(f"{r[0]:40s} {r[1]:6s} pending_at_entry={r[2]:3d} dwell_h={r[3]:6.1f} {r[4]}")
+merge=[r for r in rows if r[4]=='ENTER']
+for lab,sel in (('entered with carries',lambda r:r[2]>0),('issue-hold only',lambda r:r[2]==0)):
+    s=[r for r in merge if sel(r)]; c=[r[3] for r in s if r[1]=='closed']; o=[r[3] for r in s if r[1]=='OPEN']
+    print(f"{lab}: n={len(s)} closed={len(c)} median_closed_h={sorted(c)[len(c)//2] if c else '-'} open={len(o)} open_h={[round(x,1) for x in o]}")
+kinds=collections.Counter()
+for r in rows:
+    if r[1]=='closed' and r[2]>0:
+        for c in G[r[0]].get('carry') or []:
+            k=rl.carry_mark(c); kinds[k[0] if k else 'unmarked']+=1
+print("marks on groups that left carries-open with carries:",dict(kinds))
+print("total carries pending at tip on carries-open groups:",sum(len(rl.pending_carries(g,{})) for g in G.values() if (g.get('resume')or{}).get('stage')=='carries-open'))
diff --git a/dev/audit/rca/r11-carries-open/make_overlay.py b/dev/audit/rca/r11-carries-open/make_overlay.py
new file mode 100644
index 0000000000..97c3be7254
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/make_overlay.py
@@ -0,0 +1,33 @@
+#!/usr/bin/env python3
+"""Build overlay/postmerge.py: main's postmerge.py plus one step that owes each
+pending carry the merged body did not dispose, instead of printing
+"nothing owed", and DISPOSED's pattern held in a variable, so the copy is not a
+second written grammar for tools/policy/agreement.mjs to find. Usage: make_overlay.py <main postmerge.py> <out dir>."""
+import sys
+from pathlib import Path
+
+src = Path(sys.argv[1]).read_text()
+anchor = ("            queued = marks + ([f\"set-stage {group} done --at-sha {sha}\"] if code != 0 else [])\n")
+assert src.count(anchor) == 1, "anchor moved"
+add = anchor + (
+    "            # OVERLAY (RCA r11-carries-open): a pending carry the body leaves\n"
+    "            # undisposed is owed by name, with the op that discharges it.\n"
+    "            g_ = roster_lib.groups_of(roster_now or {}).get(group)\n"
+    "            if g_ is not None:\n"
+    "                keys_ = [shlex.split(m)[3] for m in marks]\n"
+    "                for i_ in roster_lib.pending_carries(g_, {}):\n"
+    "                    if not any(k_ in g_['carry'][i_] for k_ in keys_):\n"
+    "                        owed.append(('carry', f\"{group} carry[{i_}] has no disposition line: \"\n"
+    "                                     f\"mark-carry {group} {i_} implemented {sha[:12]} | moved <GROUP> | dismissed <why>\"))\n")
+pat = 'DISPOSED = re.compile(r"'
+end = '", re.M)'
+assert src.count(pat) == 1, "DISPOSED moved"
+a = src.index(pat)
+b = src.index(end, a)
+lit = src[a + len("DISPOSED = re.compile("):b + 1]
+src_ov = (src[:a] + "DISPOSED_SRC = " + lit + "\nDISPOSED = re.compile(DISPOSED_SRC, re.M)"
+          + src[b + len(end):])
+out = Path(sys.argv[2])
+out.mkdir(parents=True, exist_ok=True)
+(out / "postmerge.py").write_text(src_ov.replace(anchor, add))
+print("overlay written", out / "postmerge.py")
diff --git a/dev/audit/rca/r11-carries-open/overlay/postmerge.py b/dev/audit/rca/r11-carries-open/overlay/postmerge.py
new file mode 100644
index 0000000000..a014f01864
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/overlay/postmerge.py
@@ -0,0 +1,480 @@
+#!/usr/bin/env python3
+"""After a merge: the bookkeeping no contract hands an agent (`standing-merge.md`).
+
+    python3 tools/audit/seat/postmerge.py [--repo O/R] [--state-dir D] [--dry-run] [--retry] <PR>
+    python3 tools/audit/seat/postmerge.py --self-test [--no-mutants]
+
+Both merge paths (`merge_pr.sh`, and `merge_train.py`'s landing) call it once
+the merge is confirmed. It runs, in order, and a failure in any is printed as
+`OWED <step>: <why>` and never undoes the merge or stops the next step:
+
+  record   `record_beat.py`: one record-issue line from the fixed template, posted by
+           `tools/pr/gh_comment.py` with a byte-identical read-back.
+  stage    `roster_sync.py --apply` derives the group's `done` stage from the
+           merged pull request, the group resolved from the roster
+           (`record_beat.resolve_group`), never guessed. A refused or raced
+           sync queues `set-stage <GROUP> done --at-sha <merge sha>` on the
+           beat's roster drain (below) and prints `stage QUEUED <line>`: the
+           direct push is kept first, and the drain, which retries nothing it
+           refused but records each refusal in its events, is the one writer
+           of the retry (a second push loop here lost every race against a
+           backlogged drain). With no group, or a queue it cannot write, it
+           prints `set-stage owed <GROUP>|no-group <merge sha>` and is owed.
+  marks    each merged-body line `Carry N: built here (<KEY>, ...)` or `Carry
+           N: dismissed (<KEY>, <reason>)` is one `mark-carry <GROUP> --match
+           <KEY> implemented <merge sha>|dismissed <reason>` op on the drain,
+           keyed on KEY because the body counts carries from 1 and the roster
+           from 0. KEY must be contained in exactly one carry of the group; a
+           line naming no key, or one hitting zero or two carries, prints
+           `OWED mark: ...` and queues nothing. A carry already marked is
+           skipped. Marks queue before the stage op, so `done` reads them.
+
+THE QUEUE is `<state dir>/roster-drain.queue`, the file beat_jobs.py's
+roster-drain row runs. Every line postmerge appends ends `# postmerge <merge
+sha>` (roster_queue's grammar drops a `#` word and what follows); a line
+already in the queue, marked or not, is not appended again, so a rerun for one
+merge queues nothing. The new lines go in one `O_APPEND` write, each
+newline-terminated: the drain runs only terminated lines.
+  main     `merge_train.py classify <merge sha> --main`: main's own suite
+           state, the one rule the train and the sweep read (no third). RED or
+           unreadable is owed; WAIT (the push's checks still running) is not.
+
+The state docs are the plan-beat's alone (beat_jobs.py `plan-beat`): a second
+writer here raced it and its rejected push printed `OWED docs: rc 2: hi`.
+
+An owed step is opened in the ledger as the event `postmerge-owed`
+(`ledger.py open postmerge-owed <pr> <merge-sha40> <why>`); `--retry` after a
+fully clean run closes it (`ledger.py close postmerge-owed ... <how>`), the
+only closer that kind has. Exit 0 when nothing is owed, else 1, after the
+lines. `--dry-run` prints the exact comment and every command and runs none.
+"""
+from __future__ import annotations
+
+import argparse
+import os
+import re
+import shlex
+import sys
+from pathlib import Path
+
+SEAT = Path(__file__).resolve().parent
+sys.path.insert(0, str(SEAT))
+import record_beat as rb  # noqa: E402
+import roster_lib  # noqa: E402  the carry-mark grammar
+
+QUEUE = "roster-drain.queue"
+#: A body's carry disposition line: bullet optional, the key the first comma-separated
+#: field inside the parentheses. "Carry N: not built here" does not match.
+DISPOSED_SRC = r"^[ \t]*(?:[-*][ \t]+)?Carry (\d+): (built here|dismissed)\b(?: \(([^)\n]*)\))?"
+DISPOSED = re.compile(DISPOSED_SRC, re.M)
+
+ROOT = rb.ROOT
+PY = [sys.executable, "-I"]
+
+
+def steps(pr: int, repo: str, state_dir: Path, sha: str, group: str) -> "list[tuple[str, list, bool]]":
+    """(name, argv, mutating): the commands after the comment, in order."""
+    seat = str(SEAT)
+    return [
+        ("stage", [*PY, f"{seat}/roster_sync.py", "--repo", repo, "--apply"], True),
+        ("main", [*PY, f"{seat}/merge_train.py", "classify", sha, "--repo", repo, "--main"], False),
+    ]
+
+
+def refusal_detail(o: str) -> str:
+    """The step's last line, led by the lint ERROR lines a refusal printed: the
+    TOTAL line alone never named what the gate refused (P435)."""
+    lines = [ln.strip() for ln in o.strip().splitlines()]
+    if not lines:
+        return "no output"
+    errs = [ln for ln in lines if ln.startswith("ERROR")][:3]
+    return " | ".join(errs + [lines[-1]])[:300]
+
+
+def derive_marks(body: str, roster: "dict | None", group: str, sha: str) -> "tuple[list[str], list[str]]":
+    """(mark-carry op lines, owed reasons) for the body's DISPOSED lines,
+    each keyed on its quoted text and checked to hit exactly one carry."""
+    lines = list(DISPOSED.finditer(body or ""))
+    g = next((x for x in (roster or {}).get("groups", []) if x.get("group") == group), None)
+    if lines and g is None:
+        return [], [f"{len(lines)} carry disposition line(s) and no roster group {group}"]
+    ops, owed = [], []
+    for m in lines:
+        n, kind, inner = m.groups()
+        key, _, why = (inner or "").partition(",")
+        key, why = key.strip(), why.strip()
+        hits = [c for c in g.get("carry", []) if key and key in c]
+        if not key or len(hits) != 1:
+            owed.append(f"Carry {n}: {kind} key {key!r} hits {len(hits)} carries of {group}, not one")
+            continue
+        if roster_lib.carry_mark(hits[0]):
+            continue  # marked already: a second mark is refused, so none is queued
+        if kind == "dismissed" and (not why or "]" in why):
+            owed.append(f"Carry {n}: dismissed names no reason a mark can hold: {why!r}")
+            continue
+        mark = f"implemented {sha}" if kind == "built here" else f"dismissed {shlex.quote(why)}"
+        ops.append(f"mark-carry {group} --match {shlex.quote(key)} {mark}")
+    return ops, owed
+
+
+def enqueue(state_dir: Path, ops: "list[str]", sha: str) -> "list[str]":
+    """Append each op not already queued for this merge; return the appended lines."""
+    path = state_dir / QUEUE
+    have = set()
+    for raw in (path.read_text().splitlines() if path.exists() else ()):
+        text = raw.strip()
+        for pre in ("#done ", "#refused ", "#held "):
+            text = text[len(pre):] if text.startswith(pre) else text
+        have.add(text)
+    new = [line for line in (f"{op}  # postmerge {sha}" for op in ops) if line not in have]
+    if new:
+        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
+        try:
+            os.write(fd, "".join(line + "\n" for line in new).encode())
+        finally:
+            os.close(fd)
+    return new
+
+
+def postmerge(pr: int, repo: str, state_dir: Path, dry: bool, retry: bool = False,
+              run=rb.sh, out=print, roster=None) -> int:
+    owed: "list[tuple[str, str]]" = []
+    try:
+        f = rb.facts(pr, repo, run)
+    except rb.Owed as e:
+        out(f"OWED record: {e}")
+        return 1  # no full sha: nothing below can name its subject
+    sha = f["sha"]
+    roster_now = roster if roster is not None else rb.load_roster(run)
+    group = rb.resolve_group(roster_now, f["branch"], pr)
+    try:
+        rb.record(pr, repo, state_dir, f, group, dry, run, out)
+    except rb.Owed as e:
+        owed.append(("record", str(e)))
+    marks, unkeyed = derive_marks(f.get("body", ""), roster_now, group, sha) if group != rb.NO_GROUP else ([], [])
+    owed += [("mark", why) for why in unkeyed]
+    for name, argv, mutating in steps(pr, repo, state_dir, sha, group):
+        if dry:
+            out(f"DRY-RUN {name}: " + " ".join(argv))
+            continue
+        code, o = run(argv)
+        last = refusal_detail(o)
+        if name == "main":
+            out(f"main {last}")
+            if code == 3:  # WAIT: the push's own checks are still running
+                continue
+        if name == "stage":
+            queued = marks + ([f"set-stage {group} done --at-sha {sha}"] if code != 0 else [])
+            # OVERLAY (RCA r11-carries-open): a pending carry the body leaves
+            # undisposed is owed by name, with the op that discharges it.
+            g_ = roster_lib.groups_of(roster_now or {}).get(group)
+            if g_ is not None:
+                keys_ = [shlex.split(m)[3] for m in marks]
+                for i_ in roster_lib.pending_carries(g_, {}):
+                    if not any(k_ in g_['carry'][i_] for k_ in keys_):
+                        owed.append(('carry', f"{group} carry[{i_}] has no disposition line: "
+                                     f"mark-carry {group} {i_} implemented {sha[:12]} | moved <GROUP> | dismissed <why>"))
+            if not queued:
+                continue  # a clean sync and no mark: nothing to queue, nothing owed
+            try:
+                if group == rb.NO_GROUP:
+                    raise OSError("no group to queue")
+                new = enqueue(state_dir, queued, sha)
+            except OSError as e:
+                if code == 0:
+                    owed.append(("mark", f"queue: {e}"))
+                    continue
+                owed.append((name, f"rc {code}: {last}"))
+                out(f"set-stage owed {group} {sha}" if group != rb.NO_GROUP else f"set-stage owed no-group {sha}")
+                continue
+            if code != 0:
+                out(f"stage refused rc {code}: {last}")
+            for line in new:
+                out(f"{'stage' if line.startswith('set-stage ') else 'mark'} QUEUED {line}")
+            continue
+        if code != 0:
+            owed.append((name, f"rc {code}: {last}"))
+    if dry:
+        for op in marks:
+            out(f"DRY-RUN queue: {op}  # postmerge {sha}")
+    for name, why in owed:
+        out(f"OWED {name}: {why}")
+    ledger = [*PY, f"{SEAT}/ledger.py"]
+    if owed and not dry:
+        run([*ledger, "open", "postmerge-owed", str(pr), sha, "; ".join(f"{n}: {w}" for n, w in owed)[:300]])
+    elif not owed and retry and not dry:
+        run([*ledger, "close", "postmerge-owed", str(pr), sha, "a clean postmerge rerun"])
+    if not owed:
+        out(f"postmerge #{pr} {sha}: nothing owed")
+    return 1 if owed else 0
+
+
+def main(argv=None) -> int:
+    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
+    ap.add_argument("pr", nargs="?", type=int)
+    ap.add_argument("--repo", default=rb.DEFAULT_REPO)
+    ap.add_argument("--state-dir", default=os.environ.get("HPO_STATE_DIR")
+                    or str(Path.home() / ".local/state/hpo"))
+    ap.add_argument("--dry-run", action="store_true")
+    ap.add_argument("--retry", action="store_true", help="a rerun of an owed merge: a clean run closes the event")
+    ap.add_argument("--self-test", action="store_true")
+    ap.add_argument("--no-mutants", action="store_true", help="the self-test without its mutant pass")
+    a = ap.parse_args(argv)
+    if a.self_test:
+        return self_test(mutants=not a.no_mutants)
+    if a.pr is None:
+        ap.error("give the merged <PR>")
+    return postmerge(a.pr, a.repo, Path(a.state_dir), a.dry_run, a.retry)
+
+
+#: (site, replacement, the case it must turn red), each run on a temp copy.
+MUTANTS = {
+    "null": ("", "", ""),  # no edit: the copy must pass whole, or a crash would read as every kill
+    "no_newline": ('os.write(fd, "".join(line + "\\n" for line in new).encode())',
+                   'os.write(fd, "".join(line for line in new).encode())',
+                   "(i) a refused or raced stage queues exactly one terminated line for the merge, owing nothing"),
+    "no_idempotence_key": ('    new = [line for line in (f"{op}  # postmerge {sha}" for op in ops) if line not in have]',
+                           '    new = [line for line in (f"{op}  # postmerge {sha}" for op in ops)]',
+                           "(ii) a second postmerge run for that merge queues nothing, the first line marked or not"),
+    "queue_world_readable": ("os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)",
+                             "os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)",
+                             "the queue enqueue creates is owner-only under umask 022"),
+    "marks_by_index": ('        hits = [c for c in g.get("carry", []) if key and key in c]',
+                       '        hits = [c for c in g.get("carry", [])[int(n):int(n) + 1]]\n        key = hits[0][:20] if hits else key',
+                       "(i) #3470's body yields exactly the two marks batch 236 queued by hand, keyed on text"),
+    "two_hits_taken": ('        if not key or len(hits) != 1:', '        if not key or not hits:',
+                       "a key hitting two carries, none, or no key is OWED and queues nothing; a marked carry is skipped"),
+    "empty_queue_owed": ("            if not queued:\n                continue", "            if False:\n                continue",
+                         "a clean sync with no roster group owes nothing, queues nothing and opens no ledger event"),
+    "stage_not_queued": ('            queued = marks + ([f"set-stage {group} done --at-sha {sha}"] if code != 0 else [])',
+                         '            queued = marks',
+                         "(i) a refused or raced stage queues exactly one terminated line for the merge, owing nothing"),
+}
+
+
+def self_test(mutants: bool = True) -> int:
+    import json
+    import subprocess
+    import tempfile
+    fails, n = [], [0]
+
+    def check(name, ok, got=""):
+        n[0] += 1
+        if not ok:
+            fails.append(f"{name} (got: {got})")
+            print("FAIL", fails[-1], flush=True)
+
+    full = "c" * 40
+    roster = {"groups": [{"group": "R10-X", "resume": {"branch": "fix/r10-x"}}]}
+    det = refusal_detail("x\n  ERROR   [G-1] cite: a.py:9 moved\nTOTAL: 1 error(s)\n")
+    check("refusal_detail leads with the lint ERROR line", "G-1" in det and det.endswith("TOTAL: 1 error(s)"), det)
+    check("refusal_detail of plain output is its last line (null control)",
+          refusal_detail("a\nb\n") == "b" and refusal_detail("") == "no output")
+
+    def fake(rc=None, said=None):
+        rc, said = rc or {}, said or {}
+        log = []
+
+        def run(argv, stdin=None, cwd=None):
+            log.append(list(argv))
+            j = " ".join(map(str, argv))
+            if argv[:3] == ["gh", "pr", "view"]:
+                return 0, json.dumps({"state": "MERGED", "mergeCommit": {"oid": full},
+                                      "headRefName": "fix/r10-x",
+                                      "closingIssuesReferences": [{"number": 5}]})
+            if "rev-parse" in j:
+                return 0, full + "\n"
+            for key in ("gh_comment.py", "roster_sync.py", "classify", "ledger.py"):
+                if key in j:
+                    return rc.get(key, 0), said.get(key, f"{key} said" + (" REFUSED" if rc.get(key) else ""))
+            return 0, ""
+        return run, log
+
+    def go(rc=None, dry=False, retry=False, said=None, state=None, body="", ros=None):
+        run, log = fake(rc, said)
+        lines = []
+        real = rb.facts
+        rb.facts = lambda *a, **k: {**real(*a, **k), "body": body}  # the fake's gh answer carries no body
+        try:
+            with tempfile.TemporaryDirectory() as td:
+                code = postmerge(7, rb.DEFAULT_REPO, Path(state or td), dry, retry, run, lines.append,
+                                 roster if ros is None else ros)
+        finally:
+            rb.facts = real
+        return code, lines, [" ".join(map(str, a)) for a in log]
+
+    code, lines, log = go()
+    check("a clean run owes nothing, exits 0 and says so", code == 0 and lines[-1].endswith("nothing owed"), lines)
+    check("a clean run runs the comment, the sync and the main read, once each",
+          [sum(k in c for c in log) for k in ("gh_comment.py post", "roster_sync.py",
+                                              "merge_train.py classify")] == [1, 1, 1], log)
+    check("postmerge runs no state_docs.py (the plan-beat owns the state docs)",
+          not any("state_docs.py" in c for c in log), log)
+    code, lines, log = go(dry=True)
+    check("the dry run prints the exact comment and every command, runs none, exits 0",
+          code == 0 and lines[0] == f"DRY-RUN comment: Merged #7 {full} (R10-X). Closed issues: #5. Leaves #{rb.RECORD_ISSUE} open."
+          and [l.split(":")[0] for l in lines[1:4]] == ["DRY-RUN command", "DRY-RUN stage", "DRY-RUN main"]
+          and not any(k in c for c in log for k in ("gh_comment", "roster_sync", "classify", "ledger")),
+          lines)
+    for key, step in (("gh_comment.py", "record"), ("classify", "main")):
+        code, lines, log = go({key: 1})
+        owed = [l for l in lines if l.startswith("OWED ")]
+        check(f"a refused {step} step prints OWED {step}, exits non-zero, after the other steps ran",
+              code == 1 and len(owed) == 1 and owed[0].startswith(f"OWED {step}:")
+              and sum("roster_sync.py" in c or "gh_comment" in c for c in log) >= 2, lines)
+        check(f"... and opens postmerge-owed for the pull request and the full merge sha ({step})",
+              any(f"ledger.py open postmerge-owed 7 {full} " in c for c in log), log)
+    import roster_queue as rq
+    stage_line = f"set-stage R10-X done --at-sha {full}  # postmerge {full}"
+    with tempfile.TemporaryDirectory() as st:
+        q = Path(st) / QUEUE
+        code, lines, _ = go({"roster_sync.py": 1}, state=st)
+        first = q.read_text() if q.exists() else ""
+        check("(i) a refused or raced stage queues exactly one terminated line for the merge, owing nothing",
+              code == 0 and first == stage_line + "\n" and f"stage QUEUED {stage_line}" in lines
+              and not any(l.startswith("OWED") for l in lines), (first, lines))
+        check("... and that line parses as the set-stage op it names, replay-safe",
+              rq.parse_line(first) == ("set-stage", "R10-X", "done", ["--at-sha", full])
+              and rq.replay_unsafe("set-stage", ["--at-sha", full]) is None, rq.parse_line(first))
+        q.write_text(f"#done {first}" + "set-stage R10-Y done\n")
+        code, lines, _ = go({"roster_sync.py": 1}, state=st)
+        check("(ii) a second postmerge run for that merge queues nothing, the first line marked or not",
+              q.read_text() == f"#done {stage_line}\nset-stage R10-Y done\n"
+              and not any("QUEUED" in l for l in lines), lines)
+    with tempfile.TemporaryDirectory() as st:
+        code, lines, _ = go(state=st)
+        check("(iii) null control: a sync that landed queues nothing and creates no queue",
+              code == 0 and not (Path(st) / QUEUE).exists() and not any("QUEUED" in l for l in lines), lines)
+    with tempfile.TemporaryDirectory() as st:
+        (Path(st) / QUEUE).mkdir()  # a queue that cannot be written
+        code, lines, log = go({"roster_sync.py": 1}, state=st)
+        check("a refused stage whose queue cannot be written is owed: set-stage owed <GROUP> <merge sha>",
+              code == 1 and f"set-stage owed R10-X {full}" in lines
+              and any(l.startswith("OWED stage: rc 1:") for l in lines)
+              and any(f"ledger.py open postmerge-owed 7 {full} " in c for c in log), lines)
+    with tempfile.TemporaryDirectory() as st:
+        code, lines, _ = go({"roster_sync.py": 1}, state=st, ros={"groups": []})
+        check("a refused stage with no roster group queues nothing and is owed as no-group",
+              code == 1 and f"set-stage owed no-group {full}" in lines and not (Path(st) / QUEUE).exists(), lines)
+    with tempfile.TemporaryDirectory() as st:
+        code, lines, log = go(state=st, ros={"groups": []}, body="- x. Carry 1: built here")
+        check("a clean sync with no roster group owes nothing, queues nothing and opens no ledger event",
+              code == 0 and lines[-1].endswith("nothing owed") and not any(l.startswith("OWED") for l in lines)
+              and not (Path(st) / QUEUE).exists() and not any("ledger.py open" in c for c in log), lines)
+    gate = ("roster_edit: LINT GATE REFUSED the push\n  ERROR   [G-1] cite: a.py:9 moved\n\n"
+            "TOTAL: 1 error(s) across 1 file(s)\nthe commit is local at 0123 in /w; nothing pushed\n")
+    code, lines, _ = go({"roster_sync.py": 3}, said={"roster_sync.py": gate})
+    check("a stage refused by the lint gate prints its ERROR line, not only the last line (P435)",
+          any(l.startswith("stage refused rc 3: ") and "[G-1] cite: a.py:9" in l for l in lines), lines)
+    # (v) replay of #3447 (merge ceb3070ccb, group R10-OUTSIDE-DIAG-REDACT-LOCATION), whose stage was routed by hand
+    merged = "ceb3070ccb49fe6dfc9d403458e8a3cc03c5595e"
+    with tempfile.TemporaryDirectory() as st:
+        old_umask = os.umask(0o022)
+        try:
+            enqueue(Path(st), [f"set-stage R10-OUTSIDE-DIAG-REDACT-LOCATION done --at-sha {merged}"], merged)
+        finally:
+            os.umask(old_umask)
+        got = (Path(st) / QUEUE).read_text()
+        mode = (Path(st) / QUEUE).stat().st_mode & 0o777
+    check("the queue enqueue creates is owner-only under umask 022", mode == 0o600, oct(mode))
+    parsed = rq.parse_line(got)
+    check("(v) #3447's derived stage op passes roster_queue.parse_line and replay_unsafe",
+          parsed == ("set-stage", "R10-OUTSIDE-DIAG-REDACT-LOCATION", "done", ["--at-sha", merged])
+          and rq.replay_unsafe(parsed[0], parsed[3]) is None, got)
+    # marks: the #3470 replay (merge be86e36a56, R10-TRAIN-RESIDUE-P2; triage batch 236 queued its two marks by hand)
+    m3470 = "be86e36a560fde88cc758cefcee322b9087a5deb"
+    owed_key = "Carry 3: left for a later part; it stays on the roster."
+    body3470 = ("Builds carries 17 and 18.\n\n" + "".join(f"- Carry {i}: left for a later part; it stays on the roster.\n"
+                                                       for i in range(1, 17))
+                + "- Carry 17: built here (TRAIN-POLICY-REASON-STALE-CONTEXT, `rollup_states`).\n"
+                "- Carry 18: built here (TRAIN-UNDRAFT-EVERY-ROUTE, `record_drafts` and the `land` draft arm).\n")
+    carries = [f"C{i} owed text" for i in range(16)] + [
+        "TRAIN-POLICY-REASON-STALE-CONTEXT (triage: x#P608), in merge_train.py policy_refusal",
+        "TRAIN-UNDRAFT-EVERY-ROUTE (triage: x#P609), in merge_train.py undraft()"] + [f"C{i} tail" for i in range(18, 23)]
+    r3470 = {"groups": [{"group": "R10-TRAIN-RESIDUE-P2", "carry": carries}]}
+    ops, why = derive_marks(body3470, r3470, "R10-TRAIN-RESIDUE-P2", m3470)
+    want = [f"mark-carry R10-TRAIN-RESIDUE-P2 --match TRAIN-POLICY-REASON-STALE-CONTEXT implemented {m3470}",
+            f"mark-carry R10-TRAIN-RESIDUE-P2 --match TRAIN-UNDRAFT-EVERY-ROUTE implemented {m3470}"]
+    check("(i) #3470's body yields exactly the two marks batch 236 queued by hand, keyed on text", ops == want and not why,
+          (ops, why))
+    check("... each passes roster_queue.parse_line and replay_unsafe as a --match op",
+          all(rq.parse_line(o)[:2] == ("mark-carry", "R10-TRAIN-RESIDUE-P2")
+              and rq.replay_unsafe("mark-carry", rq.parse_line(o)[3]) is None for o in ops), ops)
+    check("(iii) null control: a body with no built or dismissed line yields no op and owes nothing",
+          derive_marks("Carry 1: left for a later part.\n- Carry 2: not built here. Carry: R10-X\n" + owed_key,
+                        r3470, "R10-TRAIN-RESIDUE-P2", m3470) == ([], []))
+    two = {"groups": [{"group": "G", "carry": ["KEY-A one", "KEY-A two", "KEY-B [implemented: abc1234]", "plain"]}]}
+    ops, why = derive_marks("- Carry 1: built here (KEY-A, x)\n- Carry 2: built here.\n- Carry 3: built here (NONE)\n"
+                            "- Carry 4: built here (KEY-B)\n- Carry 5: dismissed (plain, superseded by #12)\n"
+                            "- Carry 6: dismissed (plain)\n", two, "G", m3470)
+    check("a key hitting two carries, none, or no key is OWED and queues nothing; a marked carry is skipped",
+          ops == ["mark-carry G --match plain dismissed 'superseded by #12'"]
+          and [w.split(":")[0] for w in why] == ["Carry 1", "Carry 2", "Carry 3", "Carry 6"], (ops, why))
+    check("a dismissed op's reason survives roster_queue's grammar whole, its '#' inside quotes",
+          rq.parse_line(ops[0] + f"  # postmerge {m3470}") == ("mark-carry", "G", "", ["--match", "plain", "dismissed",
+                                                                                       "superseded by #12"]),
+          rq.parse_line(ops[0]))
+    with tempfile.TemporaryDirectory() as st:
+        code, lines, _ = go({"roster_sync.py": 1}, state=st, body=body3470,
+                            ros={"groups": [{**r3470["groups"][0], "group": "R10-X", "resume": {"branch": "fix/r10-x"}}]})
+        got = (Path(st) / QUEUE).read_text().splitlines()
+        check("the marks queue before the stage op, all in one append, each ending the merge's tag",
+              [g.split()[0] for g in got] == ["mark-carry", "mark-carry", "set-stage"]
+              and all(g.endswith(f"  # postmerge {full}") for g in got)
+              and sum(l.startswith("mark QUEUED ") for l in lines) == 2, (got, lines))
+    code, lines, _ = go(body="- Carry 1: built here (NOPE)\n")
+    check("an unkeyed body line is owed as `OWED mark:` and the run exits non-zero",
+          code == 1 and any(l.startswith("OWED mark: Carry 1:") for l in lines), lines)
+    code, lines, log = go({"classify": 3})
+    check("main WAIT (checks still running) is printed, not owed", code == 0 and
+          any(l.startswith("main ") for l in lines) and not any(l.startswith("OWED") for l in lines), lines)
+    code, lines, log = go(retry=True)
+    check("--retry after a clean run closes the event, the only closer",
+          any(f"ledger.py close postmerge-owed 7 {full} " in c for c in log), log)
+    code, lines, log = go()
+    check("without --retry a clean run closes nothing (null control)",
+          not any("ledger.py" in c for c in log), log)
+    # CARRY 3: a beat this tool runs is never also handed to an agent by the
+    # contract owning the post-merge bookkeeping, or it runs twice. The beats are
+    # read from `steps()` itself, so a step added there is checked here unedited.
+    beats = {f"{rb.__name__}.py", "gh_comment.py"} | {
+        Path(argv[2]).name + ("" if argv[3].startswith("-") else " " + argv[3])
+        for _, argv, _ in steps(1, "o/r", Path("."), full, "R10-X")}
+    check("the beats are read from steps(): a subcommand is kept, an option is not",
+          {"roster_sync.py", "merge_train.py classify"} <= beats, sorted(beats))
+
+    def handed(text: str) -> "list[str]":
+        return sorted(b for b in beats if b in text)
+    orch = (ROOT / "dev/governance/roles/orchestrator.md").read_text()
+    sec = orch.split("\n## 11.")[1].split("\n## ")[0] if "\n## 11." in orch else ""
+    owner = sec + (ROOT / "dev/governance/roles/standing-merge.md").read_text()
+    check("orchestrator.md section 11 still holds the after-each-merge duty this pin reads",
+          "After each merge" in sec, sec[:80])
+    check("orchestrator.md section 11 and standing-merge.md hand an agent no beat this tool runs (CARRY 3)",
+          handed(owner) == [], handed(owner))
+    check("a contract handing an agent `roster_sync.py --apply` is caught (null control)",
+          handed(owner + "\n- After each merge: run `roster_sync.py --apply`.") == ["roster_sync.py"])
+    if mutants:
+        src = Path(__file__).read_text()
+        code_part, sep, table = src.partition("\n#: (site, replacement")  # sites are counted in the code, not this table
+        for name, (old, new, case) in MUTANTS.items():
+            n[0] += 1
+            if old and code_part.count(old) != 1:
+                check(f"mutant {name}: its site appears once", False, code_part.count(old))
+                continue
+            with tempfile.TemporaryDirectory() as td:
+                mp = Path(td) / "postmerge.py"
+                mp.write_text(code_part.replace(old, new) + sep + table)
+                r = subprocess.run([sys.executable, str(mp), "--self-test", "--no-mutants"],  # not -I: PYTHONPATH finds the seat modules
+                                   capture_output=True, text=True, cwd=str(ROOT),
+                                   env={**os.environ, "PYTHONPATH": str(SEAT)})
+            killed = f"FAIL {case}" in r.stdout if case else ("0 failed" in r.stdout and "FAIL" not in r.stdout)
+            print(f"  {'ok  ' if killed else 'FAIL'} mutant {name} " + (f"killed by: {case}" if case else "passes whole"), flush=True)
+            if not killed:
+                fails.append(f"mutant {name}")
+    print(f"postmerge self-test: {n[0]} checks, {len(fails)} failed")
+    return 1 if fails else 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/rca/r11-carries-open/proto_tip.out b/dev/audit/rca/r11-carries-open/proto_tip.out
new file mode 100644
index 0000000000..968d87a9da
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/proto_tip.out
@@ -0,0 +1,47 @@
+OWED R11-CLOSEOUT-CLEANUP carry[0]: 0 live owner(s) [] for cited ['tools/audit/seat/merge_train.py']
+OWED R11-CLOSEOUT-CLEANUP carry[1]: 0 live owner(s) [] for cited ['tools/audit/seat/merge_train.py']
+OWED R11-CLOSEOUT-CLEANUP carry[2]: 0 live owner(s) [] for cited ['tools/audit/seat/prune_refs.py']
+OWED R11-CLOSEOUT-CLEANUP carry[3]: 0 live owner(s) [] for cited ['dev/programme/triage/r10-round-end.md', 'tools/audit/seat/closeout.py']
+OWED R11-CLOSEOUT-CLEANUP carry[4]: 0 live owner(s) [] for cited ['dev/programme/rosters/wave-r10-groups.json', 'dev/programme/triage/s6-batch212.md', 'dev/programme/triage/s6-batch215.md']
+OWED R11-CLOSEOUT-CLEANUP carry[5]: 0 live owner(s) [] for cited ['body_push.sh', 'dev/audit/rca/R10-RCA-OPEN-PREPR-SLOW.md', 'dev/audit/rca/open_prepr_receipts.py']
+OWED R11-CLOSEOUT-CLEANUP carry[6]: 0 live owner(s) [] for cited ['dev/programme/rosters/wave-r10-groups.json', 'dev/programme/triage/s6-batch218.md', 'tests/mutation_table.py']
+OWED R11-CLOSEOUT-CLEANUP carry[7]: 0 live owner(s) [] for cited ['dev/audit/rca/R10-RCA-SAV-ESTIMATE.md', 'dev/programme/HANDOVER.md', 'tools/audit/seat/merge_train.py']
+OWED R11-CLOSEOUT-CLEANUP carry[8]: 0 live owner(s) [] for cited ['brief_lint.mjs', 'dev/audit/rca/R11-RCA-ENOBUFS.md']
+OWED R11-CLOSEOUT-CLEANUP carry[9]: 0 live owner(s) [] for cited ['dev/programme/rosters/wave-r11-groups.json']
+FORWARD R11-CLOSEOUT-CLEANUP carry[10]: mark-carry R11-CLOSEOUT-CLEANUP 10 moved R11-SEAM-inputs-freshness
+OWED R11-CLOSEOUT-CLEANUP carry[11]: 0 live owner(s) [] for cited ['bus.sh', 'dev/governance/roles/fixer.md', 'fixer.md']
+OWED R11-CLOSEOUT-CLEANUP carry[12]: 0 live owner(s) [] for cited ['block_classes.mjs', 'bus.sh', 'dev/audit/rounds/round11/D13/s2/block_classes.mjs']
+OWED R11-CLOSEOUT-CLEANUP carry[13]: 0 live owner(s) [] for cited []
+OWED R11-CLOSEOUT-CLEANUP carry[14]: 0 live owner(s) [] for cited []
+OWED R11-CLOSEOUT-CLEANUP carry[16]: 0 live owner(s) [] for cited ['merge_train.py']
+OWED R11-CLOSEOUT-CLEANUP carry[17]: 0 live owner(s) [] for cited ['merge_pr.sh', 'train.sh']
+OWED R11-CLOSEOUT-CLEANUP carry[18]: 0 live owner(s) [] for cited ['dev/programme/HANDOVER.md']
+TOTAL R11-CLOSEOUT-CLEANUP pending=18 mark=0 forward=1 owed=17
+rc=1 R11-CLOSEOUT-CLEANUP
+FORWARD R11-PRODUCT-TEXT-PINS carry[0]: mark-carry R11-PRODUCT-TEXT-PINS 0 moved R11-SEAM-actuation-writes
+OWED R11-PRODUCT-TEXT-PINS carry[1]: 0 live owner(s) [] for cited ['custom_components/heatpump_optimizer/presets.py']
+FORWARD R11-PRODUCT-TEXT-PINS carry[2]: mark-carry R11-PRODUCT-TEXT-PINS 2 moved R11-OWNER-COOLING-AUTORETURN
+OWED R11-PRODUCT-TEXT-PINS carry[3]: 0 live owner(s) [] for cited []
+FORWARD R11-PRODUCT-TEXT-PINS carry[4]: mark-carry R11-PRODUCT-TEXT-PINS 4 moved R11-SEAM-inputs-freshness
+TOTAL R11-PRODUCT-TEXT-PINS pending=5 mark=0 forward=3 owed=2
+rc=1 R11-PRODUCT-TEXT-PINS
+OWED R11-OWNER-MODE-LEGS carry[0]: 0 live owner(s) [] for cited ['dev/programme/rosters/wave-r11-groups.json']
+OWED R11-OWNER-MODE-LEGS carry[1]: 0 live owner(s) [] for cited []
+OWED R11-OWNER-MODE-LEGS carry[2]: 0 live owner(s) [] for cited ['dev/programme/rosters/wave-r11-groups.json']
+OWED R11-OWNER-MODE-LEGS carry[3]: 0 live owner(s) [] for cited []
+OWED R11-OWNER-MODE-LEGS carry[4]: 0 live owner(s) [] for cited []
+TOTAL R11-OWNER-MODE-LEGS pending=5 mark=0 forward=0 owed=5
+rc=1 R11-OWNER-MODE-LEGS
+OWED R11-OWNER-STEP-KICK carry[0]: 0 live owner(s) [] for cited []
+OWED R11-OWNER-STEP-KICK carry[1]: 0 live owner(s) [] for cited []
+OWED R11-OWNER-STEP-KICK carry[2]: 0 live owner(s) [] for cited []
+OWED R11-OWNER-STEP-KICK carry[3]: 0 live owner(s) [] for cited []
+OWED R11-OWNER-STEP-KICK carry[4]: 4 live owner(s) ['R11-OWNER-COOLING-AUTORETURN', 'R11-SEAM-actuation-writes', 'R11-SEAM-cycle-reporting', 'R11-SEAM-product-text'] for cited ['fixer.md', 'pump_arbiter.py']
+TOTAL R11-OWNER-STEP-KICK pending=5 mark=0 forward=0 owed=5
+rc=1 R11-OWNER-STEP-KICK
+FORWARD R11-SELFTEST-SCOPE-P3 carry[1]: mark-carry R11-SELFTEST-SCOPE-P3 1 moved R11-SEAM-inputs-freshness
+TOTAL R11-SELFTEST-SCOPE-P3 pending=1 mark=0 forward=1 owed=0
+rc=0 R11-SELFTEST-SCOPE-P3
+OWED R11-RCA-CLASS-I1 carry[0]: 0 live owner(s) [] for cited ['dev/audit/rounds/round11/PLAN/D3-FOLD.json', 'dev/governance/rules/defect-root-cause.md']
+TOTAL R11-RCA-CLASS-I1 pending=1 mark=0 forward=0 owed=1
+rc=1 R11-RCA-CLASS-I1
diff --git a/dev/audit/rca/r11-carries-open/r12_life.sh b/dev/audit/rca/r11-carries-open/r12_life.sh
new file mode 100644
index 0000000000..62461c179d
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/r12_life.sh
@@ -0,0 +1,13 @@
+#!/usr/bin/env bash
+# The R12-D0-CONTINUATION-GUARD group's stage per roster commit, collapsed to
+# changes. Usage: r12_life.sh <roster ref> (run from the repository root).
+P=dev/programme/rosters/wave-r11-groups.json
+prev=
+for c in $(git log --reverse --format=%H --since=2026-11-28T16:00 "$1" -- "$P"); do
+  s=$(git show "${c}:${P}" | python3 -I -c '
+import json,sys
+d=json.load(sys.stdin)
+g=[x for x in d["groups"] if x["group"]=="R12-D0-CONTINUATION-GUARD"]
+print(g[0]["resume"]["stage"] if g else "-")')
+  if [ "$s" != "$prev" ]; then echo "$s $(git log -1 --format='%h %cI %s' "$c")"; prev=$s; fi
+done
diff --git a/dev/audit/rca/r11-carries-open/replay_main_mod_control.out b/dev/audit/rca/r11-carries-open/replay_main_mod_control.out
new file mode 100644
index 0000000000..45ded03280
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/replay_main_mod_control.out
@@ -0,0 +1,7 @@
+#3945 R11-PRODUCT-TEXT-PINS rc=0
+    mark QUEUED mark-carry R11-PRODUCT-TEXT-PINS --match b30f48ba implemented a07ed5fb1a783c8f59c8790b8f8d85181974dfa1  # postmerge a07ed5fb1a783c8f59c8790b8f8d85181974dfa1
+    mark QUEUED mark-carry R11-PRODUCT-TEXT-PINS --match 6f36db0c implemented a07ed5fb1a783c8f59c8790b8f8d85181974dfa1  # postmerge a07ed5fb1a783c8f59c8790b8f8d85181974dfa1
+    mark QUEUED mark-carry R11-PRODUCT-TEXT-PINS --match bb5336e8 implemented a07ed5fb1a783c8f59c8790b8f8d85181974dfa1  # postmerge a07ed5fb1a783c8f59c8790b8f8d85181974dfa1
+    mark QUEUED mark-carry R11-PRODUCT-TEXT-PINS --match rain_heat_loss_multiplier implemented a07ed5fb1a783c8f59c8790b8f8d85181974dfa1  # postmerge a07ed5fb1a783c8f59c8790b8f8d85181974dfa1
+    postmerge #3945 a07ed5fb1a783c8f59c8790b8f8d85181974dfa1: nothing owed
+TALLY cases=1 owed=0 clean=1
diff --git a/dev/audit/rca/r11-carries-open/replay_main_mod_defect.out b/dev/audit/rca/r11-carries-open/replay_main_mod_defect.out
new file mode 100644
index 0000000000..e8abe60bf2
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/replay_main_mod_defect.out
@@ -0,0 +1,45 @@
+#3737 R11-CARRY-DRAWMAP rc=0
+    postmerge #3737 35402f78175090abecbac8859c50d4d816ccd95b: nothing owed
+#3728 R11-SEAM-kernel-step rc=0
+    postmerge #3728 4ebd430fbff9a7b19582ca530a817f34abbafa16: nothing owed
+#3812 R11-SEAM-actuation-release rc=0
+    postmerge #3812 9276ddf6b122816149ecba82a607aedf38d87ba1: nothing owed
+#3825 R11-SEAM-tests rc=0
+    postmerge #3825 3210fcd7334af9a870a8a7c23322fcaead7e14eb: nothing owed
+#3738 R11-SEAM-cycle-solve rc=0
+    postmerge #3738 f52e700df1d291e6d60ed7d29625ed301908a108: nothing owed
+#3871 R11-OWNER-CARD-EXTERNAL-HEAT rc=0
+    postmerge #3871 34c7a3f6100322063f675672cfdf51662ef53959: nothing owed
+#3838 R11-OUTSIDE-ROOMS-3B rc=0
+    postmerge #3838 bdcfee6dcc966d9801d418c2425d88a7cf7a712c: nothing owed
+#3906 R11-PRE-TOKEN-LEDGER rc=0
+    postmerge #3906 8f22a3b2842987bf6da13dedb08c4b99b7447f1f: nothing owed
+#3835 R11-SEAM-learners rc=0
+    postmerge #3835 d66452586467967848c7cd6012c43bc955f0f9dc: nothing owed
+#3908 R11-PREPR-STEP-TIMING rc=0
+    postmerge #3908 fd93aa3e9b161e92ead26e04ba8311b3fc0fc7e5: nothing owed
+#3914 R11-SEAM-wallclock-dst rc=0
+    postmerge #3914 cb2026c3b563d6e78c8ca0c7c9491de372fbe2b3: nothing owed
+#3925 R11-LATE-P2-ZONE-GATE rc=0
+    postmerge #3925 98541868add741cd1967a82614d3b3b81b9178ef: nothing owed
+#3940 R11-OWNER-FEATURES-SPLIT rc=0
+    postmerge #3940 a59a1b0d9ac782fabbe01eb84f4d4ff5a17aee43: nothing owed
+#3883 R11-OWNER-STEP-KICK rc=0
+    postmerge #3883 b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba: nothing owed
+#3942 R11-CLOSEOUT-CLEANUP rc=0
+    postmerge #3942 66464081cbb2fb07db21bf3be5dbd23a74affdd4: nothing owed
+#3952 R11-RCA-CLASS-I1 rc=0
+    postmerge #3952 6050fc1ffac213c67c990db959c7ba3d164889bb: nothing owed
+#3882 R11-OWNER-FROST-HOLD rc=0
+    postmerge #3882 6d57b453b2496799f874235108acc80738722f11: nothing owed
+#3953 R11-SELFTEST-SCOPE-P3 rc=0
+    postmerge #3953 59376231bf3c64b1791ab1c2ef2f04a1812fab0a: nothing owed
+#3955 R11-NO-READ-BUILDERS-C rc=0
+    postmerge #3955 d33d125f6d4c12a100041afb96dec3a21d8f1a81: nothing owed
+#3945 R11-PRODUCT-TEXT-PINS rc=0
+    postmerge #3945 a07ed5fb1a783c8f59c8790b8f8d85181974dfa1: nothing owed
+#3869 R11-OWNER-MODE-LEGS rc=0
+    postmerge #3869 04c40aaed423bbfc946934a909a6b53792c9f226: nothing owed
+#3954 R11-RECARRY-HEAD-RULE rc=0
+    postmerge #3954 46626b09d7830ed07c57fd7ce7d4a8c11be1fe08: nothing owed
+TALLY cases=22 owed=0 clean=22
diff --git a/dev/audit/rca/r11-carries-open/replay_main_mod_null.out b/dev/audit/rca/r11-carries-open/replay_main_mod_null.out
new file mode 100644
index 0000000000..15999e9bd6
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/replay_main_mod_null.out
@@ -0,0 +1,25 @@
+#3729 R11-SEAM-ratchets rc=0
+    postmerge #3729 f269ecccb5f1dfd21eca03a3d5dcc43b3a145603: nothing owed
+#3735 R11-SEAM-ratchet-raise rc=0
+    postmerge #3735 59b17e97ae1b65bd86c6b5423c0a5e993031c9a0: nothing owed
+#3880 R11-HOTFIX-REPLAN-ROSTER-REF rc=0
+    postmerge #3880 5594a34a49404109b8e0f18bd5be18ddbb667cdf: nothing owed
+#3875 R11-SEAM-store rc=0
+    postmerge #3875 dc2b2bab316419ced8f919c256908275a2cc3e25: nothing owed
+#3877 R11-OUTSIDE-3849 rc=0
+    postmerge #3877 dc5face1f630d6e2994c40922d6dbd6a6c85cec9: nothing owed
+#3873 R11-ARCH-cycle-surface rc=0
+    postmerge #3873 91773476edb3c66e60296c8a3e471b6855ea5796: nothing owed
+#3879 R11-SEAM-two-zone-slab rc=0
+    postmerge #3879 d9100de781ec174960655fdab1a5af48c303d7bd: nothing owed
+#3896 R11-OUTSIDE-CI-3885 rc=0
+    postmerge #3896 d7065ccff86d97967358d684c896240e57b1ef9e: nothing owed
+#3874 R11-OWNER-EXTHEAT-OVERRIDE rc=0
+    postmerge #3874 1d3077736d4a7ced6ec15d9aec29f6bcf40fbae8: nothing owed
+#3910 R11-LATE-P2-REPLAY-FINITE rc=0
+    postmerge #3910 ac10d0d798e1ae78cd2574ffcc713557a7aa82c3: nothing owed
+#3913 R11-LATE-P1-OPTIONS rc=0
+    postmerge #3913 e84856520dc4de8d70b68d67a206c6f2278351ad: nothing owed
+#3928 R11-D3-PINS-plant rc=0
+    postmerge #3928 6359567bc4727e17ca0d8039574dd8283918b253: nothing owed
+TALLY cases=12 owed=0 clean=12
diff --git a/dev/audit/rca/r11-carries-open/replay_overlay_control.out b/dev/audit/rca/r11-carries-open/replay_overlay_control.out
new file mode 100644
index 0000000000..5ea4c1579b
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/replay_overlay_control.out
@@ -0,0 +1,7 @@
+#3945 R11-PRODUCT-TEXT-PINS rc=1
+    mark QUEUED mark-carry R11-PRODUCT-TEXT-PINS --match b30f48ba implemented a07ed5fb1a783c8f59c8790b8f8d85181974dfa1  # postmerge a07ed5fb1a783c8f59c8790b8f8d85181974dfa1
+    mark QUEUED mark-carry R11-PRODUCT-TEXT-PINS --match 6f36db0c implemented a07ed5fb1a783c8f59c8790b8f8d85181974dfa1  # postmerge a07ed5fb1a783c8f59c8790b8f8d85181974dfa1
+    mark QUEUED mark-carry R11-PRODUCT-TEXT-PINS --match bb5336e8 implemented a07ed5fb1a783c8f59c8790b8f8d85181974dfa1  # postmerge a07ed5fb1a783c8f59c8790b8f8d85181974dfa1
+    mark QUEUED mark-carry R11-PRODUCT-TEXT-PINS --match rain_heat_loss_multiplier implemented a07ed5fb1a783c8f59c8790b8f8d85181974dfa1  # postmerge a07ed5fb1a783c8f59c8790b8f8d85181974dfa1
+    OWED carry: R11-PRODUCT-TEXT-PINS carry[4] has no disposition line: mark-carry R11-PRODUCT-TEXT-PINS 4 implemented a07ed5fb1a78 | moved <GROUP> | dismissed <why>
+TALLY cases=1 owed=1 clean=0
diff --git a/dev/audit/rca/r11-carries-open/replay_overlay_defect.out b/dev/audit/rca/r11-carries-open/replay_overlay_defect.out
new file mode 100644
index 0000000000..091319b726
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/replay_overlay_defect.out
@@ -0,0 +1,99 @@
+#3737 R11-CARRY-DRAWMAP rc=1
+    OWED carry: R11-CARRY-DRAWMAP carry[0] has no disposition line: mark-carry R11-CARRY-DRAWMAP 0 implemented 35402f781750 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CARRY-DRAWMAP carry[1] has no disposition line: mark-carry R11-CARRY-DRAWMAP 1 implemented 35402f781750 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CARRY-DRAWMAP carry[2] has no disposition line: mark-carry R11-CARRY-DRAWMAP 2 implemented 35402f781750 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CARRY-DRAWMAP carry[3] has no disposition line: mark-carry R11-CARRY-DRAWMAP 3 implemented 35402f781750 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CARRY-DRAWMAP carry[4] has no disposition line: mark-carry R11-CARRY-DRAWMAP 4 implemented 35402f781750 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CARRY-DRAWMAP carry[5] has no disposition line: mark-carry R11-CARRY-DRAWMAP 5 implemented 35402f781750 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CARRY-DRAWMAP carry[6] has no disposition line: mark-carry R11-CARRY-DRAWMAP 6 implemented 35402f781750 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CARRY-DRAWMAP carry[7] has no disposition line: mark-carry R11-CARRY-DRAWMAP 7 implemented 35402f781750 | moved <GROUP> | dismissed <why>
+    ... 8 more
+#3728 R11-SEAM-kernel-step rc=1
+    OWED carry: R11-SEAM-kernel-step carry[0] has no disposition line: mark-carry R11-SEAM-kernel-step 0 implemented 4ebd430fbff9 | moved <GROUP> | dismissed <why>
+#3812 R11-SEAM-actuation-release rc=1
+    OWED carry: R11-SEAM-actuation-release carry[0] has no disposition line: mark-carry R11-SEAM-actuation-release 0 implemented 9276ddf6b122 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SEAM-actuation-release carry[1] has no disposition line: mark-carry R11-SEAM-actuation-release 1 implemented 9276ddf6b122 | moved <GROUP> | dismissed <why>
+#3825 R11-SEAM-tests rc=1
+    OWED carry: R11-SEAM-tests carry[0] has no disposition line: mark-carry R11-SEAM-tests 0 implemented 3210fcd7334a | moved <GROUP> | dismissed <why>
+#3738 R11-SEAM-cycle-solve rc=1
+    OWED carry: R11-SEAM-cycle-solve carry[0] has no disposition line: mark-carry R11-SEAM-cycle-solve 0 implemented f52e700df1d2 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SEAM-cycle-solve carry[1] has no disposition line: mark-carry R11-SEAM-cycle-solve 1 implemented f52e700df1d2 | moved <GROUP> | dismissed <why>
+#3871 R11-OWNER-CARD-EXTERNAL-HEAT rc=1
+    OWED carry: R11-OWNER-CARD-EXTERNAL-HEAT carry[0] has no disposition line: mark-carry R11-OWNER-CARD-EXTERNAL-HEAT 0 implemented 34c7a3f61003 | moved <GROUP> | dismissed <why>
+#3838 R11-OUTSIDE-ROOMS-3B rc=1
+    OWED carry: R11-OUTSIDE-ROOMS-3B carry[0] has no disposition line: mark-carry R11-OUTSIDE-ROOMS-3B 0 implemented bdcfee6dcc96 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OUTSIDE-ROOMS-3B carry[1] has no disposition line: mark-carry R11-OUTSIDE-ROOMS-3B 1 implemented bdcfee6dcc96 | moved <GROUP> | dismissed <why>
+#3906 R11-PRE-TOKEN-LEDGER rc=1
+    OWED carry: R11-PRE-TOKEN-LEDGER carry[0] has no disposition line: mark-carry R11-PRE-TOKEN-LEDGER 0 implemented 8f22a3b28429 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PRE-TOKEN-LEDGER carry[1] has no disposition line: mark-carry R11-PRE-TOKEN-LEDGER 1 implemented 8f22a3b28429 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PRE-TOKEN-LEDGER carry[2] has no disposition line: mark-carry R11-PRE-TOKEN-LEDGER 2 implemented 8f22a3b28429 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PRE-TOKEN-LEDGER carry[3] has no disposition line: mark-carry R11-PRE-TOKEN-LEDGER 3 implemented 8f22a3b28429 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PRE-TOKEN-LEDGER carry[4] has no disposition line: mark-carry R11-PRE-TOKEN-LEDGER 4 implemented 8f22a3b28429 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PRE-TOKEN-LEDGER carry[5] has no disposition line: mark-carry R11-PRE-TOKEN-LEDGER 5 implemented 8f22a3b28429 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PRE-TOKEN-LEDGER carry[6] has no disposition line: mark-carry R11-PRE-TOKEN-LEDGER 6 implemented 8f22a3b28429 | moved <GROUP> | dismissed <why>
+#3835 R11-SEAM-learners rc=1
+    OWED carry: R11-SEAM-learners carry[0] has no disposition line: mark-carry R11-SEAM-learners 0 implemented d66452586467 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SEAM-learners carry[1] has no disposition line: mark-carry R11-SEAM-learners 1 implemented d66452586467 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SEAM-learners carry[2] has no disposition line: mark-carry R11-SEAM-learners 2 implemented d66452586467 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SEAM-learners carry[3] has no disposition line: mark-carry R11-SEAM-learners 3 implemented d66452586467 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SEAM-learners carry[4] has no disposition line: mark-carry R11-SEAM-learners 4 implemented d66452586467 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SEAM-learners carry[5] has no disposition line: mark-carry R11-SEAM-learners 5 implemented d66452586467 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SEAM-learners carry[6] has no disposition line: mark-carry R11-SEAM-learners 6 implemented d66452586467 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SEAM-learners carry[7] has no disposition line: mark-carry R11-SEAM-learners 7 implemented d66452586467 | moved <GROUP> | dismissed <why>
+    ... 8 more
+#3908 R11-PREPR-STEP-TIMING rc=1
+    OWED carry: R11-PREPR-STEP-TIMING carry[0] has no disposition line: mark-carry R11-PREPR-STEP-TIMING 0 implemented fd93aa3e9b16 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PREPR-STEP-TIMING carry[1] has no disposition line: mark-carry R11-PREPR-STEP-TIMING 1 implemented fd93aa3e9b16 | moved <GROUP> | dismissed <why>
+#3914 R11-SEAM-wallclock-dst rc=1
+    OWED carry: R11-SEAM-wallclock-dst carry[0] has no disposition line: mark-carry R11-SEAM-wallclock-dst 0 implemented cb2026c3b563 | moved <GROUP> | dismissed <why>
+#3925 R11-LATE-P2-ZONE-GATE rc=1
+    OWED carry: R11-LATE-P2-ZONE-GATE carry[0] has no disposition line: mark-carry R11-LATE-P2-ZONE-GATE 0 implemented 98541868add7 | moved <GROUP> | dismissed <why>
+#3940 R11-OWNER-FEATURES-SPLIT rc=1
+    OWED carry: R11-OWNER-FEATURES-SPLIT carry[0] has no disposition line: mark-carry R11-OWNER-FEATURES-SPLIT 0 implemented a59a1b0d9ac7 | moved <GROUP> | dismissed <why>
+#3883 R11-OWNER-STEP-KICK rc=1
+    OWED carry: R11-OWNER-STEP-KICK carry[0] has no disposition line: mark-carry R11-OWNER-STEP-KICK 0 implemented b0a4ae22dee6 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-STEP-KICK carry[1] has no disposition line: mark-carry R11-OWNER-STEP-KICK 1 implemented b0a4ae22dee6 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-STEP-KICK carry[2] has no disposition line: mark-carry R11-OWNER-STEP-KICK 2 implemented b0a4ae22dee6 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-STEP-KICK carry[3] has no disposition line: mark-carry R11-OWNER-STEP-KICK 3 implemented b0a4ae22dee6 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-STEP-KICK carry[4] has no disposition line: mark-carry R11-OWNER-STEP-KICK 4 implemented b0a4ae22dee6 | moved <GROUP> | dismissed <why>
+#3942 R11-CLOSEOUT-CLEANUP rc=1
+    OWED carry: R11-CLOSEOUT-CLEANUP carry[0] has no disposition line: mark-carry R11-CLOSEOUT-CLEANUP 0 implemented 66464081cbb2 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CLOSEOUT-CLEANUP carry[1] has no disposition line: mark-carry R11-CLOSEOUT-CLEANUP 1 implemented 66464081cbb2 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CLOSEOUT-CLEANUP carry[2] has no disposition line: mark-carry R11-CLOSEOUT-CLEANUP 2 implemented 66464081cbb2 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CLOSEOUT-CLEANUP carry[3] has no disposition line: mark-carry R11-CLOSEOUT-CLEANUP 3 implemented 66464081cbb2 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CLOSEOUT-CLEANUP carry[4] has no disposition line: mark-carry R11-CLOSEOUT-CLEANUP 4 implemented 66464081cbb2 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CLOSEOUT-CLEANUP carry[5] has no disposition line: mark-carry R11-CLOSEOUT-CLEANUP 5 implemented 66464081cbb2 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CLOSEOUT-CLEANUP carry[6] has no disposition line: mark-carry R11-CLOSEOUT-CLEANUP 6 implemented 66464081cbb2 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-CLOSEOUT-CLEANUP carry[7] has no disposition line: mark-carry R11-CLOSEOUT-CLEANUP 7 implemented 66464081cbb2 | moved <GROUP> | dismissed <why>
+    ... 10 more
+#3952 R11-RCA-CLASS-I1 rc=1
+    OWED carry: R11-RCA-CLASS-I1 carry[0] has no disposition line: mark-carry R11-RCA-CLASS-I1 0 implemented 6050fc1ffac2 | moved <GROUP> | dismissed <why>
+#3882 R11-OWNER-FROST-HOLD rc=1
+    OWED carry: R11-OWNER-FROST-HOLD carry[0] has no disposition line: mark-carry R11-OWNER-FROST-HOLD 0 implemented 6d57b453b249 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-FROST-HOLD carry[1] has no disposition line: mark-carry R11-OWNER-FROST-HOLD 1 implemented 6d57b453b249 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-FROST-HOLD carry[2] has no disposition line: mark-carry R11-OWNER-FROST-HOLD 2 implemented 6d57b453b249 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-FROST-HOLD carry[3] has no disposition line: mark-carry R11-OWNER-FROST-HOLD 3 implemented 6d57b453b249 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-FROST-HOLD carry[4] has no disposition line: mark-carry R11-OWNER-FROST-HOLD 4 implemented 6d57b453b249 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-FROST-HOLD carry[5] has no disposition line: mark-carry R11-OWNER-FROST-HOLD 5 implemented 6d57b453b249 | moved <GROUP> | dismissed <why>
+#3953 R11-SELFTEST-SCOPE-P3 rc=1
+    OWED carry: R11-SELFTEST-SCOPE-P3 carry[0] has no disposition line: mark-carry R11-SELFTEST-SCOPE-P3 0 implemented 59376231bf3c | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SELFTEST-SCOPE-P3 carry[1] has no disposition line: mark-carry R11-SELFTEST-SCOPE-P3 1 implemented 59376231bf3c | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SELFTEST-SCOPE-P3 carry[2] has no disposition line: mark-carry R11-SELFTEST-SCOPE-P3 2 implemented 59376231bf3c | moved <GROUP> | dismissed <why>
+    OWED carry: R11-SELFTEST-SCOPE-P3 carry[3] has no disposition line: mark-carry R11-SELFTEST-SCOPE-P3 3 implemented 59376231bf3c | moved <GROUP> | dismissed <why>
+#3955 R11-NO-READ-BUILDERS-C rc=1
+    OWED carry: R11-NO-READ-BUILDERS-C carry[0] has no disposition line: mark-carry R11-NO-READ-BUILDERS-C 0 implemented d33d125f6d4c | moved <GROUP> | dismissed <why>
+#3945 R11-PRODUCT-TEXT-PINS rc=1
+    OWED carry: R11-PRODUCT-TEXT-PINS carry[0] has no disposition line: mark-carry R11-PRODUCT-TEXT-PINS 0 implemented a07ed5fb1a78 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PRODUCT-TEXT-PINS carry[1] has no disposition line: mark-carry R11-PRODUCT-TEXT-PINS 1 implemented a07ed5fb1a78 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PRODUCT-TEXT-PINS carry[2] has no disposition line: mark-carry R11-PRODUCT-TEXT-PINS 2 implemented a07ed5fb1a78 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PRODUCT-TEXT-PINS carry[3] has no disposition line: mark-carry R11-PRODUCT-TEXT-PINS 3 implemented a07ed5fb1a78 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-PRODUCT-TEXT-PINS carry[4] has no disposition line: mark-carry R11-PRODUCT-TEXT-PINS 4 implemented a07ed5fb1a78 | moved <GROUP> | dismissed <why>
+#3869 R11-OWNER-MODE-LEGS rc=1
+    OWED carry: R11-OWNER-MODE-LEGS carry[0] has no disposition line: mark-carry R11-OWNER-MODE-LEGS 0 implemented 04c40aaed423 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-MODE-LEGS carry[1] has no disposition line: mark-carry R11-OWNER-MODE-LEGS 1 implemented 04c40aaed423 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-MODE-LEGS carry[2] has no disposition line: mark-carry R11-OWNER-MODE-LEGS 2 implemented 04c40aaed423 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-MODE-LEGS carry[3] has no disposition line: mark-carry R11-OWNER-MODE-LEGS 3 implemented 04c40aaed423 | moved <GROUP> | dismissed <why>
+    OWED carry: R11-OWNER-MODE-LEGS carry[4] has no disposition line: mark-carry R11-OWNER-MODE-LEGS 4 implemented 04c40aaed423 | moved <GROUP> | dismissed <why>
+#3954 R11-RECARRY-HEAD-RULE rc=1
+    OWED carry: R11-RECARRY-HEAD-RULE carry[0] has no disposition line: mark-carry R11-RECARRY-HEAD-RULE 0 implemented 46626b09d783 | moved <GROUP> | dismissed <why>
+TALLY cases=22 owed=22 clean=0
diff --git a/dev/audit/rca/r11-carries-open/replay_overlay_null.out b/dev/audit/rca/r11-carries-open/replay_overlay_null.out
new file mode 100644
index 0000000000..15999e9bd6
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/replay_overlay_null.out
@@ -0,0 +1,25 @@
+#3729 R11-SEAM-ratchets rc=0
+    postmerge #3729 f269ecccb5f1dfd21eca03a3d5dcc43b3a145603: nothing owed
+#3735 R11-SEAM-ratchet-raise rc=0
+    postmerge #3735 59b17e97ae1b65bd86c6b5423c0a5e993031c9a0: nothing owed
+#3880 R11-HOTFIX-REPLAN-ROSTER-REF rc=0
+    postmerge #3880 5594a34a49404109b8e0f18bd5be18ddbb667cdf: nothing owed
+#3875 R11-SEAM-store rc=0
+    postmerge #3875 dc2b2bab316419ced8f919c256908275a2cc3e25: nothing owed
+#3877 R11-OUTSIDE-3849 rc=0
+    postmerge #3877 dc5face1f630d6e2994c40922d6dbd6a6c85cec9: nothing owed
+#3873 R11-ARCH-cycle-surface rc=0
+    postmerge #3873 91773476edb3c66e60296c8a3e471b6855ea5796: nothing owed
+#3879 R11-SEAM-two-zone-slab rc=0
+    postmerge #3879 d9100de781ec174960655fdab1a5af48c303d7bd: nothing owed
+#3896 R11-OUTSIDE-CI-3885 rc=0
+    postmerge #3896 d7065ccff86d97967358d684c896240e57b1ef9e: nothing owed
+#3874 R11-OWNER-EXTHEAT-OVERRIDE rc=0
+    postmerge #3874 1d3077736d4a7ced6ec15d9aec29f6bcf40fbae8: nothing owed
+#3910 R11-LATE-P2-REPLAY-FINITE rc=0
+    postmerge #3910 ac10d0d798e1ae78cd2574ffcc713557a7aa82c3: nothing owed
+#3913 R11-LATE-P1-OPTIONS rc=0
+    postmerge #3913 e84856520dc4de8d70b68d67a206c6f2278351ad: nothing owed
+#3928 R11-D3-PINS-plant rc=0
+    postmerge #3928 6359567bc4727e17ca0d8039574dd8283918b253: nothing owed
+TALLY cases=12 owed=0 clean=12
diff --git a/dev/audit/rca/r11-carries-open/replay_postmerge.py b/dev/audit/rca/r11-carries-open/replay_postmerge.py
new file mode 100644
index 0000000000..4c3a7d1d75
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/replay_postmerge.py
@@ -0,0 +1,53 @@
+#!/usr/bin/env python3
+"""Replay merged pull requests through postmerge.postmerge() with a fake
+runner (no GitHub write, no roster push): the merged body, the group's branch
+and the roster as it stood just before the merge transition.
+
+    python3 -I replay_postmerge.py <module dir> <cases.tsv>
+
+<module dir> holds the postmerge.py under test (main's, or the overlay); the
+repository's tools/audit/seat is on the path after it. cases.tsv rows:
+<pr> <group> <branch> <merge sha40> <roster.json> <body.md>.
+Prints, per case, the OWED/nothing-owed lines and a final TALLY."""
+import json
+import sys
+import tempfile
+from pathlib import Path
+
+sys.path.insert(0, "tools/audit/seat")
+sys.path.insert(0, sys.argv[1])
+import postmerge as pm  # noqa: E402
+import record_beat as rb  # noqa: E402
+
+owed_cases = 0
+rows = [r.split("\t") for r in Path(sys.argv[2]).read_text().splitlines() if r.strip()]
+for pr, group, branch, sha, roster_p, body_p in rows:
+    roster = json.loads(Path(roster_p).read_text())
+    body = Path(body_p).read_text()
+
+    def run(argv, stdin=None, cwd=None, _sha=sha, _br=branch):
+        j = " ".join(map(str, argv))
+        if argv[:3] == ["gh", "pr", "view"]:
+            return 0, json.dumps({"state": "MERGED", "mergeCommit": {"oid": _sha},
+                                  "headRefName": _br, "closingIssuesReferences": []})
+        if "rev-parse" in j:
+            return 0, _sha + "\n"
+        return 0, "ok"  # gh_comment, roster_sync (a clean sync), classify, ledger
+
+    real = rb.facts
+    rb.facts = lambda *a, _b=body, **k: {**real(*a, **k), "body": _b}
+    lines = []
+    try:
+        with tempfile.TemporaryDirectory() as td:
+            code = pm.postmerge(int(pr), rb.DEFAULT_REPO, Path(td), False, False, run,
+                                lines.append, roster)
+    finally:
+        rb.facts = real
+    keep = [ln for ln in lines if ln.startswith("OWED") or "nothing owed" in ln or "QUEUED" in ln]
+    owed_cases += code != 0
+    print(f"#{pr} {group} rc={code}")
+    for ln in keep[:8]:
+        print("   ", ln[:200])
+    if len(keep) > 8:
+        print(f"    ... {len(keep) - 8} more")
+print(f"TALLY cases={len(rows)} owed={owed_cases} clean={len(rows) - owed_cases}")
diff --git a/dev/audit/rca/r11-carries-open/round_name_proto.out b/dev/audit/rca/r11-carries-open/round_name_proto.out
new file mode 100644
index 0000000000..f6df82a4bb
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/round_name_proto.out
@@ -0,0 +1,27 @@
+ok R11-GH-READ-PRCONTRACT-WIRE
+REFUSED R12-D0-CONTINUATION-GUARD names round 12 in round 11's roster, which defers it out of this round's plan; rename it R11-D0-CONTINUATION-GUARD, or pass --reason citing the owner's dated deferral ruling
+ok R11-RCA-CLASS-I1
+ok R11-D3-JUDGE-RETAKE
+ok R11-WHATIF-PAIR-SCATTER
+ok R11-DX0-OWNER-ACTS
+ok R11-SELFTEST-SCOPE-P3
+ok R11-NO-READ-BUILDERS-C
+ok R11-OWNER-FEATURES-SPLIT
+ok R11-OWNER-LANGUAGES
+ok R11-CARRY-D0-CONTINUATION
+ok R11-OUTSIDE-CI-3885
+ok R11-OUTSIDE-START-APPROACH
+ok R11-SEAM-store-p2
+ok R11-OWNER-COOLING-AUTORETURN
+ok R11-HOTFIX-REPLAN-ROSTER-REF
+ok R11-OUTSIDE-3849
+ok R11-OWNER-EXTHEAT-OVERRIDE
+ok R11-OWNER-FAULT-TEXT
+ok R11-OWNER-COOLING-GUARD
+ok R11-OWNER-STEP-KICK
+ok R11-OWNER-MODE-LEGS
+ok R11-OWNER-FAULT-HOLD
+ok R11-OWNER-FROST-HOLD
+ok R11-OWNER-FLOWCAP
+control: owner-cited reason passes: True
+TALLY append-group ops=25 refused=1
diff --git a/dev/audit/rca/r11-carries-open/round_name_proto.py b/dev/audit/rca/r11-carries-open/round_name_proto.py
new file mode 100644
index 0000000000..91356ab839
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/round_name_proto.py
@@ -0,0 +1,46 @@
+#!/usr/bin/env python3
+"""PROTOTYPE (local, tooling freeze): the append-group refusal of a later
+round's group id in round N's roster, with the owner-deferral exemption.
+
+    python3 -I round_name_proto.py <roster ref>
+
+Shadow run: every `roster_edit append-group <G>` commit on the round-11 roster
+branch, judged by `round_name_why`. Prints REFUSED/ok per op and a TALLY."""
+import re
+import subprocess
+import sys
+
+sys.path.insert(0, "tools/audit/seat")
+import roster_lib as rl  # noqa: E402
+
+P = "dev/programme/rosters/wave-r11-groups.json"
+#: An owner deferral the reason must cite: a dated owner ruling (RULINGS.md's form).
+OWNER_DEFERRAL = re.compile(r"\btvofi 20\d\d-\d\d-\d\d\b.*\bdefer", re.I)
+
+
+def round_name_why(gid, rel, reason=None):
+    """Why `gid` may not be appended to the roster at `rel`, or None. A group
+    named for a later round is invisible to this round's plan
+    (roster_lib.next_round_groups), so naming it so defers its work; only an
+    owner deferral may (no-deferral ruling; 2026-11-13 fold-in ruling)."""
+    later, mine = rl.group_round(gid), rl.roster_round(rel)
+    if later is None or later <= mine:
+        return None
+    if reason and OWNER_DEFERRAL.search(reason):
+        return None
+    return (f"{gid} names round {later} in round {mine}'s roster, which defers it out of "
+            f"this round's plan; rename it R{mine}-{gid.split('-', 1)[1]}, or pass "
+            "--reason citing the owner's dated deferral ruling")
+
+
+subj = subprocess.run(["git", "log", "--format=%s", sys.argv[1], "--", P],
+                      capture_output=True, text=True).stdout.splitlines()
+ops = [s.split()[2] for s in subj if s.startswith("roster_edit append-group ")]
+bad = 0
+for gid in ops:
+    why = round_name_why(gid, P)
+    bad += why is not None
+    print(("REFUSED " + why) if why else f"ok {gid}")
+print("control: owner-cited reason passes:",
+      round_name_why("R12-X", P, "tvofi 2026-11-18: the instrument-comment deferral to round 12") is None)
+print(f"TALLY append-group ops={len(ops)} refused={bad}")
diff --git a/dev/audit/rca/r11-carries-open/run_proto.sh b/dev/audit/rca/r11-carries-open/run_proto.sh
new file mode 100644
index 0000000000..e172112b3e
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/run_proto.sh
@@ -0,0 +1,13 @@
+#!/usr/bin/env bash
+# Run carry_forward_proto.py over the carries-open groups with pending carries
+# at the roster tip. Usage: run_proto.sh <scratch dir> <repo root>
+set -u
+S=$1; R=$2
+cd "$R" || exit 2
+while read -r g pr c; do
+  case $g in
+    R11-CLOSEOUT-CLEANUP|R11-PRODUCT-TEXT-PINS|R11-OWNER-MODE-LEGS|R11-OWNER-STEP-KICK|R11-SELFTEST-SCOPE-P3|R11-RCA-CLASS-I1)
+      python3 -I "$S/carry_forward_proto.py" "$S/roster.json" "$g" "$S/bodies/$pr.md" "$c"
+      echo "rc=$? $g";;
+  esac
+done < "$S/groups_prs.txt"
diff --git a/dev/audit/rca/r11-carries-open/timeline.out b/dev/audit/rca/r11-carries-open/timeline.out
new file mode 100644
index 0000000000..e5b4ca8339
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/timeline.out
@@ -0,0 +1,100 @@
+2026-11-21T21:07:59+01:00 e29c218b4e ENTER-AT-START R11-PRE-SHARED-FILES pending=16
+2026-11-21T21:07:59+01:00 e29c218b4e ENTER-AT-START R11-PRE-HANDOFF-BOOKKEEPING pending=1
+2026-11-21T21:07:59+01:00 e29c218b4e ENTER-AT-START R11-PRE-SECURITY-PRIVACY pending=4
+2026-11-21T21:07:59+01:00 e29c218b4e ENTER-AT-START R11-OUTSIDE-SELF-SETTING-PUMP pending=3
+2026-11-21T21:07:59+01:00 e29c218b4e ENTER-AT-START R11-SEAM-comments-production pending=1
+2026-11-21T21:07:59+01:00 e29c218b4e ENTER-AT-START R11-SEAM-comments-tests pending=1
+2026-11-21T23:35:07+01:00 428c3f3f2a ENTER R11-CARRY-DRAWMAP from=in-progress pending=16 issues=1 :: roster_edit set-stage R11-CARRY-DRAWMAP (tools/audit/seat/roster_edit.py)
+2026-11-21T23:44:35+01:00 d89dd6e518 ENTER R11-SEAM-kernel-step from=in-progress pending=1 issues=3 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-22T10:38:27+01:00 9d4ea50dc7 ENTER R11-SEAM-card from=in-progress pending=0 issues=4 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-22T19:12:28+01:00 e9a4c027bb LEAVE R11-SEAM-card to=done pending=0 since=2026-11-22T10:38:27+01:00 :: roster_edit set-stage R11-SEAM-card (tools/audit/seat/roster_edit.py)
+2026-11-22T20:58:10+01:00 afd06aa2e8 ENTER R11-SEAM-inputs-guards from=in-progress pending=0 issues=3 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-22T23:22:22+01:00 cfa05e7814 LEAVE R11-SEAM-inputs-guards to=done pending=0 since=2026-11-22T20:58:10+01:00 :: roster: R11-SEAM-inputs-guards resume.stage done (#3734 merged e3cb5c019b; #3745 and #3751 closed, verified at 49cb3207a9)
+2026-11-23T00:38:21+01:00 945c9070c9 LEAVE R11-SEAM-kernel-step to=done pending=0 since=2026-11-21T23:44:35+01:00 :: roster_edit mark-carry R11-SEAM-kernel-step (tools/audit/seat/roster_edit.py)
+2026-11-23T00:55:52+01:00 1609a8e97e ENTER R11-SEAM-actuation-release from=in-progress pending=2 issues=3 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-23T02:57:15+01:00 60c07a72d7 MARK R11-CARRY-DRAWMAP pending 16->0 :: roster_edit batch of 40 (tools/audit/seat/roster_edit.py)
+2026-11-23T02:57:15+01:00 60c07a72d7 MARK R11-SEAM-actuation-release pending 2->0 :: roster_edit batch of 40 (tools/audit/seat/roster_edit.py)
+2026-11-23T03:03:37+01:00 4517b46745 LEAVE R11-CARRY-DRAWMAP to=done pending=0 since=2026-11-21T23:35:07+01:00 :: roster_edit batch of 3 (tools/audit/seat/roster_edit.py)
+2026-11-23T03:16:21+01:00 a124adacb4 LEAVE R11-SEAM-actuation-release to=done pending=0 since=2026-11-23T00:55:52+01:00 :: roster_edit batch of 1 (tools/audit/seat/roster_edit.py)
+2026-11-25T01:52:40+01:00 1e4c4815a8 ENTER R11-SEAM-tests from=in-progress pending=1 issues=2 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-25T08:06:33+01:00 f19b546a3c ENTER R11-SEAM-cycle-solve from=in-progress pending=2 issues=6 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-25T09:50:45+01:00 079ac8dd90 ENTER R11-OWNER-CARD-EXTERNAL-HEAT from=in-progress pending=1 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-25T13:40:42+01:00 c02eba79d0 ENTER R11-OWNER-COOLING-GUARD from=in-progress pending=0 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-25T17:17:58+01:00 0bfabbe157 ENTER R11-OWNER-FLOWCAP from=in-progress pending=0 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-25T23:40:00+01:00 e851a42af4 LEAVE R11-OUTSIDE-SELF-SETTING-PUMP to=done pending=0 since=2026-11-21T21:07:59+01:00 :: roster_edit batch of 5 (tools/audit/seat/roster_edit.py)
+2026-11-26T02:18:46+01:00 b458f3d866 ENTER R11-SEAM-store from=done pending=0 issues=3 :: roster_edit batch of 4 (tools/audit/seat/roster_edit.py)
+2026-11-26T02:27:21+01:00 5cc4ef5c17 ENTER R11-SEAM-entity-service from=in-progress pending=0 issues=5 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-26T02:34:19+01:00 a745e624c7 LEAVE R11-OWNER-FLOWCAP to=done pending=0 since=2026-11-25T17:17:58+01:00 :: roster_edit set-resume R11-OWNER-FLOWCAP (tools/audit/seat/roster_edit.py)
+2026-11-26T06:24:27+01:00 f6b9be75d1 ENTER R11-OUTSIDE-ROOMS-3B from=in-progress pending=2 issues=1 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-26T06:39:27+01:00 58a3670d95 ENTER R11-PRE-TOKEN-LEDGER from=in-progress pending=7 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-26T12:15:21+01:00 bf84aa0d67 APPEND-ONTO-CO R11-SEAM-tests carries 1->4 :: roster r11: D3 wave fold, seven R11-D3-PINS groups and three amended seam groups (plan revision 5)
+2026-11-26T15:27:00+01:00 c6d758cca7 ENTER R11-SEAM-learners from=in-progress pending=16 issues=5 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-26T23:53:23+01:00 72195a6701 ENTER R11-PREPR-STEP-TIMING from=in-progress pending=2 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-27T01:29:44+01:00 526c38e2ae LEAVE R11-SEAM-store to=done pending=0 since=2026-11-26T02:18:46+01:00 :: roster_edit set-stage R11-SEAM-store (tools/audit/seat/roster_edit.py)
+2026-11-27T07:20:17+01:00 6409d91295 ENTER R11-D3-PINS-money from=not-started pending=0 issues=2 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-27T16:45:31+01:00 f8b2f833d0 ENTER R11-SEAM-dead-state from=in-progress pending=0 issues=1 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-28T05:36:34+01:00 d0a2ebc685 MARK R11-OUTSIDE-ROOMS-3B pending 2->1 :: roster_edit mark-carry R11-OUTSIDE-ROOMS-3B (tools/audit/seat/roster_edit.py)
+2026-11-28T05:37:26+01:00 614003513b LEAVE R11-OWNER-COOLING-GUARD to=done pending=0 since=2026-11-25T13:40:42+01:00 :: roster_edit set-stage R11-OWNER-COOLING-GUARD (tools/audit/seat/roster_edit.py)
+2026-11-28T05:38:11+01:00 552b89536e LEAVE R11-SEAM-dead-state to=done pending=0 since=2026-11-27T16:45:31+01:00 :: roster_edit set-stage R11-SEAM-dead-state (tools/audit/seat/roster_edit.py)
+2026-11-28T05:40:04+01:00 ed694e0b62 LEAVE R11-OUTSIDE-ROOMS-3B to=done pending=0 since=2026-11-26T06:24:27+01:00 :: roster_edit mark-carry R11-OUTSIDE-ROOMS-3B (tools/audit/seat/roster_edit.py)
+2026-11-28T05:40:51+01:00 67b98e2c9b LEAVE R11-OWNER-CARD-EXTERNAL-HEAT to=done pending=0 since=2026-11-25T09:50:45+01:00 :: roster_edit mark-carry R11-OWNER-CARD-EXTERNAL-HEAT (tools/audit/seat/roster_edit.py)
+2026-11-28T05:41:30+01:00 86349389d1 LEAVE R11-SEAM-entity-service to=done pending=0 since=2026-11-26T02:27:21+01:00 :: roster_edit set-stage R11-SEAM-entity-service (tools/audit/seat/roster_edit.py)
+2026-11-28T09:06:56+01:00 03595a34d1 ENTER R11-SEAM-wallclock-dst from=in-progress pending=1 issues=1 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-28T12:11:07+01:00 8db83c0639 ENTER R11-LATE-P2-ZONE-GATE from=in-progress pending=1 issues=1 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-28T16:43:12+01:00 9045e7d085 MARK R11-PRE-TOKEN-LEDGER pending 7->2 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 MARK R11-PRE-SHARED-FILES pending 16->8 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 MARK R11-PRE-HANDOFF-BOOKKEEPING pending 1->0 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 MARK R11-PRE-SECURITY-PRIVACY pending 4->3 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 LEAVE R11-PREPR-STEP-TIMING to=done pending=0 since=2026-11-26T23:53:23+01:00 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 LEAVE R11-SEAM-learners to=in-progress pending=16 since=2026-11-26T15:27:00+01:00 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 MARK R11-SEAM-cycle-solve pending 2->1 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 MARK R11-SEAM-tests pending 4->3 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 LEAVE R11-SEAM-comments-production to=done pending=0 since=2026-11-21T21:07:59+01:00 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 MARK R11-SEAM-comments-tests pending 1->0 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 LEAVE R11-SEAM-wallclock-dst to=done pending=0 since=2026-11-28T09:06:56+01:00 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T16:43:12+01:00 9045e7d085 LEAVE R11-LATE-P2-ZONE-GATE to=done pending=0 since=2026-11-28T12:11:07+01:00 :: roster_edit batch of 52 (tools/audit/seat/roster_edit.py)
+2026-11-28T17:16:18+01:00 d31aebd826 NEW-R12 R12-D0-CONTINUATION-GUARD :: roster_edit append-group R12-D0-CONTINUATION-GUARD (tools/audit/seat/roster_edit.py)
+2026-11-28T17:19:13+01:00 9d494cc225 MARK R11-PRE-TOKEN-LEDGER pending 2->1 :: roster_edit mark-carry R11-PRE-TOKEN-LEDGER (tools/audit/seat/roster_edit.py)
+2026-11-28T17:21:25+01:00 9f2d4c1462 MARK R11-PRE-SHARED-FILES pending 8->7 :: roster_edit mark-carry R11-PRE-SHARED-FILES (tools/audit/seat/roster_edit.py)
+2026-11-28T17:26:36+01:00 f7ba7475cd MARK R11-PRE-SHARED-FILES pending 7->6 :: roster_edit mark-carry R11-PRE-SHARED-FILES (tools/audit/seat/roster_edit.py)
+2026-11-28T17:31:31+01:00 d273d2ba32 MARK R11-PRE-SHARED-FILES pending 6->5 :: roster_edit mark-carry R11-PRE-SHARED-FILES (tools/audit/seat/roster_edit.py)
+2026-11-28T17:35:16+01:00 d7dcdd05bd MARK R11-PRE-SHARED-FILES pending 5->4 :: roster_edit mark-carry R11-PRE-SHARED-FILES (tools/audit/seat/roster_edit.py)
+2026-11-28T17:39:07+01:00 5399b16305 MARK R11-PRE-SHARED-FILES pending 4->3 :: roster_edit mark-carry R11-PRE-SHARED-FILES (tools/audit/seat/roster_edit.py)
+2026-11-28T17:40:53+01:00 d91cb9725d MARK R11-PRE-SHARED-FILES pending 3->2 :: roster_edit mark-carry R11-PRE-SHARED-FILES (tools/audit/seat/roster_edit.py)
+2026-11-28T17:44:42+01:00 f4edd2f6c5 MARK R11-PRE-SHARED-FILES pending 2->1 :: roster_edit mark-carry R11-PRE-SHARED-FILES (tools/audit/seat/roster_edit.py)
+2026-11-28T17:52:19+01:00 31b669f7f6 MARK R11-PRE-SECURITY-PRIVACY pending 3->2 :: roster_edit mark-carry R11-PRE-SECURITY-PRIVACY (tools/audit/seat/roster_edit.py)
+2026-11-28T17:58:22+01:00 f6bdba8843 MARK R11-PRE-SECURITY-PRIVACY pending 2->1 :: roster_edit mark-carry R11-PRE-SECURITY-PRIVACY (tools/audit/seat/roster_edit.py)
+2026-11-28T18:03:00+01:00 50c9453df2 LEAVE R11-PRE-SECURITY-PRIVACY to=done pending=0 since=2026-11-21T21:07:59+01:00 :: roster_edit mark-carry R11-PRE-SECURITY-PRIVACY (tools/audit/seat/roster_edit.py)
+2026-11-28T18:11:49+01:00 0d0410311b MARK R11-SEAM-cycle-solve pending 1->0 :: roster_edit mark-carry R11-SEAM-cycle-solve (tools/audit/seat/roster_edit.py)
+2026-11-28T18:16:02+01:00 ba5b4c1cdd MARK R11-SEAM-tests pending 3->2 :: roster_edit mark-carry R11-SEAM-tests (tools/audit/seat/roster_edit.py)
+2026-11-28T18:19:58+01:00 93eb5a9a9f MARK R11-SEAM-tests pending 2->1 :: roster_edit mark-carry R11-SEAM-tests (tools/audit/seat/roster_edit.py)
+2026-11-28T18:22:42+01:00 09bc63c971 LEAVE R11-SEAM-tests to=done pending=0 since=2026-11-25T01:52:40+01:00 :: roster_edit mark-carry R11-SEAM-tests (tools/audit/seat/roster_edit.py)
+2026-11-28T18:26:41+01:00 f98314394a LEAVE R11-PRE-HANDOFF-BOOKKEEPING to=done pending=0 since=2026-11-21T21:07:59+01:00 :: roster_edit set-stage R11-PRE-HANDOFF-BOOKKEEPING (tools/audit/seat/roster_edit.py)
+2026-11-28T18:29:50+01:00 6982eddce7 LEAVE R11-PRE-TOKEN-LEDGER to=done pending=0 since=2026-11-26T06:39:27+01:00 :: roster_edit mark-carry R11-PRE-TOKEN-LEDGER (tools/audit/seat/roster_edit.py)
+2026-11-28T18:39:37+01:00 3107799265 LEAVE R11-PRE-SHARED-FILES to=done pending=0 since=2026-11-21T21:07:59+01:00 :: roster_edit batch of 2 (tools/audit/seat/roster_edit.py)
+2026-11-28T19:48:04+01:00 9c2da356a2 ENTER R11-OWNER-FEATURES-SPLIT from=in-progress pending=1 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-28T20:15:35+01:00 db88404a10 ENTER R11-OWNER-STEP-KICK from=in-progress pending=5 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-28T20:34:33+01:00 ca130d57b9 LEAVE R11-OWNER-FEATURES-SPLIT to=done pending=0 since=2026-11-28T19:48:04+01:00 :: roster_edit mark-carry R11-OWNER-FEATURES-SPLIT (tools/audit/seat/roster_edit.py)
+2026-11-28T22:54:03+01:00 6bf280636f ENTER R11-CLOSEOUT-CLEANUP from=in-progress pending=18 issues=12 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-28T22:54:03+01:00 6bf280636f ENTER R11-WHATIF-PAIR-SCATTER from=in-progress pending=1 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-29T00:45:18+01:00 a36e0f0a8d ENTER R11-RCA-CLASS-I1 from=in-progress pending=1 issues=2 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-29T05:46:19+01:00 f8f2ab078a ENTER R11-OWNER-FROST-HOLD from=in-progress pending=6 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-29T06:02:44+01:00 5ebc5e42d8 ENTER R11-SELFTEST-SCOPE-P3 from=in-progress pending=4 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-29T07:09:59+01:00 b041e78077 ENTER R11-NO-READ-BUILDERS-C from=in-progress pending=1 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-29T08:24:11+01:00 5962d1cb6a ENTER R11-PRODUCT-TEXT-PINS from=in-progress pending=5 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-29T10:38:39+01:00 d8ada35865 ENTER R11-OWNER-MODE-LEGS from=in-progress pending=5 issues=0 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-29T10:59:14+01:00 567e59ae3a LEAVE R11-NO-READ-BUILDERS-C to=done pending=0 since=2026-11-29T07:09:59+01:00 :: roster_edit mark-carry R11-NO-READ-BUILDERS-C (tools/audit/seat/roster_edit.py)
+2026-11-29T11:05:08+01:00 f34ce91e78 MARK R11-OWNER-FROST-HOLD pending 6->5 :: roster_edit mark-carry R11-OWNER-FROST-HOLD (tools/audit/seat/roster_edit.py)
+2026-11-29T11:08:57+01:00 85be170494 ENTER R11-RECARRY-HEAD-RULE from=in-progress pending=1 issues=3 :: roster_sync: derive stages from pull requests (tools/audit/seat/roster_sync.py)
+2026-11-29T11:12:55+01:00 5744c19603 MARK R11-OWNER-FROST-HOLD pending 5->4 :: roster_edit mark-carry R11-OWNER-FROST-HOLD (tools/audit/seat/roster_edit.py)
+2026-11-29T11:20:59+01:00 3f206fbffd MARK R11-OWNER-FROST-HOLD pending 4->3 :: roster_edit mark-carry R11-OWNER-FROST-HOLD (tools/audit/seat/roster_edit.py)
+2026-11-29T11:30:14+01:00 b100677e14 MARK R11-SELFTEST-SCOPE-P3 pending 4->3 :: roster_edit mark-carry R11-SELFTEST-SCOPE-P3 (tools/audit/seat/roster_edit.py)
+2026-11-29T11:35:36+01:00 4481e6515f MARK R11-OWNER-FROST-HOLD pending 3->2 :: roster_edit mark-carry R11-OWNER-FROST-HOLD (tools/audit/seat/roster_edit.py)
+2026-11-29T11:44:08+01:00 d6c8bcc5e5 MARK R11-OWNER-FROST-HOLD pending 2->1 :: roster_edit mark-carry R11-OWNER-FROST-HOLD (tools/audit/seat/roster_edit.py)
+2026-11-29T11:50:00+01:00 32299e37d9 MARK R11-SELFTEST-SCOPE-P3 pending 3->2 :: roster_edit mark-carry R11-SELFTEST-SCOPE-P3 (tools/audit/seat/roster_edit.py)
+2026-11-29T11:52:45+01:00 af901af36c MARK R11-SELFTEST-SCOPE-P3 pending 2->1 :: roster_edit mark-carry R11-SELFTEST-SCOPE-P3 (tools/audit/seat/roster_edit.py)
+2026-11-29T11:59:52+01:00 392adf96b6 LEAVE R11-OWNER-FROST-HOLD to=done pending=0 since=2026-11-29T05:46:19+01:00 :: roster_edit mark-carry R11-OWNER-FROST-HOLD (tools/audit/seat/roster_edit.py)
+2026-11-29T12:03:16+01:00 f7302c1c55 MARK R11-RECARRY-HEAD-RULE pending 1->0 :: roster_edit mark-carry R11-RECARRY-HEAD-RULE (tools/audit/seat/roster_edit.py)
+2026-11-29T12:31:19+01:00 9e1f9a1215 LEAVE R11-RECARRY-HEAD-RULE to=done pending=0 since=2026-11-29T11:08:57+01:00 :: roster_edit set-stage R11-RECARRY-HEAD-RULE (tools/audit/seat/roster_edit.py)
+2026-11-29T12:51:19+01:00 2a229c4189 LEAVE R11-WHATIF-PAIR-SCATTER to=done pending=0 since=2026-11-28T22:54:03+01:00 :: roster_edit mark-carry R11-WHATIF-PAIR-SCATTER (tools/audit/seat/roster_edit.py)
+END open carries-open: {'R11-CLOSEOUT-CLEANUP': (18, 12, '2026-11-28T22:54:03+01:00'), 'R11-PRODUCT-TEXT-PINS': (5, 0, '2026-11-29T08:24:11+01:00'), 'R11-SEAM-cycle-solve': (0, 6, '2026-11-25T08:06:33+01:00'), 'R11-SEAM-comments-tests': (0, 3, '2026-11-21T21:07:59+01:00'), 'R11-OWNER-MODE-LEGS': (5, 0, '2026-11-29T10:38:39+01:00'), 'R11-OWNER-STEP-KICK': (5, 0, '2026-11-28T20:15:35+01:00'), 'R11-D3-PINS-money': (0, 2, '2026-11-27T07:20:17+01:00'), 'R11-SELFTEST-SCOPE-P3': (1, 0, '2026-11-29T06:02:44+01:00'), 'R11-RCA-CLASS-I1': (1, 2, '2026-11-29T00:45:18+01:00')}
diff --git a/dev/audit/rca/r11-carries-open/timeline.py b/dev/audit/rca/r11-carries-open/timeline.py
new file mode 100644
index 0000000000..9c08b20e03
--- /dev/null
+++ b/dev/audit/rca/r11-carries-open/timeline.py
@@ -0,0 +1,31 @@
+"""Per roster commit, each group's (stage, pending carries); print transitions
+into and out of carries-open, and every carry appended to a carries-open group."""
+import json,subprocess,sys
+sys.path.insert(0,'tools/audit/seat'); import roster_lib as rl
+REF=sys.argv[1]; P='dev/programme/rosters/wave-r11-groups.json'
+revs=subprocess.run(['git','log','--reverse','--format=%H %cI %s',REF,'--',P],capture_output=True,text=True).stdout.splitlines()
+prev={}; ent={}
+for line in revs:
+    sha,ts,subj=line.split(' ',2)
+    try: d=json.loads(subprocess.run(['git','show',f'{sha}:{P}'],capture_output=True,text=True).stdout)
+    except Exception: continue
+    cur={}
+    for g in d['groups']:
+        r=g.get('resume') or {}
+        cur[g['group']]=(r.get('stage'),len(rl.pending_carries(g,{})),len(g.get('carry') or []),g.get('issues') or [])
+    for n,v in cur.items():
+        o=prev.get(n)
+        if o is None:
+            if v[0]=='carries-open': print(f"{ts} {sha[:10]} ENTER-AT-START {n} pending={v[1]}"); ent[n]=ts
+            if n.startswith('R12') : print(f"{ts} {sha[:10]} NEW-R12 {n} :: {subj}")
+            continue
+        if v[0]=='carries-open' and o[0]!='carries-open':
+            print(f"{ts} {sha[:10]} ENTER {n} from={o[0]} pending={v[1]} issues={len(v[3])} :: {subj}"); ent[n]=ts
+        elif o[0]=='carries-open' and v[0]!='carries-open':
+            print(f"{ts} {sha[:10]} LEAVE {n} to={v[0]} pending={v[1]} since={ent.get(n)} :: {subj}")
+        elif v[0]=='carries-open' and v[2]>o[2]:
+            print(f"{ts} {sha[:10]} APPEND-ONTO-CO {n} carries {o[2]}->{v[2]} :: {subj}")
+        elif v[0]=='carries-open' and v[1]<o[1]:
+            print(f"{ts} {sha[:10]} MARK {n} pending {o[1]}->{v[1]} :: {subj}")
+    prev=cur
+print("END open carries-open:",{n:(v[1],len(v[3]),ent.get(n)) for n,v in prev.items() if v[0]=='carries-open'})
diff --git a/dev/programme/delivery/3965.md b/dev/programme/delivery/3965.md
new file mode 100644
index 0000000000..edbab3c24d
--- /dev/null
+++ b/dev/programme/delivery/3965.md
@@ -0,0 +1 @@
+- [#3965](https://github.com/tvofi/heatpump_optimizer/pull/3965) — **open**, RCA: carries left open at merge (N-vocabulary-drift) (R11-CLOSEOUT-CLEANUP)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
