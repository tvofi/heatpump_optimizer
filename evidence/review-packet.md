# Review packet #4115
head: 4a209f5590012e7657e1c52c3040cc86f4211257
base: 004f30d3f57ac9e9c82076b3eeba6d30821c2e62

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: green
CodeQL id=145868754186 success
arch-score / arch-score id=145893185608 success
budget-raise-gate / budget-raise-gate id=145893152349 success
cancel-superseded id=145893151999 success
codeql id=145893196197 skipped
codeql / Analyze (actions) id=145867993667 success
codeql / Analyze (javascript-typescript) id=145867993652 success
codeql / Analyze (python) id=145867993643 success
gate id=145893151773 success
governance id=145893182591 skipped
governance / env-matrix id=145867993549 success
governance / instrument-self-tests id=145867993647 success
governance / policy-docs id=145867993623 success
governance / record id=145867995331 skipped
governance / wave-script id=145867993615 success
hassfest id=145893153048 skipped
hassfest / hassfest id=145867993552 success
kernel-points id=145893192282 skipped
pr-contract id=145893178953 skipped
pr-contract / pr-contract id=145889285827 success
prelude id=145893151680 success
sweep-self id=145893464354 skipped
tests id=145893152670 skipped
tests / arch-instrument id=145868415317 success
tests / briefs id=145867993655 success
tests / browser id=145868415397 success
tests / ci-ratchet id=145888636016 skipped
tests / claims-autofix id=145880224376 skipped
tests / closure-scope id=145867993614 success
tests / closures id=145868415298 success
tests / closures-autofix id=145882783197 skipped
tests / coverage id=145868415355 success
tests / coverage-ratchet id=145888634571 success
tests / fast (3.14, 1/4) id=145868415362 success
tests / fast (3.14, 2/4) id=145868415380 success
tests / fast (3.14, 3/4) id=145868415408 success
tests / fast (3.14, 4/4) id=145868415360 success
tests / graders-head-copy id=145888634528 success
tests / lane-proofs id=145888634508 success
tests / mutation id=145867993641 success
tests / mutation-autofix id=145869843720 skipped
tests / mutation-pins id=145869843573 skipped
tests / nightly-ha id=145868416912 skipped
tests / nightly-status id=145867993754 success
tests / replay id=145868417583 skipped
tests / typing id=145868415484 success
validate id=145893188962 skipped
validate / validate-hacs id=145867993480 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4115's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE stale tree: 3f27f27d600a4427b574d282377658979ecb700f lacks origin/main f6ac703681eb68fc7d03ea01a0b4e97d13dccf40; roster read at origin/main
NOTE body item e2a1a16c: dismissed:closed in this pull request
NOTE body item af401aba: dismissed:closed in this pull request
NOTE body item 7534d968: dismissed:closed in this pull request
NOTE body item 70124cde: dismissed:the rule's own route
NOTE body item 87e9a909: dismissed:no defect in the tree
CARRY-AUDIT: 5 finding item(s): 5 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/open_driver.py --self-test
             `tools/audit/seat/open_driver.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/orchestrator_tick.py --self-test
             `tools/audit/seat/orchestrator_tick.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 004f30d3f5 --workdir <d>
             `tests/closure.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/proof_watch.py --self-test
             `tools/audit/seat/proof_watch.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/ledger.py --self-test
             `tools/audit/seat/ledger.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/head_ready.py --self-test
             `tools/audit/seat/head_ready.py` is in the tree at this head
  ok         python3 tools/audit/seat/merge_train.py --self-test
             `tools/audit/seat/merge_train.py` is in the tree at this head
  unverified git show <rev>:<path> | wc -l
             `git show` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -n 'check-runs' HEAD -- tools/audit/seat/orchestrator_tick.py tools/audit/seat/proof_watch.py
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -n -E 'mergeStateStatus|"mergeable"' HEAD -- tools/audit/seat/orchestrator_tick.py tools/audit/seat/proof_watch.py
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -n '"fetch", "-q", "origin"' HEAD -- tools/audit/seat/orchestrator_tick.py
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git archive 0f18cf2491
             `git archive` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         tests/derive_closures.sh --single tests/entities.py
             `tests/derive_closures.sh` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 0f18cf2491
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 0f18cf2491 --workdir <d>
             `tests/closure.py` is in the tree at this head

FIGURES: 11 resolved, 5 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4115.md b/dev/programme/delivery/4115.md
new file mode 100644
index 0000000000..bfd2e0462d
--- /dev/null
+++ b/dev/programme/delivery/4115.md
@@ -0,0 +1 @@
+- [#4115](https://github.com/tvofi/heatpump_optimizer/pull/4115) — **open**, R11-INSTR-head-readiness-P4: r11 instr head readiness p4 (R11-INSTR-head-readiness-P4)
diff --git a/tests/closure.py b/tests/closure.py
index 860ccb0a74..4f550a6a2e 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -650,6 +650,10 @@ INERT_EXCEPT = (
     # owed_unactioned's reader (the cap line, the design-review line), so that self-test reads it;
     # ci_predict's self-test-reads arm names it UNDER-SCOPED. Same route as owed_watch.py.
     "tools/audit/seat/owed_unactioned.py",
+    # R11-INSTR-head-readiness part E: the tick imports open_driver.py at load (`odrv`), so that
+    # self-test reads it; ci_predict's self-test-reads arm names it UNDER-SCOPED, at the merge base
+    # too. Same route as owed_watch.py.
+    "tools/audit/seat/open_driver.py",
     # ... and that self-test reads these three (pr_cap.py, budget_raise_gate.py,
     # app_approve.sh), which ci_predict's self-test-reads arm names UNDER-SCOPED.
     "tools/audit/seat/pr_cap.py",
diff --git a/tests/closures.json b/tests/closures.json
index 25ec64156e..0517bdd574 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -2573,6 +2573,7 @@
    "tools/audit/seat/head_ready.py",
    "tools/audit/seat/ledger.py",
    "tools/audit/seat/merge_train.py",
+   "tools/audit/seat/open_driver.py",
    "tools/audit/seat/orchestrator_tick.py",
    "tools/audit/seat/owed_unactioned.py",
    "tools/audit/seat/owed_watch.py",
@@ -5694,7 +5695,6 @@
    "tools/audit/seat/merge_train.py",
    "tools/audit/seat/moved_paths.py",
    "tools/audit/seat/mutant_run.py",
-   "tools/audit/seat/open_driver.py",
    "tools/audit/seat/open_driver_selftest.py",
    "tools/audit/seat/orchestrator_tick.py",
    "tools/audit/seat/outside_intake.py",
diff --git a/tools/audit/seat/head_ready.py b/tools/audit/seat/head_ready.py
index 1c6634ecc6..53f3e36bb4 100644
--- a/tools/audit/seat/head_ready.py
+++ b/tools/audit/seat/head_ready.py
@@ -21,6 +21,7 @@ section 3): either answer is one edit of its two cells.
 """
 from __future__ import annotations
 
+import re
 import sys
 from dataclasses import dataclass, field
 
@@ -63,6 +64,13 @@ def class_red(name: str, head: str, main: "dict | None", pr_only=()) -> str:
     return INHERITED if main[name] == "red" else INTRODUCED
 
 
+def named_in(body: str, names) -> frozenset:
+    """The names among <names> that <body>'s `## Red checks` section mentions:
+    row R's "named in the body" (Facts.named)."""
+    m = re.search(r"^## Red checks[ \t]*\n(.*?)(?=^## |\Z)", body or "", re.M | re.S)
+    return frozenset(n for n in names if m and n in m.group(1))
+
+
 @dataclass(frozen=True)
 class Facts:
     asked: str
@@ -180,6 +188,10 @@ def _self_test() -> int:
     check("conflict: DIRTY is not ready: conflict at every stage; green and clean is ready",
           all(decide(Facts(H, H, merge_state="DIRTY"), s).cause == "conflict" for s in STAGES)
           and all(decide(Facts(H, H, merge_state="CLEAN"), s).answer == READY for s in STAGES))
+    body = "## Head\n\nfast\n\n## Red checks\n\n- tests: main's own\n\n## Figures\n\nlint\n"
+    check("named_in: a name under `## Red checks` is named; one only under another heading, or with no such "
+          "section, is not (null)",
+          named_in(body, ["tests", "lint", "fast"]) == {"tests"} and named_in("tests", ["tests"]) == frozenset())
     try:
         decide(Facts(H, H), "land")
         check("an unknown stage raises", False)
diff --git a/tools/audit/seat/instruments/head_ready.py.md b/tools/audit/seat/instruments/head_ready.py.md
index 74a6cc7f07..6313215c30 100644
--- a/tools/audit/seat/instruments/head_ready.py.md
+++ b/tools/audit/seat/instruments/head_ready.py.md
@@ -9,8 +9,9 @@
   not ready with one cause (`moved`, `conflict`, `red-introduced`,
   `red-inherited`, `unread`). When: never run directly; ask
   `merge_train.py classify <head> --pr N --stage <stage>`, whose
