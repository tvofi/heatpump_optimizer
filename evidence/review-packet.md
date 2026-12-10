# Review packet #4212
head: 8b76c243e97affc01ae95c95bc593ba0ea444e18
base: 44bcd608243a2333aecde2f6be61460c67f2bc58

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=148796912392 success
arch-score / arch-score id=148796046125 success
budget-raise-gate / budget-raise-gate id=148796046206 success
cancel-superseded id=148794811514 success
codeql id=148796045204 skipped
codeql / Analyze (actions) id=148796046050 success
codeql / Analyze (javascript-typescript) id=148796046135 success
codeql / Analyze (python) id=148796046020 success
gate id=148798175196 failure
governance id=148796046085 skipped
governance / env-matrix id=148796045962 in_progress
governance / instrument-self-tests id=148796045988 in_progress
governance / policy-docs id=148796046082 success
governance / record id=148796047676 skipped
governance / wave-script id=148796046028 failure
hassfest id=148796046643 skipped
hassfest / hassfest id=148796045881 success
kernel-points id=148796047528 skipped
pr-contract id=148798176889 skipped
prelude id=148794812130 success
sweep-self id=148799266404 skipped
tests id=148796045957 skipped
tests / arch-instrument id=148798788461 queued
tests / briefs id=148796046069 in_progress
tests / browser id=148798788604 queued
tests / closure-scope id=148796046124 success
tests / closures id=148798788486 in_progress
tests / coverage id=148798788348 in_progress
tests / fast (3.14, 1/2) id=148798788337 in_progress
tests / fast (3.14, 2/2) id=148798788504 queued
tests / mutation id=148796045929 success
tests / mutation-autofix id=148798083842 skipped
tests / mutation-pins id=148798083073 skipped
tests / nightly-ha id=148798790652 skipped
tests / nightly-status id=148796046118 failure
tests / replay id=148798791200 skipped
tests / typing id=148798788332 success
validate id=148796046364 skipped
validate / validate-hacs id=148796045920 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4212's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `gate` is not named in ## Red checks
red-unanswered: concluded red check `governance / wave-script` is not named in ## Red checks
required-red: required context `gate` concluded failure at 8b76c243e97affc01ae95c95bc593ba0ea444e18 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4212's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 148796045988: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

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
index 17d03b5e5d..d0461d8dd3 100644
--- a/dev/audit/config/bugclasses.json
+++ b/dev/audit/config/bugclasses.json
@@ -5351,6 +5351,22 @@
         "dev/audit/rca/R11-RCA-SELFTEST-TABLE-DRIFT.md"
       ]
     },
+    "instrument-selftest-main-red": {
+      "class": "R11-SELFTEST-LIVE-CAP-RACE",
+      "level": "class",
+      "subject": "instrument-self-tests red on main and every open pull request: a D5 seat's text units, a sum two merges each fit, passed ledger.max_units (8 instances 2026-11-26..12-09, 2 on main)",
+      "trigger": "owner order 2026-12-09: recurring main red on instrument-self-tests owes an RCA and a permanent countermeasure",
+      "date": "2026-12-10",
+      "status": "proposed",
+      "parts_missing": [],
+      "process_state": "(c) every pull request ran the steps and they passed; a per-head run cannot measure a sum over the merge of two heads",
+      "countermeasure": "elimination: check_scopes.py --self-test reads hermetic caps and pins the cap at its boundary; owner_only_channel.py's SCOPES arm lifts the caps; the committed cap is read at the round's baseline only",
+      "landed": null,
+      "in_tree_home": "dev/audit/rca/instrument-selftest-main-red.md",
+      "doc": [
+        "dev/audit/rca/instrument-selftest-main-red.md"
+      ]
+    },
     "R10-RCA-FEATURES-WEEKEND-CLOCK": {
       "class": null,
       "level": "instance-or-process",
@@ -6853,6 +6869,46 @@
       "class_rca_on_record": true
     }
   },
