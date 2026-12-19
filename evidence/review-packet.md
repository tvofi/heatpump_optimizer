# Review packet #4357
head: feac594d306dbf0c94ae9e445fcbe66b5b8e996e
base: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=155869672194 success
arch-score / arch-score id=155877792183 success
budget-raise-gate / budget-raise-gate id=155877792093 success
cancel-superseded id=155877233640 success
codeql id=155877793757 skipped
codeql / Analyze (actions) id=155869465938 success
codeql / Analyze (javascript-typescript) id=155869465901 success
codeql / Analyze (python) id=155869465991 success
gate id=155878689569 failure
governance id=155877793338 skipped
governance / env-matrix id=155869465831 success
governance / instrument-self-tests id=155869465883 success
governance / policy-docs id=155869465797 success
governance / record id=155869467192 skipped
governance / wave-script id=155869465847 success
hassfest id=155877793656 skipped
hassfest / hassfest id=155869465777 success
kernel-points id=155877794371 skipped
pr-contract id=155878690480 skipped
pr-contract / pr-contract id=155885945176 in_progress
prelude id=155877233459 success
sweep-self id=155879139796 skipped
tests id=155877793331 skipped
tests / arch-instrument id=155869947070 success
tests / briefs id=155869465871 success
tests / browser id=155869947195 success
tests / ci-ratchet id=155885945655 skipped
tests / claims-autofix id=155871909282 skipped
tests / closure-scope id=155869465851 success
tests / closures id=155869947177 success
tests / closures-autofix id=155885946045 skipped
tests / coverage id=155869947097 success
tests / coverage-ratchet id=155870374571 success
tests / fast (3.14, 1/2) id=155869947074 success
tests / fast (3.14, 2/2) id=155869947147 success
tests / graders-head-copy id=155870374544 success
tests / lane-proofs id=155871907472 success
tests / mutation id=155869465908 success
tests / mutation-autofix id=155870048688 skipped
tests / mutation-pins id=155870048103 skipped
tests / nightly-ha id=155869948762 skipped
tests / nightly-status id=155869465822 failure
tests / replay id=155869948519 skipped
tests / typing id=155869947089 success
validate id=155877793439 skipped
validate / validate-hacs id=155869465790 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4357's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
required-red: required context `gate` concluded failure at feac594d306dbf0c94ae9e445fcbe66b5b8e996e (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4357's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item 8cde02b9: dismissed:already ruled in the round-11 round-end triage record that #4344 merged (3e96b7a4)
NOTE body item f67bbdd3: dismissed:already ruled in the round-11 round-end triage record that #4344 merged (3e96b7a4)
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
FIGURES: 0 resolved, 0 not verified, 0 refused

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
index d79b428b00..534deb4105 100644
--- a/dev/audit/config/bugclasses.json
+++ b/dev/audit/config/bugclasses.json
@@ -6006,6 +6006,102 @@
         "dev/audit/rca/R11-N-unload-return.md"
       ],
       "in_tree_home": "dev/audit/rca/R11-N-unload-return.md"
+    },
+    "R11-FRICTION-RED-AT-REVIEW": {
+      "class": "R10-SELFTEST-RED-INTRODUCED",
+      "level": "instance-or-process",
+      "subject": "#3922 tests-red, #3656 ci-red, #3637 introduced-red and nine rarer spellings: 114 blocked verdicts over round 11 (2.11 per release cycle) on a red check; 65 dispatched while the failing unit ran (first failure a median 22.8 min after dispatch), 35 onto a concluded red (17 tests / mutation), 14 with no failing run; dispatch to verdict median 51.0 min; main-merge heads 65% against 63% of merge-verdict heads",
+      "trigger": "recurring friction (round-11 round-end family analysis, card L8); #3922, #3656, #3637",
+      "date": "2026-12-19",
+      "status": "proposed",
+      "parts_missing": [],
+      "process_state": "(c) the dispatch runs beside CI and the review's unit reads the head, not the owed units' conclusion; (c) the reviewability read's unit omits concluded reds (18 non-mutation known-red, 12 before 2026-12-03 and 6 after)",
+      "countermeasure": "proposed: P-R11-FRICTION-REVIEW-EARLY-RED (the review returns ci-red once an owed unit concludes red; 34 min per cycle against API reads, shadow first) and P-R11-DISPATCH-UNIT-REDS carried (17 min per cycle against 31 s); holding every dispatch for CI refused (up to 654 min per cycle of lead time against 108)",
+      "landed": null,
+      "in_tree_home": "dev/audit/rca/R11-FRICTION-RED-AT-REVIEW.md",
+      "doc": [
+        "dev/audit/rca/R11-FRICTION-RED-AT-REVIEW.md"
+      ]
+    },
+    "R11-FRICTION-CLASS-OPEN": {
+      "class": null,
+      "level": "instance-or-process",
+      "subject": "#3313 class-open: 78 blocks over round 11 (1.44 per release cycle); site or domain 33 to 2026-12-05 and 10 after (1.67 to 0.69 a day), axis blocks 3 and 32 (22 axis d12) after the D12 matrix policy",
+      "trigger": "recurring friction (round-11 round-end family analysis, card L8); #3313",
+      "date": "2026-12-19",
+      "status": "proposed",
+      "parts_missing": [],
+      "process_state": "(c) step 8's unit is a rule run, not a rule recalling the finding's instances; (c) the D12 matrix is prose never joined to d12-cells",
+      "countermeasure": "refused at round-end numbers: R11-RCA-CLASS-OPEN proposal A (5.4 min per cycle against an estimated 11.5); the R11-RCA-CLASS-OPEN-AXIS-D12 proposals carried unchanged with a 2.2 axis blocks a day baseline",
+      "landed": null,
+      "in_tree_home": "dev/audit/rca/R11-FRICTION-CLASS-OPEN.md",
+      "doc": [
+        "dev/audit/rca/R11-FRICTION-CLASS-OPEN.md"
+      ]
+    },
+    "R11-FRICTION-MUTATION": {
+      "class": null,
+      "level": "instance-or-process",
+      "subject": "#3314 mutation-vacuous: 82 blocks over round 11 (1.52 per release cycle); 12.6 to 12.2 per 100 merge verdicts across the 2026-12-03 landing of rules A/B and LINE_REVERT; of 36 later blocks 8 named tools/ instruments, 14 product hand mutants, 5 LINE_REVERT sites unanswered in the body, 9 labels only",
+      "trigger": "recurring friction (round-11 round-end family analysis, card L8); #3314",
+      "date": "2026-12-19",
+      "status": "proposed",
+      "parts_missing": [],
+      "process_state": "(c) the proof's generated operators and the CI lane's custom_components scope do not reach what the reviewer undoes; rule C, a static body-against-head read, runs only at review",
+      "countermeasure": "proposed: P-R11-FRICTION-MUTATION-RULE-C in prepr 7d beside rules A and B (7.5 min per cycle against about 42 s); a tools/ mutation lane and more operators not proposed (no cost side measured)",
+      "landed": null,
+      "in_tree_home": "dev/audit/rca/R11-FRICTION-MUTATION.md",
+      "doc": [
+        "dev/audit/rca/R11-FRICTION-MUTATION.md"
+      ]
+    },
+    "R11-FRICTION-HEAD-MOVED": {
+      "class": null,
+      "level": "instance-or-process",
+      "subject": "#3961 head-moved (rework): 147 re-verifications on 87 PRs over round 11 (2.72 per release cycle); 142 deltas hold a merge of main, 107 only that (78 merge, 29 blocked: 16 reds, 6 conflicts, 6 judgement); 90 of 107 overlap the branch's files",
+      "trigger": "recurring friction (round-11 round-end family analysis, card L8); #3961",
+      "date": "2026-12-19",
+      "status": "proposed",
+      "parts_missing": [],
+      "process_state": "(c) the rework arm counts sanctioned re-verifications (R9-RCA-1990 CM-3 open); the re-review is the only detector of N-postreview-merge-red; why carry did not take the 78 is not established (a post-hoc replay needs live branch tips)",
+      "countermeasure": "proposed: P-R11-FRICTION-CARRY-SHADOW (log review_carry.py's answer per reviewer dispatch, about 86 s per cycle, no routing change); file-disjointness carry refused (10 min per cycle, passes 6 blocked heads)",
+      "landed": null,
+      "in_tree_home": "dev/audit/rca/R11-FRICTION-HEAD-MOVED.md",
+      "doc": [
+        "dev/audit/rca/R11-FRICTION-HEAD-MOVED.md"
+      ]
+    },
+    "R11-FRICTION-UNTAUGHT": {
+      "class": "N-vocabulary-drift",
+      "level": "instance-or-process",
+      "subject": "#3369 other (untaught): 40 PRs in the family residual; of the round's untaught entries 58 spell a red check (introduced-red 21, tests-red 14 ...) and 17 a conflict; review_packet.py writes the introduced-red prefix VERDICT_CLASSES does not teach; 27 untaught mechanical blocks at a third or later round each needed a re-cut or --past-three",
+      "trigger": "recurring friction (round-11 round-end family analysis, card L8); #3369",
+      "date": "2026-12-19",
+      "status": "proposed",
+      "parts_missing": [],
+      "process_state": "(c) an instance of N-vocabulary-drift: its barrier's unit is roster_lib's stage and size words; verdict class words have four reader lists and no writer check",
+      "countermeasure": "proposed: P-R11-FRICTION-VERDICT-VOCAB (teach introduced-red; one alias literal folding red and conflict spellings, read by parseVerdict, mechanical_block and review_strength.py; about 0 s standing against at least 2.5 min per cycle)",
+      "landed": null,
+      "in_tree_home": "dev/audit/rca/R11-FRICTION-UNTAUGHT.md",
+      "doc": [
+        "dev/audit/rca/R11-FRICTION-UNTAUGHT.md"
+      ]
+    },
+    "R11-FRICTION-FIXER-MD": {
+      "class": null,
+      "level": "instance-or-process",
+      "subject": "#3706 tools/audit/briefs/fixer.md: 46 PRs / 87 entries over round 11 (71 PRs / 121 entries over every fixer id); a bucket, with two recurring mechanisms: a local --pin-killed run stopped (15 PRs, 13 after ci-autofix.md's 2026-12-05 handoff clause contradicting fixer.md step 2) and the brief's tvofi identity against the fire's hpo-fixer (13)",
+      "trigger": "recurring friction (round-11 round-end family analysis, card L8); #3706",
+      "date": "2026-12-19",
+      "status": "proposed",
+      "parts_missing": [],
+      "process_state": "(c) two policy texts disagree on who runs --pin-killed and the later is infeasible on a seat host; (c) out of tree, the identity contradiction is in the orchestrator's templates",
+      "countermeasure": "proposed to the owner: P-R11-FRICTION-PIN-KILLED-CLAUSE (delete ci-autofix.md:79's handoff clause; negative standing cost against about 17 min per cycle); the identity line belongs to the orchestrator's templates; key split and probe fallback refused",
+      "landed": null,
+      "in_tree_home": "dev/audit/rca/R11-FRICTION-FIXER-MD.md",
+      "doc": [
+        "dev/audit/rca/R11-FRICTION-FIXER-MD.md"
+      ]
     }
   },
   "N-registry-leak": {
@@ -6534,7 +6630,8 @@
     "non_round_instances": [],
     "rca": [
       "R10-N-vocabulary-drift",
-      "r11-carries-open"
+      "r11-carries-open",
+      "R11-FRICTION-UNTAUGHT"
     ],
     "rules": [],
     "rca_planned": [],
@@ -6751,7 +6848,8 @@
       "ee64358be #3425: 4 introduced at c93903f075 against a7628041dc"
     ],
     "rca": [
-      "R10-RCA-PUSHER-CENSUS-ESCAPE"
+      "R10-RCA-PUSHER-CENSUS-ESCAPE",
+      "R11-FRICTION-RED-AT-REVIEW"
     ],
     "rules": [],
     "rca_planned": [],
diff --git a/dev/audit/rca/R11-FRICTION-CLASS-OPEN.md b/dev/audit/rca/R11-FRICTION-CLASS-OPEN.md
new file mode 100644
index 0000000000..8a1b6de082
--- /dev/null
+++ b/dev/audit/rca/R11-FRICTION-CLASS-OPEN.md
@@ -0,0 +1,112 @@
+# R11-FRICTION-CLASS-OPEN: fix reviews blocked `class-open` (#3313)
+
+This is the round-11 round-end friction analysis (card L8), written by the root-cause seat, measured
+at `origin/main` `82fd691f54` on 2026-12-19. The method, the windows (A: `v10.0.0..v10.4.10^1`,
+B: `v10.4.10..82fd691f54`, 54 release cycles at a mean of 15.2 h) and the kill-criterion read (not met)
+are in `R11-FRICTION-RED-AT-REVIEW.md` section 0. The evidence is under
+`dev/audit/rca/r11-friction-families/`. The instruments are frozen, so every countermeasure here is
+a proposal for triage.
+
+The family is the single key `class-open`. It covers two mechanisms that the
+mid-round records analysed separately: `R11-RCA-CLASS-OPEN.md` (a site or a
+domain that the fixer's enumeration rule missed) and `R11-RCA-CLASS-OPEN-AXIS-D12.md`
+(`class-open: axis <set> unenumerated`).
+
+## 1. The count
+
+- `class-open` is 56 PRs / 70 entries in window A and 8 / 8 in window B
+  (`stats-A.txt`, `stats-B.txt`). That is 78 blocks over the round, or 1.44 per release cycle.
+- From each block to the next verdict on the same PR, the median is 371.5 min and the mean
+  769 min (n 71, `agg.txt`).
+
+The verdict first lines, split by the reason's shape at 2026-12-05 (the day
+`fixer.md`/`fix-review.md` began requiring the D12 matrix, `2823e7b802`):
+
+| | to 12-05 (19.8 d) | from 12-05 (14.5 d) |
+|---|---|---|
+| site or domain (no `axis` word) | 33 (1.67 a day) | 10 (0.69 a day) |
+| `axis d12` | 0 | 22 |
+| other `axis <set>` (language, readers, buffer, slow lane ...) | 3 | 10 |
+| all | 36 | 42 |
+
+Per 100 `merge` verdicts, `class-open` rose from 8.2 (before 12-03) to 16.3 (after).
+Over the same period the site-or-domain share fell, and the axis blocks went from
+3 to 32.
+
+## 2. Cause
+
+- **Site or domain: unchanged from `R11-RCA-CLASS-OPEN.md`.** `fixer.md` step 8
+  requires that an enumeration rule is run. It does not require that the rule's
+  universe contain the instances the finding demonstrated. So the rule inherits
+  its universe from the shape of what the fixer was handed. The fall from 1.67 to
+  0.69 a day came with no change to step 8: `git log -- dev/governance/roles/fixer.md`
+  shows no recall clause, and `grep -n -i recall` prints nothing. The likeliest
+  source is the 12-05 matrix requirement, which now catches some of the same seams
+  under `axis d12`. This is not established, because a seam blocked under the
+  axis word cannot be told apart from one the old rule would have missed.
+- **Axis: unchanged from `R11-RCA-CLASS-OPEN-AXIS-D12.md`.** Each body carries a
+  D12 matrix, which is prose and is never joined to `enumerate.py d12-cells`. A
+  predicate's language set is never compared with the claim's set, and reach is
+  traced through inputs only. 22 of the 32 axis blocks are `axis d12`. Each one
+  is the 12-05 barrier finding a missing row at review instead of at the fixer.
+
+## 3. Process state
+
+- **Site or domain: (c).** Step 8 and `fix-review.md` step 6 exist, and both were
+  followed: every blocked body names and runs a rule. The unit is "a rule was
+  run", and that does not produce closure.
+- **Axis: (c).** The matrix is present in every body, and the reviewer's rule is
+  applied. The fixer's matrix is never compared with the set the reviewer reads.
+- **Not (d).** No precondition moved. The rise is a new barrier (12-05) that
+  reports at review.
+
+## 4. How far the class reaches
+
+The same shape, where a rule is run but its universe is never tested against a
+known member, also covers `mutation-vacuous`: there the operator set is the
+universe (`R11-FRICTION-MUTATION.md`). `bus.sh`'s `axis_repeat` already refuses a
+second block on one axis. `fixer.md` calls such a repeat "a signal about the fix".
+
+## 5. Cost test
+
+The defect's cost per block is at least one more reviewer turn. Its median is
+51.0 min, measured on this round's 114 red-family dispatches
+(`R11-FRICTION-RED-AT-REVIEW.md` section 2). That is the basis used here, since no
+class-open turn was timed. The fixer's repair round is owed in any case and is not
+priced. The whole key costs 1.44 × 51.0 = **73 min per release cycle**.
+
+- **A, the recall clause in step 8 (`R11-RCA-CLASS-OPEN.md` A), re-priced on the
+  round.**
+  - That record expected it to catch 2 of 15 site blocks. Over the round that is
+    43 site blocks × 2/15 = 5.7 blocks, × 51 min = 4.9 h, or **5.4 min per cycle**.
+  - Its standing cost was estimated, not measured, at 2 min per class-closing head.
+    At 11.5 merged PRs per cycle (619 / 54) and an assumed half of them closing a
+    class, that is 11.5 min per cycle.
+  - **Refused at round-end numbers.** The site rate it targets fell by 59% without
+    it, and its estimated cost now exceeds its benefit.
+- **The D12 proposals (`R11-RCA-CLASS-OPEN-AXIS-D12.md`: P-R11-D12-CELL-LEDGER,
+  P-R11-LANG-SUBSET-LINE, P-R11-WRITER-READERS).**
+  - Round-end measure: 32 axis blocks in 14.5 days is 2.2 a day. 22 are `axis d12`.
+    The language-subset line reaches the `language`/`shipped-lang` ones (3 here).
+  - That record already priced these proposals. Their benefit scales with the
+    measured rate (2.2 against its 2.2 axis blocks a day), so its verdicts stand
+    unchanged.
+- **Refused: a generic class-closure probe.** At 1/19 precision it fails the test
+  (`R11-RCA-CLASS-OPEN.md` B). No finding format has gained a per-group handover
+  since then.
+
+## 6. Countermeasure
+
+- **No new countermeasure.** A is withdrawn by the cost test above, as a recorded
+  refusal.
+- **The D12 proposals go to the round-end triage as already filed.** Their
+  measured shadow baseline is this record's 2.2 axis blocks a day, with 22 of 32
+  on `d12`.
+- **Withdrawal test for the triage.** If round 12's axis rate does not fall after
+  the cell ledger lands, the ledger is withdrawn under L6.
+
+## 7. Not established
+
+- Whether the fall in site blocks is the D12 barrier catching the same seams
+  earlier or under another word.
+- The share of merged heads that close a class, which A's standing cost needs.
diff --git a/dev/audit/rca/R11-FRICTION-FIXER-MD.md b/dev/audit/rca/R11-FRICTION-FIXER-MD.md
new file mode 100644
index 0000000000..c67c34dfff
--- /dev/null
+++ b/dev/audit/rca/R11-FRICTION-FIXER-MD.md
@@ -0,0 +1,144 @@
+# R11-FRICTION-FIXER-MD: the friction key `tools/audit/briefs/fixer.md` (#3706)
+
+This is the round-11 round-end friction analysis (card L8), written by the root-cause seat and
+measured at `origin/main` `82fd691f54` on 2026-12-19. Method, windows, cycles and the
+kill-criterion read are in `R11-FRICTION-RED-AT-REVIEW.md` section 0. The evidence is in
+`dev/audit/rca/r11-friction-families/`. The instruments are frozen and policy changes only with
+the owner's approval, so both countermeasures below are proposals.
+
+The family is the friction rule id `tools/audit/briefs/fixer.md` (#3706), together with the
+sibling ids that name the fixer contract and are not folded into it: `fixer`, `fixer-step-N`,
+`fixer-identity`, `fixer-pin-killed` and others. As `R10-RCA-FIXER-MD-KEY.md` section 1.1
+established, `frictionKey` canonicalises `dev/governance/roles/fixer.md` to the old path, so the
+key covers every step of the most-cited contract.
+
+## 1. The count
+
+The key reads `37 / 65` in window A and `9 / 22` in window B, which is 46 PRs and 87 entries
+over the round (`stats-A.txt`, `stats-B.txt`). Measured more widely, every `## Friction` entry
+whose id contains `fixer` comes to 71 PRs and 121 entries (`fixer-friction-A.txt`,
+`fixer-friction-B.txt`, from `friction_dump.mjs`).
+
+`themes.py` assigns each entry its first matching theme:
+
+| theme | PRs | entries |
+|---|---|---|
+| a local `mutation_table.py --pin-killed` run, stopped or skipped | 15 | 19 |
+| brief or dispatch text unclear or contradictory (topics, resume, step refs) | 15 | 17 |
+| seat identity: the brief's standing terms name `tvofi`, the fire pins `hpo-fixer` | 13 | 13 |
+| scoped prepr under `PREPR_SKIP_CLOSURES` (an owner ruling) | 12 | 12 |
+| `mutant_run.py --probe` / LINE_REVERT reads (copy-tree `VACUOUS` rule B, `HAND-OWED`) | 12 | 12 |
+| environment (python, GraphQL refused in a cloud seat) | 5 | 6 |
+| the harness's inline-read guard | 4 | 4 |
+| host time caps | 3 | 3 |
+| no theme (single causes) | | 35 |
+
+## 2. Cause
+
+The key keeps recurring because it is a bucket, which is what `R10-RCA-FIXER-MD-KEY.md` found.
+Two of its themes, however, are single mechanisms that recur.
+
+**Pin-killed: two policy texts disagree.**
+
+- `fixer.md` step 2 (`47a6a69320`, 2026-11-11) says: "The diff's survivors are yours before
+  the handoff; `--pin-killed` is `ci-autofix.md`'s."
+- `ci-autofix.md` line 79 (`8690937111`, 2026-12-05, commit subject "the handoff owes its
+  pins") says: "The handoff runs `--pin-killed` on its own head and the body says `pinned`,
+  never `unmeasured`".
+- The briefs follow the later text. The seats then start the run and stop it:
+  `--pin-killed` baselines every driver in the closure first (`tests/features.py` 1210-1655 s
+  and `tests/entities.py` 1225-1319 s, quoted in #4339, #4353 and #4301), and 32 to 35
+  drivers precede the first mutant.
+- 13 of the 15 PRs merged after 2026-12-05 (`perpr-A.tsv`/`perpr-B.tsv` merge dates).
+  The run lengths the bodies state range from 4 min (a 230 s bound) to 2 h (a session limit).
+  Most fall between 37 and 72 min, so about 1 h is used below as an estimate, not a measured
+  median.
+- Most of these bodies leave the pins to `mutation-autofix`
+  (`.github/workflows/tests.yml:1395`), the lane `fixer.md` step 2 names. #4301 instead pinned
+  by hand over six rounds on the 15 fast drivers, about 11 h of wall clock. `tests / mutation` already refuses a merge with an added
+  site that is neither pinned nor triaged (`ci-autofix.md`, same line).
+
+**Identity: two out-of-tree texts disagree.** The orchestrator's brief templates name
+`git user.name tvofi` in their standing terms. Each seat's fire pins `hpo-fixer`, with the same
+noreply e-mail. In all 13 entries the seat kept `hpo-fixer` and wrote a `contradiction` line.
+`git grep "user.name tvofi"` over `tools/`, `.claude/` and `dev/governance/` prints nothing, so
+the contradiction lives entirely outside the tree.
+
+**The rest.** The scoped-prepr theme is the recorded cost of an owner ruling (triage
+s6-batch194 P616) and is dismissed in each body for that reason. The probe theme splits into
+two parts. The first is a copy-tree probe whose killing check runs `git` and so reads
+`VACUOUS rule B` (#4319, #4339; `--in-place` measured at about 3x). The second is
+`HAND-OWED` on `tests/` and `dev/` lines, which `fixer.md` step 2 already covers. The
+inline-read guard is a harness setting outside the repository.
+
+## 3. Process state
+
+- **Pin-killed: (c).** Both rules exist, and the seats followed the later one: each started
+  the run. The run does not produce its result, a pin at the handoff, on a seat host within a
+  session's limits. The clause also duplicates a CI lane that does produce it. The fix is not
+  firmer wording but a choice between the two texts.
+- **Identity: (c), outside the tree.** The templates are followed and contradict the fire. No
+  tracked process is involved.
+- **The bucket: no process defect.** The same finding as `R10-RCA-FIXER-MD-KEY.md` section 2
+  holds: with the two themes above removed, the key still exceeds 3 in both windows, spread
+  over causes that do not recur.
+
+## 4. How far the class reaches
+
+- **The same clause under other keys.** `.claude/rules/ci-autofix.md` reads 6 / 7 in A and
+  4 / 6 in B. In #4339, #4301 and others it is the same stopped run, filed under the other
+  file's name. `fixer-pin-killed`, `pin-killed`, `fixer-brief-pin-killed`,
+  `mergemain-pin-killed` and similar are the same cause under per-seat ids (`stats-A.txt`,
+  friction rows).
+- **The local remedy text says the same.** `tests/closure.py`'s `_AUTOFIX_REMEDY` for
+  `mutation-autofix` says to pin the sites yourself with the same command. That is the remedy
+  for a red lane, not a handoff duty, and it is consistent with step 2.
+
+## 5. Cost test
+
+**Pin-killed.**
+
+- Defect: 15 PRs over 54 cycles is 0.28 per cycle. At an estimated 1 h of a stopped run
+  each, that is about 17 min per release cycle. All 15 recurred while the clause stood.
+- Countermeasure, delete rung: drop the handoff clause from `ci-autofix.md` line 79 and keep
+  `fixer.md` step 2's assignment.
+  - Standing cost: negative. It removes runs.
+  - Induced work: one policy line and its `.claude`/`.cursor` mirrors from
+    `rules_sync.mjs`. The `tests/entities.py` arm that `8690937111` added checks the
+    `max_unpinned_sites` cap, not the sentence. `git grep` over `tests/` and `tools/` finds no
+    check that reads the handoff sentence.
+  - The invariant the clause aimed at holds without it: `tests / mutation` refuses an
+    unpinned, untriaged added site at merge.
+- Verdict: passes.
+
+**Identity.**
+
+- Defect: 13 contradiction lines, about 1 min each to write. That is 13 min over the round,
+  or 0.2 min per cycle.
+- Countermeasure: the template's standing terms name `hpo-fixer`, as each fire does. This is a
+  zero-cost edit outside the tree.
+- Verdict: passes trivially, but it is not a repository change. It is recorded for the
+  orchestrator's templates.
+
+**Refused: splitting the key.** `R10-RCA-FIXER-MD-KEY.md`'s refusal holds. By theme, eight
+groups clear 3 PRs, so a per-step key would still fire.
+
+**Refused: the copy-tree probe falling back to `--in-place`** when a killing check runs
+`git`. There are two PRs, and no cost side was measured beyond the stated 3x. Recorded as LOG.
+
+## 6. Countermeasure
+
+- **P-R11-FRICTION-PIN-KILLED-CLAUSE**, a policy proposal for the owner. It addresses state
+  (c) by deleting the `ci-autofix.md` handoff clause that contradicts `fixer.md` step 2. It
+  is drafted here and not landed: policy changes only on the owner's approving review.
+- **For the orchestrator's brief templates (outside the tree):**
+  - pin `hpo-fixer` in the standing terms;
+  - drop "run `--pin-killed` before the handoff" from the merge-main and batch terms once the
+    proposal lands.
+- **Refusals recorded:** the key split, and the probe fallback.
+
+## 7. Not established
+
+- The seat time of the 35 entries with no theme. They were read, and none recurs.
+- Whether a governance check outside `tests/` and `tools/` (for example the policy-docs
+  sentence caps) reads line 79. The builder runs `policy_lint.mjs` on the edited rule.
diff --git a/dev/audit/rca/R11-FRICTION-HEAD-MOVED.md b/dev/audit/rca/R11-FRICTION-HEAD-MOVED.md
new file mode 100644
index 0000000000..a9798298f3
--- /dev/null
+++ b/dev/audit/rca/R11-FRICTION-HEAD-MOVED.md
@@ -0,0 +1,143 @@
+# R11-FRICTION-HEAD-MOVED: re-verifications after a `merge` verdict (#3961)
+
+This is the round-11 round-end friction analysis (card L8), written by the root-cause seat and
+measured at `origin/main` `82fd691f54` on 2026-12-19. Method, windows, cycles and the
+kill-criterion read are in `R11-FRICTION-RED-AT-REVIEW.md` section 0. Evidence is in
+`dev/audit/rca/r11-friction-families/`. Instruments are frozen.
+
+The family is the `--stats` rework arm, `head-moved (rework)`: a parsable verdict
+after a `merge` verdict, at a different head. #3961 carries the owner's
+2026-11-29 disposition, "deferred to the round-11 round-end proposal triage ...
+Re-measured there". This record is that re-measurement. It follows
+`R10-RCA-HEADMOVED.md`.
+
+## 1. The count
+
+Window A: `87 / 147 head-moved (rework)` (`stats-A.txt`). Window B: none (`STATS
+ROUNDS ... 0 re-verified a head that moved after a merge`). That is 147
+re-verifications over the round, 2.72 per release cycle. From the `merge` verdict to
+the re-verification the median gap is 686 min (n 147, `agg.txt`). The gap is not the
+cost; it is the time the head waited.
+
+The verdict word of the re-verification: 104 `merge` and 43 blocked
+(`rework.txt`).
+
+## 2. What moved the head
+
+`rework_delta.py` classified each first-parent commit between the two heads:
+
+- a merge whose second parent is on `origin/main`;
+- another merge;
+- a `ci:` or bot commit;
+- a `record:` commit;
+- anything else.
+
+All 147 heads are in the local object store.
+
+| commits in the delta | pairs | re-verification `merge` | blocked |
+|---|---|---|---|
+| merges of `main` only | 107 | 78 | 29 |
+| merges of `main` and bot commits | 25 | 15 | 10 |
+| an own commit or record with the above | 10 | 6 | 4 |
+| bot commits only | 2 | 2 | 0 |
+| not a descendant (history rewritten) | 3 | 3 | 0 |
+
+142 of the 147 deltas contain a merge of `main`. The 29 blocks after a main-only
+move break down as:
+
+- 16 reds: `introduced-red` 4, `ci-red` 4, `tests-red` 2, and one each of
+  `test-red`, `required-red`, `inherited-red`, `golden-stale`, `tests-frozen` and
+  `test-freeze`;
+- 6 conflicts or resolutions: `main-conflict` 2, `merge-resolution` 2,
+  `merge-conflict` 1 and `conflict` 1;
+- 6 judgement blocks: `mutation-vacuous` 3, `class-open`, `harness` and
+  `carry-missing`;
+- 1 `head-moved`.
+
+## 3. Cause
+
+**The re-review after a main merge is a detector, and most of what it detects is
+red CI.** 27% of main-only moves (29 / 107) were blocked by their re-review. 16 of
+those blocks are reds that the merge brought in, which is the registered class
+`N-postreview-merge-red` (open, no barrier). The other 78 re-verifications returned
+`merge` after a reviewer turn.
+
+**The carry exists and its answer at dispatch time is unknown.**
+`orchestrator.md` sections 7 and 11 provide a carry with no reviewer turn
+(`app_approve.sh --carry`, `review_carry.py`). Its predicate is a commit range, and
+it carries a merge that is git's own automatic merge of its parents, or a branch
+patch equal at both heads (L6). Two replays failed:
+
+- **Replayed today** (`carry_replay.sh`): today's `origin/main` contains every
+  merged PR, so each range is empty. That replay reads `CARRY` for 141 of 147,
+  which is the trap.
+- **Replayed with `--main` at the time of each re-verification:** all 147 read
+  `FRESH-REVIEW`. The reason is `... on a head that is no branch tip of origin`
+  (`carry-replay.txt`, and #3622 `7b687a4819..b0f13c832f` run by hand). The
+  predicate requires a live branch tip, and the merged branches are deleted.
+
+Neither replay is evidence. Why the 78 main-only, `merge`-returning moves went to
+a reviewer and not to a carry is **not established**.
+
+**File-disjointness, measured (orchestrator.md section 11's clause,
+`R10-RCA-HEADMOVED.md` CM-3).** For each main-only move, `rework_overlap.py`
+compares the files that each main merge's branch side and main side touched since
+their merge base (`rework-overlap.txt`):
+
+- 90 of 107 overlap: 67 `merge`, 23 blocked.
+- 17 are disjoint: 11 `merge`, 6 blocked.
+
+The blocks among the disjoint moves are `ci-red` 2, `introduced-red` 2,
+`golden-stale` and `mutation-vacuous`.
+
+## 4. Process state
+
+- **(c)**, as in `R9-RCA-1990` and `R10-RCA-HEADMOVED.md`. The rework arm counts
+  sanctioned re-verifications. On every active window it reaches far over its
+  threshold of 3, and that rule is the owner's open decision (R9-RCA-1990 CM-3).
+- **The detection half is not a defect.** The re-review catches
+  `N-postreview-merge-red` instances that no local instrument grades. That class
+  has no barrier, so the reviewer turn is currently its detector.
+
+## 5. Cost test
+
+The reviewer turn's median is 51.0 min, measured on the round's red-family
+dispatches (`R11-FRICTION-RED-AT-REVIEW.md` section 2). That is the basis used,
+since rework turns were not timed separately. All rework turns cost 147 × 51.0 min
+= 125 h over the round, **139 min per release cycle**.
+
+- **Refused: a carry on file-disjointness.**
+  - It reaches 17 of 107 main-only moves.
+  - It would skip 11 turns, 9.4 h over the round, or 10 min per cycle.
+  - It would pass 6 heads that the review blocked. 4 of them are reds, and 2 of
+    those are `introduced-red`, which is a non-required job, so the merge gate
+    would not stop them.
+- **Proposed: record the carry's answer at every reviewer dispatch, shadow only.**
+  - What it does: `bus.sh dispatch` would run `review_carry.py --verdict-only
+    <last merge-verdict head> <head>` and append the answer to the dispatch ledger.
+    It changes no routing.
+  - Benefit: it establishes what section 3 could not. Upper bound: the 78
+    main-only turns that returned `merge`, 74 min per cycle, if all would have
+    carried.
+  - Standing cost: 147 replays took 77 s wall at 6 in parallel, about 3 s each.
+    At 28.7 dispatches per cycle that is about 86 s per cycle.
+  - Verdict: passes as a measurement. Whether a CARRY answer should then route the
+    head to the mechanical turn is triage's question after one week of shadow
+    rows.
+- **Not proposed: a barrier for `N-postreview-merge-red`.** It is out of this
+  family's scope. The 16 reds are priced in `R11-FRICTION-RED-AT-REVIEW.md`
+  (CM-1 reaches the in-flight half).
+
+## 6. Countermeasure
+
+- **P-R11-FRICTION-CARRY-SHADOW.** Log `review_carry.py`'s answer per reviewer
+  dispatch, on the narrow rung: an existing predicate is read at an existing step.
+  It adds no new refusal and makes no routing change.
+- **Refusal recorded:** the file-disjointness carry fails the cost test (section 5).
+
+## 7. Not established
+
+- Why the 78 main-only, `merge`-returning re-verifications were dispatched to a
+  reviewer. A post-hoc replay cannot answer it (section 3).
+- The reviewer time of a delta re-review against a full review. One median
+  (51.0 min) is used for both.
diff --git a/dev/audit/rca/R11-FRICTION-MUTATION.md b/dev/audit/rca/R11-FRICTION-MUTATION.md
new file mode 100644
index 0000000000..dbfdd04123
--- /dev/null
+++ b/dev/audit/rca/R11-FRICTION-MUTATION.md
@@ -0,0 +1,128 @@
+# R11-FRICTION-MUTATION: fix reviews blocked `mutation-vacuous` (#3314)
+
+This is the round-11 round-end friction analysis (card L8), written by the root-cause seat, measured
+at `origin/main` `82fd691f54` on 2026-12-19. The method, the windows (A, B, 54 release cycles at a
+mean of 15.2 h) and the kill-criterion read (not met) are in `R11-FRICTION-RED-AT-REVIEW.md`
+section 0. Evidence is in `dev/audit/rca/r11-friction-families/`. Instruments are frozen, so this
+countermeasure is a proposal.
+
+The family is `policy_lint.mjs`'s declared `mutation` family. Its exact key
+`mutation-vacuous` (#3314) carries almost all of the family's volume. This record
+follows `R11-RCA-MUTATION-VACUOUS.md` (2026-11-22), which priced and proposed rules
+A and B and the LINE_REVERT operator. All three landed:
+
+- `0e5d03b837` (2026-12-03): `prepr` 7d `unpinned_line` rules A and B.
+- `b6b90431ea` (2026-12-02): `mutant_run.py` LINE_REVERT, the changed-first order
+  and the vacuity probe.
+
+This record therefore also serves as their L6 probation read.
+
+## 1. The count
+
+- In window A, `mutation-vacuous` is 58 PRs / 79 entries.
+- The family row reads `3 / 4 mutation (family) (of 67; mutation-vacuous,
+  mutation-survivor file their own)`, and `mutation-survivor` adds 7 / 7.
+- Window B adds `mutation-vacuous` 3 / 3, `mutation-survivor` 1 / 1 and a family
+  row of 1 / 1 (`stats-A.txt`, `stats-B.txt`).
+- Over the round there are 82 `mutation-vacuous` blocks, which is 1.52 per release
+  cycle. From block to next verdict the median is 457 min and the mean 946 min
+  (n 78, `agg.txt`).
+
+**Before and after the countermeasures landed (split at 2026-12-03):**
+
+| | before | after |
+|---|---|---|
+| `mutation-vacuous` entries per 100 `merge` verdicts | 12.6 (46 / 365) | 12.2 (36 / 295) |
+| verdict-carrying PRs blocked at least once | 12.7% (35 / 276) | 10.5% (26 / 247) |
+
+The per-verdict rate did not move. The per-PR share fell by about a sixth.
+
+## 2. Cause: what the 36 post-landing blocks name
+
+These are the first lines of the 36 blocks dated 2026-12-03 or later, read one by one:
+
+| what survives | blocks | PRs |
+|---|---|---|
+| a guard, flag or branch of a named `tools/` instrument survives its own self-test (`record_beat.py`, `merge_train.py`, `ci_predict.py`, `churn_guard.py`, `corpus_mirror.py`) | 8 | #4079 (2), #4103, #4111, #4127 (2), #4193 (2) |
+| a product line's argument, keyword, conjunct, clamp or catalog entry, reverted or deleted by hand, survives the closure's drivers | 14 | #4013 (2), #4104 (2), #4175 (2), #4192, #4200, #4202, #4203, #4223 (2), #4271, #4349 |
+| a LINE_REVERT site has no result recorded in the body (prototype `vacuous_probe` rule C) | 5 | #4106, #4159 (2), #4170, #4297 |
+| mutant labels only, no file named (`M3 M8 M10`, `disposeconflict`, `B-band-all, ...`) | 9 | #4071, #4079, #4099 (2), #4130, #4169, #4177, #4261, #4317 |
+
+Two causes remain:
+
+- **Tools population (8 of 36, more among the label-only blocks).** `mutation-autofix` mutates `custom_components/`
+  only. A `tools/` site gets no driver-backed pin, and the fixer's `MUTANT_CMD` draws
+  only the first 40 mutants of added lines (`fixer.md` step 2). The reviewer's
+  hand mutants on guards and flags are outside both. This is `R10-RCA-MUTATION-VACUOUS.md`'s
+  population T, unchanged.
+- **Operator reach (14 of 36).** This is the round-11 record's main cause, and it
+  is unchanged. The generated operators do not undo the argument, keyword,
+  conjunct or table edits that the reviewer's step 1 undoes. LINE_REVERT reaches a
+  1:1-modified line only. Whether it drew any of these 14 was not read here,
+  because the bodies' LINE_REVERT results were not joined to the blocks.
+- **Rule C (5 of 36)** is the one cause that an existing, static check could have
+  shown before the handoff. The round-11 record deferred it pending a `fixer.md`
+  step 2 sentence. The 12-03 step 2 rewrite (`2755d90698`, "the mutation proof is
+  the fix's own revert, probed") does not name it. The in-tree probe's
+  `ADVISORY ... rule C` (`mutant_run.py:98`) is a different rule, the
+  neighbour-kill advisory.
+
+## 3. Process state
+
+**(c)**, as in the round-11 record. The mutation proof is run, and every printed
+survivor is disposed. The proof's unit, generated operators over the diff's added
+lines, still does not reach what the reviewer undoes. Rules A and B removed their
+own shapes: no post-landing block is a "deleted while present" or an
+"autofix-pinned equivalent" claim. The rate per verdict did not fall, because
+those shapes were a minority, as that record's section 2 table already showed.
+
+## 4. How far the class reaches
+
+The same unit gap, where a rule is run but its universe is not tested, is
+`class-open`'s (`R11-FRICTION-CLASS-OPEN.md` section 4). `mutation-survivor`
+(8 entries over the round) is the same obligation under the word for a printed
+survivor left undisposed.
+
+## 5. Cost test
+
+The cost of each block is at least one more reviewer turn: median 51.0 min,
+measured on the round's red-family dispatches. That is the basis used here, since
+no mutation turn was timed. The key costs 1.52 × 51.0 = **78 min per release
+cycle**.
+
+- **Rule C in `prepr` 7d `unpinned_line`, beside rules A and B.**
+  - What it does: a body that names no result for a 1:1-modified line which
+    LINE_REVERT draws prints the line, at the fixer's prepr.
+  - Benefit: 5 blocks in the 16.5 days since landing, against 34 cycles. That is
+    0.15 per cycle × 51 min = **7.5 min per cycle**.
+  - Standing cost: rules A and B measured 1.6 s a run (`R11-RCA-MUTATION-VACUOUS.md`
+    section 5). Rule C reads the same body and the same `mutant_run.py --list`
+    output, so the estimate is the same 1.6 s. At about 26 heads per cycle (that
+    record's 45 heads per 26.6 h, scaled to 15.2 h), that is about 42 s per cycle.
+  - Verdict: passes.
+- **Refused: a mutation lane for `tools/`.** No driver set exists. Each instrument's
+  self-test is its own harness, and building one per instrument is the
+  instrument-freeze work that L5 triages by instrument. Benefit ceiling:
+  8 named-instrument blocks in the 34 post-landing cycles, which is 0.24 per cycle ×
+  51 = 12 min per cycle, plus whatever share of the 9 label-only blocks are `tools/`.
+  No cost side was measured, so no proposal is made.
+- **Refused: more operators (argument, keyword, conjunct).** This repeats the
+  round-11 record's refusal. No cost side was measured. The one operator that was
+  built, LINE_REVERT, left the per-verdict rate unchanged (section 1), so its
+  benefit cannot be used to price the next operator.
+
+## 6. Countermeasure
+
+- **P-R11-FRICTION-MUTATION-RULE-C**, for the round-end triage, on the narrow rung:
+  an existing static step (`prepr` 7d) reads one more body-against-head line. It
+  adds no new refusal, and `unpinned_line`'s advisory status is unchanged.
+- **Demonstration owed by the builder.** It must fire on #4159 at the head its
+  2026-12-10 block names (`coordinator.py:4661`, `:8995`), and stay silent at the
+  repaired head.
+- **Null control.** Silence on the last 20 merged PRs with a mutation proof.
+
+## 7. Not established
+
+- Which of the 9 label-only blocks belong to the tools population or to operator
+  reach.
+- The mutation family's own residual rows (4 entries) were not read one by one.
diff --git a/dev/audit/rca/R11-FRICTION-RED-AT-REVIEW.md b/dev/audit/rca/R11-FRICTION-RED-AT-REVIEW.md
new file mode 100644
index 0000000000..fc7c4c236d
--- /dev/null
+++ b/dev/audit/rca/R11-FRICTION-RED-AT-REVIEW.md
@@ -0,0 +1,186 @@
+# R11-FRICTION-RED-AT-REVIEW: reviewers return a red check as a block (#3922, #3656, #3637)
+
+Round-11 round-end friction analysis (loop card L8: machinery friction is analysed
+once per family at round end). Root-cause seat (`dev/governance/roles/root-cause.md`),
+measured at `origin/main` `82fd691f54` on 2026-12-19. It changes no file under
+`tools/`, `tests/`, `.github/` or the policy set. The instrument freeze is in force,
+so each countermeasure below is a proposal for the round-end triage. Nothing is built.
+
+Family: the three verdict keys `tests-red` (#3922), `ci-red` (#3656) and
+`introduced-red` (#3637), plus nine rarer spellings of the same block (section 1).
+In each, a fix reviewer returns `blocked` because a check at the head is red.
+
+## 0. Method and windows (shared by the six R11-FRICTION records)
+
+- **Instrument.** `node tools/policy/policy_lint.mjs --stats --since <tag>`, with
+  `--window-cache`. The cache's per-PR reads come from `fetch_cache.py`, which calls
+  the same three endpoints as `fetchWindow`, in parallel.
+- **Window A** is `v10.0.0..3a8d14d2e8` (`v10.4.10^1`): 565 merged PRs, 42 release
+  cycles, 29.7 days. A window that contains the `v10.4.10` stamp commit cannot be
+  measured at `82fd691f54`. The stamp's subject names `#4291`, the enumeration
+  refuses with `merge commit 62a4f29 names #4291 ... differs`, and every
+  `--since` before `v10.4.10` prints no histogram (`stats-v10.4.5`). Window A was
+  therefore measured in a clone whose `origin/main` was set to `v10.4.10^1`.
+- **Window B** is `v10.4.10..82fd691f54`: 54 merged PRs, 12 release cycles, 4.5 days.
+- **Release cycle.** Round 11 spans 54 cycles from `v10.0.0` to `v10.4.22`, with a
+  mean of 15.2 h. "Per cycle" below is the round total divided by 54.
+- **Evidence** is under `dev/audit/rca/r11-friction-families/`:
+  - `stats-A.txt` and `stats-B.txt`: the instrument's outputs.
+  - `perpr-A.tsv` and `perpr-B.tsv` (from `analyze.mjs`): each merged PR's parsable
+    verdicts with time, word and head, and its friction keys as `statsHistogram`
+    keys them.
+  - `agg.txt` (from `aggregate.py`): per-word counts split at 2026-12-03.
+  - `red-timing.txt` (from `red_timing.py`): dispatch time against check runs.
+  - `head-kind.txt` (from `head_kind.py`): what made each blocked head.
+- **Kill criterion (L7).** At `82fd691f54`,
+  `python3 tools/audit/seat/loop_ledger.py --dir dev/programme/rosters` reads round
+  11 as `loop unread (4 of 4 owing groups unrecorded ...)` and
+  `hotfix share 9 of 109 merged (8%)`, with weeks `unread`. An unread week counts
+  for neither arm, so the criterion is not met and countermeasures may be proposed
+  (`loop_ledger_dir.txt`). The `--roster-ref` read prints `loop_ledger unread (no
+  wave-r<N>-groups.json roster)`.
+
+## 1. The count
+
+Window A, `stats-A.txt` (PRs / entries): `ci-red` 41 / 56, `introduced-red` 17 / 21,
+`tests-red` 13 / 14, `test-red` 6 / 6. Two-entry spellings: `red-check`, `red-head`,
+`ci-red-inherited`, `code-red` and `required-red`. One-entry spellings:
+`inherited-red`, `self-test-red` and `ci-unread`. Window B holds none of them.
+
+The family totals **114 blocked verdicts** (`red_timing.py`, `ITEMS 114`), which is
+**2.11 per release cycle**.
+
+Split at 2026-12-03, the day `P-R11-CIRED-INHERITED` landed (`78bd021648`), per 100
+`merge` verdicts (`agg.txt` word rows, by verdict time):
+
+- `ci-red`: 9.3 before, 7.5 after.
+- `introduced-red`: 3.8 before, 2.4 after.
+- `tests-red`: 2.5 before, 1.7 after.
+
+The bot's below-threshold comments on the three issues since 2026-12-14 read
+`no pull request at all` for each tag window (`gh issue view <n> --json comments`).
+
+## 2. Cause
+
+**When each red concluded, against the reviewer's dispatch.** For every one of the
+114 blocks, the verdict's `bus-nonce:` line was matched to its row in the bus
+dispatch ledger (out of tree; columns: pr, head, seat, nonce, time). The head's
+failing check runs were then read with
+`gh api repos/.../commits/<head>/check-runs`. Three reds a dispatch is not meant to
+hold on were excluded: `tests / nightly-status` (it grades `main`),
+`budget-raise-gate` (a raise waiting for the owner) and the `gate` umbrella.
+
+| class | blocks | what it means |
+|---|---|---|
+| in-flight | 65 | the first owed failure concluded after the dispatch, median 22.8 min after it (p75 33.1) |
+| known-red, `tests / mutation` | 17 | a mutation red had concluded before the dispatch |
+| known-red, another unit | 18 | `tests / fast` 9, `governance / instrument-self-tests` 3, `tests / replay` 2, `tests / nightly-ha` 2, `tests / closures` 1, `pr-contract` 1 |
+| no failed run | 14 | no failing check run at the head (11 of them `ci-red`) |
+
+From dispatch to verdict, a reviewer spent a median of **51.0 min** (mean 77.3,
+n 114) on a head that CI had shown red, or was about to show red.
+
+**Null control on the main-merge hypothesis.** Two mid-round records found the reds
+on heads made by a merge of `main`: 4 of 5 in `r11-tests-red-at-review.md` and 5 of 7
+in `R11-CIRED-INHERITED.md`. Over the round that does not separate the family:
+
+- 65% of red-family blocked heads are merges of `main`.
+- 63% of the 660 heads that received a `merge` verdict are merges of `main`
+  (`head-kind.txt`).
+
+The pipeline merges `main` into most heads before review, so a main-merge head is
+the base rate, not the cause.
+
+The cause has two parts:
+
+1. **Dispatch runs in parallel with CI by design.** 57% of the blocks are reviews
+   dispatched while the failing unit was still running. Nothing in the reviewer's
+   session watches for the unit's conclusion, so the review runs its full length
+   (median 51 min) to report what CI reported a median 22.8 min after dispatch.
+2. **The dispatch gate's unit omits some concluded reds.** The 18 known-red,
+   non-mutation blocks reached a reviewer after their red had concluded.
+   `r11-tests-red-at-review.md` section 7 found the reviewability read passing
+   `required` where it should pass `gating_names(required)`. Its proposal,
+   `P-R11-DISPATCH-UNIT-REDS`, is not in the tree: `git grep -n unit_reds` prints
+   nothing at `82fd691f54`.
+
+The 17 known-red mutation blocks are not a gate defect. A `tests / mutation` red can
+be answered at review by a `mutation-autofix` pin, and holding the dispatch on it
+fired on 1 of 20 healthy heads (`r11-tests-red-at-review.md` section 6, the
+`--mutation-arm` variant).
+
+## 3. Process state
+
+- **Part 1: (c).** The process is the review dispatch with the C8 hold on cheap
+  checks. It exists and it was followed: every one of the 65 dispatches has a
+  ledger row and a nonce. It did not produce the intended result: a review is spent
+  on a red head because the review's unit is "read the head", not "read the head
+  until an owed unit concludes".
+- **Part 2: (c).** The K15 (d) reviewability read existed and ran. Its unit is the
+  wrong set of checks (`required`, not `gating_names(required)`).
+  `P-R11-CIRED-INHERITED` repaired the inherited half on 2026-12-03, and the
+  known-red, non-mutation count fell from 12 before that date to 6 after it
+  (`red-timing.txt` by dispatch date).
+- **Not (b).** No block shows a dispatch that skipped the gate.
+
+## 4. How far the class reaches
+
+- **Untaught spellings.** The nine rare spellings and two of the three keys
+  (`tests-red`, `introduced-red`) are not in `VERDICT_CLASSES`. `bus.sh`'s
+  three-round rule therefore counts them as judgement rounds. That routing effect is
+  analysed in `R11-FRICTION-UNTAUGHT.md`.
+- **Rework.** 16 of the 29 blocks that followed a `main`-only head move are reds of
+  this family (`R11-FRICTION-HEAD-MOVED.md`). The re-review after a main merge acts
+  as a detector for the registered class `N-postreview-merge-red`.
+- **Registered class.** `introduced-red` blocks are `R10-SELFTEST-RED-INTRODUCED`'s
+  barrier working (`merge_train.introduced_at` through `review_packet.py`). They are
+  friction at the barrier, not instances of the class, which is a merge of such a
+  red.
+
+## 5. Cost test
+
+`cost(countermeasure, recurring) < cost(defect) x P(recurrence)`, in wall-clock per
+release cycle. The defect is 2.11 blocks per cycle × 51.0 min, which is
+**108 min per cycle**.
+
+- **CM-1: the review returns early when an owed unit concludes red (part 1).** The
+  reviewer seat polls the head's check runs and, once an owed unit concludes red,
+  posts the mechanical `ci-red` block with that unit named. It then stops.
+  - Benefit: 65 in-flight blocks / 54 cycles × (51.0 − 22.8) min = **34 min per
+    cycle**.
+  - Standing cost: the poll runs beside the review and adds no latency. Its price is
+    API reads: about 10 per review at a 5-min interval, 287 per cycle at 28.7
+    dispatches per cycle (1552 dispatches in the round, from the ledger). One
+    check-runs read took 1.08 s in `r11-tests-red-at-review.md` and 8.1 s on this
+    host today.
+  - Verdict: passes on latency. The API budget needs the shadow run first.
+- **CM-2: `P-R11-DISPATCH-UNIT-REDS`, the dispatch read judging
+  `gating_names(required)` (part 2).**
+  - Benefit: 18 blocks / 54 cycles × 51.0 min = **17 min per cycle**.
+  - Standing cost: 1.08 s per dispatch (measured in that record), 31 s per cycle.
+  - Verdict: passes.
+- **Refused: hold every dispatch until the owed units conclude.** It would add up
+  to the median 22.8 min to each of 28.7 dispatches per cycle, which is up to
+  654 min per cycle of lead time against a 108-min defect.
+
+## 6. Countermeasure (proposals for the round-end triage)
+
+- **P-R11-FRICTION-REVIEW-EARLY-RED** (CM-1), on the self-repair rung.
+  - Delete is not possible: the parallel dispatch is what keeps review off the
+    critical path.
+  - The existing route is reused: a block of the taught mechanical class `ci-red`,
+    which `bus.sh` dispatches without a re-cut.
+  - It is a watcher in the reviewer seat's harness, not a new refusal.
+  - Shadow first: log what the poll would have posted on 20 dispatches, then show
+    it fires on an in-flight red head from this record (`red-timing.txt` lists 65)
+    and stays silent on a head that goes green.
+- **P-R11-DISPATCH-UNIT-REDS** (CM-2) is carried as already proposed, with this
+  round's count (18).
+- **Neither changes the merge decision.** `required` still gates the merge.
+
+## 7. Not established
+
+- The 14 `no failed run` blocks: whether those reviewers read a cancelled or absent
+  run, or a local run.
+- The seat time of the fixer round after each block. Only the reviewer's
+  dispatch-to-verdict time is priced, which favours building nothing.
diff --git a/dev/audit/rca/R11-FRICTION-UNTAUGHT.md b/dev/audit/rca/R11-FRICTION-UNTAUGHT.md
new file mode 100644
index 0000000000..22d5149f96
--- /dev/null
+++ b/dev/audit/rca/R11-FRICTION-UNTAUGHT.md
@@ -0,0 +1,153 @@
+# R11-FRICTION-UNTAUGHT: block words no reader closes (#3369)
+
+This is the round-11 round-end friction analysis (card L8), written by the root-cause seat and
+measured at `origin/main` `82fd691f54` on 2026-12-19. The method, windows, cycles and the
+kill-criterion read are in `R11-FRICTION-RED-AT-REVIEW.md` section 0. Evidence is in
+`dev/audit/rca/r11-friction-families/`. Instruments are frozen, so the countermeasure is a
+proposal.
+
+The family is `policy_lint.mjs`'s derived `other (untaught)` family. It is every
+verdict word that `VERDICT_CLASSES` in `.claude/workflows/web-fix-wave.js` does not
+teach (#3369). This record follows `R10-RCA-OTHER-UNTAUGHT.md` and
+`R11-CARRY-UNTAUGHT-KEYING.md`. Both refused to teach words, on the grounds that the
+cost was counting noise only. That premise does not hold: this record measures a
+routing effect.
+
+## 1. The count
+
+In window A the family row reads `37 / 46 other (untaught) (family) (of 98;
+tests-red, introduced-red, main-conflict, code-defect, test-red, merge-conflict,
+mutation-survivor, test-gap file their own)`. Window B adds `3 / 5`
+(`stats-A.txt`, `stats-B.txt`). Of the round's untaught entries, by spelling:
+
+| what the block reports | entries | spellings (entries) |
+|---|---|---|
+| a red check | 58 | `introduced-red` 21, `tests-red` 14, `test-red` 6, `red-check` 3, `red-head` 3, `ci-red-inherited` 3, `code-red` 3, `required-red` 2, `inherited-red`, `self-test-red`, `ci-unread` |
+| a conflict at a merge of `main` | 17 | `merge-conflict` 10, `main-conflict` 4, `merge-resolution` 3 |
+| a defect in the fixed code | at least 14 | `code-defect` 8, `regression` 2, `bug` 2, `defect`, `fix-incomplete`, and more singletons |
+| a missing test | at least 9 | `test-gap` 4, `tests-gap` 3, `tests-unpinned` 2 |
+
+Every red spelling has a taught sibling, `ci-red`, and every conflict spelling has
+`conflict`. Of the code-defect spellings, only `product-tradeoff-regression`
+is taught.
+
+## 2. Cause
+
+**An instrument writes a word the vocabulary does not hold.**
+`tools/audit/seat/review_packet.py` prefixes its refusal `introduced-red:` (lines
+809-818: `introduced-red: INTRODUCED <step>: a step of the non-required
+instrument-self-tests job red at ...`). The reviewer copies it into the verdict's
+class position. `introduced-red` is absent from `VERDICT_CLASSES`, so:
+
+- `parseVerdict` routes it to `other`;
+- the histogram keys it raw (#3637);
+- `bus.sh`'s `MECHANICAL_CLASSES` lacks it.
+
+The same holds for every red and conflict spelling.
+
+**The readers hold four vocabularies.**
+
+- `VERDICT_CLASSES` (the wave and the histogram).
+- `MECHANICAL_CLASSES` in `tools/audit/seat/bus.sh:723` (the three-round rule).
+- `REAL_CATCH` and `REAL_EXTRA` in `tools/audit/seat/review_strength.py:120-128`.
+  `REAL_EXTRA` holds `tests-red` and `red-at-head`, which `VERDICT_CLASSES` does
+  not.
+- The derived family.
+
+Nothing refuses or folds an unknown word at post time. `VERDICT_RE`
+(`web-fix-wave.js:307`) accepts any `[a-z][a-z0-9-]*` in the class position.
+
+**The effect is routing, measured.** `three_rounds` in `bus.sh` dispatches past
+three blocked rounds only when the latest block's class is mechanical
+(`mechanical_block`). Otherwise it needs a `## Re-cut` body or `--past-three
+<reason>`. Over the round, the counts are:
+
+- 75 blocks carried an untaught mechanical spelling (a red or conflict word from
+  the table), on 54 PRs.
+- 27 of them were a PR's third or later blocked round and were followed by
+  another dispatch. Each of those dispatches needed a re-cut or an override,
+  where the taught word would have needed neither.
+- The bus's `past-three` ledger (out of tree) holds 173 `--past-three` overrides
+  dated within round 11, on 62 PRs. Its reasons are free text, and 150 of them
+  match `red|main|merge|pin|mechanical|conflict|re-record|absorb|bot`.
+
+## 3. Process state
+
+**(c), an instance of the registered class `N-vocabulary-drift`** ("a record's
+writer holds one vocabulary and its reader holds another, so the writer accepts a
+word no read can close"). That class is `barriered`. Its barrier is
+`roster_lib.py`'s one registry, which `roster_edit` refuses against. The barrier's
+unit is the roster's stage and size words. Verdict class words have no registry:
+
+- the wave's literal is read by `policy_lint.mjs` and `review_strength.py`;
+- `bus.sh` keeps its own subset. Its self-test checks that the subset equals
+  `fixer.md`'s paragraph and that each word is in `VERDICT_CLASSES`
+  (`bus.sh:2429-2440`). It checks words the readers hold, never the words a writer
+  emits;
+- `review_packet.py` writes a word none of them hold.
+
+The barrier existed. Its unit did not reach this record type (`root-cause.md`
+section 2), so the countermeasure extends the unit.
+
+## 4. How far the class reaches
+
+- `review_strength.py`'s `REAL_EXTRA` scores `tests-red` as a real catch, but the
+  histogram counts it as untaught friction. One verdict therefore gets two
+  readings.
+- Every check between the vocabularies compares one reader's list with another's.
+  None scans what a writer emits, so `review_packet.py`'s prefix passed every one
+  of them.
+- `R11-FRICTION-RED-AT-REVIEW.md` section 4 and `R11-FRICTION-HEAD-MOVED.md`
+  section 2 both carry untaught red spellings in their counts.
+
+## 5. Cost test
+
+- **Defect.** 27 dispatches each needed a re-cut or a `--past-three` decision. That
+  cost was not timed. At an estimated 5 min of orchestrator or relay time each (a
+  reason line, plus reading the verdict log), it is 2.3 h over the round, or
+  2.5 min per release cycle. This is a lower bound: it excludes any re-cut body
+  that was written, and the delay before the override.
+- **Countermeasure, rungs in order:**
+  - **Delete:** not possible. The three-round rule is the re-cut barrier for
+    judgement classes.
+  - **Self-repair (proposed).**
+    - (i) Teach `introduced-red` in `VERDICT_CLASSES`, since `review_packet.py`
+      already writes it. Key it in the clause map to `fix-review.md` step 11.
+      Whether it is mechanical is the triage's call: it is a CI red, as `ci-red`
+      is.
+    - (ii) Fold at read time in `parseVerdict` and `mechanical_block`: a fixed
+      alias map from the red spellings in section 1 to `ci-red`, and from the
+      conflict spellings to `conflict`. It would be one literal beside
+      `VERDICT_CLASSES`, read by both, with `review_strength.py` reading the same
+      literal.
+    - Standing cost: about 0 s, one lookup per parse.
+    - Benefit: the 27 re-cut-or-override dispatches (2.5 min per cycle, lower
+      bound), plus one class per verdict across the four readers.
+  - **A refusal at post time** (push-verdict refusing an untaught word) is the
+    last rung and is not needed if (ii) folds.
+- **Verdict:** passes. The standing cost is about 0 against a positive benefit.
+  The induced work is one literal, one alias table, and the three readers'
+  self-test arms.
+
+## 6. Countermeasure
+
+- **P-R11-FRICTION-VERDICT-VOCAB**, for the round-end triage (instrument L5:
+  `web-fix-wave.js`, `bus.sh`, `review_strength.py`):
+  - (i) and (ii) above.
+  - One extension of `N-vocabulary-drift`'s barrier unit: every writer of a class
+    word, `review_packet.py`'s refusal prefixes included, writes only taught or
+    aliased words. A self-test scans the prefixes it emits.
+- **Demonstration owed by the builder.** `mechanical_block` on a PR whose latest
+  block is `introduced-red`: rc 1 today, rc 0 under the change (#3907's 2026-11-29
+  block at round 5 is one such case).
+- **Null control.** A judgement word such as `class-open` still refuses at round 3
+  or later.
+- **Change to #3369's standing.** `R11-CARRY-UNTAUGHT-KEYING.md` section 4 kept #3369
+  open as a drift signal at zero cost. With (ii) in place, the family row would
+  hold only genuinely new words.
+
+## 7. Not established
+
+- The time each `--past-three` override or re-cut cost.
+- Which of the 173 overrides followed an untaught word, as opposed to another
+  mechanical cause. The ledger's reasons are free text.
diff --git a/dev/audit/rca/r11-friction-families/agg.txt b/dev/audit/rca/r11-friction-families/agg.txt
new file mode 100644
index 0000000000..443793375a
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/agg.txt
@@ -0,0 +1,112 @@
+verdict-carrying PRs pre 276 post 247; blocked verdicts pre 210 post 196
+word	PRs_pre	PRs_post	entries	med_min_to_next	mean_min	n_timed
+merge	274	229	660	-	-	0
+class-open	23	41	78	371.533	769.268	71
+mutation-vacuous	35	26	82	457.292	945.569	78
+ci-red	28	13	56	307.408	568.784	54
+introduced-red	11	6	21	367.85	627.635	21
+tests-red	8	5	14	345.967	899.748	14
+harness	4	7	13	373.517	576.168	13
+merge-conflict	6	4	10	272.425	704.195	10
+mutation-survivor	5	3	8	255.475	245.715	8
+code-defect	2	6	8	270.1	413.038	7
+metric-gamed	4	4	8	438.1	463.856	8
+head-moved	4	3	7	131.033	118.957	7
+test-red	5	1	6	199.917	511.028	6
+carry-missing	2	2	4	428.75	658.183	3
+test-gap	3	1	4	555.892	1250.35	4
+architecture-unsound	2	2	4	804.567	1354.48	4
+main-conflict	2	2	4	482.458	1508.16	4
+conflict	1	3	4	157.775	200.571	4
+absorb-verify	0	4	5	85.2333	730.844	3
+merge-resolution	2	0	3	592.117	831.478	3
+tests-gap	1	1	3	487.317	443.783	3
+mutation-survivors	1	1	2	466.692	466.692	2
+red-check	1	1	3	130.317	151.122	3
+regression	2	0	2	1747.04	1747.04	2
+required-red	2	0	2	49.5833	49.5833	2
+tests-frozen	2	0	2	608.792	608.792	2
+red-head	1	1	3	781.683	710.939	3
+seat-stopped	0	2	2	1722.5	1722.5	1
+ci-red-inherited	0	2	3	572.483	572.483	2
+self-test-red	1	0	1	334.283	334.283	1
+root-cause-unrecorded	1	0	1	1291.12	1291.12	1
+caused-by-unwritable	1	0	1	191.7	191.7	1
+caused-by-overbroad	1	0	1	300.317	300.317	1
+code-unwired	1	0	1	1372.73	1372.73	1
+record-contradiction	1	0	1	210.333	210.333	1
+actuator-release	1	0	1	4611.55	4611.55	1
+land-stale	1	0	1	303.55	303.55	1
+release-unaccepted	1	0	1	487.583	487.583	1
+lifecycle-leak	1	0	1	3386.12	3386.12	1
+unload-row-written	1	0	1	805.717	805.717	1
+test-freeze	1	0	1	1119.7	1119.7	1
+instrument-self-tests	1	0	1	105.7	105.7	1
+tests-lost	1	0	1	2557.88	2557.88	1
+fix-refuted	1	0	1	605.667	605.667	1
+prior-finding-open	1	0	1	150.633	150.633	1
+harness-broken	1	0	1	296.083	296.083	1
+features-freeze	1	0	1	155.75	155.75	1
+features-crash	1	0	1	1759.05	1759.05	1
+closures-phantom	1	0	1	98.3333	98.3333	1
+red-unanswered	0	1	1	74.6167	74.6167	1
+tests	0	1	1	156.0	156.0	1
+tests-unpinned	0	1	2	143.95	143.95	2
+test-kernel-dependent	0	1	1	493.633	493.633	1
+platform-defect	0	1	1	221.417	221.417	1
+policy-text-broken	0	1	1	251.867	251.867	1
+comment-displaced	0	1	1	284.417	284.417	1
+budget-stale	0	1	1	331.2	331.2	1
+inherited-red	0	1	1	1291.7	1291.7	1
+golden-stale	0	1	1	325.967	325.967	1
+ci-unread	0	1	1	186.65	186.65	1
+defect	0	1	1	4943.02	4943.02	1
+functionality-lost	0	1	1	365.15	365.15	1
+frozen-growth	0	1	1	1795.13	1795.13	1
+mutant-survives	0	1	2	1.05	1.05	1
+unguarded-failure	0	1	1	0.65	0.65	1
+code-red	0	1	3	169.8	176.511	3
+bug	0	1	2	1258.19	1258.19	2
+fix-incomplete	0	1	1	-	-	0
+under-scoped	0	1	1	459.9	459.9	1
+REWORK head-moved	50	37	147	686.483	1120.37	147
+friction key	PRs_pre	PRs_post	entries
+tools/audit/briefs/fixer.md	19	27	87
+.claude/rules/gate-scoping.md	4	10	16
+.claude/rules/finding-propagation.md	8	2	10
+.claude/rules/ci-autofix.md	3	7	13
+prepr-closures	0	8	8
+brief	4	3	11
+seat-identity	0	7	7
+fixer	2	3	8
+carry-audit	4	1	5
+frugal-routing	0	5	5
+dev/governance/roles/designer.md	4	0	4
+fixer-step-2	3	1	4
+fixer-identity	0	4	4
+.claude/rules/ratchet-budgets.md	2	1	3
+fixer-step-5	0	3	3
+features-freeze	0	3	3
+pin-killed	0	3	3
+tools/audit/briefs/orchestrator.md	2	0	2
+orchestrator	2	0	2
+tools/audit/briefs/fix-review.md	1	1	2
+features_block.py	2	0	2
+ci_predict.py	2	0	2
+frugal-inline-guard	1	1	2
+frugal-guard	2	0	2
+fixer-step-3	1	1	2
+carry_audit.py	1	1	2
+.claude/rules/brief-citations.md	1	1	2
+.claude/rules/defect-root-cause.md	1	1	2
+features-null-red	2	0	2
+mutant-run-anchor	2	0	2
+probe-drift	2	0	2
+features_freeze.py	1	1	2
+step-ref	0	2	2
+PROMPT.md	0	2	4
+prepr.sh	0	2	2
+wip-ref	0	2	2
+dispatch	0	2	2
+brief-source	0	2	2
+brief-closure-check	0	2	2
diff --git a/dev/audit/rca/r11-friction-families/aggregate.py b/dev/audit/rca/r11-friction-families/aggregate.py
new file mode 100644
index 0000000000..27bca160ef
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/aggregate.py
@@ -0,0 +1,67 @@
+"""aggregate.py <split-iso> <per-pr.tsv>...: per verdict word, distinct PRs and entries before and
+after <split-iso> (by the verdict's own time), and the wall clock from each blocked verdict to the
+next verdict on the same PR (the review round the block cost). Also the rework arm: a verdict after a
+`merge` at a different head, with the minutes from the merge verdict to it. Friction keys by PR."""
+import statistics
+import sys
+from collections import defaultdict
+from datetime import datetime
+
+split = datetime.fromisoformat(sys.argv[1].replace("Z", "+00:00"))
+rows = []
+for f in sys.argv[2:]:
+    for line in open(f):
+        parts = (line.rstrip("\n").split("\t") + [""] * 5)[:5]  # a stripped trailing empty column
+        if len(parts) < 5:
+            continue
+        rows.append(parts)
+
+
+def t(s):
+    return datetime.fromisoformat(s.replace("Z", "+00:00"))
+
+
+words = defaultdict(lambda: {"pre": set(), "post": set(), "n": 0, "mins": [], "prs": []})
+rework = {"pre": set(), "post": set(), "n": 0, "mins": []}
+friction = defaultdict(lambda: {"pre": set(), "post": set(), "n": 0})
+verdict_prs = {"pre": set(), "post": set()}
+blocks_all = {"pre": 0, "post": 0}
+for pr, merged, title, vs, fr in rows:
+    seq = [v.split("|") for v in vs.split(" ; ") if v]
+    for i, (at, word, head) in enumerate(seq):
+        side = "pre" if t(at) < split else "post"
+        verdict_prs[side].add(pr)
+        w = words[word]
+        w[side].add(pr)
+        w["n"] += 1
+        w["prs"].append(f"#{pr}@{at[:16]}")
+        if word != "merge":
+            blocks_all[side] += 1
+            if i + 1 < len(seq):
+                w["mins"].append((t(seq[i + 1][0]) - t(at)).total_seconds() / 60)
+        if i > 0 and seq[i - 1][1] == "merge" and seq[i - 1][2] != head:
+            rework[side].add(pr)
+            rework["n"] += 1
+            rework["mins"].append((t(at) - t(seq[i - 1][0])).total_seconds() / 60)
+    if merged:
+        side = "pre" if t(merged) < split else "post"
+        for kv in [x for x in fr.split(" ; ") if x]:
+            k, n = kv.rsplit("=", 1)
+            friction[k][side].add(pr)
+            friction[k]["n"] += int(n)
+
+print(f"verdict-carrying PRs pre {len(verdict_prs['pre'])} post {len(verdict_prs['post'])}; blocked verdicts pre {blocks_all['pre']} post {blocks_all['post']}")
+print("word\tPRs_pre\tPRs_post\tentries\tmed_min_to_next\tmean_min\tn_timed")
+for word, w in sorted(words.items(), key=lambda kv: -(len(kv[1]["pre"]) + len(kv[1]["post"]))):
+    m = w["mins"]
+    print(f"{word}\t{len(w['pre'])}\t{len(w['post'])}\t{w['n']}\t{statistics.median(m) if m else '-':.6}\t{statistics.mean(m) if m else '-':.6}\t{len(m)}"
+          if m else f"{word}\t{len(w['pre'])}\t{len(w['post'])}\t{w['n']}\t-\t-\t0")
+m = rework["mins"]
+print(f"REWORK head-moved\t{len(rework['pre'])}\t{len(rework['post'])}\t{rework['n']}\t"
+      + (f"{statistics.median(m):.6}\t{statistics.mean(m):.6}\t{len(m)}" if m else "-\t-\t0"))
+print("friction key\tPRs_pre\tPRs_post\tentries")
+for k, v in sorted(friction.items(), key=lambda kv: -(len(kv[1]["pre"]) + len(kv[1]["post"]))):
+    if len(v["pre"]) + len(v["post"]) >= 2:
+        print(f"{k}\t{len(v['pre'])}\t{len(v['post'])}\t{v['n']}")
+if len(sys.argv) > 2 and "--list" in sys.argv[1:]:
+    pass
diff --git a/dev/audit/rca/r11-friction-families/analyze.mjs b/dev/audit/rca/r11-friction-families/analyze.mjs
new file mode 100644
index 0000000000..1743ed966d
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/analyze.mjs
@@ -0,0 +1,38 @@
+// node analyze.mjs <repo-root> <cache.json> <out.tsv>
+// Per merged PR in a policy_lint --stats window cache: merge time, every parsable
+// verdict (time, word, head) in written order, and the friction keys the body files.
+import fs from 'fs'
+import path from 'path'
+import { execFileSync } from 'child_process'
+const [root, cacheFile, outFile] = process.argv.slice(2)
+const pl = await import(path.join(root, 'tools/policy/policy_lint.mjs'))
+const cache = JSON.parse(fs.readFileSync(cacheFile, 'utf8'))
+const re = pl.waveVerdictRe(fs.readFileSync(path.join(root, '.claude/workflows/web-fix-wave.js'), 'utf8'))
+const reads = cache.prReads
+const shaOf = new Map()
+for (const [sha, prs] of cache.pullsBySha.map) for (const p of [].concat(prs)) shaOf.set(Number(p.number ?? p), sha)
+const lines = []
+for (const [prs, f] of Object.entries(reads)) {
+  const pr = Number(prs)
+  const sha = shaOf.get(pr)
+  let merged = ''
+  if (sha) { try { merged = execFileSync('git', ['-C', root, 'show', '-s', '--format=%cI', sha], { encoding: 'utf8' }).trim() } catch {} }
+  const rows = []
+  for (const [field, at] of [['comments', 'created_at'], ['reviews', 'submitted_at']]) for (const c of f[field] ?? []) rows.push({ body: c.body, at: c[at] })
+  rows.sort((a, b) => String(a.at ?? '').localeCompare(String(b.at ?? '')))
+  const vs = []
+  for (const r of rows) {
+    const first = String(r.body ?? '').trim().split('\n')[0]
+    // The wave grammar is anchored at `^Fix review:`, so it alone selects verdict lines.
+    const m = re.exec(first)
+    if (!m) continue
+    const word = m[1] ? m[1] : m[5] ? m[5].toLowerCase() : 'other'
+    vs.push(`${r.at}|${word}|${(m[1] ? m[2] : m[4]).slice(0, 10)}`)
+  }
+  const h = pl.statsHistogram([{ pr }], new Map([[pr, f]]), [])
+  const fr = [...h.friction.entries()].map(([k, v]) => `${k}=${v.entries}`)
+  const title = String(f.title ?? '').replace(/\t/g, ' ')
+  lines.push([pr, merged, title.slice(0, 90), vs.join(' ; '), fr.join(' ; ')].join('\t'))
+}
+fs.writeFileSync(outFile, lines.join('\n') + '\n')
+console.log(`${lines.length} PRs -> ${outFile}`)
diff --git a/dev/audit/rca/r11-friction-families/carry-replay.txt b/dev/audit/rca/r11-friction-families/carry-replay.txt
new file mode 100644
index 0000000000..73dd7fb83f
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/carry-replay.txt
@@ -0,0 +1,147 @@
+#3451	2026-11-11T17:31	merge	rc=1	main=50e4b1aa25	FRESH-REVIEW
+#3451	2026-11-12T05:03	merge	rc=1	main=2ced371c1a	FRESH-REVIEW
+#3451	2026-11-13T02:05	merge	rc=1	main=4869f1656b	FRESH-REVIEW
+#3521	2026-11-15T00:40	self-test-red	rc=1	main=29b3e5a74c	FRESH-REVIEW
+#3451	2026-11-13T20:50	introduced-red	rc=1	main=e23124ff6e	FRESH-REVIEW
+#3451	2026-11-15T07:47	ci-red	rc=1	main=b046b22d6e	FRESH-REVIEW
+#3608	2026-11-18T15:00	merge-resolution	rc=1	main=9fe63d00b5	FRESH-REVIEW
+#3622	2026-11-16T02:16	merge	rc=1	main=6aa7ddc712	FRESH-REVIEW
+#3627	2026-11-16T01:01	introduced-red	rc=1	main=47f0f18a7e	FRESH-REVIEW
+#3647	2026-11-16T08:03	merge	rc=1	main=31255c3289	FRESH-REVIEW
+#3628	2026-11-17T01:55	merge	rc=1	main=38bf516bdd	FRESH-REVIEW
+#3641	2026-11-16T12:57	merge	rc=1	main=030a4d377f	FRESH-REVIEW
+#3638	2026-11-16T01:01	merge	rc=1	main=47f0f18a7e	FRESH-REVIEW
+#3651	2026-11-16T06:48	merge	rc=1	main=6d55bf6fd1	FRESH-REVIEW
+#3688	2026-11-18T05:54	merge	rc=1	main=7c2f4c30ca	FRESH-REVIEW
+#3731	2026-11-19T07:31	merge	rc=1	main=99436a082c	FRESH-REVIEW
+#3711	2026-11-19T07:45	merge	rc=1	main=99436a082c	FRESH-REVIEW
+#3711	2026-11-21T13:43	merge	rc=1	main=78d3b40221	FRESH-REVIEW
+#3735	2026-11-22T04:37	merge	rc=1	main=35c3e31cc9	FRESH-REVIEW
+#3738	2026-11-22T05:29	merge	rc=1	main=f88ec8f8fa	FRESH-REVIEW
+#3738	2026-11-25T05:47	merge	rc=1	main=7f7e05118f	FRESH-REVIEW
+#3805	2026-11-20T22:24	merge	rc=1	main=053c33bcc6	FRESH-REVIEW
+#3739	2026-11-19T14:00	merge	rc=1	main=e83a2c919f	FRESH-REVIEW
+#3805	2026-11-26T09:10	merge	rc=1	main=e91329c2c2	FRESH-REVIEW
+#3805	2026-11-26T01:47	merge	rc=1	main=dbdc520e86	FRESH-REVIEW
+#3805	2026-11-28T10:55	test-gap	rc=1	main=cb2026c3b5	FRESH-REVIEW
+#3808	2026-11-19T16:16	merge	rc=1	main=e83a2c919f	FRESH-REVIEW
+#3821	2026-11-22T05:40	merge	rc=1	main=f88ec8f8fa	FRESH-REVIEW
+#3832	2026-11-22T05:30	merge	rc=1	main=f88ec8f8fa	FRESH-REVIEW
+#3820	2026-11-21T11:20	merge	rc=1	main=78d3b40221	FRESH-REVIEW
+#3825	2026-11-23T04:06	merge	rc=1	main=3153a635b4	FRESH-REVIEW
+#3844	2026-11-22T14:34	head-moved	rc=1	main=8ef450936a	FRESH-REVIEW
+#3844	2026-11-22T21:22	merge	rc=1	main=e3cb5c019b	FRESH-REVIEW
+#3835	2026-11-26T13:35	merge	rc=1	main=ac10d0d798	FRESH-REVIEW
+#3835	2026-11-26T10:43	merge	rc=1	main=e91329c2c2	FRESH-REVIEW
+#3838	2026-11-26T04:43	merge	rc=1	main=76dd8811d4	FRESH-REVIEW
+#3845	2026-11-23T01:07	main-conflict	rc=1	main=24e3f37620	FRESH-REVIEW
+#3845	2026-11-27T05:39	merge	rc=1	main=0238a79886	FRESH-REVIEW
+#3845	2026-11-28T08:43	merge	rc=1	main=cb2026c3b5	FRESH-REVIEW
+#3863	2026-11-26T08:14	merge	rc=1	main=dbdc71faea	FRESH-REVIEW
+#3863	2026-11-26T04:44	merge	rc=1	main=76dd8811d4	FRESH-REVIEW
+#3845	2026-11-30T04:22	ci-red	rc=1	main=7a9d34db47	FRESH-REVIEW
+#3864	2026-11-25T11:08	merge	rc=1	main=bb6377b4da	FRESH-REVIEW
+#3869	2026-11-25T23:56	metric-gamed	rc=1	main=d9100de781	FRESH-REVIEW
+#3870	2026-11-26T09:13	merge	rc=1	main=e91329c2c2	FRESH-REVIEW
+#3870	2026-11-27T06:04	merge	rc=1	main=b4ebe3dcf3	FRESH-REVIEW
+#3870	2026-11-26T04:45	merge	rc=1	main=70f410e996	FRESH-REVIEW
+#3870	2026-11-27T14:10	merge	rc=1	main=9ffb388f7e	FRESH-REVIEW
+#3870	2026-11-29T16:28	merge	rc=1	main=456613c0cf	FRESH-REVIEW
+#3871	2026-11-25T07:06	merge	rc=1	main=f52e700df1	FRESH-REVIEW
+#3872	2026-11-26T04:45	merge-resolution	rc=1	main=70f410e996	FRESH-REVIEW
+#3872	2026-11-28T21:49	test-freeze	rc=1	main=b0a4ae22de	FRESH-REVIEW
+#3872	2026-12-01T04:25	introduced-red	rc=1	main=c037279b0b	FRESH-REVIEW
+#3875	2026-11-25T05:16	merge	rc=1	main=7f7e05118f	FRESH-REVIEW
+#3872	2026-11-30T08:48	harness	rc=1	main=908956ba3c	FRESH-REVIEW
+#3882	2026-11-29T03:58	merge	rc=1	main=e041ac248e	FRESH-REVIEW
+#3883	2026-11-27T08:03	merge	rc=1	main=ef797d7940	FRESH-REVIEW
+#3883	2026-11-28T08:44	merge	rc=1	main=cb2026c3b5	FRESH-REVIEW
+#3883	2026-11-27T14:31	merge	rc=1	main=9ffb388f7e	FRESH-REVIEW
+#3897	2026-11-28T08:23	merge	rc=1	main=cb2026c3b5	FRESH-REVIEW
+#3897	2026-11-28T21:05	main-conflict	rc=1	main=b0a4ae22de	FRESH-REVIEW
+#3897	2026-11-29T06:06	tests-red	rc=1	main=dc6e593d50	FRESH-REVIEW
+#3897	2026-11-30T15:30	merge	rc=1	main=d26de73cc4	FRESH-REVIEW
+#3907	2026-12-02T14:56	tests-red	rc=1	main=95e30c6d40	FRESH-REVIEW
+#3897	2026-11-30T13:23	merge	rc=1	main=4ef8f59891	FRESH-REVIEW
+#3897	2026-11-30T22:14	merge	rc=1	main=8801b48bd6	FRESH-REVIEW
+#3914	2026-11-28T07:53	merge	rc=1	main=265e061f65	FRESH-REVIEW
+#3930	2026-12-01T00:42	merge-conflict	rc=1	main=19a1d2835f	FRESH-REVIEW
+#3930	2026-11-29T22:07	required-red	rc=1	main=da9dee363d	FRESH-REVIEW
+#3933	2026-11-28T19:13	tests-frozen	rc=1	main=2749f54803	FRESH-REVIEW
+#3930	2026-11-30T15:31	merge	rc=1	main=d26de73cc4	FRESH-REVIEW
+#3933	2026-12-01T11:38	tests-red	rc=1	main=aa8f3a2fe3	FRESH-REVIEW
+#3933	2026-12-02T01:35	merge	rc=1	main=e6820822c2	FRESH-REVIEW
+#3941	2026-11-29T01:26	ci-red	rc=1	main=1059c04a8b	FRESH-REVIEW
+#3934	2026-11-27T15:24	merge	rc=1	main=9ffb388f7e	FRESH-REVIEW
+#3972	2026-11-30T14:10	merge	rc=1	main=4ef8f59891	FRESH-REVIEW
+#3947	2026-11-29T15:02	ci-red	rc=1	main=456613c0cf	FRESH-REVIEW
+#3973	2026-11-30T15:33	merge	rc=1	main=d26de73cc4	FRESH-REVIEW
+#3978	2026-12-01T06:57	merge	rc=1	main=0fbf660950	FRESH-REVIEW
+#3973	2026-12-01T01:42	carry-missing	rc=1	main=19a1d2835f	FRESH-REVIEW
+#3978	2026-12-01T12:08	merge	rc=1	main=aa8f3a2fe3	FRESH-REVIEW
+#3978	2026-12-01T09:40	merge	rc=1	main=32a9297869	FRESH-REVIEW
+#3984	2026-12-01T15:14	merge	rc=1	main=37004716ad	FRESH-REVIEW
+#3988	2026-12-01T08:51	merge	rc=1	main=32a9297869	FRESH-REVIEW
+#3992	2026-12-01T06:13	merge	rc=1	main=a747381363	FRESH-REVIEW
+#3994	2026-12-01T09:41	merge	rc=1	main=32a9297869	FRESH-REVIEW
+#4014	2026-12-05T09:59	merge	rc=1	main=0f18cf2491	FRESH-REVIEW
+#4037	2026-12-04T07:00	merge	rc=1	main=795b2fe72a	FRESH-REVIEW
+#3994	2026-12-01T18:44	merge	rc=1	main=e384d25687	FRESH-REVIEW
+#4024	2026-12-03T05:50	merge	rc=1	main=50d703a588	FRESH-REVIEW
+#4024	2026-12-03T14:59	merge	rc=1	main=69c36b4448	FRESH-REVIEW
+#4055	2026-12-04T00:16	merge	rc=1	main=e648b60aae	FRESH-REVIEW
+#4041	2026-12-03T16:10	merge	rc=1	main=7f3fe47808	FRESH-REVIEW
+#4052	2026-12-04T07:33	merge	rc=1	main=3ddb693cc2	FRESH-REVIEW
+#4039	2026-12-03T15:01	merge	rc=1	main=69c36b4448	FRESH-REVIEW
+#4041	2026-12-04T03:45	merge	rc=1	main=6c57eb2ee6	FRESH-REVIEW
+#4044	2026-12-04T03:24	ci-red	rc=1	main=6c57eb2ee6	FRESH-REVIEW
+#4067	2026-12-04T19:23	merge	rc=1	main=53ff7caacb	FRESH-REVIEW
+#4067	2026-12-05T01:47	main-conflict	rc=1	main=37086c73d8	FRESH-REVIEW
+#4067	2026-12-09T16:41	merge	rc=1	main=d6da72aa8c	FRESH-REVIEW
+#4067	2026-12-10T01:52	ci-red	rc=1	main=a08cade309	FRESH-REVIEW
+#4070	2026-12-04T19:06	merge	rc=1	main=034dbb7f0d	FRESH-REVIEW
+#4067	2026-12-09T03:05	merge	rc=1	main=0f62c9d2cc	FRESH-REVIEW
+#4104	2026-12-05T22:56	mutation-vacuous	rc=1	main=3f27f27d60	FRESH-REVIEW
+#4104	2026-12-07T09:44	merge	rc=1	main=7c3931e760	FRESH-REVIEW
+#4106	2026-12-07T03:09	mutation-vacuous	rc=1	main=578ebe43c3	FRESH-REVIEW
+#4106	2026-12-07T16:08	merge	rc=1	main=b49ff198f5	FRESH-REVIEW
+#4120	2026-12-09T21:58	merge	rc=1	main=1d75d73a31	FRESH-REVIEW
+#4118	2026-12-07T16:31	merge	rc=1	main=391c4e2ad1	FRESH-REVIEW
+#4120	2026-12-09T12:57	merge	rc=1	main=d6da72aa8c	FRESH-REVIEW
+#4125	2026-12-07T00:45	merge	rc=1	main=a470a20d6e	FRESH-REVIEW
+#4136	2026-12-09T07:38	merge	rc=1	main=11409a606b	FRESH-REVIEW
+#4136	2026-12-09T14:53	merge	rc=1	main=d6da72aa8c	FRESH-REVIEW
+#4143	2026-12-07T17:07	merge	rc=1	main=391c4e2ad1	FRESH-REVIEW
+#4146	2026-12-09T15:02	merge	rc=1	main=d6da72aa8c	FRESH-REVIEW
+#4143	2026-12-07T19:14	merge	rc=1	main=084d325eb6	FRESH-REVIEW
+#4148	2026-12-10T01:52	inherited-red	rc=1	main=a08cade309	FRESH-REVIEW
+#4148	2026-12-11T12:30	merge	rc=1	main=86376ab448	FRESH-REVIEW
+#4153	2026-12-10T12:52	merge	rc=1	main=d191021e5d	FRESH-REVIEW
+#4153	2026-12-10T02:50	merge	rc=1	main=025e1231ea	FRESH-REVIEW
+#4154	2026-12-09T08:53	merge	rc=1	main=11409a606b	FRESH-REVIEW
+#4154	2026-12-09T21:59	head-moved	rc=1	main=1d75d73a31	FRESH-REVIEW
+#4154	2026-12-11T12:33	merge	rc=1	main=86376ab448	FRESH-REVIEW
+#4154	2026-12-13T06:27	golden-stale	rc=1	main=f5c94d305a	FRESH-REVIEW
+#4154	2026-12-13T02:05	class-open	rc=1	main=884ac91c80	FRESH-REVIEW
+#4154	2026-12-13T16:36	ci-red	rc=1	main=e5dc864180	FRESH-REVIEW
+#4154	2026-12-14T18:32	merge	rc=1	main=518e7d94ee	FRESH-REVIEW
+#4156	2026-12-07T17:55	merge	rc=1	main=9b2f673209	FRESH-REVIEW
+#4155	2026-12-11T08:34	class-open	rc=1	main=9fcab2c0e8	FRESH-REVIEW
+#4159	2026-12-10T10:22	mutation-vacuous	rc=1	main=6ece58f66e	FRESH-REVIEW
+#4159	2026-12-11T06:40	test-red	rc=1	main=d1adf2a413	FRESH-REVIEW
+#4164	2026-12-09T23:55	introduced-red	rc=1	main=44bcd60824	FRESH-REVIEW
+#4179	2026-12-13T02:09	merge	rc=1	main=884ac91c80	FRESH-REVIEW
+#4180	2026-12-09T07:41	merge	rc=1	main=11409a606b	FRESH-REVIEW
+#4175	2026-12-11T11:08	seat-stopped	rc=1	main=86376ab448	FRESH-REVIEW
+#4173	2026-12-12T14:50	merge	rc=1	main=8e154e8ac7	FRESH-REVIEW
+#4161	2026-12-09T07:39	merge	rc=1	main=11409a606b	FRESH-REVIEW
+#4192	2026-12-10T01:53	mutation-vacuous	rc=1	main=a08cade309	FRESH-REVIEW
+#4179	2026-12-13T01:45	merge	rc=1	main=884ac91c80	FRESH-REVIEW
+#4219	2026-12-11T08:50	merge	rc=1	main=1a856f0080	FRESH-REVIEW
+#4222	2026-12-10T22:24	merge	rc=1	main=187d6b2cd1	FRESH-REVIEW
+#4222	2026-12-11T08:39	conflict	rc=1	main=1a856f0080	FRESH-REVIEW
+#4224	2026-12-11T06:19	merge	rc=1	main=fdb191b008	FRESH-REVIEW
+#4240	2026-12-14T06:36	merge	rc=1	main=902112c32f	FRESH-REVIEW
+#4271	2026-12-14T06:38	conflict	rc=1	main=902112c32f	FRESH-REVIEW
+#4273	2026-12-14T06:03	merge	rc=1	main=f1c05f9114	FRESH-REVIEW
+#4240	2026-12-13T14:31	tests-red	rc=1	main=98f4f5e892	FRESH-REVIEW
diff --git a/dev/audit/rca/r11-friction-families/carry_replay.sh b/dev/audit/rca/r11-friction-families/carry_replay.sh
new file mode 100644
index 0000000000..1d3f93d056
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/carry_replay.sh
@@ -0,0 +1,31 @@
+#!/bin/bash
+# carry_replay.sh <checkout> <per-pr.tsv>... : for every rework pair (a verdict after a `merge` verdict
+# at another head), ask today's review_carry.py --verdict-only whether the move carries; one line each:
+# pr, time, next verdict word, rc, last line of review_carry's output.
+set -u
+CO=$1; shift
+python3 - "$@" <<'EOF' > "${TMPDIR:-/tmp}/carry_pairs.$$"
+import sys
+for f in sys.argv[1:]:
+    for line in open(f):
+        p = (line.rstrip("\n").split("\t") + [""] * 5)[:5]  # a stripped trailing empty column
+        if len(p) < 5 or not p[3]:
+            continue
+        seq = [v.split("|") for v in p[3].split(" ; ")]
+        for i in range(1, len(seq)):
+            if seq[i - 1][1] == "merge" and seq[i - 1][2] != seq[i][2]:
+                print(p[0], seq[i][0][:16], seq[i][1], seq[i - 1][2], seq[i][2])
+EOF
+one() {
+  local pr=$1 at=$2 word=$3 a b out rc
+  a=$(git -C "$CO" rev-parse --verify -q "$4^{commit}") || { echo -e "#$pr\t$at\t$word\tunread"; return; }
+  b=$(git -C "$CO" rev-parse --verify -q "$5^{commit}") || { echo -e "#$pr\t$at\t$word\tunread"; return; }
+  # main as it stood when the re-verification was posted: today's origin/main contains every merged
+  # PR, so `--not origin/main` would empty each range and read CARRY for all (the replay's null trap).
+  m=$(git -C "$CO" rev-list -1 --first-parent --before="$at:00Z" origin/main)
+  out=$(cd "$CO" && timeout 300 python3 tools/audit/seat/review_carry.py --verdict-only --main "$m" "$a" "$b" 2>&1); rc=$?
+  echo -e "#$pr\t$at\t$word\trc=$rc\tmain=${m:0:10}\t$(printf '%s\n' "$out" | grep -v '^$' | tail -n 1 | cut -c1-200)"
+}
+export -f one; export CO
+xargs -P 6 -L 1 bash -c 'one "$@"' _ < "${TMPDIR:-/tmp}/carry_pairs.$$"
+rm -f "${TMPDIR:-/tmp}/carry_pairs.$$"
diff --git a/dev/audit/rca/r11-friction-families/fetch_cache.py b/dev/audit/rca/r11-friction-families/fetch_cache.py
new file mode 100644
index 0000000000..bd2ba4cce6
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/fetch_cache.py
@@ -0,0 +1,48 @@
+"""fetch_cache.py <repo-root> <since> <main-ref> <cache.json>: fill a policy_lint --window-cache
+file's prReads in parallel (the three endpoints fetchWindow reads), keeping its pullsBySha."""
+import json, subprocess, sys
+from concurrent.futures import ThreadPoolExecutor
+
+root, since, main, out = sys.argv[1:5]
+
+
+def rev(r):
+    return subprocess.run(["git", "-C", root, "rev-parse", "--verify", r + "^{commit}"],
+                          capture_output=True, text=True).stdout.strip()
+
+
+key = f"{rev(since)}..{rev(main)}"
+cache = json.load(open(out))
+if cache["key"] != key:
+    raise SystemExit(f"key mismatch {cache['key']} vs {key}")
+prs = set()
+for _, ps in cache["pullsBySha"]["map"]:
+    for p in (ps if isinstance(ps, list) else [ps]):
+        prs.add(str(p))
+R = "repos/tvofi/heatpump_optimizer"
+
+
+def api(path, paged):
+    last = ""
+    for _ in range(4):
+        cmd = ["gh", "api", "--paginate", "--slurp", path] if paged else ["gh", "api", path]
+        r = subprocess.run(cmd, capture_output=True, text=True)
+        if r.returncode == 0:
+            d = json.loads(r.stdout)
+            return [x for page in d for x in page] if paged else d
+        last = r.stderr[:200]
+    raise SystemExit(f"fetch failed {path}: {last}")
+
+
+def one(pr):
+    p = api(f"{R}/pulls/{pr}", False)
+    return pr, {"body": p.get("body") or "", "title": p.get("title") or "",
+                "comments": api(f"{R}/issues/{pr}/comments?per_page=100", True),
+                "reviews": api(f"{R}/pulls/{pr}/reviews?per_page=100", True)}
+
+
+with ThreadPoolExecutor(8) as ex:
+    reads = dict(ex.map(one, sorted(prs)))
+cache["prReads"] = reads
+json.dump(cache, open(out, "w"))
+print(len(reads), "PRs fetched into", out)
diff --git a/dev/audit/rca/r11-friction-families/fixer-friction-A.txt b/dev/audit/rca/r11-friction-families/fixer-friction-A.txt
new file mode 100644
index 0000000000..c0a9fcec73
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/fixer-friction-A.txt
@@ -0,0 +1,208 @@
+=== #3521 R10-OUTSIDE-CONTRIBUTOR-CYCLE (part 2): r10 outside contributor cycle p2 [fixer-step-6]
+  - prepr-ci-predict: unenforced: Carry 5: `tools/pr/ci_predict.py` runs the base's `carry_audit.py` in a `--shared` clone that holds no `origin/handoff/audit-r<N>-roster`. A `Carry:` to a group that lives only on the round's roster branch therefore reads as a bad destination, while `pr-contract.yml` fetches that ref before the same check. It reproduced at this head: the prediction refused two destinations that main's
+  - brief: cost: Carry 6: the first dispatch asked for code against an interface part 1 had not published. That made the two calls a guess and cost this repair round. Read from part 1's published head here. Carry: dismissed: resolved in this round, the interface is read from e216e6c09878
+  - fixer-step-6: cost: Carry 10: a sibling part merged under this branch brought four self-test steps red that this part's body never ran, because its Figures listed only the files this part edits. One review round. This round ran every step the closures diff names. Carry: dismissed: answered in this body's Red checks; the round's brief now states the rule
+  - prepr-6d: unenforced: `prepr.sh` step 6d re-runs each changed file's own self-test and none that read it: at every head of this part it passed while `queue_pre_flight.py --self-test` (unchanged file, reads `merge_train.py`) failed five rows, found only by CI's `governance / instrument-self-tests` at 35ebd383. Control: at `23b943c987` that command exits 1, at its parent it prints `53 checks, 0 failed`. The enumerato
+=== #3593 R10-COP-LEARNER-DRAW-FLOOR: r10 cop learner draw floor [tools/audit/briefs/fixer.md]
+  designer.md: unenforced: the approved note reuses `_fold_cop_evidence` for the replay and calls `release` from `_learn_measured_cop`, and neither its evidence plan nor its review ran the #1523 class check or traced that function's tail, which reads the present cycle's draw, command and outdoor bucket. The census refused the call site in the fixer's first scoped gate run, inside `tests/features.py`; the tail was found
+  fixer.md: contradiction: step 17 has the architect note followed and a departure raised, not made; step 14 forbids the allow-list entry that would have kept the note's call site. With no live seat to ask, the route was changed and the departure is raised in this body. Carry: R10-COP-LEARNER-DRAW-FLOOR
+  fixer.md: cost: in round 1 `tests/mutation_table.py --pin-killed --base origin/main --jobs 3` over the diff's unpinned sites was stopped on a 4-core container once its baselines and null control had run and before any site had finished; the sites were left to `mutation-autofix`, as `ci-autofix.md` allows, and the lane went red on two of them (`## Red checks`). Carry: dismissed: the lane measured every site and round
+  fixer.md: unenforced: step 2 says the diff's survivors are the fixer's before the handoff and that the mutant step draws only the first 40 mutants of added lines; nothing says a diff holding more than 40, or a line holding more than one comparison, leaves sites that step never draws. The control is `python3 tools/audit/seat/mutant_run.py --diff <merge base>...HEAD --list` against the cap, and a line of two comparison
+  figure_block.py: cost: the `scope-line` block renders `MODE: FULL` for a branch whose merge base predates a change of `tests/closure.py` on main, because the base's copy is overlaid on the head and then reads as the branch's own diff; the same head against its merge base renders `MODE: SCOPED`. A fixer told not to merge main without a conflict hands off a body whose registered mode line contradicts its gate run. Carr
+=== #3602 R11-OUTSIDE-HONEST-STARTS-RUNS: r11 outside honest starts runs [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: the note's test 5 and R10-DUTY-SWITCH-PLANNER-PRICE's acceptance both assume a priced solve never scores above the unpriced plan; on this non-convex solve neither holds by construction, and establishing which arm does took 12-cell probes at about 10 minutes each. Carry: R11-OUTSIDE-HONEST-STARTS-RUNS
+  - design-review.md: unclear: an owner decision routed in round 1 and "still open" at `approve` reaches the fixer with no ruling; the previous seat blocked on it and the re-fire did not answer it. Carry: R11-OUTSIDE-HONEST-STARTS-RUNS
+  - finding-propagation.md: unclear: the note asks that R10-DUTY-SWITCH-PLANNER-PRICE's failing tests be reported, not rewritten, and the gate asks for a green script; this body restates eight of them with reasons. Carry: R11-OUTSIDE-HONEST-STARTS-RUNS
+  - orchestrator.md: contradiction: the cloud dispatch brief's setup line pins the commit identity `hpo-fixer` and its orchestrator line 5 pins `tvofi`, at one address. `tools/audit/seat/cloud_dispatch.py` names `hpo-fixer` as the seat's identity and every earlier commit of this branch carries it, so these commits do; the other line is held as `pending owner confirmation`. Carry: dismissed: one dispatch's wording, repo
+=== #3625 R11-PRE-BRIEFS-CENSUS: r11 pre briefs census [fixer]
+  - orchestrator: cost: `eval/r11` moved twice under this seat (`7891b714f8`, `02a48db212`, `9de7c2bdc7`), and for one of those tips the approving `review` field was on `eval-review/r11-3` only while the dispatch names the field on `eval/r11`; each move cost a re-read of seven cards, and the last one moved D9 from held out to included after a clean pre-handoff run. Carry: dismissed: the brief ordered the re-read and it
+  - fixer: cost: `python3 -I tools/ci/selftest_scope.py record --step self-tests-outside-seat` took 559 s under strace for a one-line change to the step's `run:` text, and rewrote duplicate probe entries in six other steps. Carry: dismissed: one occurrence, and the recorder's output is the measured table
+  - ratchet-budgets: stale: `policy_budgets.json` keys six of the seven briefs as `tools/audit/briefs/D<n>.md` while the files are under `dev/governance/dimensions/`; `--budgets` prints the old path, so a body naming its row names a path that does not exist. Carry: dismissed: the lint resolves the alias and the rows are named here as printed
+  - fixer: cost: `prepr.sh` refused the self-test's raw `git init` (the throwaway-git rule) only at the pre-handoff run; `python3 -I tests/throwaway_git.py --check` reads HEAD and takes under a second, and nothing ran it at the commit that added the line. Carry: dismissed: one occurrence, repaired in this head, and the check is already in prepr and CI
+=== #3645 R11-PRE-TOOLCHAIN-PIN: r11 pre toolchain pin [tools/audit/briefs/fixer.md]
+  - fixer.md: contradiction: the dispatch's generated part line cuts a group by carry index ("Part 1 of 2: build carries 0-4") while the approved design cuts it by seam (p1 = toolchain instrument, sites, mirror, carries 1, 2 and 7), and neither names the other; this seat took the dispatch's cut. Carry: R11-PRE-TOOLCHAIN-PIN (item tp1)
+  - fixer.md: contradiction: step 6 hands off at a clean `prepr.sh` and bars a main merge absent a conflict, while prepr.sh's `figure blocks` step verifies at `--base origin/main`, `pr-contract` at the pull request's recorded base (921214bf42); main has changed `tests/closure.py` since that base (6aa7ddc712), and checking main's copy into this head makes the copy itself a diff, so the `scope-line` block renders `MODE:
+  - fixer.md: unclear: this repair's dispatch PROMPT (`dispatch/fixer-r11-pre-toolchain-pin` at a546de28d0) holds no `Part 1 of 2: build carries 0-4` line, which the part's first dispatch (f0c093cebc) held, so `review_packet.py handoff` falls back to the live roster count and printed `13 dispatched carries, 8 refused` (carries 5-12 unnamed) against `5 dispatched carries` at the part's first handoff; a repair dispatch o
+=== #3654 R11-PRE-TOOLCHAIN-PIN p2: r11 pre toolchain pin part 2 [tools/audit/briefs/fixer.md]
+  - fixer.md: contradiction: Carry 10 stands at this part too. The payload's part line cuts by carry index ("Part 2 of 2: build carries 5-10") and carry 9 inside that range is the design's whole p1 and p2, an XL remainder against the preamble's one subsystem and about 400 production lines; the part line and the design's parts still do not name each other. This seat built the design's first seam and carried the rest. Ca
+  - fixer.md: contradiction: the approved design's section 6 states p1 and p2 touch disjoint files, and p1's promote reads the verdict section 1 assigns to a p2 file. Carry: R11-PRE-TOOLCHAIN-PIN (item tp2)
+=== #3665 R11-PRE-PRODUCT-READS: r11 pre product reads [tools/audit/briefs/fixer.md]
+  - fixer.md: contradiction: `refs/heads/handoff-wip/r11-pre-product-reads` still held round 1's BLOCKED note (2dde9cbe79, not an ancestor of the PR head), so a fast-forward-only step push of the code could not land; the step was pushed as a commit with the code's tree and both as parents, which is a fast-forward and loses neither. Carry: dismissed: the relay's ref hygiene, recorded here for it
+=== #3683 R11-PRE-NO-READ-BUILDERS: builders that read no tree, parts A and B [tools/audit/briefs/fixer.md]
+  - ci-autofix: cost: `prepr.sh`'s step 6d predicted `governance / instrument-self-tests` red on "Show the beat's job rows refusing their own fixtures" (rc 1 at the head, 0 at the base) in 2 of 4 runs at this branch and predicted nothing in the other 2, the last of them the clean run at this head. The step itself, `python3 -I tools/audit/seat/beat_jobs.py --self-test`, ended `271 checks, 0 failed` in every one of 12 ru
+  - fixer.md: contradiction: step 2 says to set `MUTANT_IN_PLACE=1` for a self-test that needs a checkout; exported into `prepr.sh`, it reaches prepr's own self-test, whose check "a check needing a git checkout measures nothing in the archive copy, and is refused" then fails (`552 passed, 1 failed` with the variable at 225a7a571e, `553 passed, 0 failed` without it at the same head). Not needed here: the two self-tests
+=== #3704 R11-PRE-PRODUCT-READS (part 2): r11 pre product reads p2 [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: the job that runs every tools/ self-test installs no pinned stack, so a tool that solves pays its own interpreter and install in that job (departure 4); `selftest_scope.py record --step` also re-measures the background steps it launches, whose entries were left as committed. Carry: dismissed: recorded here; the reviewer judges the step
+=== #3705 R11-PRE-TOOLCHAIN-PIN p3: design line in fixer payload, cloud-setup --kernels [tools/audit/briefs/fixer.md]
+  - gate-scoping.md: contradiction: `figure_block.py`'s `scope-line` block renders `MODE: FULL` for a diff with no gate file whenever origin/main's `tests/closure.py` has moved past the merge base, because the overlay leaves it uncommitted in the head's throwaway tree, which `closure.py select` counts as changed (`## Figures`, gate scope). Carry: dismissed: the block renders the merged tree's MODE once the head is merg
+  - fixer.md: contradiction: the roster still counts as pending the carries a merged part built or dismissed (figure above), so the next part's generated line re-cuts them: the dispatch at `2d7161a4b7` named carries 0-4 a second time (the `BLOCKED.md` at tag `archive/handoff-wip/r11-pre-toolchain-pin-p3`), and this part's carries were named by hand. The design line of this diff does not reach that: the marks are the ro
+=== #3708 R11-PRE-SHARED-FILES: shared-file ownership [tools/audit/briefs/fixer.md]
+  - ci_predict.py: cost: one scoped `prepr.sh` run at `6ff83a2feb` predicted `governance / instrument-self-tests` `STEP REPLAY Show the beat's job rows refusing their own fixtures: rc 1 at the head, 0 at the base`; that step's run text replayed alone three times at the same head exited 0 (`beat_jobs self-test: 281 checks, 0 failed`), and the next run of the same command predicted no red: red only under the run's own co
+  - fixer.md: cost: three reds this diff would have met after the handoff were caught only by running it under its own `precheck` and the untraced `prepr.sh --self-test`: a raw `git clone` that `tests/throwaway_git.py --check` refuses, mutants killed only by real-strace checks (unrefused inside main's traced run), and two mutant patterns a later edit stopped matching (`MUTANT NOT APPLIED`). All three are fixed in this
+  - fixer.md: cost: a self-test with a time bound can fail under strace alone (`bash tools/audit/seat/bus.sh --self-test`: 239 checks, 0 failed untraced in the worktree and in a scratch clone, about 125 s each; exit non-zero after 255 s under the tracer on a loaded 4-core seat), so `precheck` reports such a step as a skip (rc 3) and never as the branch's defect. Carry: dismissed: built into `precheck` in this pull requ
+  - fixer.md: contradiction: step 2 says to set `MUTANT_IN_PLACE=1` for a self-test that needs a checkout, and `tools/pr/prepr.sh` run with it exported refused its own self-test (`552 passed, 1 failed`). Carry: dismissed: fixed in this pull request (`scrub_caller_env`)
+  - orchestrator.md: cost: two fixer seats ran on this topic at once from 2026-11-15T21:58Z (the dispatch ref was re-issued while the first seat was inside a two-hour `prepr.sh` run); the second pushed onto the first's step ref and the first's next fast-forward push was refused until it replayed its commit. The first seat stopped at 2026-11-16T01:27Z and named the second as the one that hands off (`handoff-wip/r11-pre-
+  - fixer.md: cost: one `prepr.sh` run on a diff that changes `tools/pr/prepr.sh` traces that script's self-test under strace at the head and at the merge base, about 20 minutes each on a 4-processor seat, beside the untraced run of step 6's own self-test and the step replay. Carry: R11-PRE-SHARED-FILES (part 3, with the `touched_steps` carry above)
+  - fixer.md: cost: the predicted red above came from a host without `strace`, which the previous head's seat had and the relay's had not; `ci_predict.py`'s step replay is the detector that caught it before CI, and the repair is the arm's own stub, so no further countermeasure is built. Carry: dismissed: fixed in this pull request
+=== #3726 R11-SEAM-money: money [fixer-step-2]
+  fixer-step-2: cost: a `ledger.py` mutant's closure is 22 scripts (`tests/closures.json` records `tests/features.py` at 1217.7 s alone), so the fix's mutation proof drove the file's `R11-SEAM-money` blocks alone and the planted inverses drove `tests/features.py` whole; CI's `tests / mutation` drives the closure. Carry: dismissed: the contract's own lane covers the rest
+  cloud-seat-routing: contradiction: the dispatch prompt said "do your work inline; do not spawn subagents" while the session's frugal plugin denies a sixth inline Read/Grep/`cat`/`grep` per prompt; this seat read files through `python3`/`sed` helpers the guard does not count, set neither override and edited no settings. The orchestrator's correction (inbox line 2, 12:45Z: delegate discovery reads to the haiku/sonnet w
+=== #3731 R11-SEAM-plant-model: plant model [tools/audit/briefs/fixer.md]
+  - `fixer.md`: cost: this cloud seat's frugal hook refuses inline grep/sed/cat/ls past five per prompt. The brief forbade subagents, so discovery ran through `python3` file readers in scratch. The orchestrator then corrected that brief line (inbox/r11-seam-plant-model line 1, mandate 6893738184): discovery reads go to the cheap workers. Carry: dismissed: the orchestrator ruled on it
+  - `fixer.md`: cost: a gate run was spent on a tree edited mid-run. The edit was in the gate's own worktree, so that run was discarded and re-run. Measurements now use a separate worktree per instrument. Carry: dismissed: a seat practice, no rule changes
+=== #3734 R11-SEAM-inputs-guards: input guards [fixer]
+  - fixer: cost: no seat tool runs one block of `tests/entities.py` alone, as `tools/audit/seat/features_block.py` does for `tests/features.py`, and the whole script runs for over an hour on a seat host; this pass ran the "Config entry migration" block through a scratch runner (the script's header to line 129, then the block). Carry: dismissed: a proposal line for the round-end instrument triage, which reads it here.
+  - fixer: stale: fixer.md step 8, the class enumerator the brief names as the fitness function (`D14/sweep-P1/enumerate_p1.py`) and its probes are at no fetched ref, so this body enumerates from `sweep-P1.json`'s `instance_list` and `sweep-P1.md` instead. Carry: dismissed: the absence is recorded under Figures, and the round-end triage reads it there.
+  - brief: contradiction: dispatch 85e4ae3af9, "Do your work inline, with no subagents" against the frugal inline-read guard. The seat blocked on this (b3487530). Carry: dismissed: answered by the orchestrator's inbox ruling, line 1 of refs/heads/inbox/r11-seam-inputs-guards.
+=== #3736 R11-SEAM-solver: solver [fixer-brief-inline]
+  - fixer-brief-inline: contradiction: the brief line "Do your work inline, with no subagents" and the frugal routing guard, which refuses inline reads past 5 per prompt, stopped the first fire. inbox/r11-seam-solver line 1 (mandate 6893738184) corrected it. Carry: dismissed: corrected by the orchestrator's ruling before this fire
+  - harness-export-cache: stale: the plan/r11 export at 819aa2e3 ships `D0/s3/offstart_out/cells.jsonl`, and `offstart.py` resumes from it, so a re-run from `$EXPORT` reads the finder's cells at any tree. Carry: dismissed: the reproduction recipe is in this body's Figures, the reviewer's own surface
+=== #3805 Merge remote-tracking branch 'origin/main' into fix/r11-outside-honest-dhw-runs- [tools/audit/briefs/fixer.md]
+  - `fixer.md`: `unclear`: step 2: `prepr.sh`'s drive mutates the first 40 added lines in file order, which on this diff is `dhw_planner.py`'s first 40 of 237; the survivors that mattered (the build's call of `whole_charges`, the kernel's two flags) were past it and found only by raising `--max-mutants`. Carry: dismissed: one fixer's reading, no second instance
+  - `gate-scoping.md`: `cost`: `tests/run.sh` keeps no log of a failed script (the lane log is overwritten), so `tests/features.py`'s seven failures cost a second 15-minute run to read. Carry: dismissed: one occurrence, not measured against a second
+  - `finding-propagation.md`: `unclear`: a dependency on a handed-off, unmerged predecessor (P2's mutants file) has no tree to land a carry in; it is named in this body only. Carry: dismissed: one occurrence, its predecessor has since merged
+=== #3812 R11-SEAM-actuation-release: actuation release seam [fixer-step-3]
+  design-note-section-2: contradiction: the approved note places the frequency and valve owners' registration in two pure modules, which `fixer.md` step 17 and the `layer_violations` gate refuse; the control is under Figures. Carry: dismissed: recorded above as pending owner confirmation
+  fixer-step-3: cost: `off_restore_race.py` imports a library that requires a repository root above it, so it cannot run from `$EXPORT`; the export's directory was copied under the checkout and removed. Carry: dismissed: one harness, stated with its command
+  finding-propagation: contradiction: the dispatch brief lists `R11-SEAM-actuation-writes` and `R11-SEAM-kernel-step` as valid carry targets, `carry_audit.py`'s group token admits upper case only and reads them as no marker (`UNROUTED`), and upper-cased they are refused as no group of `origin/main`'s roster or of `origin/handoff/audit-r10-roster`: no roster this checkout can read holds a round-11 group, so the three it
+  ci-autofix: cost: a new production module leaves every script that loads the coordinator UNDER-SCOPED and `body_push.sh` refuses a closures red, so 22 closures were re-recorded before the handoff; `tests/card.mjs` records only after `tests/plan_view.py`, which the predictor's one-script-at-a-time line does not say. Carry: dismissed: repaired in this diff
+=== #3837 R11-PRE-SHARED-FILES (part 2): r11 pre shared files p2 [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: `dev/audit/harnesses/claim_merge_mutants.py`, the driver's mutant harness, failed its own baseline at the merge base (`RESULT baseline_pass=0`), so a kill it reported was the runner's; no step runs it. Carry: dismissed: repaired in this pull request
+  - ci-autofix.md: cost: a `pr-contract.yml` step written outside `codeowners_gap.py`'s allowlist unpins every grader after it, and the first local signal was `field_coverage.mjs` (about 4 minutes) printing three `DEAD` entries that name the graders, not the step. Carry: dismissed: the step is rewritten in this pull request and `codeowners_gap.py`'s `admitted` answers per line in seconds
+  - fixer.md: cost: with `tools/pr/prepr.sh` in the diff (two comments), one `prepr.sh` run was stopped by this seat's two-hour background limit inside step 6d's strace of that script's self-test; the run was repeated detached from the limit. Carry: dismissed: roster carry 15 of this group already records this cost
+  - ci-autofix.md: cost: a `pr-contract.yml` run line that passes a shell variable `tools/pr/ci_predict.py`'s `RUN_TOKENS` does not map is predicted refused by the base's copy (`BOOTSTRAP`) though CI would run it; the predictor's self-test names the token, so the line was rewritten. Carry: dismissed: the line is rewritten in this pull request
+  - fixer.md: cost: two foreground starts of `pr_args.sh --self-test` (8 minutes each) wrote one output file and the interleaved result read `2 failed`; the clean re-run named the one real failure. Carry: dismissed: a seat's own run, repeated
+=== #3841 R11-SEAM-entity-service: published metadata and outcomes [tools/audit/briefs/fixer.md]
+  - dev/governance/roles/fixer.md: contradiction: the dispatch names `tools/audit/seat/bus.sh` for the two pushes. `bus.sh` has no verb that pushes a fixer's code head or body: its verbs are `push-verdict`, `push-design`, `push-design-verdict`, `dispatch`, `dispatch-handoff`, `rekey`, `confirm`, `post`, `adopt`, `adopt-from-main`, `orphans` and `watch`. `fixer.md` step 6 names `handoff/<topic>` for the code and `seat/b
+=== #3868 corpus_mirror: pace GraphQL item batches by query cost (owner tooling fix) [tools/audit/briefs/fixer.md]
+  fixer.md: unenforced: step 2 says `prepr.sh` draws only the first 40 mutants of added `.py` lines, and `mutant_run.py --diff` orders every line operator by line before any `STMT_DEL`, with a same-file self-test's lines in that order, so on this diff the 40 never reached `secondary_wait`, `query`, `s3`, `main` or any statement deletion, where two of the block's three survivors sat (the third, round -> int, is no opera
+=== #3883 R11-OWNER-STEP-KICK: anchor the post-swap heating floor on the space loop's wate [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: two fixer seats built R11-OWNER-STEP-KICK. Their heads `58a605d3a6` (the other local seat's ten commits from e6873a7fb1) and `f67fb20bae` (the stopped cloud seat, prepr rc 0), the reviewed `4c2f14778b` and the PR head `bdb3b6885d` are each an ancestor of `280a51a4cc` (`git merge-base --is-ancestor`, rc 0 for all four), so nothing is ported and nothing is dropped. `pump_arbiter.py` keeps 58a605d3a6's
+=== #3928 Tests-only pins for the plant model seam's 46 full-gate survivors (class I1, #37 [fixer-step-2]
+  - fixer-step-2: cost: a `mutation_table.py --anchor` re-take of a `tests/features.py` kill runs the whole script per site (`tests/closures.json` records 1616.7 s for it). So the 20 features.py kills were proven on `features_block.py` blocks, and those rows' reasons name the block. Carry: dismissed: the ledger's checks read a row's anchor, bytes and `old`, never its reason, and the block run applies the same mutant te
+=== #3977 test: R11 D3 pins for the solver seam [tools/audit/briefs/fixer.md]
+  - designer.md: contradiction: the dispatch brief inserts "You are the DESIGNER seat ... never production code" into a fixer payload whose roster brief says "no design is owed" (ADR-011); the insert follows the group's XL size. Carry: #3755
+  - fixer.md: cost: ten judge probes and two rigs locate their line by the baseline's line number and refuse at any later base; the brief's step 2 (run the judge's probe at the merge base) needs each re-keyed by hand. Carry: #3755
+=== #3978 test: R11 D3 pins for the sysid seam [fixer-step-2]
+  - fixer-step-2: unenforced: a ledger disposition covers every site under its anchor, so a killed wave key whose same-line twin is equivalent (`f030484a`: `44bb0ce0b258242c` killed, `sigma2 >= 0.0` equivalent) can carry neither a `killed_by` row (it would pin the twin) nor an `equivalent` triage (it would mislabel the kill); the anchor stays unpinned with its kill proven only here. Carry: dismissed: the anchor rule is
+=== #3984 cycle seam: part F minute trace and bundle readers (R11-SEAM-cycle-reporting p2) [tools/audit/briefs/fixer.md]
+  - finding-propagation.md: unenforced: `tools/audit/carry_audit.py`'s `GROUP_TOK` matches upper-case tokens only, so a marker naming a roster group with a lower-case part (R11-SEAM-learners) reads `UNROUTED`, never routed or bad: `python3 -I tools/audit/carry_audit.py check --body F` over a one-line `## Forward-carry` item ending in that marker prints `0 routed, 1 unrouted`, and the same item ending `dismissed: <two w
+  - fixer.md: contradiction: the brief has this branch start from R11-SEAM-cycle-reporting's merge, and the seat was dispatched at origin/main `7a9d34db47` with #3845 open; the branch is cut from #3845's head `2eaf6b1d29`, so every three-dot reading against origin/main carries part 1's diff (`closure.py select` reads MODE: FULL from part 1's `tests/case_closures.json`; `ci_predict.py` reads 36 `merge-subject-pr` refusa
+  - ratchet-budgets.md: cost: the approved note's extracted `DrawRange` row builder breached `class_excess_loc` by 5 with the class at `GOD_CLASS_LOC_LIMIT`; the view reads `as_dict()` instead. Carry: dismissed: resolved in this diff, no later stage is constrained
+  - defect-root-cause.md: unenforced: part F's `tools/replay/debug_replay.py` trace functions reached the port with nine mutants no gate check killed; `mutant_run.py`'s first 40 mutants in file order never reach `tools/replay/` behind `debugger.py`'s. Carry: dismissed: the checks are added in this diff
+=== #3992 Tests: pin the solver seam survivors, part 2 (R11-D3-PINS-solver-p2) [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: the four D3-g28 probes resolve the repository root only from their own path's parents, so run from the judge export (outside a checkout) each refuses with `no repository root above <path>`; the D3-g27 probes fall back to the working directory and run. Copying each into the checkout was the work-around. Carry: #3755
+=== #4007 R11-ARBITER-PLANT carries: move the frost-hold span to features_surface [tools/audit/briefs/fixer.md]
+  - `fixer.md`: cost: step 18, the parity proof for a span move (each check's outcome, name and detail at both ends, the later-reader census, the moved section's line-for-line output) has no in-tree instrument. It ran from a seat overlay, and every later mover (part B to the actuation seam script) needs it again. Proposal for round-end instrument triage: a `dev/audit/harnesses/span_move_parity.py` that runs both script
+  - `features_freeze.py`: unclear: its docstring and `CLAUDE.md` rule 2 name `--record` as the only sanctioned writer of the manifest, but it also drops a moved span's id from FROZEN `spans`. So a lines-down re-record after a move either trips budget-raise-gate or is written as `record()`'s `lines` with `spans` kept, which this branch did through `record()` itself. Carry: dismissed: proposal for round-end triage (a `--
+=== #4041 R11-D3-PINS-actuation: D3 test pins for actuation [fixer-step-2]
+  - fixer-step-2: cost: `tools/audit/seat/mutant_run.py`'s default git-archive copy cannot run `tests/features.py` (its NULL reads `KILLED NULL`, rc 3, at `ed3cc4c542`). A features.py drive therefore needs a checkout (`--in-place`, or a worktree as here), at about 1300 s a run. Carry: dismissed: `--in-place` is the driver's documented arm for a command the copy cannot run, and the cause inside features.py was not estab
+  - carry-audit: unenforced: prepr's `carry targets` line lists this group's valid `Carry:` groups in their roster spelling (`R11-D3-PINS-inputs`, `R11-D3-PINS-solver-p3`), but `tools/audit/carry_audit.py`'s `GROUP_TOK` (`\A[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\Z`) matches no token with a lower-case letter. Such a marker reads `UNROUTED`, and the upper-cased spelling reads `BAD-DEST ... is not a group of the roster`, so both c
+=== #4049 fixer.md step 2: mutation proof through mutant_run.py LINE_REVERT and --probe [fixer]
+  - fixer: stale: the dispatch's step ref `handoff-wip/r11-carry-fixer-contract-p2` held 63639140c5 (a BLOCKED commit of the merged part 2, pull request 4020), not an ancestor of a head cut from origin/main, so no step push could be a fast-forward and none was made; the ref is deleted after the body push as the brief directs. Carry: dismissed: a stale ref of a merged dispatch, removed by this seat's own cleanup step
+=== #4066 R11-OWNER-LEGAL-STRINGS: r11 owner legal strings [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: `mutant_run.py --probe` cannot prove a mutant in a JSON file. `--diff` draws no mutant on a JSON line (`--mutant 'custom_components/heatpump_optimizer/translations/sv.json:6 LINE_REVERT'` is refused with "is not a mutant this diff draws"). With `--spec`, rule B's inert edit appends a comment line, which leaves the file invalid JSON, so every check that parses it reads VACUOUS (`the killing check als
+  - carry_audit.py: contradiction: prepr.sh's `carry targets` line lists R11-SEAM-product-text as a valid `Carry:` target, but `carry_audit.py`'s group pattern `[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+` admits no lowercase segment, so a marker naming it reads UNROUTED (`check --body <body> --pr-group R11-OWNER-LEGAL-STRINGS` at origin/handoff/audit-r11-roster: the same item naming R11-CLOSEOUT-CLEANUP reads 2 routed, 0 unrouted;
+=== #4075 R11-CARRY-TOOLCHAIN (part 1): cut a designed group's parts by its approved desig [tools/audit/briefs/fixer.md]
+  - fixer.md: contradiction: the design's D (vi) names a roster `kind: text` carry mark the roster format cannot hold (figure above); raised, not built. Carry: R11-CARRY-TOOLCHAIN
+=== #4079 Record beat reads the thread; class_wait_s 900; HANDOVER seats cite standing.md [tools/audit/briefs/fixer.md]
+  - fixer.md: stale: the branch's own `tools/pr/prepr.sh` refuses `pinned graders` on `.github/workflows/release.yml`, a file this diff does not touch; main fixed that reader in 6290ef7733. The clean run is origin/main a181b4980a's `prepr.sh` (with its `prepr_receipt.py`) run on 4f7bab2f52 under `PREPR_SKIP_CLOSURES=1` (fixer.md step 5): `PRE-PR: 4f7bab2f52 ... rc=0`. `pr-contract` runs the base's copy. Carry: dismisse
+=== #4099 R11-RELAY-UPDATE-CONFLICT: a conflicted update goes to the fixer, a disposed ref [fixer-step-5]
+  fixer-step-5: cost: the first `PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` run at `9477cbbb85` refused `ci predict` on one arm, `SELFTEST SCOPE PARTIAL trace bg-update-pr.trace (step update-pr): its first process never exited`, the traced update-pr self-test cut short on this host; `python3 -I tools/ci/selftest_scope.py precheck --base 37086c73d85be71e3f64b801695be40ed9befa92` run alone printed `3 step(s) traced ['cloud
+=== #4119 R11-HOTFIX-CASE-CLOSURES: r11 hotfix case closures [tools/audit/briefs/fixer.md]
+  - fixer.md-step5: cost: prepr ran scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) as the hotfix brief orders; CI is the authority for the `MODE: FULL` scope. Carry: dismissed: the brief's own order, no process change asked
+=== #4130 R11-MUTATION-SURVIVOR-ROUTING: route every mutation survivor to a classification [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: the brief says `After: R11-CI-MUTATION-BUDGET`, but that predecessor has not merged. Its head is `handoff/r11-ci-mutation-budget` 6a9531af, the roster reads `not-started`, and the dispatch gave base 3f27f27d. Its diff touches `tests/mutation_table.py` and `nightly.yml` but neither `record_survivors` nor the `mutation-ledger-push` steps; its nearest hunk starts at the `slow:` job, 3 lines past this P
+  - fixer.md: cost: merge order with R11-MUTPIN-pump-arbiter (`handoff/r11-mutpin-pump-arbiter` 95ab2fe8). That head deletes the register row `pump_arbiter.py:hold CMP_BOUND 7549b59b`, and this PR adds `"owner"` inside the same row, so whichever merges second gets a conflict in `tests/mutation_survivors.json`; `git merge-tree --write-tree 95ab2fe8 HEAD` prints `CONFLICT (content): Merge conflict in tests/mutation_survi
+  - finding-propagation.md: cost: design §7 adds `tests/entities.py` and `tools/audit/enumerate.py` to this group's roster `files`, but the fire note forbids this seat to edit the roster. Carry: R11-MUTATION-SURVIVOR-ROUTING
+  - fixer.md: cost: this repair was done twice. The PR branch received the same INERT_EXCEPT repair (252865378b, d2a996e720, merged at 30b672d1, 2026-12-06 15:17Z) while this seat, dispatched for it at 41603df5, was running two `tests/entities.py` recordings of about 35 minutes each. prepr caught it only as a non-fast-forward against the PR branch. Carry: R11-MUTATION-SURVIVOR-ROUTING
+  - fixer.md: cost: `mutant_run.py --probe` cannot measure a kill by `tests/entities.py` in its default git-archive copy, because the script needs a git checkout and exits 1 on the unedited tree. That leaves `--in-place`, at twelve runs of about 30 minutes each, for ten mutants that the reviewer's out-of-tree driver kills in seconds. Carry: R11-MUTATION-SURVIVOR-ROUTING
+  - fixer.md: cost: the dispatch's setup line pins commit identity `hpo-fixer` while the brief's standing terms name `tvofi` (same email); this seat followed the setup line, so merge 9bcac193 is authored `hpo-fixer`. Its first cut (87245bf7) miscounted the dropped rows as seven; it was amended before handoff and the step ref moved by a lease-guarded non-fast-forward. Carry: dismissed: a record of this seat's run that c
+=== #4132 R11-DOCS-SUPPORTED-INSTALLS: the supported-installs matrix, derived from the cod [tools/audit/briefs/fixer.md]
+  dev/governance/roles/fixer.md: contradiction: the repair brief prescribed a stdlib-only enumerate.py (const.py by file path), which cannot pass the bare self-test, because every d12-installs gate is a production call that needs aiohttp, voluptuous or numpy. A seat earlier on 2026-12-06 stopped on it with a question, and the 10:50Z fire note re-dispatched the repair without answering. This head answers it with option
+  tools/audit/seat/failure_logs.sh: stale: it resolves the head with `gh pr view`, which this cloud seat's gh refuses (GraphQL), so it exited 2. The logs were read over REST (`commits/<sha>/check-runs`, `actions/jobs/<id>/logs`). Carry: dismissed: read over REST
+  dev/governance/roles/fixer.md: unclear: the brief's step ref handoff-wip/r11-docs-supported-installs held the previous seat's BLOCKED.md on a line that does not descend from 9ce0619f, so no fast-forward step push was possible and none was forced. Carry: dismissed: deleted after the return push, as the brief directs
+  dev/governance/roles/fixer.md: unclear: the 4132 repair2 continuation names the return ref handoff/r11-docs-supported-installs-4132-repair2, while PROMPT.md's step ref handoff-wip/r11-docs-supported-installs again held earlier seats' BLOCKED.md commits (ef8d218e) that this head does not descend from; the step pushes went to handoff-wip/r11-docs-supported-installs-4132-repair2, nothing was forced. Carry: dismissed: de
+=== #4138 R11-CI-MUTATION-BUDGET: plan the nightly mutation drain once and gate nightly la [fixer-d09, tools/audit/briefs/fixer.md]
+  fixer-d09: cost: `tests/entities.py` (tens of minutes) was not re-run by this seat; the merge changes no line of it beyond main's, and the scoped prepr (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) and `dev/audit/harnesses/r11_nightly_gate_block.py` passed at the head. CI is the authority. Carry: dismissed: the owner's scoped-prepr ruling, applied as written
+  fixer.md-step-5: cost: `tests/closure.py select` reads this diff `MODE: FULL` (`.github/actions/nightly-ha/action.yml` changes the gate itself), so the scoped run at each head was `tests/entities.py` whole, `tests/structure.py` and the block harness (`## Figures`), the rest left to CI. Carry: dismissed: the gate's own rule, applied as written
+  dispatch: cost: the red3 dispatch names a cloud comms standard (heartbeat, checkpoint, inbox) in ROUND-NOTES; ROUND-NOTES at f7c38adb24 holds the D12 owner order and the vacuous-probe note only, so no heartbeat or checkpoint ref was written and the seat's inbox ref was read once at start. Carry: dismissed: no standard to follow at that commit; named in the seat's return to the dispatcher
+=== #4159 R11-D12-curve-learner-surface: surface the heat-curve learner [tools/audit/briefs/fixer.md]
+  - fixer.md: contradiction: the brief's standing terms name the commit identity `tvofi`, but the seat's setup line pins `hpo-fixer`. The setup line was followed, so merge b6de46da is committed as hpo-fixer. Carry: dismissed: the seat's own setup line rules the identity, and the merge carries no authored code
+  - fixer.md: contradiction: the brief names tools/audit/seat/remerge_main.sh for the merge. That script pushes as the App through `app_push.sh --recarry`, which this seat may not do (it pushes refs only), and it stops at a claim-file refusal. So the merge was made by hand with the claimnotes driver installed, and the refused scenario was resolved as `## Head` states. Carry: dismissed: the brief's own push channel cove
+  - fixer.md: contradiction: the per-PR task's step 3 (touch nothing but the merge) excludes the commit that the standing terms' `mutation_table.py --pin-killed` would make, so it was not run. tests/doc_claims.py ran green in the scoped gate. Carry: dismissed: the per-PR task rules for this head
+=== #4166 R11-REINTAKE-unload-reap: the unload reap reintake [tools/audit/briefs/fixer.md]
+  - fixer.md-step-2: unenforced: SIGTERM to an in-place `mutant_run.py --spec` run (killed by PID) left a mutant in `custom_components/heatpump_optimizer/coordinator.py`. The run then went on to apply the next mutant after a manual `git checkout`, and the new forecast check caught it before any commit. Carry: dismissed: a local tool-use event, recorded; the tree at every pushed head is mutant-free (`git diff` empty bef
+=== #4168 Pin the solver seam's last 28 judged survivors (D3, part 3) [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: 20 of the 28 judge probes (D3-g14, D3-g17, D3-g19) locate their mutant by the baseline's line number and one rig (`_g14lib.horizon`) builds a `_Horizon` with `start_time=None`, which the landed `_build_dhw_requirements` dereferences; step 2 (run the judge's probe at the merge base) needed each re-keyed by hand, as part 1 reported. Carry: #3755
+=== #4172 plan: capacity pauses, capacity-aware replan and cost recalibration on the plan  [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: prepr ran with `PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1` (owner ruling 2026-12-05, scoped prepr only); closures-autofix covers the pull request. Carry: dismissed: the ruling sets this mode, nothing to route
+  - fixer.md: cost: the previous repair head `9ae9441f52` never reached origin; this seat rebuilt it by applying `git am -3` to the `RESUME.md` patches 2, 4, 5 and 7 over `4c01523a`. Patches 1, 3 and 6 were already on the branch as `173ac014d8`, `7d28869eee` and `52075e094a`. Carry: dismissed: the seat's return refs now carry the code, nothing to route
+=== #4173 R11-RECUT-dhw-charge-heat: the hot-water draw learner books each charge episode' [tools/audit/briefs/fixer.md]
+  - `fixer.md`: cost: one scratch mutation run here was first driven by an untracked wrapper script, which `mutant_run.py --probe` rightly reads as `VACUOUS` rule A; re-run with the tracked script as `--cmd`. Carry: dismissed: the probe's message names the fix
+  - `fixer.md`: cost: step 5's scoped gate met the features freeze (`dev/audit/harnesses/features_freeze.py`) only inside `tests/entities.py`, after a 13-minute run, where `python3 dev/audit/harnesses/features_freeze.py --check` answers in seconds. Carry: dismissed: one instance, and the freeze's own docstring states the rule
+  - `fixer.md`: cost: the re-fire asked for `tools/audit/seat/remerge_main.sh`, which pushes the merge to the PR branch as the App; this seat's brief allows only its return refs, and `git merge-tree --write-tree origin/main HEAD` was clean, so the merge was a local `git merge origin/main` with the `claimnotes` and ledger drivers installed (`env_drift.py --install-merge-driver`), the same merge without the push. Carry:
+  - `fixer.md`: cost: the brief's unscoped `python3 tests/mutation_table.py --pin-killed --base origin/main` drives 10 sites through 27 recorded closures (`tests/features.py` and `tests/entities.py` about 15 minutes per run here); stopped by this seat after 50 minutes with nothing written, as the previous seat's run was cut at two hours, and re-driven over the five fast closures above. Carry: dismissed: `mutation-autof
+=== #4175 R11-OUTSIDE-COP-SOURCE-P2: an observed-COP sensor, and a switch that turns the C [tools/audit/briefs/fixer.md]
+  - tests/run.sh: cost: the scoped gate runs about 70 minutes on this host (`tests/features.py` 1228 s, `tests/entities.py` 1080 s, `tests/stress.py` 616 s at `5c340a8214`), past the session's default 30-minute background limit; it was started with a 2-hour limit. Carry: dismissed: an environment limit, not a defect in the gate
+  - fixer.md#step-6: cost: origin/main moved to a conflicting tree twice during the repair (the orchestrator's inbox notes), so the mutation runs and the gate were re-taken at each merge head and the first two gate runs were stopped unfinished. Carry: dismissed: the contract's designed cost of a merge
+  - tests/closure.py: cost: the merge-main brief's `python3 tests/closure.py check` needs `--in-dir` (a full run's recordings), which a scoped seat does not produce; `closure.py selftest` ran inside the scoped gate's `run_always` instead. Carry: dismissed: a brief wording slip, not a defect in the instrument
+  - tests/config_flow_steps.py: cost: the merge with `cf026a6036` was textually clean in this file but semantically red (main's settings-index census meets this branch's two new `when` predicates); the merge-main brief's conflict list, measured with the drivers, could not show it, and only running the script did. Carry: dismissed: the designed cost of a merge, repaired in `57c8ed3224`
+  - PROMPT.md: contradiction: the routine's fire text pins `git config user.name hpo-fixer`, and the dispatch brief's standing terms say `tvofi`, both with the same noreply email. This pass's commits use `hpo-fixer`, the fire text's later pin. Carry: dismissed: a wording difference between two dispatch texts, recorded for the orchestrator
+=== #4179 Clamped installs: a cap under min power turns the pump off [fixer-design-test-home]
+  - replay-local-box: unenforced: `tests/replay.py` cannot read green in this cloud box at origin/main b6d33394 itself (Figures), so the brief's "it must pass" was checked as "fails identically at main". Carry: dismissed: a box-class limit, CI's replay lane grades the head
+  - fixer-design-test-home: contradiction: the design's evidence plan (b1447599, "Failing tests first, tests/features.py") names the frozen script; `features_freeze.py` refuses a new span there, and that showed only when `tests/entities.py` ran (961 s), after the span and its mutation runs were built on it. Carry: dismissed: the refusal names the seam script and its home rule, and this PR moved the span; the design not
+=== #4192 R11-OWNER-LANGUAGES: r11 owner languages [fixer]
+  - fixer: contradiction: the standing brief names commit identity `tvofi`, the seat fire `hpo-fixer`; commits use `hpo-fixer`, the seat-level line. Carry: dismissed: dispatch text, no tree change owed
+  - fixer: unclear: the brief said change nothing beyond `tests/features_surface.py`; the merged tree failed this PR's own language checks, so the semantic-merge commit carries main's new text into fi/nb/da (its own commit, for the delta reviewer). Carry: dismissed: semantic merge, reviewed in this delta
+  gate-scoping: cost: `tests/closures.json` entries for the three new catalogues were added by hand beside `sv.json`, not re-derived (a full re-derivation is Linux-only and slow); closures-autofix re-derives on the pull request. Carry: dismissed: closures-autofix owns the re-derivation
+=== #4193 R11-DX0-MIRROR-CURRENT: r11 dx0 mirror current [fixer-continuation]
+  fixer-continuation: contradiction: the start-up fetch at 00:32Z found no handoff-wip/r11-dx0-mirror-current, then the predecessor seat, still running, pushed a0273fa7d0 at 00:35Z and c44a1f2ea9 at 00:43Z; two seats built one topic and this seat's fast-forward was refused twice (merged both, never forced; reported on the comms ref at 00:46Z). Carry: dismissed: a dispatch event, reported to the orchestrator on the comm
+  cloud-graphql: cost: the agent proxy refuses GraphQL and the three alert endpoints (HTTP 403 at both ends), so a corpus measured in a cloud seat holds no S3 batch or alert content and only the owner's own launch reads them. Carry: dismissed: an environment limit of the cloud seat, not of the mirror
+=== #4199 R11-HOTFIX-CODESCAN-CARRIED: codescan_wait reads an earlier-attempt codeql job a [fixer-identity]
+  - fixer-identity: contradiction: the dispatch payload's setup line pins `git config user.name hpo-fixer`, while its standing terms say `user.name tvofi`. The commits use hpo-fixer, which the setup line names as the seat identity. Carry: dismissed: the dispatch payload is out of tree, and the orchestrator renders it
+=== #4200 R11-OWNER-FLOW-METER-HEAT-P2: r11 owner flow meter heat p2 [tools/audit/briefs/fixer.md]
+  - `fixer.md#2`: cost: `mutation_table.py --pin-killed --base origin/main` reads INCONCLUSIVE while main's `tests/guard_pins.py` is red, so this pass's new sites wait on mutation-autofix. Carry: dismissed: main's red, hotfix #4210 owns it
+  - `fixer.md#5`: cost: a full local `tests/entities.py` beside `tests/features.py` on one box ran its heartbeat timing checks under contention (19 min); the scoped prepr is the record. Carry: dismissed: the owner's scoped-prepr ruling already covers it
+  - `fixer.md#5`: cost: the seat's stored setup pins `user.name hpo-fixer`, while its PROMPT.md's standing terms say `tvofi`; both carry the same e-mail. This pass's commits use the setup's `hpo-fixer`. Carry: dismissed: setup text governs the seat identity; the e-mail is identical
+  - `fixer.md#2`: cost: the inline-read guard refused routine reads of the gate's own logs mid-run, so log summaries went through extractor subagents. Carry: dismissed: the routing guard is working as configured
+=== #4224 Raise the hot-water leg minimum by an approach learned per install (#3529) [tools/audit/briefs/fixer.md]
+  - prepr.sh: unclear: `PREPR_SKIP_CODE`, which the owner's ruling sets on every seat's prepr, also skips the sub-second no-copies step, so this PR's `tests / closures` red reached CI. Carry: dismissed: the step's placement is prepr's, outside this group's seam; recorded for the round-end friction triage
+  - gate-scoping.md: cost: the new module's closures took 27 recordings here (one `--single`, 24 with `--scripts-from`, `guard_pins.py` in a merged tree, and `arch_score_head.py`, about 33 min on three lanes; a four-lane run was lost to a container restart). Carry: dismissed: a new production module imported by a widely read one is re-recorded once, as gate-scoping.md states
+  - fixer.md: unclear: `mutation_table.py --pin-killed` refuses to write when HEAD moves during its run, and a run of about an hour was lost to a commit made beside it. Carry: dismissed: the refusal is the tool's stated behaviour; recorded so a later seat holds HEAD still for the run
+=== #4234 ci: absorb main's measured self-test reads [tools/audit/briefs/fixer.md]
+  - `fixer.md`: contradiction: the round's pre-handoff `mutation_table.py --pin-killed` and `features_plan.py` sentence check were not committed here: any commit on this head makes `selftest_absorb.py verify` refuse (the head must change the table alone, D2), and the diff adds no `.py` line to pin. Carry: dismissed: a commit would break the job's own automerge guard
+=== #4237 R11-D4-WHATIF-REFUSED-TEXT: a refused what-if never shows the server English (#3 [fixer-identity]
+  - fixer-identity: contradiction: the brief's standing terms say `git user.name tvofi`, and the scheduled seat prompt says to pin `hpo-fixer` before any commit. The commits are authored `hpo-fixer`, the seat prompt being the later and seat-specific instruction. Carry: dismissed: the seat prompt resolves it for this seat; the dispatch template is the orchestrator's
+  - frugal-routing: cost: the session's frugal routing guard refuses a sixth inline read or search per prompt, including log polls of the seat's own background runs, so waits were handed to subagents. Carry: dismissed: a session plugin, not repository policy
+=== #4240 R11-D0-SOLVER-BASINS-P2: the DHW path seeds its first space solve on the thermos [fixer-brief-identity, fixer-brief-closure-check, fixer-brief-pin-killed, tools/audit/briefs/fixer.md]
+  - freeze-closure-check: unclear: the brief's `python3 tests/closure.py check` requires `--in-dir`, so `python3 tests/closure.py selftest` ran in its place (`ALL 118 closure shrink pins PASSED`). `closure.py select --diff origin/main` reads `MODE: FULL`, because `.github/workflows/tests.yml` is in the diff, and that run is left to CI. Carry: dismissed: the brief's command line, not a tree defect
+  - freeze-pin-killed: cost: `python3 tests/mutation_table.py --pin-killed --base origin/main` was not run in this pass, because the pass adds no production line (V3). Carry: dismissed: `ci-autofix.md`'s `mutation-autofix` pins killed sites on the pull request
+  - mergemain5-pin-killed: cost: `python3 tests/mutation_table.py --pin-killed --base origin/main` was not run in this merge pass; the merge adds no production line the branch had not (it deletes `_dhw_space_starts`' all-off start and joins its signature), and the drawn LINE_REVERT is re-proved (W5). Carry: dismissed: `ci-autofix.md`'s `mutation-autofix` pins killed sites on the pull request
+  - mergemain4-closure-check: unclear: `python3 tests/closure.py check` requires `--in-dir`, so it cannot run bare; `closure.py no-copies` and prepr's closures arm (skipped under `PREPR_SKIP_CLOSURES`) are what ran. Carry: dismissed: the brief's command line, not a tree defect
+  - mergemain4-identity: unclear: the brief's standing terms name git user `tvofi`, the fire prompt pins `hpo-fixer`; f773db66b2 and 5c2e08034b are `hpo-fixer`'s, the fire prompt being the seat's own text. Carry: dismissed: `pr-contract` reads the pull request's author
+  - fixer-brief-identity: unclear: this pass's brief names git user `tvofi`, while the seat's fire prompt pins `hpo-fixer`. This pass's commits are `hpo-fixer`'s, because the fire prompt is the seat's own text. Carry: dismissed: `pr-contract` reads the pull request's author, not a commit's
+  - fixer-brief-closure-check: unclear: `python3 tests/closure.py check` needs `--in-dir`, so the closures arm of `ci_predict.py` ran in its place (Z7). Carry: dismissed: the brief's command line, not a tree defect
+  - mergemain-identity: unclear: the brief's standing terms name git user `tvofi`, the seat's fire prompt pins `hpo-fixer`; c51651cc72 is committed as `hpo-fixer`, the fire prompt being the seat's own text. Carry: dismissed: the author of a merge commit reaches no check; `pr-contract` reads the pull request's author
+  - mergemain-pin-killed: cost: `python3 tests/mutation_table.py --pin-killed --base origin/main` was not re-run at c51651cc72: the merge adds no production line (`git diff 6211b1272a HEAD -- custom_components/` is main's own delta), and the two runs at earlier heads of this branch exited without a table after 1500 s and 62 minutes. Carry: dismissed: `ci-autofix.md`'s `mutation-autofix` pins killed sites after the push
+  - mergemain-closure-check: unclear: the brief's `python3 tests/closure.py check` requires `--in-dir` (a derive's output directory), so it cannot run bare; the closures arm of `tools/pr/ci_predict.py` ran in its place (L3). Carry: dismissed: the brief's command line, not a tree defect
+  - fixer-brief-pin-killed: cost: at this head `python3 tests/mutation_table.py --pin-killed --base origin/main` (the coordinator's pre-handoff step) ran 1500 s under `timeout` and exited 124 while driving the 6 sites under `## Unpinned sites` (`PIN KILLED -- 6 new unpinned site(s) against 13ff565ec038 to drive`), pinning nothing; the sites stay with `mutation-autofix`. Carry: dismissed: `tests / mutation` above alread
+  - fixer.md-step-5: cost: the replay's headroom control derives the pull-request job's `timeout-minutes` from the owner budget, so a budget raise edits `.github/workflows/tests.yml` and puts the gate in `MODE: FULL`. Carry: dismissed: the control is the intended route, and its cost is one full run
+  - fixer.md-step-2: unclear: the drawn LINE_REVERT (`optimizer.py:5963` then, 6006 at this head) kills by a shifted positional argument, not by the seed set, so the reason-bearing proofs are hand mutants the instruments do not draw. Carry: dismissed: the hand mutants are under `## Mutation proof`
+  - fixer-brief-pin-killed: cost: `python3 tests/mutation_table.py --pin-killed --base origin/main` ran three times. Two runs were lost to container restarts. The first reached `MUTATION TABLE INCONCLUSIVE` on a real features.py red, which this diff fixed. The third read every baseline green except `tests/entities.py: rc=1 failed=5` in its own archive copy (the worktree reads `ALL 2947 ENTITY CHECKS PASSED`). It was st
+=== #4245 R11-RED-4174-BISECT: re-derive the owner replay cpu_ratio budget over the #3736  [fixer-identity]
+  - fixer-identity: contradiction: the fire pins git identity `hpo-fixer`, the brief's standing terms `tvofi`; this seat used the fire's. Carry: dismissed: pending owner confirmation, recorded here only
+  - prepr-closures: cost: run with `PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1` per the owner ruling; `closures-autofix` covers the pull request. Carry: dismissed: the owner's standing ruling, nothing to route
+=== #4249 Hybrid second heat source, part 3a: its state, two switches, store and learning- [dispatch/fixer-r11-outside-hybrid-source-p3a-4249-repair3/PROMPT.md]
+  - dispatch/fixer-r11-outside-hybrid-source-p3a-4249-repair3/PROMPT.md: stale: its step 4 names `python3 tests/closure.py check`, which takes a required `--in-dir` of recorded closure traces only CI's `tests / closures` job produces; this seat ran `python3 tests/closure.py selftest` and `select` instead and left `check` to CI. Carry: dismissed: CI's closures job runs it on every push of this head
+=== #4250 Check the typing pin against the latest stable Home Assistant in nightly-ha [tools/audit/briefs/fixer.md]
+  fixer.md: cost: `mutant_run.py --probe` reads `tests/entities.py` as red on the unedited head under its `PYTHONDONTWRITEBYTECODE=1`, so this diff's seven mutants ran by hand in seven worktrees, about 30 minutes at four in parallel. Carry: dismissed: no live group owns the mutation driver's environment (the one valid target is carries-open); recorded here for the round-end friction count
+=== #4265 A restart or reload no longer hands the pump select back to Heating + DHW: the u [fixer-step-3]
+  fixer-step-3: cost: the finder's harness, the contributor's per-restart CSV replay (`refs/heads/handoff-wip/r11-outside-restart-baseline-write-replay`, REPLAY.md), had not landed at this handoff: `git ls-remote origin 'refs/heads/handoff-wip/r11-outside-restart-baseline-write*'` lists only the step and comms refs. B is proved by the probe and the D12 matrix above. This seat does not fetch the attachment, which the pr
+=== #4276 R11-D12-clamped-floor part 1 of 2: the clamped install's floor in the cap source [fixer-step2-features-block, fixer-step3-harness-clock]
+  - fixer-step2-features-block: cost: `tools/audit/seat/features_block.py` runs blocks of `tests/features.py` only (its `_main` path and its `R = Results("Feature modules")` anchor). This group's spans live in `tests/features_plan.py`, whose whole run took 6m18s at fd25b8ba against 1m14s for the two spans alone, so the mutation proofs ran through this PR's harness `block` arm. Carry: dismissed: a per-group block arm co
+  - fixer-step3-harness-clock: stale: `clamped_caps_matrix.py` (and #4179's `axes_probe.py`, whose body says so) prices from `now`, so the same tree read `breach_c` 3.701, 3.717 and 3.692 across runs, and a flat-cap variant read 2 steps over at one moment and 0 at another. Taken minutes apart, a base/head pair shows false moves. The figures above come from base and head started together. Carry: dismissed: the harness i
+  - repair-4276-scope: stale: the repair seat ran no `tests/mutation_table.py --pin-killed`. The 22 sites it would drive are the reviewed change's, each already disposed under `## Unpinned sites`, and the repair brief limits this pass to block items (a) and (b); the repair adds no table site (`vacuous_probe.py` at 66de01d5: rule A 0, B 0, C 0). Carry: dismissed: `mutation-autofix` pins those sites on the pull request (
+  - mergemain-4276-pin-killed: stale: `python3 tests/mutation_table.py --pin-killed --base origin/main` was started at the merged head and was still in its per-script baselines (env_drift alone 143 s) when prepr came back clean; the seat handed off at that first clean head as its brief orders. The merge adds no table site (its only hand edit is an import line; prepr's step 6d lists 12 sites, all disposed under `## Unpi
+  - repair2-pin-killed: stale: `python3 tests/mutation_table.py --pin-killed --base origin/main` was started at `f55d4caa5f`'s tree at 17:46Z and was still driving mutants (four workers, past its per-script baselines) when prepr came back clean at 18:18Z; the seat handed off at that first clean head as its brief orders. repair2 adds no table site (its production edits are two docstring sentences), and the 12 sites are
+  - repair2-prepr-closures: stale: prepr ran with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` under the owner's scoped-prepr ruling; repair2 moves no closure (`tests/closures.json` untouched). Carry: dismissed: `closures-autofix` covers the pull request
diff --git a/dev/audit/rca/r11-friction-families/fixer-friction-B.txt b/dev/audit/rca/r11-friction-families/fixer-friction-B.txt
new file mode 100644
index 0000000000..6fef361240
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/fixer-friction-B.txt
@@ -0,0 +1,54 @@
+=== #4298 R11-OWNER-SCENARIO-SAVINGS: counterfactual scenario savings tracking, backfill a [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: the standing terms' `python3 tests/mutation_table.py --pin-killed --base origin/main` at `a16a453081` was stopped by its pid after 15 min with no mutant driven (`301 new unpinned site(s) ... to drive`; per-driver baselines first, e.g. `baseline tests/env_drift.py: rc=0 failed=0 279s`), wrote nothing (`git status --short` empty); `tests / mutation-autofix` pins the same killed sites on the pull reque
+  - fixer.md: cost: prepr ran scoped with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` (owner ruling), its closures step not run here. Carry: dismissed: closures-autofix covers the pull request
+=== #4301 R11-OUTSIDE-WOOD-MASONRY-HEATER: room-side masonry/stove heat sources (part 1, # [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: the merge-main brief's `tests/mutation_table.py --pin-killed --base origin/main` was not run at this head: the merge authors no line outside the conflict hunks, each hunk a union of lines already on one side, and the previous seats' runs of it took 72 min to 11 h on this host class. Carry: dismissed: the CI lane `mutation-autofix` is the documented pinning route (ci-autofix.md).
+  - fixer.md: cost: under `cloud-setup.sh --kernels`, `tests/features_plan.py` and `tests/entities.py` run serially per kernel class; their results are in the figures section, or named there as not finished. Carry: dismissed: CI runs every kernel class.
+  - fixer.md: contradiction: the brief's standing terms name `git user.name tvofi`; the fire body pins `hpo-fixer` before any commit, which this head's commit carries. Carry: dismissed: the fire body is the later, per-seat instruction; the relay re-authors on update.
+  - ci-autofix.md: cost: `--pin-killed` over all 35 recorded drivers was still baselining at 100 min (`tests/features.py` alone 1471 s) and was stopped by PID; the pins came from six rounds over the 15 fast drivers, about 11 h of wall clock, and one round's 41 pins were discarded because a commit moved HEAD mid-run (`PIN KILLED REFUSED: HEAD moved ... nothing written`). Carry: dismissed: the CI lane is the documented r
+  - fixer.md: cost: the brief's `tests/mutation_table.py --pin-killed --base origin/main` ran 72 minutes on this host and was still baselining its 32 drivers (`tests/features.py` alone 1368 s) with 186 sites to drive; it was stopped by PID and pinned nothing, so the sites go to `mutation-autofix`. Carry: dismissed: the CI lane is the documented pinning route (ci-autofix.md).
+  - gate-scoping.md: cost: prepr ran with `PREPR_SKIP_CLOSURES=1` (owner ruling, triage s6-batch194 P616). Carry: dismissed: closures-autofix covers the pull request.
+  - fixer.md: cost: the frugal routing guard (`.claude` plugin hook) refused inline reads past five per prompt for the whole seat, including reads of this seat's own test logs; each read went through a reader subagent. Carry: dismissed: a harness setting outside this repository's policy, recorded for the seat's cost.
+  - fixer.md: cost: `tests/mutation_table.py --pin-killed --base origin/main` was not run: this round adds no production line, and the previous rounds' runs of it took 72 min to 11 h on this host class. Carry: dismissed: the round's mutants are hand mutants of production lines the new checks read, pasted under the mutation proof; `mutation-autofix` pins added production sites.
+  - fixer.md: cost: `tests/mutation_table.py --pin-killed --base origin/main` was not run at `1d8b636bb4`. This round adds no production, test or comment line, only the two regenerated D6 register files. The 40-word sentence check (`tests/doc_claims.py`) has no new sentence to read; the CI replay ran `tests/doc_claims.py` green at `a2d5603c2a`. Carry: dismissed: no added site or sentence to pin or shorten.
+  - fixer.md: cost: each run of `tests/stress.py` alone took about 11 min on this host, and the merge-base control took the same. Carry: dismissed: the control is what separates this PR's cost from main's.
+=== #4308 R11-N-CONFOUNDED-LEARNER: barrier unplanned DHW learner consumers and add RCA (# [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: the dispatch's unscoped `python3 tests/mutation_table.py --pin-killed --base origin/main` built baselines for every script in scope (`env_drift.py --all` among them) and was stopped after 5 min; the scoped form under `## Unpinned sites` was run instead. Carry: dismissed: seat cost choice, recorded for the reviewer
+  - fixer.md: stale: `tools/audit/seat/failure_logs.sh 4308` exits 2 in a cloud seat: it reads the head through `gh pr view` (GraphQL), which this environment refuses; the job logs were read over REST instead. Carry: dismissed: environment constraint, REST fallback used
+  - fixer.md: unclear: the dispatch quoted `a3:*`/`a4:*` `FAIL` lines as the entities red; they are entities.py's negative controls, green in the same job. The real refusal is in the summary block above `4 of 3107 ENTITY CHECKS FAILED`. Carry: dismissed: dispatcher read, corrected here
+=== #4314 AI setup assistant, part 2: suggest settings from an exported brief [tools/audit/briefs/fixer.md]
+  - fixer.md: cost: step 5: `PREPR_SKIP_CLOSURES=1` used for `tools/pr/prepr.sh` per the brief; `tests/run.sh` in the diff makes the gate `MODE: FULL`, so closures-autofix and CI own the recordings. Carry: dismissed: the owner's ruling (triage s6-batch194 P616) directs it
+  - fixer.md: contradiction: the stored seat prompt pins `git config user.name hpo-fixer` while the resume brief names `tvofi`; this seat kept `hpo-fixer` (same e-mail) as the earlier commits on this branch do. Carry: dismissed: identity recorded, no rule changed
+=== #4315 replay cost: the replay_cuts verdict substitutes the perturbed first cut (class  [fixer-step-5]
+  - fixer-step-5: contradiction: fixer.md step 5 asks for a split as "a WIP handoff until p1 is on main". This seat's brief deletes the step ref after the return, and it gives the seat one topic. So p2 is carried to its own group, for dispatch from main after this merges, rather than held as WIP. Carry: R11-REPLAY-COST-CLASS-RULE
+=== #4317 replay cost: the nearest outer class, bounded per-class supersession and the 3a9 [fixer-step-5]
+  - fixer-step-5: contradiction: `refs/heads/handoff-wip/r11-replay-cost-class-rule` still held p1's BLOCKED commit 5161cb8d1a, which is not an ancestor of a branch cut from main. The brief's "fast-forward only" step pushes could not land there, and auto mode refused deleting the stale ref. Steps were not step-pushed; the return went to `handoff/` directly, which fast-forwards from p1's merged head. Carry: dismissed: o
+=== #4319 replay cycle_cost: loop-thread creep paid in code (entity._finite exact types) [tools/audit/briefs/fixer.md]
+  - fixer.md#2: cost: `mutant_run.py --probe --mutant '<site>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/entities.py'` printed `VACUOUS ... rule B: the killing check fails on the unmutated head (... exited 1 on the unedited tree)` for every `entity.py` site, under both `--copy-tree` and `--in-place`, while the same command run directly in that checkout printed `ALL 3109 ENTITY CHECKS PASSED`. A copy without `.gi
+=== #4330 hybrid source: the sensor and the plan chart price pump heat at one COP [fixer]
+  - gate-scoping: cost: `./tests/derive_closures.sh --single tests/entities.py` did not finish inside the session's 30-minute background-task cap, so `tests/closures.json` gained `dev/programme/carries/carry-4001.json` under `tests/entities.py` by hand, the path its `git ls-files dev/programme/carries/` read lists; closures-autofix re-derives it on the pull request. Carry: dismissed: closures-autofix covers the repair
+  - fixer: contradiction: the seat's brief names two topics: its output section and seat key `r11-hybrid-p5-4330-d12`, its per-PR task `r11-outside-hybrid-source-p5-4330-d12`. This return uses the output section's, the refs the stop channel names. Carry: dismissed: one return, refs under the output section's topic
+=== #4335 ci: fix the five open code-scanning alerts at their root [tools/audit/briefs/fixer.md]
+  closure.py: unclear: the brief names `tests/closure.py check`, which requires `--in-dir` (recorded traces) and was not run; `closures.json` is unmoved by this head and `no-copies` ran. Carry: dismissed: closures-autofix and CI's closure job cover the recorded closures
+  dispatch: unclear: the brief's per-PR task says to hand off on topic `r11-hotfix-codescan-1217`, while its output section names `r11-hotfix-codescan-4335-redos` for every return ref; this head is on the latter. Carry: dismissed: the relay reads the topic the seat's output section names
+  fixer.md: unclear: mutant_run.py refuses LINE_REVERT on every site of this diff (tests/ and dev/ are outside its draw, and seat_gen.py:36 is a continuation line), so every proof here is a hand mutant. Carry: dismissed: the contract's HAND-OWED clause covers it
+  standards_scorecard.py: stale: the round-4 harness cannot run in the tree (d11lib is not beside it, and its COMMAND names tools/audit/round4/D11/), so its own run could not be made as the brief asked. Carry: dismissed: round-4 evidence outside this hotfix; the touched function runs in the new harness
+  codeql_scope.py: contradiction: `stand-in` is truthful only when the diff is inert to the extractor (its own docstring, O17's premise), but `decide()` also skips a `.py` diff outside `custom_components/` and `.github/` (C7b); such a diff that moves or fixes an alerted line then reads the base's alerts as new ones in changed code, as at check-run 154864437233. Carry: dismissed: codeql_scope.py is outside this hotfix's
+  codeql_scope.py: cost: auto mode refused unpacking and running the CodeQL CLI bundle locally, so the claim that the five alerts stay closed rests on the harness's NESTED and pump rows, not on a CodeQL run. Carry: dismissed: CI's CodeQL on the next main push is the authority
+  fixer.md: contradiction: the brief's standing terms name git user.name `tvofi`, and the scheduled prompt names `hpo-fixer`. Commits here use `hpo-fixer`. Carry: dismissed: identity pinned by the scheduled prompt, the more specific instruction
+=== #4338 fix: integration unload no longer fails after a setup that did not finish [fixer-identity]
+  - fixer-identity: contradiction: the scheduled fire pins the git identity `hpo-fixer`, while PROMPT.md's standing terms say `tvofi`. The fire's line was followed. Carry: dismissed: the fire prompt is the later instruction; both use the same noreply email.
+  - frugal-routing: cost: the session's inline-read guard refused every read after the fifth, including reading back this seat's own edits, so every read went through subagents. Carry: dismissed: a harness setting outside this repository.
+=== #4339 fix: comfort options accept a holiday pair within the new comfort band [tools/audit/briefs/fixer.md]
+  - dev/governance/rules/ci-autofix.md: cost: at `cc059ebd50a0c3404ec2d6a815ea59a9e85e3755`, `python3 tests/mutation_table.py --pin-killed --base origin/main` was stopped by this seat's 230 s bound during driver baselines, as at the previous head. This delta adds no production line, and the head carries the bot's pin commit. Carry: dismissed: no new site, and the CI lane pins.
+  - dev/governance/rules/gate-scoping.md: cost: prepr was run with `PREPR_SKIP_CLOSURES=1` (owner ruling, triage s6-batch194 P616), and closures-autofix covers the pull request. Carry: dismissed: owner-ruled.
+  - dev/governance/roles/fixer.md: contradiction: the seat's role text says `git config user.name hpo-fixer`, while the brief's standing terms say `tvofi`. The commits carry `hpo-fixer` / `70032254+tvofi@users.noreply.github.com`, the seat text's pinning. Carry: dismissed: the email is the same, and the seat text is the later and more specific instruction.
+  - dev/governance/roles/fixer.md: cost: `mutant_run.py --probe` with the default `--copy-tree` reads `VACUOUS rule B` for any killing check that runs `git` (here `tests/entities.py`), because the archive copy has no `.git`. `--in-place` measures it at about 3x the time. Carry: dismissed: `--in-place` exists for this case.
+  - dev/governance/rules/ci-autofix.md: cost: `mutation_table.py --pin-killed` runs every changed-line mutant through each driver whose closure holds `optimizer.py`. Its baselines alone took `tests/features.py` 1655 s and `tests/entities.py` 1319 s here, and the session's 2 h background limit stopped it before any pin. The 7 sites are left to `mutation-autofix`. Carry: dismissed: the CI lane exists for this, and the br
+  - dev/governance/rules/gate-scoping.md: cost: `GATE_SCOPE=auto bash tests/run.sh` over 37 scripts outran the session's 30 min background cap after `features.py` (1210 s alone). The rest ran script by script in a second worktree at the same head. Carry: dismissed: CI is the authority, and scoped prepr is the owner-ruled local gate.
+=== #4340 fix: monthly savings no longer report unavailable [fixer-pin-killed]
+  - fixer-pin-killed: contradiction: the batch's standing terms ask the seat to run `python3 tests/mutation_table.py --pin-killed --base origin/main` before the handoff. `fixer.md` step 2 says `--pin-killed` is `ci-autofix.md`'s. I started it and stopped it after about 70 minutes: it was still on its per-driver baselines (`tests/features.py` 1058 s, `tests/entities.py` 1149 s) and had pinned nothing. The six sites are
+=== #4353 Room-source entity roles appear as setup role slots [tools/audit/briefs/fixer.md]
+  - `dev/governance/roles/fixer.md`: cost: `mutation_table.py --pin-killed` took about 56 min for one mutant, because its drivers include `tests/features.py` (1276 s baseline) and `tests/entities.py` (1225 s). Its result is refused when the head moves during the run, and the closures re-record, which also ran about 17 min, moved it. Carry: dismissed: sequencing, not a defect; the pin falls to `mutation-autofix`.
+=== #4354 Pump and power-guard rails follow a delivered holiday or away setback floor [tools/audit/briefs/fixer.md]
+  - dev/governance/roles/fixer.md: cost: the coordinator's pre-handoff `python3 tests/mutation_table.py --pin-killed --base origin/main` drove 35 drivers per mutant here; its first of 25 mutants had not finished after 37 minutes on a 4-core container, so it was stopped by PID and the pinning left to `mutation-autofix`, which fixer.md step 2 names as its owner. The stale `killed_by` rows it refused on (13, sites this re
diff --git a/dev/audit/rca/r11-friction-families/friction_dump.mjs b/dev/audit/rca/r11-friction-families/friction_dump.mjs
new file mode 100644
index 0000000000..54fabdb8ad
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/friction_dump.mjs
@@ -0,0 +1,19 @@
+// node friction_dump.mjs <repo-root> <cache.json> <regex>: each merged PR body's `## Friction`
+// lines whose policy_lint frictionKey matches <regex> (keyed by the tool's own statsHistogram).
+import fs from 'fs'
+import path from 'path'
+const [root, cacheFile, pat] = process.argv.slice(2)
+const pl = await import(path.join(root, 'tools/policy/policy_lint.mjs'))
+const cache = JSON.parse(fs.readFileSync(cacheFile, 'utf8'))
+const rx = new RegExp(pat)
+for (const [prs, f] of Object.entries(cache.prReads)) {
+  const pr = Number(prs)
+  const h = pl.statsHistogram([{ pr }], new Map([[pr, f]]), [])
+  const keys = [...h.friction.keys()].filter((k) => rx.test(k))
+  if (!keys.length) continue
+  const body = String(f.body ?? '')
+  const at = body.search(/^## Friction\s*$/m)
+  const sec = at < 0 ? '' : body.slice(at).split(/\n## /)[0]
+  console.log(`=== #${pr} ${String(f.title).slice(0, 80)} [${keys.join(', ')}]`)
+  console.log(sec.split('\n').slice(1).filter((l) => l.trim()).map((l) => '  ' + l.slice(0, 420)).join('\n'))
+}
diff --git a/dev/audit/rca/r11-friction-families/head-kind.txt b/dev/audit/rca/r11-friction-families/head-kind.txt
new file mode 100644
index 0000000000..36487dbc34
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/head-kind.txt
@@ -0,0 +1,4 @@
+merge(control) 660 {'main': 416, 'own': 202, 'bot': 42} {'main': '63%', 'own': '31%', 'bot': '6%'}
+RED-family 114 {'main': 74, 'own': 31, 'bot': 9} {'main': '65%', 'own': '27%', 'bot': '8%'}
+mutation-vacuous 82 {'own': 24, 'main': 55, 'bot': 3} {'own': '29%', 'main': '67%', 'bot': '4%'}
+class-open 78 {'own': 31, 'main': 41, 'bot': 6} {'own': '40%', 'main': '53%', 'bot': '8%'}
diff --git a/dev/audit/rca/r11-friction-families/head_kind.py b/dev/audit/rca/r11-friction-families/head_kind.py
new file mode 100644
index 0000000000..bdf3caa3a5
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/head_kind.py
@@ -0,0 +1,43 @@
+"""head_kind.py <repo> <per-pr.tsv>...: for each blocked verdict, what made the head it blocked:
+main (a merge whose second parent is on origin/main), handoff (another merge), bot (`ci: ` subject or
+bot author), own (any other commit), unread. Tallied per verdict word, with `merge` verdict heads as
+the control population."""
+import subprocess
+import sys
+from collections import Counter, defaultdict
+
+repo = sys.argv[1]
+RED = {"ci-red", "introduced-red", "tests-red", "test-red", "red-check", "red-head", "required-red",
+       "ci-red-inherited", "code-red", "inherited-red", "self-test-red", "ci-unread"}
+
+
+def git(*a):
+    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
+
+
+def kind(h):
+    r = git("log", "-1", "--format=%an%x09%s%x09%P", h)
+    if r.returncode:
+        return "unread"
+    an, s, ps = r.stdout.strip().split("\t")
+    ps = ps.split()
+    if len(ps) > 1:
+        return "handoff" if git("merge-base", "--is-ancestor", ps[1], "origin/main").returncode else "main"
+    if s.startswith("ci: ") or "bot" in an.lower():
+        return "bot"
+    return "own"
+
+
+tab = defaultdict(Counter)
+for f in sys.argv[2:]:
+    for line in open(f):
+        p = (line.rstrip("\n").split("\t") + [""] * 5)[:5]  # a stripped trailing empty column
+        if len(p) < 5 or not p[3]:
+            continue
+        for at, w, h in (v.split("|") for v in p[3].split(" ; ")):
+            group = "RED-family" if w in RED else ("merge(control)" if w == "merge" else w)
+            if group in ("RED-family", "merge(control)", "class-open", "mutation-vacuous"):
+                tab[group][kind(h)] += 1
+for g, c in tab.items():
+    n = sum(c.values())
+    print(g, n, dict(c), {k: f"{v / n:.0%}" for k, v in c.items()})
diff --git a/dev/audit/rca/r11-friction-families/loop_ledger_dir.txt b/dev/audit/rca/r11-friction-families/loop_ledger_dir.txt
new file mode 100644
index 0000000000..6f8c0445b9
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/loop_ledger_dir.txt
@@ -0,0 +1,20 @@
+round 9 (dev/programme/rosters/wave-r9-groups.json)
+  escapes 0 by found_by {} by owned_by {}
+  injected 0 (external 0, original 0; per production merge: round_metrics.py's denominator)
+  refix unread (14 of 14 owing groups unrecorded: R9-F1.2, R9-F1.4, R9-F2.1, R9-F2.2, R9-F3.1 ...)
+  loop unread (14 of 14 owing groups unrecorded: R9-F1.2, R9-F1.4, R9-F2.1, R9-F2.2, R9-F3.1 ...)
+  hotfix share 0 of 157 merged (0%)
+round 10 (dev/programme/rosters/wave-r10-groups.json)
+  escapes unread (48 of 48 owing groups unrecorded: R10-HOTFIX-AWAY-SETBACK, R10-HOTFIX-AWAY-LIVE, R10-HOTFIX-LEARNER-INPUTS, R10-HOTFIX-PREHEAT-LABEL, R10-HOTFIX-AWAY-PRESENCE ...)
+  injected unread (48 of 48 owing groups unrecorded: R10-HOTFIX-AWAY-SETBACK, R10-HOTFIX-AWAY-LIVE, R10-HOTFIX-LEARNER-INPUTS, R10-HOTFIX-PREHEAT-LABEL, R10-HOTFIX-AWAY-PRESENCE ...)
+  refix unread (123 of 123 owing groups unrecorded: R10-FEEDS, R10-NIGHT-FOLDS, R10-INPUT-STALENESS, R10-LIVESTATE, R10-STALE-PATHS ...)
+  loop unread (11 of 11 owing groups unrecorded: R10-FEEDS, R10-NIGHT-FOLDS, R10-INPUT-STALENESS, R10-LIVESTATE, R10-STALE-PATHS ...)
+  hotfix share 64 of 497 merged (13%)
+round 11 (dev/programme/rosters/wave-r11-groups.json)
+  escapes unread (19 of 19 owing groups unrecorded: R10-START-COUNTER-EDGES, R11-OUTSIDE-HONEST-STARTS-RUNS, R11-OUTSIDE-CONTRIBUTOR-CYCLE-P3, R11-OUTSIDE-HONEST-STARTS-RUNS-P2, R11-OUTSIDE-HONEST-STARTS-RUNS-P3 ...)
+  injected unread (19 of 19 owing groups unrecorded: R10-START-COUNTER-EDGES, R11-OUTSIDE-HONEST-STARTS-RUNS, R11-OUTSIDE-CONTRIBUTOR-CYCLE-P3, R11-OUTSIDE-HONEST-STARTS-RUNS-P2, R11-OUTSIDE-HONEST-STARTS-RUNS-P3 ...)
+  refix unread (29 of 29 owing groups unrecorded: R10-START-COUNTER-EDGES, R11-OUTSIDE-HONEST-STARTS-RUNS, R11-OUTSIDE-CONTRIBUTOR-CYCLE-P3, R11-HOTFIX-FIGURE-BLOCK-BASE, R11-HOTFIX-SELFTEST-FLAKE-ARMS ...)
+  loop unread (4 of 4 owing groups unrecorded: R11-HOTFIX-FIGURE-BLOCK-BASE, R11-HOTFIX-SELFTEST-FLAKE-ARMS, R11-HOTFIX-POLICY-DOCS-TIMEOUT, R11-RCA-SELFTEST-TABLE-DRIFT)
+  hotfix share 9 of 109 merged (8%)
+weeks unread (no roster history: --dir, or git blame failed)
+gate_reds unread (no --runs directory)
diff --git a/dev/audit/rca/r11-friction-families/perpr-A.tsv b/dev/audit/rca/r11-friction-families/perpr-A.tsv
new file mode 100644
index 0000000000..e2b0571231
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/perpr-A.tsv
@@ -0,0 +1,565 @@
+3451	2026-11-15T09:39:54+01:00		2026-11-11T09:38:06Z|merge|4c24160f3a ; 2026-11-11T17:31:35Z|merge|9c5485e367 ; 2026-11-12T05:03:32Z|merge|4b43164c06 ; 2026-11-13T02:05:14Z|merge|dcf5e329dc ; 2026-11-13T20:50:44Z|introduced-red|467f58500d ; 2026-11-15T04:02:58Z|merge|7f4a9be89c ; 2026-11-15T07:47:19Z|ci-red|93ba227138 ; 2026-11-15T08:22:40Z|merge|93ba227138	r10-process-slim-1=1 ; r10-process-slim-2=1 ; r10-process-slim-3=1 ; r10-process-slim-4=1 ; r10-process-slim-5=1
+3521	2026-11-15T07:21:05+01:00		2026-11-12T21:31:30Z|merge|b372f8e935 ; 2026-11-15T00:40:20Z|self-test-red|35ebd383cd ; 2026-11-15T06:14:37Z|merge|d7b307f04c	prepr-ci-predict=1 ; brief=1 ; fixer-step-6=1 ; prepr-6d=1
+3551	2026-11-15T16:35:13+01:00		2026-11-13T12:08:56Z|mutation-vacuous|552638f8dc ; 2026-11-13T13:57:55Z|introduced-red|ef7e3373e7 ; 2026-11-14T00:59:28Z|root-cause-unrecorded|0f191f49a8 ; 2026-11-14T22:30:35Z|mutation-vacuous|00a470f7b7 ; 2026-11-15T15:24:37Z|merge|d95a2bc761
+3566	2026-11-16T01:15:38+01:00		2026-11-14T01:52:03Z|ci-red|d9677a53d5 ; 2026-11-15T23:15:06Z|merge|2407a4ed50
+3593	2026-11-15T08:44:38+01:00		2026-11-15T07:38:34Z|merge|5723ce192e	dev/governance/roles/designer.md=1 ; tools/audit/briefs/fixer.md=3 ; figure_block.py=1
+3598	2026-11-15T22:29:46+01:00		2026-11-15T13:36:40Z|mutation-vacuous|a945275dd0 ; 2026-11-15T21:16:51Z|merge|e4edcd794d	policy-docs-timeout=1 ; ha_floor.py=1 ; D6-claims-harness=1
+3602	2026-11-16T20:03:07+01:00		2026-11-16T15:16:42Z|merge|bca2e13825	tools/audit/briefs/fixer.md=1 ; dev/governance/roles/design-review.md=1 ; .claude/rules/finding-propagation.md=1 ; tools/audit/briefs/orchestrator.md=1
+3606	2026-11-15T07:16:03+01:00		2026-11-15T05:10:54Z|class-open|680f34d3d2 ; 2026-11-15T06:06:21Z|merge|1617c879d0
+3607	2026-11-15T07:33:14+01:00		2026-11-15T06:27:09Z|merge|fb1e1f7857
+3608	2026-11-19T07:38:01+01:00		2026-11-15T10:20:52Z|merge|c200ad654e ; 2026-11-18T15:00:00Z|merge-resolution|9371c9e6a3 ; 2026-11-19T00:52:07Z|merge|8ad37dc999
+3609	2026-11-15T11:40:56+01:00		2026-11-15T10:37:39Z|merge|caa32492bc
+3610	2026-11-15T12:57:23Z
+3611	2026-11-15T15:47:56+01:00		2026-11-15T13:22:40Z|introduced-red|f460c3a2b3 ; 2026-11-15T14:40:32Z|merge|d0704b6718
+3612	2026-11-15T19:03:18+01:00		2026-11-15T14:22:50Z|class-open|56a8a61b92 ; 2026-11-15T17:55:20Z|merge|54a0f39d13
+3613	2026-11-15T15:36:48+01:00		2026-11-15T14:30:12Z|merge|62abeb4849
+3614	2026-11-15T20:56:03+01:00		2026-11-15T14:30:31Z|class-open|6dc42ccc26 ; 2026-11-15T18:33:13Z|merge|a59a124a6d
+3615	2026-11-15T17:10:09+01:00		2026-11-15T15:16:42Z|merge|6606a53561
+3617	2026-11-15T16:31:08+01:00
+3618	2026-11-15T20:51:13+01:00
+3619	2026-11-15T18:34:50+01:00		2026-11-15T17:08:22Z|merge|419fd6d2c4
+3620	2026-11-16T07:35:48+01:00		2026-11-15T17:39:29Z|tests-gap|e1e3197e3a ; 2026-11-15T20:30:35Z|tests-gap|6f4b8cd7b7 ; 2026-11-16T04:37:54Z|merge|86a88d394c
+3621	2026-11-15T20:35:07+01:00		2026-11-15T17:40:08Z|merge|d1051479c6
+3622	2026-11-16T05:16:31+01:00		2026-11-15T22:01:10Z|class-open|2aff0cc4fe ; 2026-11-15T23:45:19Z|merge|7b687a4819 ; 2026-11-16T02:16:23Z|merge|b0f13c832f
+3624	2026-11-15T22:11:41+01:00		2026-11-15T20:30:54Z|merge|161689a939
+3625	2026-11-16T07:54:51+01:00		2026-11-16T00:18:04Z|class-open|673af8e989 ; 2026-11-16T03:13:58Z|class-open|5fd0fc5373 ; 2026-11-16T06:41:11Z|merge|8445e36cfc	orchestrator=1 ; fixer=2 ; .claude/rules/ratchet-budgets.md=1
+3626	2026-11-16T00:25:22+01:00		2026-11-15T21:17:22Z|ci-red|03c8a59184 ; 2026-11-15T22:45:24Z|merge|f475901cac
+3627	2026-11-16T07:09:26+01:00		2026-11-15T20:31:10Z|mutation-survivors|3ad61a1f6e ; 2026-11-15T23:45:46Z|merge|56fda94e85 ; 2026-11-16T01:01:34Z|introduced-red|43c1c7dbfd ; 2026-11-16T02:08:08Z|merge|842b068dd0
+3628	2026-11-17T06:11:27+01:00		2026-11-16T16:56:38Z|merge|6ee7ba56e4 ; 2026-11-17T01:55:11Z|merge|53d38475ef
+3629	2026-11-15T23:31:36+01:00		2026-11-15T21:53:48Z|merge|15bd225fe1
+3630	2026-11-16T19:17:09+01:00		2026-11-16T16:01:03Z|merge|dcac89f02d
+3631	2026-11-15T22:38:56+01:00		2026-11-15T21:17:44Z|merge|7a587071be
+3633	2026-11-17T04:15:10+01:00		2026-11-15T21:54:05Z|carry-missing|416280f5c2 ; 2026-11-16T18:02:53Z|merge-conflict|2061e87b06 ; 2026-11-17T00:08:28Z|merge|39174541fd
+3634	2026-11-15T22:32:54Z
+3635	2026-11-16T08:51:11+01:00		2026-11-15T23:15:30Z|mutation-vacuous|7caa9f561c ; 2026-11-16T07:09:04Z|merge|333aba9074
+3638	2026-11-16T02:56:59+01:00		2026-11-15T23:22:55Z|merge|34466736f2 ; 2026-11-16T01:01:53Z|merge|82b63f1098	tools/audit/briefs/fix-review.md=1
+3639	2026-11-17T06:24:08+01:00		2026-11-16T17:10:06Z|mutation-vacuous|296a0a30d4 ; 2026-11-16T20:52:35Z|mutation-vacuous|e0238c1fe8 ; 2026-11-17T02:03:20Z|merge|f31110589d
+3640	2026-11-16T05:18:25+01:00		2026-11-16T02:41:03Z|merge|74a57885a3
+3641	2026-11-16T14:09:44+01:00		2026-11-16T01:51:02Z|merge|0648b3532d ; 2026-11-16T12:57:52Z|merge|36eb8805ec
+3642	2026-11-16T02:59:18+01:00		2026-11-15T23:52:49Z|ci-red|44766207b7 ; 2026-11-16T01:42:36Z|merge|b8ccb27bee
+3644	2026-11-16T05:49:01+01:00		2026-11-16T02:24:38Z|merge|715fbbe5d3
+3645	2026-11-16T15:20:03+01:00		2026-11-16T07:36:59Z|merge|a2e33e46c0	tools/audit/briefs/fixer.md=3
+3646	2026-11-16T01:56:48+01:00		2026-11-16T00:26:54Z|merge|194a755946	dev/governance/roles/designer.md=1
+3647	2026-11-16T09:07:38+01:00		2026-11-16T02:25:02Z|merge|e1a6bedad8 ; 2026-11-16T08:03:23Z|merge|83d2d61404	brief-roster-ref=1
+3648	2026-11-16T07:06:26+01:00		2026-11-16T03:22:21Z|merge|40cc860dd8
+3649	2026-11-16T05:19:39+01:00		2026-11-16T01:17:40Z|mutation-survivor|87a315a355 ; 2026-11-16T02:49:18Z|merge|c57638046f
+3650	2026-11-16T02:00:33Z
+3651	2026-11-16T08:41:47+01:00		2026-11-16T02:08:27Z|merge|e5bf20c3b9 ; 2026-11-16T06:48:57Z|merge|3dd9afda8c	part-cut=1 ; gh-refused=1
+3652	2026-11-16T05:20:41+01:00		2026-11-16T02:41:21Z|merge|3350d74956
+3653	2026-11-16T06:18:57+01:00		2026-11-16T03:31:12Z|merge|c155f81fa7
+3654	2026-11-17T01:06:36+01:00		2026-11-16T05:01:54Z|merge-conflict|7a2b2cdef2 ; 2026-11-16T07:37:13Z|merge|da36537f13	tools/audit/briefs/fixer.md=2
+3657	2026-11-16T18:48:11+01:00		2026-11-16T07:05:11Z|caused-by-unwritable|95da81dcf7 ; 2026-11-16T10:16:53Z|caused-by-overbroad|3868879d09 ; 2026-11-16T15:17:12Z|merge|c0d7066c07
+3658	2026-11-17T00:28:30+01:00		2026-11-16T18:03:11Z|mutation-vacuous|321d7f9f34 ; 2026-11-16T19:01:20Z|mutation-vacuous|1f6ea62fd0 ; 2026-11-16T22:09:36Z|merge|79c54d79ea
+3659	2026-11-16T16:50:46+01:00		2026-11-16T14:37:39Z|merge|a77dd3b624
+3660	2026-11-16T10:25:35+01:00
+3661	2026-11-16T10:28:29+01:00		2026-11-16T09:20:40Z|merge|af7d281377
+3662	2026-11-18T04:49:48+01:00		2026-11-16T15:37:51Z|class-open|1134fe3655 ; 2026-11-17T21:57:48Z|red-check|9894911a81 ; 2026-11-18T02:21:51Z|red-check|454d4fc425 ; 2026-11-18T03:20:51Z|merge|454d4fc425	seat-brief=2
+3663	2026-11-17T20:01:29+01:00		2026-11-16T18:03:31Z|mutation-survivor|54fd5072b6 ; 2026-11-17T00:23:53Z|merge|81ffccaa01
+3664	2026-11-16T19:35:06+01:00		2026-11-16T14:42:42Z|merge|4f3aa7edb3
+3665	2026-11-17T00:46:25+01:00		2026-11-16T14:32:26Z|mutation-vacuous|3beb89a81a ; 2026-11-16T20:53:36Z|merge|67ff9b3898	tools/audit/briefs/fixer.md=1
+3667	2026-11-18T00:53:40+01:00		2026-11-16T16:01:36Z|mutation-vacuous|b0c7114dd6 ; 2026-11-17T00:24:13Z|mutation-vacuous|4fba42d085 ; 2026-11-17T23:15:56Z|merge|c12695cff7
+3668	2026-11-16T23:59:40+01:00		2026-11-16T17:10:46Z|merge|2e3fc21cca
+3669	2026-11-16T20:05:23+01:00		2026-11-16T19:03:34Z|merge|98dd1f9ac2
+3670	2026-11-18T01:49:22+01:00		2026-11-16T17:11:08Z|harness|efc63b60e8 ; 2026-11-16T23:24:39Z|ci-red|c0bc81e0a1 ; 2026-11-18T00:31:58Z|merge|d112c64e4c
+3671	2026-11-16T19:01:06+01:00		2026-11-16T17:37:20Z|merge|17c9dd0672
+3672	2026-11-16T22:38:07+01:00		2026-11-16T16:58:13Z|mutation-vacuous|e078a0bb2e ; 2026-11-16T21:24:15Z|merge|9e53564264	dev/governance/roles/designer.md=1
+3674	2026-11-17T00:03:36+01:00		2026-11-16T18:08:23Z|merge|3f34385f2b
+3675	2026-11-17T06:38:42+01:00		2026-11-16T17:56:18Z|ci-red|2abb0ac85b ; 2026-11-17T01:55:51Z|merge|2abb0ac85b
+3676	2026-11-17T21:02:13+01:00		2026-11-16T20:54:50Z|code-unwired|8daf6df157 ; 2026-11-17T19:47:34Z|merge|15a99c4ff7
+3677	2026-11-17T01:25:07+01:00		2026-11-16T20:55:47Z|merge|264162c0d7
+3678	2026-11-17T07:06:19+01:00		2026-11-17T04:04:38Z|merge|815ebab2a5
+3679	2026-11-18T02:45:46+01:00		2026-11-16T17:49:40Z|class-open|681a0d9089 ; 2026-11-17T00:02:01Z|merge-conflict|d40c045119 ; 2026-11-18T01:11:47Z|merge|fcd576d7e8
+3680	2026-11-16T23:47:07+01:00		2026-11-16T19:01:59Z|merge|5df5e26cc9
+3681	2026-11-16T21:52:31+01:00
+3682	2026-11-17T09:26:41+01:00		2026-11-16T20:56:56Z|code-defect|d5ba8b8ce5 ; 2026-11-17T06:47:21Z|merge|bf2b188809
+3683	2026-11-16T23:43:34+01:00		2026-11-16T20:39:32Z|merge|46ca59a32e	.claude/rules/ci-autofix.md=1 ; tools/audit/briefs/fixer.md=1
+3684	2026-11-17T19:29:57+01:00		2026-11-17T18:21:51Z|merge|d401f14987
+3685	2026-11-17T23:54:52+01:00		2026-11-17T00:42:43Z|ci-red|abe961e6e5 ; 2026-11-17T22:02:09Z|merge|813a9e9e8d
+3686	2026-11-16T23:48:23+01:00		2026-11-16T20:40:36Z|merge|375037b736
+3688	2026-11-18T07:47:47+01:00		2026-11-16T23:11:29Z|merge|f7ef7c0698 ; 2026-11-18T05:54:46Z|merge|cc10065b37
+3689	2026-11-17T05:56:02+01:00		2026-11-16T22:50:21Z|mutation-survivor|5356706e02 ; 2026-11-17T01:46:50Z|merge|32b899c123
+3690	2026-11-17T08:01:42+01:00		2026-11-17T02:04:31Z|merge|d11b0cb1b2
+3691	2026-11-17T05:57:17+01:00		2026-11-17T01:56:51Z|merge|4e85c6a50e
+3692	2026-11-17T04:18:55+01:00
+3693	2026-11-17T05:53:47+01:00		2026-11-17T02:52:43Z|merge|ba0a43950c	features_block.py=1
+3694	2026-11-17T04:36:46+01:00		2026-11-17T03:08:55Z|merge|fe298a641f	orchestrator=1 ; .claude/rules/finding-propagation.md=1
+3696	2026-11-18T16:42:37+01:00		2026-11-17T03:28:01Z|mutation-vacuous|3fe03e1480 ; 2026-11-18T01:03:47Z|mutation-vacuous|af0616cbe8 ; 2026-11-18T14:23:18Z|merge|2a37461067	.claude/rules/gate-scoping.md=1
+3697	2026-11-17T23:04:02+01:00		2026-11-17T21:08:11Z|merge|2d9aa137c0
+3698	2026-11-17T07:34:29+01:00		2026-11-17T04:05:27Z|class-open|4bfd3c06fa ; 2026-11-17T05:25:45Z|merge|be2d6def14
+3700	2026-11-17T14:03:02+01:00		2026-11-17T05:16:02Z|merge|cfef1ef4af
+3701	2026-11-17T20:20:37+01:00		2026-11-17T05:16:24Z|code-defect|475e001874 ; 2026-11-17T18:23:08Z|merge|d0ad4a212d
+3702	2026-11-17T06:07:38Z
+3703	2026-11-17T21:33:06+01:00		2026-11-17T07:06:08Z|class-open|2eee862d2d ; 2026-11-17T19:32:11Z|merge|3eedf54288
+3704	2026-11-17T14:19:05+01:00		2026-11-17T11:59:43Z|merge|1b80732c55	tools/audit/briefs/fixer.md=1
+3705	2026-11-18T05:19:28+01:00		2026-11-17T08:09:24Z|harness|3099d416f4 ; 2026-11-17T22:03:40Z|class-open|036d2a7ff4 ; 2026-11-18T04:05:15Z|merge|d7e9677502	.claude/rules/gate-scoping.md=1 ; tools/audit/briefs/fixer.md=1
+3707	2026-11-17T15:58:14+01:00		2026-11-17T13:18:27Z|merge|49e0e0c270
+3708	2026-11-20T21:42:15+01:00		2026-11-17T20:15:32Z|harness|ca670cb70e ; 2026-11-18T00:50:34Z|harness|9e9c74fac7 ; 2026-11-18T06:40:48Z|harness|bef58ed281 ; 2026-11-19T08:44:13Z|merge|ba4d4d2359	ci_predict.py=1 ; tools/audit/briefs/fixer.md=5 ; tools/audit/briefs/orchestrator.md=1
+3710	2026-11-17T22:55:52+01:00
+3711	2026-11-21T14:53:35+01:00		2026-11-18T09:55:49Z|ci-red|8518497c1a ; 2026-11-18T16:02:52Z|mutation-vacuous|478e2ab92c ; 2026-11-19T05:29:47Z|merge|aa98d2b6fb ; 2026-11-19T07:45:04Z|merge|143c3767f9 ; 2026-11-21T13:43:41Z|merge|176eb2e6eb
+3712	2026-11-18T02:41:31+01:00
+3714	2026-11-18T14:09:53+01:00		2026-11-18T04:38:04Z|class-open|2469c52668 ; 2026-11-18T10:47:18Z|merge|ec8b7300e7	brief=2
+3715	2026-11-18T15:59:43+01:00		2026-11-18T06:33:16Z|merge|1c75332e98
+3717	2026-11-18T12:32:08+01:00		2026-11-18T10:03:35Z|merge|bdc3a77df7
+3718	2026-11-18T19:57:14+01:00		2026-11-18T15:16:35Z|merge|0cf78fa5b1
+3719	2026-11-18T20:20:39+01:00		2026-11-18T15:01:30Z|merge|827c15c8b1
+3720	2026-11-18T14:03:08+01:00		2026-11-18T10:47:43Z|merge|6a21c2886a	.claude/rules/finding-propagation.md=1
+3721	2026-11-18T14:21:22+01:00		2026-11-18T11:14:05Z|merge|5910da5843
+3722	2026-11-18T22:03:30+01:00		2026-11-18T18:01:15Z|merge|5a4e912e4f
+3723	2026-11-19T04:20:07+01:00		2026-11-18T16:31:27Z|metric-gamed|7f2ba2d2a7 ; 2026-11-18T19:59:02Z|merge|30ae44cd94
+3724	2026-11-18T21:58:47+01:00		2026-11-18T18:01:45Z|merge|f0068ae2fc	frugal-routing-guard=1 ; carry-audit-group-token=1
+3725	2026-11-18T22:08:33+01:00		2026-11-18T15:53:50Z|merge|d489665600
+3726	2026-11-19T06:48:34+01:00		2026-11-19T01:04:23Z|merge|c898e61cd3	fixer-step-2=1 ; cloud-seat-routing=1
+3727	2026-11-18T20:01:28+01:00		2026-11-18T15:25:36Z|merge|6a229a2817	frugal-inline-guard=1
+3728	2026-11-21T23:33:24+01:00		2026-11-19T02:30:02Z|class-open|f6905ea047 ; 2026-11-21T20:41:25Z|merge|0bfce347d8	carry-audit=1
+3729	2026-11-22T02:11:53+01:00		2026-11-18T15:54:12Z|class-open|5fe137027a ; 2026-11-19T08:57:06Z|class-open|b950a3904d ; 2026-11-19T16:30:37Z|class-open|8b68ba21b9 ; 2026-11-19T17:38:00Z|class-open|148254e8db ; 2026-11-21T17:24:22Z|class-open|f2d21754ab ; 2026-11-21T19:48:30Z|class-open|55508355c5 ; 2026-11-21T23:45:06Z|merge|f2d414f892
+3730	2026-11-19T04:23:33+01:00		2026-11-18T14:31:57Z|record-contradiction|bc02ae8701 ; 2026-11-18T18:02:17Z|merge|4d7c80e6eb
+3731	2026-11-19T10:47:54+01:00		2026-11-19T04:02:57Z|merge|04117e2e7d ; 2026-11-19T07:31:16Z|merge|653996c3fb	tools/audit/briefs/fixer.md=2
+3732	2026-11-19T07:35:59+01:00		2026-11-18T23:48:42Z|merge|8e0363b890
+3733	2026-11-18T19:59:10+01:00		2026-11-18T15:14:25Z|merge|e4fbf16e79
+3734	2026-11-22T20:37:32+01:00		2026-11-18T15:54:36Z|class-open|40328a85d4 ; 2026-11-18T23:30:05Z|mutation-vacuous|98cb43e750 ; 2026-11-22T06:18:16Z|class-open|89f4b0324b ; 2026-11-22T19:03:44Z|merge|738806f84d	fixer=2 ; brief=1
+3735	2026-11-22T08:55:40+01:00		2026-11-19T01:05:23Z|merge|e0769b570e ; 2026-11-22T04:37:26Z|merge|08c19e58ae
+3736	2026-11-20T21:03:54+01:00		2026-11-18T23:30:40Z|tests-red|bdf0962458 ; 2026-11-19T13:36:38Z|mutation-vacuous|ee9bfa8ac5 ; 2026-11-20T18:53:07Z|merge|fe23416d40	fixer-brief-inline=1 ; harness-export-cache=1
+3737	2026-11-21T22:07:57+01:00		2026-11-18T16:18:47Z|mutation-vacuous|007e7be48d ; 2026-11-21T19:10:09Z|merge|ece47e3a09
+3738	2026-11-25T08:04:47+01:00		2026-11-19T09:19:36Z|merge|9809bc79c2 ; 2026-11-22T05:29:36Z|merge|c931e99404 ; 2026-11-25T05:47:43Z|merge|0d68ee3054	harness-port=1 ; frugal-guard=1 ; body-push-figure-base=1
+3739	2026-11-19T17:35:52+01:00		2026-11-19T01:06:08Z|merge|6bb827793e ; 2026-11-19T14:00:17Z|merge|4449ca6543
+3740	2026-11-19T04:22:47+01:00		2026-11-18T20:33:40Z|merge|42115f2c14
+3741	2026-11-18T22:04:46Z
+3742	2026-11-19T14:23:14+01:00		2026-11-19T12:49:52Z|merge|946d1ae1ac
+3801	2026-11-19T14:25:48+01:00		2026-11-19T01:58:33Z|merge|5e10f99bc8 ; 2026-11-19T02:01:18Z|merge|5e10f99bc8
+3802	2026-11-19T03:21:21Z
+3803	2026-11-19T07:47:14+01:00		2026-11-19T02:03:24Z|merge|338aa528f9
+3804	2026-11-19T14:26:37+01:00		2026-11-19T12:01:02Z|merge|cd6c9c6785
+3805	2026-11-30T13:00:34+01:00		2026-11-19T09:41:02Z|merge|b77df3f88d ; 2026-11-20T22:24:46Z|merge|c1ad2ede53 ; 2026-11-26T01:47:55Z|merge|2003bbb48c ; 2026-11-26T09:10:31Z|merge|8ec4351288 ; 2026-11-28T10:55:00Z|test-gap|375a0057b6 ; 2026-11-28T23:49:05Z|test-red|d5b7cd56da ; 2026-11-30T11:48:08Z|merge|b1e9a7bffb	tools/audit/briefs/fixer.md=1 ; .claude/rules/gate-scoping.md=1 ; .claude/rules/finding-propagation.md=1
+3807	2026-11-19T18:16:09+01:00
+3808	2026-11-20T22:13:50+01:00		2026-11-19T09:03:57Z|merge|bdcca2fb9f ; 2026-11-19T16:16:52Z|merge|a94deddd62
+3809	2026-11-20T20:03:19+01:00		2026-11-19T16:27:33Z|merge|afbf239f93
+3810	2026-11-20T23:07:04+01:00		2026-11-19T15:05:52Z|merge|41d6cdb0d8
+3812	2026-11-23T00:35:38+01:00		2026-11-19T16:17:33Z|actuator-release|de9a409ecb ; 2026-11-22T21:09:06Z|merge|a11b1a8d10	design-note-section-2=1 ; fixer-step-3=1 ; .claude/rules/finding-propagation.md=1 ; .claude/rules/ci-autofix.md=1
+3814	2026-11-22T00:58:39+01:00		2026-11-21T10:59:00Z|merge|83ea7881e3
+3815	2026-11-19T14:18:56+01:00		2026-11-19T12:01:40Z|merge|559277673d
+3816	2026-11-19T14:34:40+01:00		2026-11-19T13:34:34Z|merge|500eef956e
+3817	2026-11-19T14:46:30+01:00		2026-11-19T12:11:50Z|merge|52de407b45
+3818	2026-11-21T11:50:42+01:00		2026-11-20T18:59:10Z|merge|06d9220eb7
+3819	2026-11-21T20:00:49+01:00		2026-11-21T16:25:00Z|merge|40361071e1
+3820	2026-11-21T15:07:30+01:00		2026-11-21T10:53:02Z|merge|6e05a43067 ; 2026-11-21T11:20:48Z|merge|8d95202565	roster-vs-design=1
+3821	2026-11-22T10:35:24+01:00		2026-11-21T14:21:24Z|mutation-vacuous|b1ee994a6e ; 2026-11-21T17:59:30Z|merge|ef157f1551 ; 2026-11-22T05:40:10Z|merge|eb1df49031
+3822	2026-11-22T15:19:15+01:00		2026-11-21T10:55:40Z|land-stale|7d9f296238 ; 2026-11-21T15:59:13Z|merge|2ab3a56582
+3823	2026-11-21T15:21:03+01:00		2026-11-21T14:04:45Z|merge|0173efc322
+3824	2026-11-22T17:07:25+01:00		2026-11-21T15:59:26Z|merge|66489acf3e
+3825	2026-11-25T01:51:14+01:00		2026-11-22T01:44:08Z|ci-red|db727d36e0 ; 2026-11-22T05:06:49Z|ci-red|db727d36e0 ; 2026-11-22T23:20:44Z|merge|c48d7a36c5 ; 2026-11-23T04:06:18Z|merge|4570f38405
+3826	2026-11-20T04:54:12Z
+3827	2026-11-21T11:57:00+01:00
+3828	2026-11-21T14:43:25+01:00		2026-11-21T13:12:46Z|merge|ef49458d61
+3829	2026-11-21T20:02:10+01:00		2026-11-21T17:33:08Z|merge|3991024795
+3830	2026-11-21T17:06:08+01:00		2026-11-21T15:53:12Z|merge|5c8ad0805b
+3831	2026-11-21T20:03:05+01:00		2026-11-21T16:16:20Z|merge|345c7c111f
+3832	2026-11-22T07:31:06+01:00		2026-11-21T20:27:26Z|merge|35bb34b2a3 ; 2026-11-22T05:30:43Z|merge|dd2f26e749 ; 2026-11-22T05:31:14Z|merge|dd2f26e749
+3833	2026-11-21T22:18:14+01:00
+3834	2026-11-23T01:38:29+01:00		2026-11-22T18:10:25Z|merge|15d4b6e00c
+3835	2026-11-26T14:48:59+01:00		2026-11-22T01:10:50Z|mutation-vacuous|c6c11df0b8 ; 2026-11-22T04:36:29Z|mutation-vacuous|3d8679b765 ; 2026-11-22T17:15:40Z|class-open|fab2d371ed ; 2026-11-25T17:16:52Z|merge|7748bdc269 ; 2026-11-26T10:43:13Z|merge|724cef08de ; 2026-11-26T13:35:54Z|merge|60076fe6ed
+3836	2026-11-21T22:13:59+01:00
+3837	2026-11-22T15:00:23+01:00		2026-11-21T20:42:51Z|class-open|e2255027ec ; 2026-11-22T13:28:23Z|merge|a8bfbc4f2c	tools/audit/briefs/fixer.md=3 ; .claude/rules/ci-autofix.md=2
+3838	2026-11-26T06:22:03+01:00		2026-11-21T22:58:32Z|mutation-vacuous|6ef32c22f3 ; 2026-11-22T23:46:51Z|architecture-unsound|9516fcc55c ; 2026-11-25T11:57:42Z|tests-red|d7029ade34 ; 2026-11-25T17:17:18Z|merge|5825777c2b ; 2026-11-26T04:43:47Z|merge|0906472bc8
+3839	2026-11-22T04:15:05+01:00		2026-11-21T23:47:33Z|merge|076ec95075
+3840	2026-11-22T05:13:28+01:00		2026-11-22T02:28:01Z|merge|1788c2e540 ; 2026-11-22T02:28:58Z|merge|1788c2e540
+3841	2026-11-26T02:24:55+01:00		2026-11-22T07:22:18Z|class-open|8b127c6d85 ; 2026-11-23T00:34:35Z|tests-red|b0ee904f74 ; 2026-11-25T14:53:06Z|tests-red|b53176e206 ; 2026-11-25T21:12:14Z|merge|44524f9a7f	tools/audit/briefs/fixer.md=1
+3842	2026-11-22T07:07:01+01:00		2026-11-22T03:59:35Z|merge|9f7807595e
+3843	2026-11-22T07:52:40+01:00		2026-11-22T04:37:07Z|merge|e7dec855cb
+3844	2026-11-22T22:43:42+01:00		2026-11-22T04:23:32Z|merge|2996954eb5 ; 2026-11-22T14:34:48Z|head-moved|4c875cad33 ; 2026-11-22T16:54:42Z|merge|8993af01a5 ; 2026-11-22T21:22:39Z|merge|507e2f8740
+3845	2026-11-30T16:34:11+01:00		2026-11-22T17:12:22Z|merge|868e00db0b ; 2026-11-23T01:07:25Z|main-conflict|625cc2c2ae ; 2026-11-26T10:44:59Z|merge|3da1655391 ; 2026-11-27T05:39:19Z|merge|36417ab5fa ; 2026-11-28T08:43:55Z|merge|b3762bb01f ; 2026-11-30T04:22:33Z|ci-red|2eaf6b1d29 ; 2026-11-30T15:02:35Z|merge|626da77909
+3846	2026-11-22T11:47:19+01:00		2026-11-22T07:32:54Z|merge|197f7e344b
+3847	2026-11-22T19:45:48+01:00		2026-11-22T14:53:20Z|mutation-vacuous|46e7faa93f ; 2026-11-22T18:10:59Z|merge|17ecc009ed
+3850	2026-11-22T15:00:35+01:00		2026-11-22T13:29:19Z|merge|dc974231e4
+3851	2026-11-22T12:28:59Z
+3852	2026-11-22T14:57:31+01:00		2026-11-22T13:30:14Z|merge|ddda67d321
+3853	2026-11-22T14:57:16+01:00		2026-11-22T13:30:41Z|merge|2b8677d3db
+3863	2026-11-26T09:38:44+01:00		2026-11-25T06:23:33Z|mutation-vacuous|3f8fb54ffc ; 2026-11-25T13:35:19Z|tests-red|8681cc72f6 ; 2026-11-25T17:17:54Z|merge|498708251b ; 2026-11-26T04:44:25Z|merge|a00b840848 ; 2026-11-26T08:14:55Z|merge|f476a8ab5c
+3864	2026-11-25T13:36:26+01:00		2026-11-22T19:03:27Z|release-unaccepted|ee4c34cd9c ; 2026-11-23T03:11:02Z|merge|4f0f2a8cc6 ; 2026-11-25T11:08:43Z|merge|d3c3822391
+3865	2026-11-22T19:21:12+01:00		2026-11-22T17:17:07Z|merge|f93e28bb62
+3866	2026-11-25T17:14:48+01:00		2026-11-22T22:21:07Z|mutation-vacuous|19eafc0fb1 ; 2026-11-25T14:37:26Z|merge|086341d6f9
+3867	2026-11-23T03:17:40+01:00		2026-11-22T19:15:06Z|introduced-red|107e630c70 ; 2026-11-23T01:09:57Z|merge|995398d8af
+3868	2026-11-25T07:35:55+01:00		2026-11-22T23:24:26Z|mutation-vacuous|273e5ece99 ; 2026-11-23T03:46:01Z|mutation-vacuous|0812e8b2e4 ; 2026-11-25T05:48:49Z|merge|2ac9d40761	tools/audit/briefs/fixer.md=1
+3869	2026-11-29T10:37:39+01:00		2026-11-25T08:16:58Z|merge|1d3b792575 ; 2026-11-25T23:56:08Z|metric-gamed|392fe0b7eb ; 2026-11-26T10:46:30Z|ci-red|4ab51be439 ; 2026-11-29T04:45:01Z|ci-red|cd137bdc44 ; 2026-11-29T09:01:57Z|merge|085dd50be4
+3870	2026-11-29T18:50:52+01:00		2026-11-22T21:23:13Z|lifecycle-leak|9f133225f7 ; 2026-11-25T05:49:20Z|ci-red|ef876fecad ; 2026-11-25T12:58:25Z|test-red|61e49d1d83 ; 2026-11-25T15:48:36Z|merge|2c1ab82218 ; 2026-11-25T16:27:11Z|merge|2c1ab82218 ; 2026-11-26T04:45:01Z|merge|1a0d135125 ; 2026-11-26T09:13:17Z|merge|5f8e2cdb5f ; 2026-11-27T06:04:35Z|merge|e3d8f5c660 ; 2026-11-27T14:10:27Z|merge|1fd2d7a67e ; 2026-11-29T16:28:38Z|merge|b7221a2a93	roster_queue.readback=1
+3871	2026-11-25T09:48:56+01:00		2026-11-23T01:10:42Z|merge|d1a25459a7 ; 2026-11-25T07:06:44Z|merge|f9aaa2ea4c	brief=1
+3872	2026-12-01T19:27:16+01:00		2026-11-22T22:30:00Z|mutation-vacuous|d6a54399a6 ; 2026-11-25T13:20:51Z|unload-row-written|91cfc89fda ; 2026-11-26T02:46:34Z|merge|e4a8523d89 ; 2026-11-26T04:45:37Z|merge-resolution|3ec83def21 ; 2026-11-26T07:44:25Z|merge-resolution|d92bb3a785 ; 2026-11-27T12:27:56Z|merge|a8dff54818 ; 2026-11-28T21:49:31Z|test-freeze|e4ff14d636 ; 2026-11-29T16:29:13Z|merge|1dad6a1d4a ; 2026-11-30T08:48:07Z|harness|39e7f7d13e ; 2026-11-30T17:19:32Z|merge|71e3f1eb58 ; 2026-12-01T04:25:53Z|introduced-red|a508539974 ; 2026-12-01T12:35:49Z|metric-gamed|d2f8c28c37 ; 2026-12-01T15:40:51Z|merge-conflict|eba5eddf94 ; 2026-12-01T18:08:07Z|merge|f88adbe0d2
+3873	2026-11-25T18:34:21+01:00		2026-11-22T22:02:36Z|mutation-vacuous|73797a573a ; 2026-11-25T17:18:24Z|merge|c6a3da6510
+3874	2026-11-26T11:59:57+01:00		2026-11-26T04:46:25Z|merge|1a9af5fc82
+3875	2026-11-25T06:58:56+01:00		2026-11-23T01:12:33Z|merge|8dd2a9da51 ; 2026-11-25T05:16:57Z|merge|b721469aa8
+3876	2026-11-23T02:26:33+01:00		2026-11-23T00:35:44Z|merge|5e9f76ec51
+3877	2026-11-25T09:38:17+01:00		2026-11-25T06:38:18Z|merge|f5744c8cf9	features_block.py=1 ; ci_predict.py=1 ; mutation_table.py=1
+3878	2026-11-23T02:20:19Z
+3879	2026-11-25T22:38:57+01:00		2026-11-23T02:40:25Z|test-gap|0d345358c4 ; 2026-11-25T17:18:54Z|merge|a45822062e	INSTRUMENTS.md=1 ; carry_audit.py=1
+3880	2026-11-25T03:32:48+01:00		2026-11-23T03:46:45Z|mutation-vacuous|0b1994a331 ; 2026-11-25T02:12:30Z|merge|29187b1ebc
+3882	2026-11-29T05:45:16+01:00		2026-11-26T02:47:15Z|merge-conflict|49658957ac ; 2026-11-28T11:00:19Z|merge|809ae0c7a8 ; 2026-11-29T03:58:46Z|merge|ea503a3314
+3883	2026-11-28T20:14:17+01:00		2026-11-25T12:57:07Z|mutation-vacuous|ef591eaa11 ; 2026-11-26T09:14:56Z|merge|2b85f00206 ; 2026-11-27T08:03:24Z|merge|cbd6e64df9 ; 2026-11-27T14:31:12Z|merge|bcf46f6fb0 ; 2026-11-28T08:44:21Z|merge|19d895a666	tools/audit/briefs/fixer.md=1
+3884	2026-11-24T04:47:16Z
+3886	2026-11-25T03:19:58+01:00
+3887	2026-11-25T07:50:46+01:00		2026-11-25T06:24:03Z|merge|fb86f2f77a
+3888	2026-11-25T10:41:29+01:00		2026-11-25T09:40:34Z|merge|92135a997e
+3889	2026-11-25T10:02:37+01:00		2026-11-25T06:24:28Z|introduced-red|a7a9c09806 ; 2026-11-25T08:13:38Z|merge|ce9cba9a44	carry-audit=1
+3890	2026-11-25T20:17:34+01:00		2026-11-25T17:19:45Z|merge|8e92c8bb22
+3891	2026-11-25T17:45:28+01:00
+3892	2026-11-25T15:16:07+01:00		2026-11-25T12:57:42Z|merge|102620a3e4	carry-audit=1
+3893	2026-11-25T11:38:53+01:00		2026-11-25T10:37:46Z|merge|d09793a86d
+3894	2026-11-25T18:10:12+01:00		2026-11-25T12:58:45Z|test-red|e04a759e94 ; 2026-11-25T16:48:24Z|merge|f7aec2be4e
+3895	2026-11-25T18:06:48+01:00		2026-11-25T12:58:09Z|class-open|d339e84355 ; 2026-11-25T16:47:59Z|merge|56123c47df
+3896	2026-11-26T01:52:53+01:00		2026-11-25T23:57:01Z|merge|04e17d3297
+3897	2026-12-01T00:17:00+01:00		2026-11-25T23:57:34Z|regression|a36a6a7337 ; 2026-11-27T15:56:20Z|merge|e368e32982 ; 2026-11-28T08:23:36Z|merge|765414af4e ; 2026-11-28T21:05:30Z|main-conflict|755a94316f ; 2026-11-29T04:45:52Z|merge|83fcaa7198 ; 2026-11-29T06:06:02Z|tests-red|3eafef42fc ; 2026-11-29T13:46:15Z|introduced-red|90d7956652 ; 2026-11-29T16:29:39Z|test-red|1abad6450b ; 2026-11-29T19:04:33Z|merge|1d64b7fbfd ; 2026-11-30T13:23:34Z|merge|91beabcecc ; 2026-11-30T15:30:40Z|merge|6909d2f1e6 ; 2026-11-30T22:14:20Z|merge|fc4d57c55a	.claude/rules/finding-propagation.md=1
+3899	2026-11-25T22:13:55+01:00		2026-11-25T17:51:35Z|merge|f6e26053c1
+3900	2026-11-26T03:25:23+01:00		2026-11-26T01:48:51Z|merge|9003a68963
+3901	2026-11-26T04:09:29+01:00		2026-11-26T02:47:54Z|merge|c189c21dac
+3902	2026-11-26T15:26:08+01:00		2026-11-26T01:49:39Z|class-open|f03b95f36e ; 2026-11-26T04:46:58Z|instrument-self-tests|791d83e727 ; 2026-11-26T06:32:40Z|ci-red|fe2b516c71 ; 2026-11-26T13:18:28Z|ci-red|eead33b0ac ; 2026-11-26T14:24:50Z|merge|98c1e9dff2
+3903	2026-11-30T07:27:20+01:00
+3904	2026-11-26T04:41:54+01:00		2026-11-26T02:48:48Z|merge|de0b44670a
+3905	2026-11-26T07:52:15+01:00		2026-11-26T04:47:26Z|conflict|7f4028cb65 ; 2026-11-26T06:28:27Z|merge|2e3a13f00c
+3906	2026-11-26T06:38:09+01:00		2026-11-26T04:47:57Z|merge|f9eff1b832	check_scopes-round-window=1 ; seat-brief-handoff-push=1 ; seat-brief-prepr-path=1
+3907	2026-12-06T17:49:58+01:00		2026-11-26T07:44:50Z|introduced-red|46cdd1f919 ; 2026-11-28T10:39:48Z|mutation-vacuous|6ade1643e2 ; 2026-11-28T19:12:15Z|introduced-red|8c3f64114f ; 2026-11-29T04:46:33Z|introduced-red|4eb26dc4af ; 2026-11-29T18:35:25Z|introduced-red|8cd47bdde5 ; 2026-11-30T14:31:59Z|tests-lost|38a556747c ; 2026-12-02T09:09:52Z|merge|909299b612 ; 2026-12-02T14:56:53Z|tests-red|ed81004e79 ; 2026-12-05T20:37:12Z|class-open|9f9a499011 ; 2026-12-06T11:14:41Z|merge|167943523a
+3908	2026-11-26T23:52:41+01:00		2026-11-26T10:47:24Z|mutation-survivor|a0250fc365 ; 2026-11-26T15:58:43Z|merge|60bc4b3b3d
+3909	2026-11-26T14:26:57+01:00		2026-11-26T12:33:55Z|merge|8d38554ab6
+3910	2026-11-26T14:28:40+01:00		2026-11-26T12:34:19Z|head-moved|454abc83f0 ; 2026-11-26T13:18:58Z|merge|ea316e99f5
+3911	2026-11-27T00:38:55+01:00		2026-11-26T12:49:48Z|class-open|bff0cd0fc1 ; 2026-11-26T23:16:07Z|merge|1c27fd6329
+3912	2026-11-27T01:18:23+01:00		2026-11-26T14:04:40Z|fix-refuted|8e0391b08f ; 2026-11-27T00:10:20Z|merge|ce21b136c6
+3913	2026-11-27T10:20:11+01:00		2026-11-27T07:27:21Z|merge|5806efb53e
+3914	2026-11-28T09:06:18+01:00		2026-11-27T00:27:38Z|class-open|411932cae1 ; 2026-11-27T03:55:16Z|head-moved|6ccf3e03e2 ; 2026-11-27T06:06:18Z|merge|4863ec0529 ; 2026-11-28T07:53:13Z|merge|3008f44999	.claude/rules/brief-citations.md=1 ; carry-audit=1
+3923	2026-11-27T02:46:15+01:00		2026-11-27T01:36:46Z|merge|4a07b1eca5 ; 2026-11-27T01:37:19Z|merge|4a07b1eca5
+3924	2026-11-27T07:29:13+01:00		2026-11-27T01:37:48Z|merge|c499d7a659
+3925	2026-11-28T12:10:25+01:00		2026-11-27T01:38:12Z|mutation-vacuous|d554d42e9a ; 2026-11-27T08:28:35Z|merge|129cc1217e
+3926	2026-11-27T05:13:57+01:00
+3927	2026-11-27T07:17:35+01:00		2026-11-27T05:16:28Z|merge|8c7272935e
+3928	2026-11-27T13:20:28+01:00		2026-11-27T09:25:24Z|merge|2fcf5b738b	fixer-step-2=1
+3929	2026-11-27T06:42:43+01:00		2026-11-27T05:42:30Z|merge|3959ab0d51
+3930	2026-12-01T07:59:30+01:00		2026-11-29T08:17:43Z|mutation-vacuous|bc071aa672 ; 2026-11-29T16:06:00Z|prior-finding-open|f0b3699d7d ; 2026-11-29T18:36:38Z|merge|e40167a88b ; 2026-11-29T22:07:15Z|required-red|0108abf7f7 ; 2026-11-29T23:03:05Z|merge|0108abf7f7 ; 2026-11-30T15:31:56Z|merge|f5f894fba6 ; 2026-12-01T00:42:15Z|merge-conflict|a9e85e81f0 ; 2026-12-01T06:12:25Z|merge|e7a6db8fb1
+3931	2026-11-27T16:41:26+01:00		2026-11-27T08:43:23Z|harness-broken|aeb563a713 ; 2026-11-27T13:39:28Z|merge|f19754c88f
+3932	2026-11-27T12:51:40+01:00		2026-11-27T05:58:31Z|class-open|aa1bb8d34c ; 2026-11-27T09:13:58Z|merge|86811c25dd
+3933	2026-12-02T05:24:20+01:00		2026-11-27T15:40:54Z|merge|2e97faf4c1 ; 2026-11-28T19:13:09Z|tests-frozen|d70f2ef0fa ; 2026-11-29T00:33:33Z|features-freeze|9e745e558d ; 2026-11-29T03:09:18Z|regression|9e745e558d ; 2026-11-29T21:24:37Z|features-crash|0b3ed12155 ; 2026-12-01T02:43:40Z|ci-red|93ce210c1e ; 2026-12-01T08:50:35Z|merge|ab71824b7e ; 2026-12-01T11:38:51Z|tests-red|6c4a0c703b ; 2026-12-01T14:28:53Z|metric-gamed|58c20e89d3 ; 2026-12-01T16:23:04Z|merge|ebcf9e0d1a ; 2026-12-02T01:35:10Z|merge|9635d11910
+3934	2026-11-28T15:40:04+01:00		2026-11-27T08:42:25Z|merge|9bc1e9b992 ; 2026-11-27T15:24:56Z|merge|bb64701112	frugal-guard=1 ; probe-repo-root=1 ; wip-ref-ff=1
+3935	2026-11-27T14:09:53+01:00		2026-11-27T08:51:03Z|mutation-vacuous|21b920ba64 ; 2026-11-27T10:58:19Z|merge|88da7f9bc1
+3936	2026-11-27T13:29:38+01:00		2026-11-27T09:44:22Z|merge|5a8b4e65fa
+3937	2026-11-27T14:30:27+01:00		2026-11-27T11:19:30Z|merge|cd52e10e01
+3938	2026-11-27T16:27:12+01:00		2026-11-27T14:21:42Z|merge|d144a59177	tool-gap=1 ; stale-anchor=1
+3939	2026-11-28T06:02:44+01:00		2026-11-27T16:16:53Z|merge|0f85c8a970
+3940	2026-11-28T17:47:02+01:00		2026-11-28T09:52:41Z|ci-red|b9a499e4ba ; 2026-11-28T12:15:03Z|merge|a30b4c9bb1
+3941	2026-11-29T04:36:03+01:00		2026-11-28T19:13:48Z|merge|a1fa38896b ; 2026-11-29T01:26:14Z|ci-red|bae5435043 ; 2026-11-29T03:10:41Z|merge|78d71a608c
+3942	2026-11-28T22:52:16+01:00		2026-11-28T16:38:45Z|mutation-vacuous|9ea84ecca8 ; 2026-11-28T20:57:03Z|merge|74bc9a1b5a
+3943	2026-11-28T19:46:41+01:00		2026-11-28T17:33:50Z|merge|70965f42a8
+3944	2026-11-29T03:56:42+01:00		2026-11-29T01:27:10Z|ci-red|df3dbd867c ; 2026-11-29T02:36:28Z|merge|a86080e778
+3945	2026-11-29T08:23:24+01:00		2026-11-28T19:14:43Z|ci-red|92e3712af8 ; 2026-11-29T06:07:29Z|merge|e93d27e79c
+3946	2026-11-29T02:01:03+01:00		2026-11-28T23:09:12Z|ci-red|8cf0973532 ; 2026-11-28T23:50:59Z|required-red|8cf0973532 ; 2026-11-29T00:34:19Z|merge|8cf0973532
+3947	2026-11-30T07:23:21+01:00		2026-11-28T21:50:46Z|tests-frozen|614cc5f108 ; 2026-11-29T12:47:57Z|merge|43a1c3ac44 ; 2026-11-29T15:02:03Z|ci-red|dc637424e0 ; 2026-11-29T21:25:03Z|ci-red|0ca241ced8 ; 2026-11-29T22:35:38Z|merge|0ca241ced8
+3948	2026-11-28T22:52:20+01:00		2026-11-28T19:55:14Z|merge|701205823e	dispatch-stale-roster=1
+3949	2026-11-29T15:35:20+01:00		2026-11-28T20:59:10Z|ci-red|78d4d9d03a ; 2026-11-29T02:37:05Z|test-gap|78d4d9d03a ; 2026-11-29T04:48:12Z|mutation-vacuous|c31f470809 ; 2026-11-29T06:52:28Z|mutation-vacuous|dc3e332703 ; 2026-11-29T11:03:05Z|mutation-vacuous|1ce14cdeda ; 2026-11-29T13:49:57Z|merge|b13b2d0b9c
+3950	2026-11-29T12:00:29+01:00		2026-11-28T20:58:12Z|ci-red|02f4017257 ; 2026-11-29T02:37:38Z|mutation-vacuous|02f4017257 ; 2026-11-29T05:21:33Z|mutation-vacuous|5d2d42552a ; 2026-11-29T10:15:24Z|merge|a0a1bb4709
+3951	2026-11-28T22:52:25+01:00		2026-11-28T20:58:45Z|merge|267b2962b9
+3952	2026-11-29T00:32:34+01:00		2026-11-28T21:51:22Z|merge|0f46a254c5
+3953	2026-11-29T06:01:34+01:00		2026-11-28T21:51:47Z|introduced-red|8f186f9034 ; 2026-11-29T03:59:38Z|merge|857ee803f0
+3954	2026-11-29T11:08:06+01:00		2026-11-29T04:48:52Z|ci-red|e8ceb243c2 ; 2026-11-29T09:02:59Z|merge|79be125908
+3955	2026-11-29T07:09:06+01:00		2026-11-28T23:51:29Z|introduced-red|13a8ae4a44 ; 2026-11-29T05:44:10Z|merge|d1891e36f9
+3956	2026-11-30T07:23:33+01:00		2026-11-29T03:11:16Z|ci-red|362356a680 ; 2026-11-29T05:22:01Z|mutation-vacuous|8a72d142a4 ; 2026-11-29T09:30:33Z|mutation-vacuous|12c87ed6ff ; 2026-11-29T15:01:21Z|ci-red|7f41ba584d ; 2026-11-29T22:35:55Z|merge|ce7aa7ceb0
+3957	2026-11-29T06:10:40+01:00		2026-11-29T04:00:12Z|merge|265fc477ce
+3959	2026-11-29T08:34:04+01:00		2026-11-29T04:00:45Z|merge|e06c0943cb
+3960	2026-11-30T13:48:44+01:00		2026-11-30T12:07:44Z|merge|b2d00de6c5	features_block-emit-prelude=1
+3962	2026-11-30T07:20:57+01:00
+3963	2026-12-01T08:43:10+01:00		2026-11-29T13:52:08Z|ci-red|1fda195a36 ; 2026-12-01T07:18:35Z|merge|8f77129620
+3964	2026-11-29T19:29:25+01:00		2026-11-29T16:30:33Z|closures-phantom|3e1de5b09c ; 2026-11-29T18:08:53Z|merge|1405c6d770
+3965	2026-11-30T07:26:48+01:00		2026-11-29T21:25:39Z|merge|c443a1bc9e
+3966	2026-11-30T07:27:01+01:00		2026-11-29T17:19:13Z|merge|8c8e37e3d0
+3967	2026-11-30T23:46:48+01:00		2026-11-29T17:19:42Z|merge|db44b7f9c8
+3968	2026-11-29T19:53:17+01:00		2026-11-29T16:30:58Z|mutation-vacuous|22fe4b9e65 ; 2026-11-29T18:09:27Z|merge|dfcccf2825
+3969	2026-11-29T21:25:26+01:00		2026-11-29T16:53:25Z|class-open|c7b613d988 ; 2026-11-29T20:13:45Z|merge|ca91cc87a1
+3970	2026-11-30T02:09:29+01:00		2026-11-30T00:52:42Z|merge|52c15465fa	local-instrument=2
+3972	2026-11-30T15:26:58+01:00		2026-11-29T18:10:06Z|mutation-survivor|b0e56a52d1 ; 2026-11-29T22:33:44Z|mutation-vacuous|7a073f7eca ; 2026-11-30T14:09:22Z|merge|74ddac4d95 ; 2026-11-30T14:10:05Z|merge|e437577fa2
+3973	2026-12-01T11:07:04+01:00		2026-11-29T23:33:54Z|merge|65ee3a7b1e ; 2026-11-30T15:33:35Z|merge|272427ac6c ; 2026-12-01T01:42:21Z|carry-missing|a5dbbd35cc ; 2026-12-01T08:51:06Z|merge|dae647a90a	.claude/rules/finding-propagation.md=1
+3974	2026-11-30T06:26:48+01:00		2026-11-29T21:26:19Z|merge|93b78cf4de
+3975	2026-11-30T07:21:11+01:00		2026-11-30T00:53:11Z|mutation-vacuous|c6143b080d ; 2026-11-30T04:21:31Z|merge|34d18b80a1
+3976	2026-11-30T13:14:13+01:00		2026-11-30T11:49:48Z|merge|f83693efaa	two-seats-one-topic=1 ; stale-index-lock=1 ; carry-group-case=1
+3977	2026-11-30T20:25:42+01:00		2026-11-30T18:26:41Z|merge|ad6b09cd65	dev/governance/roles/designer.md=1 ; tools/audit/briefs/fixer.md=1
+3978	2026-12-01T13:48:45+01:00		2026-11-30T18:27:54Z|merge|d7575544b6 ; 2026-12-01T06:57:44Z|merge|ce6fdf1068 ; 2026-12-01T09:40:56Z|merge|27ecd8d1e7 ; 2026-12-01T12:08:50Z|merge|05d7086dc1	fixer-step-2=1
+3979	2026-11-30T20:11:18+01:00		2026-11-30T14:33:12Z|merge|6bd6e8ea9b
+3980	2026-11-30T14:21:28+01:00		2026-11-30T13:04:12Z|merge|d72da5aff8	dispatch.step-ref=1
+3981	2026-11-30T19:03:15+01:00		2026-11-30T14:33:48Z|merge|9aeab5929c
+3982	2026-11-30T16:17:14+01:00		2026-11-30T14:34:20Z|merge|684eae8e35
+3983	2026-11-30T18:45:53Z		2026-11-30T16:18:45Z|merge|41e038eaef
+3984	2026-12-01T16:32:47+01:00		2026-11-30T23:08:01Z|red-head|44b9da037a ; 2026-12-01T12:09:42Z|merge|a222427e96 ; 2026-12-01T15:14:38Z|merge|f5ccf0cabb	.claude/rules/finding-propagation.md=1 ; tools/audit/briefs/fixer.md=1 ; .claude/rules/ratchet-budgets.md=1 ; .claude/rules/defect-root-cause.md=1
+3985	2026-11-30T22:00:53Z
+3986	2026-12-01T00:42:22+01:00		2026-11-30T23:08:34Z|merge|0e25deb81b	.claude/rules/gate-scoping.md=1
+3988	2026-12-01T11:13:01+01:00		2026-12-01T00:45:03Z|tests-red|7fea239749 ; 2026-12-01T06:41:20Z|merge|cdf1ffdfd2 ; 2026-12-01T08:51:32Z|merge|e0cfca0e5a	features-null-red=1 ; mutant-run-anchor=1 ; probe-drift=1
+3989	2026-12-01T05:18:06+01:00		2026-12-01T02:09:19Z|merge|27ee37eb69
+3990	2026-12-01T06:43:21Z		2026-12-01T02:09:49Z|ci-red|d323840a54
+3991	2026-12-01T08:55:25+01:00		2026-12-01T07:34:02Z|merge|42da07aaf3
+3992	2026-12-01T08:07:03+01:00		2026-12-01T02:44:17Z|merge|351b16ea47 ; 2026-12-01T06:13:00Z|merge|154026b63c	tools/audit/briefs/fixer.md=1
+3993	2026-12-02T02:34:50+01:00
+3994	2026-12-02T02:43:32+01:00		2026-12-01T02:44:43Z|test-red|0ca71954a8 ; 2026-12-01T06:41:48Z|merge|f6eecc3373 ; 2026-12-01T09:41:21Z|merge|0f2daeaccd ; 2026-12-01T18:44:33Z|merge|bb6453f804	features-null-red=1 ; mutant-run-anchor=1 ; probe-drift=1
+3995	2026-12-01T08:25:24+01:00		2026-12-01T03:07:31Z|ci-red|4f7c5d8afd ; 2026-12-01T06:13:28Z|ci-red|ab27c2fd85 ; 2026-12-01T06:58:12Z|merge|ab27c2fd85
+3997	2026-12-01T12:29:30Z		2026-12-01T11:08:54Z|merge|c60f24ac0f
+3998	2026-12-02T12:23:36+01:00		2026-12-01T15:14:59Z|head-moved|d3b64930bc ; 2026-12-01T17:05:53Z|architecture-unsound|e9977fa8ba ; 2026-12-02T10:15:22Z|merge|8f0227deef
+3999	2026-12-01T18:48:18Z
+4000	2026-12-01T20:34:56Z
+4003	2026-12-02T07:14:47+01:00		2026-12-02T06:01:26Z|merge|16983f3dc8	base_fresh=1
+4004	2026-12-02T08:14:53+01:00		2026-12-02T06:53:49Z|merge|de4c56f8a9
+4005	2026-12-02T09:16:19+01:00		2026-12-02T06:54:19Z|merge|289c00fd6a
+4006	2026-12-02T22:38:52+01:00
+4007	2026-12-02T12:10:03+01:00		2026-12-02T09:56:04Z|merge|9c3c9964be	tools/audit/briefs/fixer.md=1 ; features_freeze.py=1
+4008	2026-12-02T11:56:38+01:00		2026-12-02T09:44:24Z|merge|d6a87ee25d
+4009	2026-12-02T14:05:18+01:00		2026-12-02T12:29:37Z|merge|bd26890286
+4010	2026-12-03T07:28:13+01:00		2026-12-02T15:15:39Z|ci-red|480e901951 ; 2026-12-03T03:42:35Z|merge|cc440facca
+4011	2026-12-02T17:36:00+01:00		2026-12-02T16:33:11Z|merge|35a56468b7	carry_audit.GROUP_TOK=1
+4012	2026-12-02T22:37:11+01:00		2026-12-02T17:20:40Z|merge|f1b16daea5
+4013	2026-12-05T02:33:05+01:00		2026-12-03T03:42:57Z|mutation-vacuous|98d90ba99b ; 2026-12-04T06:58:48Z|mutation-vacuous|f07037d9b3 ; 2026-12-04T06:59:26Z|merge|60b3ea44a9
+4014	2026-12-05T12:40:00+01:00		2026-12-03T03:43:17Z|mutation-survivor|df3794d76d ; 2026-12-03T09:52:01Z|ci-red|887e574133 ; 2026-12-04T02:13:16Z|ci-red|cf9009f247 ; 2026-12-04T07:36:10Z|merge|6015337d7d ; 2026-12-05T09:59:01Z|merge|3d2f5634ec
+4015	2026-12-03T07:35:30+01:00		2026-12-03T03:43:38Z|merge|a4fdc4394d	brief=1
+4016	2026-12-03T08:04:22+01:00		2026-12-03T03:44:04Z|merge|a86d379798
+4017	2026-12-03T08:14:19+01:00		2026-12-03T03:44:32Z|merge|17f78e85e3
+4018	2026-12-03T07:40:02+01:00		2026-12-03T03:44:54Z|merge|a2186126a6
+4020	2026-12-03T07:44:18+01:00		2026-12-03T03:45:16Z|merge|80700066c1
+4021	2026-12-03T08:21:14+01:00		2026-12-03T03:45:40Z|merge|dfc7910b0d
+4022	2026-12-03T07:47:45+01:00		2026-12-03T03:46:04Z|merge|e0b5054c3e
+4023	2026-12-03T08:28:49+01:00		2026-12-03T03:46:26Z|merge|ea3812dffb
+4024	2026-12-03T17:06:37+01:00		2026-12-03T05:50:27Z|merge|e79d7fdf46 ; 2026-12-03T05:50:59Z|merge|181652a606 ; 2026-12-03T14:59:56Z|merge|d9a521d1da
+4025	2026-12-03T08:37:06+01:00		2026-12-03T03:46:55Z|merge|fc11b95d8a
+4026	2026-12-03T07:51:19+01:00		2026-12-03T03:47:18Z|merge|2ea267fa29
+4027	2026-12-03T17:16:48+01:00		2026-12-03T03:47:37Z|tests-gap|7dfb514ec0 ; 2026-12-03T15:00:33Z|merge|eb678d7f5b
+4028	2026-12-03T04:45:03+01:00
+4029	2026-12-03T20:11:21+01:00		2026-12-03T12:35:58Z|merge|fd36affc74
+4030	2026-12-03T23:11:39+01:00		2026-12-03T03:48:18Z|class-open|cf04917378 ; 2026-12-03T13:57:20Z|class-open|af4d03326d ; 2026-12-03T17:26:26Z|merge|a530d0e78b
+4031	2026-12-03T07:55:06+01:00		2026-12-03T03:48:39Z|merge|90939dd092
+4032	2026-12-03T08:44:27+01:00		2026-12-03T03:49:04Z|merge|e4eae1f2d5
+4033	2026-12-03T09:39:13+01:00		2026-12-03T03:49:22Z|red-unanswered|b8917fd207 ; 2026-12-03T05:03:59Z|merge|b8917fd207
+4034	2026-12-03T08:50:33+01:00		2026-12-03T03:49:46Z|merge|3735c63ab3
+4035	2026-12-03T08:56:39+01:00		2026-12-03T03:50:11Z|merge|8cdc92a0d5
+4036	2026-12-03T18:23:38+01:00		2026-12-03T03:50:31Z|mutation-survivors|c97af6895f ; 2026-12-03T16:09:18Z|merge|efee152037
+4037	2026-12-04T13:23:06+01:00		2026-12-03T03:50:52Z|tests|02dde25a95 ; 2026-12-03T06:26:52Z|ci-red|5e12e61e45 ; 2026-12-03T13:58:05Z|ci-red|b8d6ae0b31 ; 2026-12-04T06:41:05Z|merge|97e57814e5 ; 2026-12-04T07:00:15Z|merge|e79ea026d6	brief-after-edge=1
+4038	2026-12-03T07:56:42+01:00		2026-12-03T03:51:14Z|merge|08ea2f7480	frugal-routing=1 ; nightly-artifacts=1
+4039	2026-12-03T21:36:53+01:00		2026-12-03T03:51:41Z|merge|97fa90c9f2 ; 2026-12-03T15:01:14Z|merge|5c455e6cfd
+4040	2026-12-03T07:58:13+01:00		2026-12-03T03:52:08Z|merge|ffe0b49415
+4041	2026-12-04T05:50:26+01:00		2026-12-03T03:52:36Z|merge|a7cab08725 ; 2026-12-03T16:10:13Z|merge|df31c7d8e3 ; 2026-12-04T03:45:48Z|merge|fb98d5ad1d ; 2026-12-04T03:46:15Z|merge|fb98d5ad1d	fixer-step-2=1 ; carry-audit=1
+4042	2026-12-03T11:32:01+01:00		2026-12-03T09:26:42Z|merge|e57d861c28
+4043	2026-12-03T10:09:23+01:00		2026-12-03T03:52:57Z|class-open|e7fcca41a1 ; 2026-12-03T08:28:32Z|merge|2062f290fe
+4044	2026-12-04T20:07:57+01:00		2026-12-03T19:29:41Z|test-gap|ce521dadad ; 2026-12-04T01:07:23Z|merge|72bb9fafd0 ; 2026-12-04T03:24:12Z|ci-red|4aef3af30d ; 2026-12-04T07:00:44Z|merge|fcef194a43	design-note=1
+4045	2026-12-03T09:43:34+01:00
+4046	2026-12-03T12:09:27Z		2026-12-03T11:59:30Z|merge|79aaf269bd
+4047	2026-12-03T16:39:56+01:00		2026-12-03T12:36:46Z|merge|8949256d92
+4048	2026-12-03T13:58:32Z		2026-12-03T13:58:35Z|absorb-verify|7ff5a0ee89
+4049	2026-12-03T16:34:18+01:00		2026-12-03T13:59:08Z|merge|5473f25240	fixer=1
+4050	2026-12-03T16:58:12+01:00		2026-12-03T14:33:30Z|merge|00697b7312
+4051	2026-12-03T23:08:24+01:00		2026-12-03T21:43:05Z|merge|401d23b6dd	.claude/rules/brief-citations.md=1
+4052	2026-12-04T17:52:33+01:00		2026-12-03T16:10:54Z|head-moved|2a3466cdd2 ; 2026-12-03T18:34:50Z|merge|73ce3c7d22 ; 2026-12-04T07:33:17Z|merge|6cb6bf0723
+4053	2026-12-03T21:15:50+01:00		2026-12-03T16:11:55Z|merge|5b1b94d84c
+4055	2026-12-04T03:34:18+01:00		2026-12-03T22:09:13Z|merge|6e0da73e52 ; 2026-12-04T00:16:05Z|merge|4973ad3d17
+4056	2026-12-03T20:47:56+01:00		2026-12-03T19:10:15Z|merge|38006b98dd ; 2026-12-03T19:28:01Z|merge|38006b98dd
+4057	2026-12-03T18:49:36Z
+4058	2026-12-04T11:37:40+01:00		2026-12-03T20:14:05Z|merge|f244a1c64b
+4059	2026-12-03T19:56:21Z
+4060	2026-12-04T01:46:38+01:00		2026-12-03T21:13:18Z|merge|36d23f1644
+4061	2026-12-04T03:06:45+01:00		2026-12-03T21:13:57Z|merge|adb30f265c
+4062	2026-12-04T18:44:56+01:00		2026-12-03T21:14:30Z|introduced-red|381bed1abd ; 2026-12-04T11:41:48Z|merge|e4a72505ae
+4063	2026-12-04T04:51:54+01:00		2026-12-03T21:14:58Z|architecture-unsound|2b14a32de4 ; 2026-12-04T00:32:55Z|merge|3d2d5791e2
+4064	2026-12-04T11:09:39+01:00		2026-12-03T21:47:08Z|class-open|06f9548c85 ; 2026-12-04T03:57:31Z|merge|a9c060aba1
+4065	2026-12-04T04:05:10Z		2026-12-03T22:09:34Z|absorb-verify|b349f7e13c ; 2026-12-03T23:34:48Z|merge|cd14953069
+4066	2026-12-04T11:31:23+01:00		2026-12-03T22:31:35Z|class-open|1818a7e683 ; 2026-12-04T04:23:43Z|merge|f57fc854bb	tools/audit/briefs/fixer.md=1 ; carry_audit.py=1
+4067	2026-12-10T09:08:20+01:00		2026-12-04T08:34:46Z|merge|103751f5df ; 2026-12-04T19:23:33Z|merge|edbd6ac42c ; 2026-12-05T01:47:45Z|main-conflict|9822eebb88 ; 2026-12-05T10:12:18Z|code-defect|7c412fc19c ; 2026-12-05T19:36:39Z|class-open|18a499c9f1 ; 2026-12-06T10:57:28Z|merge|900316db89 ; 2026-12-09T03:05:50Z|merge|39b8026443 ; 2026-12-09T16:41:45Z|merge|da591ca2f0 ; 2026-12-10T01:52:02Z|ci-red|efbbad0e09 ; 2026-12-10T06:43:57Z|merge|b8f7b894cd	mutant-copy-unmeasured=1 ; handoff-wip-stale=4 ; mutant-probe-cmd=1 ; dispatch-resume=1
+4068	2026-12-04T05:47:18+01:00		2026-12-03T22:54:08Z|tests-unpinned|ef15214356 ; 2026-12-04T00:33:09Z|tests-unpinned|09960176bf ; 2026-12-04T03:42:02Z|merge|2015d1f50c
+4069	2026-12-04T05:11:40+01:00		2026-12-03T23:39:29Z|mutation-survivor|fc98361a2c ; 2026-12-04T03:46:48Z|merge|0cedc30f6a	mutant_run=1
+4070	2026-12-04T21:25:16+01:00		2026-12-03T22:54:29Z|test-kernel-dependent|0cf41d94b0 ; 2026-12-04T07:08:07Z|merge|edd8973748 ; 2026-12-04T19:06:31Z|merge|dc6b41f242
+4071	2026-12-04T11:22:24+01:00		2026-12-03T23:39:11Z|mutation-vacuous|a27b675286 ; 2026-12-04T03:47:37Z|merge|6e399fd041
+4073	2026-12-04T15:25:09+01:00		2026-12-04T07:01:44Z|merge|e776276a4a
+4074	2026-12-04T05:42:53+01:00		2026-12-04T03:05:43Z|merge|cd7dbf87cc
+4075	2026-12-04T11:14:47+01:00		2026-12-04T04:24:19Z|merge|093b85fdd4	tools/audit/briefs/fixer.md=1
+4077	2026-12-04T07:02:38Z
+4078	2026-12-04T15:55:39+01:00		2026-12-04T05:04:51Z|platform-defect|d4f808b49c ; 2026-12-04T08:46:16Z|merge|36825dce52
+4079	2026-12-05T17:19:38+01:00		2026-12-04T07:36:59Z|mutation-vacuous|6676ba1849 ; 2026-12-04T15:11:23Z|mutation-vacuous|4da978a06a ; 2026-12-04T18:50:13Z|mutation-vacuous|8b8b24d86d ; 2026-12-05T11:17:37Z|code-defect|efb14342dc ; 2026-12-05T15:47:43Z|merge|b366971f45	tools/audit/briefs/fixer.md=1
+4080	2026-12-04T13:35:34+01:00		2026-12-04T07:02:27Z|merge|a029a80a8a
+4081	2026-12-04T19:25:31+01:00		2026-12-04T09:49:24Z|class-open|0ce2c62c51 ; 2026-12-04T18:01:37Z|merge|0f1921d315
+4082	2026-12-05T13:45:01+01:00
+4083	2026-12-04T16:13:50+01:00		2026-12-04T08:46:52Z|merge|ed4340d17e
+4084	2026-12-04T17:33:19+01:00		2026-12-04T08:47:31Z|merge|280cac2317
+4085	2026-12-04T13:48:33+01:00		2026-12-04T08:48:20Z|merge|17d653eff6
+4086	2026-12-04T08:10:59Z
+4087	2026-12-04T17:22:59+01:00		2026-12-04T11:25:52Z|merge|b5e14439dc
+4088	2026-12-04T19:41:46+01:00		2026-12-04T11:26:25Z|merge|0bc01ce527
+4089	2026-12-04T13:12:37Z
+4090	2026-12-04T19:54:26+01:00		2026-12-04T14:06:12Z|policy-text-broken|71c1cc423f ; 2026-12-04T18:18:04Z|merge|c17fbfbcee
+4091	2026-12-04T17:41:20+01:00		2026-12-04T14:48:12Z|merge|f9c345e176
+4092	2026-12-04T18:13:10+01:00		2026-12-04T16:42:25Z|merge|e862c3df57
+4093	2026-12-04T21:09:16Z
+4094	2026-12-04T22:11:37Z
+4095	2026-12-05T00:01:04+01:00		2026-12-04T22:58:33Z|merge|52f9b4ae86
+4096	2026-12-05T15:55:59+01:00		2026-12-05T09:25:37Z|code-defect|8a3b2bf145 ; 2026-12-05T13:40:01Z|merge|88cf00a595
+4097	2026-12-06T16:21:38+01:00		2026-12-05T09:26:16Z|architecture-unsound|7aa7a9a416 ; 2026-12-05T19:05:55Z|class-open|06b97f2806 ; 2026-12-06T10:47:31Z|merge|dd81bffd95
+4098	2026-12-05T10:39:05+01:00		2026-12-05T09:27:01Z|merge|8d52b13051
+4099	2026-12-06T14:12:34+01:00		2026-12-05T09:42:43Z|mutation-vacuous|b682843478 ; 2026-12-05T15:45:48Z|mutation-vacuous|bb63f4218f ; 2026-12-06T00:01:57Z|merge|3094bcb702	fixer-step-5=1
+4100	2026-12-05T11:01:03+01:00		2026-12-05T09:28:02Z|merge|b88bf3b559
+4101	2026-12-05T11:13:02+01:00		2026-12-05T09:28:43Z|merge|46f627b2ee
+4102	2026-12-05T11:21:04+01:00		2026-12-05T09:29:19Z|merge|b38cd08a04
+4103	2026-12-05T16:04:23+01:00		2026-12-05T09:30:11Z|mutation-vacuous|14c1a0713f ; 2026-12-05T13:40:33Z|merge|fe2f3c2da3
+4104	2026-12-07T12:30:41+01:00		2026-12-05T16:03:46Z|mutation-vacuous|906ea2f3c4 ; 2026-12-05T18:58:16Z|merge|565149cf7c ; 2026-12-05T22:56:09Z|mutation-vacuous|3015b840ef ; 2026-12-06T10:31:21Z|merge|dd646e6ca2 ; 2026-12-07T09:44:02Z|merge|c5e7b033b6
+4105	2026-12-05T04:31:18Z
+4106	2026-12-08T09:40:18+01:00		2026-12-05T21:29:25Z|class-open|6afe7c97e4 ; 2026-12-06T10:48:14Z|merge|a2272f6e08 ; 2026-12-07T03:09:32Z|mutation-vacuous|4905ff6a6e ; 2026-12-07T06:59:21Z|merge|4905ff6a6e ; 2026-12-07T16:08:04Z|merge|78ac7e60f2 ; 2026-12-07T16:09:17Z|merge|78ac7e60f2	prepr-fill-red=1
+4107	2026-12-05T17:09:41+01:00		2026-12-05T15:24:40Z|merge|0446d03073	step-ref=1 ; frugal-inline-guard=1
+4108	2026-12-06T22:44:12+01:00		2026-12-05T18:57:13Z|class-open|1b6f9d5d60 ; 2026-12-05T18:58:45Z|class-open|1b6f9d5d60 ; 2026-12-06T10:48:54Z|merge|50b40df29a	PROMPT.md=3 ; .claude/rules/ci-autofix.md=1
+4109	2026-12-05T15:57:52+01:00		2026-12-05T13:41:00Z|merge|4ee4a27423
+4110	2026-12-10T00:38:57+01:00		2026-12-05T14:39:50Z|merge|e75d9e9387
+4111	2026-12-06T18:11:49+01:00		2026-12-05T17:50:56Z|mutation-vacuous|fe8ebad638 ; 2026-12-06T10:57:58Z|merge|da532560fb	review_packet.py=1
+4112	2026-12-06T12:39:46+01:00		2026-12-05T19:06:19Z|class-open|0ba97e6861 ; 2026-12-06T00:02:44Z|merge|d5176676fe	prepr.sh=1 ; handoff-wip=1
+4113	2026-12-06T02:04:23+01:00		2026-12-05T23:44:59Z|merge|3d2df02593
+4114	2026-12-05T23:34:01+01:00		2026-12-05T22:10:40Z|merge|c76adee12e
+4115	2026-12-06T19:25:56+01:00		2026-12-06T02:02:19Z|merge|4a209f5590	prepr-closures=1 ; re-fire=1
+4116	2026-12-06T17:27:48+01:00		2026-12-06T00:31:51Z|class-open|e80285823c ; 2026-12-06T10:32:02Z|merge|9c34ad7538	.claude/rules/defect-root-cause.md=1
+4117	2026-12-07T07:59:59+01:00		2026-12-06T00:44:11Z|merge|99e3acfff9	prepr-full-oom=1
+4118	2026-12-07T18:27:29+01:00		2026-12-06T10:49:18Z|comment-displaced|e2f6bd1978 ; 2026-12-06T15:33:43Z|merge|e8d95bd009 ; 2026-12-07T16:31:55Z|merge|3cbd0c234c
+4119	2026-12-07T06:54:25+01:00		2026-12-06T02:37:14Z|merge|21c80e194a	tools/audit/briefs/fixer.md=1
+4120	2026-12-10T02:53:20+01:00		2026-12-06T10:32:37Z|merge|d69e6f184c ; 2026-12-09T12:57:45Z|merge|17af7d56e2 ; 2026-12-09T21:58:33Z|merge|164d4add7e	prepr-closures=1 ; wip-ref=1
+4121	2026-12-06T13:35:30+01:00		2026-12-06T00:10:53Z|merge|8690ae5b26
+4122	2026-12-06T16:31:38+01:00		2026-12-06T10:58:26Z|merge|a91f96af2e
+4124	2026-12-06T16:49:27+01:00		2026-12-06T10:49:50Z|merge|cf3b28cd87
+4125	2026-12-07T08:35:14+01:00		2026-12-06T10:33:05Z|merge|715bda27f1 ; 2026-12-07T00:45:24Z|merge|869c146a4e
+4126	2026-12-06T17:29:04+01:00		2026-12-06T10:33:32Z|merge|2abb731b8e	features-freeze=1
+4127	2026-12-08T16:02:51+01:00		2026-12-06T13:57:19Z|mutation-vacuous|e2fe0e4b60 ; 2026-12-07T00:54:44Z|mutation-vacuous|6235dda2dd ; 2026-12-08T14:18:00Z|merge|235d667b49
+4128	2026-12-06T18:43:55+01:00		2026-12-06T10:50:45Z|merge|40d5aba76f	mutant_run-copy-tree=1
+4129	2026-12-07T05:52:23+01:00		2026-12-06T10:23:59Z|merge-conflict|fdda72676b ; 2026-12-06T13:58:40Z|merge|9226706660
+4130	2026-12-10T20:48:40+01:00		2026-12-07T03:24:37Z|mutation-vacuous|2b5e627525 ; 2026-12-09T09:53:35Z|merge|76746dc12f	tools/audit/briefs/fixer.md=5 ; .claude/rules/finding-propagation.md=1
+4131	2026-12-06T12:40:55Z
+4132	2026-12-07T10:15:45+01:00		2026-12-07T01:03:29Z|class-open|d27328c67f ; 2026-12-07T07:12:50Z|merge|6fa08f2cfc	tools/audit/briefs/fixer.md=3 ; tools/audit/seat/failure_logs.sh=1
+4133	2026-12-07T06:05:55+01:00		2026-12-06T13:35:39Z|merge|42e33f08d3
+4134	2026-12-06T17:23:36+01:00		2026-12-06T10:58:55Z|merge|6b89086300
+4135	2026-12-06T17:30:49+01:00		2026-12-06T13:01:54Z|merge|d2705abb38
+4136	2026-12-09T18:28:02+01:00		2026-12-07T17:06:44Z|merge|dcc5d72ede ; 2026-12-09T07:38:50Z|merge|3c3ff5fed7 ; 2026-12-09T14:53:41Z|merge|dced98352b
+4137	2026-12-06T17:32:39+01:00		2026-12-06T12:36:09Z|merge|b569b416ac
+4138	2026-12-10T06:35:30+01:00		2026-12-06T19:36:35Z|class-open|15036d6767 ; 2026-12-06T20:34:59Z|class-open|15036d6767 ; 2026-12-09T08:30:44Z|budget-stale|7f164b6dcb ; 2026-12-09T14:01:56Z|merge|aab3c0ca89	fixer-d09=1 ; tools/audit/briefs/fixer.md=1 ; dispatch=1
+4139	2026-12-10T20:04:48+01:00		2026-12-10T16:53:43Z|red-check|15ec786c02 ; 2026-12-10T19:04:02Z|merge|15ec786c02
+4141	2026-12-10T20:03:43+01:00		2026-12-10T16:54:23Z|ci-red|6060e22bd5 ; 2026-12-10T19:02:57Z|merge|6060e22bd5
+4143	2026-12-08T11:25:56+01:00		2026-12-06T14:38:16Z|merge|b5128c7290 ; 2026-12-07T17:07:23Z|merge|05d9e947c8 ; 2026-12-07T19:14:58Z|merge|cd6070c4ce
+4145	2026-12-07T06:18:31+01:00		2026-12-06T14:39:13Z|merge|8324e8ed85
+4146	2026-12-09T21:44:52+01:00		2026-12-06T16:39:57Z|conflict|604a0cbefc ; 2026-12-07T00:45:52Z|merge|79812ef908 ; 2026-12-09T15:02:16Z|merge|c6e7f4b2fe
+4147	2026-12-07T10:27:35+01:00		2026-12-07T03:55:53Z|merge|e13c482881
+4148	2026-12-12T12:08:38+01:00		2026-12-09T09:13:15Z|merge|e9128ab0f5 ; 2026-12-10T01:52:40Z|inherited-red|e5de5d12c3 ; 2026-12-10T23:24:22Z|merge|35c993fb6b ; 2026-12-11T12:30:59Z|merge|40001a6a1e
+4149	2026-12-10T00:07:30+01:00		2026-12-09T13:13:40Z|merge|c6f87498be
+4150	2026-12-07T06:29:16+01:00		2026-12-06T18:02:31Z|merge|aa6e19261f
+4151	2026-12-07T06:40:14+01:00		2026-12-06T19:37:40Z|merge|193d246640 ; 2026-12-06T20:34:34Z|merge|193d246640
+4153	2026-12-10T18:03:50+01:00		2026-12-09T19:08:11Z|merge|0f48fb0c84 ; 2026-12-10T02:50:49Z|merge|40eb3de48c ; 2026-12-10T12:52:02Z|merge|d7e88db84b	merge-semantic=1 ; seat-identity=1
+4154	2026-12-14T20:08:01+01:00		2026-12-07T17:08:12Z|merge|d1863a2ec0 ; 2026-12-09T08:53:03Z|merge|663a180552 ; 2026-12-09T21:59:48Z|head-moved|e2dbc43c71 ; 2026-12-09T23:54:01Z|red-head|db756d99bb ; 2026-12-10T04:32:42Z|red-head|a2453ea7bd ; 2026-12-10T22:25:09Z|merge|3aa5b90e17 ; 2026-12-11T12:33:49Z|merge|c473240c6d ; 2026-12-13T02:05:17Z|class-open|e78875523b ; 2026-12-13T05:15:20Z|merge|40f7fe76bb ; 2026-12-13T06:27:15Z|golden-stale|c330432a54 ; 2026-12-13T11:53:13Z|merge|cef803483c ; 2026-12-13T16:36:36Z|ci-red|df99f5715b ; 2026-12-13T19:25:04Z|merge|fbb072e352 ; 2026-12-14T18:32:04Z|merge|a68445d5c0	closure-check-usage=4 ; merge-conflict=1 ; seat-identity=1 ; derive-closures=1 ; step-ref=1
+4155	2026-12-13T09:48:45+01:00		2026-12-09T08:31:38Z|class-open|25b5054fed ; 2026-12-09T14:43:10Z|merge|e0def7fccd ; 2026-12-11T08:34:26Z|class-open|381e25c576 ; 2026-12-13T05:56:33Z|main-conflict|2513cf10b1 ; 2026-12-13T08:46:42Z|merge|55c2b99921
+4156	2026-12-08T14:13:13+01:00		2026-12-07T14:08:51Z|merge|e3bf280a42 ; 2026-12-07T17:55:16Z|merge|4b3f64c950
+4157	2026-12-07T17:13:02+01:00		2026-12-07T14:09:28Z|merge|b9a2ead7e5
+4158	2026-12-07T10:54:22+01:00		2026-12-07T00:43:27Z|merge|6ef0eb9fb1
+4159	2026-12-12T21:25:11+01:00		2026-12-09T14:02:50Z|merge|623b1babf0 ; 2026-12-10T10:22:54Z|mutation-vacuous|04c503e16b ; 2026-12-10T19:08:36Z|merge|d2ebe16d24 ; 2026-12-11T06:40:07Z|test-red|716a96c053 ; 2026-12-11T08:35:25Z|mutation-vacuous|7180b5fbe8	tools/audit/briefs/fixer.md=3
+4160	2026-12-07T02:00:14+01:00
+4161	2026-12-09T11:12:22+01:00		2026-12-07T00:44:24Z|merge|1c1655cbba ; 2026-12-09T07:39:52Z|merge|0329ceae97
+4162	2026-12-09T18:17:40+01:00		2026-12-09T08:32:08Z|merge|08914c96e1
+4163	2026-12-10T13:09:34+01:00		2026-12-09T01:14:05Z|merge|4e1f2701e2	brief-carry-marker=1
+4164	2026-12-11T00:03:52+01:00		2026-12-09T01:11:28Z|harness|68ba01adff ; 2026-12-09T08:41:18Z|merge|e16d1d6c0b ; 2026-12-09T23:55:08Z|introduced-red|730c8dffcf ; 2026-12-10T06:46:12Z|ci-unread|730c8dffcf ; 2026-12-10T09:52:51Z|merge-conflict|8c5d6e9542 ; 2026-12-10T21:02:30Z|ci-red|eb3ab821b7 ; 2026-12-10T23:03:27Z|merge|7cb8a2d454
+4165	2026-12-07T00:25:21Z
+4166	2026-12-07T20:15:10+01:00		2026-12-07T17:09:01Z|merge|27c61d9823	tools/audit/briefs/fixer.md=1
+4168	2026-12-07T10:43:53+01:00		2026-12-07T04:41:42Z|merge|ba5686236e	tools/audit/briefs/fixer.md=1
+4169	2026-12-09T11:43:11+01:00		2026-12-07T14:09:58Z|mutation-vacuous|f276fe5af5 ; 2026-12-09T00:48:43Z|merge|b34de3c391	mutant-probe-inert-edit=1
+4170	2026-12-09T12:29:46+01:00		2026-12-07T14:10:31Z|mutation-vacuous|26cd0864ff ; 2026-12-09T01:12:37Z|merge|0e9d2eaae0
+4171	2026-12-09T04:24:31+01:00
+4172	2026-12-09T23:01:40+01:00		2026-12-09T08:32:32Z|code-defect|4c01523a86 ; 2026-12-09T12:46:08Z|merge|4568312881	tools/audit/briefs/fixer.md=2
+4173	2026-12-12T15:53:38+01:00		2026-12-08T07:30:30Z|class-open|a7f26bbb2a ; 2026-12-09T08:42:02Z|merge|5c03be994f ; 2026-12-12T14:50:29Z|merge|42e3dcb660	tools/audit/briefs/fixer.md=4
+4174	2026-12-09T18:19:33+01:00		2026-12-09T08:42:43Z|merge|2e485eb0be	ruling-reading=1
+4175	2026-12-13T15:16:32+01:00		2026-12-07T08:57:56Z|mutation-vacuous|eba2705211 ; 2026-12-09T09:24:26Z|merge|5f7c80ee43 ; 2026-12-11T11:08:48Z|seat-stopped|e41f253721 ; 2026-12-12T15:51:18Z|mutation-vacuous|6e68498009 ; 2026-12-13T02:51:42Z|metric-gamed|81b5473658 ; 2026-12-13T12:32:32Z|merge|db4c8c6ffa	tests/run.sh=1 ; tools/audit/briefs/fixer.md=1 ; tests/closure.py=1 ; tests/config_flow_steps.py=1 ; PROMPT.md=1
+4176	2026-12-07T20:12:14+01:00		2026-12-07T14:11:07Z|merge|b8963a1939
+4177	2026-12-08T16:15:37+01:00		2026-12-07T07:52:59Z|mutation-vacuous|69535197f9 ; 2026-12-08T08:34:07Z|carry-missing|34959205ec ; 2026-12-08T14:11:07Z|merge|34959205ec
+4178	2026-12-09T22:30:13+01:00		2026-12-09T09:01:29Z|merge|32e1463b06
+4179	2026-12-13T07:57:30+01:00		2026-12-09T09:02:11Z|merge|66b9d50cc3 ; 2026-12-13T01:45:00Z|merge|375437988c ; 2026-12-13T02:09:19Z|merge|fc29bbbbe5	replay-local-box=1 ; fixer-design-test-home=1
+4180	2026-12-09T10:31:39+01:00		2026-12-09T01:14:56Z|merge|e24e544f06 ; 2026-12-09T07:41:57Z|merge|ac7521e489
+4181	2026-12-08T16:31:00+01:00		2026-12-08T14:06:15Z|merge|0337e06885	harness-gh-flag=1 ; prepr-closures=1
+4182	2026-12-07T16:59:10+01:00			seat-output=1
+4183	2026-12-13T13:23:15+01:00		2026-12-09T15:47:10Z|defect|7544061ff4 ; 2026-12-13T02:10:11Z|metric-gamed|fea9fa2828 ; 2026-12-13T11:36:18Z|merge|7b1f0947ca	r11-nightly-slow-lane-4183-coldrank-p2=3 ; r11-nightly-slow-lane-4183-coldrank-mergemain=2 ; r11-nightly-slow-lane-4183-coldrank-mergemain2=2 ; r11-nightly-slow-lane-4183-rewrap2=3
+4184	2026-12-07T20:06:11Z
+4185	2026-12-08T11:45:32Z
+4186	2026-12-08T18:08:21Z
+4187	2026-12-09T18:16:40+01:00		2026-12-09T08:43:28Z|merge|ea4a9fa0f9
+4188	2026-12-09T09:56:32+01:00		2026-12-09T02:01:57Z|merge|442433e46f
+4189	2026-12-09T12:55:59+01:00		2026-12-09T07:42:04Z|merge|339048fa29	mutation-table-const-literal=1
+4190	2026-12-09T18:36:38+01:00		2026-12-09T08:33:00Z|merge|495d76aea4
+4191	2026-12-09T18:21:08+01:00		2026-12-09T08:53:37Z|merge|03573d8a69
+4192	2026-12-10T23:02:35+01:00		2026-12-09T10:17:51Z|class-open|56ffa7fb9d ; 2026-12-09T15:02:52Z|merge|b94598f651 ; 2026-12-10T01:53:14Z|mutation-vacuous|15636000e0 ; 2026-12-10T22:02:11Z|merge|3fe8c9ea76	fixer=2 ; .claude/rules/gate-scoping.md=1
+4193	2026-12-10T02:55:08+01:00		2026-12-09T08:33:27Z|mutation-vacuous|d6a361f9ab ; 2026-12-09T14:54:09Z|mutation-vacuous|50bba18b49 ; 2026-12-09T19:08:58Z|merge|a9b6152903	fixer-continuation=1 ; cloud-graphql=1
+4194	2026-12-09T22:03:18+01:00		2026-12-09T10:37:25Z|functionality-lost|aa30313654 ; 2026-12-09T16:42:34Z|merge|4182ad2b73	ruling-premise=1
+4195	2026-12-10T05:59:38+01:00		2026-12-09T09:34:16Z|class-open|5d3fe577df ; 2026-12-09T14:43:51Z|merge|2486e7c406
+4196	2026-12-09T22:42:21+01:00		2026-12-09T11:39:16Z|merge|025f949d48
+4197	2026-12-09T21:54:13+01:00		2026-12-09T13:14:40Z|merge|e509bcf992	brief-seven-start-cost=1 ; replay-cost-box=1
+4198	2026-12-09T21:41:25+01:00		2026-12-09T12:46:54Z|merge|4fe36f903f	mutant-run-json-inert=1
+4199	2026-12-09T22:18:33+01:00		2026-12-09T13:29:39Z|harness|64e893421b ; 2026-12-09T16:43:20Z|merge|39f6b9a2e3	fixer-identity=1
+4200	2026-12-10T13:03:55+01:00		2026-12-09T19:09:36Z|mutation-vacuous|7563aa4629 ; 2026-12-09T23:56:00Z|class-open|b046055a58 ; 2026-12-10T12:02:02Z|merge|e81ed47cff	tools/audit/briefs/fixer.md=4
+4201	2026-12-10T19:30:52+01:00		2026-12-09T19:40:36Z|class-open|00402c8811 ; 2026-12-10T09:54:25Z|merge|3133942cc5	seat-identity=1 ; closure-classification=1 ; harness-output-side-effect=1 ; features-block-scope=1 ; pin-killed=1 ; wip-ref=1
+4202	2026-12-11T08:22:45+01:00		2026-12-09T16:43:44Z|mutation-vacuous|ba7039eb5e ; 2026-12-09T23:57:14Z|ci-red-inherited|524bdb66af ; 2026-12-10T06:47:53Z|ci-red-inherited|f7ec56a116 ; 2026-12-10T19:02:12Z|merge-conflict|f5915d2e52 ; 2026-12-10T22:20:53Z|merge|dcce82f306
+4203	2026-12-12T19:40:38+01:00		2026-12-09T19:10:02Z|code-defect|3ef958909f ; 2026-12-09T22:01:42Z|mutation-vacuous|98543848ec ; 2026-12-09T23:58:11Z|ci-red|cbc65ea7d5 ; 2026-12-10T21:04:54Z|ci-red|b0eb2ecaa6 ; 2026-12-10T22:36:48Z|ci-red|b0eb2ecaa6	ciproxy-concurrency=1 ; seat-identity=1 ; prepr-scoped=1
+4204	2026-12-09T22:05:17+01:00
+4205	2026-12-10T03:06:45+01:00		2026-12-09T22:04:00Z|merge|9ef50ff9e7	seat-identity-pin=1 ; prepr-closures=1
+4207	2026-12-10T04:07:55+01:00
+4208	2026-12-11T00:18:07+01:00		2026-12-09T23:59:06Z|tests-red|27876fec6b ; 2026-12-10T01:54:22Z|ci-red|9747a35c79 ; 2026-12-10T23:17:31Z|merge|47716580f6	features_freeze.py=1 ; run.sh=1
+4209	2026-12-10T04:44:58+01:00		2026-12-10T01:54:54Z|merge|f844ed5317
+4210	2026-12-10T04:32:38+01:00		2026-12-10T01:58:45Z|merge|d4d424e764 ; 2026-12-10T02:11:44Z|merge|d4d424e764 ; 2026-12-10T02:15:33Z|merge|d4d424e764 ; 2026-12-10T03:19:49Z|merge|d4d424e764
+4211	2026-12-11T01:06:09+01:00		2026-12-10T01:56:23Z|ci-red|421a03bccb ; 2026-12-10T19:29:31Z|ci-red|e3de48dbb6 ; 2026-12-10T22:31:26Z|ci-red|37293114e6 ; 2026-12-11T00:05:50Z|merge|37293114e6
+4212	2026-12-10T20:06:36+01:00		2026-12-10T01:57:43Z|introduced-red|8b76c243e9 ; 2026-12-10T19:04:01Z|merge|a4b7070cf8 ; 2026-12-10T19:04:50Z|merge|a4b7070cf8
+4213	2026-12-10T13:40:57+01:00		2026-12-10T01:59:32Z|ci-red|262a3d3e7b ; 2026-12-10T06:49:44Z|ci-red|262a3d3e7b ; 2026-12-10T12:35:43Z|merge|395cbbd55b
+4214	2026-12-10T13:29:30+01:00		2026-12-10T08:27:36Z|absorb-verify|841dafdcaa ; 2026-12-10T09:42:19Z|merge|a57e5e9270
+4215	2026-12-10T12:59:37+01:00		2026-12-10T02:03:06Z|introduced-red|bbd1ee3853 ; 2026-12-10T07:22:44Z|merge|bbd1ee3853
+4216	2026-12-10T21:13:15+01:00		2026-12-10T02:04:34Z|tests-red|1e0fe77dbf ; 2026-12-10T07:40:13Z|merge|1384181d96	features-freeze=1
+4217	2026-12-10T12:44:56+01:00		2026-12-10T02:51:51Z|introduced-red|565086d632 ; 2026-12-10T04:34:18Z|merge|565086d632
+4218	2026-12-10T12:47:23+01:00		2026-12-10T02:52:29Z|class-open|69dce95ccd ; 2026-12-10T06:19:41Z|ci-red-inherited|a7cb467184
+4219	2026-12-11T09:51:46+01:00		2026-12-10T23:26:00Z|merge|c20620060c ; 2026-12-11T08:50:56Z|merge|57b47d4277	.claude/rules/ci-autofix.md=1
+4220	2026-12-10T18:20:49+01:00		2026-12-10T17:04:50Z|merge|98cda1878d
+4221	2026-12-11T00:25:13+01:00		2026-12-10T06:50:04Z|class-open|d2d0118e15 ; 2026-12-10T22:21:59Z|merge|782feace50	prepr-closures=1 ; features-freeze=1 ; frugal-routing=1 ; pin-killed=1
+4222	2026-12-12T20:00:05+01:00		2026-12-10T21:01:56Z|merge|70d74875d2 ; 2026-12-10T22:24:11Z|merge|59319d80f6 ; 2026-12-11T08:39:47Z|conflict|8944040d93 ; 2026-12-11T08:40:36Z|class-open|2e068d4f10 ; 2026-12-12T15:56:05Z|class-open|89f1a26569	tools/audit/seat/remerge_main.sh=1
+4223	2026-12-12T16:34:18+01:00		2026-12-10T08:30:24Z|mutation-vacuous|d60e7c0b3b ; 2026-12-10T09:57:17Z|mutation-vacuous|9a417e05fb ; 2026-12-11T08:41:29Z|frozen-growth|cae10994d5 ; 2026-12-12T14:36:37Z|merge|b05612fb3e	guard_pins=1
+4224	2026-12-12T19:33:47+01:00		2026-12-10T20:40:42Z|merge-conflict|72390eed48 ; 2026-12-10T21:58:28Z|merge|34d04081de ; 2026-12-11T06:19:56Z|merge|0954f0664a	prepr.sh=1 ; .claude/rules/gate-scoping.md=1 ; tools/audit/briefs/fixer.md=1
+4225	2026-12-10T13:31:53+01:00
+4226	2026-12-12T23:18:31+01:00		2026-12-10T17:07:33Z|class-open|ea38194d4f ; 2026-12-10T17:08:42Z|class-open|ea38194d4f ; 2026-12-11T09:19:16Z|class-open|83b46847f8
+4227	2026-12-10T19:42:18+01:00
+4228	2026-12-10T19:04:06+01:00
+4229	2026-12-11T07:40:06+01:00		2026-12-11T06:38:08Z|merge|154661aa3c	tools/audit/briefs/root-cause.md=1
+4230	2026-12-11T00:12:04+01:00		2026-12-10T23:11:39Z|merge|1b2adc4347
+4231	2026-12-12T16:05:26+01:00		2026-12-11T06:06:43Z|ci-red|00a1fbe7fd ; 2026-12-11T08:43:18Z|ci-red|7fc9bb2231 ; 2026-12-12T12:07:18Z|ci-red|3c93ce3c61 ; 2026-12-12T14:53:13Z|merge|3c93ce3c61	module-drain-scripts=1
+4232	2026-12-11T07:37:41+01:00		2026-12-11T06:35:30Z|merge|326fd8f0a9
+4233	2026-12-10T23:11:56+01:00		2026-12-10T22:11:14Z|merge|1becd12853
+4234	2026-12-12T18:25:26Z		2026-12-11T06:08:01Z|absorb-verify|50fb5520ef ; 2026-12-12T16:00:36Z|absorb-verify|9e752a42fd	tools/audit/briefs/fixer.md=1
+4235	2026-12-12T18:36:03Z		2026-12-11T08:44:25Z|head-moved|35a6f04438 ; 2026-12-11T11:12:29Z|ci-red|d1203b50c7 ; 2026-12-11T11:13:13Z|seat-stopped|d1203b50c7
+4236	2026-12-11T01:08:10+01:00		2026-12-11T00:07:08Z|merge|614a9e1a5a
+4237	2026-12-12T17:16:16+01:00		2026-12-11T06:32:58Z|class-open|260e570ed1 ; 2026-12-12T16:14:32Z|merge|a3a70ea5fc	fixer-identity=1 ; frugal-routing=1
+4238	2026-12-11T09:36:08+01:00		2026-12-11T08:35:37Z|merge|c8d14f4b88	seat-identity=1
+4240	2026-12-14T09:38:55+01:00		2026-12-11T11:14:02Z|class-open|9c0110ab69 ; 2026-12-12T16:02:35Z|metric-gamed|ee1f4a5ee8 ; 2026-12-13T10:19:14Z|merge|b184798280 ; 2026-12-13T14:31:16Z|tests-red|4d8fa991ad ; 2026-12-13T16:46:00Z|merge|907894c7d4 ; 2026-12-14T06:36:42Z|merge|2fe87cd2c2	freeze-closure-check=1 ; freeze-pin-killed=1 ; mergemain5-pin-killed=1 ; mergemain4-closure-check=1 ; mergemain4-identity=1 ; fixer-brief-identity=1 ; fixer-brief-closure-check=1 ; mergemain-identity=1 ; mergemain-pin-killed=1 ; mergemain-closure-check=1 ; fixer-brief-pin-killed=2 ; tools/audit/briefs/fixer.md=2
+4241	2026-12-12T10:52:05+01:00		2026-12-11T11:14:42Z|merge|2980dbab35
+4245	2026-12-12T17:26:50+01:00		2026-12-12T16:03:54Z|merge|7f5de75d71	fixer-identity=1 ; prepr-closures=1
+4246	2026-12-12T15:48:55+01:00		2026-12-12T14:45:19Z|merge|a4e4dee14d
+4247	2026-12-13T00:37:49+01:00
+4248	2026-12-12T19:40:51+01:00
+4249	2026-12-13T03:17:47+01:00		2026-12-12T16:05:51Z|mutant-survives|751b441b8f ; 2026-12-12T16:06:54Z|mutant-survives|dfc73f28f6	dispatch/fixer-r11-outside-hybrid-source-p3a-4249-repair3/PROMPT.md=1
+4250	2026-12-12T23:23:25+01:00			tools/audit/briefs/fixer.md=1
+4251	2026-12-13T00:52:17+01:00		2026-12-12T16:08:07Z|class-open|38c1f10d2c	review-rig=1 ; prepr-closures=1 ; background-limit=1
+4252	2026-12-13T07:51:33+01:00		2026-12-12T16:09:01Z|class-open|bbcb35e003 ; 2026-12-13T06:50:24Z|merge|40689c6318
+4253	2026-12-12T23:20:12+01:00
+4254	2026-12-13T18:34:48+01:00		2026-12-13T02:20:21Z|class-open|102597b3c4 ; 2026-12-13T05:16:46Z|tests-red|39e4508624 ; 2026-12-13T16:43:19Z|merge|49fca34022	r11-d0-combi-dhw-breach-price=1 ; features-block=1 ; .claude/rules/ci-autofix.md=1
+4255	2026-12-13T04:03:32+01:00		2026-12-13T02:21:04Z|merge|7600d77f5e	brief=2
+4256	2026-12-13T06:38:28+01:00		2026-12-12T19:52:06Z|code-defect|baf63fdd72	.claude/rules/gate-scoping.md=1 ; tools/audit/briefs/fix-review.md=1
+4257	2026-12-12T21:18:03+01:00			brief-source=1
+4258	2026-12-13T08:54:51+01:00		2026-12-13T02:21:56Z|class-open|ddaa547f28
+4259	2026-12-13T11:31:12+01:00		2026-12-13T01:22:12Z|merge|6dc14ad891	brief-source=1
+4260	2026-12-12T23:16:16+01:00			brief-closure-check=1 ; brief-null-control=1
+4261	2026-12-13T12:52:12+01:00		2026-12-13T02:22:44Z|unguarded-failure|0e1a0f0e09 ; 2026-12-13T02:23:23Z|introduced-red|0e1a0f0e09 ; 2026-12-13T04:35:47Z|mutation-vacuous|8ba549d547 ; 2026-12-13T08:50:16Z|introduced-red|63d4de3282 ; 2026-12-13T11:20:39Z|merge|ca6512d33d	seat-identity=1 ; brief-closure-check=1 ; seam-number-only-merge-subject=1 ; prepr-closures=1
+4264	2026-12-13T01:05:45+01:00			dev/governance/roles/evaluator.md=2 ; seat-identity=1 ; PREPR_SKIP_CLOSURES=1
+4265	2026-12-13T07:03:00+01:00		2026-12-13T02:24:39Z|harness|bc888b2a3e ; 2026-12-13T06:01:44Z|merge|9d9e273325	fixer-step-3=1
+4266	2026-12-13T05:05:51+01:00
+4268	2026-12-13T04:32:49+01:00
+4269	2026-12-13T05:03:11Z
+4270	2026-12-13T06:08:24+01:00
+4271	2026-12-14T11:28:09+01:00		2026-12-13T09:12:51Z|mutation-vacuous|7ed74a6f79 ; 2026-12-13T19:09:08Z|merge|61ede6e50a ; 2026-12-14T06:38:29Z|conflict|ca32615179 ; 2026-12-14T10:13:01Z|merge|69690264b7	.claude/rules/gate-scoping.md=1 ; .claude/rules/ratchet-budgets.md=1
+4273	2026-12-14T07:27:34+01:00		2026-12-13T11:28:31Z|class-open|afbf95c9df ; 2026-12-13T14:19:22Z|tests-red|9ab696b613 ; 2026-12-13T17:10:59Z|merge|ba3bdb83d9 ; 2026-12-14T06:03:08Z|merge|ef53418383	brief=3
+4275	2026-12-13T14:18:30+01:00		2026-12-13T13:16:46Z|merge|99194347cb
+4276	2026-12-14T00:21:43+01:00		2026-12-13T13:26:10Z|code-red|ddf65e5611 ; 2026-12-13T17:33:42Z|code-red|ec0ef573f3 ; 2026-12-13T19:25:54Z|code-red|a1d773fa36 ; 2026-12-13T22:15:42Z|merge|e701b6899d	fixer-step2-features-block=1 ; fixer-step3-harness-clock=1 ; repair-4276-scope=1 ; mergemain-4276-pin-killed=1 ; repair2-pin-killed=1 ; repair2-prepr-closures=1
+4277	2026-12-13T16:07:31+01:00		2026-12-13T14:51:39Z|merge|0d5a2f3556
+4278	2026-12-13T16:27:26+01:00		2026-12-13T15:03:45Z|merge|91b11dcd25
+4279	2026-12-13T18:10:39Z
+4280	2026-12-13T19:36:38+01:00
+4281	2026-12-13T22:13:30+01:00		2026-12-13T18:32:46Z|class-open|6d93d2af79 ; 2026-12-13T20:58:15Z|merge|68bbcc65d4
+4282	2026-12-14T14:18:24+01:00		2026-12-14T13:04:50Z|merge|ede9e0a227
+4283	2026-12-13T21:29:18Z
+4284	2026-12-14T00:34:46Z
+4285	2026-12-14T04:31:52+01:00		2026-12-14T03:14:07Z|merge|d113d9d761
+4286	2026-12-14T08:07:15+01:00		2026-12-14T07:00:51Z|merge|b5659c9617
+4287	2026-12-14T15:59:29+01:00		2026-12-14T14:45:29Z|merge|c286899d67
+4289	2026-12-14T22:22:59+01:00		2026-12-14T18:09:42Z|merge|9f293502ed
+4291	2026-12-14T17:52:16+01:00		2026-12-14T10:46:21Z|harness|7aad44c4fe ; 2026-12-14T16:25:24Z|merge|3858f6e476
+4293	2026-12-14T21:19:30+01:00		2026-12-14T19:31:05Z|merge|eca5da7a7f
diff --git a/dev/audit/rca/r11-friction-families/perpr-B.tsv b/dev/audit/rca/r11-friction-families/perpr-B.tsv
new file mode 100644
index 0000000000..f2994cf795
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/perpr-B.tsv
@@ -0,0 +1,54 @@
+4290	2026-12-15T01:44:20+01:00		2026-12-14T18:33:15Z|merge|7b91060f4d
+4294	2026-12-15T08:26:47+01:00		2026-12-15T07:05:46Z|merge|9caa413cca
+4295	2026-12-17T10:05:22+01:00		2026-12-15T03:18:48Z|bug|72302d3727 ; 2026-12-16T07:15:25Z|bug|22e34a8a6b ; 2026-12-16T21:15:11Z|class-open|ed94ab1ad3 ; 2026-12-17T06:56:59Z|mutation-survivor|e782404ea2 ; 2026-12-17T09:03:13Z|merge|16567c7b2a	.claude/rules/ci-autofix.md=2 ; mutation=1 ; .claude/rules/gate-scoping.md=1
+4296	2026-12-16T17:36:08+01:00		2026-12-16T07:15:58Z|metric-gamed|56d0de39ff ; 2026-12-16T12:26:03Z|merge|416ae3a447	.claude/rules/gate-scoping.md=2
+4297	2026-12-17T02:21:31+01:00		2026-12-16T09:56:06Z|mutation-vacuous|a449992710
+4298	2026-12-17T20:20:56+01:00			tools/audit/briefs/fixer.md=2
+4299	2026-12-15T07:26:17+01:00		2026-12-14T22:15:11Z|harness|d31a0884b9 ; 2026-12-15T06:02:08Z|merge|c3212a4a8a
+4300	2026-12-15T02:25:11+01:00		2026-12-14T20:22:43Z|harness|0793299943 ; 2026-12-15T00:42:54Z|merge|98ee3e270c
+4301	2026-12-18T14:23:52+01:00		2026-12-17T05:36:06Z|class-open|c87d798fb6 ; 2026-12-18T00:37:06Z|carry-missing|3d987a7f3f	tools/audit/briefs/fixer.md=8 ; .claude/rules/ci-autofix.md=1 ; .claude/rules/gate-scoping.md=1
+4302	2026-12-16T07:42:10+01:00		2026-12-15T02:46:19Z|harness|cc93471b7a ; 2026-12-16T06:21:50Z|merge|5bd87dff4a
+4303	2026-12-14T23:20:36+01:00
+4304	2026-12-15T01:56:33+01:00		2026-12-15T00:10:13Z|merge|c3e972abb0
+4305	2026-12-15T02:46:16+01:00
+4306	2026-12-15T04:22:42Z
+4307	2026-12-15T11:39:35+01:00		2026-12-15T07:20:45Z|merge|a134d51136
+4308	2026-12-16T14:59:48+01:00		2026-12-15T07:59:17Z|class-open|8c157394cf ; 2026-12-16T13:58:57Z|merge|dfd5e05be5	tools/audit/briefs/fixer.md=3
+4309	2026-12-15T08:24:19Z
+4310	2026-12-15T14:00:12Z
+4311	2026-12-16T07:23:07+01:00
+4312	2026-12-16T12:50:54+01:00		2026-12-16T11:31:14Z|merge|0c3b05665a
+4313	2026-12-16T09:13:06Z
+4314	2026-12-16T22:51:45+01:00		2026-12-16T13:59:49Z|merge|3f9f53de6a	tools/audit/briefs/fixer.md=2
+4315	2026-12-16T18:15:02+01:00		2026-12-16T17:13:06Z|merge|28755e1632	fixer-step-5=1
+4316	2026-12-16T17:17:21Z
+4317	2026-12-17T01:18:26+01:00		2026-12-16T21:15:53Z|mutation-vacuous|f8be1fd20f	fixer-step-5=1
+4318	2026-12-16T20:27:06Z
+4319	2026-12-17T05:08:29+01:00			tools/audit/briefs/fixer.md=1
+4320	2026-12-17T01:23:19Z
+4321	2026-12-17T13:45:00+01:00			frugal-routing=1
+4322	2026-12-17T01:23:28Z
+4323	2026-12-17T04:10:06Z
+4324	2026-12-18T07:55:02+01:00		2026-12-18T00:37:37Z|class-open|7168fb476b ; 2026-12-18T06:29:03Z|merge|65653bdab7	.claude/rules/finding-propagation.md=1
+4325	2026-12-17T12:52:19+01:00			.claude/rules/gate-scoping.md=1 ; builders=1
+4326	2026-12-17T21:25:08+01:00
+4328	2026-12-18T01:25:07+01:00
+4329	2026-12-17T14:09:24+01:00			gh-floor-record=1
+4330	2026-12-18T06:22:41+01:00		2026-12-18T01:43:23Z|class-open|fbc3452a61 ; 2026-12-18T05:21:48Z|merge|3a69c3e105	.claude/rules/gate-scoping.md=1 ; fixer=1
+4331	2026-12-18T01:12:22+01:00		2026-12-17T16:43:40Z|class-open|0f3081820b	pin-killed=1 ; closure-derive=1
+4334	2026-12-18T01:06:18+01:00			environment=1
+4335	2026-12-18T08:35:00+01:00		2026-12-18T00:41:43Z|class-open|ecf6a9340e	closure.py=1 ; dispatch=1 ; tools/audit/briefs/fixer.md=2 ; standards_scorecard.py=1 ; codeql_scope.py=2
+4338	2026-12-18T01:57:20+01:00			fixer-identity=1 ; frugal-routing=1
+4339	2026-12-18T21:17:19+01:00		2026-12-18T09:39:09Z|fix-incomplete|c9abe04223	.claude/rules/ci-autofix.md=2 ; .claude/rules/gate-scoping.md=2 ; tools/audit/briefs/fixer.md=2
+4340	2026-12-18T04:37:48+01:00			fixer-pin-killed=1
+4341	2026-12-18T11:45:58+01:00		2026-12-18T03:03:40Z|under-scoped|d714c8b7be ; 2026-12-18T10:43:34Z|merge|6bde7428e9
+4342	2026-12-18T11:54:06Z
+4343	2026-12-18T06:28:12+01:00
+4345	2026-12-18T12:52:16+01:00
+4347	2026-12-18T22:56:20+01:00		2026-12-18T21:28:52Z|merge|10f49e533e
+4348	2026-12-18T18:46:05+01:00		2026-12-18T17:41:08Z|merge|12a2862515	.claude/rules/ci-autofix.md=1
+4349	2026-12-19T09:54:27+01:00		2026-12-19T04:35:44Z|mutation-vacuous|5a0fe7e387
+4350	2026-12-19T00:35:16+01:00
+4352	2026-12-19T01:17:17+01:00
+4353	2026-12-19T08:11:17+01:00		2026-12-19T01:52:09Z|class-open|6c3f1ec28e	tools/audit/briefs/fixer.md=1
+4354	2026-12-19T04:30:38+01:00			tools/audit/briefs/fixer.md=1
diff --git a/dev/audit/rca/r11-friction-families/red-timing.txt b/dev/audit/rca/r11-friction-families/red-timing.txt
new file mode 100644
index 0000000000..c2e28abd60
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/red-timing.txt
@@ -0,0 +1,118 @@
+#3451	467f58500d	introduced-red	dispatch=2026-11-13T20:02:46Z	verdict=2026-11-13T20:50:44Z	in-flight	('2026-11-13T20:37:52Z', 'tests / fast (3.14)')
+#3451	93ba227138	ci-red	dispatch=2026-11-15T07:33:29Z	verdict=2026-11-15T07:47:19Z	no-failed-run	None
+#3521	35ebd383cd	self-test-red	dispatch=2026-11-15T00:10:07Z	verdict=2026-11-15T00:40:20Z	in-flight	('2026-11-15T00:36:21Z', 'governance / instrument-self-tests')
+#3551	ef7e3373e7	introduced-red	dispatch=2026-11-13T12:55:23Z	verdict=2026-11-13T13:57:55Z	in-flight	('2026-11-13T13:13:20Z', 'governance / instrument-self-tests')
+#3566	d9677a53d5	ci-red	dispatch=2026-11-14T01:17:56Z	verdict=2026-11-14T01:52:03Z	in-flight	('2026-11-14T01:19:03Z', 'tests / closures')
+#3611	f460c3a2b3	introduced-red	dispatch=2026-11-15T12:42:04Z	verdict=2026-11-15T13:22:40Z	in-flight	('2026-11-15T13:00:49Z', 'governance / instrument-self-tests')
+#3626	03c8a59184	ci-red	dispatch=2026-11-15T20:56:08Z	verdict=2026-11-15T21:17:22Z	in-flight	('2026-11-15T20:57:31Z', 'governance / policy-docs')
+#3627	43c1c7dbfd	introduced-red	dispatch=2026-11-16T00:42:26Z	verdict=2026-11-16T01:01:34Z	in-flight	('2026-11-16T00:43:49Z', 'governance / policy-docs')
+#3642	44766207b7	ci-red	dispatch=2026-11-15T23:18:57Z	verdict=2026-11-15T23:52:49Z	in-flight	('2026-11-15T23:45:56Z', 'pr-contract / pr-contract')
+#3662	9894911a81	red-check	dispatch=2026-11-17T20:28:09Z	verdict=2026-11-17T21:57:48Z	known-red	('2026-11-17T18:50:56Z', 'tests / replay')
+#3662	454d4fc425	red-check	dispatch=2026-11-18T01:52:52Z	verdict=2026-11-18T02:21:51Z	known-red	('2026-11-17T23:29:31Z', 'tests / replay')
+#3670	c0bc81e0a1	ci-red	dispatch=2026-11-16T19:43:03Z	verdict=2026-11-16T23:24:39Z	in-flight	('2026-11-16T23:43:57Z', 'tests / mutation')
+#3675	2abb0ac85b	ci-red	dispatch=2026-11-16T17:06:28Z	verdict=2026-11-16T17:56:18Z	no-failed-run	None
+#3685	abe961e6e5	ci-red	dispatch=2026-11-16T22:31:33Z	verdict=2026-11-17T00:42:43Z	known-red	('2026-11-16T22:04:06Z', 'tests / mutation')
+#3711	8518497c1a	ci-red	dispatch=2026-11-18T07:56:41Z	verdict=2026-11-18T09:55:49Z	known-red	('2026-11-18T07:22:53Z', 'tests / mutation')
+#3736	bdf0962458	tests-red	dispatch=2026-11-18T15:13:51Z	verdict=2026-11-18T23:30:40Z	in-flight	('2026-11-18T15:39:48Z', 'tests / mutation')
+#3805	d5b7cd56da	test-red	dispatch=2026-11-28T23:07:54Z	verdict=2026-11-28T23:49:05Z	known-red	('2026-11-28T22:11:51Z', 'tests / fast (3.14, 1/4)')
+#3825	db727d36e0	ci-red	dispatch=2026-11-22T01:12:56Z	verdict=2026-11-22T01:44:08Z	in-flight	('2026-11-22T11:42:52Z', 'governance / policy-docs')
+#3825	db727d36e0	ci-red	dispatch=2026-11-22T04:47:14Z	verdict=2026-11-22T05:06:49Z	in-flight	('2026-11-22T11:42:52Z', 'governance / policy-docs')
+#3838	d7029ade34	tests-red	dispatch=2026-11-25T11:00:14Z	verdict=2026-11-25T11:57:42Z	known-red	('2026-11-25T10:04:16Z', 'tests / fast (3.14)')
+#3841	b0ee904f74	tests-red	dispatch=2026-11-22T23:11:41Z	verdict=2026-11-23T00:34:35Z	known-red	('2026-11-22T20:16:25Z', 'tests / mutation')
+#3841	b53176e206	tests-red	dispatch=2026-11-25T14:10:22Z	verdict=2026-11-25T14:53:06Z	known-red	('2026-11-25T11:19:01Z', 'tests / mutation')
+#3845	2eaf6b1d29	ci-red	dispatch=2026-11-30T03:53:46Z	verdict=2026-11-30T04:22:33Z	known-red	('2026-11-30T01:55:39Z', 'tests / fast (3.14, 2/4)')
+#3863	8681cc72f6	tests-red	dispatch=2026-11-25T12:57:29Z	verdict=2026-11-25T13:35:19Z	no-failed-run	None
+#3867	107e630c70	introduced-red	dispatch=2026-11-22T18:38:46Z	verdict=2026-11-22T19:15:06Z	in-flight	('2026-11-22T19:05:54Z', 'governance / instrument-self-tests')
+#3869	4ab51be439	ci-red	dispatch=2026-11-26T05:58:07Z	verdict=2026-11-26T10:46:30Z	in-flight	('2026-11-26T06:00:47Z', 'tests / mutation')
+#3869	cd137bdc44	ci-red	dispatch=2026-11-29T03:22:10Z	verdict=2026-11-29T04:45:01Z	known-red	('2026-11-29T02:45:20Z', 'tests / nightly-ha (stable)')
+#3870	ef876fecad	ci-red	dispatch=2026-11-25T04:55:35Z	verdict=2026-11-25T05:49:20Z	known-red	('2026-11-25T04:30:54Z', 'tests / nightly-ha (stable)')
+#3870	61e49d1d83	test-red	dispatch=2026-11-25T11:48:54Z	verdict=2026-11-25T12:58:25Z	in-flight	('2026-11-25T12:11:38Z', 'tests / nightly-ha (stable)')
+#3872	a508539974	introduced-red	dispatch=2026-12-01T03:49:32Z	verdict=2026-12-01T04:25:53Z	in-flight	('2026-12-01T03:50:32Z', 'tests / mutation')
+#3889	a7a9c09806	introduced-red	dispatch=2026-11-25T05:30:13Z	verdict=2026-11-25T06:24:28Z	in-flight	('2026-11-25T05:30:42Z', 'tests / briefs')
+#3894	e04a759e94	test-red	dispatch=2026-11-25T12:05:36Z	verdict=2026-11-25T12:58:45Z	no-failed-run	None
+#3897	3eafef42fc	tests-red	dispatch=2026-11-29T05:28:26Z	verdict=2026-11-29T06:06:02Z	in-flight	('2026-11-29T06:05:49Z', 'tests / fast (3.14, 4/4)')
+#3897	90d7956652	introduced-red	dispatch=2026-11-29T12:12:00Z	verdict=2026-11-29T13:46:15Z	in-flight	('2026-11-29T12:33:23Z', 'governance / instrument-self-tests')
+#3897	1abad6450b	test-red	dispatch=2026-11-29T16:01:33Z	verdict=2026-11-29T16:29:39Z	known-red	('2026-11-29T15:35:12Z', 'tests / fast (3.14, 4/4)')
+#3902	fe2b516c71	ci-red	dispatch=2026-11-26T06:07:26Z	verdict=2026-11-26T06:32:40Z	in-flight	('2026-11-26T06:11:25Z', 'tests / fast (3.14)')
+#3902	eead33b0ac	ci-red	dispatch=2026-11-26T12:38:52Z	verdict=2026-11-26T13:18:28Z	in-flight	('2026-11-26T13:07:10Z', 'tests / closures')
+#3907	46cdd1f919	introduced-red	dispatch=2026-11-26T06:55:14Z	verdict=2026-11-26T07:44:50Z	known-red	('2026-11-26T06:53:18Z', 'tests / mutation')
+#3907	8c3f64114f	introduced-red	dispatch=2026-11-28T18:38:48Z	verdict=2026-11-28T19:12:15Z	known-red	('2026-11-28T17:37:08Z', 'tests / mutation')
+#3907	4eb26dc4af	introduced-red	dispatch=2026-11-29T04:33:38Z	verdict=2026-11-29T04:46:33Z	known-red	('2026-11-28T23:07:42Z', 'tests / mutation')
+#3907	8cd47bdde5	introduced-red	dispatch=2026-11-29T17:51:38Z	verdict=2026-11-29T18:35:25Z	known-red	('2026-11-29T15:29:01Z', 'tests / mutation')
+#3907	ed81004e79	tests-red	dispatch=2026-12-02T14:18:13Z	verdict=2026-12-02T14:56:53Z	known-red	('2026-12-02T13:48:34Z', 'tests / mutation')
+#3930	0108abf7f7	required-red	dispatch=2026-11-29T21:30:02Z	verdict=2026-11-29T22:07:15Z	known-red	('2026-11-29T19:55:45Z', 'tests / fast (3.14, 2/4)')
+#3933	93ce210c1e	ci-red	dispatch=2026-12-01T02:08:49Z	verdict=2026-12-01T02:43:40Z	known-red	('2026-12-01T01:32:40Z', 'tests / mutation')
+#3933	6c4a0c703b	tests-red	dispatch=2026-12-01T10:52:23Z	verdict=2026-12-01T11:38:51Z	in-flight	('2026-12-01T11:15:29Z', 'tests / fast (3.14, 1/4)')
+#3940	b9a499e4ba	ci-red	dispatch=2026-11-28T09:08:22Z	verdict=2026-11-28T09:52:41Z	known-red	('2026-11-28T08:53:12Z', 'tests / fast (3.14, 1/4)')
+#3941	bae5435043	ci-red	dispatch=2026-11-29T01:05:21Z	verdict=2026-11-29T01:26:14Z	in-flight	('2026-11-29T01:11:48Z', 'tests / fast (3.14, 1/4)')
+#3944	df3dbd867c	ci-red	dispatch=2026-11-29T01:07:48Z	verdict=2026-11-29T01:27:10Z	in-flight	('2026-11-29T01:12:18Z', 'tests / fast (3.14, 1/4)')
+#3945	92e3712af8	ci-red	dispatch=2026-11-28T18:41:58Z	verdict=2026-11-28T19:14:43Z	known-red	('2026-11-28T18:30:26Z', 'tests / fast (3.14, 1/4)')
+#3946	8cf0973532	ci-red	dispatch=2026-11-28T22:12:43Z	verdict=2026-11-28T23:09:12Z	no-failed-run	None
+#3946	8cf0973532	required-red	dispatch=2026-11-28T23:27:14Z	verdict=2026-11-28T23:50:59Z	no-failed-run	None
+#3947	dc637424e0	ci-red	dispatch=2026-11-29T12:26:03Z	verdict=2026-11-29T15:02:03Z	in-flight	('2026-11-29T15:22:45Z', 'pr-contract / pr-contract')
+#3947	0ca241ced8	ci-red	dispatch=2026-11-29T19:47:49Z	verdict=2026-11-29T21:25:03Z	in-flight	('2026-11-29T19:59:57Z', 'tests / fast (3.14, 2/4)')
+#3949	78d4d9d03a	ci-red	dispatch=2026-11-28T20:02:29Z	verdict=2026-11-28T20:59:10Z	in-flight	('2026-11-29T01:14:45Z', 'tests / fast (3.14, 1/4)')
+#3950	02f4017257	ci-red	dispatch=2026-11-28T20:13:11Z	verdict=2026-11-28T20:58:12Z	in-flight	('2026-11-29T01:17:26Z', 'tests / fast (3.14, 1/4)')
+#3953	8f186f9034	introduced-red	dispatch=2026-11-28T21:02:33Z	verdict=2026-11-28T21:51:47Z	in-flight	('2026-11-28T21:15:56Z', 'tests / fast (3.14, 1/4)')
+#3954	e8ceb243c2	ci-red	dispatch=2026-11-29T03:53:38Z	verdict=2026-11-29T04:48:52Z	in-flight	('2026-11-29T04:21:06Z', 'tests / closures')
+#3955	13a8ae4a44	introduced-red	dispatch=2026-11-28T22:56:56Z	verdict=2026-11-28T23:51:29Z	in-flight	('2026-11-28T23:11:04Z', 'tests / fast (3.14, 1/4)')
+#3956	362356a680	ci-red	dispatch=2026-11-29T02:08:08Z	verdict=2026-11-29T03:11:16Z	in-flight	('2026-11-29T02:15:08Z', 'tests / fast (3.14, 3/4)')
+#3956	7f41ba584d	ci-red	dispatch=2026-11-29T14:27:40Z	verdict=2026-11-29T15:01:21Z	in-flight	('2026-11-29T14:42:15Z', 'tests / fast (3.14, 1/4)')
+#3963	1fda195a36	ci-red	dispatch=2026-11-29T12:51:24Z	verdict=2026-11-29T13:52:08Z	in-flight	('2026-11-30T09:37:11Z', 'pr-contract / pr-contract')
+#3984	44b9da037a	red-head	dispatch=2026-11-30T22:10:55Z	verdict=2026-11-30T23:08:01Z	known-red	('2026-11-30T21:36:32Z', 'tests / mutation')
+#3988	7fea239749	tests-red	dispatch=2026-12-01T00:09:28Z	verdict=2026-12-01T00:45:03Z	known-red	('2026-11-30T23:41:10Z', 'tests / fast (3.14, 3/3)')
+#3990	d323840a54	ci-red	dispatch=2026-12-01T01:18:54Z	verdict=2026-12-01T02:09:49Z	no-failed-run	None
+#3994	0ca71954a8	test-red	dispatch=2026-12-01T01:53:49Z	verdict=2026-12-01T02:44:43Z	in-flight	('2026-12-01T01:56:28Z', 'tests / fast (3.14, 3/3)')
+#3995	4f7c5d8afd	ci-red	dispatch=2026-12-01T02:30:21Z	verdict=2026-12-01T03:07:31Z	in-flight	('2026-12-01T04:38:30Z', 'tests / closures')
+#3995	ab27c2fd85	ci-red	dispatch=2026-12-01T05:30:03Z	verdict=2026-12-01T06:13:28Z	in-flight	('2026-12-01T06:03:12Z', 'pr-contract / pr-contract')
+#4010	480e901951	ci-red	dispatch=2026-12-02T14:53:40Z	verdict=2026-12-02T15:15:39Z	in-flight	('2026-12-02T21:44:20Z', 'governance / policy-docs')
+#4014	887e574133	ci-red	dispatch=2026-12-03T09:00:53Z	verdict=2026-12-03T09:52:01Z	known-red	('2026-12-03T08:40:57Z', 'tests / mutation')
+#4014	cf9009f247	ci-red	dispatch=2026-12-04T01:04:04Z	verdict=2026-12-04T02:13:16Z	known-red	('2026-12-04T00:58:32Z', 'tests / mutation')
+#4037	5e12e61e45	ci-red	dispatch=2026-12-03T05:07:09Z	verdict=2026-12-03T06:26:52Z	known-red	('2026-12-03T04:32:13Z', 'tests / mutation')
+#4037	b8d6ae0b31	ci-red	dispatch=2026-12-03T12:47:19Z	verdict=2026-12-03T13:58:05Z	in-flight	('2026-12-03T12:53:16Z', 'tests / mutation')
+#4044	4aef3af30d	ci-red	dispatch=2026-12-04T02:51:29Z	verdict=2026-12-04T03:24:12Z	known-red	('2026-12-04T02:49:36Z', 'tests / mutation')
+#4062	381bed1abd	introduced-red	dispatch=2026-12-03T20:42:59Z	verdict=2026-12-03T21:14:30Z	in-flight	('2026-12-03T20:53:57Z', 'tests / fast (3.14, 2/4)')
+#4067	efbbad0e09	ci-red	dispatch=2026-12-10T01:07:06Z	verdict=2026-12-10T01:52:02Z	in-flight	('2026-12-10T01:22:21Z', 'tests / fast (3.14, 4/4)')
+#4139	15ec786c02	red-check	dispatch=2026-12-10T12:23:28Z	verdict=2026-12-10T16:53:43Z	in-flight	('2026-12-10T12:32:06Z', 'pr-contract / pr-contract')
+#4141	6060e22bd5	ci-red	dispatch=2026-12-10T12:36:55Z	verdict=2026-12-10T16:54:23Z	known-red	('2026-12-09T21:23:35Z', 'pr-contract / pr-contract')
+#4148	e5de5d12c3	inherited-red	dispatch=2026-12-09T23:36:11Z	verdict=2026-12-10T01:52:40Z	in-flight	('2026-12-09T23:59:32Z', 'governance / instrument-self-tests')
+#4154	db756d99bb	red-head	dispatch=2026-12-09T22:09:34Z	verdict=2026-12-09T23:54:01Z	in-flight	('2026-12-09T22:18:54Z', 'governance / instrument-self-tests')
+#4154	a2453ea7bd	red-head	dispatch=2026-12-10T03:37:56Z	verdict=2026-12-10T04:32:42Z	in-flight	('2026-12-10T05:45:27Z', 'governance / instrument-self-tests')
+#4154	df99f5715b	ci-red	dispatch=2026-12-13T15:23:05Z	verdict=2026-12-13T16:36:36Z	in-flight	('2026-12-13T16:07:00Z', 'tests / fast (3.14, 3/4)')
+#4159	716a96c053	test-red	dispatch=2026-12-10T23:28:19Z	verdict=2026-12-11T06:40:07Z	in-flight	('2026-12-11T00:39:04Z', 'tests / replay')
+#4164	730c8dffcf	introduced-red	dispatch=2026-12-09T23:04:24Z	verdict=2026-12-09T23:55:08Z	in-flight	('2026-12-09T23:27:11Z', 'tests / fast (3.14, 4/4)')
+#4164	730c8dffcf	ci-unread	dispatch=2026-12-10T04:36:28Z	verdict=2026-12-10T06:46:12Z	known-red	('2026-12-09T23:27:11Z', 'tests / fast (3.14, 4/4)')
+#4164	eb3ab821b7	ci-red	dispatch=2026-12-10T19:49:05Z	verdict=2026-12-10T21:02:30Z	no-failed-run	None
+#4202	524bdb66af	ci-red-inherited	dispatch=2026-12-09T22:49:29Z	verdict=2026-12-09T23:57:14Z	in-flight	('2026-12-09T23:21:16Z', 'governance / instrument-self-tests')
+#4202	f7ec56a116	ci-red-inherited	dispatch=2026-12-10T04:22:41Z	verdict=2026-12-10T06:47:53Z	known-red	('2026-12-10T02:32:49Z', 'governance / instrument-self-tests')
+#4203	cbc65ea7d5	ci-red	dispatch=2026-12-09T22:54:26Z	verdict=2026-12-09T23:58:11Z	in-flight	('2026-12-09T23:13:05Z', 'tests / fast (3.14, 4/4)')
+#4203	b0eb2ecaa6	ci-red	dispatch=2026-12-10T19:45:12Z	verdict=2026-12-10T21:04:54Z	no-failed-run	None
+#4203	b0eb2ecaa6	ci-red	dispatch=2026-12-10T21:05:46Z	verdict=2026-12-10T22:36:48Z	no-failed-run	None
+#4208	27876fec6b	tests-red	dispatch=2026-12-09T22:35:46Z	verdict=2026-12-09T23:59:06Z	in-flight	('2026-12-09T23:00:04Z', 'tests / fast (3.14, 2/4)')
+#4208	9747a35c79	ci-red	dispatch=2026-12-10T00:47:05Z	verdict=2026-12-10T01:54:22Z	no-failed-run	None
+#4211	421a03bccb	ci-red	dispatch=2026-12-10T00:25:50Z	verdict=2026-12-10T01:56:23Z	in-flight	('2026-12-10T00:53:59Z', 'governance / instrument-self-tests')
+#4211	e3de48dbb6	ci-red	dispatch=2026-12-10T18:31:30Z	verdict=2026-12-10T19:29:31Z	known-red	('2026-12-10T13:59:53Z', 'tests / closures')
+#4211	37293114e6	ci-red	dispatch=2026-12-10T21:28:23Z	verdict=2026-12-10T22:31:26Z	no-failed-run	None
+#4212	8b76c243e9	introduced-red	dispatch=2026-12-10T00:41:28Z	verdict=2026-12-10T01:57:43Z	in-flight	('2026-12-10T00:46:10Z', 'governance / wave-script')
+#4213	262a3d3e7b	ci-red	dispatch=2026-12-10T00:49:02Z	verdict=2026-12-10T01:59:32Z	in-flight	('2026-12-10T01:17:34Z', 'governance / instrument-self-tests')
+#4213	262a3d3e7b	ci-red	dispatch=2026-12-10T03:54:30Z	verdict=2026-12-10T06:49:44Z	known-red	('2026-12-10T01:17:34Z', 'governance / instrument-self-tests')
+#4215	bbd1ee3853	introduced-red	dispatch=2026-12-10T01:11:12Z	verdict=2026-12-10T02:03:06Z	in-flight	('2026-12-10T01:34:15Z', 'governance / instrument-self-tests')
+#4216	1e0fe77dbf	tests-red	dispatch=2026-12-10T01:17:11Z	verdict=2026-12-10T02:04:34Z	in-flight	('2026-12-10T01:34:10Z', 'tests / fast (3.14, 4/4)')
+#4217	565086d632	introduced-red	dispatch=2026-12-10T01:22:40Z	verdict=2026-12-10T02:51:51Z	in-flight	('2026-12-10T01:49:50Z', 'governance / instrument-self-tests')
+#4218	a7cb467184	ci-red-inherited	dispatch=2026-12-10T03:50:08Z	verdict=2026-12-10T06:19:41Z	in-flight	('2026-12-10T04:28:40Z', 'governance / instrument-self-tests')
+#4231	00a1fbe7fd	ci-red	dispatch=2026-12-10T20:54:11Z	verdict=2026-12-11T06:06:43Z	in-flight	('2026-12-11T00:16:08Z', 'tests / closures')
+#4231	7fc9bb2231	ci-red	dispatch=2026-12-11T06:29:13Z	verdict=2026-12-11T08:43:18Z	in-flight	('2026-12-11T06:49:08Z', 'tests / fast (3.14, 1/4)')
+#4231	3c93ce3c61	ci-red	dispatch=2026-12-12T11:42:56Z	verdict=2026-12-12T12:07:18Z	no-failed-run	None
+#4235	d1203b50c7	ci-red	dispatch=2026-12-11T08:48:08Z	verdict=2026-12-11T11:12:29Z	no-failed-run	None
+#4240	4d8fa991ad	tests-red	dispatch=2026-12-13T13:57:29Z	verdict=2026-12-13T14:31:16Z	in-flight	('2026-12-13T14:15:57Z', 'tests / fast (3.14, 1/4)')
+#4254	39e4508624	tests-red	dispatch=2026-12-13T04:41:37Z	verdict=2026-12-13T05:16:46Z	in-flight	('2026-12-13T04:42:25Z', 'tests / mutation')
+#4261	0e1a0f0e09	introduced-red	dispatch=2026-12-13T00:13:21Z	verdict=2026-12-13T02:23:23Z	known-red	('2026-12-12T22:38:50Z', 'governance / instrument-self-tests')
+#4261	63d4de3282	introduced-red	dispatch=2026-12-13T08:16:26Z	verdict=2026-12-13T08:50:16Z	in-flight	('2026-12-13T08:46:27Z', 'governance / instrument-self-tests')
+#4273	9ab696b613	tests-red	dispatch=2026-12-13T13:31:35Z	verdict=2026-12-13T14:19:22Z	in-flight	('2026-12-13T13:53:15Z', 'tests / fast (3.14, 1/4)')
+#4276	ddf65e5611	code-red	dispatch=2026-12-13T13:11:35Z	verdict=2026-12-13T13:26:10Z	in-flight	('2026-12-13T13:13:07Z', 'tests / mutation')
+#4276	ec0ef573f3	code-red	dispatch=2026-12-13T16:52:04Z	verdict=2026-12-13T17:33:42Z	known-red	('2026-12-13T16:50:22Z', 'tests / mutation')
+#4276	a1d773fa36	code-red	dispatch=2026-12-13T18:40:42Z	verdict=2026-12-13T19:25:54Z	known-red	('2026-12-13T18:39:11Z', 'tests / mutation')
+ITEMS 114
+TALLY in-flight 65
+TALLY known-red 35
+TALLY no-failed-run 14
diff --git a/dev/audit/rca/r11-friction-families/red_timing.py b/dev/audit/rca/r11-friction-families/red_timing.py
new file mode 100644
index 0000000000..e0bf2e51a3
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/red_timing.py
@@ -0,0 +1,75 @@
+"""red_timing.py <repo> <dispatched-ledger> <cache.json>... : for every red-family block (the verdict
+words below), the reviewer's dispatch time (bus ledger row whose nonce the verdict's bus-nonce line
+names) against the head's failing check runs (check-runs API). Classes: known-red (a failure had
+concluded before the dispatch), in-flight (the first failure concluded after the dispatch),
+no-failed-run (no failing check run at the head), unread (no nonce, no ledger row, or no read)."""
+import json
+import re
+import subprocess
+import sys
+from collections import Counter
+from concurrent.futures import ThreadPoolExecutor
+from pathlib import Path
+
+repo, ledger = sys.argv[1], sys.argv[2]
+# The nonce grammar has one owner, review_strength.py; this harness reads it unanchored (the first
+# bus-nonce anywhere in the body), which is the reading red-timing.txt was produced with.
+sys.path.insert(0, str(Path(repo) / "tools/audit/seat"))
+import review_strength  # noqa: E402
+NONCE = re.compile(review_strength.NONCE_RE.pattern.removeprefix("^"))
+RED = {"ci-red", "introduced-red", "tests-red", "test-red", "red-check", "red-head", "required-red",
+       "ci-red-inherited", "code-red", "inherited-red", "self-test-red", "ci-unread"}
+# Reds a dispatch is not meant to hold on: main's nightly grade, a raise awaiting the owner, the umbrella.
+SKIP = {"tests / nightly-status", "budget-raise-gate / budget-raise-gate", "gate"}
+VERD = re.compile(r"^Fix review:\s*blocked\s+([0-9a-f]{7,40})\s+([A-Za-z0-9_-]+)", re.I)
+disp = {}
+for line in open(ledger):
+    p = line.split()
+    if len(p) >= 5:
+        disp[p[3]] = p[4]
+reads = {}
+for f in sys.argv[3:]:
+    reads.update(json.load(open(f))["prReads"])
+items = []
+for pr, f in reads.items():
+    for c in f.get("comments", []):
+        body = (c.get("body") or "").strip()
+        m = VERD.match(body.split("\n")[0])
+        if not m or m.group(2).lower() not in RED:
+            continue
+        n = NONCE.search(body)
+        items.append((pr, m.group(1), m.group(2).lower(), c["created_at"], n.group(1) if n else None))
+
+
+def full(h):
+    r = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", h + "^{commit}"], capture_output=True, text=True)
+    return r.stdout.strip() or h
+
+
+def one(it):
+    pr, head, word, at, nonce = it
+    d = disp.get(nonce) if nonce else None
+    r = subprocess.run(["gh", "api", "--paginate", "--slurp",
+                        f"repos/tvofi/heatpump_optimizer/commits/{full(head)}/check-runs?per_page=100"],
+                       capture_output=True, text=True)
+    if r.returncode:
+        return it, d, "unread", None
+    runs = [x for page in json.loads(r.stdout) for x in page.get("check_runs", [])]
+    fails = sorted((x["completed_at"], x["name"]) for x in runs
+                   if x.get("conclusion") == "failure" and x.get("completed_at") and x["name"] not in SKIP)
+    if not d:
+        return it, d, "unread-dispatch", fails[0] if fails else None
+    if not fails:
+        return it, d, "no-failed-run", None
+    return it, d, ("known-red" if fails[0][0] < d else "in-flight"), fails[0]
+
+
+with ThreadPoolExecutor(8) as ex:
+    res = list(ex.map(one, items))
+tally = Counter()
+for (pr, head, word, at, nonce), d, cls, first in res:
+    tally[cls] += 1
+    print(f"#{pr}\t{head[:10]}\t{word}\tdispatch={d}\tverdict={at}\t{cls}\t{first}")
+print("ITEMS", len(items))
+for k, v in tally.most_common():
+    print("TALLY", k, v)
diff --git a/dev/audit/rca/r11-friction-families/rework-overlap.txt b/dev/audit/rca/r11-friction-families/rework-overlap.txt
new file mode 100644
index 0000000000..bca02903a5
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/rework-overlap.txt
@@ -0,0 +1,111 @@
+#3451	2026-11-12T05:03	overlap	merge
+#3451	2026-11-13T20:50	overlap	introduced-red
+#3451	2026-11-15T07:47	disjoint	ci-red
+#3608	2026-11-18T15:00	overlap	merge-resolution
+#3622	2026-11-16T02:16	overlap	merge
+#3627	2026-11-16T01:01	disjoint	introduced-red
+#3628	2026-11-17T01:55	overlap	merge
+#3638	2026-11-16T01:01	overlap	merge
+#3641	2026-11-16T12:57	overlap	merge
+#3647	2026-11-16T08:03	overlap	merge
+#3651	2026-11-16T06:48	overlap	merge
+#3688	2026-11-18T05:54	overlap	merge
+#3711	2026-11-19T07:45	overlap	merge
+#3711	2026-11-21T13:43	overlap	merge
+#3731	2026-11-19T07:31	overlap	merge
+#3735	2026-11-22T04:37	overlap	merge
+#3739	2026-11-19T14:00	overlap	merge
+#3805	2026-11-20T22:24	disjoint	merge
+#3805	2026-11-26T01:47	overlap	merge
+#3805	2026-11-26T09:10	overlap	merge
+#3820	2026-11-21T11:20	overlap	merge
+#3821	2026-11-22T05:40	overlap	merge
+#3825	2026-11-23T04:06	overlap	merge
+#3835	2026-11-26T10:43	overlap	merge
+#3835	2026-11-26T13:35	disjoint	merge
+#3838	2026-11-26T04:43	overlap	merge
+#3845	2026-11-27T05:39	overlap	merge
+#3845	2026-11-28T08:43	overlap	merge
+#3863	2026-11-26T04:44	overlap	merge
+#3863	2026-11-26T08:14	overlap	merge
+#3870	2026-11-26T04:45	overlap	merge
+#3870	2026-11-26T09:13	overlap	merge
+#3870	2026-11-27T06:04	overlap	merge
+#3870	2026-11-27T14:10	disjoint	merge
+#3871	2026-11-25T07:06	overlap	merge
+#3872	2026-11-26T04:45	overlap	merge-resolution
+#3872	2026-11-28T21:49	overlap	test-freeze
+#3872	2026-11-30T08:48	overlap	harness
+#3872	2026-12-01T04:25	overlap	introduced-red
+#3883	2026-11-27T08:03	overlap	merge
+#3883	2026-11-27T14:31	overlap	merge
+#3883	2026-11-28T08:44	overlap	merge
+#3897	2026-11-28T08:23	disjoint	merge
+#3897	2026-11-28T21:05	overlap	main-conflict
+#3897	2026-11-30T13:23	overlap	merge
+#3897	2026-11-30T22:14	overlap	merge
+#3930	2026-11-29T22:07	overlap	required-red
+#3930	2026-12-01T00:42	overlap	merge-conflict
+#3933	2026-11-28T19:13	overlap	tests-frozen
+#3933	2026-12-01T11:38	overlap	tests-red
+#3933	2026-12-02T01:35	overlap	merge
+#3934	2026-11-27T15:24	overlap	merge
+#3941	2026-11-29T01:26	disjoint	ci-red
+#3947	2026-11-29T15:02	overlap	ci-red
+#3972	2026-11-30T14:10	disjoint	merge
+#3973	2026-12-01T01:42	overlap	carry-missing
+#3978	2026-12-01T06:57	disjoint	merge
+#3978	2026-12-01T09:40	overlap	merge
+#3978	2026-12-01T12:08	overlap	merge
+#3984	2026-12-01T15:14	overlap	merge
+#3988	2026-12-01T08:51	overlap	merge
+#3992	2026-12-01T06:13	disjoint	merge
+#3994	2026-12-01T09:41	overlap	merge
+#3994	2026-12-01T18:44	overlap	merge
+#4024	2026-12-03T05:50	disjoint	merge
+#4024	2026-12-03T14:59	overlap	merge
+#4039	2026-12-03T15:01	overlap	merge
+#4041	2026-12-03T16:10	overlap	merge
+#4041	2026-12-04T03:45	overlap	merge
+#4052	2026-12-04T07:33	overlap	merge
+#4067	2026-12-04T19:23	overlap	merge
+#4067	2026-12-05T01:47	overlap	main-conflict
+#4067	2026-12-09T03:05	overlap	merge
+#4067	2026-12-09T16:41	overlap	merge
+#4067	2026-12-10T01:52	overlap	ci-red
+#4070	2026-12-04T19:06	overlap	merge
+#4104	2026-12-07T09:44	overlap	merge
+#4106	2026-12-07T03:09	overlap	mutation-vacuous
+#4106	2026-12-07T16:08	overlap	merge
+#4118	2026-12-07T16:31	overlap	merge
+#4120	2026-12-09T21:58	disjoint	merge
+#4125	2026-12-07T00:45	disjoint	merge
+#4136	2026-12-09T07:38	overlap	merge
+#4143	2026-12-07T17:07	overlap	merge
+#4143	2026-12-07T19:14	overlap	merge
+#4148	2026-12-10T01:52	overlap	inherited-red
+#4153	2026-12-10T02:50	overlap	merge
+#4153	2026-12-10T12:52	disjoint	merge
+#4154	2026-12-09T08:53	overlap	merge
+#4154	2026-12-09T21:59	overlap	head-moved
+#4154	2026-12-11T12:33	overlap	merge
+#4154	2026-12-13T06:27	disjoint	golden-stale
+#4154	2026-12-14T18:32	overlap	merge
+#4155	2026-12-11T08:34	overlap	class-open
+#4156	2026-12-07T17:55	overlap	merge
+#4159	2026-12-10T10:22	overlap	mutation-vacuous
+#4159	2026-12-11T06:40	overlap	test-red
+#4161	2026-12-09T07:39	overlap	merge
+#4164	2026-12-09T23:55	disjoint	introduced-red
+#4192	2026-12-10T01:53	disjoint	mutation-vacuous
+#4219	2026-12-11T08:50	overlap	merge
+#4222	2026-12-10T22:24	overlap	merge
+#4224	2026-12-11T06:19	overlap	merge
+#4240	2026-12-13T14:31	overlap	tests-red
+#4240	2026-12-14T06:36	overlap	merge
+#4271	2026-12-14T06:38	overlap	conflict
+#4273	2026-12-14T06:03	overlap	merge
+TAB disjoint blocked 6
+TAB disjoint merge 11
+TAB overlap blocked 23
+TAB overlap merge 67
diff --git a/dev/audit/rca/r11-friction-families/rework.txt b/dev/audit/rca/r11-friction-families/rework.txt
new file mode 100644
index 0000000000..1a7af58806
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/rework.txt
@@ -0,0 +1,161 @@
+#3451	2026-11-11T17:31	merge	5	bot+main+own+record
+#3451	2026-11-12T05:03	merge	4	main
+#3451	2026-11-13T02:05	merge	27	main+own
+#3451	2026-11-13T20:50	introduced-red	4	main
+#3451	2026-11-15T07:47	ci-red	2	main
+#3521	2026-11-15T00:40	self-test-red	4	main+record
+#3608	2026-11-18T15:00	merge-resolution	1	main
+#3622	2026-11-16T02:16	merge	2	main
+#3627	2026-11-16T01:01	introduced-red	1	main
+#3628	2026-11-17T01:55	merge	2	main
+#3638	2026-11-16T01:01	merge	2	main
+#3641	2026-11-16T12:57	merge	2	main
+#3647	2026-11-16T08:03	merge	3	main
+#3651	2026-11-16T06:48	merge	1	main
+#3688	2026-11-18T05:54	merge	3	main
+#3711	2026-11-19T07:45	merge	1	main
+#3711	2026-11-21T13:43	merge	1	main
+#3731	2026-11-19T07:31	merge	1	main
+#3735	2026-11-22T04:37	merge	11	main
+#3738	2026-11-22T05:29	merge	8	main+own
+#3738	2026-11-25T05:47	merge	9	bot+main
+#3739	2026-11-19T14:00	merge	2	main
+#3805	2026-11-20T22:24	merge	1	main
+#3805	2026-11-26T01:47	merge	13	main
+#3805	2026-11-26T09:10	merge	1	main
+#3805	2026-11-28T10:55	test-gap	11	bot+main
+#3808	2026-11-19T16:16	merge	1	bot
+#3820	2026-11-21T11:20	merge	1	main
+#3821	2026-11-22T05:40	merge	2	main
+#3825	2026-11-23T04:06	merge	2	main
+#3832	2026-11-22T05:30	merge	1	bot
+#3835	2026-11-26T10:43	merge	5	main
+#3835	2026-11-26T13:35	merge	1	main
+#3838	2026-11-26T04:43	merge	4	main
+#3844	2026-11-22T14:34	head-moved	12	bot+main
+#3844	2026-11-22T21:22	merge	5	bot+main
+#3845	2026-11-23T01:07	main-conflict	2	bot+main
+#3845	2026-11-27T05:39	merge	4	main
+#3845	2026-11-28T08:43	merge	5	main
+#3845	2026-11-30T04:22	ci-red	12	bot+main
+#3863	2026-11-26T04:44	merge	4	main
+#3863	2026-11-26T08:14	merge	1	main
+#3864	2026-11-25T11:08	merge	2	bot+main
+#3869	2026-11-25T23:56	metric-gamed	3	bot+main
+#3870	2026-11-26T04:45	merge	5	main
+#3870	2026-11-26T09:13	merge	1	main
+#3870	2026-11-27T06:04	merge	4	main
+#3870	2026-11-27T14:10	merge	2	main
+#3870	2026-11-29T16:28	merge	11	bot+main+own
+#3871	2026-11-25T07:06	merge	2	main
+#3872	2026-11-26T04:45	merge-resolution	2	main
+#3872	2026-11-28T21:49	test-freeze	6	main
+#3872	2026-11-30T08:48	harness	4	main
+#3872	2026-12-01T04:25	introduced-red	2	main
+#3875	2026-11-25T05:16	merge	2	bot+main
+#3882	2026-11-29T03:58	merge	5	bot+main
+#3883	2026-11-27T08:03	merge	6	main
+#3883	2026-11-27T14:31	merge	1	main
+#3883	2026-11-28T08:44	merge	3	main
+#3897	2026-11-28T08:23	merge	1	main
+#3897	2026-11-28T21:05	main-conflict	4	main
+#3897	2026-11-29T06:06	tests-red	4	main+own
+#3897	2026-11-30T13:23	merge	5	main
+#3897	2026-11-30T15:30	merge	2	bot+main
+#3897	2026-11-30T22:14	merge	2	main
+#3907	2026-12-02T14:56	tests-red	2	main+own
+#3914	2026-11-28T07:53	merge	6	bot+main
+#3930	2026-11-29T22:07	required-red	2	main
+#3930	2026-11-30T15:31	merge	6	bot+main
+#3930	2026-12-01T00:42	merge-conflict	3	main
+#3933	2026-11-28T19:13	tests-frozen	6	main
+#3933	2026-12-01T11:38	tests-red	1	main
+#3933	2026-12-02T01:35	merge	1	main
+#3934	2026-11-27T15:24	merge	2	main
+#3941	2026-11-29T01:26	ci-red	1	main
+#3947	2026-11-29T15:02	ci-red	1	main
+#3972	2026-11-30T14:10	merge	1	main
+#3973	2026-11-30T15:33	merge	4	bot+main
+#3973	2026-12-01T01:42	carry-missing	3	main
+#3978	2026-12-01T06:57	merge	2	main
+#3978	2026-12-01T09:40	merge	2	main
+#3978	2026-12-01T12:08	merge	1	main
+#3984	2026-12-01T15:14	merge	1	main
+#3988	2026-12-01T08:51	merge	1	main
+#3992	2026-12-01T06:13	merge	1	main
+#3994	2026-12-01T09:41	merge	1	main
+#3994	2026-12-01T18:44	merge	1	main
+#4014	2026-12-05T09:59	merge	6	bot+main
+#4024	2026-12-03T05:50	merge	1	main
+#4024	2026-12-03T14:59	merge	2	main
+#4037	2026-12-04T07:00	merge	0	not-descendant
+#4039	2026-12-03T15:01	merge	2	main
+#4041	2026-12-03T16:10	merge	2	main
+#4041	2026-12-04T03:45	merge	2	main
+#4044	2026-12-04T03:24	ci-red	2	bot+main
+#4052	2026-12-04T07:33	merge	2	main
+#4055	2026-12-04T00:16	merge	4	bot+main
+#4067	2026-12-04T19:23	merge	3	main
+#4067	2026-12-05T01:47	main-conflict	3	main
+#4067	2026-12-09T03:05	merge	8	main
+#4067	2026-12-09T16:41	merge	3	main
+#4067	2026-12-10T01:52	ci-red	2	main
+#4070	2026-12-04T19:06	merge	3	main
+#4104	2026-12-05T22:56	mutation-vacuous	3	bot+main
+#4104	2026-12-07T09:44	merge	6	main
+#4106	2026-12-07T03:09	mutation-vacuous	3	main
+#4106	2026-12-07T16:08	merge	2	main
+#4118	2026-12-07T16:31	merge	3	main
+#4120	2026-12-09T12:57	merge	9	bot+main
+#4120	2026-12-09T21:58	merge	1	main
+#4125	2026-12-07T00:45	merge	1	main
+#4136	2026-12-09T07:38	merge	3	main
+#4136	2026-12-09T14:53	merge	2	main+own
+#4143	2026-12-07T17:07	merge	3	main
+#4143	2026-12-07T19:14	merge	1	main
+#4146	2026-12-09T15:02	merge	6	main+own
+#4148	2026-12-10T01:52	inherited-red	4	main
+#4148	2026-12-11T12:30	merge	6	bot+main
+#4153	2026-12-10T02:50	merge	2	main
+#4153	2026-12-10T12:52	merge	1	main
+#4154	2026-12-09T08:53	merge	3	main
+#4154	2026-12-09T21:59	head-moved	2	main
+#4154	2026-12-11T12:33	merge	3	main
+#4154	2026-12-13T02:05	class-open	8	bot+main
+#4154	2026-12-13T06:27	golden-stale	1	main
+#4154	2026-12-13T16:36	ci-red	4	main+own
+#4154	2026-12-14T18:32	merge	5	main
+#4155	2026-12-11T08:34	class-open	4	main
+#4156	2026-12-07T17:55	merge	1	main
+#4159	2026-12-10T10:22	mutation-vacuous	4	main
+#4159	2026-12-11T06:40	test-red	5	main
+#4161	2026-12-09T07:39	merge	5	main
+#4164	2026-12-09T23:55	introduced-red	1	main
+#4173	2026-12-12T14:50	merge	12	bot+main
+#4175	2026-12-11T11:08	seat-stopped	8	bot+main
+#4179	2026-12-13T01:45	merge	20	bot+main
+#4179	2026-12-13T02:09	merge	0	not-descendant
+#4180	2026-12-09T07:41	merge	0	not-descendant
+#4192	2026-12-10T01:53	mutation-vacuous	1	main
+#4219	2026-12-11T08:50	merge	4	main
+#4222	2026-12-10T22:24	merge	2	main
+#4222	2026-12-11T08:39	conflict	3	bot+main
+#4224	2026-12-11T06:19	merge	2	main
+#4240	2026-12-13T14:31	tests-red	2	main
+#4240	2026-12-14T06:36	merge	5	main
+#4271	2026-12-14T06:38	conflict	3	main
+#4273	2026-12-14T06:03	merge	4	main
+PAIRS 147
+TALLY	main	107
+TALLY	bot+main	25
+TALLY	main+own	7
+TALLY	not-descendant	3
+TALLY	bot	2
+TALLY	bot+main+own+record	1
+TALLY	main+record	1
+TALLY	bot+main+own	1
+ANY	main	142
+ANY	bot	29
+ANY	own	9
+ANY	not-descendant	3
+ANY	record	2
diff --git a/dev/audit/rca/r11-friction-families/rework_delta.py b/dev/audit/rca/r11-friction-families/rework_delta.py
new file mode 100644
index 0000000000..914331010d
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/rework_delta.py
@@ -0,0 +1,67 @@
+"""rework_delta.py <repo> <per-pr.tsv>...: for every verdict that follows a `merge` verdict at another
+head (the --stats rework arm), classify the first-parent commits between the two heads:
+main (a merge whose second parent is on origin/main), handoff (a merge of any other commit, which is
+how a relay lands a fixer's handoff on the PR branch), bot (`ci: ...` autofix subjects or a bot
+author), record (`record:` subjects), own (any other commit). Prints one line per pair and a tally by
+kind-set; `unread` when either head is not in the local object store."""
+import subprocess
+import sys
+from collections import Counter
+
+repo = sys.argv[1]
+
+
+def git(*a):
+    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
+
+
+def full(p):
+    r = git("rev-parse", "--verify", "--quiet", p + "^{commit}")
+    return r.stdout.strip() if r.returncode == 0 else None
+
+
+tally = Counter()
+single = Counter()
+pairs = 0
+for f in sys.argv[2:]:
+    for line in open(f):
+        parts = (line.rstrip("\n").split("\t") + [""] * 5)[:5]  # a stripped trailing empty column
+        if len(parts) < 5 or not parts[3]:
+            continue
+        pr = parts[0]
+        seq = [v.split("|") for v in parts[3].split(" ; ")]
+        for i in range(1, len(seq)):
+            if seq[i - 1][1] != "merge" or seq[i - 1][2] == seq[i][2]:
+                continue
+            pairs += 1
+            a, b = full(seq[i - 1][2]), full(seq[i][2])
+            if not a or not b:
+                tally["unread"] += 1
+                print(f"#{pr}\t{seq[i][0][:16]}\tunread")
+                continue
+            log = git("log", "--first-parent", "--format=%an%x09%s%x09%P", f"{a}..{b}").stdout.strip().splitlines()
+            kinds = set()
+            for row in log:
+                an, s, parents = row.split("\t")
+                ps = parents.split()
+                if len(ps) > 1:
+                    on_main = git("merge-base", "--is-ancestor", ps[1], "origin/main").returncode
+                    kinds.add("handoff" if on_main else "main")
+                elif s.startswith("ci: ") or "bot" in an.lower() or an in ("github-actions", "hpo-ci"):
+                    kinds.add("bot")
+                elif s.startswith("record:"):
+                    kinds.add("record")
+                else:
+                    kinds.add("own")
+            if not log:
+                kinds.add("not-descendant")
+            k = "+".join(sorted(kinds))
+            tally[k] += 1
+            for kind in kinds:
+                single[kind] += 1
+            print(f"#{pr}\t{seq[i][0][:16]}\t{seq[i][1]}\t{len(log)}\t{k}")
+print(f"PAIRS {pairs}")
+for k, n in tally.most_common():
+    print(f"TALLY\t{k}\t{n}")
+for k, n in single.most_common():
+    print(f"ANY\t{k}\t{n}")
diff --git a/dev/audit/rca/r11-friction-families/rework_overlap.py b/dev/audit/rca/r11-friction-families/rework_overlap.py
new file mode 100644
index 0000000000..4648e933b4
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/rework_overlap.py
@@ -0,0 +1,46 @@
+"""rework_overlap.py <repo> <rework.txt> <per-pr.tsv>...: for each rework pair whose move is `main`
+only, the files the branch side and main's side of each main merge in the delta touched since their
+merge base, and whether the two sets intersect (orchestrator.md section 11's file-disjointness
+question). Cross-tabbed against the re-verification's verdict word."""
+import subprocess
+import sys
+from collections import Counter
+
+repo, rework = sys.argv[1], sys.argv[2]
+
+
+def git(*a):
+    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout
+
+
+want = set()
+for line in open(rework):
+    p = line.rstrip("\n").split("\t")
+    if len(p) == 5 and p[4] == "main":
+        want.add((p[0].lstrip("#"), p[1]))
+tab = Counter()
+for f in sys.argv[3:]:
+    for line in open(f):
+        p = (line.rstrip("\n").split("\t") + [""] * 5)[:5]  # a stripped trailing empty column
+        if len(p) < 5 or not p[3]:
+            continue
+        seq = [v.split("|") for v in p[3].split(" ; ")]
+        for i in range(1, len(seq)):
+            if (p[0], seq[i][0][:16]) not in want or seq[i - 1][1] != "merge":
+                continue
+            a, b = seq[i - 1][2], seq[i][2]
+            overlap = False
+            for row in git("log", "--first-parent", "--format=%P", f"{a}..{b}").split("\n"):
+                ps = row.split()
+                if len(ps) < 2:
+                    continue
+                mb = git("merge-base", ps[0], ps[1]).strip()
+                mine = set(git("diff", "--name-only", mb, ps[0]).split())
+                theirs = set(git("diff", "--name-only", mb, ps[1]).split())
+                if mine & theirs:
+                    overlap = True
+            word = "merge" if seq[i][1] == "merge" else "blocked"
+            tab[("overlap" if overlap else "disjoint", word)] += 1
+            print(f"#{p[0]}\t{seq[i][0][:16]}\t{'overlap' if overlap else 'disjoint'}\t{seq[i][1]}")
+for k, n in sorted(tab.items()):
+    print("TAB", k[0], k[1], n)
diff --git a/dev/audit/rca/r11-friction-families/stats-A.txt b/dev/audit/rca/r11-friction-families/stats-A.txt
new file mode 100644
index 0000000000..83d40dfbc3
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/stats-A.txt
@@ -0,0 +1,522 @@
+GAP: 0 merge(s) recovered from the commit's own "Merge pull request #N" subject after /commits/<sha>/pulls answered []
+WINDOW_CACHE: commit-to-PR map served by; per-PR reads served by ../ev/cache-r11.json
+STATS: 565 merged pull request(s) in v10.0.0..origin/main; verdict grammar ["blocked","merge"] over block classes ["mutation-vacuous","harness","null-control","claims","version","head-moved","carry-missing","root-cause-unanswered","preflight-mismatch","class-open","conflict","other","product-tradeoff-regression","metric-gamed","architecture-unsound","root-cause-detectable","root-cause-unrecorded","absorb-verify","ci-red","ci-wait","ci-pending","ci-cancelled","red-unanswered","body","contract","carry","ungated"] read from .claude/workflows/web-fix-wave.js
+STATS COVERAGE: 495 of 565 merged pull request(s) in the window carried a parsable verdict; 70 carried none (#4284 #4283 #4280 #4279 #4270 #4269 #4266 #4268 #4264 #4247 +60 more); the histogram's verdict denominator is 495, not the window's merge count
+STATS COVERAGE BY CLASS: merged pull request(s) carrying no parsable verdict, of each class's window, by the title's type -- record 35 of 42 (#4284 #4280 #4270 #4266 #4228 #4225 #4207 #4204 #4171 #4160 +25 more); ci 20 of 48 (#4283 #4279 #4269 #4227 #4186 #4185 #4184 #4165 #4105 #4094 +10 more); (untyped) 9 of 398 (#4264 #4247 #4250 #4253 #4260 #4257 #4248 #4006 #3618); build 3 of 10 (#3962 #3851 #3610); audit 1 of 5 (#4182); hotfix 1 of 8 (#4268); roster 1 of 5 (#3836); advisor 0 of 1; card 0 of 1; carry 0 of 1; closeout 0 of 1; closure 0 of 1; deps 0 of 2; docs 0 of 2; fix 0 of 6; hardening 0 of 1; merge 0 of 1; nightly 0 of 2; optimizer 0 of 1; plan 0 of 1; policy 0 of 3; rca 0 of 6; records 0 of 3; services 0 of 1; solver 0 of 1; store 0 of 2; sysid 0 of 1; test 0 of 4; tests 0 of 6; triage 0 of 1
+STATS ENDPOINTS: parsable verdict(s) by the endpoint they arrived on -- /issues/<n>/comments (issue comment): 1027; /pulls/<n>/reviews (review): 0. Both endpoints are read, so a verdict posted as a review is counted rather than read as a merge that carried none.
+STATS ROUNDS: over the 495 merged pull request(s) carrying a parsable verdict, first-verdict yield 293/495 = 0.592 (the first verdict was `merge`), one-round yield 240/495 = 0.485 (merged on that one verdict, no later parsable one). Of the 532 parsable verdict(s) after a pull request's first, by the verdict before each: 147 re-verified a head that moved after a `merge` (87 PR(s), the "head-moved (rework)" row), 372 repaired after a `blocked`, 13 repeated the previous verdict's head. A `Fix review:` line outside the grammar is in none of these; each is reported below.
+
+verdict class (PRs / entries):
+   484 / 642   merge   <- at or over threshold
+    58 / 79    mutation-vacuous   <- at or over threshold
+    56 / 70    class-open   <- at or over threshold
+    41 / 56    ci-red   <- at or over threshold
+    17 / 21    introduced-red   <- at or over threshold
+    13 / 14    tests-red   <- at or over threshold
+    10 / 10    merge-conflict   <- at or over threshold
+     8 / 10    harness   <- at or over threshold
+     8 / 8     code-defect   <- at or over threshold
+     7 / 7     head-moved   <- at or over threshold
+     7 / 7     metric-gamed   <- at or over threshold
+     7 / 7     mutation-survivor   <- at or over threshold
+     6 / 6     test-red   <- at or over threshold
+     4 / 5     absorb-verify   <- at or over threshold
+     4 / 4     conflict   <- at or over threshold
+     4 / 4     main-conflict   <- at or over threshold
+     4 / 4     architecture-unsound   <- at or over threshold
+     4 / 4     test-gap   <- at or over threshold
+     3 / 3     carry-missing   <- at or over threshold
+     2 / 3     red-head
+     2 / 3     ci-red-inherited
+     2 / 3     red-check
+     2 / 3     tests-gap
+     2 / 3     merge-resolution
+     2 / 2     seat-stopped
+     2 / 2     mutation-survivors
+     2 / 2     tests-frozen
+     2 / 2     regression
+     2 / 2     required-red
+     1 / 3     code-red
+     1 / 2     mutant-survives
+     1 / 2     tests-unpinned
+     1 / 1     golden-stale
+     1 / 1     defect
+     1 / 1     unguarded-failure
+     1 / 1     frozen-growth
+     1 / 1     inherited-red
+     1 / 1     ci-unread
+     1 / 1     budget-stale
+     1 / 1     functionality-lost
+     1 / 1     comment-displaced
+     1 / 1     tests-lost
+     1 / 1     test-kernel-dependent
+     1 / 1     policy-text-broken
+     1 / 1     platform-defect
+     1 / 1     tests
+     1 / 1     red-unanswered
+     1 / 1     features-freeze
+     1 / 1     features-crash
+     1 / 1     unload-row-written
+     1 / 1     test-freeze
+     1 / 1     prior-finding-open
+     1 / 1     closures-phantom
+     1 / 1     lifecycle-leak
+     1 / 1     harness-broken
+     1 / 1     fix-refuted
+     1 / 1     instrument-self-tests
+     1 / 1     release-unaccepted
+     1 / 1     actuator-release
+     1 / 1     land-stale
+     1 / 1     record-contradiction
+     1 / 1     code-unwired
+     1 / 1     caused-by-unwritable
+     1 / 1     caused-by-overbroad
+     1 / 1     root-cause-unrecorded
+     1 / 1     self-test-red
+     3 / 4     mutation (family) (of 67; mutation-vacuous, mutation-survivor file their own)   <- at or over threshold
+     1 / 1     root-cause (family)
+    37 / 46    other (untaught) (family) (of 98; tests-red, introduced-red, main-conflict, code-defect, test-red, merge-conflict, mutation-survivor, test-gap file their own)   <- at or over threshold
+CENSUS	verdict class	484	642	merge
+CENSUS	verdict class	58	79	mutation-vacuous
+CENSUS	verdict class	56	70	class-open
+CENSUS	verdict class	41	56	ci-red
+CENSUS	verdict class	17	21	introduced-red
+CENSUS	verdict class	13	14	tests-red
+CENSUS	verdict class	10	10	merge-conflict
+CENSUS	verdict class	8	10	harness
+CENSUS	verdict class	8	8	code-defect
+CENSUS	verdict class	7	7	head-moved
+CENSUS	verdict class	7	7	metric-gamed
+CENSUS	verdict class	7	7	mutation-survivor
+CENSUS	verdict class	6	6	test-red
+CENSUS	verdict class	4	5	absorb-verify
+CENSUS	verdict class	4	4	conflict
+CENSUS	verdict class	4	4	main-conflict
+CENSUS	verdict class	4	4	architecture-unsound
+CENSUS	verdict class	4	4	test-gap
+CENSUS	verdict class	3	3	carry-missing
+CENSUS	verdict class	2	3	red-head
+CENSUS	verdict class	2	3	ci-red-inherited
+CENSUS	verdict class	2	3	red-check
+CENSUS	verdict class	2	3	tests-gap
+CENSUS	verdict class	2	3	merge-resolution
+CENSUS	verdict class	2	2	seat-stopped
+CENSUS	verdict class	2	2	mutation-survivors
+CENSUS	verdict class	2	2	tests-frozen
+CENSUS	verdict class	2	2	regression
+CENSUS	verdict class	2	2	required-red
+CENSUS	verdict class	1	3	code-red
+CENSUS	verdict class	1	2	mutant-survives
+CENSUS	verdict class	1	2	tests-unpinned
+CENSUS	verdict class	1	1	golden-stale
+CENSUS	verdict class	1	1	defect
+CENSUS	verdict class	1	1	unguarded-failure
+CENSUS	verdict class	1	1	frozen-growth
+CENSUS	verdict class	1	1	inherited-red
+CENSUS	verdict class	1	1	ci-unread
+CENSUS	verdict class	1	1	budget-stale
+CENSUS	verdict class	1	1	functionality-lost
+CENSUS	verdict class	1	1	comment-displaced
+CENSUS	verdict class	1	1	tests-lost
+CENSUS	verdict class	1	1	test-kernel-dependent
+CENSUS	verdict class	1	1	policy-text-broken
+CENSUS	verdict class	1	1	platform-defect
+CENSUS	verdict class	1	1	tests
+CENSUS	verdict class	1	1	red-unanswered
+CENSUS	verdict class	1	1	features-freeze
+CENSUS	verdict class	1	1	features-crash
+CENSUS	verdict class	1	1	unload-row-written
+CENSUS	verdict class	1	1	test-freeze
+CENSUS	verdict class	1	1	prior-finding-open
+CENSUS	verdict class	1	1	closures-phantom
+CENSUS	verdict class	1	1	lifecycle-leak
+CENSUS	verdict class	1	1	harness-broken
+CENSUS	verdict class	1	1	fix-refuted
+CENSUS	verdict class	1	1	instrument-self-tests
+CENSUS	verdict class	1	1	release-unaccepted
+CENSUS	verdict class	1	1	actuator-release
+CENSUS	verdict class	1	1	land-stale
+CENSUS	verdict class	1	1	record-contradiction
+CENSUS	verdict class	1	1	code-unwired
+CENSUS	verdict class	1	1	caused-by-unwritable
+CENSUS	verdict class	1	1	caused-by-overbroad
+CENSUS	verdict class	1	1	root-cause-unrecorded
+CENSUS	verdict class	1	1	self-test-red
+CENSUS	verdict family	3	4	mutation (family)
+CENSUS	verdict family	1	1	root-cause (family)
+CENSUS	verdict family	37	46	other (untaught) (family)
+
+rework (PRs / entries):
+    87 / 147   head-moved (rework)   <- at or over threshold
+CENSUS	rework	87	147	head-moved (rework)
+
+friction rule id (PRs / entries):
+    37 / 65    tools/audit/briefs/fixer.md   <- at or over threshold
+     9 / 9     .claude/rules/finding-propagation.md   <- at or over threshold
+     8 / 8     .claude/rules/gate-scoping.md   <- at or over threshold
+     8 / 8     prepr-closures   <- at or over threshold
+     7 / 11    brief   <- at or over threshold
+     7 / 7     seat-identity   <- at or over threshold
+     6 / 7     .claude/rules/ci-autofix.md   <- at or over threshold
+     5 / 5     carry-audit   <- at or over threshold
+     4 / 7     fixer   <- at or over threshold
+     4 / 4     fixer-step-2   <- at or over threshold
+     4 / 4     dev/governance/roles/designer.md   <- at or over threshold
+     3 / 3     .claude/rules/ratchet-budgets.md   <- at or over threshold
+     3 / 3     fixer-identity   <- at or over threshold
+     3 / 3     frugal-routing   <- at or over threshold
+     3 / 3     features-freeze   <- at or over threshold
+     2 / 4     PROMPT.md
+     2 / 2     step-ref
+     2 / 2     brief-closure-check
+     2 / 2     brief-source
+     2 / 2     fixer-step-3
+     2 / 2     tools/audit/briefs/fix-review.md
+     2 / 2     prepr.sh
+     2 / 2     pin-killed
+     2 / 2     features_freeze.py
+     2 / 2     wip-ref
+     2 / 2     .claude/rules/defect-root-cause.md
+     2 / 2     frugal-inline-guard
+     2 / 2     carry_audit.py
+     2 / 2     .claude/rules/brief-citations.md
+     2 / 2     features-null-red
+     2 / 2     mutant-run-anchor
+     2 / 2     probe-drift
+     2 / 2     frugal-guard
+     2 / 2     features_block.py
+     2 / 2     ci_predict.py
+     2 / 2     tools/audit/briefs/orchestrator.md
+     2 / 2     orchestrator
+     1 / 4     closure-check-usage
+     1 / 4     handoff-wip-stale
+     1 / 3     r11-nightly-slow-lane-4183-coldrank-p2
+     1 / 3     r11-nightly-slow-lane-4183-rewrap2
+     1 / 2     fixer-brief-pin-killed
+     1 / 2     r11-nightly-slow-lane-4183-coldrank-mergemain
+     1 / 2     r11-nightly-slow-lane-4183-coldrank-mergemain2
+     1 / 2     dev/governance/roles/evaluator.md
+     1 / 2     local-instrument
+     1 / 2     seat-brief
+     1 / 1     merge-conflict
+     1 / 1     derive-closures
+     1 / 1     freeze-closure-check
+     1 / 1     freeze-pin-killed
+     1 / 1     mergemain5-pin-killed
+     1 / 1     mergemain4-closure-check
+     1 / 1     mergemain4-identity
+     1 / 1     fixer-brief-identity
+     1 / 1     fixer-brief-closure-check
+     1 / 1     mergemain-identity
+     1 / 1     mergemain-pin-killed
+     1 / 1     mergemain-closure-check
+     1 / 1     fixer-step2-features-block
+     1 / 1     fixer-step3-harness-clock
+     1 / 1     repair-4276-scope
+     1 / 1     mergemain-4276-pin-killed
+     1 / 1     repair2-pin-killed
+     1 / 1     repair2-prepr-closures
+     1 / 1     r11-d0-combi-dhw-breach-price
+     1 / 1     features-block
+     1 / 1     tests/run.sh
+     1 / 1     tests/closure.py
+     1 / 1     tests/config_flow_steps.py
+     1 / 1     seam-number-only-merge-subject
+     1 / 1     replay-local-box
+     1 / 1     fixer-design-test-home
+     1 / 1     dispatch/fixer-r11-outside-hybrid-source-p3a-4249-repair3/PROMPT.md
+     1 / 1     PREPR_SKIP_CLOSURES
+     1 / 1     review-rig
+     1 / 1     background-limit
+     1 / 1     brief-null-control
+     1 / 1     tools/audit/seat/remerge_main.sh
+     1 / 1     ciproxy-concurrency
+     1 / 1     prepr-scoped
+     1 / 1     guard_pins
+     1 / 1     module-drain-scripts
+     1 / 1     tools/audit/briefs/root-cause.md
+     1 / 1     run.sh
+     1 / 1     closure-classification
+     1 / 1     harness-output-side-effect
+     1 / 1     features-block-scope
+     1 / 1     merge-semantic
+     1 / 1     brief-carry-marker
+     1 / 1     mutant-copy-unmeasured
+     1 / 1     mutant-probe-cmd
+     1 / 1     dispatch-resume
+     1 / 1     fixer-d09
+     1 / 1     dispatch
+     1 / 1     seat-identity-pin
+     1 / 1     fixer-continuation
+     1 / 1     cloud-graphql
+     1 / 1     ruling-premise
+     1 / 1     brief-seven-start-cost
+     1 / 1     replay-cost-box
+     1 / 1     mutant-run-json-inert
+     1 / 1     ruling-reading
+     1 / 1     mutation-table-const-literal
+     1 / 1     mutant-probe-inert-edit
+     1 / 1     harness-gh-flag
+     1 / 1     prepr-fill-red
+     1 / 1     seat-output
+     1 / 1     tools/audit/seat/failure_logs.sh
+     1 / 1     prepr-full-oom
+     1 / 1     re-fire
+     1 / 1     mutant_run-copy-tree
+     1 / 1     review_packet.py
+     1 / 1     fixer-step-5
+     1 / 1     handoff-wip
+     1 / 1     design-note
+     1 / 1     brief-after-edge
+     1 / 1     mutant_run
+     1 / 1     nightly-artifacts
+     1 / 1     carry_audit.GROUP_TOK
+     1 / 1     base_fresh
+     1 / 1     dispatch.step-ref
+     1 / 1     features_block-emit-prelude
+     1 / 1     two-seats-one-topic
+     1 / 1     stale-index-lock
+     1 / 1     carry-group-case
+     1 / 1     roster_queue.readback
+     1 / 1     dispatch-stale-roster
+     1 / 1     probe-repo-root
+     1 / 1     wip-ref-ff
+     1 / 1     tool-gap
+     1 / 1     stale-anchor
+     1 / 1     check_scopes-round-window
+     1 / 1     seat-brief-handoff-push
+     1 / 1     seat-brief-prepr-path
+     1 / 1     INSTRUMENTS.md
+     1 / 1     mutation_table.py
+     1 / 1     harness-port
+     1 / 1     body-push-figure-base
+     1 / 1     design-note-section-2
+     1 / 1     roster-vs-design
+     1 / 1     fixer-brief-inline
+     1 / 1     harness-export-cache
+     1 / 1     cloud-seat-routing
+     1 / 1     frugal-routing-guard
+     1 / 1     carry-audit-group-token
+     1 / 1     dev/governance/roles/design-review.md
+     1 / 1     brief-roster-ref
+     1 / 1     part-cut
+     1 / 1     gh-refused
+     1 / 1     policy-docs-timeout
+     1 / 1     ha_floor.py
+     1 / 1     D6-claims-harness
+     1 / 1     r10-process-slim-1
+     1 / 1     r10-process-slim-2
+     1 / 1     r10-process-slim-3
+     1 / 1     r10-process-slim-4
+     1 / 1     r10-process-slim-5
+     1 / 1     figure_block.py
+     1 / 1     prepr-ci-predict
+     1 / 1     fixer-step-6
+     1 / 1     prepr-6d
+CENSUS	friction rule id	37	65	tools/audit/briefs/fixer.md
+CENSUS	friction rule id	9	9	.claude/rules/finding-propagation.md
+CENSUS	friction rule id	8	8	.claude/rules/gate-scoping.md
+CENSUS	friction rule id	8	8	prepr-closures
+CENSUS	friction rule id	7	11	brief
+CENSUS	friction rule id	7	7	seat-identity
+CENSUS	friction rule id	6	7	.claude/rules/ci-autofix.md
+CENSUS	friction rule id	5	5	carry-audit
+CENSUS	friction rule id	4	7	fixer
+CENSUS	friction rule id	4	4	fixer-step-2
+CENSUS	friction rule id	4	4	dev/governance/roles/designer.md
+CENSUS	friction rule id	3	3	.claude/rules/ratchet-budgets.md
+CENSUS	friction rule id	3	3	fixer-identity
+CENSUS	friction rule id	3	3	frugal-routing
+CENSUS	friction rule id	3	3	features-freeze
+CENSUS	friction rule id	2	4	PROMPT.md
+CENSUS	friction rule id	2	2	step-ref
+CENSUS	friction rule id	2	2	brief-closure-check
+CENSUS	friction rule id	2	2	brief-source
+CENSUS	friction rule id	2	2	fixer-step-3
+CENSUS	friction rule id	2	2	tools/audit/briefs/fix-review.md
+CENSUS	friction rule id	2	2	prepr.sh
+CENSUS	friction rule id	2	2	pin-killed
+CENSUS	friction rule id	2	2	features_freeze.py
+CENSUS	friction rule id	2	2	wip-ref
+CENSUS	friction rule id	2	2	.claude/rules/defect-root-cause.md
+CENSUS	friction rule id	2	2	frugal-inline-guard
+CENSUS	friction rule id	2	2	carry_audit.py
+CENSUS	friction rule id	2	2	.claude/rules/brief-citations.md
+CENSUS	friction rule id	2	2	features-null-red
+CENSUS	friction rule id	2	2	mutant-run-anchor
+CENSUS	friction rule id	2	2	probe-drift
+CENSUS	friction rule id	2	2	frugal-guard
+CENSUS	friction rule id	2	2	features_block.py
+CENSUS	friction rule id	2	2	ci_predict.py
+CENSUS	friction rule id	2	2	tools/audit/briefs/orchestrator.md
+CENSUS	friction rule id	2	2	orchestrator
+CENSUS	friction rule id	1	4	closure-check-usage
+CENSUS	friction rule id	1	4	handoff-wip-stale
+CENSUS	friction rule id	1	3	r11-nightly-slow-lane-4183-coldrank-p2
+CENSUS	friction rule id	1	3	r11-nightly-slow-lane-4183-rewrap2
+CENSUS	friction rule id	1	2	fixer-brief-pin-killed
+CENSUS	friction rule id	1	2	r11-nightly-slow-lane-4183-coldrank-mergemain
+CENSUS	friction rule id	1	2	r11-nightly-slow-lane-4183-coldrank-mergemain2
+CENSUS	friction rule id	1	2	dev/governance/roles/evaluator.md
+CENSUS	friction rule id	1	2	local-instrument
+CENSUS	friction rule id	1	2	seat-brief
+CENSUS	friction rule id	1	1	merge-conflict
+CENSUS	friction rule id	1	1	derive-closures
+CENSUS	friction rule id	1	1	freeze-closure-check
+CENSUS	friction rule id	1	1	freeze-pin-killed
+CENSUS	friction rule id	1	1	mergemain5-pin-killed
+CENSUS	friction rule id	1	1	mergemain4-closure-check
+CENSUS	friction rule id	1	1	mergemain4-identity
+CENSUS	friction rule id	1	1	fixer-brief-identity
+CENSUS	friction rule id	1	1	fixer-brief-closure-check
+CENSUS	friction rule id	1	1	mergemain-identity
+CENSUS	friction rule id	1	1	mergemain-pin-killed
+CENSUS	friction rule id	1	1	mergemain-closure-check
+CENSUS	friction rule id	1	1	fixer-step2-features-block
+CENSUS	friction rule id	1	1	fixer-step3-harness-clock
+CENSUS	friction rule id	1	1	repair-4276-scope
+CENSUS	friction rule id	1	1	mergemain-4276-pin-killed
+CENSUS	friction rule id	1	1	repair2-pin-killed
+CENSUS	friction rule id	1	1	repair2-prepr-closures
+CENSUS	friction rule id	1	1	r11-d0-combi-dhw-breach-price
+CENSUS	friction rule id	1	1	features-block
+CENSUS	friction rule id	1	1	tests/run.sh
+CENSUS	friction rule id	1	1	tests/closure.py
+CENSUS	friction rule id	1	1	tests/config_flow_steps.py
+CENSUS	friction rule id	1	1	seam-number-only-merge-subject
+CENSUS	friction rule id	1	1	replay-local-box
+CENSUS	friction rule id	1	1	fixer-design-test-home
+CENSUS	friction rule id	1	1	dispatch/fixer-r11-outside-hybrid-source-p3a-4249-repair3/PROMPT.md
+CENSUS	friction rule id	1	1	PREPR_SKIP_CLOSURES
+CENSUS	friction rule id	1	1	review-rig
+CENSUS	friction rule id	1	1	background-limit
+CENSUS	friction rule id	1	1	brief-null-control
+CENSUS	friction rule id	1	1	tools/audit/seat/remerge_main.sh
+CENSUS	friction rule id	1	1	ciproxy-concurrency
+CENSUS	friction rule id	1	1	prepr-scoped
+CENSUS	friction rule id	1	1	guard_pins
+CENSUS	friction rule id	1	1	module-drain-scripts
+CENSUS	friction rule id	1	1	tools/audit/briefs/root-cause.md
+CENSUS	friction rule id	1	1	run.sh
+CENSUS	friction rule id	1	1	closure-classification
+CENSUS	friction rule id	1	1	harness-output-side-effect
+CENSUS	friction rule id	1	1	features-block-scope
+CENSUS	friction rule id	1	1	merge-semantic
+CENSUS	friction rule id	1	1	brief-carry-marker
+CENSUS	friction rule id	1	1	mutant-copy-unmeasured
+CENSUS	friction rule id	1	1	mutant-probe-cmd
+CENSUS	friction rule id	1	1	dispatch-resume
+CENSUS	friction rule id	1	1	fixer-d09
+CENSUS	friction rule id	1	1	dispatch
+CENSUS	friction rule id	1	1	seat-identity-pin
+CENSUS	friction rule id	1	1	fixer-continuation
+CENSUS	friction rule id	1	1	cloud-graphql
+CENSUS	friction rule id	1	1	ruling-premise
+CENSUS	friction rule id	1	1	brief-seven-start-cost
+CENSUS	friction rule id	1	1	replay-cost-box
+CENSUS	friction rule id	1	1	mutant-run-json-inert
+CENSUS	friction rule id	1	1	ruling-reading
+CENSUS	friction rule id	1	1	mutation-table-const-literal
+CENSUS	friction rule id	1	1	mutant-probe-inert-edit
+CENSUS	friction rule id	1	1	harness-gh-flag
+CENSUS	friction rule id	1	1	prepr-fill-red
+CENSUS	friction rule id	1	1	seat-output
+CENSUS	friction rule id	1	1	tools/audit/seat/failure_logs.sh
+CENSUS	friction rule id	1	1	prepr-full-oom
+CENSUS	friction rule id	1	1	re-fire
+CENSUS	friction rule id	1	1	mutant_run-copy-tree
+CENSUS	friction rule id	1	1	review_packet.py
+CENSUS	friction rule id	1	1	fixer-step-5
+CENSUS	friction rule id	1	1	handoff-wip
+CENSUS	friction rule id	1	1	design-note
+CENSUS	friction rule id	1	1	brief-after-edge
+CENSUS	friction rule id	1	1	mutant_run
+CENSUS	friction rule id	1	1	nightly-artifacts
+CENSUS	friction rule id	1	1	carry_audit.GROUP_TOK
+CENSUS	friction rule id	1	1	base_fresh
+CENSUS	friction rule id	1	1	dispatch.step-ref
+CENSUS	friction rule id	1	1	features_block-emit-prelude
+CENSUS	friction rule id	1	1	two-seats-one-topic
+CENSUS	friction rule id	1	1	stale-index-lock
+CENSUS	friction rule id	1	1	carry-group-case
+CENSUS	friction rule id	1	1	roster_queue.readback
+CENSUS	friction rule id	1	1	dispatch-stale-roster
+CENSUS	friction rule id	1	1	probe-repo-root
+CENSUS	friction rule id	1	1	wip-ref-ff
+CENSUS	friction rule id	1	1	tool-gap
+CENSUS	friction rule id	1	1	stale-anchor
+CENSUS	friction rule id	1	1	check_scopes-round-window
+CENSUS	friction rule id	1	1	seat-brief-handoff-push
+CENSUS	friction rule id	1	1	seat-brief-prepr-path
+CENSUS	friction rule id	1	1	INSTRUMENTS.md
+CENSUS	friction rule id	1	1	mutation_table.py
+CENSUS	friction rule id	1	1	harness-port
+CENSUS	friction rule id	1	1	body-push-figure-base
+CENSUS	friction rule id	1	1	design-note-section-2
+CENSUS	friction rule id	1	1	roster-vs-design
+CENSUS	friction rule id	1	1	fixer-brief-inline
+CENSUS	friction rule id	1	1	harness-export-cache
+CENSUS	friction rule id	1	1	cloud-seat-routing
+CENSUS	friction rule id	1	1	frugal-routing-guard
+CENSUS	friction rule id	1	1	carry-audit-group-token
+CENSUS	friction rule id	1	1	dev/governance/roles/design-review.md
+CENSUS	friction rule id	1	1	brief-roster-ref
+CENSUS	friction rule id	1	1	part-cut
+CENSUS	friction rule id	1	1	gh-refused
+CENSUS	friction rule id	1	1	policy-docs-timeout
+CENSUS	friction rule id	1	1	ha_floor.py
+CENSUS	friction rule id	1	1	D6-claims-harness
+CENSUS	friction rule id	1	1	r10-process-slim-1
+CENSUS	friction rule id	1	1	r10-process-slim-2
+CENSUS	friction rule id	1	1	r10-process-slim-3
+CENSUS	friction rule id	1	1	r10-process-slim-4
+CENSUS	friction rule id	1	1	r10-process-slim-5
+CENSUS	friction rule id	1	1	figure_block.py
+CENSUS	friction rule id	1	1	prepr-ci-predict
+CENSUS	friction rule id	1	1	fixer-step-6
+CENSUS	friction rule id	1	1	prepr-6d
+
+CENSUS: 232 key(s)
+
+threshold: 3 or more of one key in the window opens "[policy] recurring friction: <key>". Nothing is opened here.
+
+(window)
+  INFO    [stats] (window): not opened: verdict class "merge" at 484 pull request(s) is the passing verdict .claude/workflows/web-fix-wave.js requires before a merge, so this row counts rework nowhere -- a merge verdict re-verifying a head that moved after a `merge` is counted on the "head-moved (rework)" row, and a repair after a block is on the STATS ROUNDS line. Friction is rework.
+  INFO    [stats] (window): would open "[policy] recurring friction: mutation-vacuous" -- verdict class at 58 in this window, threshold 3. Counted as DISTINCT pull requests (79 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: class-open" -- verdict class at 56 in this window, threshold 3. Counted as DISTINCT pull requests (70 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: ci-red" -- verdict class at 41 in this window, threshold 3. Counted as DISTINCT pull requests (56 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: introduced-red" -- verdict class at 17 in this window, threshold 3. Counted as DISTINCT pull requests (21 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: tests-red" -- verdict class at 13 in this window, threshold 3. Counted as DISTINCT pull requests (14 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: merge-conflict" -- verdict class at 10 in this window, threshold 3. Counted as DISTINCT pull requests (10 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: harness" -- verdict class at 8 in this window, threshold 3. Counted as DISTINCT pull requests (10 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: code-defect" -- verdict class at 8 in this window, threshold 3. Counted as DISTINCT pull requests (8 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: head-moved" -- verdict class at 7 in this window, threshold 3. Counted as DISTINCT pull requests (7 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: metric-gamed" -- verdict class at 7 in this window, threshold 3. Counted as DISTINCT pull requests (7 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: mutation-survivor" -- verdict class at 7 in this window, threshold 3. Counted as DISTINCT pull requests (7 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: test-red" -- verdict class at 6 in this window, threshold 3. Counted as DISTINCT pull requests (6 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: conflict" -- verdict class at 4 in this window, threshold 3. Counted as DISTINCT pull requests (4 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: main-conflict" -- verdict class at 4 in this window, threshold 3. Counted as DISTINCT pull requests (4 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: absorb-verify" -- verdict class at 4 in this window, threshold 3. Counted as DISTINCT pull requests (5 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: architecture-unsound" -- verdict class at 4 in this window, threshold 3. Counted as DISTINCT pull requests (4 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: test-gap" -- verdict class at 4 in this window, threshold 3. Counted as DISTINCT pull requests (4 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: carry-missing" -- verdict class at 3 in this window, threshold 3. Counted as DISTINCT pull requests (3 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: head-moved (rework)" -- rework at 87 in this window, threshold 3. Counted as DISTINCT pull requests (147 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: tools/audit/briefs/fixer.md" -- friction rule id at 37 in this window, threshold 3. Counted as DISTINCT pull requests (65 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: .claude/rules/finding-propagation.md" -- friction rule id at 9 in this window, threshold 3. Counted as DISTINCT pull requests (9 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: .claude/rules/gate-scoping.md" -- friction rule id at 8 in this window, threshold 3. Counted as DISTINCT pull requests (8 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: prepr-closures" -- friction rule id at 8 in this window, threshold 3. Counted as DISTINCT pull requests (8 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: seat-identity" -- friction rule id at 7 in this window, threshold 3. Counted as DISTINCT pull requests (7 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: brief" -- friction rule id at 7 in this window, threshold 3. Counted as DISTINCT pull requests (11 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: .claude/rules/ci-autofix.md" -- friction rule id at 6 in this window, threshold 3. Counted as DISTINCT pull requests (7 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: carry-audit" -- friction rule id at 5 in this window, threshold 3. Counted as DISTINCT pull requests (5 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: fixer" -- friction rule id at 4 in this window, threshold 3. Counted as DISTINCT pull requests (7 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: fixer-step-2" -- friction rule id at 4 in this window, threshold 3. Counted as DISTINCT pull requests (4 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: dev/governance/roles/designer.md" -- friction rule id at 4 in this window, threshold 3. Counted as DISTINCT pull requests (4 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: .claude/rules/ratchet-budgets.md" -- friction rule id at 3 in this window, threshold 3. Counted as DISTINCT pull requests (3 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: fixer-identity" -- friction rule id at 3 in this window, threshold 3. Counted as DISTINCT pull requests (3 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: frugal-routing" -- friction rule id at 3 in this window, threshold 3. Counted as DISTINCT pull requests (3 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: features-freeze" -- friction rule id at 3 in this window, threshold 3. Counted as DISTINCT pull requests (3 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: mutation (family)" -- verdict family at 3 in this window, threshold 3. The family folds the sibling keys the exact ids split across (FRICTION_FAMILIES), counted as DISTINCT pull requests across them (4 entries in all), less the 64 that mutation-vacuous, mutation-survivor already file on their own line; it fires once, whatever its members do alone. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: other (untaught) (family)" -- verdict family at 37 in this window, threshold 3. The family folds the sibling keys the exact ids split across (FRICTION_FAMILIES), counted as DISTINCT pull requests across them (46 entries in all), less the 61 that tests-red, introduced-red, main-conflict, code-defect, test-red, merge-conflict, mutation-survivor, test-gap already file on their own line; it fires once, whatever its members do alone. Not opened here: a seat measures and files, a report does not.
+
+WOULD OPEN: 36 issue(s)
diff --git a/dev/audit/rca/r11-friction-families/stats-B.txt b/dev/audit/rca/r11-friction-families/stats-B.txt
new file mode 100644
index 0000000000..966ec5fdb5
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/stats-B.txt
@@ -0,0 +1,96 @@
+GAP: 0 merge(s) recovered from the commit's own "Merge pull request #N" subject after /commits/<sha>/pulls answered []
+WINDOW_CACHE: commit-to-PR map fetched, not served by; per-PR reads fetched, not served by ../ev/cache-v10.4.10.json
+STATS: 54 merged pull request(s) in v10.4.10..origin/main; verdict grammar ["blocked","merge"] over block classes ["mutation-vacuous","harness","null-control","claims","version","head-moved","carry-missing","root-cause-unanswered","preflight-mismatch","class-open","conflict","other","product-tradeoff-regression","metric-gamed","architecture-unsound","root-cause-detectable","root-cause-unrecorded","absorb-verify","ci-red","ci-wait","ci-pending","ci-cancelled","red-unanswered","body","contract","carry","ungated"] read from .claude/workflows/web-fix-wave.js
+STATS COVERAGE: 26 of 54 merged pull request(s) in the window carried a parsable verdict; 28 carried none (#4354 #4352 #4350 #4342 #4345 #4343 #4340 #4338 #4328 #4334 +18 more); the histogram's verdict denominator is 26, not the window's merge count
+STATS COVERAGE BY CLASS: merged pull request(s) carrying no parsable verdict, of each class's window, by the title's type -- (untyped) 11 of 31 (#4354 #4352 #4350 #4328 #4334 #4326 #4298 #4329 #4321 #4325 +1 more); record 7 of 7 (#4342 #4323 #4322 #4311 #4309 #4305 #4303); ci 6 of 7 (#4320 #4318 #4316 #4313 #4310 #4306); fix 3 of 5 (#4343 #4340 #4338); policy 1 of 1 (#4345); audit 0 of 1; options 0 of 1; setup 0 of 1
+STATS ENDPOINTS: parsable verdict(s) by the endpoint they arrived on -- /issues/<n>/comments (issue comment): 39; /pulls/<n>/reviews (review): 0. Both endpoints are read, so a verdict posted as a review is counted rather than read as a merge that carried none.
+STATS ROUNDS: over the 26 merged pull request(s) carrying a parsable verdict, first-verdict yield 9/26 = 0.346 (the first verdict was `merge`), one-round yield 9/26 = 0.346 (merged on that one verdict, no later parsable one). Of the 13 parsable verdict(s) after a pull request's first, by the verdict before each: 0 re-verified a head that moved after a `merge` (0 PR(s), the "head-moved (rework)" row), 13 repaired after a `blocked`, 0 repeated the previous verdict's head. A `Fix review:` line outside the grammar is in none of these; each is reported below.
+
+verdict class (PRs / entries):
+    18 / 18    merge   <- at or over threshold
+     8 / 8     class-open   <- at or over threshold
+     3 / 3     mutation-vacuous   <- at or over threshold
+     3 / 3     harness   <- at or over threshold
+     1 / 2     bug
+     1 / 1     fix-incomplete
+     1 / 1     carry-missing
+     1 / 1     under-scoped
+     1 / 1     mutation-survivor
+     1 / 1     metric-gamed
+     1 / 1     mutation (family) (of 4; mutation-vacuous files its own)
+     3 / 5     other (untaught) (family)   <- at or over threshold
+CENSUS	verdict class	18	18	merge
+CENSUS	verdict class	8	8	class-open
+CENSUS	verdict class	3	3	mutation-vacuous
+CENSUS	verdict class	3	3	harness
+CENSUS	verdict class	1	2	bug
+CENSUS	verdict class	1	1	fix-incomplete
+CENSUS	verdict class	1	1	carry-missing
+CENSUS	verdict class	1	1	under-scoped
+CENSUS	verdict class	1	1	mutation-survivor
+CENSUS	verdict class	1	1	metric-gamed
+CENSUS	verdict family	1	1	mutation (family)
+CENSUS	verdict family	3	5	other (untaught) (family)
+
+rework (PRs / entries):
+  (none in this window)
+
+friction rule id (PRs / entries):
+     9 / 22    tools/audit/briefs/fixer.md   <- at or over threshold
+     6 / 8     .claude/rules/gate-scoping.md   <- at or over threshold
+     4 / 6     .claude/rules/ci-autofix.md   <- at or over threshold
+     2 / 2     frugal-routing
+     2 / 2     fixer-step-5
+     1 / 2     codeql_scope.py
+     1 / 1     closure.py
+     1 / 1     dispatch
+     1 / 1     standards_scorecard.py
+     1 / 1     .claude/rules/finding-propagation.md
+     1 / 1     fixer
+     1 / 1     fixer-pin-killed
+     1 / 1     fixer-identity
+     1 / 1     pin-killed
+     1 / 1     closure-derive
+     1 / 1     environment
+     1 / 1     gh-floor-record
+     1 / 1     builders
+     1 / 1     mutation
+     1 / 1     mutation (family)
+     1 / 1     environment (family)
+CENSUS	friction rule id	9	22	tools/audit/briefs/fixer.md
+CENSUS	friction rule id	6	8	.claude/rules/gate-scoping.md
+CENSUS	friction rule id	4	6	.claude/rules/ci-autofix.md
+CENSUS	friction rule id	2	2	frugal-routing
+CENSUS	friction rule id	2	2	fixer-step-5
+CENSUS	friction rule id	1	2	codeql_scope.py
+CENSUS	friction rule id	1	1	closure.py
+CENSUS	friction rule id	1	1	dispatch
+CENSUS	friction rule id	1	1	standards_scorecard.py
+CENSUS	friction rule id	1	1	.claude/rules/finding-propagation.md
+CENSUS	friction rule id	1	1	fixer
+CENSUS	friction rule id	1	1	fixer-pin-killed
+CENSUS	friction rule id	1	1	fixer-identity
+CENSUS	friction rule id	1	1	pin-killed
+CENSUS	friction rule id	1	1	closure-derive
+CENSUS	friction rule id	1	1	environment
+CENSUS	friction rule id	1	1	gh-floor-record
+CENSUS	friction rule id	1	1	builders
+CENSUS	friction rule id	1	1	mutation
+CENSUS	friction family	1	1	mutation (family)
+CENSUS	friction family	1	1	environment (family)
+
+CENSUS: 33 key(s)
+
+threshold: 3 or more of one key in the window opens "[policy] recurring friction: <key>". Nothing is opened here.
+
+(window)
+  INFO    [stats] (window): not opened: verdict class "merge" at 18 pull request(s) is the passing verdict .claude/workflows/web-fix-wave.js requires before a merge, so this row counts rework nowhere -- a merge verdict re-verifying a head that moved after a `merge` is counted on the "head-moved (rework)" row, and a repair after a block is on the STATS ROUNDS line. Friction is rework.
+  INFO    [stats] (window): would open "[policy] recurring friction: class-open" -- verdict class at 8 in this window, threshold 3. Counted as DISTINCT pull requests (8 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: mutation-vacuous" -- verdict class at 3 in this window, threshold 3. Counted as DISTINCT pull requests (3 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: harness" -- verdict class at 3 in this window, threshold 3. Counted as DISTINCT pull requests (3 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: tools/audit/briefs/fixer.md" -- friction rule id at 9 in this window, threshold 3. Counted as DISTINCT pull requests (22 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: .claude/rules/gate-scoping.md" -- friction rule id at 6 in this window, threshold 3. Counted as DISTINCT pull requests (8 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: .claude/rules/ci-autofix.md" -- friction rule id at 4 in this window, threshold 3. Counted as DISTINCT pull requests (6 entries in all); recurrence is across occasions, not within one body. Not opened here: a seat measures and files, a report does not.
+  INFO    [stats] (window): would open "[policy] recurring friction: other (untaught) (family)" -- verdict family at 3 in this window, threshold 3. The family folds the sibling keys the exact ids split across (FRICTION_FAMILIES), counted as DISTINCT pull requests across them (5 entries in all); it fires once, whatever its members do alone. Not opened here: a seat measures and files, a report does not.
+
+WOULD OPEN: 7 issue(s)
diff --git a/dev/audit/rca/r11-friction-families/themes.py b/dev/audit/rca/r11-friction-families/themes.py
new file mode 100644
index 0000000000..6ba3aec76b
--- /dev/null
+++ b/dev/audit/rca/r11-friction-families/themes.py
@@ -0,0 +1,36 @@
+"""themes.py <friction_dump output>...: tally `## Friction` entries keyed on fixer by sub-cause theme
+(first matching regex wins); prints PRs and entries per theme and the unthemed remainder count."""
+import re
+import sys
+from collections import Counter, defaultdict
+THEMES = [("pin-killed", r"pin-killed|mutation_table"),
+          ("identity", r"user\.name|identity|hpo-fixer"),
+          ("frugal-guard", r"frugal|inline.read|reads? past five|fifth"),
+          ("prepr-skip-closures", r"PREPR_SKIP|derive_closures|closures"),
+          ("mutant-probe", r"mutant_run|--probe|LINE_REVERT|VACUOUS|copy-tree"),
+          ("host-limits", r"background|30.minute|timeout|stopped by|outran"),
+          ("environment", r"venv|python3 is|toolchain|GraphQL|cpython|uv "),
+          ("brief-text", r"brief|dispatch|PROMPT|standing terms|resume")]
+prs, n, rest = defaultdict(set), Counter(), 0
+allprs, alln = set(), 0
+for f in sys.argv[1:]:
+    cur = None
+    for line in open(f):
+        if line.startswith("=== #"):
+            cur = f + line.split()[1]
+            continue
+        if "fixer" not in line.split(":")[0].lower():
+            continue
+        allprs.add(cur)
+        alln += 1
+        for name, rx in THEMES:
+            if re.search(rx, line, re.I):
+                prs[name].add(cur)
+                n[name] += 1
+                break
+        else:
+            rest += 1
+print(f"fixer-keyed: {len(allprs)} PRs, {alln} entries")
+for name, _ in THEMES:
+    print(f"{name}\t{len(prs[name])} PRs\t{n[name]} entries")
+print(f"unthemed\t{rest} entries")
diff --git a/dev/programme/delivery/4357.md b/dev/programme/delivery/4357.md
new file mode 100644
index 0000000000..54aa491a54
--- /dev/null
+++ b/dev/programme/delivery/4357.md
@@ -0,0 +1 @@
+- [#4357](https://github.com/tvofi/heatpump_optimizer/pull/4357) — **open**, rca: round-11 friction families, one record each (R11-ROUNDEND-FRICTION-RCA)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