-  `Train.readiness` gathers the facts (main's tip read only when the head is
-  red) and appends `stage: <stage> <answer> cause: <cause> reds: <name>=<class>`
+  `Train.readiness` gathers the facts (`Train.readiness_facts`; main's tip
+  read only when the head is red; `orchestrator_tick.py` and `proof_watch.py`
+  call it in-process) and appends `stage: <stage> <answer> cause: <cause> reds: <name>=<class>`
   to its usual line, exit codes unchanged in meaning (GREEN 0, RED 1, WAIT 3,
   APPROVAL-OWED 4, REFUSE 2). Row `inherited-named` is the owner's open
   ruling on an inherited red named in the body; it refuses at every stage
diff --git a/tools/audit/seat/instruments/orchestrator_tick.py.md b/tools/audit/seat/instruments/orchestrator_tick.py.md
index d41a50c702..b6ba6e0014 100644
--- a/tools/audit/seat/instruments/orchestrator_tick.py.md
+++ b/tools/audit/seat/instruments/orchestrator_tick.py.md
@@ -7,8 +7,10 @@
   BLOCKED, DIRTY with the conflicted files `git merge-tree` names under
   GitHub's merge, no local driver run (the
   claimnotes repair only when all are claim files; a content conflict goes
-  back to its fixer), NOT REVIEWABLE at a head whose required context
-  concluded red -- except RAISE APPROVAL OWED (review it, then approve under
+  back to its fixer), NOT REVIEWABLE (its cause appended) at a head whose
+  required red `head_ready.py`'s review stage reads not ready, over
+  `Train.readiness_facts` gathered once per head per pass (`ledger.review_level`
+  picks the line) -- except RAISE APPROVAL OWED (review it, then approve under
   the owner or the mandate, never its fixer) where `merge_train.approval_owed`
   reads the red as a budget raise's owed approval alone (P345), zero-run heads, absent required contexts, twin heads, claim
   stamps, staleness behind main; worker seats judged from the work they were
@@ -44,7 +46,8 @@
   each open PR (the identity off `app_approve.sh`, the grammar `bus.sh`'s;
   the round-10 orchestrator, 2026-10-18), each decided by `ledger.verdict_levels`:
   `MERGE-READY: #N <head8>` for a
-  merge verdict at the current head on a CLEAN or UNSTABLE PR (`... carried from
+  merge verdict at the current head on a CLEAN or UNSTABLE PR whose merge stage
+  (`head_ready.py`, over one_pr's one gathering) reads ready (`... carried from
   <verdict8>` when the verdict is at an older head that `app_approve.sh --carry`,
   the train's predicate, carries to the head; APPROVAL-OWED and UNLEVELLED alike), and
   `BLOCKED-UNFIXED: #N <head8>` for a blocked verdict at the current head with
diff --git a/tools/audit/seat/instruments/proof_watch.py.md b/tools/audit/seat/instruments/proof_watch.py.md
index df77d3061f..8b065055d4 100644
--- a/tools/audit/seat/instruments/proof_watch.py.md
+++ b/tools/audit/seat/instruments/proof_watch.py.md
@@ -6,10 +6,12 @@
   When: a long validating run whose green-to-merge window would otherwise sit
   unattended (the 4.5 h proof misread as failed, P8). Refusals: a head that
   moved off the pin, a named check that completed not-success, an exceeded
-  `--budget`, a red required context (the ruleset's list, read through
-  `merge_train.required`, judged by `Train.classify_at`, so an edit run's
-  gate deferral while gate.py's `busy` names a code run, or inside the
-  gate-sweep settle beside a green `gate` suite, is pending), an unmergeable pull request and a head
+  `--budget`, a head `head_ready.py`'s merge stage reads not ready (the
+  ruleset's list read through `merge_train.required`, the answer through
+  `Train.readiness`; the abort names each red's class and the cause; an edit
+  run's gate deferral while gate.py's `busy` names a code run, or inside the
+  gate-sweep settle beside a green `gate` suite, and an owed raise approval
+  are pending), an unmergeable pull request and a head
   `app_approve --dry-run` does not verdict — each aborts with a logged report
   and no merge; one instance per pinned head (flock), and `--dry-run` passes
   every guard and touches nothing. `--mode owner` hands `merge_pr.sh` its
