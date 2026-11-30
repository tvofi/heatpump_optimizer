# Review packet #3982
head: 684eae8e35970157e8515613158c3ed00011cd07
base: 4ef8f59891e589b6e741e78f7e23ea721de3b4e1

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
arch-score / arch-score id=141881566703 queued
arm id=141879755880 skipped
budget-raise-gate / budget-raise-gate id=141881566682 queued
cancel-superseded id=141879768597 success
codeql id=141881568930 skipped
codeql / Analyze (actions) id=141881289400 queued
codeql / Analyze (javascript-typescript) id=141881289424 queued
codeql / Analyze (python) id=141881289450 queued
governance id=141881570375 skipped
governance / env-matrix id=141881289395 queued
governance / instrument-self-tests id=141881289283 queued
governance / policy-docs id=141881289072 in_progress
governance / record id=141881292951 skipped
governance / wave-script id=141881289132 queued
hassfest id=141881569213 skipped
hassfest / hassfest id=141881289170 success
kernel-points id=141881570349 skipped
prelude id=141879767999 success
tests id=141881570086 skipped
tests / briefs id=141881289398 queued
tests / closure-scope id=141881289331 queued
tests / mutation id=141881289423 queued
tests / nightly-status id=141881289362 failure
validate id=141881569575 skipped
validate / validate-hacs id=141881289040 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 141881289283: queued has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
none

## carry_audit at the head
NOTE body item 2d22636d: #3885
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PAGES=3 bash dev/audit/rca/r11-codeql-cap/fetch_jobs.sh > jobs.tsv; python3 -I dev/audit/rca/r11-codeql-cap/census.py jobs.tsv
             `dev/audit/rca/r11-codeql-cap/fetch_jobs.sh` is in the tree at this head
  ok         PAGES=3 bash dev/audit/rca/r11-codeql-cap/fetch_jobs.sh > jobs.tsv; python3 -I dev/audit/rca/r11-codeql-cap/census.py jobs.tsv
             `dev/audit/rca/r11-codeql-cap/census.py` is in the tree at this head
  ok         python3 -I dev/audit/rca/r11-codeql-cap/phases.py <logs from gh api --allow-escape-sequences repos/<repo>/actions/jobs/<id>/logs>
             `dev/audit/rca/r11-codeql-cap/phases.py` is in the tree at this head
  ok         bash dev/audit/rca/r11-codeql-cap/extract_vs_lines.sh
             `dev/audit/rca/r11-codeql-cap/extract_vs_lines.sh` is in the tree at this head
  unverified git show <sha>:tests/features.py | wc -l
             `git show` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 4 resolved, 1 not verified, 0 refused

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
index cad8b1bf27..f8c9dd72e5 100644
--- a/dev/audit/config/bugclasses.json
+++ b/dev/audit/config/bugclasses.json
@@ -5901,6 +5901,25 @@
       "doc": [
         "dev/audit/rca/r11-carries-open.md"
       ]
