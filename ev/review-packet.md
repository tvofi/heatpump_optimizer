# Review packet #4229
head: 154661aa3c87ee37673a2d43f55bc8a2974516f8
base: a5dbe3d3a034ea81adbedcbfd967bed407465dd1

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=149471316954 success
arch-score / arch-score id=149471140248 success
budget-raise-gate / budget-raise-gate id=149471140183 success
cancel-superseded id=149469812190 success
codeql id=149470781002 skipped
codeql / Analyze (actions) id=149471140429 success
codeql / Analyze (javascript-typescript) id=149471140234 success
codeql / Analyze (python) id=149471140163 success
gate id=149472179860 failure
governance id=149470780292 skipped
governance / env-matrix id=149471139783 success
governance / instrument-self-tests id=149471139862 in_progress
governance / policy-docs id=149471139906 success
governance / record id=149471142413 skipped
governance / wave-script id=149471139757 success
hassfest id=149470780024 skipped
hassfest / hassfest id=149471139661 success
kernel-points id=149471142301 skipped
pr-contract id=149472181938 skipped
prelude id=149469812869 success
sweep-self id=149472979226 skipped
tests id=149470781186 skipped
tests / arch-instrument id=149471815687 success
tests / briefs id=149471140121 success
tests / browser id=149471815836 success
tests / claims-autofix id=149474676972 skipped
tests / closure-scope id=149471140085 success
tests / closures id=149471815705 in_progress
tests / coverage id=149471815660 success
tests / coverage-ratchet id=149472744602 success
tests / fast (3.14, 1/2) id=149471815782 success
tests / fast (3.14, 2/2) id=149471815791 success
tests / graders-head-copy id=149472744335 success
tests / lane-proofs id=149474672914 success
tests / mutation id=149471140237 success
tests / mutation-autofix id=149472004907 skipped
tests / mutation-pins id=149472002619 skipped
tests / nightly-ha id=149471819398 skipped
tests / nightly-status id=149471140004 failure
tests / replay id=149471819686 skipped
tests / typing id=149471815647 success
validate id=149470780101 skipped
validate / validate-hacs id=149471140068 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4229's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `gate` is not named in ## Red checks
required-red: required context `gate` concluded failure at 154661aa3c87ee37673a2d43f55bc8a2974516f8 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4229's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 149471139862: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item cbc455bb: dismissed:resolved in this handoff by the policy path
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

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
diff --git a/dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md b/dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md
new file mode 100644
index 0000000000..ca85cf2298
--- /dev/null
+++ b/dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md
@@ -0,0 +1,206 @@
+# R11-RCA-CLOSURES-VERIFY-EIGHT: main carries an in-process read of an INERT file filed under `inert_reads`
+
+The root-cause seat beside hotfix `r11-hotfix-closures-verify-eight`. It follows
+`dev/governance/roles/root-cause.md` and `dev/governance/rules/defect-root-cause.md`,
+and ran at `origin/main` `513331e0b9`. It changed no production or test code,
+posted nothing and filed no issue. Trigger: the second one (a required check,
+`tests / closures`, red on PRs whose diff did not cause it, where a pre-push
+detector existed and ran).
+
+## 1. The cause, reproduced
+
+**The read.** `0cd09e404c` added to `tests/entities.py` (`_PYC_SEAT`, line 37708
+at `513331e0b9`):
+
+    _pyc_fns(Path("tools/audit/seat/verify_eight.py"), "worker", "run")
+
+`_pyc_fns` runs `ast.parse(_src.read_text())`: an **in-process** open by the
+`tests/entities.py` process. The closures recorder files an in-process read
+under the recording's `files`, which `closure.py check` compares against the
+committed `closures` table only (`committed = table["closures"]`,
+`tests/closure.py:2413`). `inert_reads` is compared only against a recording's
+own `inert_reads` (child-process reads, `tests/closure.py:2490-2495`).
+
+**The classification.** `tools/audit/seat/verify_eight.py` is INERT (the
+`tools/audit/seat/` prefix; `closure.is_inert(...)` returns `True` at
+`513331e0b9`) and is not in `INERT_EXCEPT`. An INERT file cannot enter a
+closure: `inert_closure_violations` refuses that pair in `check` and in
+`merge`. So the only repair that clears the red is the one 31 earlier
+`INERT_EXCEPT` entries record: add the file to `INERT_EXCEPT` in
+`tests/closure.py` and to `tests/entities.py`'s closure (e.g. `gh_calls.py`,
+#4172 job 146495441906; `topic_grammar.py`, job 128825445404; `review_carry.py`,
+#3954).
+
+**The repair that was applied instead.** `4c658176d0` ("closures: entities.py
+reads verify_eight.py (ci_predict --apply-inert)") added the file to
+`inert_reads["tests/entities.py"]`. That key is not what `check` reads for an
+in-process read, so the red stands on every run that records
+`tests/entities.py`.
+
+**Which instrument sent it there (reproduced).** `tools/pr/ci_predict.py
+--base 69dce95ccd` at `0cd09e404c` (the code commit, before the repair), 30 s:
+
+    PREDICT tests / closures INERT READS tests/entities.py: tools/audit/seat/verify_eight.py (a new file beside 60 it lists)
+    CI PREDICT: an INERT READS entry is written with `python3 tools/pr/ci_predict.py --apply-inert` and committed: ...
+    CI PREDICT: 3 predicted red(s) on governance / wave-script, tests / closures against 69dce95ccd5a -- repair before the handoff; `--apply-inert` repairs the 1 INERT READS, the lines above the rest
+
+At `4c658176d0`, the same command predicts no `tests / closures` red (only
+`governance / wave-script`). The predictor was green on a head CI reddened.
+
+The line comes from the `inert-siblings` arm (`inert_siblings`,
+`tools/pr/ci_predict.py:283`). It fires on any **changed** INERT file beside
+three or more same-suffix siblings in a script's `inert_reads`, on the model
+that the script reads the directory by glob from a child process
+(`harness_headers.py` over `dev/audit/harnesses/`). `tests/entities.py` lists
+60 such siblings in `tools/audit/seat/`, so the arm treated a changed
+`verify_eight.py` as a glob read. It does not check whether the reading
+script names the file as a literal, which is an in-process read. The docstring
+names this case ("so the one file `entities.py` names in `tools/audit/seat/`
+is not mistaken for a glob"). The three-sibling threshold was meant to guard
+it, and 60 siblings get past that threshold. The import case is excluded
+(`imported`, `inert_imports`). A literal-path read has no exclusion, and no
+arm predicts one statically: `self_test_reads` covers only reads a changed
+file's `--self-test` makes.
+
+**CI's side.** The closures job at `#4218`'s head `4d39fb6a` (run 48498508786,
+job 149018300757, `SCOPE_CASE: full`, 09:36-10:13Z) printed
+`UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure
+does not list: tools/audit/seat/verify_eight.py`. `closures-autofix` (job
+149069515100, 10:42Z) printed `closure: files on the INERT list are actually
+read by tests: tools/audit/seat/verify_eight.py ... AUTOFIX: skip-merge-failed`.
+Both reds were correct, and the second one names the right repair.
+
+**Reach of the class.** The same shape is a test that newly reads, in process,
+a file under an INERT prefix. It already has 31 `INERT_EXCEPT` entries whose
+comments cite a CI red: 13 entries were first named in `tests/closure.py` on
+or after 2026-11-01, and 4 of them in December (`git log -S`, which gives a
+proxy date). It is class **I2** in `dev/audit/config/bugclasses.json`
+(`barriered`, R11: 5 instances, detector: the closures job). This instance is
+new in one way: the pre-push predictor ran and named the wrong repair. No
+earlier instance in the cited comments followed `--apply-inert`.
+`R10-RCA-INERT-PREDICT` covers the opposite failure: the right prediction,
+with no route to the repair. A search of `ci_predict.py` found no other arm
+that could misroute a literal read, because no arm reads literals at all.
+
+## 2. The process state
+
+**(c) the process was followed and did not produce the intended result.**
+The process is `tools/pr/prepr.sh` step 6d (`ci_predict.py`; its comment at
+`prepr.sh:645-652` names `--apply-inert` as "the pre-push repair"). The commit
+message of `4c658176d0` shows the fixer followed it. The predictor's
+`inert-siblings` arm misread an in-process literal read as a glob read, so the
+repair it advised could not clear the red. After the repair, the predictor
+read green. A firmer instruction to the fixer would not have helped: the fixer
+did what the instrument said.
+
+**Why it landed although the gates refused it (a second finding, state
+undetermined).** The closures job and closures-autofix both refused `#4218`'s
+head before the merge. `tests / closures` is in `merge_train.py owed-reds`.
+The record shows:
+
+- `Fix review: merge 4d39fb6a` was committed 08:20Z (probe/rev-4218-babb9a03).
+  That was before `tests / closures` started (09:36Z) or concluded red
+  (10:13Z). Under `fix-review.md` a verdict carries while the diff is
+  unchanged, so it was never re-read against that red.
+- The body's `## Red checks` answers `tests / closures` only at `a7cb4671`
+  (`cancelled`). It does not answer the failure at `4d39fb6a`.
+- The orchestrator's approving review (10:50Z) cites the verdict, not the
+  checks.
+- `gate` at `4d39fb6a` concluded `failure` at 09:07Z and 11:34Z, each time
+  with `FAIL run(s) [...] at this head are still being judged; their gate
+  decides`. The PR went `ready_for_review` at 11:47:08Z and was merged by
+  `tvofi` at 11:47:23Z.
+
+This seat cannot see which merge path ran or whether the required `gate`
+status was bypassed, so it records no state for this finding. Two things
+settle it: the merging seat's log for 11:47Z, and whether `merge_train.py`
+admits a head whose owed red is unanswered in the body. If the train refused
+and a manual merge went around it, the state is (b). If the train admitted it,
+the state is (c), and the unit to change is the train's owed-red read.
+
+## 3. The cost test, with numbers
+
+Read from `gh api .../actions/runs` (900 runs created since 2026-12-10T02:00Z,
+292 of them `CI code|edit|review`) and from each failed closures job's log,
+at 19:53Z:
+
+| measure | value |
+|---|---|
+| `tests / closures` jobs red naming `tools/audit/seat/verify_eight.py` | **20** (09:36Z to 18:28Z) |
+| distinct PRs among them | **17** (#4218 itself, then #4179 ×2, #4201 ×2, #4216, #4224, #4211, #4202, #4173, #4226, #4227, #4148, #4221, #4222, #4192, #4223, #4130, #4154) |
+| main pushes red on it | 1 (`d191021e5d`, job 149161111451); later main closures runs cancelled by supersession |
+| runner minutes in those 20 red jobs | **1147** (mean 57) |
+| paired `closures-autofix` jobs | 18 `failure`, 1 `cancelled`, 1 `skipped`; 3 sampled: 2 `skip-merge-failed` naming `verify_eight.py`, 1 `skip-failed-recording` |
+| main red on it | from 11:47Z (merge of #4218) to at least 19:53Z: **8.1 h**, still open at `513331e0b9` |
+| seats spent | 2 (this hotfix and this RCA), plus the re-runs the 16 affected PRs owe after the hotfix: about 16 × 57 = **~910 runner-min** if each re-runs a full closures job |
+
+`cost(defect)` per occurrence, wall clock: about 8 h with main's `tests /
+closures` red. Every PR that selects `tests/entities.py` carries a required
+red it did not cause until the hotfix lands. Runner time comes on top: about
+1150 min spent red and about 910 owed.
+
+`P(recurrence)`: the exact shape needs three things in one diff. The diff
+adds an in-process literal read of an INERT file, it also changes that file,
+and the reading script lists three or more siblings in that directory. One
+instance is known (this one). The wider class, a new in-process read of an
+INERT file, has 13 CI-red-cited `INERT_EXCEPT` entries since 2026-11-01, about
+2.3 per week. The share of the wider class with the file also changed in the
+diff is not measured. This seat's estimate is a third, because a fixer often
+reads the file it edits. That gives about 0.75 occurrences per week. Each one
+is misrouted only when the `inert-siblings` arm fires, which needs three or
+more siblings. In `tools/audit/seat/` that is always true for
+`tests/entities.py` (60 listed). Not measured: `loop_ledger.py` (so the L7
+kill criterion is not evaluated here).
+
+`cost(countermeasure, recurring)`: measured **13.6 ms** on this container to
+read each script that carries `inert_reads` (3 scripts) and test one literal
+path. That cost is added to a ci_predict run of about 30 s. Induced work is
+one arm edit with its self-test, and no generated pins go stale. The
+inequality holds by orders of magnitude: 13.6 ms per prepr run, against about
+8 h × 0.75 per week.
+
+## 4. Countermeasure (proposal only; the instrument freeze triages it at round end, nothing is built)
+
+It addresses state (c): the instrument that was followed gave the wrong repair.
+
+Rungs, in order:
+
+1. **Delete** the `inert-siblings` arm: not possible. It predicts real glob
+   reads, which CI reddened on #2157, #2251 and #2244 (`R10-RCA-INERT-PREDICT`).
+2. **Self-repair**: `closures-autofix`, on `files on the INERT list are
+   actually read by tests: <f>`, would add `<f>` to `INERT_EXCEPT` and merge
+   the recording. This would have repaired `#4218` at 10:42Z. It is not
+   proposed first, for two reasons. An `INERT_EXCEPT` entry carries a
+   classification comment that no bot can write. Once the red is on main,
+   each of the 16 inheriting PRs would carry the same `tests/closure.py` edit
+   and conflict at merge. Record it as the alternative for triage.
+3. **Narrow** (proposed). In `inert_siblings`, before predicting `INERT READS
+   <script>: <f>`, read `<script>`'s source. If it names `<f>` as a string
+   literal, route the pair to the existing UNDER-SCOPED INERT advice instead
+   (`ci_predict.py:1577-1578`: "leaves INERT through INERT_EXCEPT in
+   tests/closure.py and joins" the closure). Leave it out of `pairs`, so
+   `--apply-inert` never writes it. This is a correction to an existing arm.
+   It adds no new refusal.
+
+The demonstration it owes before it gates (`defect-root-cause.md`, "A detector
+must be shown to detect"):
+
+- **On the defect:** `ci_predict.py --base 69dce95ccd` at `0cd09e404c` must
+  print the INERT_EXCEPT route for `tools/audit/seat/verify_eight.py`, not
+  `INERT READS`. At `4c658176d0` it must still predict the `tests / closures`
+  red. Today it predicts none (reproduced above).
+- **Once fixed:** at the hotfix head it prints no `tests / closures` line.
+- **Null control:** the `R10-RCA-INERT-PREDICT` plant (a new harness under
+  `dev/audit/harnesses/` with no literal read in `tests/harness_headers.py`)
+  still prints `INERT READS`, and `--apply-inert` still writes it. On the last
+  20 healthy heads the arm's output is unchanged.
+
+The merge-side finding (section 2) gets no countermeasure from this seat until
+its state is settled. The rules it would apply (`fix-review.md` C8,
+`owed-reds`) already exist.
+
+## 5. Not done
+
+No issue was filed, nothing was posted, and no code was changed. The `I2` row
+in `bugclasses.json` is not updated: that is the roster's and the round-end
+triage's. The hotfix seat owns the repair (`INERT_EXCEPT` plus the closure).
diff --git a/dev/programme/delivery/4229.md b/dev/programme/delivery/4229.md
new file mode 100644
index 0000000000..396762d8c8
--- /dev/null
+++ b/dev/programme/delivery/4229.md
@@ -0,0 +1 @@
+- [#4229](https://github.com/tvofi/heatpump_optimizer/pull/4229) — **open**, R11-RCA-CLOSURES-VERIFY-EIGHT: root cause of main's closures red on verify_eight.py (R11-RCA-CLOSURES-VERIFY-EIGHT)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