diff --git a/tools/audit/seat/ledger.py b/tools/audit/seat/ledger.py
index 7b2f141e46..aece28251c 100644
--- a/tools/audit/seat/ledger.py
+++ b/tools/audit/seat/ledger.py
@@ -804,16 +804,44 @@ def record_owed(prs: list, now: datetime.datetime, record_prefix: str = "record/
 STALL_MINUTES = 90  # P328: p95 dispatch-to-verdict is 70 min; 90 fires on ~2.6% of reviews
 
 
+#: The contexts an early-gate race reddens (review_level's gate race).
+GATE_CONTEXTS = frozenset({"gate", "pr-contract"})
+
+
+def review_level(n: int, head: str, facts, answer, red: list, run: list) -> "str | None":
+    """The review level of a head carrying a red (R11-INSTR-head-readiness part E): head_ready's
+    stage-review <answer> over <facts> (merge_train's Train.readiness_facts), or both None when
+    the gathering failed, then <red> (the raw required reds) decides, never ready. <run> names
+    the lanes still running. One line or None:
+      RAISE APPROVAL OWED  red only on a budget raise's owed approval (K15 (d), P345);
+      gate race            the required reds are all gate contexts and a lane still runs (P82);
+      NOT REVIEWABLE       not ready on a required red, its cause appended."""
+    names = sorted(facts.required_reds) if facts is not None else list(red)
+    if answer is not None and answer.cause == "approval":
+        return (f"#{n}: RAISE APPROVAL OWED at {head[:8]}: review it, then approve under the owner or the "
+                f"mandate (0013) -- not its fixer (K15 (d)): {facts.approval}")
+    if answer is not None and answer.answer != "not-ready" or not names:
+        return None
+    if run and set(names) <= GATE_CONTEXTS:
+        return (f"#{n}: gate race at {head[:8]}: {', '.join(names)} red while {', '.join(run)} still run -- "
+                "a deferral red the gate sweep (gate-sweep.yml) re-runs once they settle: no hand re-run")
+    return (f"#{n}: NOT REVIEWABLE at {head[:8]}: required {', '.join(names)} concluded red -- back to its "
+            f"fixer, never a reviewer (K15 (d)) (cause: {answer.cause if answer is not None else 'unread'})")
+
+
 def verdict_levels(prs: list, readback: dict, newest: dict, dispatch: dict, parse, stall_age, probe, newer,
-                   carries=None, unsettled=frozenset()) -> "list[tuple[str, str, str]]":
+                   carries=None, unsettled=frozenset(), merge_word=None) -> "list[tuple[str, str, str]]":
     """A PR's verdict level, every pass (the round-10 orchestrator, 2026-10-18): state, not
     events. readback {pr: [approver verdict first lines]}, newest {pr: (newest verdict's first
     line, its created_at)}, dispatch {(pr, head): nonce} (bus.sh's record, the newest row per
     pair), parse = proof_watch.parse_verdict, stall_age(n) -> minutes since dispatch/reviewer-rev-<n>
     or None, probe(n, nonce8) -> the probe/rev-<n>-<nonce8> tip, '' or None, newer(branch, at)
     -> a handoff tip committed after `at`, or None; carries(verdict, head) is the train's
-    predicate (app_approve_carries). Rows ("flag" | "line", text, "") or ("unreadable", what, why):
-      MERGE-READY: #N <head8>[ carried from <v8>]  merge at (or carried to) the head, CLEAN or UNSTABLE;
+    predicate (app_approve_carries); merge_word {pr: head_ready's merge-stage answer at the
+    live head} (R11-INSTR-head-readiness part E), a pr it does not name read on its merge state
+    alone. Rows ("flag" | "line", text, "") or ("unreadable", what, why):
+      MERGE-READY: #N <head8>[ carried from <v8>]  merge at (or carried to) the head, CLEAN or UNSTABLE,
+                                                and its merge-stage answer ready (merge_pr.sh proceeds);
       APPROVAL-OWED: #N <head8>[ ...]           the same, BLOCKED under REVIEW_REQUIRED;
       UNLEVELLED: #N <head8> <ms>/<rd>[ ...]     the same, any other settled state;
       BLOCKED-UNFIXED: #N <head8>               blocked at the head, no handoff tip after it;
@@ -849,7 +877,8 @@ def verdict_levels(prs: list, readback: dict, newest: dict, dispatch: dict, pars
         tail = ""
         if kind == "merge" and at and at != head and carries and carries(at, head):  # mut:carriedlevel
             tail, at = f" carried from {at[:8]}", head
-        if kind == "merge" and at == head and ms in ("CLEAN", "UNSTABLE"):
+        if kind == "merge" and at == head and ms in ("CLEAN", "UNSTABLE") \
+                and (merge_word or {}).get(n, "ready") == "ready":  # mut:mergeword
             out.append(("flag", f"MERGE-READY: #{n} {head[:8]}{tail}", ""))
         elif kind == "merge" and at == head:
             if pr.get("isDraft") or ms in ("DIRTY", "BEHIND", "UNKNOWN") or n in unsettled:
@@ -1339,6 +1368,33 @@ def self_test() -> int:
         check("null control: a hand-resolved conflict merge the predicate refuses prints no MERGE-READY",
               mr(conf_head, cvh, carrier) == [])
         check("null control: without the predicate the re-cut head prints no MERGE-READY", mr(recut, vh, None) == [])
+        # R11-INSTR-head-readiness part E: review_level picks one_pr's line from the review answer.
+        ns_ = lambda **kw: type("NS", (), kw)
+        rf_, ra_ = (lambda reds, appr=None: ns_(required_reds=reds, approval=appr)), (lambda a, c=None: ns_(answer=a, cause=c))
+        rl = lambda *a: review_level(1, C, *a)
+        check("part E review_level: not ready names the required reds and appends the cause; all-gate reds beside "
+              "a running lane are a gate race; approval is RAISE APPROVAL OWED with its reason; no Facts reads the raw "
+              "reds, cause unread; ready or pending prints nothing (null)",
+              rl(rf_({"tests": "inherited"}), ra_("not-ready", "red-inherited"), ["tests"], []).endswith(
+                  f"NOT REVIEWABLE at {C[:8]}: required tests concluded red -- back to its fixer, never a reviewer "
+                  "(K15 (d)) (cause: red-inherited)")
+              and rl(rf_({"gate": "unread"}), ra_("not-ready", "unread"), ["gate"], ["coverage"]).startswith("#1: gate race")
+              and rl(rf_({"gate": "unread", "pr-contract": "unread"}), ra_("not-ready", "unread"), [], ["coverage"])
+              .startswith("#1: gate race")
+              and rl(rf_({"gate": "unread"}), ra_("not-ready", "unread"), ["gate"], []).startswith("#1: NOT REVIEWABLE")
+              and rl(rf_({}, "m: 3 -> 4"), ra_("ready", "approval"), ["gate"], []).endswith("(K15 (d)): m: 3 -> 4")
+              and rl(None, None, ["tests"], []).endswith("(cause: unread)")
+              and rl(rf_({}), ra_("pending", "checks"), [], []) is None and rl(rf_({"t": "x"}), ra_("ready"), ["t"], []) is None)
+        # R11-INSTR-head-readiness part E: MERGE-READY reads the merge stage's word beside the merge
+        # state; null: a ready word (and a pr the word names not) prints it as the merge state alone did.
+        wl = lambda ms, word: [t for _, t, _ in verdict_levels(
+            [{"number": 9, "headRefOid": C, "mergeStateStatus": ms}], {"9": [f"Fix review: merge {C}"]},
+            {"9": (f"Fix review: merge {C}", "t")}, {}, pw_parse, lambda n: 0, lambda n, x: "",
+            lambda b, a: False, None, frozenset(), word)]
+        check("part E: an UNSTABLE merge-verdicted head whose merge stage is not ready (or pending) prints no "
+              "MERGE-READY; ready, or no word for the pr, prints it",
+              not any(x.startswith("MERGE-READY") for x in wl("UNSTABLE", {9: "not-ready"}) + wl("CLEAN", {9: "pending"}))
+              and wl("UNSTABLE", {9: "ready"}) == wl("UNSTABLE", {8: "not-ready"}) == [f"MERGE-READY: #9 {C[:8]}"])
         lvl_of = lambda ms, rd="", v=C, draft=False: [t for _, t, _ in verdict_levels(
             [{"number": 9, "headRefOid": C, "mergeStateStatus": ms, "reviewDecision": rd, "isDraft": draft}],
             {"9": [f"Fix review: merge {v}"]}, {"9": (f"Fix review: merge {v}", "t")}, {}, pw_parse,
diff --git a/tools/audit/seat/merge_train.py b/tools/audit/seat/merge_train.py
index a053d95f79..07b9e2d81b 100644
--- a/tools/audit/seat/merge_train.py
+++ b/tools/audit/seat/merge_train.py
@@ -798,6 +798,13 @@ CODE_RUN_DEADLINE_SECONDS = 30 * 60
 STAGE_WORDS = {"ready": ("GREEN", 0), "pending": ("WAIT", 3), "not-ready": ("RED", 1)}
 
 
+def stage_answer(facts, stage: str):
+    """head_ready's answer over <facts> (Train.readiness_facts) for <stage>: a
+    caller holding one gathering asks several stages without a second read."""
+    import head_ready as hr
+    return hr.decide(facts, stage)
+
+
 def classify_cmd(t: "Train", sha: str, pr, on_main: bool, stage: "str | None" = None) -> "tuple[int, str]":
     """The `classify` subcommand's one read at <sha>, as (exit code, line):
     GREEN 0, RED 1, WAIT 3, APPROVAL-OWED 4. A Stop is the caller's REFUSE.
@@ -2689,14 +2696,35 @@ class Train:
                 or (Busy(["sweep"]) if sweep_settling(runs, self.wall()) else None))
         return classify(last, required, busy) if busy else state
 
-    def readiness(self, sha: str, pr: int, stage: str, runs=None, req=None):
-        """THE gathering of head_ready's facts at <sha>, the head of <pr>, and its
-        answer for <stage> (R11-INSTR-head-readiness): the head's runs through
-        `classify_at` and `introduced`, `approval_owed`, the pull request's live
-        head and merge state, and main's tip's runs read only when the head
-        carries a red, so a green head costs no extra call. <runs> and <req>
-        spare reads a caller already made. Returns (head_ready.Answer, legacy
-        classify state, pending, red); an unreadable head is a Stop."""
+    def main_reading(self, mruns=None) -> "dict[str, str] | None":
+        """main's tip's latest completed run per context, as head_ready.class_red
+        reads it ({name: "green" | "red" | "cancelled"}), over <mruns> when a
+        caller already read them, else read here; None when unreadable."""
+        if mruns is None:
+            tip = self.out("gh", "api", f"repos/{self.repo}/commits/{self.base}", "--jq", ".sha")
+            mruns = self._check_runs(tip) if is_sha(tip) else None
+        if mruns is None:
+            return None
+        done = latest_runs([c for c in mruns if c.get("status") == "completed"])
+        return {n: "cancelled" if c.get("conclusion") == "cancelled" else run_state(c) for n, c in done.items()}
+
+    def pr_body(self, pr: int) -> "str | None":
+        """#<pr>'s body; None when unreadable."""
+        code, body = self.run(["gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "body", "--jq", ".body"])
+        return None if code else body
+
+    def readiness_facts(self, sha: str, pr: int, runs=None, req=None, row=None, main=None, body=None):
+        """THE gathering of head_ready's facts at <sha>, the head of <pr>
+        (R11-INSTR-head-readiness): the head's runs through `classify_at` and
+        `introduced`, `approval_owed`, the pull request's live head and merge
+        state, and main's tip's reading taken only when the head carries a red,
+        so a green head costs no extra call. A caller's reads are spared:
+        <runs>, <req>, <row> (a list row holding headRefOid and
+        mergeStateStatus), <main> (a zero-argument reader of `main_reading`'s
+        shape, which a per-pass caller memoises) and <body> (`pr_body`'s shape),
+        read only when a required red is inherited, to name it (head_ready.named_in). Returns
+        (head_ready.Facts, legacy classify state, pending, red); an unreadable
+        head is a Stop."""
         import head_ready as hr
         runs = self._check_runs(sha) if runs is None else runs
         if runs is None:
@@ -2707,34 +2735,35 @@ class Train:
         why = approval_owed(self, pr, sha, runs, req) if state == "red" else None
         last = latest_runs(runs)
         reds = sorted(n for n, c in last.items() if run_state(c) == "red")
-        main = None
-        if reds or intro:
-            tip = self.out("gh", "api", f"repos/{self.repo}/commits/{self.base}", "--jq", ".sha")
-            mruns = self._check_runs(tip) if is_sha(tip) else None
-            if mruns is not None:
-                done = latest_runs([c for c in mruns if c.get("status") == "completed"])
-                main = {n: "cancelled" if c.get("conclusion") == "cancelled" else run_state(c)
-                        for n, c in done.items()}
+        main_at = (main or self.main_reading)() if reds or intro else None
         concl = {n: last[n].get("conclusion") or "" for n in reds}
-        required_reds = {} if why else {n: hr.class_red(n, concl[n], main, PR_ONLY) for n in red}
+        required_reds = {} if why else {n: hr.class_red(n, concl[n], main_at, PR_ONLY) for n in red}
         if intro:
             required_reds[SELFTESTS] = hr.INTRODUCED
+        named = hr.named_in((body or self.pr_body)(pr), required_reds) if hr.INHERITED in required_reds.values() else ()
         judged_req = set(judged(req))
-        other = {n: hr.class_red(n, concl[n], main, PR_ONLY) for n in reds
+        other = {n: hr.class_red(n, concl[n], main_at, PR_ONLY) for n in reds
                  if n not in judged_req and n not in required_reds}
-        row = {}
-        raw = self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "headRefOid,mergeStateStatus")
-        try:
-            row = json.loads(raw) if raw else {}
-        except ValueError:
-            row = {}
-        live = str(row.get("headRefOid") or "")
+        raw = ""
+        if row is None:
+            raw = self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "headRefOid,mergeStateStatus")
+            try:
+                row = json.loads(raw) if raw else {}
+            except ValueError:
+                row = {}
+        live = str(row.get("headRefOid") or "") if isinstance(row, dict) else ""
         if not is_sha(live):
             raise Stop("head", f"could not read #{pr}'s live head: {raw[:120]}")
         facts = hr.Facts(asked=sha, live=live, merge_state=str(row.get("mergeStateStatus") or ""),
-                         required_reds=required_reds, other_reds=other,
+                         required_reds=required_reds, other_reds=other, named=frozenset(named),
                          pending=tuple(pending) + ((SELFTESTS,) if intro is None else ()), approval=why)
-        return hr.decide(facts, stage), state, pending, red
+        return facts, state, pending, red
+
+    def readiness(self, sha: str, pr: int, stage: str, runs=None, req=None, row=None, main=None, body=None):
+        """`readiness_facts` at <sha> answered for <stage>: (head_ready.Answer,
+        legacy classify state, pending, red)."""
+        facts, state, pending, red = self.readiness_facts(sha, pr, runs, req, row, main, body)
+        return stage_answer(facts, stage), state, pending, red
 
     def wait_ci(self, h: str, only: "list[str] | None" = None,
                 beat: "str | None" = None) -> list[str]:
@@ -10243,7 +10272,7 @@ def _state_self_test(check, go, merged, throwaway_git_init) -> None:
           cli([cr("fast", "in_progress"), cr("pr-contract")])[0] == 3 and cli(red_pc, "")[0] == 2)
     # R11-INSTR-head-readiness part A: `classify --stage` asks head_ready's table
     # through `Train.readiness`; main's tip runs are read only when the head is red.