+    },
+    "r11-codeql-cap": {
+      "class": null,
+      "level": "instance-or-process",
+      "subject": "#3966 raised the required codeql / Analyze (python) cap 120 -> 165 as growth; 3 of 3 main push jobs under it were cancelled at 165 at query 6 of 52, and no run of main's python path set took place before the merge because a PR's python leg ignores tests/** and dev/** (#3467)",
+      "trigger": "red-check: codeql / Analyze (python) on main at bf747c89da, fd489d1698, 908956ba3c (2026-11-30)",
+      "date": "2026-11-30",
+      "status": "proposed",
+      "parts_missing": [
+        "not built: P1 (a PR whose diff touches codeql.yml analyzes main's python path set), P2 (the cap rule reads the capped share and extraction against input size); tooling freeze, round-end instrument triage",
+        "policy draft for the owner: fixer.md step 3 / fix-review.md step 2 measure an event-asymmetric lane at the head in main's configuration"
+      ],
+      "process_state": "C-A (d): fixer.md step 3 and fix-review.md step 2 were run and read the PR head's CI, which since #3467 runs a different python path set from main's, and nothing noticed the split; C-B (c): codeql.yml's censored-bound-plus-45 rule was followed and reads only the cap hit, not the capped share (35 of 81 in the 120 window, 30 of 39 from 2026-11-25) nor the flat input (1.73x extraction spread at 104,116 lines)",
+      "countermeasure": "proposed: delete the asymmetry (owner's structural ruling) preferred; else P1 self-repair, about 162 runner-min and 0-2.7 h per codeql.yml PR against about 6.9 h per change at 1 in 3; P2 narrow, about a minute per cap change; no new refusal",
+      "landed": null,
+      "in_tree_home": "dev/audit/rca/r11-codeql-cap.md",
+      "doc": [
+        "dev/audit/rca/r11-codeql-cap.md"
+      ]
     }
   },
   "N-registry-leak": {
diff --git a/dev/audit/rca/r11-codeql-cap.md b/dev/audit/rca/r11-codeql-cap.md
new file mode 100644
index 0000000000..92af095b6b
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap.md
@@ -0,0 +1,296 @@
+# r11-codeql-cap: the 165-minute CodeQL Python cap was merged unmeasured
+
+Root-cause seat, `root-cause.md`, 2026-11-30. Measured at `origin/main`
+`91dff0fd91`. The scripts and their outputs are under
+`dev/audit/rca/r11-codeql-cap/`. Job logs were read with
+`gh api --allow-escape-sequences repos/<repo>/actions/jobs/<id>/logs` and are
+not committed (about 0.7 MB each). Nothing was fixed or written to GitHub.
+
+## 1. The defect
+
+`codeql / Analyze (python)` is a required context. #3966 (merged
+2026-11-30T06:27Z as `bf747c89da`) raised the python leg's cap from 120 to
+165 minutes and gave the cause as "growth, not a hang". Every main push job
+that ran under 165 was cancelled at it: `bf747c89da`, `fd489d1698` and
+`908956ba3c` (jobs 141716591608, 141716422850 and 141720450998). Each spent
+55-56 minutes extracting, 3197-3299 s of which went on `tests/features.py`,
+then sat at query 6 of 52 for 107-108 minutes until the cap
+(`phases.out`). The follow-up is #3981 (`handoff/r11-hotfix-codeql-python`
+`9bbd0a14`), which removes `tests/features.py` from every run's extraction.
+It is open at the time of writing.
+
+The question the orchestrator asked is why the hotfix was not verified against
+the measured stall. The proximate mechanism is that 165 was never run before
+the merge. This record asks why no step made it run.
+
+## 2. Reproduction
+
+`census.py jobs.tsv` classifies every python job in main's ci.yml push runs
+by the cap in force when its run was created. `capped` means cancelled within
+one minute of the cap. `full` means a success of two minutes or more, which
+is an uncensored analysis.
+
+    cap 75: 2026-11-15T04:10:45Z .. 2026-11-21T10:57:04Z
+      full 92 [46.6 .. 74.4]
+      capped 56  unfinished share 56/148  cut 4  failed 0  standin 0  running 0
+    cap 120: 2026-11-21T13:43:29Z .. 2026-11-30T06:26:53Z
+      full 46 [63.1, 63.5, 65.5, 70.4, 71.0, 76.0, 77.9, 80.3, 81.7, 85.6, 88.7, 89.5, 90.8, 90.9, 91.1, 91.2, 91.4, 92.9, 93.4, 94.3, 94.7, 95.5, 96.7, 98.2, 99.2, 100.0, 100.1, 100.5, 100.7, 102.5, 102.5, 103.3, 104.0, 104.2, 104.5, 106.0, 109.1, 109.6, 110.4, 110.5, 110.6, 111.6, 111.9, 113.6, 117.3, 118.0]
+      capped 35  unfinished share 35/81  cut 33  failed 9  standin 17  running 0
+    cap 165: 2026-11-30T06:27:05Z .. 2026-11-30T12:48:49Z
+      full 0 []
+      capped 3  unfinished share 3/3  cut 0  failed 1  standin 0  running 2
+    by day (created, UTC): full capped
+      2026-11-15 24 4
+      2026-11-16 28 9
+      2026-11-17 16 14
+      2026-11-18 13 11
+      2026-11-19 7 13
+      2026-11-20 3 3
+      2026-11-21 15 2
+      2026-11-22 19 0
+      2026-11-23 3 0
+      2026-11-24 1 1
+      2026-11-25 4 6
+      2026-11-26 1 3
+      2026-11-27 3 9
+      2026-11-28 1 4
+      2026-11-29 0 8
+      2026-11-30 0 7
+    null control (cap 999 everywhere): capped 0
+
+`phases.py` over 18 job logs, and `extract_vs_lines.out`, which adds
+`tests/features.py`'s line count at each job's head (evaluation minutes are a lower bound on a cancelled job):
+
+    job	head	features_py_lines	features_s	eval_min_after_q6	ended
+    139978198098	46d0a521be	104116	1882	77.1	end
+    140314220405	c15062b29e	104116	3258	63.7	canceled
+    140326151755	0238a79886	104116	2196	72.0	end
+    140341877008	b4ebe3dcf3	104116	2920	67.4	canceled
+    140594767216	c5222db1e2	104571	2294	78.4	canceled
+    140636018010	7b0ddc205f	104573	2434	60.4	end
+    140915455526	cb2026c3b5	104695	3345	61.4	canceled
+    141012481850	ac9045c223	104990	2889	70.3	canceled
+    141046931793	a59a1b0d9a	104990	3091	65.6	canceled
+    141087910754	b0a4ae22de	105273	2029	82.0	end
+    141317323697	ab919e115c	105810	2380	62.0	canceled
+    141324298875	b34a7a2386	105810	2500	75.1	canceled
+    141380292213	456613c0cf	105810	2565	74.0	canceled
+    141437434117	7095f4ac45	105814	3178	63.5	canceled
+    141567834523	7a9d34db47	105814	2611	74.2	canceled
+    141716422850	fd489d1698	105813	3251	107.4	canceled
+    141716591608	bf747c89da	105813	3299	107.6	canceled
+    141720450998	908956ba3c	105813	3197	108.4	canceled
+
+Three readings follow from these tables:
+
+- **The input did not grow; the time varied.** At 104,116 lines (four jobs on
+  2026-11-26 and 11-27) the extraction of `tests/features.py` took 1882,
+  2196, 2920 and 3258 s, a spread of 1.73x on a byte-identical file. Over the
+  whole table the file grew 1.6% (104,116 to 105,814 lines) while extraction
+  ranged 1882 to 3345 s.
+- **The 120 cap had been failing for six days, not one.** In the 120 window
+  35 of 81 analyses were capped, and from 2026-11-25 to 2026-11-29 30 of 39 were. The first was on 2026-11-24, and none
+  finished on 2026-11-29. #3966 cited three successes (110.5, 103.3 and
+  117.3 minutes) and one cancellation. It did not read the capped jobs between
+  those successes, which the codeql.yml re-derivation rule lists ("a job
+  cancelled within a minute of the cap counts as capped").
+- **Every capped job stopped at the same point.** All 14 capped or cut logs
+  read `6/52`. The first six (two diagnostics, two line counts,
+  IncompleteUrlSubstringSanitization and CSRFProtectionDisabled) finish within
+  seconds. The other 46 share one dataflow stage, which took 60-82 minutes
+  when it finished (4 of 4 successes) and more than 61-78 minutes when it did
+  not. Under 165 it took more than 107 minutes in 3 of 3 jobs.
+
+## 3. Named cause
+
+**C-A, the verification.** No run of the configuration #3966 changed took
+place before the merge. Since #3467 (2026-11-11), a pull request's python
+leg ignores `tests/**` and `dev/**`. #3966 extended that ignore to a
+bot-head dispatch that carries `pr`. So the PR head's only CodeQL run,
+job 141396874086, took 2.8 minutes on a different path set. The fix review
+recorded it as `RESULT end-to-end: ... succeeded in 2.8 min, against 103-120
+min on main's full-set runs`. Main's push configuration first ran on main,
+at the merge. A dispatch of `ci.yml` on the head with `pr` empty runs main's
+path set, and the tool was known: #3367 declined one ("no extra figure was
+needed or dispatched"), and #3828 wrote "this PR's `pull_request` run cannot
+show Part A; the first main push run after the merge ... does". #3981
+repeats the shape: "The cap stays at 165 until jobs without the file are
+measured".
+
+**C-B, the derivation.** The cap rule in `codeql.yml` is "the censored bound
+plus 45". It reads one number, the cap that was hit, so it returns 165 from
+any window in which a job reached 120, whatever the capped share or the
+input's growth. #3966 applied the rule as written. The rule's arithmetic
+cannot see that 35 of 81 analyses in its window did not finish, or that the input was flat
+while the time spread 1.73x. Either fact refutes "growth": a cap tracking
+growth would show caps rising with line count, and here they do not.
+
+Which side moved: `git log -- .github/workflows/codeql.yml` shows the
+asymmetry introduced by `f4532701a9` (#3467) and kept by every cap change
+since: 75 to 120 (`e227b49065`, #3828) and 120 to 165 (`71fb590347`, #3966).
+Production, `tests/features.py` and the CodeQL CLI (2.27.6 on every log read)
+did not change in a way that tracks the failures.
+
+## 4. Process state: (d) for C-A, (c) for C-B
+
+**C-A is (d).** `fixer.md` step 3 ("Re-execute the finding's harness on your
+branch: before and after, with the head SHA measured") and `fix-review.md`
+step 2 ("Measure with the **finder's** harness ... at the baseline SHA and
+the PR head") were sound while a PR's CI ran main's configuration. For a CI
+lane, the head measurement was the PR's own run of that lane, and the
+hotfix ruling (2026-11-09, "CI is authority") made that run the authority.
+#3467 changed the precondition. The PR's python leg stopped being main's
+python leg, and neither contract step, nor the ruling, nor any instrument
+noticed. Both seats followed the steps and read the run the PR produced. The
+fixer gave the before measurement from main's logs. The reviewer re-derived
+five durations and named the PR leg as end-to-end evidence. This is not (b),
+because both steps were executed and what they read was the head's CI. A
+firmer instruction would not have changed what that CI ran.
+
+**C-B is (c).** The rule was followed exactly (`fix-review.md` step 14:
+"165 = 120 + 45 follow from the rule the file already states ... earned by
+the measured cancellation"), and it did not produce a cap that held. One
+sub-finding is (b). The rule names a window of the 40 newest push runs. The
+fixer cited 5 jobs and the reviewer re-derived the same 5 (step 8,
+"Re-derive under the PR's stated rule"). The window would not have changed
+the number, because the rule's arithmetic ignores the share. So the (b) is
+recorded and has no countermeasure of its own.
+
+## 5. Class reach
+
+Search: every `github.event_name` predicate in `.github/workflows/*.yml` that
+gives a job a different configuration on `push` than on `pull_request`
+(`grep -n -E "event_name *[!=]= *.(push|pull_request)" .github/workflows/*.yml`).
+
+- `codeql.yml` 245, the python `paths-ignore`. This is the instance.
+- `governance.yml` 326 and 331: `instrument-self-tests` runs with a 120-minute
+  cap and `SELFTEST_TRACE` on push, and with 45 and no trace on a PR. A change
+  to its push behaviour has the same verification gap.
+- `tests.yml` 426 and 510: jobs that run only on main's push or on schedule.
+- `nightly.yml`: lanes that never run on a PR. This is the known nightly
+  case. `defect-root-cause.md` already treats it as graded on main.
+
+The same shape appears in earlier records. `RCA-1565-mutation-timeouts`
+(R9, (c)+(d)) is a lane bound judged on a solo recording, and
+`R10-RCA-OPEN-PREPR-SLOW` C-B is `HEAVY_SLOTS` against a prepr that doubled.
+In both, a fixed time bound was set from a snapshot and nothing that read the
+bound saw the input. The nearest bug class is `N-host-platform-unrun`
+(barriered). The mechanism differs: there the host differs, and here the
+event's configuration differs on the same host. These are process incidents
+rather than judged findings, so they do not count toward an audit-class
+trigger (`defect-root-cause.md`). The CodeQL cap itself moved four times in 41
+days: 45 on 10-20, 75 on 11-09, 120 on 11-21 and 165 on 11-29. Both windows
+measured here were failing for days before their raise: under 75, 56 of 148
+analyses from 2026-11-15 were capped before 120 landed, and under 120, 35 of
+81 (`census.out`).
+
+## 6. Cost test
+
+Unit: wall-clock hours of `main` red on a required check, and runner-minutes,
+over the 19 days since the asymmetry landed (2026-11-11 to 2026-11-30).
+
+**Frequency.** `p1_shadow.py` finds 4 of 416 main merges in that window that
+touched `codeql.yml` (#3467, #3828, #3888 and #3966). Of the three that
+changed the python leg's cap or path set, one failed on its first main run
+(#3966). #3828's 120 held for three days before its first cap (2026-11-24),
+and #3467 is the change that introduced the asymmetry. P(recurrence) is about
+1 in 3 per such change, measured on 3, which is a small sample.
+
+**Defect cost, this instance.**
+- Detection delay. #3966's head was measured on origin/main at 2026-11-29T15:01Z.
+  A run of main's configuration started then would have hit 165 at about
+  17:46Z. The failure was instead first seen at 2026-11-30T11:25Z, on main,
+  so it was seen about 17.6 h later. The second hotfix (#3981) opened at 12:38Z.
+  Main's required check was red throughout, already red under 120. The
+  delay is therefore about 17.6 h of red not shortened, rather than red added.
+- Runner time. 3 x 165 = 495 runner-minutes on capped push jobs under 165, and
+  two more push jobs were running at 12:54Z.
+- Seat time. One more hotfix fixer, its review, and this record: about 3 h,
+  estimated from #3966's own span (handoff to verdict, 15:01Z to 16:04Z, plus
+  the fixer).
+
+Per change of the class: 1/3 x (17.6 h detection + 3 h seats) = about 6.9 h,
+plus 1/3 x 495 = 165 runner-minutes.
+
+**Countermeasure cost (P1 below).** For each firing PR, the python leg runs
+main's path set: 60-165 minutes instead of 3 (`census.out`, full 120-window
+jobs). That is at most 162 runner-minutes. It runs in parallel with review, so
+it adds wall-clock to the merge path only when review finishes first. #3966's
+verdict-to-merge took 14.4 h (16:04Z to 06:27Z). Over 19 days that is 4 x 162 = 648 runner-minutes
+and between 0 and 10.8 h of wall-clock.
+
+**Verdict.** Wall-clock: 6.9 h saved per change against 0-2.7 h spent per
+change. Runner-minutes: 165 saved against 162 spent, about even. P1 passes on
+wall-clock and is neutral on runner time. P2 costs about one minute of API
+reads per cap change (`census.py` over three pages takes a few minutes, and
+`phases.py` takes seconds per log). It would have refuted "growth" on #3966
+before the merge, so it passes on any P above 0.01.
+
+## 7. Countermeasure
+
+Rungs in order.
+
+- **Delete (preferred, the owner's).** The class needs the PR leg and main's
+  leg to analyze different sets. If they analyze the same set, the PR's own
+  required check is the finder's harness again, and P1 is moot. This is the
+  "structural cure" that `codeql.yml` and #3966 left to an owner ruling.
+  #3981 takes one step toward it and is pending the owner's confirmation.
+  This seat recommends making the ruling whole: name which set both legs
+  analyze.
+- **Self-repair, P1, proposed.** When a PR's diff touches
+  `.github/workflows/codeql.yml`, its python leg uses main's `paths-ignore`
+  list, not the PR list. The prelude already computes the diff for
+  `codeql_scope`, so the guard gains one input. The PR's required check then
+  runs the configuration the PR changes, at the head, before the merge. This
+  addresses C-A's (d): the process notices its own precondition change.
+  A detector must be shown to detect:
+  - On the defect: under P1, #3966's PR leg would have analyzed main's set at
+    its head. That configuration ran at `bf747c89da` (#3966's merge, same
+    `codeql.yml`) and was capped at 165 (job 141716591608), so the PR
+    would have gone red.
+  - Once fixed: the passing run is #3981's configuration. It is unmeasured at
+    this writing, so it is carried: the first main push job after #3981
+    merges, or a dispatch at its head with `pr` empty.
+  - Null control: `p1_null20.out`. P1 fires on 1 of 17 merges in
+    `origin/main~20..origin/main`, and that one is #3966. It does not fire on
+    the 16 healthy merges. It cannot go green by skipping: a fired leg runs
+    the full analysis, and the cap decides the result.
+- **Narrow, P2, proposed.** `codeql.yml`'s cap rule keeps "censored bound plus
+  45" and adds two readings: the window's capped share (`census.py`) and the
+  extraction time against `tests/features.py`'s line count at each head
+  (`phases.py`, `extract_vs_lines.out`). A raise that reads a capped share
+  above one half, or a spread over 1.5x at flat input, states that the cap is
+  not tracking growth and names the structural cure, not a further raise.
+  This addresses C-B's (c): the unit reads the distribution and the input,
+  not the maximum alone.
+- **New refusal: none.** P1 makes the existing required check fire at the PR,
+  so no new refusal is needed.
+
+P1 is a `.github/` change and P2 rewrites a workflow comment and its
+`tests/entities.py` pin. Under the tooling freeze, both go to the round-end
+instrument triage with `census.py`, `phases.py` and `p1_shadow.py` as their
+prototypes. A contract change to `fixer.md` step 3 or `fix-review.md` step 2
+(a lane whose PR configuration differs from main's is measured at the head by
+a run of main's configuration) is policy. It is drafted here for the owner
+and not landed. The text would be one sentence added to each step: "For a CI
+lane whose pull-request configuration differs from main's (`codeql.yml`'s
+python `paths-ignore`, `governance.yml`'s push-only self-test trace), the head
+measurement is a run in main's configuration, a `ci.yml` dispatch with `pr`
+empty; the PR's own run of that lane is not it."
+
+## 8. Not done
+
+- No comment on #3885 or #3981. The **Root cause** section for the defect's
+  issue is in this PR's body, for the orchestrator to post with
+  `gh_comment.py`.
+- P1, P2 and the contract sentence are not built (tooling freeze; policy).
+- #3981's own verification gap (165 kept "until jobs without the file are
+  measured") is the same C-A. It is the first instance P1 would cover. Its
+  passing measurement is carried in section 7.
+
+## Figures
+
+- The census block (section 2): `PAGES=3 bash dev/audit/rca/r11-codeql-cap/fetch_jobs.sh > jobs.tsv; python3 -I dev/audit/rca/r11-codeql-cap/census.py jobs.tsv` (`census.out`). The null control is the last line: with cap 999 everywhere, 0 jobs classify capped.
+- The phases table: `python3 -I dev/audit/rca/r11-codeql-cap/phases.py <job logs>` (`phases.out`), then `bash dev/audit/rca/r11-codeql-cap/extract_vs_lines.sh` (`extract_vs_lines.out`).
+- P1 shadow: `python3 -I dev/audit/rca/r11-codeql-cap/p1_shadow.py 6cc15e9b8f origin/main` (`p1_shadow.out`) and `... origin/main~20 origin/main` (`p1_null20.out`).
+- Line counts: `git show <sha>:tests/features.py | wc -l`.
diff --git a/dev/audit/rca/r11-codeql-cap/census.out b/dev/audit/rca/r11-codeql-cap/census.out
new file mode 100644
index 0000000000..8a3352fae9
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/census.out
@@ -0,0 +1,27 @@
+cap 75: 2026-11-15T04:10:45Z .. 2026-11-21T10:57:04Z
+  full 92 [46.6, 47.0, 47.4, 47.8, 49.0, 49.3, 49.5, 52.4, 52.9, 52.9, 53.0, 53.3, 53.4, 53.8, 53.8, 54.0, 54.0, 55.1, 57.0, 58.6, 59.2, 59.7, 59.8, 60.0, 60.0, 60.3, 61.1, 61.4, 61.5, 61.8, 62.0, 62.0, 62.1, 62.1, 62.2, 62.5, 62.8, 62.9, 63.1, 63.3, 63.5, 63.5, 63.8, 64.0, 64.0, 64.4, 64.4, 64.6, 64.6, 64.9, 65.0, 65.0, 65.2, 65.4, 65.5, 65.8, 66.2, 66.4, 66.5, 66.5, 66.7, 66.9, 66.9, 67.8, 68.6, 68.7, 69.1, 69.1, 69.5, 70.2, 70.3, 70.3, 70.5, 70.6, 71.0, 71.1, 71.9, 72.1, 72.2, 72.5, 72.6, 72.6, 72.7, 73.1, 73.3, 73.3, 73.4, 73.4, 73.5, 73.5, 74.2, 74.4]
+  capped 56  unfinished share 56/148  cut 4  failed 0  standin 0  running 0
+cap 120: 2026-11-21T13:43:29Z .. 2026-11-30T06:26:53Z
+  full 46 [63.1, 63.5, 65.5, 70.4, 71.0, 76.0, 77.9, 80.3, 81.7, 85.6, 88.7, 89.5, 90.8, 90.9, 91.1, 91.2, 91.4, 92.9, 93.4, 94.3, 94.7, 95.5, 96.7, 98.2, 99.2, 100.0, 100.1, 100.5, 100.7, 102.5, 102.5, 103.3, 104.0, 104.2, 104.5, 106.0, 109.1, 109.6, 110.4, 110.5, 110.6, 111.6, 111.9, 113.6, 117.3, 118.0]
+  capped 35  unfinished share 35/81  cut 33  failed 9  standin 17  running 0
+cap 165: 2026-11-30T06:27:05Z .. 2026-11-30T12:48:49Z
+  full 0 []
+  capped 3  unfinished share 3/3  cut 0  failed 1  standin 0  running 2
+by day (created, UTC): full capped
+  2026-11-15 24 4
+  2026-11-16 28 9
+  2026-11-17 16 14
+  2026-11-18 13 11
+  2026-11-19 7 13
+  2026-11-20 3 3
+  2026-11-21 15 2
+  2026-11-22 19 0
+  2026-11-23 3 0
+  2026-11-24 1 1
+  2026-11-25 4 6
+  2026-11-26 1 3
+  2026-11-27 3 9
+  2026-11-28 1 4
+  2026-11-29 0 8
+  2026-11-30 0 7
+null control (cap 999 everywhere): capped 0
diff --git a/dev/audit/rca/r11-codeql-cap/census.py b/dev/audit/rca/r11-codeql-cap/census.py
new file mode 100644
index 0000000000..b644636183
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/census.py
@@ -0,0 +1,108 @@
+#!/usr/bin/env python3
+"""Classify main's `Analyze (python)` push jobs by the cap in force.
+
+Usage: python3 -I census.py jobs.tsv
+jobs.tsv is fetch_jobs.sh's output. A job is:
+  standin   success under 2 minutes (a light run's stand-in upload)
+  full      success of 2 minutes or more (an uncensored analysis)
+  capped    cancelled within one minute of the cap in force at its start
+  cut       cancelled earlier (superseded or operator-cancelled)
+  failed    failure
+  running   not finished
+The cap in force is read from CAPS, the merge instants of the commits that
+set it on main (git log -- .github/workflows/codeql.yml).
+
+Per cap window: the counts, the uncensored durations, and capped/(capped+full),
+the share of analyses that did not finish. A null control: with CAPS shifted
+so every job reads cap 999, no job classifies capped.
+"""
+import sys
+from datetime import datetime, timezone
+
+# (instant the cap reached main's first-parent line, minutes): f365ce757d
+# (75), 42809bec34 (120), bf747c89da, #3966's merge (165). Re-derive: the
+# first first-parent commit whose codeql.yml reads a new python timeout.
+CAPS = [
+    (datetime(2026, 11, 9, 11, 5, 9, tzinfo=timezone.utc), 75),
+    (datetime(2026, 11, 21, 13, 43, 25, tzinfo=timezone.utc), 120),
+    (datetime(2026, 11, 30, 6, 27, 1, tzinfo=timezone.utc), 165),
+]
+
+
+def parse(s):
+    return datetime.fromisoformat(s.replace("Z", "+00:00"))
+
+
+def cap_at(t, caps):
+    cur = None
+    for since, cap in caps:
+        if t >= since:
+            cur = cap
+    return cur
+
+
+def classify(row, caps):
+    _run, _sha, created, _job, concl, start, end = row
+    cap = cap_at(parse(created), caps)
+    if concl == "running" or not end:
+        return cap, "running", None
+    dur = (parse(end) - parse(start)).total_seconds() / 60
+    if concl == "success":
+        return cap, ("standin" if dur < 2 else "full"), dur
+    if concl == "cancelled":
+        if cap is not None and abs(dur - cap) <= 1.0:
+            return cap, "capped", dur
+        return cap, "cut", dur
+    return cap, "failed", dur
+
+
+def census(rows, caps):
+    out = {}
+    for row in rows:
+        cap, kind, dur = classify(row, caps)
+        w = out.setdefault(cap, {"standin": 0, "full": [], "capped": 0,
+                                 "cut": 0, "failed": 0, "running": 0,
+                                 "first": None, "last": None})
+        if kind == "full":
+            w["full"].append(round(dur, 1))
+        else:
+            w[kind] += 1
+        t = row[2]
+        w["first"] = min(w["first"] or t, t)
+        w["last"] = max(w["last"] or t, t)
+    return out
+
+
+def report(out):
+    for cap in sorted(out, key=lambda c: (c is None, c)):
+        w = out[cap]
+        n = len(w["full"]) + w["capped"]
+        share = f"{w['capped']}/{n}" if n else "0/0"
+        print(f"cap {cap}: {w['first']} .. {w['last']}")
+        print(f"  full {len(w['full'])} {sorted(w['full'])}")
+        print(f"  capped {w['capped']}  unfinished share {share}"
+              f"  cut {w['cut']}  failed {w['failed']}  standin {w['standin']}"
+              f"  running {w['running']}")
+
+
+def main(path):
+    rows = [ln.rstrip("\n").split("\t") for ln in open(path, encoding="utf-8")
+            if ln.strip()]
+    rows = [r + [""] * (7 - len(r)) for r in rows]
+    report(census(rows, CAPS))
+    print("by day (created, UTC): full capped")
+    days = {}
+    for row in rows:
+        _cap, kind, _dur = classify(row, CAPS)
+        if kind in ("full", "capped"):
+            d = days.setdefault(row[2][:10], [0, 0])
+            d[0 if kind == "full" else 1] += 1
+    for day in sorted(days):
+        print(f"  {day} {days[day][0]} {days[day][1]}")
+    null = census(rows, [(datetime(2000, 1, 1, tzinfo=timezone.utc), 999)])
+    capped = sum(w["capped"] for w in null.values())
+    print(f"null control (cap 999 everywhere): capped {capped}")
+
+
+if __name__ == "__main__":
+    main(sys.argv[1])
diff --git a/dev/audit/rca/r11-codeql-cap/extract_vs_lines.out b/dev/audit/rca/r11-codeql-cap/extract_vs_lines.out
new file mode 100644
index 0000000000..1c00afd2ec
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/extract_vs_lines.out
@@ -0,0 +1,19 @@
+job	head	features_py_lines	features_s	eval_min_after_q6	ended
+139978198098	46d0a521be	104116	1882	77.1	end
+140314220405	c15062b29e	104116	3258	63.7	canceled
+140326151755	0238a79886	104116	2196	72.0	end
+140341877008	b4ebe3dcf3	104116	2920	67.4	canceled
+140594767216	c5222db1e2	104571	2294	78.4	canceled
+140636018010	7b0ddc205f	104573	2434	60.4	end
+140915455526	cb2026c3b5	104695	3345	61.4	canceled
+141012481850	ac9045c223	104990	2889	70.3	canceled
+141046931793	a59a1b0d9a	104990	3091	65.6	canceled
+141087910754	b0a4ae22de	105273	2029	82.0	end
+141317323697	ab919e115c	105810	2380	62.0	canceled
+141324298875	b34a7a2386	105810	2500	75.1	canceled
+141380292213	456613c0cf	105810	2565	74.0	canceled
+141437434117	7095f4ac45	105814	3178	63.5	canceled
+141567834523	7a9d34db47	105814	2611	74.2	canceled
+141716422850	fd489d1698	105813	3251	107.4	canceled
+141716591608	bf747c89da	105813	3299	107.6	canceled
+141720450998	908956ba3c	105813	3197	108.4	canceled
diff --git a/dev/audit/rca/r11-codeql-cap/extract_vs_lines.sh b/dev/audit/rca/r11-codeql-cap/extract_vs_lines.sh
new file mode 100644
index 0000000000..578bff0616
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/extract_vs_lines.sh
@@ -0,0 +1,19 @@
+#!/usr/bin/env bash
+# Joins phases.out with tests/features.py's line count at each job's head.
+# Usage, from the repository root:
+#   bash dev/audit/rca/r11-codeql-cap/extract_vs_lines.sh > extract_vs_lines.out
+# The head is read from the job (gh api .../actions/jobs/<id>). The eval
+# column is the job's end (or cancel) minute less the minute query 6 of 52
+# finished: the evaluation time on a finished job, a lower bound on a
+# cancelled one.
+set -euo pipefail
+REPO=${REPO:-tvofi/heatpump_optimizer}
+DIR=$(dirname "$0")
+printf 'job\thead\tfeatures_py_lines\tfeatures_s\teval_min_after_q6\tended\n'
+tail -n +2 "$DIR/phases.out" | while IFS=$'\t' read -r log _start fs _ex _qa _done q6 _last end; do
+  job=${log%.log}
+  sha=$(gh api "repos/$REPO/actions/jobs/$job" -q '.head_sha' | cut -c1-10)
+  lines=$(git show "$sha:tests/features.py" | wc -l | tr -d ' ')
+  ev=$(python3 -I -c "print(round(${end#*@} - $q6, 1))")
+  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$job" "$sha" "$lines" "$fs" "$ev" "${end%@*}"
+done
diff --git a/dev/audit/rca/r11-codeql-cap/fetch_jobs.sh b/dev/audit/rca/r11-codeql-cap/fetch_jobs.sh
new file mode 100644
index 0000000000..f625582037
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/fetch_jobs.sh
@@ -0,0 +1,27 @@
+#!/usr/bin/env bash
+# Every main push run of ci.yml on PAGES pages of 100, and each run's
+# "Analyze (python)" job attempts, as TSV on stdout:
+#   run  head  created  job  conclusion  started_at  completed_at
+# Usage: PAGES=4 bash dev/audit/rca/r11-codeql-cap/fetch_jobs.sh > jobs.tsv
+set -euo pipefail
+REPO=${REPO:-tvofi/heatpump_optimizer}
+PAGES=${PAGES:-4}
+for p in $(seq 1 "$PAGES"); do
+  gh api "repos/$REPO/actions/workflows/ci.yml/runs?branch=main&event=push&per_page=100&page=$p" \
+    -q '.workflow_runs[] | [.id, .head_sha[0:10], .created_at] | @tsv'
+done | while IFS=$'\t' read -r id sha ts; do
+  # A transient API error prints a JSON body on stdout: retry, and keep only
+  # 7-field rows, so an error never becomes a row. A run still failing after
+  # three tries is named on stderr.
+  for try in 1 2 3; do
+    if out=$(gh api "repos/$REPO/actions/runs/$id/jobs?filter=all&per_page=100" \
+      -q ".jobs[] | select(.name | test(\"Analyze \\\\(python\\\\)\"))
+          | [\"$id\", \"$sha\", \"$ts\", .id, (.conclusion // \"running\"),
+             .started_at, (.completed_at // \"\")] | @tsv" 2>/dev/null); then
+      printf '%s\n' "$out" | awk -F'\t' 'NF == 7'
+      continue 2
+    fi
+    sleep 2
+  done
+  echo "fetch_jobs: run $id unread after 3 tries" >&2
+done
diff --git a/dev/audit/rca/r11-codeql-cap/jobs.tsv b/dev/audit/rca/r11-codeql-cap/jobs.tsv
new file mode 100644
index 0000000000..a63e00662e
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/jobs.tsv
@@ -0,0 +1,298 @@
+46422226978	958c1df78f	2026-11-30T12:48:49Z	141863903509	running	2026-11-30T12:55:58Z	
+46416676919	91dff0fd91	2026-11-30T12:14:19Z	141842088918	running	2026-11-30T12:28:50Z	
+46414504970	274078eab0	2026-11-30T12:00:43Z	141837303795	failure	2026-11-30T12:22:00Z	2026-11-30T13:05:06Z
+46375732503	908956ba3c	2026-11-30T07:41:58Z	141720450998	cancelled	2026-11-30T08:45:32Z	2026-11-30T11:30:39Z
+46366444594	fd489d1698	2026-11-30T06:27:24Z	141716422850	cancelled	2026-11-30T08:40:10Z	2026-11-30T11:25:17Z
+46366406668	bf747c89da	2026-11-30T06:27:05Z	141716591608	cancelled	2026-11-30T08:41:22Z	2026-11-30T11:26:29Z
+46366382546	ba5227b325	2026-11-30T06:26:53Z	141712969482	cancelled	2026-11-30T08:29:20Z	2026-11-30T10:29:26Z
+46365999675	c0dd3f3f2d	2026-11-30T06:23:39Z	141694724817	cancelled	2026-11-30T08:26:31Z	2026-11-30T10:26:39Z
+46365975119	167c12567e	2026-11-30T06:23:27Z	141693127672	cancelled	2026-11-30T08:23:52Z	2026-11-30T10:24:01Z
+46365717573	afff05dd96	2026-11-30T06:21:14Z	141689350196	success	2026-11-30T08:23:00Z	2026-11-30T08:23:20Z
+46365689304	3bc1597933	2026-11-30T06:21:01Z	141689260619	success	2026-11-30T07:53:45Z	2026-11-30T07:54:06Z
+46359641432	4c44f71788	2026-11-30T05:26:53Z	141652026828	success	2026-11-30T05:27:59Z	2026-11-30T05:28:18Z
+46355439791	0f055174c6	2026-11-30T04:47:09Z	141638718527	success	2026-11-30T04:48:25Z	2026-11-30T04:48:44Z
+46333171415	7a9d34db47	2026-11-30T01:09:33Z	141567834523	cancelled	2026-11-30T01:10:50Z	2026-11-30T03:10:58Z
+46314014720	da9dee363d	2026-11-29T21:46:29Z	141506903781	cancelled	2026-11-29T21:47:31Z	2026-11-29T23:47:40Z
+46306426703	1d9255838f	2026-11-29T20:25:30Z	141483050113	cancelled	2026-11-29T20:26:46Z	2026-11-29T21:47:30Z
+46297756318	14c2dbc9fb	2026-11-29T18:53:21Z	141456162620	cancelled	2026-11-29T18:56:31Z	2026-11-29T20:56:38Z
+46295522028	7a381f1bd1	2026-11-29T18:29:30Z	141448901600	cancelled	2026-11-29T18:35:09Z	2026-11-29T18:54:56Z
+46291880998	7095f4ac45	2026-11-29T17:50:58Z	141437434117	cancelled	2026-11-29T17:52:14Z	2026-11-29T19:52:19Z
+46273665017	456613c0cf	2026-11-29T14:35:24Z	141380292213	cancelled	2026-11-29T14:36:40Z	2026-11-29T16:36:49Z
+46255570387	b34a7a2386	2026-11-29T11:06:19Z	141324298875	cancelled	2026-11-29T11:23:44Z	2026-11-29T13:23:52Z
+46255570387	b34a7a2386	2026-11-29T11:06:19Z	141378181973	cancelled	2026-11-29T14:29:25Z	2026-11-29T16:29:33Z
+46255072981	827d1e2cfe	2026-11-29T11:00:33Z	141322722262	cancelled	2026-11-29T11:14:39Z	2026-11-29T13:14:47Z
+46250800575	46626b09d7	2026-11-29T10:08:11Z	141312288583	cancelled	2026-11-29T10:24:27Z	2026-11-29T11:02:28Z
+46248348554	04c40aaed4	2026-11-29T09:37:44Z	141301525665	cancelled	2026-11-29T09:48:47Z	2026-11-29T10:24:15Z
+46238596380	258b090997	2026-11-29T07:34:08Z	141270800594	failure	2026-11-29T07:37:27Z	2026-11-29T09:09:28Z
+46238596380	258b090997	2026-11-29T07:34:08Z	141297221331	failure	2026-11-29T09:34:11Z	2026-11-29T10:32:22Z
+46237778373	a07ed5fb1a	2026-11-29T07:23:29Z	141267805355	cancelled	2026-11-29T07:26:28Z	2026-11-29T07:36:01Z
+46232194093	d33d125f6d	2026-11-29T06:09:10Z	141251007742	cancelled	2026-11-29T06:17:11Z	2026-11-29T08:17:17Z
+46227996182	dc6e593d50	2026-11-29T05:10:44Z	141238387726	cancelled	2026-11-29T05:27:33Z	2026-11-29T06:12:13Z
+46227326535	59376231bf	2026-11-29T05:01:38Z	141235784495	cancelled	2026-11-29T05:06:44Z	2026-11-29T06:17:09Z
+46226179263	6d57b453b2	2026-11-29T04:45:22Z	141231836991	cancelled	2026-11-29T04:46:17Z	2026-11-29T05:03:23Z
+46221105610	e041ac248e	2026-11-29T03:36:08Z	141216051368	success	2026-11-29T03:37:22Z	2026-11-29T03:37:41Z
+46218093683	81301a7462	2026-11-29T02:56:46Z	141206868460	success	2026-11-29T02:57:56Z	2026-11-29T02:58:16Z
+46209172498	1059c04a8b	2026-11-29T01:01:07Z	141179044875	success	2026-11-29T01:02:29Z	2026-11-29T01:02:54Z
+46209172498	1059c04a8b	2026-11-29T01:01:07Z	141196989471	success	2026-11-29T01:02:29Z	2026-11-29T01:02:54Z
+46202105558	6050fc1ffa	2026-11-28T23:32:38Z	141156667415	success	2026-11-28T23:33:49Z	2026-11-28T23:34:08Z
+46193787877	83cb59373f	2026-11-28T21:52:29Z	141130510442	success	2026-11-28T21:53:39Z	2026-11-28T21:53:58Z
+46193782174	12d571161c	2026-11-28T21:52:24Z	141130477593	success	2026-11-28T21:53:21Z	2026-11-28T21:53:40Z
+46193775829	66464081cb	2026-11-28T21:52:20Z	141130517543	success	2026-11-28T21:54:42Z	2026-11-28T21:55:03Z
+46180119028	b0a4ae22de	2026-11-28T19:14:23Z	141087910754	success	2026-11-28T19:15:45Z	2026-11-28T21:13:01Z
+46178921275	2749f54803	2026-11-28T19:01:01Z	141084320820	cancelled	2026-11-28T19:03:45Z	2026-11-28T19:15:37Z
+46177685705	fa284cd457	2026-11-28T18:46:45Z	141080299918	cancelled	2026-11-28T18:47:57Z	2026-11-28T19:01:53Z
+46166992651	a59a1b0d9a	2026-11-28T16:47:06Z	141046931793	cancelled	2026-11-28T16:48:17Z	2026-11-28T18:48:25Z
+46155836527	ac9045c223	2026-11-28T14:40:09Z	141012481850	cancelled	2026-11-28T14:41:21Z	2026-11-28T16:41:26Z
+46138616433	98541868ad	2026-11-28T11:10:29Z	140959638515	cancelled	2026-11-28T11:11:32Z	2026-11-28T13:11:40Z
+46138616433	98541868ad	2026-11-28T11:10:29Z	140990797535	cancelled	2026-11-28T13:17:26Z	2026-11-28T14:41:35Z
+46124246812	cb2026c3b5	2026-11-28T08:06:23Z	140915455526	cancelled	2026-11-28T08:07:34Z	2026-11-28T10:07:41Z
+46124246812	cb2026c3b5	2026-11-28T08:06:23Z	140950800898	cancelled	2026-11-28T10:39:59Z	2026-11-28T11:11:50Z
+46110292015	265e061f65	2026-11-28T05:02:48Z	140872371585	success	2026-11-28T05:04:03Z	2026-11-28T05:04:22Z
+46036756703	7b0ddc205f	2026-11-27T16:48:56Z	140636018010	success	2026-11-27T17:02:00Z	2026-11-27T18:45:19Z
+46027145718	43ec8e3273	2026-11-27T15:41:31Z	140601839035	cancelled	2026-11-27T15:42:33Z	2026-11-27T16:52:01Z
+46025047366	c5222db1e2	2026-11-27T15:27:16Z	140594767216	cancelled	2026-11-27T15:28:34Z	2026-11-27T17:28:44Z
+46024944010	352b3b65cc	2026-11-27T15:26:33Z	140594427621	cancelled	2026-11-27T15:27:50Z	2026-11-27T15:28:34Z
+46007694539	9ffb388f7e	2026-11-27T13:30:32Z	140536110970	cancelled	2026-11-27T13:34:43Z	2026-11-27T15:34:51Z
+46004742380	0ea8355ff5	2026-11-27T13:09:57Z	140526123566	cancelled	2026-11-27T13:12:28Z	2026-11-27T15:12:35Z
+45999093385	aee9548a47	2026-11-27T12:29:43Z	140507475885	cancelled	2026-11-27T12:38:05Z	2026-11-27T13:12:02Z
+45997827278	6359567bc4	2026-11-27T12:20:33Z	140502913089	cancelled	2026-11-27T12:32:45Z	2026-11-27T13:12:01Z
+45993902890	e902170b22	2026-11-27T11:51:44Z	140500788756	cancelled	2026-11-27T12:20:56Z	2026-11-27T13:11:59Z
+45972855678	e84856520d	2026-11-27T09:20:15Z	140418361627	cancelled	2026-11-27T09:34:18Z	2026-11-27T11:34:23Z
+45972855678	e84856520d	2026-11-27T09:20:15Z	140485355539	failure	2026-11-27T11:48:45Z	2026-11-27T12:33:10Z
+45952161642	ef797d7940	2026-11-27T06:29:17Z	140352710449	cancelled	2026-11-27T06:46:05Z	2026-11-27T08:46:13Z
+45952161642	ef797d7940	2026-11-27T06:29:17Z	140414827332	cancelled	2026-11-27T09:19:45Z	2026-11-27T09:23:51Z
+45950922084	a7a868dd3f	2026-11-27T06:17:40Z	140350935062	cancelled	2026-11-27T06:37:49Z	2026-11-27T08:37:55Z
+45947425558	b4ebe3dcf3	2026-11-27T05:42:47Z	140341877008	cancelled	2026-11-27T06:23:43Z	2026-11-27T08:23:50Z
+45943619546	0238a79886	2026-11-27T05:04:44Z	140326151755	success	2026-11-27T05:28:06Z	2026-11-27T07:18:43Z
+45938730251	c15062b29e	2026-11-27T04:14:01Z	140314220405	cancelled	2026-11-27T04:52:41Z	2026-11-27T06:52:47Z
+45935635736	d380053b01	2026-11-27T03:41:30Z	140301006413	success	2026-11-27T04:02:27Z	2026-11-27T04:02:46Z
+45924466877	190ffb10c2	2026-11-27T01:46:19Z	140262779994	success	2026-11-27T01:47:36Z	2026-11-27T03:27:41Z
+45915954708	8890fc2bad	2026-11-27T00:18:28Z	140235597673	cancelled	2026-11-27T00:21:44Z	2026-11-27T02:21:51Z
+45912175187	7194ff84c0	2026-11-26T23:38:59Z	140223152600	cancelled	2026-11-26T23:40:28Z	2026-11-27T00:21:28Z
+45911838743	53013cc450	2026-11-26T23:35:27Z	140222080547	cancelled	2026-11-26T23:36:25Z	2026-11-26T23:40:15Z
+45907525407	fd93aa3e9b	2026-11-26T22:52:46Z	140208021146	success	2026-11-26T22:53:41Z	2026-11-26T22:54:02Z
+45838990891	46d0a521be	2026-11-26T14:26:13Z	139978198098	success	2026-11-26T14:34:12Z	2026-11-26T16:24:44Z
+45832829468	d664525864	2026-11-26T13:49:05Z	139956725596	cancelled	2026-11-26T13:57:39Z	2026-11-26T15:57:46Z
+45829522899	ac10d0d798	2026-11-26T13:28:45Z	139943096840	cancelled	2026-11-26T13:31:03Z	2026-11-26T13:56:40Z
+45829256551	97edffdb66	2026-11-26T13:27:02Z	139941883078	cancelled	2026-11-26T13:27:59Z	2026-11-26T13:30:06Z
+45806487530	1d3077736d	2026-11-26T11:00:03Z	139863585614	cancelled	2026-11-26T11:01:48Z	2026-11-26T13:01:54Z
+45806487530	1d3077736d	2026-11-26T11:00:03Z	139933906097	cancelled	2026-11-26T13:17:28Z	2026-11-26T13:28:08Z
+45784928688	e91329c2c2	2026-11-26T08:38:49Z	139789665260	failure	2026-11-26T08:39:54Z	2026-11-26T09:23:43Z
+45771211061	dbdc71faea	2026-11-26T06:52:20Z	139744455801	cancelled	2026-11-26T06:59:17Z	2026-11-26T08:39:57Z
+45762891492	8f22a3b284	2026-11-26T05:38:14Z	139717938753	failure	2026-11-26T05:42:50Z	2026-11-26T07:11:51Z
+45761128961	bdcfee6dcc	2026-11-26T05:22:08Z	139711481781	cancelled	2026-11-26T05:23:10Z	2026-11-26T05:40:23Z
+45757091434	70f410e996	2026-11-26T04:44:18Z	139699350348	cancelled	2026-11-26T04:48:34Z	2026-11-26T05:23:14Z
+45750572894	76dd8811d4	2026-11-26T03:41:59Z	139677763772	cancelled	2026-11-26T04:00:37Z	2026-11-26T04:46:08Z
+45747098166	edac5f7265	2026-11-26T03:09:33Z	139668177561	cancelled	2026-11-26T03:20:51Z	2026-11-26T05:20:58Z
+45742319408	3ee06864da	2026-11-26T02:25:28Z	139651291094	cancelled	2026-11-26T02:29:53Z	2026-11-26T03:13:43Z
+45735616361	dbdc520e86	2026-11-26T01:25:01Z	139628953223	cancelled	2026-11-26T01:33:44Z	2026-11-26T02:26:38Z
+45731887339	658fcae30b	2026-11-26T00:52:58Z	139615944107	success	2026-11-26T00:58:30Z	2026-11-26T00:58:51Z
+45706275462	d9100de781	2026-11-25T21:39:02Z	139530329195	success	2026-11-25T21:41:46Z	2026-11-25T23:33:42Z
+45702420673	91f6e91bea	2026-11-25T21:14:00Z	139516133070	cancelled	2026-11-25T21:14:53Z	2026-11-25T21:40:19Z
+45683745493	7aa6020f2a	2026-11-25T19:17:40Z	139488327453	success	2026-11-25T20:23:43Z	2026-11-25T20:24:04Z
+45666185535	91773476ed	2026-11-25T17:34:25Z	139415733451	cancelled	2026-11-25T18:21:46Z	2026-11-25T20:21:54Z
+45632212603	0e1eba2b4a	2026-11-25T14:16:12Z	139333339852	cancelled	2026-11-25T16:05:14Z	2026-11-25T18:05:20Z
+45615385751	d3d66c4040	2026-11-25T12:36:31Z	139249952579	cancelled	2026-11-25T13:50:19Z	2026-11-25T15:50:27Z
+45596992195	bb6377b4da	2026-11-25T10:38:57Z	139163853123	failure	2026-11-25T11:19:10Z	2026-11-25T12:01:37Z
+45596992195	bb6377b4da	2026-11-25T10:38:57Z	139237469394	cancelled	2026-11-25T13:36:47Z	2026-11-25T15:36:56Z
+45581667044	b4a8bbd567	2026-11-25T09:02:44Z	139100313265	failure	2026-11-25T09:16:36Z	2026-11-25T10:42:37Z
+45565356610	f52e700df1	2026-11-25T07:04:53Z	139059973769	failure	2026-11-25T07:54:27Z	2026-11-25T08:35:17Z
+45557285296	dc2b2bab31	2026-11-25T05:59:01Z	139023368921	success	2026-11-25T06:27:03Z	2026-11-25T07:52:41Z
+45549222867	7f7e05118f	2026-11-25T04:47:59Z	138988270704	success	2026-11-25T04:54:08Z	2026-11-25T06:25:14Z
+45533729403	5594a34a49	2026-11-25T02:32:52Z	138943294163	success	2026-11-25T02:54:11Z	2026-11-25T04:52:09Z
+45521312534	3210fcd733	2026-11-25T00:51:19Z	138894027885	cancelled	2026-11-25T00:52:23Z	2026-11-25T02:52:28Z
+45521312534	3210fcd733	2026-11-25T00:51:19Z	138943265699	cancelled	2026-11-25T00:52:23Z	2026-11-25T02:52:28Z
+45328796343	0f63320c96	2026-11-24T04:47:20Z	138271567175	success	2026-11-24T06:48:47Z	2026-11-24T07:54:16Z
+45328633907	8531d607f2	2026-11-24T04:45:54Z	138224518991	cancelled	2026-11-24T04:46:58Z	2026-11-24T06:47:05Z
+45116277653	97026ed8cf	2026-11-23T05:12:07Z	137500149718	success	2026-11-23T05:21:27Z	2026-11-23T06:54:20Z
+45099631369	3153a635b4	2026-11-23T02:20:22Z	137458700298	success	2026-11-23T03:02:26Z	2026-11-23T04:44:53Z
+45099631369	3153a635b4	2026-11-23T02:20:22Z	137493550639	success	2026-11-23T03:02:26Z	2026-11-23T04:44:53Z
+45089960324	24e3f37620	2026-11-23T00:38:32Z	137428468569	failure	2026-11-23T01:28:13Z	2026-11-23T02:53:18Z
+45081089522	2f4e32c2a3	2026-11-22T23:03:13Z	137391064549	success	2026-11-22T23:18:11Z	2026-11-23T00:46:54Z
+45073713982	49cb3207a9	2026-11-22T21:43:45Z	137386804672	cancelled	2026-11-22T23:07:39Z	2026-11-22T23:08:01Z
+45061825927	e3cb5c019b	2026-11-22T19:37:37Z	137350641555	success	2026-11-22T21:05:58Z	2026-11-22T22:41:31Z
+45056917140	1207ee13b0	2026-11-22T18:45:52Z	137314519619	success	2026-11-22T18:47:29Z	2026-11-22T20:36:37Z
+45054587844	8cc3fb3e35	2026-11-22T18:21:16Z	137307156403	cancelled	2026-11-22T18:22:14Z	2026-11-22T19:24:26Z
+45042052783	baa9a467ac	2026-11-22T16:07:29Z	137268686741	success	2026-11-22T16:08:23Z	2026-11-22T17:47:34Z
+45032175079	8ef450936a	2026-11-22T14:19:19Z	137238264095	success	2026-11-22T14:22:43Z	2026-11-22T16:14:20Z
+45030459451	024895cd9d	2026-11-22T14:00:38Z	137233190618	success	2026-11-22T14:03:25Z	2026-11-22T15:49:22Z
+45030438174	fc06c46c5e	2026-11-22T14:00:27Z	137233234460	success	2026-11-22T14:05:42Z	2026-11-22T15:55:19Z
+45030339057	0c69bd1bc8	2026-11-22T13:59:23Z	137232542979	success	2026-11-22T14:02:15Z	2026-11-22T15:40:26Z
+45030176439	0ff1b6ba18	2026-11-22T13:57:20Z	137232045919	success	2026-11-22T13:58:16Z	2026-11-22T15:19:58Z
+45022497072	eaaaf24e5b	2026-11-22T12:29:02Z	137208524739	cancelled	2026-11-22T12:30:03Z	2026-11-22T13:59:19Z
+45014126728	3a98735a7e	2026-11-22T10:47:22Z	137182828436	success	2026-11-22T10:48:10Z	2026-11-22T12:24:53Z
+45008290645	608c95decc	2026-11-22T09:35:28Z	137164877547	success	2026-11-22T09:36:20Z	2026-11-22T11:10:37Z
+45000430049	59b17e97ae	2026-11-22T07:55:44Z	137140720696	success	2026-11-22T08:04:14Z	2026-11-22T09:48:42Z
+44995693012	40e513eea4	2026-11-22T06:52:43Z	137126720602	success	2026-11-22T06:55:35Z	2026-11-22T08:05:59Z
+44994084345	726e5bbc32	2026-11-22T06:31:10Z	137122714092	success	2026-11-22T06:39:22Z	2026-11-22T08:23:24Z
+44992290207	2ceb62bf66	2026-11-22T06:07:05Z	137117346810	success	2026-11-22T06:22:40Z	2026-11-22T07:33:39Z
+44987309591	f88ec8f8fa	2026-11-22T04:57:53Z	137103247970	success	2026-11-22T05:15:59Z	2026-11-22T07:09:36Z
+44984095665	35c3e31cc9	2026-11-22T04:13:32Z	137092523792	success	2026-11-22T04:27:25Z	2026-11-22T06:17:49Z
+44979763523	505ed38e97	2026-11-22T03:15:08Z	137080345883	success	2026-11-22T03:37:22Z	2026-11-22T05:17:22Z
+44970308211	f269ecccb5	2026-11-22T01:11:57Z	137049045461	success	2026-11-22T01:38:40Z	2026-11-22T02:58:56Z
+44964363447	e4c929bd1c	2026-11-21T23:58:42Z	137032369322	success	2026-11-22T00:37:25Z	2026-11-22T02:18:04Z
+44957362163	4ebd430fbf	2026-11-21T22:33:28Z	137009467453	success	2026-11-21T22:47:32Z	2026-11-21T23:50:40Z
+44950829104	6fdc15354f	2026-11-21T21:18:18Z	136989307216	success	2026-11-21T21:45:44Z	2026-11-21T23:26:11Z
+44950462294	6f6a85c29c	2026-11-21T21:14:02Z	136987929669	success	2026-11-21T21:28:19Z	2026-11-21T22:31:49Z
+44949926067	35402f7817	2026-11-21T21:08:01Z	136985837041	success	2026-11-21T21:20:12Z	2026-11-21T22:38:04Z
+44947198547	80331098f4	2026-11-21T20:36:45Z	136977688843	success	2026-11-21T20:44:02Z	2026-11-21T22:00:01Z
+44938828500	63c6d1cff9	2026-11-21T19:03:09Z	136952446098	success	2026-11-21T19:14:08Z	2026-11-21T20:45:02Z
+44938741344	41e9d2724e	2026-11-21T19:02:13Z	136951493876	success	2026-11-21T19:11:36Z	2026-11-21T20:43:02Z
+44938614138	6cbe04ed31	2026-11-21T19:00:54Z	136950904139	success	2026-11-21T19:03:21Z	2026-11-21T20:36:47Z
+44922703115	a8efe1d1c2	2026-11-21T16:06:12Z	136902224829	success	2026-11-21T16:07:59Z	2026-11-21T17:38:45Z
+44913478338	e698fc8ac3	2026-11-21T14:21:07Z	136874174249	success	2026-11-21T14:21:47Z	2026-11-21T15:56:28Z
+44912297572	86859b9594	2026-11-21T14:07:34Z	136870750124	success	2026-11-21T14:08:39Z	2026-11-21T15:39:52Z
+44911122597	b486fe58fd	2026-11-21T13:53:40Z	136867174689	success	2026-11-21T13:54:39Z	2026-11-21T15:38:51Z
+44910278450	42809bec34	2026-11-21T13:43:29Z	136864595966	success	2026-11-21T13:44:14Z	2026-11-21T15:13:45Z
+44896734388	78d3b40221	2026-11-21T10:57:04Z	136826011296	cancelled	2026-11-21T11:14:30Z	2026-11-21T12:29:37Z
+44896254771	05657b6898	2026-11-21T10:50:46Z	136822627777	success	2026-11-21T10:51:43Z	2026-11-21T12:03:38Z
+44868101509	0ae95e4c9b	2026-11-21T04:51:22Z	136736442455	cancelled	2026-11-21T04:52:17Z	2026-11-21T06:07:22Z
+44826216706	053c33bcc6	2026-11-20T22:07:09Z	136601193015	cancelled	2026-11-20T22:12:20Z	2026-11-20T23:32:21Z
+44818464496	9e7abae6bb	2026-11-20T21:13:54Z	136573242974	success	2026-11-20T21:14:53Z	2026-11-20T22:16:21Z
+44813755126	6d7d52709f	2026-11-20T20:42:20Z	136559042495	cancelled	2026-11-20T20:53:46Z	2026-11-20T22:08:53Z
+44807933952	689f33e265	2026-11-20T20:03:58Z	136537134215	success	2026-11-20T20:04:50Z	2026-11-20T21:07:01Z
+44798542157	18a60ea5f6	2026-11-20T19:03:22Z	136504897867	success	2026-11-20T19:04:29Z	2026-11-20T20:17:46Z
+44677469341	698eeeb2ab	2026-11-20T04:54:16Z	136092951960	cancelled	2026-11-20T04:55:17Z	2026-11-20T06:10:23Z
+44677326348	464252a8b3	2026-11-20T04:52:57Z	136092501247	cancelled	2026-11-20T04:54:00Z	2026-11-20T06:09:06Z
+44575343386	9d65fe80b0	2026-11-19T17:16:13Z	135754929799	cancelled	2026-11-19T17:49:59Z	2026-11-19T19:05:07Z
+44567897866	e893cd3d1e	2026-11-19T16:35:56Z	135716032588	success	2026-11-19T16:47:13Z	2026-11-19T17:49:15Z
+44536809364	e83a2c919f	2026-11-19T13:46:34Z	135633789143	cancelled	2026-11-19T14:51:11Z	2026-11-19T16:06:16Z
+44534846520	6dc4cd18e4	2026-11-19T13:34:44Z	135606392532	cancelled	2026-11-19T14:21:57Z	2026-11-19T15:37:04Z
+44533503156	e4a6cc6041	2026-11-19T13:26:41Z	135593266129	cancelled	2026-11-19T13:42:01Z	2026-11-19T14:57:06Z
+44533369540	e8b26f371b	2026-11-19T13:25:53Z	135593191494	cancelled	2026-11-19T13:31:44Z	2026-11-19T14:46:50Z
+44532939735	b36742b17b	2026-11-19T13:23:18Z	135591444598	cancelled	2026-11-19T13:26:39Z	2026-11-19T14:41:46Z
+44532235137	a67e50e4b0	2026-11-19T13:19:00Z	135588811010	success	2026-11-19T13:19:57Z	2026-11-19T14:33:14Z
+44501970677	cb8edb65a5	2026-11-19T10:02:52Z	135486105299	cancelled	2026-11-19T10:10:42Z	2026-11-19T11:25:47Z
+44499713938	1850e2e0da	2026-11-19T09:47:58Z	135476486726	success	2026-11-19T09:49:02Z	2026-11-19T10:58:08Z
+44474729461	99436a082c	2026-11-19T06:47:17Z	135403195475	cancelled	2026-11-19T07:35:18Z	2026-11-19T08:50:25Z
+44473593868	9aa29bd523	2026-11-19T06:38:05Z	135399649066	success	2026-11-19T07:27:25Z	2026-11-19T08:36:01Z
+44473346753	5dd66fd994	2026-11-19T06:36:02Z	135389239295	cancelled	2026-11-19T07:06:00Z	2026-11-19T08:21:06Z
+44467702267	8ab5dc566f	2026-11-19T05:48:39Z	135369698817	cancelled	2026-11-19T05:49:38Z	2026-11-19T07:04:43Z
+44463870629	fe6f06c337	2026-11-19T05:15:11Z	135357215318	cancelled	2026-11-19T05:16:10Z	2026-11-19T06:31:15Z
+44451107719	7ae05284d5	2026-11-19T03:23:37Z	135315282773	cancelled	2026-11-19T03:25:21Z	2026-11-19T04:40:26Z
+44451018103	cccff0fcad	2026-11-19T03:22:51Z	135314988102	success	2026-11-19T03:23:42Z	2026-11-19T04:24:00Z
+44450854548	f64ff8e12e	2026-11-19T03:21:25Z	135314478727	cancelled	2026-11-19T03:22:24Z	2026-11-19T04:37:29Z
+44450705536	8fa10e00ce	2026-11-19T03:20:11Z	135314006292	success	2026-11-19T03:21:09Z	2026-11-19T04:32:07Z
+44440474889	ed7025dc00	2026-11-19T01:55:11Z	135280012289	success	2026-11-19T01:55:52Z	2026-11-19T02:52:52Z
+44408012370	1723f9fdc9	2026-11-18T22:04:50Z	135169523434	success	2026-11-18T22:08:46Z	2026-11-18T23:17:50Z
+44398362437	fd847a550c	2026-11-18T21:08:37Z	135135250847	success	2026-11-18T21:23:40Z	2026-11-18T22:37:51Z
+44397482317	412ada3942	2026-11-18T21:03:35Z	135132379148	cancelled	2026-11-18T21:16:24Z	2026-11-18T22:31:29Z
+44396653830	5bc69f9b94	2026-11-18T20:58:50Z	135131703820	success	2026-11-18T21:10:17Z	2026-11-18T22:08:55Z
+44379511133	107988b792	2026-11-18T19:20:42Z	135075461626	success	2026-11-18T19:47:32Z	2026-11-18T21:01:01Z
+44376029560	e563cd08e0	2026-11-18T19:01:32Z	135073297360	success	2026-11-18T19:35:52Z	2026-11-18T20:46:11Z
+44375604317	dd55c76c6b	2026-11-18T18:59:14Z	135066648616	success	2026-11-18T19:29:14Z	2026-11-18T20:41:48Z
+44375269771	199de0d83a	2026-11-18T18:57:18Z	135060268643	cancelled	2026-11-18T19:11:11Z	2026-11-18T20:26:16Z
+44338768895	8751943e17	2026-11-18T15:42:41Z	134927121807	cancelled	2026-11-18T15:54:18Z	2026-11-18T17:09:24Z
+44330454951	9fe63d00b5	2026-11-18T14:59:47Z	134893984648	success	2026-11-18T15:01:07Z	2026-11-18T16:11:40Z
+44312877147	ae0ed64af8	2026-11-18T13:21:26Z	134831799445	cancelled	2026-11-18T13:22:30Z	2026-11-18T14:37:37Z
+44310925563	7938522854	2026-11-18T13:09:56Z	134824986840	success	2026-11-18T13:10:44Z	2026-11-18T14:21:20Z
+44310530800	5df043418e	2026-11-18T13:07:31Z	134823756796	success	2026-11-18T13:08:36Z	2026-11-18T14:22:02Z
+44309809029	f3c615e78a	2026-11-18T13:03:12Z	134821162894	success	2026-11-18T13:04:04Z	2026-11-18T14:18:27Z
+44295573977	bc658f9ded	2026-11-18T11:32:12Z	134772059045	success	2026-11-18T11:33:08Z	2026-11-18T12:43:26Z
+44270644677	f567988b51	2026-11-18T08:51:49Z	134686440431	cancelled	2026-11-18T08:52:36Z	2026-11-18T10:07:41Z
+44253992424	83b9012d61	2026-11-18T06:47:51Z	134631581537	cancelled	2026-11-18T06:48:55Z	2026-11-18T08:04:03Z
+44242125570	7c2f4c30ca	2026-11-18T05:08:26Z	134592553494	cancelled	2026-11-18T05:09:13Z	2026-11-18T06:24:19Z
+44236532115	2c59b3d916	2026-11-18T04:19:32Z	134574194298	cancelled	2026-11-18T04:20:21Z	2026-11-18T05:35:29Z
+44233133356	3f7f29e778	2026-11-18T03:49:53Z	134563085828	success	2026-11-18T03:50:48Z	2026-11-18T04:45:55Z
+44218274004	99a4010e47	2026-11-18T01:45:51Z	134513773395	cancelled	2026-11-18T01:46:37Z	2026-11-18T03:01:44Z
+44218274004	99a4010e47	2026-11-18T01:45:51Z	134548865219	cancelled	2026-11-18T03:13:51Z	2026-11-18T04:28:56Z
+44217738249	3d26517176	2026-11-18T01:41:34Z	134511987436	cancelled	2026-11-18T01:42:22Z	2026-11-18T02:57:29Z
+44210956377	7ae657e0e2	2026-11-18T00:49:26Z	134489314883	success	2026-11-18T00:50:28Z	2026-11-18T02:02:39Z
+44203289417	76bbf63744	2026-11-17T23:53:45Z	134463078951	success	2026-11-17T23:54:40Z	2026-11-18T01:04:11Z
+44194596976	1da13aafb7	2026-11-17T22:54:56Z	134433038393	success	2026-11-17T22:55:53Z	2026-11-18T00:02:36Z
+44186298910	332da69b74	2026-11-17T22:04:06Z	134404125087	cancelled	2026-11-17T22:05:01Z	2026-11-17T23:20:07Z
+44184909836	29fbdf5d4a	2026-11-17T21:55:55Z	134399205406	success	2026-11-17T21:56:47Z	2026-11-17T22:50:34Z
+44170494632	e3c75934c2	2026-11-17T20:33:10Z	134348448104	cancelled	2026-11-17T20:34:43Z	2026-11-17T21:49:50Z
+44165002079	a1d0b4171b	2026-11-17T20:02:19Z	134329014414	cancelled	2026-11-17T20:03:06Z	2026-11-17T21:18:12Z
+44157556680	91674d15cd	2026-11-17T19:20:40Z	134302870050	cancelled	2026-11-17T19:21:40Z	2026-11-17T20:36:45Z
+44154112444	8e76c192d2	2026-11-17T19:01:34Z	134290480585	success	2026-11-17T19:02:16Z	2026-11-17T20:12:31Z
+44148490762	b6e52b0598	2026-11-17T18:30:01Z	134270537265	cancelled	2026-11-17T18:30:50Z	2026-11-17T19:45:56Z
+44108964938	5e2ef89b4e	2026-11-17T14:58:19Z	134129658274	cancelled	2026-11-17T14:59:22Z	2026-11-17T16:14:29Z
+44091527160	33b1e089bc	2026-11-17T13:19:09Z	134068121577	cancelled	2026-11-17T13:20:08Z	2026-11-17T14:35:15Z
+44088882843	61512232c4	2026-11-17T13:03:06Z	134058966545	success	2026-11-17T13:04:00Z	2026-11-17T14:09:28Z
+44048908427	8f39313a44	2026-11-17T08:41:36Z	133921894329	success	2026-11-17T08:42:35Z	2026-11-17T09:53:42Z
+44046785388	fc9e24c089	2026-11-17T08:26:45Z	133914746592	cancelled	2026-11-17T08:27:41Z	2026-11-17T09:42:48Z
+44035549469	174e78cebf	2026-11-17T07:01:45Z	133877731474	cancelled	2026-11-17T07:02:32Z	2026-11-17T08:17:38Z
+44032224336	69053da4f9	2026-11-17T06:34:33Z	133866928565	cancelled	2026-11-17T06:35:21Z	2026-11-17T07:50:26Z
+44028912958	2908d72b16	2026-11-17T06:07:42Z	133856638106	success	2026-11-17T06:09:49Z	2026-11-17T07:14:42Z
+44028757724	30991a6b0d	2026-11-17T06:06:23Z	133855651189	success	2026-11-17T06:07:18Z	2026-11-17T07:00:43Z
+44025552848	ce382be705	2026-11-17T05:38:46Z	133845667254	success	2026-11-17T05:41:42Z	2026-11-17T06:43:40Z
+44025120098	b8a8e798c7	2026-11-17T05:35:00Z	133844366211	success	2026-11-17T05:40:21Z	2026-11-17T06:53:01Z
+44023860346	a57433c661	2026-11-17T05:24:12Z	133839954639	cancelled	2026-11-17T05:26:31Z	2026-11-17T06:41:38Z
+44022334344	ada9da5c7b	2026-11-17T05:11:31Z	133834687182	cancelled	2026-11-17T05:12:09Z	2026-11-17T06:27:16Z
+44020680443	d218fa6ce0	2026-11-17T04:57:21Z	133829463039	success	2026-11-17T04:58:25Z	2026-11-17T05:52:27Z
+44020544335	ef22d0e6c8	2026-11-17T04:56:07Z	133828986067	success	2026-11-17T04:56:54Z	2026-11-17T05:49:48Z
+44020297511	1fd0a1bb33	2026-11-17T04:53:51Z	133828238648	success	2026-11-17T04:54:49Z	2026-11-17T06:01:44Z
+44011439501	4ecca4cc58	2026-11-17T03:36:49Z	133799884596	cancelled	2026-11-17T03:43:21Z	2026-11-17T04:58:26Z
+44009325224	513fbcd2c9	2026-11-17T03:18:59Z	133794151846	cancelled	2026-11-17T03:25:00Z	2026-11-17T04:40:06Z
+44008873486	4b6b576e0e	2026-11-17T03:15:14Z	133791720823	success	2026-11-17T03:22:24Z	2026-11-17T04:14:46Z
+43987459885	38bf516bdd	2026-11-17T00:25:10Z	133732070506	success	2026-11-17T01:08:23Z	2026-11-17T02:02:09Z
+43984926187	2d7161a4b7	2026-11-17T00:06:40Z	133714971512	success	2026-11-17T00:25:35Z	2026-11-17T01:27:44Z
+43982154618	54cb721164	2026-11-16T23:46:29Z	133704434447	cancelled	2026-11-17T00:14:08Z	2026-11-17T01:29:15Z
+43979592529	5854e4f69e	2026-11-16T23:28:34Z	133700012106	cancelled	2026-11-17T00:02:10Z	2026-11-17T01:17:16Z
+43975862307	c82f014a63	2026-11-16T23:03:40Z	133681935530	success	2026-11-16T23:13:56Z	2026-11-17T00:21:43Z
+43975245098	00d31aec24	2026-11-16T22:59:44Z	133677904481	success	2026-11-16T23:06:01Z	2026-11-17T00:07:08Z
+43973536148	b425502da8	2026-11-16T22:48:26Z	133671916589	success	2026-11-16T22:49:09Z	2026-11-16T23:56:02Z
+43973341545	919321e2bb	2026-11-16T22:47:11Z	133671362547	cancelled	2026-11-16T22:48:28Z	2026-11-17T00:03:33Z
+43972793427	cc2a14d02e	2026-11-16T22:43:38Z	133669480674	success	2026-11-16T22:44:35Z	2026-11-16T23:47:22Z
+43962082088	b98c78e0f6	2026-11-16T21:38:12Z	133632258547	cancelled	2026-11-16T21:38:59Z	2026-11-16T22:54:06Z
+43954271812	b08346b222	2026-11-16T20:52:35Z	133605055778	success	2026-11-16T20:53:31Z	2026-11-16T21:57:01Z
+43935652830	92d38ecb64	2026-11-16T19:05:27Z	133544943366	success	2026-11-16T19:36:34Z	2026-11-16T20:45:18Z
+43935253226	2c84a85c8c	2026-11-16T19:03:12Z	133542631606	success	2026-11-16T19:14:11Z	2026-11-16T20:20:43Z
+43930367596	ef6363d5f2	2026-11-16T18:35:10Z	133522733359	success	2026-11-16T18:42:53Z	2026-11-16T19:31:55Z
+43927221497	95e81782ff	2026-11-16T18:17:13Z	133511714656	cancelled	2026-11-16T18:28:20Z	2026-11-16T18:53:53Z
+43924398283	30f9caac90	2026-11-16T18:01:10Z	133500477235	cancelled	2026-11-16T18:04:14Z	2026-11-16T18:53:56Z
+43922188465	2c911234e1	2026-11-16T17:48:16Z	133497295530	cancelled	2026-11-16T17:57:09Z	2026-11-16T17:58:10Z
+43900853325	6f422812d5	2026-11-16T15:50:51Z	133417635466	cancelled	2026-11-16T15:53:27Z	2026-11-16T17:08:34Z
+43884631892	e352724335	2026-11-16T14:20:07Z	133359880728	cancelled	2026-11-16T14:21:06Z	2026-11-16T15:36:12Z
+43873147413	367c3b9cac	2026-11-16T13:09:48Z	133319645411	success	2026-11-16T13:10:34Z	2026-11-16T14:04:37Z
+43840067551	030a4d377f	2026-11-16T09:28:33Z	133206610557	success	2026-11-16T09:29:23Z	2026-11-16T10:32:51Z
+43839632654	b107103f70	2026-11-16T09:25:39Z	133205152284	success	2026-11-16T09:26:28Z	2026-11-16T10:39:32Z
+43828769147	b94425b94f	2026-11-16T08:07:42Z	133169041110	success	2026-11-16T08:08:31Z	2026-11-16T09:13:57Z
+43826727614	31255c3289	2026-11-16T07:51:15Z	133162504260	success	2026-11-16T07:52:04Z	2026-11-16T08:57:04Z
+43825620137	1f7c59ebc4	2026-11-16T07:41:50Z	133158996698	success	2026-11-16T07:42:48Z	2026-11-16T08:45:17Z
+43820060565	f1520e3539	2026-11-16T06:54:55Z	133141468894	success	2026-11-16T06:57:02Z	2026-11-16T07:46:21Z
+43817837426	6d55bf6fd1	2026-11-16T06:35:52Z	133134865046	success	2026-11-16T06:41:33Z	2026-11-16T07:55:06Z
+43814848843	4ce615b5e6	2026-11-16T06:09:30Z	133124704625	success	2026-11-16T06:11:17Z	2026-11-16T07:04:14Z
+43814535001	315dda8f62	2026-11-16T06:06:31Z	133123703782	success	2026-11-16T06:08:14Z	2026-11-16T06:57:45Z
+43810117102	f9b680fee4	2026-11-16T05:25:21Z	133111811686	success	2026-11-16T05:37:04Z	2026-11-16T06:36:16Z
+43809428379	824a016f75	2026-11-16T05:19:01Z	133109392571	success	2026-11-16T05:27:19Z	2026-11-16T06:33:28Z
+43806342623	d4968fe08b	2026-11-16T04:49:04Z	133098265141	success	2026-11-16T05:02:03Z	2026-11-16T06:06:38Z
+43805605815	6e84abe0ec	2026-11-16T04:41:28Z	133098026034	success	2026-11-16T04:52:56Z	2026-11-16T05:55:51Z
+43803542687	5aaf9c112f	2026-11-16T04:20:45Z	133089331231	success	2026-11-16T04:23:33Z	2026-11-16T05:10:10Z
+43803432507	d93bd44135	2026-11-16T04:19:43Z	133088904501	cancelled	2026-11-16T04:20:30Z	2026-11-16T05:35:36Z
+43803303049	40bf3115c0	2026-11-16T04:18:29Z	133088537767	success	2026-11-16T04:19:22Z	2026-11-16T05:22:42Z
+43803102945	56ce2f695b	2026-11-16T04:16:35Z	133087838107	cancelled	2026-11-16T04:17:13Z	2026-11-16T05:32:18Z
+43789546071	6aa7ddc712	2026-11-16T02:00:37Z	133044896880	success	2026-11-16T02:02:55Z	2026-11-16T02:56:15Z
+43789422167	62f6bb2006	2026-11-16T01:59:21Z	133044457669	success	2026-11-16T02:00:36Z	2026-11-16T03:07:04Z
+43789212009	07d771a2c1	2026-11-16T01:57:02Z	133043742516	cancelled	2026-11-16T01:57:38Z	2026-11-16T03:12:45Z
+43783342305	47f0f18a7e	2026-11-16T00:56:52Z	133025586425	success	2026-11-16T00:58:12Z	2026-11-16T02:02:46Z
+43779308971	e30408f788	2026-11-16T00:15:42Z	133012918005	success	2026-11-16T00:16:36Z	2026-11-16T01:21:47Z
+43774717279	921214bf42	2026-11-15T23:25:26Z	132998621389	cancelled	2026-11-15T23:28:18Z	2026-11-16T00:43:24Z
+43769901844	5825e1346c	2026-11-15T22:32:58Z	132983524588	success	2026-11-15T22:34:01Z	2026-11-15T23:35:24Z
+43769778076	f7ead6bb1f	2026-11-15T22:31:39Z	132983104213	success	2026-11-15T22:32:32Z	2026-11-15T23:36:19Z
+43768957012	2104e34d86	2026-11-15T22:22:42Z	132980516612	cancelled	2026-11-15T22:23:29Z	2026-11-15T23:38:34Z
+43764844455	31117b1029	2026-11-15T21:39:00Z	132967752861	success	2026-11-15T21:39:52Z	2026-11-15T22:44:15Z
+43763989411	cb19070965	2026-11-15T21:29:50Z	132965139537	success	2026-11-15T21:30:43Z	2026-11-15T22:18:28Z
+43762321985	ebe83a1b82	2026-11-15T21:11:45Z	132959807703	success	2026-11-15T21:12:23Z	2026-11-15T21:59:21Z
+43755171311	98847b99d7	2026-11-15T19:56:07Z	132937848437	success	2026-11-15T19:58:10Z	2026-11-15T20:45:36Z
+43754733035	511cf165f7	2026-11-15T19:51:17Z	132936388212	success	2026-11-15T19:53:00Z	2026-11-15T20:52:47Z
+43753251450	e75ad291ff	2026-11-15T19:35:11Z	132931822617	cancelled	2026-11-15T19:35:48Z	2026-11-15T20:50:53Z
+43744546894	66865be375	2026-11-15T18:03:22Z	132905064814	success	2026-11-15T18:04:09Z	2026-11-15T19:04:08Z
+43741911544	755b7f5767	2026-11-15T17:34:53Z	132896968093	success	2026-11-15T17:35:47Z	2026-11-15T18:48:22Z
+43733946364	e0ad8b2bd3	2026-11-15T16:10:13Z	132872507770	cancelled	2026-11-15T16:11:01Z	2026-11-15T17:26:07Z
+43730716444	b880dc914f	2026-11-15T15:35:17Z	132862547382	success	2026-11-15T15:36:13Z	2026-11-15T16:48:45Z
+43730325600	2e650a1e92	2026-11-15T15:31:12Z	132861319588	success	2026-11-15T15:31:56Z	2026-11-15T16:33:41Z
+43726315630	646352ff13	2026-11-15T14:48:00Z	132849252186	success	2026-11-15T14:52:23Z	2026-11-15T15:56:23Z
+43725314631	57fd742ea9	2026-11-15T14:36:52Z	132846040546	success	2026-11-15T14:37:35Z	2026-11-15T15:30:28Z
+43716462808	b3831ff64e	2026-11-15T12:57:27Z	132819146806	success	2026-11-15T12:58:13Z	2026-11-15T14:03:11Z
+43705258717	26dbf7c43e	2026-11-15T10:40:59Z	132785074301	success	2026-11-15T10:42:02Z	2026-11-15T11:41:44Z
+43695566176	a39627da59	2026-11-15T08:40:01Z	132755397821	success	2026-11-15T08:40:50Z	2026-11-15T09:46:39Z
+43691296618	b046b22d6e	2026-11-15T07:44:42Z	132742498700	success	2026-11-15T07:45:30Z	2026-11-15T08:58:53Z
+43685970687	60aefaf7b0	2026-11-15T06:33:18Z	132726569567	success	2026-11-15T06:34:04Z	2026-11-15T07:34:03Z
+43685037465	dc46b1222f	2026-11-15T06:21:09Z	132723811951	success	2026-11-15T06:21:58Z	2026-11-15T07:28:24Z
+43684660288	dd62a612a2	2026-11-15T06:16:07Z	132722609804	success	2026-11-15T06:16:44Z	2026-11-15T07:28:51Z
+43680834184	13cbe48de4	2026-11-15T05:22:53Z	132711194195	success	2026-11-15T05:25:29Z	2026-11-15T06:27:38Z
+43679574156	ef7e953e4d	2026-11-15T05:05:41Z	132707161916	success	2026-11-15T05:06:18Z	2026-11-15T06:09:27Z
+43678528951	2d0b1c7594	2026-11-15T04:50:58Z	132704036239	success	2026-11-15T04:51:45Z	2026-11-15T05:56:07Z
+43675609284	946eb6d255	2026-11-15T04:10:45Z	132695944230	success	2026-11-15T04:16:24Z	2026-11-15T05:20:21Z
diff --git a/dev/audit/rca/r11-codeql-cap/p1_null20.out b/dev/audit/rca/r11-codeql-cap/p1_null20.out
new file mode 100644
index 0000000000..0ced94cb8e
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/p1_null20.out
@@ -0,0 +1,2 @@
+FIRE bf747c89da 2026-11-30T07:27:01+01:00 Merge pull request #3966 from tvofi/fix/r11-hotfix-codeql-python-hang
+P1 fires on 1 of 17 merges in origin/main~20..origin/main
diff --git a/dev/audit/rca/r11-codeql-cap/p1_shadow.out b/dev/audit/rca/r11-codeql-cap/p1_shadow.out
new file mode 100644
index 0000000000..4c516e0ce5
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/p1_shadow.out
@@ -0,0 +1,5 @@
+FIRE bf747c89da 2026-11-30T07:27:01+01:00 Merge pull request #3966 from tvofi/fix/r11-hotfix-codeql-python-hang
+FIRE 6a58ba5cb3 2026-11-25T10:41:29+01:00 Merge pull request #3888 from tvofi/fix/ci-3885-nonprod-scope-pr
+FIRE 42809bec34 2026-11-21T14:43:25+01:00 Merge pull request #3828 from tvofi/fix/fix-codeql-perms
+FIRE 61afd4f2db 2026-11-11T20:35:06+01:00 Merge pull request #3467 from tvofi/fix/r10-codeql-pr-paths
+P1 fires on 4 of 416 merges in 6cc15e9b8f53b5393bb4ed7297bfc12747d6e2f6..origin/main
diff --git a/dev/audit/rca/r11-codeql-cap/p1_shadow.py b/dev/audit/rca/r11-codeql-cap/p1_shadow.py
new file mode 100644
index 0000000000..886a26e938
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/p1_shadow.py
@@ -0,0 +1,37 @@
+#!/usr/bin/env python3
+"""P1 shadow: which merged pull requests would have run their python CodeQL
+leg on main's path set.
+
+Usage: python3 -I p1_shadow.py BASE HEAD
+Walks the first-parent merges of BASE..HEAD in the current repository and,
+per merge, the files its second parent brought (git diff M^1...M^2). P1
+fires when that set touches .github/workflows/codeql.yml, the file that
+holds the python leg's cap and paths-ignore lists. Prints one line per
+merge it fires on, then the count over all merges in the range, so the
+quiet side (the null control) is the difference.
+"""
+import subprocess
+import sys
+
+TRIGGER = ".github/workflows/codeql.yml"
+
+
+def git(*args):
+    return subprocess.run(["git", *args], check=True, capture_output=True,
+                          text=True).stdout
+
+
+def main(base, head):
+    merges = git("rev-list", "--first-parent", "--merges",
+                 f"{base}..{head}").split()
+    fired = 0
+    for m in merges:
+        files = git("diff", "--name-only", f"{m}^1...{m}^2").split()
+        if TRIGGER in files:
+            fired += 1
+            print("FIRE", git("log", "-1", "--format=%h %cI %s", m).strip())
+    print(f"P1 fires on {fired} of {len(merges)} merges in {base}..{head}")
+
+
+if __name__ == "__main__":
+    main(sys.argv[1], sys.argv[2])
diff --git a/dev/audit/rca/r11-codeql-cap/phases.out b/dev/audit/rca/r11-codeql-cap/phases.out
new file mode 100644
index 0000000000..b2dec425bb
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/phases.out
@@ -0,0 +1,19 @@
+log	start	features_s	extract_min	queries_at_min	done	q6_at_min	last_done_at_min	end
+139978198098.log	2026-11-26T14:34:13	1882	32.1	32.8	52/52	33.4	110.1	end@110.5
+140314220405.log	2026-11-27T04:52:42	3258	54.5	55.5	6/52	56.3	56.3	canceled@120.0
+140326151755.log	2026-11-27T05:28:07	2196	36.9	37.8	52/52	38.5	110.1	end@110.5
+140341877008.log	2026-11-27T06:23:44	2920	50.7	51.7	6/52	52.6	52.6	canceled@120.0
+140594767216.log	2026-11-27T15:28:35	2294	39.9	40.9	6/52	41.6	41.6	canceled@120.0
+140636018010.log	2026-11-27T17:02:00	2434	40.8	42.2	52/52	42.9	102.7	end@103.3
+140915455526.log	2026-11-28T08:07:35	3345	56.8	57.8	6/52	58.6	58.6	canceled@120.0
+141012481850.log	2026-11-28T14:41:21	2889	48.2	49.0	6/52	49.7	49.7	canceled@120.0
+141046931793.log	2026-11-28T16:48:18	3091	52.4	53.5	6/52	54.4	54.4	canceled@120.0
+141087910754.log	2026-11-28T19:15:46	2029	33.9	34.6	52/52	35.2	116.8	end@117.2
+141317323697.log	2026-11-29T10:45:51	2380	41.0	41.9	6/52	42.6	42.6	canceled@104.6
+141324298875.log	2026-11-29T11:23:45	2500	43.3	44.2	6/52	44.9	44.9	canceled@120.0
+141380292213.log	2026-11-29T14:36:41	2565	44.3	45.3	6/52	46.0	46.0	canceled@120.0
+141437434117.log	2026-11-29T17:52:14	3178	54.6	55.6	6/52	56.5	56.5	canceled@120.0
+141567834523.log	2026-11-30T01:10:51	2611	44.0	45.0	6/52	45.8	45.8	canceled@120.0
+141716422850.log	2026-11-30T08:40:11	3251	55.7	56.7	6/52	57.6	57.6	canceled@165.0
+141716591608.log	2026-11-30T08:41:22	3299	55.7	56.6	6/52	57.4	57.4	canceled@165.0
+141720450998.log	2026-11-30T08:45:33	3197	55.0	55.9	6/52	56.6	56.6	canceled@165.0
diff --git a/dev/audit/rca/r11-codeql-cap/phases.py b/dev/audit/rca/r11-codeql-cap/phases.py
new file mode 100644
index 0000000000..9b022547f7
--- /dev/null
+++ b/dev/audit/rca/r11-codeql-cap/phases.py
@@ -0,0 +1,82 @@
+#!/usr/bin/env python3
+"""Phase timings of one or more CodeQL `Analyze (python)` job logs.
+
+Usage: python3 -I phases.py LOG...
+A log is `gh api --allow-escape-sequences repos/<repo>/actions/jobs/<id>/logs`.
+
+Per log: job start, features.py extraction seconds, the extractor's whole
+span (first to last `Extracted file`), run-queries start, the number of
+`[k/52 ...] Evaluation done` lines and the minute of the 6th and the last,
+and how the job ended (`canceled` or the last line), all in minutes from the
+job's first line.
+"""
+import re
+import sys
+from datetime import datetime
+
+TS = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\.\d+Z ")
+EXTRACTED = re.compile(r"Extracted file (\S+) in (\d+)ms")
+DONE = re.compile(r"\[(\d+)/(\d+) eval [^\]]*\] Evaluation done")
+
+
+def ts(line):
+    m = TS.match(line)
+    return datetime.fromisoformat(m.group(1)) if m else None
+
+
+def phases(path):
+    first = last = None
+    feat_ms = None
+    ext_first = ext_last = None
+    rq = None
+    done = []
+    canceled = None
+    with open(path, encoding="utf-8", errors="replace") as fh:
+        for line in fh:
+            t = ts(line)
+            if t is None:
+                continue
+            first = first or t
+            last = t
+            m = EXTRACTED.search(line)
+            if m:
+                ext_first = ext_first or t
+                ext_last = t
+                if m.group(1).endswith("/tests/features.py"):
+                    feat_ms = int(m.group(2))
+            if rq is None and "codeql database run-queries" in line:
+                rq = t
+            m = DONE.search(line)
+            if m:
+                done.append((int(m.group(1)), int(m.group(2)), t))
+            if "The operation was canceled" in line:
+                canceled = t
+
+    def mins(t):
+        return "-" if t is None else f"{(t - first).total_seconds() / 60:.1f}"
+
+    sixth = next((t for k, _, t in done if k == 6), None)
+    total = done[0][1] if done else 0
+    return {
+        "log": path.rsplit("/", 1)[-1],
+        "start": first.isoformat(),
+        "features_s": "-" if feat_ms is None else f"{feat_ms / 1000:.0f}",
+        "extract_min": "-" if ext_first is None else f"{(ext_last - ext_first).total_seconds() / 60:.1f}",
+        "queries_at_min": mins(rq),
+        "done": f"{len(done)}/{total}",
+        "q6_at_min": mins(sixth),
+        "last_done_at_min": mins(done[-1][2] if done else None),
+        "end": ("canceled@" + mins(canceled)) if canceled else ("end@" + mins(last)),
+    }
+
+
+def main(argv):
+    rows = [phases(p) for p in argv]
+    keys = list(rows[0])
+    print("\t".join(keys))
+    for r in rows:
+        print("\t".join(r[k] for k in keys))
+
+
+if __name__ == "__main__":
+    main(sys.argv[1:])
diff --git a/dev/programme/delivery/3982.md b/dev/programme/delivery/3982.md
new file mode 100644
index 0000000000..b96d4df77b
--- /dev/null
+++ b/dev/programme/delivery/3982.md
@@ -0,0 +1 @@
+- [#3982](https://github.com/tvofi/heatpump_optimizer/pull/3982) — **open**, RCA: CodeQL python cap raise unmeasured against main's configuration (-)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