+  "R11-SELFTEST-LIVE-CAP-RACE": {
+    "kind": "instrument",
+    "mechanism": "A per-pull-request self-test asserts a sum over the tree against a committed cap: check_scopes.py --self-test's live arms and owner_only_channel.py's SCOPES arm refused the live scopes whenever a D5 seat's text_ledger units passed ledger.max_units, so two pull requests each inside the headroom merged over it (#4146 +10 and #4197 +6 on 4490 of 4500) and main and every later head went red on a breach no diff introduced",
+    "rounds": [],
+    "instances": [],
+    "per_round": {},
+    "total": 0,
+    "max_per_round": 0,
+    "detector": "python3 -I tools/audit/check_scopes.py --repo <checkout> --ref <baseline>: `over ledger.max_units N: <seat> holds M units`, run by .claude/workflows/audit-find.js Prepare at the round's baseline",
+    "detector_idea": null,
+    "barrier": "tools/audit/check_scopes.py --self-test reads hermetic_caps (each ledger cap its dimension's largest seat at the tree plus one) and pins the cap at its boundary instead; dev/audit/harnesses/owner_only_channel.py's SCOPES arm lifts the caps it does not test; the committed cap is read only by the default invocation at the round's baseline",
+    "status": "barriered",
+    "nearest_existing": "R11-SELFTEST-TABLE-ADDITIONS",
+    "mechanism_difference": "R11-SELFTEST-TABLE-ADDITIONS is a set a merge adds to that the table lags; here a sum two merges each fit spends a shared cap, so no head is red until both land",
+    "aliases": [
+      "D5 seat over ledger.max_units reddens instrument-self-tests"
+    ],
+    "non_round_note": "Process defect from dev/audit/rca/instrument-selftest-main-red.md, not an audit finding, not counted in total. Instances: the D5 re-cuts and the cap raise of scopes.json from 2026-11-26 to 2026-12-09.",
+    "non_round_instances": [
+      "7df39f349a",
+      "#3872",
+      "d65faa1998",
+      "d9a364219b",
+      "a20ca56b80",
+      "7d28869eee",
+      "#4182",
+      "037b184326"
+    ],
+    "rca": [
+      "instrument-selftest-main-red"
+    ],
+    "rules": [],
+    "rca_planned": [],
+    "trigger": {
+      "per_round": false,
+      "cross_round": false,
+      "barriered_any": false,
+      "class_rca_on_record": true
+    }
+  },
   "N-host-platform-unrun": {
     "kind": "instrument",
     "mechanism": "A shell self-test asserts on output of a host program that differs between the operator's macOS seat and every Linux host that runs it before merge (BSD wc pads its count; the seat's python3 is a shim resolved under HOME), so it is green on Linux CI and red only on the macOS seat, at the opener, the dearest point: three prepr.sh --self-test failures in round 10",
diff --git a/dev/audit/harnesses/owner_only_channel.py b/dev/audit/harnesses/owner_only_channel.py
index eb62f85102..a46129701f 100755
--- a/dev/audit/harnesses/owner_only_channel.py
+++ b/dev/audit/harnesses/owner_only_channel.py
@@ -270,6 +270,12 @@ def p10() -> None:
 
 def scopes_shape() -> None:
     table = json.loads((ROOT / "dev/audit/config/scopes.json").read_text())
+    # This arm pins the owner-only dimension's shape, not the tree's headroom under a ledger cap,
+    # which two merges can spend between them (dev/audit/rca/instrument-selftest-main-red.md): the
+    # caps are lifted here, and check_scopes.py's own --self-test reads the cap at its boundary.
+    for d in table.values():
+        if isinstance(d, dict) and "ledger" in d:
+            d["ledger"]["max_units"] = sys.maxsize
     steps, src = ["M1", "M2", "M3", "M4"], ["S1", "S2", "S3", "S4", "S5"]
     good = {"s1": [{"files": ["**"], "steps": ["M1", "M2"], "axis": ["S1"]}], "s2": [{"files": ["**"], "steps": ["M3", "M4"], "axis": ["S1"]}],
             "s3": [{"files": ["**"], "steps": steps, "axis": ["S2"]}], "s4": [{"files": ["**"], "steps": steps, "axis": ["S3"]}],
diff --git a/dev/audit/rca/instrument-selftest-main-red.md b/dev/audit/rca/instrument-selftest-main-red.md
new file mode 100644
index 0000000000..5f5017d44f
--- /dev/null
+++ b/dev/audit/rca/instrument-selftest-main-red.md
@@ -0,0 +1,242 @@
+# instrument-selftest-main-red: a ledger cap summed over the tree, asserted on every pull request
+
+Root-cause analysis (`dev/governance/roles/root-cause.md`) of the `governance /
+instrument-self-tests` red on `main` and on every open pull request from 2026-12-09T20:54Z.
+Measured at `origin/main` `84b68dc994`. The owner's order of 2026-12-09 asks for a permanent
+process countermeasure, elimination before an earlier detector.
+
+## 1. Reproduction
+
+At `84b68dc994`, `python3 -I tools/audit/check_scopes.py --repo .` exits 1 with one refusal:
+
+    FAIL D5 mode=cells seats=10 universe=1033 [... s10:445f/0loc/4564u]
+       over ledger.max_units 4500: s10 holds 4564 units
+
+`check_scopes.py --self-test --repo .` fails on four arms, all of them live-tree null
+controls: `null control: the live D5 and D6 pass the cap and the line`, `the verdict's plant in
+.claude/workflows/ is a D5 unit`, `the default verdict passes the live scopes` and `the default
+invocation exits 0 on the live scopes`. `dev/audit/harnesses/owner_only_channel.py` fails `SCOPES
+null`, because it runs the default invocation over the committed table with its fixture dimension
+added. CI shows the same four arms and the same harness arm (#4201, job 148695864973).
+
+The "D1 owned twice" and "D2 unowned" lines in the failing log are not the failure. They are
+the self-test's own perturbations printing what they refuse, and they print on a green run too.
+`accepted: owned twice False, unowned False` means both perturbations were refused, as intended.
+
+## 2. Where it came from: a semantic merge race
+
+D5 `s10` holds 4500 units at most (`dev/audit/config/scopes.json`, `D5.ledger`). Its units at
+each first-parent commit (counted with `text_ledger.units_of` over the seat's files at that
+commit; the script is in section 8):
+
+| commit | what merged | s10 units | check |
+|---|---|---|---|
+| `f56bf59fe1` | #4198 | 4490 | ok |
+| `9a08a4a37f` | #4146 (+10, `tools/plan/`) | 4500 | ok |
+| `13f1e3326b` (built: `f56bf59fe1` + #4197's head) | #4197 alone (+6, `dev/audit/harnesses/r11_d0_solver_basins.py`) | 4496 | ok |
+| `037b184326` | #4197 on top of #4146 | **4506** | **refused** |
+| `84b68dc994` | #4172 (+58, `tools/plan/`) | 4564 | refused |
+
+The `governance / instrument-self-tests` job passed on #4146 (job 148408729749), #4197
+(148327910002) and #4172 (148558025838). The steps ran on each and were selected, because both
+steps' entries in `tools/ci/selftest_closures.json` set `objects: true`. Each pull request's run
+was correct for the tree it measured. The cap is a sum over all the files of a seat, so two
+diffs that each fit the headroom overflow it together. No diff owns the red, and no per-pull-request
+run can see it. `merge_train.py`'s classifier then reads the red as introduced by each later
+head, because the merge base was green, so it sent C8 fixers to #4206, #4202, #4130 and #4195 on
+2026-12-09 (seat ledger lines 44103, 44221, 44372 and 44398).
+
+## 3. Named cause
+
+`check_scopes.py --self-test` and `owner_only_channel.py`'s `SCOPES` arm use the **live tree
+measured against a committed cap** as a null control. The cap (`D5`/`D6` `ledger.max_units`)
+bounds a sum that every pull request touching a comment in a seat's files moves. A per-pull-request
+gate cannot hold an additive invariant across concurrent merges, so the gate turns a
+round-start finishability property into a red that lands on a random later merge. The
+property is the cap's `_rule`: "a seat that grows past it is re-cut here".
+
+## 4. Process state: (c)
+
+The process existed and was followed: every pull request ran the steps, and they passed. It did
+not produce the intended result, a green `main`, because a per-head unit cannot measure an
+invariant over the merge of two heads. This is not (b): no seat skipped anything. It is not (d)
+either: the precondition, that no two pull requests' runs overlap, never held. The batch
+`--overlap` trains ruled on 2026-12-06 raised the race's rate, and both `main` instances
+followed that ruling (2026-12-07 and 2026-12-09). Since this is (c), a firmer instruction would
+change nothing. The countermeasure changes the unit.
+
+## 5. Instances
+
+**This class: a D5 cap breach reddening instrument-self-tests.** Each instance is one
+`scopes.json` re-cut or cap move (`git log -- dev/audit/config/scopes.json`):
+
+| date | commit / PR | how | reached main |
+|---|---|---|---|
+| 2026-11-26 | `7df39f349a` | race: #3869 and #3883 each added `tests/features.py` comments, so s7 went to 4520 and 4508 | no |
+| 2026-11-22..12-01 | #3872 | the cap was raised 4500 -> 4513 instead of a re-cut (`dev/audit/rca/r11-rca-metric-gamed.md`) | no |
+| 2026-11-30 | `d65faa1998` | the branch's own diff (s7 4517) | no |
+| 2026-12-01 | `d9a364219b` | the branch's own diff (s8 4519) | no |
+| 2026-12-01 | `a20ca56b80` | the branch's own diff (s8 4502) | no |
+| 2026-12-06 | `7d28869eee` | race: a main merge into a branch, branch +16 and main +8 (s6 4507) | no |
+| 2026-12-07 | #4117 then hotfix #4182 (`2c22955e7d`) | race on merge (s6 4504 at `9cd3b1e4`) | **yes**: about 9 h, 07:00Z to 15:59Z |
+| 2026-12-09 | #4146 x #4197, then #4172 | race on merge (s10 4506, then 4564) | **yes**: open from 20:54Z |
+
+That is eight instances in 14 days, four of them races and two on `main`.
+
+**Other `main` reds on instrument-self-tests in the seat ledger**
+(`grep -n 'main.red.*instrument-self-tests' seat-ledger.md`):
+
+- 2026-11-01: a policy_lint fixture was vacuous.
+- 2026-11-09: a selftest_scope hang.
+- 2026-11-10 through 11-22: the selftest-table drift family, 17 hotfix pull requests. Its own
+  RCA is `R11-RCA-SELFTEST-TABLE-DRIFT`, and the class is barriered (`R11-SELFTEST-TABLE-ADDITIONS`).
+- 2026-12-03: table drift again (#4065).
+- 2026-12-04: a release.yml pin (#4058).
+- 2026-12-09 12:04Z: a 120-minute job timeout, cancelled rather than failed
+  (R11-CI-SELFTEST-TIMEOUT).
+
+Counting this class's two, that is 7 distinct causes over 39 days. The cap race is the only one
+whose red no single diff introduces.
+
+## 6. How far the class reaches
+
+The shape is a sum over the tree held under a committed number, checked per pull request.
+
+- **Ledger caps (D5, D6).** Built here. D6's cap has the same shape and is lifted by the same
+  change.
+- **`tests/structure_budgets.json`.** The same race is possible: two diffs each inside a
+  metric's headroom can overflow it together. #4206 ("re-record structure budgets for the
+  combined head") is that race's repair. It is not changed here, because budgets are policy
+  (`CLAUDE.md` rule 2, `ratchet-budgets.md`). It is recorded for the owner, and `main`'s full
+  run is its detector.
+- **`tools/ci/selftest_closures.json`.** A set that merges add to rather than a sum. Barriered
+  already by `selftest_absorb.py`.
+- **Coverage, classification and disjointness in `check_scopes.py`.** These are per-file. A
+  diff that adds an unclassified file fails its own run, and a race needs two diffs editing
+  `scopes.json`, which git shows as a conflict. They stay live.
+- **The Darwin self-test beat** (about 15 instruments red since 2026-12-08T17:10Z, from
+  `digest/state/darwin-selftest.json` at `53a7d0b2c4`). This is **not the same cause**. None
+  of the 14 reds reads a cross-pull-request sum. They read the host:
+  - `offline_spy.py`: `OSError [Errno 66] Directory not empty` on `/var/folders` cleanup.
+  - `bus.sh`: names that differ only by case, on a case-insensitive filesystem.
+  - `cloud_dispatch.py`, `heartbeat.sh`, `open_pr.sh`, `pr_args.sh` and `update_pr.sh`: test
+    pushes to scratch origins that fail under load.
+  - `prepr.sh`: the 3000 s timeout.
+  - `gh_calls.py`: fails `gh api dot segments resolving to #201 is refused` both under the
+    seat's environment and under `env -i` with a fresh `HOME` and `TMPDIR`, measured here. So
+    that one is platform path handling, not leaked environment.
+
+  The arms that the Linux CI job prints at `26e96ab1` (`round_metrics`' `unexamined`,
+  `owner_only`'s `host null`) pass there. The two families share only the upper class, a
+  self-test whose outcome depends on state outside its fixture. The countermeasures differ:
+  this one removes a tree-wide sum from a per-head gate, and the Darwin one needs host
+  hermeticity (a private `TMPDIR`, a case-sensitive fixture, retried scratch pushes). That stays
+  with the `P-R11-DARWIN-SELFTEST-*` proposals at round-end triage. Folding it in here would
+  widen this change past its bound.
+
+## 7. Cost test
+
+The unit is wall-clock per occurrence, as `defect-root-cause.md` sets it. The frequency is this
+class's measured rate: 8 instances in 14 days (0.57/day), 2 of them on `main` (0.14/day).
+
+**cost(defect).**
+
+- A `main` instance holds `main` red. The 2026-12-07 instance lasted about 9 h. The 2026-12-09
+  instance has lasted 3 h+ so far.
+- A main instance reds every open pull request's job. The classifier misattributes the red, so
+  each pull request draws a C8 fixer: 4 opus fixers fired on 2026-12-09, each about 30 to 60 min
+  of seat time and a 35 min CI job.
+- It also draws a dispatch-seat diagnosis (about 1 h, inconclusive on 2026-12-09), a hotfix (a
+  re-cut plus review plus a train slot, about 2 to 7 h wall-clock) and this RCA.
+- A conservative sum for one main instance: about 6 h of fixer seat time and 7 h of red `main`.
+- An in-branch instance costs one re-cut commit (about 30 min of fixer time) plus one CI rerun
+  of the job (about 35 min).
+
+Expected cost per day without a countermeasure:
+0.14 x (6 h + 7 h) + 0.43 x 1.1 h, which is about **2.3 h/day**.
+
+**cost(countermeasure, recurring), measured.** `hermetic_caps` reuses the per-file unit cache
+the live arms already fill. The added work is one `ledger_units` pass per ledger dimension and
+two D5 `check` calls (the boundary arms). Measured on the local Darwin box at
+`84b68dc994`: 3.2 s per `--self-test` run (0.5 s for `hermetic_caps` on a warm cache, 2.7 s for
+the two boundary arms). The cold unit pass, 209 s here, is the one the live arms already paid. `owner_only_channel.py` adds a loop over about 20 dictionary entries, with no
+measurable time. No pins or generated artifacts are staled. The induced work is one re-cut per
+round, at the round's Prepare step, where `audit-find.js` already runs the default invocation
+and the cap's `_rule` places it. That is about 30 min per round, against about 8 re-cuts per 14
+days now.
+
+    countermeasure ~ (30 min / round) + seconds per run  <  2.3 h/day x P = 1 (measured)
+
+## 8. Countermeasures, ranked
+
+1. **Built: elimination.** The cap leaves every per-pull-request gate.
+   - `tools/audit/check_scopes.py`: `--self-test` replaces `scopes` with `hermetic_caps(...)`.
+     That is a copy whose every `ledger.max_units` is its dimension's largest seat at this tree
+     plus one; the plus one is the `.claude/workflows/` plant's unit. Every arm reads that copy,
+     so no merge can spend headroom the self-test depends on.
+   - Two boundary arms replace what the live cap arm used to check. A D5 seat exactly at its cap
+     passes. A D5 cap one under its largest seat refuses that seat by name.
+   - A third arm holds the copy equal to the committed table except in `max_units`, so the copy
+     cannot hide any other change.
+   - `dev/audit/harnesses/owner_only_channel.py`: the `SCOPES` arm lifts every ledger cap in its
+     copy of the table. The arm is about the owner-only dimension's shape.
+   - The default invocation is unchanged. It still refuses an over-cap seat, at the round's
+     baseline (`audit-find.js` Prepare), where the re-cut belongs.
+
+   This ranks first because it removes the race rather than detecting it sooner. It costs
+   seconds per run, and its one induced re-cut per round replaces about 8 per 14 days.
+2. **Recorded, not built: derive the ledger seats from the tree.** Prepare would pack D5/D6
+   files into seats under the cap at the baseline, so there would be no hand-kept seat table to
+   breach and no re-cut at all. It would delete the remaining 30 min per round. It touches
+   `audit-find.js`, `finder_overlap.py`, `text_ledger.py --seat` and every seat id a round's
+   evidence records. That is an L group whose standing benefit, once (1) lands, is about 30 min
+   per round, so it fails the cost test today. It is recorded for the next round's planner.
+3. **Rejected: an earlier detector.** The merge train would re-measure the cap at the combined
+   head before each merge. That finds the race but keeps every re-cut, about 8 per 14 days. It
+   adds a check_scopes run of about 3 min to every batch, and it is a new refusal, the last
+   rung. The race would still cost its repair each time.
+4. **Rejected: a headroom margin**, keeping seats under 90% of the cap. That lowers the rate
+   without removing the class, and the next race spends the margin.
+
+## 9. Demonstrations
+
+The two-branch merge, A = `9a08a4a37f`, B = `13f1e3326b` and their merge M = `037b184326`. Old =
+`origin/main`'s arms; new = this branch's.
+
+Run in process by `dev/audit/rca/instrument-selftest-main-red/race_demo.py`: the tree, `scopes.json` and every ledger
+seat's units at each commit, the checks each shape runs, no subprocess timeout. `race_demo.out` beside it is this run:
+
+| commit | `--self-test` live arm, old | new | `SCOPES null`, old | new | refusal |
+|---|---|---|---|---|---|
+| A `9a08a4a37f` | pass | pass | pass | pass | |
+| B `13f1e3326b` | pass | pass | pass | pass | |
+| M `037b184326` (A + B) | **FAIL** | pass | **FAIL** | pass | `over ledger.max_units 4500: s10 holds 4506 units` |
+| `84b68dc994` (main) | **FAIL** | pass | **FAIL** | pass | `s10 holds 4564 units` |
+| `c1a4f2e18e` (the hotfix re-cut) | pass | pass | pass | pass | |
+
+The harness itself (`owner_only_channel.py --only SCOPES`) agreed at A (old and new pass) and,
+on `main`, old failed `SCOPES null` as in CI. Its other runs on this loaded Darwin box ended in
+its own 300 s subprocess timeout, so the in-process table above is the demonstration.
+
+The full `check_scopes.py --self-test --repo .` at `84b68dc994` (s10 at 4564):
+
+- old: `SELF-TEST FAILED`, on the four live arms of section 1.
+- new: `SELF-TEST passed (every perturbed scope refused)`, rc 0. It prints `ledger arms: live True,
+  ...; D5 at its cap True, one under refuses s10 True` and `default invocation: live rc=0`.
+
+Null control: the boundary arm `a D5 cap one under its largest seat refuses that seat by name`
+refuses `s10` at `84b68dc994` (in the new run above; measured separately, cap 4564 passes and 4563 refuses). The default invocation, the round-start gate, still exits 1 at M and at
+`84b68dc994`, naming `over ledger.max_units 4500: s10`. So the cap is still read; it is read
+where its repair belongs.
+
+Unit counts in section 2 come from a script that resolves each seat's files at a commit with
+`check_scopes.resolver`, reads them with `git cat-file --batch` and sums
+`text_ledger.units_of(f, text, "D5")`, the arithmetic `ledger_units` does:
+`dev/audit/rca/instrument-selftest-main-red/d5units.py`.
+
+## 10. The immediate repair
+
+`main` is repaired separately by a re-cut, the cap's own `_rule`: `dev/audit/harnesses/**` (404
+files) moves from D5 `s10` to `s2`. At that commit s10 goes 4564 -> 2472 and s2 goes
+79 -> 2171, and every other seat is unchanged. It is a separate handoff, so it can land before
+this one is reviewed.
diff --git a/dev/audit/rca/instrument-selftest-main-red/d5units.py b/dev/audit/rca/instrument-selftest-main-red/d5units.py
new file mode 100644
index 0000000000..9a8b1be896
--- /dev/null
+++ b/dev/audit/rca/instrument-selftest-main-red/d5units.py
@@ -0,0 +1,26 @@
+import sys, json, subprocess, importlib.util
+repo, refs = sys.argv[1], sys.argv[2:]
+spec = importlib.util.spec_from_file_location("cs", f"{repo}/tools/audit/check_scopes.py")
+cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
+tl = cs.text_ledger
+cache = {}
+for ref in refs:
+    ls = subprocess.check_output(["git","-C",repo,"ls-tree","-r",ref],text=True).splitlines()
+    blob = {l.split("\t",1)[1]: l.split()[2] for l in ls}
+    tree = set(blob)
+    sc = json.loads(subprocess.check_output(["git","-C",repo,"show",f"{ref}:dev/audit/config/scopes.json"],text=True))
+    d = sc["D5"]; _, fo = cs.resolver(d, tree)
+    need = {b for f in tree for b in [blob[f]] if (f, b) not in cache}
+    files = set().union(*[fo(b) for bl in d["seats"].values() for b in bl if d["ledger"]["step"] in b["steps"]])
+    todo = [f for f in files if (f, blob[f]) not in cache]
+    if todo:
+        p = subprocess.run(["git","-C",repo,"cat-file","--batch"], input="".join(blob[f]+"\n" for f in todo).encode(), capture_output=True).stdout
+        i = 0
+        for f in todo:
+            nl = p.index(b"\n", i); size = int(p[i:nl].split()[2]); body = p[nl+1:nl+1+size]; i = nl+1+size+1
+            try: t = body.decode("utf-8")
+            except UnicodeDecodeError: t = ""
+            cache[f, blob[f]] = len(tl.units_of(f, t, "D5"))
+    per = cs.ledger_units("D5", d, fo, lambda dim, f: cache[f, blob[f]])
+    mx = d["ledger"]["max_units"]
+    print(ref[:10], mx, "OVER" if max(per.values())>mx else "ok", " ".join(f"{s}:{n}" for s,n in per.items()), flush=True)
diff --git a/dev/audit/rca/instrument-selftest-main-red/race_demo.out b/dev/audit/rca/instrument-selftest-main-red/race_demo.out
new file mode 100644
index 0000000000..0dbe146673
--- /dev/null
+++ b/dev/audit/rca/instrument-selftest-main-red/race_demo.out
@@ -0,0 +1,5 @@
+9a08a4a37f  self-test live arm OLD=pass NEW=pass  SCOPES null OLD=pass NEW=pass  []
+13f1e3326b  self-test live arm OLD=pass NEW=pass  SCOPES null OLD=pass NEW=pass  []
+037b184326  self-test live arm OLD=FAIL NEW=pass  SCOPES null OLD=FAIL NEW=pass  ['over ledger.max_units 4500: s10 holds 4506 units']
+84b68dc994  self-test live arm OLD=FAIL NEW=pass  SCOPES null OLD=FAIL NEW=pass  ['over ledger.max_units 4500: s10 holds 4564 units']
+c1a4f2e18e  self-test live arm OLD=pass NEW=pass  SCOPES null OLD=pass NEW=pass  []
diff --git a/dev/audit/rca/instrument-selftest-main-red/race_demo.py b/dev/audit/rca/instrument-selftest-main-red/race_demo.py
new file mode 100644
index 0000000000..90eb5ec642
--- /dev/null
+++ b/dev/audit/rca/instrument-selftest-main-red/race_demo.py
@@ -0,0 +1,61 @@
+"""Old shape vs new shape over a two-branch merge, in process (no 300 s harness timeout).
+
+For each commit: the tree and scopes.json at that commit, text_ledger units of every ledger-seat
+file at that commit. OLD = the checks the shipped self-test and harness run (committed caps);
+NEW = this branch's (hermetic_caps in --self-test, caps lifted in owner_only_channel's SCOPES arm).
+"""
+import sys, json, subprocess, importlib.util, io, contextlib, copy
+repo, refs = sys.argv[1], sys.argv[2:]
+spec = importlib.util.spec_from_file_location("cs", f"{repo}/tools/audit/check_scopes.py")
+cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
+cache = {}
+DIM = "D242"
+src = ["S1", "S2", "S3", "S4", "S5"]; steps = ["M1", "M2", "M3", "M4"]
+good = {"s1": [{"files": ["**"], "steps": ["M1", "M2"], "axis": ["S1"]}], "s2": [{"files": ["**"], "steps": ["M3", "M4"], "axis": ["S1"]}],
+        "s3": [{"files": ["**"], "steps": steps, "axis": ["S2"]}], "s4": [{"files": ["**"], "steps": steps, "axis": ["S3"]}],
+        "s5": [{"files": ["**"], "steps": steps, "axis": ["S4", "S5"]}]}
+
+def quiet(fn, *a):
+    o = io.StringIO()
+    with contextlib.redirect_stdout(o):
+        r = fn(*a)
+    return r, o.getvalue()
+
+for ref in refs:
+    ls = subprocess.check_output(["git", "-C", repo, "ls-tree", "-r", ref], text=True).splitlines()
+    blob = {l.split("\t", 1)[1]: l.split()[2] for l in ls}
+    tree = set(blob)
+    sc = json.loads(subprocess.check_output(["git", "-C", repo, "show", f"{ref}:dev/audit/config/scopes.json"], text=True))
+    files = set()
+    for dim, d in sc.items():
+        if not dim.startswith("_") and "ledger" in d:
+            fo = cs.resolver(d, tree)[1]
+            files |= set().union(*[fo(b) for bl in d["seats"].values() for b in bl])
+    todo = [f for f in files if (f, blob[f]) not in cache]
+    if todo:
+        p = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input="".join(blob[f] + "\n" for f in todo).encode(), capture_output=True).stdout
+        i = 0
+        for f in todo:
+            nl = p.index(b"\n", i); size = int(p[i:nl].split()[2]); body = p[nl + 1:nl + 1 + size]; i = nl + 1 + size + 1
+            try: t = body.decode("utf-8")
+            except UnicodeDecodeError: t = ""
+            cache[f, blob[f]] = {d: len(cs.text_ledger.units_of(f, t, d)) for d in ("D5", "D6")}
+    units = lambda dim, f: cache[f, blob[f]][dim]
+    ledger = {k: v for k, v in sc.items() if isinstance(v, dict) and "ledger" in v}
+    # check_scopes --self-test's live-scope arm (`null control: the live D5 and D6 pass the cap and the line`)
+    old_st, out_st = quiet(cs.check, ledger, tree, {}, units)
+    herm = cs.hermetic_caps(sc, tree, units)
+    new_st, _ = quiet(cs.check, {k: herm[k] for k in ledger}, tree, {}, units)
+    # owner_only_channel SCOPES null: every dimension of the table plus the planned fixture dimension
+    planned = {DIM: {"mode": "cells", "universe": [], "axis": {"source": src}, "steps": steps, "seats": good, "owner_only": True}}
+    old_tab = {**sc, **planned}
+    lifted = copy.deepcopy(sc)
+    for d in lifted.values():
+        if isinstance(d, dict) and "ledger" in d:
+            d["ledger"]["max_units"] = sys.maxsize
+    new_tab = {**lifted, **planned}
+    old_h, out_h = quiet(cs.check, old_tab, tree, {}, units)
+    new_h, _ = quiet(cs.check, new_tab, tree, {}, units)
+    over = [l.strip() for l in (out_st + out_h).splitlines() if "over ledger.max_units" in l]
+    print(f"{ref[:10]}  self-test live arm OLD={'pass' if old_st else 'FAIL'} NEW={'pass' if new_st else 'FAIL'}  "
+          f"SCOPES null OLD={'pass' if old_h else 'FAIL'} NEW={'pass' if new_h else 'FAIL'}  {sorted(set(over))}", flush=True)
diff --git a/dev/programme/delivery/4212.md b/dev/programme/delivery/4212.md
new file mode 100644
index 0000000000..eae063d891
--- /dev/null
+++ b/dev/programme/delivery/4212.md
@@ -0,0 +1 @@
+- [#4212](https://github.com/tvofi/heatpump_optimizer/pull/4212) — **open**, R11-RCA-INSTRUMENT-SELFTEST-HERMETIC-CAPS: instrument self-tests read their own caps, not the live ledger (R11-RCA-INSTRUMENT-SELFTEST-HERMETIC-CAPS)
diff --git a/tools/audit/check_scopes.py b/tools/audit/check_scopes.py
index 20028b4ea0..22cb242128 100644
--- a/tools/audit/check_scopes.py
+++ b/tools/audit/check_scopes.py
@@ -116,6 +116,19 @@ def ledger_units(dim, d, files_of, units):
             for seat, blocks in d["seats"].items()}
 
 
+def hermetic_caps(scopes, tree, units):
+    """A copy of scopes whose every ledger cap is its dimension's largest seat at this tree plus one.
+
+    A cap bounds a sum over all the files a seat holds, so two pull requests each under it merge
+    over it, a red no diff owns (dev/audit/rca/instrument-selftest-main-red.md); --self-test pins
+    the checker on this copy, and the committed cap is the default run's, at the round's baseline."""
+    out = copy.deepcopy(scopes)
+    for dim, d in out.items():
+        if not dim.startswith("_") and "ledger" in d:
+            d["ledger"]["max_units"] = max(ledger_units(dim, d, resolver(d, tree)[1], units).values(), default=0) + 1
+    return out
+
+
 def classify_errors(d, tree, uni, dim=None):
     """The measured line: classified paths in neither or both, static entries naming nothing or unreasoned.
     A ledger dimension must draw one, and D5's must classify every suffix text_ledger reads comments from."""
@@ -1105,6 +1118,9 @@ def main():
     seats = sum(len(d["seats"]) for k, d in scopes.items() if not k.startswith("_"))
     print(f"ref={subprocess.check_output(['git','-C',a.repo,'rev-parse',a.ref],text=True).strip()} seats={seats}")
     if a.self_test:
+        # Every arm below reads the hermetic caps, so the tree's headroom under a committed cap,
+        # which any merge spends, cannot redden a self-test; the cap's own arms read its boundary.
+        committed, scopes = scopes, hermetic_caps(scopes, tree, units)
         # Two perturbations, each checked alone so neither masks the other: a
         # block owned twice (D1's first seat's block copied into its second) and
         # cells owned by nobody (D2's last seat emptied). Seat keys are read off
@@ -1216,7 +1232,20 @@ def main():
         r_dead, _ = _q(deadst)
         bare_st = copy.deepcopy(scopes); bare_st["D6"]["static"]["dev/archive/**"] = " "
         r_bare, _ = _q(bare_st)
+        def at_cap(dim, delta):
+            b = copy.deepcopy(scopes)
+            per = ledger_units(dim, b[dim], resolver(b[dim], tree)[1], units)
+            top = max(per, key=per.get)
+            b[dim]["ledger"]["max_units"] = per[top] + delta
+            return _q(b), top
+        (r_eq, _), _top = at_cap("D5", 0)
+        (r_lo, o_lo), top5 = at_cap("D5", -1)
+        uncapped = lambda sc: {k: ({**v, "ledger": {**v["ledger"], "max_units": None}} if isinstance(v, dict) and "ledger" in v else v)
+                               for k, v in sc.items()}
         cov.update({
+            "the hermetic caps differ from the committed scopes in max_units alone": uncapped(scopes) == uncapped(committed),
+            "a D5 seat exactly at its cap passes": r_eq,
+            "a D5 cap one under its largest seat refuses that seat by name": not r_lo and f": {top5} holds" in o_lo,
             "null control: the live D5 and D6 pass the cap and the line": live_l,
             "a seat over ledger.max_units is refused by name": not r_cap and "over ledger.max_units 1: s1 holds" in o_cap,
             "a classified path in neither universe nor static is refused": not r_un and "classified in neither universe nor static: dev/archive/README.md" in o_un,
@@ -1224,7 +1253,8 @@ def main():
             "a static entry naming nothing is refused": not r_dead,
             "a static entry with no reason is refused": not r_bare,
         })
-        print(f"   ledger arms: live {live_l}, cap refused {not r_cap}, line refused {not r_un}/{not r_both}/{not r_dead}/{not r_bare}")
+        print(f"   ledger arms: live {live_l}, cap refused {not r_cap}, line refused {not r_un}/{not r_both}/{not r_dead}/{not r_bare}; "
+              f"D5 at its cap {r_eq}, one under refuses {top5} {not r_lo}")
         # D5's comment line (fix review 3571, class-open): the verdict's plant, a committed
         # .claude/workflows/zz-planted.js holding one comment, is now a unit of a D5 seat; the same
         # plant in .claude/ (another dimension covers it, D5 does not) is refused by name; and the D6 null control,
diff --git a/tools/audit/seat/instruments/check_scopes.py.md b/tools/audit/seat/instruments/check_scopes.py.md
index d277045463..5a89e94275 100644
--- a/tools/audit/seat/instruments/check_scopes.py.md
+++ b/tools/audit/seat/instruments/check_scopes.py.md
@@ -8,6 +8,10 @@
   over its `ledger.max_units` of `text_ledger.py` units, a D6 document or a
   D5 comment carrier (a suffix `text_ledger.D5_SUFFIXES` reads) neither
   measured nor named `static`, and a ledger dimension drawing no `classify`.
+  The cap is the default run's, read at the round's baseline: `--self-test`
+  reads each cap as its dimension's largest seat plus one and pins the cap at
+  its boundary, so headroom two merges spend never reddens a pull request
+  (`dev/audit/rca/instrument-selftest-main-red.md`).
   `--round N` adds decision 0018's start evaluation: an accepted card holds
   the start only if its `gates_finders` is true; one that gates no finder and
   is unmerged prints `PARALLEL <card>`. `--round N --open-cards` prints P3's

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