-    def stage_cli(head_runs, main_runs, stage, ms="CLEAN", live="a" * 40, steps=None) -> "tuple[int, str, list]":
+    def stage_cli(head_runs, main_runs, stage, ms="CLEAN", live="a" * 40, steps=None, body="") -> "tuple[int, str, list]":
         calls = []
 
         def fake_run(argv, cwd=ROOT, stdin=None):
@@ -10259,7 +10288,7 @@ def _state_self_test(check, go, merged, throwaway_git_init) -> None:
             if "/rulesets" in a:
                 return gh_read.fake_ruleset(argv, "7", "fast\npr-contract\n")
             if argv[:3] == ["gh", "pr", "view"]:
-                return 0, json.dumps({"headRefOid": live, "mergeStateStatus": ms})
+                return 0, body if "body" in argv else json.dumps({"headRefOid": live, "mergeStateStatus": ms})
             return 1, "unexpected"
         saved, buf = Train._run, io.StringIO()
         Train._run = staticmethod(fake_run)
@@ -10293,6 +10322,16 @@ def _state_self_test(check, go, merged, throwaway_git_init) -> None:
           "at UNSTABLE is GREEN at merge, named with its class",
           rc_m == 1 and "cause: moved" in out_m and rc_d == 1 and "cause: conflict" in out_d
           and rc_g == 0 and "reds: composed=inherited" in out_g)
+    import head_ready as hr  # part E: Facts.named from the body, through a copy of the table admitting row R at verdict
+    _dec, rowr = hr.decide, tuple((c, {**v, "verdict": (hr.READY, None)}) if c == "inherited-named" else (c, v) for c, v in hr.TABLE)
+    hr.decide = lambda f, s, table=rowr: _dec(f, s, table)
+    try:
+        named = [stage_cli(red_fast, [cr("fast", conclusion="failure")], "verdict", body=b)[0]
+                 for b in ("## Red checks\n\nfast: main's own\n", "## Red checks\n\nnone\n")]
+    finally:
+        hr.decide = _dec
+    check("part E classify --stage: an inherited red the body's ## Red checks names is Facts.named (row R admitted in "
+          "a copy of the table: GREEN rc 0); null: the body naming none stays RED rc 1", named == [0, 1])
     check("A classify without --stage prints exactly today's line (no stage suffix)",
           "stage:" not in cli(red_pc)[1] and cli(red_pc)[1].startswith("RED "))
     # The Train.readiness paths fix review 4027 named, each by a mutant the checks above miss.
diff --git a/tools/audit/seat/open_driver.py b/tools/audit/seat/open_driver.py
index 4a4ef28bf2..97cb4a1e81 100644
--- a/tools/audit/seat/open_driver.py
+++ b/tools/audit/seat/open_driver.py
@@ -222,8 +222,10 @@ class World:
         rc = d / f"t-{stem(topic)}.rc"
         rc.unlink(missing_ok=True)
         # Paths and the topic travel as arguments, never as shell text: a ref name may hold `$(...)`.
-        cmd = 'o=$0; l=$1; r=$2; shift 2; bash "$o" "$@" > "$l" 2>&1; echo $? > "$r"'
-        argv = ["bash", "-c", cmd, str(self.opener), str(d / f"t-{stem(topic)}.log"), str(rc), topic, sha, title, group]
+        # Errexit, as countermeasure B requires of every `bash -c` outside INERT; the opener's
+        # status is caught by `||`, so a failed open still writes its rc rather than none.
+        cmd = 'o=$0; l=$1; r=$2; shift 2; s=0; bash "$o" "$@" > "$l" 2>&1 || s=$?; echo $s > "$r"'
+        argv = ["bash", "-e", "-c", cmd, str(self.opener), str(d / f"t-{stem(topic)}.log"), str(rc), topic, sha, title, group]
         return subprocess.Popen(argv, cwd=self.repo, start_new_session=True, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).pid
 
diff --git a/tools/audit/seat/open_driver_selftest.py b/tools/audit/seat/open_driver_selftest.py
index 7d60e7be51..e51463e2d7 100644
--- a/tools/audit/seat/open_driver_selftest.py
+++ b/tools/audit/seat/open_driver_selftest.py
@@ -543,6 +543,16 @@ def run():
             check(f"launch {topic!r}: topic arrives as one argument", argsf.exists() and argsf.read_text() == f"{topic}|{sha('1')}|T x|G|")
             check(f"launch {topic!r}: log written", rd(sd / "open-driver" / f"t-{od.stem(topic)}.log") == "ran\n")
         check("launch: no topic executed as shell code", not marker.exists() and not list(Path(tmp).rglob("INJECTED")))
+        # a failing opener: its status reaches the rc file under the launcher's errexit, not a missing file (-1)
+        opener.write_text("echo refused; exit 3\n")
+        rcf = sd / "open-driver" / f"t-{od.stem('r10-fails')}.rc"
+        wl.launch("r10-fails", sha("1"), "T", "G")
+        for _ in range(100):
+            if rcf.exists() and rcf.read_text().strip():
+                break
+            time.sleep(0.1)
+        check("launch: a failing opener's rc file reads its status 3", rcf.exists() and rcf.read_text().strip() == "3")
+        check("launch: a failing opener's log written", rd(sd / "open-driver" / "t-r10-fails.log") == "refused\n")
 
     # a slash topic end to end: run_pass launches it through the real World.launch, a later pass reaps its result
     class Slash(Fake):
diff --git a/tools/audit/seat/orchestrator_tick.py b/tools/audit/seat/orchestrator_tick.py
index 89c382e557..730107b69a 100644
--- a/tools/audit/seat/orchestrator_tick.py
+++ b/tools/audit/seat/orchestrator_tick.py
@@ -110,6 +110,7 @@ from __future__ import annotations
 import argparse
 import datetime
 import fnmatch
+import functools
 import hashlib
 import importlib.util
 import json
@@ -128,7 +129,6 @@ ROOT = Path(__file__).resolve().parents[3]
 RULESET = "main-protect-checks"
 STUCK_FACTOR = 2  # a lane pending past this many critical-path medians is stuck (ETA and WAITING share it)
 RECUT_BLOCKED = 3          # the owner's three-round rule: the third blocked verdict owes a re-cut
-GATE_CONTEXTS = {"gate", "pr-contract"}  # the contexts an early-gate race reddens
 #: Per merge_train.py (its self-test pins the two equal): under the umbrella
 #: the one required context, `gate`, is written by a dispatch too, so nothing
 #: is PR-only (R10-CI-LAYOUT P2b).
@@ -758,7 +758,9 @@ class Tick:
             for kind, a, b in lg.verdict_levels(
                     [p for p in prs if str(p["number"]) in self._readback], self._readback, newest, dispatched or {},
                     pw.parse_verdict, self._reviewer_ref_age, self._probe_ref, self._handoff_newer, self._carries,
-                    {n for n, u in getattr(self, "_unsettled", {}).items() if u}):
+                    {n for n, u in getattr(self, "_unsettled", {}).items() if u},
+                    {n: mt.stage_answer(got[0], "merge").answer for (n, hd), got in getattr(self, "_ready", {}).items()
+                     if got[0] is not None and any(p["number"] == n and p.get("headRefOid") == hd for p in prs)}):
                 if kind == "unreadable":
                     self.unreadable(S, a, b)
                 else:
@@ -1216,51 +1218,57 @@ class Tick:
             self.line(S, "obligations ledger: closed this pass "
                       + " ".join(f"{k}={v}" for k, v in sorted(closed.items())))
 
-    def _approval_owed(self, n: int, head: str, runs: list, req: list) -> "str | None":
-        """merge_train.approval_owed over this head's check runs and required
-        list, its reads (the gate logs included, #3073) routed through this
-        tick's own gh and git (P345): the one owner
-        of K15 (d)'s raise exception, asked, never restated. A head that
-        cannot be fetched, or any failed read, is None: not reviewable."""
-        if self.git(["fetch", "-q", "origin", head])[0]:
-            return None
-
-        def run(argv, cwd=None, stdin=None):
-            if argv[:1] == ["gh"]:
-                return self.gh(argv[1:])
-            return self.git(argv[1:]) if argv[:1] == ["git"] else (1, "the tick runs gh and git only")
-        try:
-            t = mt.Train(self.repo, Path("."), None, "", (), 0, run=run, log=lambda _m: None)
-            return mt.approval_owed(t, n, head, runs, req)
-        except (mt.Stop, OSError, ValueError):  # fail closed: an unread raise is not reviewable
-            return None
-
-    def _classify_red(self, head: str, runs: list, req: list) -> bool:
-        """True unless merge_train's own classify reads this head as other than RED
-        (a deferral red beside a busy run is WAIT there; carry 9, P455). Fail
-        closed to the tick's gate-conclusion reading: an unread classify is RED."""
-        return self._classify_reading(head, runs, req)[0] == "red"
+    def _train(self):
+        """merge_train's Train over this tick's gh and git, one per pass, main's tip read once (`_main_at`)."""
+        if "_mt" not in self.__dict__:
+            def run(argv, cwd=None, stdin=None):
+                if argv[:1] == ["gh"]:
+                    return self.gh(argv[1:])
+                return self.git(argv[1:]) if argv[:1] == ["git"] else (1, "the tick runs gh and git only")
+            self._mt = mt.Train(self.repo, Path("."), None, "", (), 0, run=run, log=lambda _m: None)
+            tip = getattr(self, "_main_sha", "")  # the pass's own read; MAIN re-reads these runs as a 304
+            self._main_at = functools.cache(lambda: self._mt.main_reading(self.check_runs(tip) if mt.is_sha(tip) else None))
+        return self._mt
 
     def _classify_reading(self, head: str, runs: list, req: list) -> tuple:
-        """merge_train's `classify_at` at <head> (the deferral-aware reading: a
-        gate red beside a busy run or a settling sweep is WAIT), the only read of
-        a required conclusion in this module (P436's barrier). An unread classify
-        falls to the raw `classify`: a red stays red."""
-        def run(argv, cwd=None, stdin=None):
-            if argv[:1] == ["gh"]:
-                return self.gh(argv[1:])
-            return self.git(argv[1:]) if argv[:1] == ["git"] else (1, "the tick runs gh and git only")
+        """merge_train's `classify_at` where no stage is judged (main's tip, the stall listing); unread: raw `classify`."""
         try:
-            t = mt.Train(self.repo, Path("."), None, "", (), 0, run=run, log=lambda _m: None)
-            return t.classify_at(head, runs, req)
+            return self._train().classify_at(head, runs, req)
         except (mt.Stop, OSError, ValueError):
             return mt.classify(self.latest(runs or []), req, mt.FINAL)
 
+    def _readiness(self, pr: dict, runs: list, req: list) -> tuple:
+        """`Train.readiness_facts` at <pr>'s head over one_pr's runs and list row (R11-INSTR-head-readiness
+        part E), the review and merge readers' one gathering, memoised per (pull request, head) apart from
+        `_carries`': (head_ready.Facts | None, classify state, pending, red), the body read through this pass's
+        memo; an unfetched head or a failed read is no Facts, `_classify_reading`'s state."""
+        key, memo = (pr["number"], pr.get("headRefOid") or ""), self.__dict__.setdefault("_ready", {})
+        if key in memo:
+            return memo[key]
+        red = any(mt.run_state(c) == "red" for c in self.latest(runs).values())
+        try:
+            got = None if red and self.git(["fetch", "-q", "origin", key[1]])[0] else \
+                self._train().readiness_facts(key[1], key[0], runs, req, pr, self._main_at, lambda n: self._body(n)[0])
+        except (mt.Stop, OSError, ValueError):
+            got = None
+        memo[key] = got or (None, *self._classify_reading(key[1], runs, req))
+        return memo[key]
+
+    def _body(self, n: int) -> tuple:
+        """#<n>'s body, read once per pass: (body, "") or (None, why) unreadable."""
+        memo = self.__dict__.setdefault("_bodies", {})
+        if n not in memo:
+            code, o = self.gh(["pr", "view", str(n), "--repo", self.repo, "--json", "body", "--jq", ".body"])
+            memo[n] = (None, o.strip()[-100:]) if code else (o, "")
+        return memo[n]
+
     def one_pr(self, S: str, pr: dict, verdict: "str | None",
                required: "list[str] | None") -> None:
         n, head = pr["number"], pr.get("headRefOid") or ""
         runs = self.check_runs(head)
         self._unsettled = getattr(self, "_unsettled", {})
+        req = (getattr(self, "_req_pr", None) or required) if required is not None else None
+        got = self._readiness(pr, runs, req) if runs and req is not None else None  # the one gathering
         if runs is None:
             self.unreadable(S, f"check runs at #{n}", "api read failed")
             run, red = [], []
@@ -1269,10 +1277,7 @@ class Tick:
             latest = self.latest(runs)
             _, run, red = self.judge(latest)
             self._unsettled[n] = bool(run or red or not runs)
-            self._red = getattr(self, "_red", {})
-            self._red[n] = list(red)
-            if red and required is not None and not self._classify_red(head, runs, required):
-                self._red[n] = []
+            self.__dict__.setdefault("_red", {})[n] = [] if got and got[1] != "red" else list(red)  # classify keeps
             if not runs:
                 self.line(S, f"#{n}: ZERO check runs at head (the bot-push "
                              "shape: run approve_held_runs.sh, not a fixer)",
@@ -1290,31 +1295,15 @@ class Tick:
                                  f"{', '.join(absent)} (settled? re-dispatch)",
                               flag=True)
         if run and runs:
-            pend = getattr(self, "_pending", None)
-            if pend is None:
-                pend = self._pending = {}
             lat = self.latest(runs)
-            for nm in run:
-                pend[(n, nm)] = (lat[nm].get("started_at"), head)
-        if red and required is not None:
-            req = getattr(self, "_req_pr", None) or required
-            req_red = self._classify_reading(head, runs or [], req)[2]
-            owed = self._approval_owed(n, head, runs or [], req) if req_red else None
-            if owed:
-                self.line(S, f"#{n}: RAISE APPROVAL OWED at {head[:8]}: review it, then approve "
-                             "under the owner or the mandate (0013) -- not its fixer (K15 (d)): "
-                             f"{owed}", flag=True)
-            elif req_red and run and set(req_red) <= GATE_CONTEXTS:
-                self.line(S, f"#{n}: gate race at {head[:8]}: {', '.join(req_red)} red while "
-                             f"{', '.join(run)} still run -- a deferral red the gate sweep "
-                             "(gate-sweep.yml) re-runs once they settle: no hand re-run",
-                          flag=True)
-            elif req_red:
-                self.line(S, f"#{n}: NOT REVIEWABLE at {head[:8]}: required "
-                             f"{', '.join(req_red)} concluded red -- back to its "
-                             "fixer, never a reviewer (K15 (d))", flag=True)
-        if red:
-            latest = self.latest(runs or [])
+            self.__dict__.setdefault("_pending", {}).update({(n, nm): (lat[nm].get("started_at"), head) for nm in run})
+        ans = mt.stage_answer(got[0], "review") if got and got[0] else None
+        if red and got:
+            lg = _module("ledger_tick", "tools/audit/seat/ledger.py")
+            text = lg.review_level(n, head, got[0], ans, got[3], run) if lg else None
+            if text or lg is None:
+                self.line(S, text or "UNREADABLE: review level (tools/audit/seat/ledger.py absent)", flag=True)
+        if red:  # judged from `latest`, read above
             for name in red:
                 if (latest.get(name, {}).get("conclusion") or "") in NONSTANDARD:
                     self.line(S, f"#{n}: rerun {name} on PR #{n} "
@@ -1323,29 +1312,26 @@ class Tick:
                                  "invisibly", flag=True)
         # GREEN is `classify_at`'s reading over the required contexts (P436's barrier;
         # carry 2): every lane concluded green also reads WAIT while a required one has no run.
-        reading = (self._classify_reading(head, runs, getattr(self, "_req_pr", None) or required)
-                   if not run and not red and runs and required is not None else None)
+        reading = got if not run and not red else None
+        waits = ans.waits if ans is not None and ans.answer == "pending" else reading[2] if reading else ()
         # RED names only the reds classify keeps (`_red`); a gate red it defers
         # (WAIT beside a busy run) reads RUN, never RED (carry 1 (i)).
         kept = self._red.get(n, red) if runs is not None else red
         busy = run + [r for r in red if r not in kept]
         state = (f"RUN:{','.join(busy)}" if busy else f"RED:{','.join(kept)}" if kept else
-                 "GREEN" if reading is not None and reading[0] == "green" else
-                 f"WAIT:{','.join(reading[1])}" if reading is not None else "UNJUDGED")
+                 "GREEN" if reading is not None and reading[1] == "green" and not waits else
+                 f"WAIT:{','.join(waits)}" if reading is not None else "UNJUDGED")
         self.line(S, f"#{n} [{pr.get('headRefName')}] {state}")
         # Only a red in the set `merge_train.py owed-reds` prints is owed an
         # answer (defect-root-cause.md); an unreadable set keeps every red.
-        req = (getattr(self, "_req_pr", None) or required) if required is not None else None
         owed = mt.judged(mt.gating_names(req)) if req is not None else red
         owed_red = [r for r in red if r in owed]
         if owed_red:
-            code, o = self.gh(["pr", "view", str(n), "--repo", self.repo,
-                               "--json", "body", "--jq", ".body"])
-            if code:
-                self.unreadable(S, f"body of #{n}", o.strip()[-100:])
+            body, why = self._body(n)
+            if body is None:
+                self.unreadable(S, f"body of #{n}", why)
             else:
-                missing = [r for r in owed_red
-                           if r not in self.body_section(o, "Red checks")]
+                missing = [r for r in owed_red if r not in self.body_section(body, "Red checks")]
                 if missing:
                     self.line(S, f"#{n}: RED unanswered in ## Red checks: "
                                  f"{', '.join(missing)}", flag=True)
@@ -1908,8 +1894,8 @@ class Tick:
 
     # ---------------------------------------------------------------- MAIN
     def main(self) -> None:
-        S = "MAIN"
-        code, o = self.gh(["api", f"repos/{self.repo}/commits/main", "--jq", ".sha"])
+        S = "MAIN"  # the pass's own read of the tip when run() made one (the PRS gathering's too)
+        code, o = (0, self._main_sha) if getattr(self, "_main_sha", "") else self.gh(["api", f"repos/{self.repo}/commits/main", "--jq", ".sha"])
         tip = o.strip() if code == 0 else ""
         if not tip:
             self.unreadable(S, "main's tip", o.strip()[-120:] or "api read failed")
@@ -2858,8 +2844,8 @@ class Tick:
             self.sections.setdefault(s, [])
         req = None
         if "MAIN" in todo and "PRS" in todo:
-            code, o = self.gh(["api", f"repos/{self.repo}/commits/main",
-                               "--jq", ".sha"])
+            code, o = self.gh(["api", f"repos/{self.repo}/commits/main", "--jq", ".sha"])
+            self._main_sha = o.strip() if code == 0 else ""
             if code == 0 and o.strip():
                 req = self.required("MAIN")
             # the mandate read lands before PRS: the stale-review and
@@ -3130,13 +3116,6 @@ def self_test() -> int:
         git.on(("--first-parent", f"-{UNRECORDED_SCAN}"), out=fp_log(merges))
         git.on(("--merges", "--format=%H %s"), out=two)
         git.on(("--first-parent",), out=fp_log(rows))
-        git.on(("grep",), rc=0 if grep_rows else 1, out=grep_rows or "")
-        git.on(f"origin/main:{PLAN}", out=plan_text)
-        git.on(("show", "-s"), out=head_commit_at or iso(NOW - datetime.timedelta(hours=2)))
-        git.on(("--format=%H %ct %s",),
-               out=f"{policy_now or 'f' * 40} {int(NOW.timestamp())} the policy subject")
-        git.on(("rev-list", "--count", f"{handover}..origin/main"),
-               out=str(behind_handover))
         git.on(("cat-file", "-e"), rc=1)  # rows missing unless a stub says otherwise
         kw.setdefault("relay_log", os.devnull)  # hermetic: never the host's relay log
         if "state_dir" not in kw:  # nor its opener's state: a present, empty open-driver dir
@@ -4411,9 +4390,8 @@ def self_test() -> int:
                 (f"NOT REVIEWABLE {'names pr-contract' if want else 'absent'}",
                  (len(nr) == 1 and "pr-contract" in nr[0]) if want else not nr)])
             total, failed = total + a, failed + f
-        # carry 9 at the level that prints it: one_pr clears _red[n] when merge_train's
-        # classify reads WAIT; red stands on a RED read (null control) and on an
-        # unread classify (mt.Stop: fail closed).
+        # carry 9 and P436 through one_pr's one gathering: a classify_at WAIT clears _red[n] and raises no NOT REVIEWABLE
+        # or race line; a RED read (null control) and an unread classify (mt.Stop: fail closed) keep and raise it.
         def _stop(self, h, runs, req):
             raise mt.Stop("classify", "unread")
         _was9 = mt.Train.classify_at
@@ -4422,14 +4400,17 @@ def self_test() -> int:
                                       ("RED keeps it (null control)", lambda self, h, runs, req: ("red", [], ["gate"]), ["gate"]),
                                       ("an unread classify keeps it", _stop, ["gate"])):
                 mt.Train.classify_at = stub
-                t = tick(prs=[pr_obj(77, H1)], runs_at={H1: [run_obj("gate", conclusion="failure")]})
+                t = tick(prs=[pr_obj(77, H1)], runs_at={H1: [run_obj("gate", conclusion="failure")]},
+                         bodies={77: "## Red checks\n\ngate: x\n"})
                 t.one_pr("PRS", pr_obj(77, H1), None, ["gate"])
                 line = [l["text"] for l in t.sections["PRS"] if l["text"].startswith("#77 [")]
+                raised = [x["text"] for x in t.findings if x["text"].startswith(("#77: NOT REVIEWABLE", "#77: gate race"))]
                 state = "RED:gate" if want else "RUN:gate"
-                a, f = check(f"carry 9 one_pr: {label}", [
+                a, f = check(f"carry 9 / P436 one_pr: {label}", [
                     (f"_red[77] is {want}", t._red.get(77) == want),
                     (f"the state line reads {state} (carry 1 (i): RED names only the reds classify keeps)",
-                     [x.split("] ", 1)[-1] for x in line] == [state])])
+                     [x.split("] ", 1)[-1] for x in line] == [state]),
+                    ("the required red is " + ("raised" if want else "not raised"), bool(raised) == bool(want))])
                 total, failed = total + a, failed + f
         finally:
             mt.Train.classify_at = _was9
@@ -4489,31 +4470,43 @@ def self_test() -> int:
                  (len(gr) == 1 and "gate-sweep.yml" in gr[0] and "GATE_WAIT_MAX_S" not in gr[0]) if want else not gr),
                 ("NOT REVIEWABLE " + ("absent" if want else "present"), bool(nr) != want)])
             total, failed = total + a_, failed + f_
-        # P436 barrier: the required-red line reads the deferral-aware classify_at, so a gate red
-        # that merge_train reads WAIT (a busy run at the head) raises no NOT REVIEWABLE or race line.
-        _was_ca = mt.Train.classify_at
+        # R11-INSTR-head-readiness part E: one_pr's review line is head_ready's review answer. #79's red, also
+        # red at main's tip and named, is NOT REVIEWABLE under today's row R, reviewable with its review cell
+        # flipped; null: #80's red only at the head is NOT REVIEWABLE under both. e1/e2: main's tip read once.
+        import head_ready as hr
+        _dec, r_ = hr.decide, (lambda x, c="success": run_obj(x, conclusion=c))
+        flip = tuple((c, {**v, "review": (hr.READY, None)}) if c == "inherited-named" else (c, v) for c, v in hr.TABLE)
         try:
-            for label, got, want_quiet in (("WAIT", ("wait", ["gate"], []), True),
-                                           ("null: RED", ("red", [], ["gate"]), False)):
-                mt.Train.classify_at = lambda self, h, runs, req, got=got: got
-                t = tick(prs=[pr_obj(77, H1)], required_names=("gate",),
-                         runs_at={H1: [run_obj("gate", conclusion="failure")]},
-                         bodies={77: "## Red checks\n\ngate: x\n"})
-                t.one_pr("PRS", pr_obj(77, H1), None, t.required("PRS"))
-                txt = [x["text"] for x in t.findings if x["text"].startswith("#77:")]
-                quiet = not any("NOT REVIEWABLE" in x or "gate race" in x for x in txt)
-                a_, f_ = check(f"P436 one_pr reads classify_at: {label}", [
-                    ("required red " + ("not raised" if want_quiet else "raised"), quiet == want_quiet)])
+            for label, table, want79 in (("row R today", None, ["red-inherited)"]), ("row R flipped", flip, [])):
+                hr.decide = _dec if table is None else (lambda f, s, table=table: _dec(f, s, table))
+                t = tick(prs=[pr_obj(79, H2), pr_obj(80, V)], runs_at={H2: [r_("tests", "failure"), r_("closures")],
+                         V: [r_("tests"), r_("closures", "failure")], H1: [r_("tests", "failure"), r_("closures")]},
+                         bodies={79: "## Red checks\n\ntests: x\n", 80: "## Red checks\n\nclosures: x\n"})
+                t.run(only=["PRS", "MAIN"])  # PRS runs before MAIN: the gathering reads run()'s own read of main's tip
+                t.one_pr("PRS", pr_obj(79, H2), None, t.required("PRS"))  # #79 again: the memo answers
+                nr = lambda n: sorted({x["text"].rsplit(" (cause: ", 1)[-1] for x in t.findings
+                                       if x["text"].startswith(f"#{n}: NOT REVIEWABLE")})
+                reads = [c for c in t._gh.calls if any(a.endswith("/commits/main") or f"commits/{H1}/" in a for a in c)]
+                reads += [c for c in t._git.calls if c == ["fetch", "-q", "origin", H2]]  # the gathering's own fetch
+                a_, f_ = check(f"part E one_pr reads head_ready's review answer: {label}", [
+                    (f"#79 NOT REVIEWABLE causes {want79}", nr(79) == want79),
+                    ("null: #80 NOT REVIEWABLE with cause red-introduced", nr(80) == ["red-introduced)"]),
+                    ("one commits/main read a pass; main's tip runs read once by the gathering, once by MAIN; #79 fetched "
+                     "and gathered once; the memo keyed (pull request, head), apart from _carries'", len(reads) == 4 and sorted(getattr(t, "_ready", {})) ==
+                     [(79, H2), (80, V)] and getattr(t, "_ready", None) is not getattr(t, "_carry_memo", None))])
                 total, failed = total + a_, failed + f_
         finally:
-            mt.Train.classify_at = _was_ca
+            hr.decide = _dec
         # Carry 2 (P436 residual a): GREEN on the board and in the throughput stall is classify_at's
         # reading over the required contexts, never the per-lane run_state alone: every lane at the
         # head concluded green while a required context has no run yet is WAIT, not GREEN.
         both = [run_obj("tests"), run_obj("closures")]
-        for label, runs, want in (("a required context with no run reads WAIT", [run_obj("tests")], "WAIT:closures"),
-                                  ("null: every required context green reads GREEN", both, "GREEN")):
+        for label, runs, want, unread in (("a required context with no run reads WAIT", [run_obj("tests")], "WAIT:closures", 0),
+                                          ("null: every required context green reads GREEN", both, "GREEN", 0),
+                                          ("part E, the gathering unread: classify's pending", [run_obj("tests")], "WAIT:closures", 1)):
             t = tick(prs=[pr_obj(78, H1)], runs_at={H1: runs})
+            if unread:  # a failed gathering falls to `_classify_reading`: WAIT names its pending, never its reds
+                t._train().readiness_facts = lambda *a, **k: (_ for _ in ()).throw(mt.Stop("head", "unread"))
             t.one_pr("PRS", pr_obj(78, H1), None, t.required("PRS"))
             got = [l["text"] for l in t.sections["PRS"] if l["text"].startswith("#78 [fix/78] ")]
             a_, f_ = check(f"carry 2 one_pr state line: {label}", [
@@ -4621,15 +4614,6 @@ def self_test() -> int:
                          refs=[("handoff-wip/82", "e" * 40)], cts={"e" * 40: 5})
         t_c, o_c = oboard2([(82, "BLOCKED", [], 0)], red={82: ["gate"]},
                            fired=f"{iso(NOW - timedelta(hours=9))} FIRED payload-fix-82-r5.json\n")
-        # carry 9 (P455): the red-unowned level reads merge_train's classify, not the gate conclusion
-        _was = mt.Train.classify_at
-        try:
-            mt.Train.classify_at = lambda self, h, runs, req: ("wait", ["gate"], [])
-            c9_wait = t_c._classify_red("a" * 40, [], ["gate"])
-            mt.Train.classify_at = lambda self, h, runs, req: ("red", [], ["gate"])
-            c9_red = t_c._classify_red("a" * 40, [], ["gate"])
-        finally:
-            mt.Train.classify_at = _was
         # P279: PARK lines after the last STARTED; P265 train bucket; card 8 re-cut
         pk = "STARTED train.sh pid 1 over #83\nPARK #83 preflight: policy\nTRAIN DONE\n"
         _, o_pk = oboard2([(83, "CLEAN", [f"Fix review: merge {h(83)}"], 5)], queue_v={83: h(83)}, train=pk)
@@ -4749,8 +4733,6 @@ def self_test() -> int:
              ("null: blocked at head for 1 h (inside the round) prints nothing", o_null == []),
             ("every open PR has exactly one bucket (count line sums to the PRs read)",
              bk.startswith("buckets: ") and sum(int(x.rsplit(" ", 1)[1]) for x in bk[9:].split(", ")) == 3),
-            ("carry 9: a deferral red classify reads WAIT is not red-unowned; a real RED still is (null control)",
-             c9_wait is False and c9_red is True),
             ("carry 6 arm (a): a payload-file FIRED line inside the window is a seat on it", o_a == []),
             ("carry 6 arm (b): handoff-wip moved inside the window is a seat on it", o_b == []),
             ("carry 6 null (c): neither, or a fire outside the window, is RED-UNOWNED",
@@ -5331,6 +5313,19 @@ def self_test() -> int:
         ], unsettled=(68, 69))
         otx = [l["text"] for l in owed]
         lvl = lambda n: [x for x in otx if x.startswith(("APPROVAL-OWED", "UNLEVELLED", "MERGE-READY")) and f"#{n} " in x]
+        # Part E level: the tick passes one_pr's merge-stage word beside the merge state. An UNSTABLE merge-verdicted
+        # head whose required red main's tip cannot class (unread) prints no MERGE-READY; null: green prints it.
+        for label, concl, want in (("a required red, main unread", "failure", False), ("null: green", "success", True)):
+            b81 = [pr_obj(81, h(81), ms="UNSTABLE")]
+            t = tick(prs=b81, runs_at={h(81): [run_obj("tests", conclusion=concl), run_obj("closures")]},
+                     gh_extra=[("commits/main", 1, "HTTP 502"), (("issues/81/comments?per_page=100",), 0,
+                                                                 json.dumps([vc(181, f"Fix review: merge {h(81)}")]))])
+            t.one_pr("PRS", b81[0], None, t.required("PRS"))
+            t._unsettled = {}  # the level's word decides, not one_pr's unsettled skip
+            t.verdict_levels("PRS", b81)
+            a_, f_ = check(f"part E level: {label}", [("MERGE-READY " + ("printed" if want else "absent"), want == any(
+                l["text"].startswith("MERGE-READY: #81 ") for l in t.sections.get("PRS", [])))])
+            total, failed = total + a_, failed + f_
         # P328: REVIEW STALLED, git only. {pr: minutes since the dispatch ref's tip}
         (tmp / "bus-st").mkdir()
         st_ages = {70: 100, 71: 30, 72: 100, 73: 100, 74: 100, 75: 100}
@@ -5984,6 +5979,8 @@ def self_test() -> int:
             ("all eight sections measured",
              set(rep["sections"]) == {"TRAIN", "PRS", "ETA", "WORKERS",
                                       "PLAN", "MAIN", "STATE", "REPLAN"}),
+            ("part E (e1): one read of main's tip a pass, MAIN reusing run()'s",
+             sum("repos/o/r/commits/main" in c for c in t._gh.calls) == 1),
         ])
         total, failed = total + a, failed + f
 
diff --git a/tools/audit/seat/proof_watch.py b/tools/audit/seat/proof_watch.py
index c65dce5056..710dc6f8ac 100644
--- a/tools/audit/seat/proof_watch.py
+++ b/tools/audit/seat/proof_watch.py
@@ -232,7 +232,12 @@ class Watcher:
         """merge_train's Train over this watch's runner: its readers, never copies."""
         return _train().Train(self.repo, state=self.state, mandate=None,
                               role="proof-watch", ignore=(), min_runs=0,
-                              run=self.run, sleep=self.sleep, log=self.say, wall=self.wall)
+                              run=self._train_run, sleep=self.sleep, log=self.say, wall=self.wall)
+
+    def _train_run(self, argv: list[str], cwd: Path | None = None, stdin: str | None = None) -> tuple[int, str]:
+        """This watch's runner under the Train's signature (`Train.out` passes stdin);
+        the watch feeds no command input, so a stdin is refused, never dropped."""
+        return (1, "proof_watch: no command input") if stdin is not None else self.run(argv, cwd)
 
     def required_names(self) -> list[str]:
         """The ruleset's required contexts, through merge_train's own reader."""
@@ -244,11 +249,19 @@ class Watcher:
             raise Abort(f"required contexts unreadable, no merge is judged "
                         f"against a guessed list: {e.step}: {e.why}") from e
 
-    def required_state(self) -> tuple[list[str], list[str]]:
-        # A red gate that is an edit run's deferral, while gate.py's `busy`
-        # names a code run at the head, is pending (merge_train.classify_at).
-        _, pending, red = self.train().classify_at(self.sha, self.check_runs(), self.required_names())
-        return red, pending
+    def required_state(self, live: str):
+        """The merge stage's answer at the pinned head (R11-INSTR-head-readiness part E):
+        `Train.readiness` over this watch's runs, the ruleset's list and <live>, the head
+        this poll read, so head_ready's table decides red and pending (a deferral red
+        beside a busy code run is pending there, merge_train.classify_at). The merge
+        state is this watch's own `mergeable` read, after the green."""
+        merge_train = _train()
+        try:
+            return self.train().readiness(self.sha, self.pr, "merge", runs=self.check_runs(),
+                                          req=self.required_names(), row={"headRefOid": live})[0]
+        except merge_train.Stop as e:
+            raise Abort(f"the merge stage is unreadable at {self.sha[:12]}: {e.step}: {e.why}; "
+                        f"nothing merged") from e
 
     # -- the verdict -------------------------------------------------------
 
@@ -367,11 +380,12 @@ class Watcher:
                 if conc != "success":
                     raise Abort(f"named check '{self.check}' did not succeed at "
                                 f"{self.sha[:12]}: conclusion {conc}; nothing merged")
-                red, pending = self.required_state()
-                if red:
-                    raise Abort(f"REQUIRED RED at {self.sha[:12]}: {', '.join(red)}; "
+                ans = self.required_state(live)
+                if ans.answer == "not-ready":
+                    reds = ", ".join(f"{n}={c}" for n, c in sorted(ans.reds.items())) or "none"
+                    raise Abort(f"REQUIRED RED at {self.sha[:12]}: {reds} (cause: {ans.cause}); "
                                 f"nothing merged")
-                if not pending:
+                if ans.answer == "ready":
                     break
             if self.clock() - start > deadline:
                 raise Abort(f"BUDGET EXCEEDED after {self.budget_h}h: '{self.check}' "
@@ -507,6 +521,7 @@ def self_test() -> int:
             self.required = "gate"
             self.ci_runs: list[dict] = []  # the head's ci.yml runs (merge_train's deferral read)
             self.mergeable = "MERGEABLE"
+            self.main_sha, self.main_checks = "", []  # main's tip and its runs (the merge stage's class read)
             self.now = [0.0]
             self.epoch = 0.0  # the wall clock's origin; now[0] advances it
             self.evidence = self.root / "evidence"
@@ -534,6 +549,10 @@ def self_test() -> int:
                 return gh_read.fake_ruleset(argv, "23698884", self.required)
             if any("actions/workflows/ci.yml/runs" in a for a in argv):
                 return 0, "".join(json.dumps(r) + "\n" for r in self.ci_runs)
+            if f"repos/{REPO}/commits/main" in argv:
+                return (0, self.main_sha + "\n") if self.main_sha else (9, "stub: main's tip unread\n")
+            if self.main_sha and any(f"commits/{self.main_sha}/check-runs" in a for a in argv):
+                return 0, "".join(json.dumps(c) + "\n" for c in self.main_checks)
             if any(a.startswith("repos/") and "/check-runs" in a for a in argv):
                 return 0, "".join(json.dumps(c) + "\n" for c in self.checks)
             if "mergeable" in argv:
@@ -688,6 +707,42 @@ def self_test() -> int:
         st("REQUIRED RED" in str(e) and "gate" in str(e), True, "(g) the red context is named")
         st(f.merge_calls, [], "(g) no merge on red")
 
+    # (g5) R11-INSTR-head-readiness part E: the watch's required reading is the merge stage's
+    # answer (head_ready's table through Train.readiness), not a classify of its own. A required
+    # red also red at main's tip aborts under today's table and merges under a copy of the table
+    # that admits an inherited red at merge; null: the same red only at the head (introduced)
+    # aborts under both, naming its cause.
+    import head_ready as hr
+    _dec = hr.decide
+    admit = tuple((c, {**cells, "merge": (hr.READY, None)}) if c in ("inherited-named", "inherited")
+                  else (c, cells) for c, cells in hr.TABLE)
+    try:
+        for what, at_main, table, cause in (("inherited, today's table", "failure", None, "red-inherited"),
+                                            ("inherited, the merge cell admitted", "failure", admit, None),
+                                            ("null: introduced, today's table", "success", None, "red-introduced"),
+                                            ("null: introduced, the merge cell admitted", "success", admit,
+                                             "red-introduced")):
+            hr.decide = _dec if table is None else (lambda fa, sg, table=table: _dec(fa, sg, table))
+            f = Fixture(); cases.append(f); f.set_verdict()
+            f.checks.append({"name": "gate", "status": "completed", "conclusion": "failure",
+                             "started_at": "2026-10-12T00:02:00Z", "check_suite": {"id": 2}})
+            f.main_sha = "d" * 40
+            f.main_checks = [{"name": "gate", "status": "completed", "conclusion": at_main,
+                              "started_at": "2026-10-11T00:00:00Z", "check_suite": {"id": 3}}]
+            try:
+                f.watcher(out=[]).watch()
+                got = "merged"
+            except Abort as e:
+                got = str(e)
+            st(("REQUIRED RED" in got and f"gate={cause[4:]}" in got and f"cause: {cause}" in got) if cause
+               else got == "merged", True, f"(g5) part E {what}: " + (f"aborts, cause {cause}" if cause else "merges"))
+    finally:
+        hr.decide = _dec
+
+    f = Fixture(); cases.append(f)
+    st(f.watcher()._train_run(["gh", "api", "x"], stdin="body")[0], 1,
+       "(g5) the Train's runner refuses command input the watch never feeds, never dropping it")
+
     # (g2) A5: an OLDER red gate suite beside a newer green one is red too --
     # GitHub refuses the merge while any suite's gate is red (#2009) -- and a
     # RATE-LIMITED gate (a failed job) is never a pass.
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index d40c98765c..9306b89bf4 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -8613,6 +8613,7 @@
     "tools/audit/machinery_ratchet.py",
     "tools/audit/seat/ci_priority.py",
     "tools/audit/seat/gh_read.py",
+    "tools/audit/seat/head_ready.py",
     "tools/audit/seat/ledger.py",
     "tools/audit/seat/merge_train.py",
     "tools/audit/seat/open_driver.py",
@@ -11922,12 +11923,14 @@
    "run_sha": "015c72cf518e118b335fc365aae0b198358f3c7e7ff14d3f4ceeef2d07f01271",
    "files": [
     "tools/audit/seat/gh_read.py",
+    "tools/audit/seat/head_ready.py",
     "tools/audit/seat/merge_train.py",
     "tools/audit/seat/proof_watch.py",
     "tools/ci/gate.py",
     "tools/ci/ghapi.py",
     "tools/ci/prelude.py",
-    "tools/ci/shards.py"
+    "tools/ci/shards.py",
+    "tools/policy/fixtures/required-contexts.json"
    ],
    "probes": [
     ".",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
