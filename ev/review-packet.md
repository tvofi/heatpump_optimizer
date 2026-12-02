# Review packet #4023
head: 0e98c4d7de91f564fd3349f4ae93bc60b7d2bb68
base: 5b5d86ff383a44e8cb40b7a95c56aad619d40c66

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143723387642 queued
arch-score / arch-score id=143723459215 in_progress
arm id=143720038794 skipped
budget-raise-gate / budget-raise-gate id=143723459227 success
cancel-superseded id=143725383180 in_progress
codeql id=143723462126 skipped
codeql / Analyze (actions) id=143723004570 queued
codeql / Analyze (javascript-typescript) id=143723004828 success
codeql / Analyze (python) id=143723004683 success
governance id=143723462208 skipped
governance / env-matrix id=143723004636 in_progress
governance / instrument-self-tests id=143723004587 queued
governance / policy-docs id=143723004691 queued
governance / record id=143723005805 skipped
governance / wave-script id=143723004610 success
hassfest id=143723462116 skipped
hassfest / hassfest id=143723004555 queued
kernel-points id=143723463737 skipped
prelude id=143725383485 in_progress
tests id=143723462453 skipped
tests / briefs id=143723004341 in_progress
tests / closure-scope id=143723004301 in_progress
tests / mutation id=143723004142 in_progress
tests / nightly-status id=143723004278 failure
validate id=143723463218 skipped
validate / validate-hacs id=143723003991 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 143723004587: queued has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
hot-file: HPO_BUS_TRAIN_STATE is unset, so every merge verdict reads unboarded

## carry_audit at the head
NOTE body item 972f001c: R11-CARRY-TICK-OWED: R11-CARRY-TICK-OWED resolved on origin/handoff/audit-r11-roster
NOTE body item 7d584d1a: R11-CARRY-TICK-OWED: R11-CARRY-TICK-OWED resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified python3 -c "import sys,re; sys.path.insert(0,'tools/audit/seat'); import ledger, owed_unactioned as ou; f=set(re.match(r'\^-> \((.*)\)$', ou.FAMILY.pattern).group(1).split('|')); a=ledger.discharge_arms(); print(len(f), len(a), sum(map(len,a.values())), all(ok for v in a.values() for _,ok in v))"
             python3 runs an inline script rather than a file
  ok         python3 -I tools/audit/seat/ledger.py --self-test
             `tools/audit/seat/ledger.py` is in the tree at this head
  ok         python3 tools/audit/seat/orchestrator_tick.py --self-test
             `tools/audit/seat/orchestrator_tick.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/owed_unactioned.py --self-test
             `tools/audit/seat/owed_unactioned.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/open_driver.py --self-test
             `tools/audit/seat/open_driver.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 8 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4023.md b/dev/programme/delivery/4023.md
new file mode 100644
index 0000000000..3ae91a7eda
--- /dev/null
+++ b/dev/programme/delivery/4023.md
@@ -0,0 +1 @@
+- [#4023](https://github.com/tvofi/heatpump_optimizer/pull/4023) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
diff --git a/tools/audit/seat/instruments/orchestrator_tick.py.md b/tools/audit/seat/instruments/orchestrator_tick.py.md
index a9d24bd429..d41a50c702 100644
--- a/tools/audit/seat/instruments/orchestrator_tick.py.md
+++ b/tools/audit/seat/instruments/orchestrator_tick.py.md
@@ -42,8 +42,11 @@
   touches the coordinator, flagged over 2 or when a diff is unreadable. Also
   level lines every pass from the approver App's newest `Fix review:` on
   each open PR (the identity off `app_approve.sh`, the grammar `bus.sh`'s;
-  the round-10 orchestrator, 2026-10-18): `MERGE-READY: #N <head8>` for a
-  merge verdict at the current head on a CLEAN or UNSTABLE PR, and
+  the round-10 orchestrator, 2026-10-18), each decided by `ledger.verdict_levels`:
+  `MERGE-READY: #N <head8>` for a
+  merge verdict at the current head on a CLEAN or UNSTABLE PR (`... carried from
+  <verdict8>` when the verdict is at an older head that `app_approve.sh --carry`,
+  the train's predicate, carries to the head; APPROVAL-OWED and UNLEVELLED alike), and
   `BLOCKED-UNFIXED: #N <head8>` for a blocked verdict at the current head with
   no `handoff/<topic>` tip committed after it; `APPROVAL-OWED: #N <head8>` for a
   merge verdict at the head on a BLOCKED, REVIEW_REQUIRED PR (queue it for the
@@ -54,7 +57,10 @@
   open PR whose head is in the bus dispatch record, which no approver verdict
   names, and whose `dispatch/reviewer-rev-<N>` tip is over 90 minutes old (git
   only: an ls-remote, a fetch and a commit time; never a cloud run log, P280);
-  re-fire the reviewer, same nonce, same head. `CARRIED: #N <head8> from <verdict8>`
+  re-fire the reviewer, same nonce, same head. Once stalled, one ls-remote of
+  `probe/rev-<N>-<nonce8>` (the dispatch record's nonce): present, the line is
+  `REVIEW RETURNED: #N <head8> probe <sha8> <m>m` instead, unflagged: the review is
+  back and held by the relay, so nothing is re-fired. `CARRIED: #N <head8> from <verdict8>`
   (unflagged) when `bus.sh confirm`'s newest automatic carry for the PR
   (`$HPO_BUS_STATE/carried`) names its current head: the carried verdict holds it. A verdict at a stale head prints none; comments it cannot read print UNREADABLE. One comments read per
   open PR per pass. A queue entry is unmerged only when its PR is in the open
diff --git a/tools/audit/seat/ledger.py b/tools/audit/seat/ledger.py
index b15cec7d8f..868a0c495b 100644
--- a/tools/audit/seat/ledger.py
+++ b/tools/audit/seat/ledger.py
@@ -775,6 +775,139 @@ def record_owed(prs: list, now: datetime.datetime, record_prefix: str = "record/
     return out
 
 
+STALL_MINUTES = 90  # P328: p95 dispatch-to-verdict is 70 min; 90 fires on ~2.6% of reviews
+
+
+def verdict_levels(prs: list, readback: dict, newest: dict, dispatch: dict, parse, stall_age, probe, newer,
+                   carries=None, unsettled=frozenset()) -> "list[tuple[str, str, str]]":
+    """A PR's verdict level, every pass (the round-10 orchestrator, 2026-10-18): state, not
+    events. readback {pr: [approver verdict first lines]}, newest {pr: (newest verdict's first
+    line, its created_at)}, dispatch {(pr, head): nonce} (bus.sh's record, the newest row per
+    pair), parse = proof_watch.parse_verdict, stall_age(n) -> minutes since dispatch/reviewer-rev-<n>
+    or None, probe(n, nonce8) -> the probe/rev-<n>-<nonce8> tip, '' or None, newer(branch, at)
+    -> a handoff tip committed after `at`, or None; carries(verdict, head) is the train's
+    predicate (app_approve_carries). Rows ("flag" | "line", text, "") or ("unreadable", what, why):
+      MERGE-READY: #N <head8>[ carried from <v8>]  merge at (or carried to) the head, CLEAN or UNSTABLE;
+      APPROVAL-OWED: #N <head8>[ ...]           the same, BLOCKED under REVIEW_REQUIRED;
+      UNLEVELLED: #N <head8> <ms>/<rd>[ ...]     the same, any other settled state;
+      BLOCKED-UNFIXED: #N <head8>               blocked at the head, no handoff tip after it;
+      REVIEW STALLED: #N <head8> <m>m           dispatched at the head, no verdict names it, the
+                                                dispatch ref over STALL_MINUTES old, no probe ref;
+      REVIEW RETURNED: #N <head8> probe <p8> <m>m  the same with probe/rev-<N>-<nonce8> pushed: the
+                                                review is back (relay-held), not to be re-fired; unflagged.
+    A draft, DIRTY, BEHIND, UNKNOWN or an unsettled check (one_pr's) prints no merge level."""
+    out = []
+    for pr in sorted(prs, key=lambda p: p["number"]):
+        n, head = pr["number"], pr.get("headRefOid") or ""
+        lines = readback.get(str(n))
+        if lines is None:
+            continue
+        nonce = dispatch.get((str(n), head)) if head else None
+        if nonce is not None and not any((parse(f) or ("", ""))[1] == head for f in lines):
+            age = stall_age(n)
+            if age is None:
+                out.append(("unreadable", f"reviewer dispatch ref of #{n}", "git read failed"))
+            elif age > STALL_MINUTES:
+                tip = probe(n, nonce[:8]) if nonce else ""  # mut:probe
+                if tip is None:
+                    out.append(("unreadable", f"probe ref of #{n}", "git read failed"))
+                elif tip:
+                    out.append(("line", f"REVIEW RETURNED: #{n} {head[:8]} probe {tip[:8]} {age}m", ""))
+                else:
+                    out.append(("flag", f"REVIEW STALLED: #{n} {head[:8]} {age}m", ""))
+        if str(n) not in newest:
+            continue
+        first, made = newest[str(n)]
+        kind, at = parse(first) or ("", "")
+        ms, rd = (pr.get("mergeStateStatus") or "").upper(), (pr.get("reviewDecision") or "").upper()
+        tail = ""
+        if kind == "merge" and at and at != head and carries and carries(at, head):  # mut:carriedlevel
+            tail, at = f" carried from {at[:8]}", head
+        if kind == "merge" and at == head and ms in ("CLEAN", "UNSTABLE"):
+            out.append(("flag", f"MERGE-READY: #{n} {head[:8]}{tail}", ""))
+        elif kind == "merge" and at == head:
+            if pr.get("isDraft") or ms in ("DIRTY", "BEHIND", "UNKNOWN") or n in unsettled:
+                continue
+            if ms == "BLOCKED" and rd == "REVIEW_REQUIRED":
+                out.append(("flag", f"APPROVAL-OWED: #{n} {head[:8]}{tail}", ""))
+            else:
+                out.append(("flag", f"UNLEVELLED: #{n} {head[:8]} {ms}/{rd}{tail}", ""))
+        elif kind == "blocked" and at == head:
+            fresh = newer(pr.get("headRefName") or "", made)
+            if fresh is None:
+                out.append(("unreadable", f"handoff ref for blocked #{n}", "git read failed"))
+            elif not fresh:
+                out.append(("flag", f"BLOCKED-UNFIXED: #{n} {head[:8]}", ""))
+    return out
+
+
+def discharge_arms() -> "dict[str, list[tuple[str, bool]]]":
+    """The repair-discharges-line arms (R10-RCA-TICK-BLIND section 2) of every owed-family kind
+    this module decides: each arm prints its line before the repair and none after it. The
+    tick's census reads this table, so no kind it holds is debt."""
+    A, B, H = "a" * 40, "b" * 40, "c" * 40
+    now = datetime.datetime(2026, 11, 11, 21, tzinfo=datetime.timezone.utc)
+
+    def parse(first):
+        m = re.match(r"^Fix review: (merge|blocked) ([0-9a-f]{40})", first)
+        return (m.group(1), m.group(2)) if m else None
+
+    def pr(ms="CLEAN", rd="", **kw):
+        return {"number": 7, "headRefOid": H, "headRefName": "fix/t", "mergeStateStatus": ms,
+                "reviewDecision": rd, "createdAt": "2026-11-11T20:00:00Z", **kw}
+
+    def lv(prs, firsts, disp=None, tip="", fresh=False, carries=None):
+        nw = {"7": (firsts[-1], "2026-11-11T20:00:00Z")} if firsts else {}
+        return [t for k, t, _ in verdict_levels(prs, {"7": firsts}, nw, disp or {}, parse, lambda n: 100,
+                                                lambda n, x: tip if x == "n0nce000" else "",
+                                                lambda b, a: fresh, carries) if k != "unreadable"]
+
+    def has(rows, kind):
+        return any(r.startswith(kind) for r in rows)
+    at_head, old = [f"Fix review: merge {H}"], [f"Fix review: merge {A}"]
+    blk = [f"Fix review: blocked {H} x: y"]
+    stall = {("7", H): "n0nce000" + "0" * 24}
+
+    def git(argv):  # a world with no fix/* head and one handoff tip, two days old
+        return {"rev-parse": (0, A), "for-each-ref": (0, ""),
+                "log": (0, str(int(now.timestamp()) - 48 * 3600))}.get(argv[0], (1, ""))
+    hr = [(B, "refs/heads/handoff/t"), (B, "refs/heads/handoff-body/t")]
+    esc = lambda topics: escalate(handoff_level(hr, topics, git, {}, {}, "NOW")[0], now, AGING_DEFAULT,
+                                  lambda t: "G")
+    rec = pr(headRefName="record/x", reviewDecision="APPROVED")
+    return {
+        "REVIEW OWED:": [("a verdict at the head removes the line",
+                          has(review_owed([pr()], {"7": []}, set()), "REVIEW OWED:")
+                          and not review_owed([pr()], {"7": at_head}, set()))],
+        "RECORD-OWED:": [("the record PR gone (merged or closed) removes the line",
+                          has(record_owed([rec], now), "RECORD-OWED:") and not record_owed([], now))],
+        "DISPATCH:": [("a PR opened for the topic removes the line",
+                       has(esc(set()), "DISPATCH:") and not has(esc({"t"}), "DISPATCH:"))],
+        "OWNER FLAG:": [("a PR opened for the topic removes the line",
+                         has(esc(set()), "OWNER FLAG:") and not has(esc({"t"}), "OWNER FLAG:"))],
+        "MERGE-READY:": [("the PR gone (merged) removes the line",
+                          has(lv([pr()], at_head), "MERGE-READY:") and not lv([], at_head)),
+                         ("a carried verdict's line goes with the PR too",
+                          has(lv([pr()], old, carries=lambda v, h: True), "MERGE-READY:")
+                          and not lv([], old, carries=lambda v, h: True))],
+        "BLOCKED-UNFIXED:": [("a handoff tip after the verdict removes the line",
+                              has(lv([pr("BLOCKED")], blk), "BLOCKED-UNFIXED:")
+                              and not lv([pr("BLOCKED")], blk, fresh=True))],
+        "APPROVAL-OWED:": [("the approval (state CLEAN) removes the line",
+                            has(lv([pr("BLOCKED", "REVIEW_REQUIRED")], at_head), "APPROVAL-OWED:")
+                            and not has(lv([pr("CLEAN", "APPROVED")], at_head), "APPROVAL-OWED:"))],
+        "UNLEVELLED:": [("the state settling CLEAN removes the line",
+                         has(lv([pr("BLOCKED", "APPROVED")], at_head), "UNLEVELLED:")
+                         and not has(lv([pr("CLEAN", "APPROVED")], at_head), "UNLEVELLED:"))],
+        "REVIEW STALLED:": [("a verdict at the head removes the line",
+                             has(lv([pr("BLOCKED")], [], stall), "REVIEW STALLED:")
+                             and not has(lv([pr("BLOCKED")], at_head, stall), "REVIEW STALLED:")),
+                            ("the returned review's probe ref at the nonce turns it into REVIEW RETURNED",
+                             not has(lv([pr("BLOCKED")], [], stall, tip=B), "REVIEW STALLED:")
+                             and has(lv([pr("BLOCKED")], [], stall, tip=B), "REVIEW RETURNED:"))],
+    }
+
+
 def app_approve_carries(cwd: str, main: str, env=None):
     """carries(verdict, head) through `tools/pr/app_approve.sh --carry`, run in `cwd` against
     `main`: True only on its rc 0, so a carry it cannot decide stays owed."""
@@ -1160,6 +1293,52 @@ def self_test() -> int:
               len(cg("rev-list", "--parents", "-n1", conf_head).split()) == 3
               and review_owed(pr7(conf_head), {"7": [f"Fix review: merge {cvh}"]}, set(), None, None, recarry)
               == [f"REVIEW OWED: #7 {conf_head[:12]}"])
+        # ---- carried MERGE-READY (PC-1113-22): the train's predicate, not git_recarry
+        cg("checkout", "-q", "--detach", vh)
+        cg("merge", "-q", "--no-ff", "--no-edit", "main")
+        rem = cg("rev-parse", "HEAD")
+        recut = cg("commit-tree", f"{rem}^{{tree}}", "-p", vh, "-p", rem, "-m", "Merge commit 'x' into fix")
+        cg("branch", "-f", "recut", recut)
+        cg("checkout", "-q", "fix")
+        pw_parse = lambda f: (lambda m: m and (m.group(1), m.group(2)))(
+            re.match(r"^Fix review: (merge|blocked) ([0-9a-f]{40})", f))
+        mr = lambda h_, v_, carries: [t for _, t, _ in verdict_levels(
+            [{"number": 8, "headRefOid": h_, "mergeStateStatus": "CLEAN"}], {"8": [f"Fix review: merge {v_}"]},
+            {"8": (f"Fix review: merge {v_}", "t")}, {}, pw_parse, lambda n: 0, lambda n, x: "",
+            lambda b, a: False, carries)]
+        check("a verdict app_approve.sh --carry carries over #2876's re-cut merge prints MERGE-READY carried from it, "
+              "though git_recarry refuses that shape",
+              mr(recut, vh, carrier) == [f"MERGE-READY: #8 {recut[:8]} carried from {vh[:8]}"]
+              and not recarry(vh, recut, 8))
+        check("null control: a hand-resolved conflict merge the predicate refuses prints no MERGE-READY",
+              mr(conf_head, cvh, carrier) == [])
+        check("null control: without the predicate the re-cut head prints no MERGE-READY", mr(recut, vh, None) == [])
+        lvl_of = lambda ms, rd="", v=C, draft=False: [t for _, t, _ in verdict_levels(
+            [{"number": 9, "headRefOid": C, "mergeStateStatus": ms, "reviewDecision": rd, "isDraft": draft}],
+            {"9": [f"Fix review: merge {v}"]}, {"9": (f"Fix review: merge {v}", "t")}, {}, pw_parse,
+            lambda n: 0, lambda n, x: "", lambda b, a: False, lambda v_, h_: False)]
+        check("null control: a stale-head merge verdict the predicate refuses, DIRTY, a one-pass UNKNOWN, BEHIND "
+              "and a draft print no merge level",
+              [lvl_of("BLOCKED", "REVIEW_REQUIRED", A), lvl_of("DIRTY", "REVIEW_REQUIRED"), lvl_of("UNKNOWN"),
+               lvl_of("BEHIND"), lvl_of("BLOCKED", "REVIEW_REQUIRED", draft=True)] == [[]] * 5
+              and lvl_of("BLOCKED", "REVIEW_REQUIRED") == [f"APPROVAL-OWED: #9 {C[:8]}"])
+        # ---- REVIEW RETURNED (#3479, 2026-11-11): the probe ref at the dispatch nonce
+        nonce = "aeb68873" + "0" * 24
+        rv_ = lambda probe, disp=None: [(k, t) for k, t, _ in verdict_levels(
+            [{"number": 3479, "headRefOid": C, "mergeStateStatus": "BLOCKED"}], {"3479": []}, {},
+            disp or {("3479", C): nonce}, pw_parse, lambda n: 95, probe, lambda b, a: False)]
+        probe_at = lambda n, x: "f36a81b9" + "0" * 32 if (n, x) == (3479, "aeb68873") else ""
+        check("the #3479 shape (dispatched 95 min, probe ref at the nonce) prints REVIEW RETURNED unflagged, "
+              "no REVIEW STALLED", rv_(probe_at) == [("line", f"REVIEW RETURNED: #3479 {C[:8]} probe f36a81b9 95m")])
+        check("null control: no probe ref keeps REVIEW STALLED, flagged",
+              rv_(lambda n, x: "") == [("flag", f"REVIEW STALLED: #3479 {C[:8]} 95m")])
+        check("null control: a probe ref at another nonce keeps REVIEW STALLED",
+              rv_(probe_at, {("3479", C): "0badc0de" + "0" * 24}) == [("flag", f"REVIEW STALLED: #3479 {C[:8]} 95m")])
+        check("an unreadable probe ref is UNREADABLE, never a stall or a return",
+              [k for k, _ in rv_(lambda n, x: None)] == ["unreadable"])
+        for kind, arms in sorted(discharge_arms().items()):
+            for label, ok_ in arms:
+                check(f"repair discharges {kind} {label}", ok_)
         # a clean merge of a branch that is not main brings code no review saw
         cg("checkout", "-q", "-b", "topic", vh)
         cput("topic.txt", "a side branch main never took")
diff --git a/tools/audit/seat/open_driver.py b/tools/audit/seat/open_driver.py
index eaa3e3bf92..613b0a3768 100644
--- a/tools/audit/seat/open_driver.py
+++ b/tools/audit/seat/open_driver.py
@@ -161,6 +161,15 @@ def order(items, priority: list, critical, outside=frozenset(), hotfix=frozenset
     return sorted(items, key=lambda x: (min(cls[x[0]], FENCED + 1), pos(x[0]), cls[x[0]], x[2] or 0, x[0]))
 
 
+def classes(ros: dict) -> tuple:
+    """(critical, outside, hotfix) normalized group sets of a roster: `order`'s class inputs,
+    shared with the tick's OWED handoff list so the two never order apart."""
+    gs = ros.get("groups", []) if isinstance(ros, dict) else []
+    name = lambda g: roster_lib.norm_group(str(g.get("group") or ""))
+    return ({roster_lib.norm_group(g) for g in roster_lib.critical_path(ros)},
+            {name(g) for g in gs if roster_lib.is_outside(g)}, {name(g) for g in gs if roster_lib.is_hotfix(g)})
+
+
 def stem(topic: str) -> str:
     """The topic as one file name: a ref may hold a slash, a file name may not."""
     return topic.replace("%", "%25").replace("/", "%2F")
@@ -302,9 +311,7 @@ def run_pass(board: str, world, sd: Path, now: float, out=print) -> dict:
     main = tips.get("refs/heads/main", "")
     ros = world.roster()
     groups = set(roster_lib.groups_of(ros))
-    critical = {roster_lib.norm_group(g) for g in roster_lib.critical_path(ros)}
-    outside = {roster_lib.norm_group(str(g.get("group") or "")) for g in ros.get("groups", []) if roster_lib.is_outside(g)}
-    hotfix = {roster_lib.norm_group(str(g.get("group") or "")) for g in ros.get("groups", []) if roster_lib.is_hotfix(g)}
+    critical, outside, hotfix = classes(ros)
     titles = _load(sd / "open-titles.json", {})
     priority = _lines(sd / "open-priority.txt")
     try:
diff --git a/tools/audit/seat/orchestrator_tick.py b/tools/audit/seat/orchestrator_tick.py
index 94cdbacdf1..733c313c87 100644
--- a/tools/audit/seat/orchestrator_tick.py
+++ b/tools/audit/seat/orchestrator_tick.py
@@ -129,7 +129,6 @@ RULESET = "main-protect-checks"
 STUCK_FACTOR = 2  # a lane pending past this many critical-path medians is stuck (ETA and WAITING share it)
 RECUT_BLOCKED = 3          # the owner's three-round rule: the third blocked verdict owes a re-cut
 GATE_CONTEXTS = {"gate", "pr-contract"}  # the contexts an early-gate race reddens
-STALL_MINUTES = 90  # P328: p95 dispatch-to-verdict is 70 min; 90 fires on ~2.6% of reviews
 #: Per merge_train.py (its self-test pins the two equal): under the umbrella
 #: the one required context, `gate`, is written by a dispatch too, so nothing
 #: is PR-only (R10-CI-LAYOUT P2b).
@@ -272,6 +271,8 @@ cpri = _module("ci_priority_tick", "tools/audit/seat/ci_priority.py")
 #: The owed-event watch (R11-PRE-STANDING-SCRIPTS): the one owner of the fired-ledger read,
 #: "a seat is on it" and FIRE-OWED; the methods below delegate to it.
 owatch = _module("owed_watch_tick", "tools/audit/seat/owed_watch.py")
+#: The open driver: the one class vocabulary (hotfix, outside or critical, the rest) the OWED handoffs sort by.
+odrv = _module("open_driver_tick", "tools/audit/seat/open_driver.py")
 #: A paused.json record older than this with no train running is owed (P267).
 PAUSED_OWED_MIN = 60
 
@@ -715,35 +716,16 @@ class Tick:
         return False
 
     def verdict_levels(self, S: str, prs: list) -> None:
-        """Level lines every pass, state not events (the round-10 orchestrator,
-        2026-10-18: #2401 sat merge-ready and #2399 sat blocked, unacted, because
-        only events reached it). From the approver App's newest `Fix review:`:
-          MERGE-READY: #N <head8>      merge at the current head, CLEAN or UNSTABLE;
-          BLOCKED-UNFIXED: #N <head8>  blocked at the current head, and no
-                                       handoff/<topic> tip committed after it;
-          REVIEW STALLED: #N <head8> <m>m
-                                       the head is in the bus dispatch record, no
-                                       approver verdict names it, and the tip of
-                                       dispatch/reviewer-rev-N is over
-                                       STALL_MINUTES old (git only, P328): re-fire
-                                       the reviewer, same nonce, same head;
-          APPROVAL-OWED: #N <head8>    merge at the current head, BLOCKED and
-                                       REVIEW_REQUIRED: queue the PR for the
-                                       train, which posts the approval itself;
+        """Level lines every pass, state not events: `ledger.verdict_levels` decides
+        each (MERGE-READY, carried or at the head, APPROVAL-OWED, UNLEVELLED,
+        BLOCKED-UNFIXED, REVIEW STALLED, REVIEW RETURNED); the tick reads the
+        approver App's verdicts, the dispatch record and the refs it asks for.
           CARRIED: #N <head8> from <verdict8>
                                        bus.sh confirm carried the merge verdict at
                                        <verdict8> to the current head (its
-                                       `carried` record): the verdict holds it;
-          UNLEVELLED: #N <head8> <mergeStateStatus>/<reviewDecision>
-                                       the catch-all barrier: a merge verdict at
-                                       the current head in a state no line above
-                                       covers (BLOCKED under APPROVED, say).
-        A verdict at an older head prints none of these. Documented
-        non-actionable states, which print nothing: a draft, DIRTY and BEHIND
-        (a repair owns them), UNKNOWN (GitHub's transient value right after a
-        push), and any state while one_pr saw a pending, red or absent check
-        at the head (its gate lines own it; the check state is one_pr's, read
-        from `_unsettled`, so no second API read)."""
+                                       `carried` record): the verdict holds it.
+        A pending, red or absent check at the head (one_pr's `_unsettled`, no
+        second API read) prints no merge level."""
         pw = _module("proof_watch_tick", "tools/audit/seat/proof_watch.py")  # the identity and the grammar
         allow = self._verdict_authors(pw)
         if allow is None:
@@ -753,7 +735,7 @@ class Tick:
         self._readback = {}  # {pr: [approver verdict first lines]}, the PRs whose comments were read
         self._verdict_at = {}  # {pr: newest approver verdict created_at}
         lg, dispatched = _module("ledger_tick", "tools/audit/seat/ledger.py"), self._dispatched(S)
-        carried = self._carried(S)
+        carried, newest = self._carried(S), {}
         for pr in sorted(prs, key=lambda p: p["number"]):
             n, head = pr["number"], pr.get("headRefOid") or ""
             if head and carried.get(str(n), ("", ""))[1] == head:  # mut:carriedline
@@ -776,36 +758,17 @@ class Tick:
             self._readback[str(n)] = [(c.get("body") or "").split("\n", 1)[0].rstrip("\r") for c in vs]
             if vs:
                 self._verdict_at[n] = max(c.get("created_at") or "" for c in vs)
-            if dispatched and (str(n), head) in dispatched and not any(
-                    (pw.parse_verdict(f) or ("", ""))[1] == head for f in self._readback[str(n)]):
-                age = self._reviewer_ref_age(n)
-                if age is None:
-                    self.unreadable(S, f"reviewer dispatch ref of #{n}", "git read failed")
-                elif age > STALL_MINUTES:
-                    self.line(S, f"REVIEW STALLED: #{n} {head[:8]} {age}m", flag=True)
-            if not vs:
-                continue
-            v = max(vs, key=lambda c: (c.get("created_at") or "", c.get("id") or 0))
-            first = (v.get("body") or "").split("\n", 1)[0].rstrip("\r")
-            kind, at = pw.parse_verdict(first) or ("", "")
-            ms = (pr.get("mergeStateStatus") or "").upper()
-            rd = (pr.get("reviewDecision") or "").upper()
-            if kind == "merge" and at == head and ms in ("CLEAN", "UNSTABLE"):
-                self.line(S, f"MERGE-READY: #{n} {head[:8]}", flag=True)
-            elif kind == "merge" and at == head:
-                if (pr.get("isDraft") or ms in ("DIRTY", "BEHIND", "UNKNOWN")
-                        or getattr(self, "_unsettled", {}).get(n)):
-                    continue
-                if ms == "BLOCKED" and rd == "REVIEW_REQUIRED":
-                    self.line(S, f"APPROVAL-OWED: #{n} {head[:8]}", flag=True)
+                v = max(vs, key=lambda c: (c.get("created_at") or "", c.get("id") or 0))
+                newest[str(n)] = ((v.get("body") or "").split("\n", 1)[0].rstrip("\r"), v.get("created_at") or "")
+        if lg is not None:
+            for kind, a, b in lg.verdict_levels(
+                    [p for p in prs if str(p["number"]) in self._readback], self._readback, newest, dispatched or {},
+                    pw.parse_verdict, self._reviewer_ref_age, self._probe_ref, self._handoff_newer, self._carries,
+                    {n for n, u in getattr(self, "_unsettled", {}).items() if u}):
+                if kind == "unreadable":
+                    self.unreadable(S, a, b)
                 else:
-                    self.line(S, f"UNLEVELLED: #{n} {head[:8]} {ms}/{rd}", flag=True)
-            elif kind == "blocked" and at == head:
-                newer = self._handoff_newer(pr.get("headRefName") or "", v.get("created_at") or "")
-                if newer is None:
-                    self.unreadable(S, f"handoff ref for blocked #{n}", "git read failed")
-                elif not newer:
-                    self.line(S, f"BLOCKED-UNFIXED: #{n} {head[:8]}", flag=True)
+                    self.line(S, a, flag=kind == "flag")
         if lg is None:
             self.unreadable(S, "REVIEW OWED", "tools/audit/seat/ledger.py absent")
         elif dispatched is not None:
@@ -1125,12 +1088,21 @@ class Tick:
             return None
 
     def _carries(self, verdict: str, head: str) -> bool:
-        """REVIEW OWED's carry filter: `app_approve.sh --carry`, the train's predicate, over a
-        fresh main; a fetch that fails carries nothing, so the head stays owed."""
-        if self.git(["fetch", "-q", "origin", "main", verdict, head])[0]:
-            return False
-        lg = _module("ledger_tick", "tools/audit/seat/ledger.py")
-        return lg.app_approve_carries(self.checkout or ".", "origin/main")(verdict, head)
+        """The carry predicate REVIEW OWED, the verdict levels and the buckets ask: `app_approve.sh
+        --carry`, the train's, over a fresh main, run once per (verdict, head) per pass; a fetch that
+        fails carries nothing, so the head stays owed."""
+        memo = self.__dict__.setdefault("_carry_memo", {})
+        if (verdict, head) not in memo:  # mut:carrymemo
+            lg = _module("ledger_tick", "tools/audit/seat/ledger.py")
+            memo[(verdict, head)] = not self.git(["fetch", "-q", "origin", "main", verdict, head])[0] and \
+                lg.app_approve_carries(self.checkout or ".", "origin/main")(verdict, head)
+        return memo[(verdict, head)]
+
+    def _probe_ref(self, n: int, nonce8: str) -> "str | None":
+        """The tip of probe/rev-<n>-<nonce8>, the returned review the relay holds; '' when absent,
+        None when the read failed (one git read, asked only for a stalled PR)."""
+        code, o = self.git(["ls-remote", "origin", f"refs/heads/probe/rev-{n}-{nonce8}"])
+        return None if code else (o.split()[0] if o.split() else "")
 
     def _carried(self, S: str) -> dict:
         """{pr: (verdict head, carried head)}, the newest of bus.sh's automatic carries per pull
@@ -1146,13 +1118,14 @@ class Tick:
             return {}
 
     def _dispatched(self, S: str) -> "set | None":
-        """{(pr, head)} from bus.sh's dispatch record; a missing record is no
-        dispatch yet, an unreadable one UNREADABLE (None)."""
+        """{(pr, head): nonce} from bus.sh's dispatch record (`<pr> <head> <kind> <nonce>`, the
+        newest row per pair; '' with no nonce column); a missing record is no dispatch yet, an
+        unreadable one UNREADABLE (None)."""
         try:
             with open(os.path.join(self.bus_state, "dispatched"), encoding="utf-8") as fh:
-                return {tuple(l.split()[:2]) for l in fh if len(l.split()) >= 2}
+                return {tuple(f[:2]): (f[3] if len(f) > 3 else "") for f in map(str.split, fh) if len(f) >= 2}
         except FileNotFoundError:
-            return set()
+            return {}
         except OSError as e:
             self.unreadable(S, "bus dispatch record (REVIEW OWED)", str(e)[:100])
             return None
@@ -2687,7 +2660,8 @@ class Tick:
                          f"{len(stranded)} ORPHAN line(s)): OWED handoffs "
                          "UNCHECKED this pass, not confirmed empty", flag=True)
             return
-        stranded.sort(key=lambda l: bool(HELD_TOPIC.match(l)))  # stable: held last, each group in bus order
+        stranded = self._class_order(S, stranded)  # mut:orphanorder
+        stranded.sort(key=lambda l: bool(HELD_TOPIC.match(l)))  # stable: held last, each class in bus order
         held = sum(bool(HELD_TOPIC.match(l)) for l in stranded)
         od = Path(self.state_dir) / "open-driver"
         if stranded and not od.is_dir():
@@ -2712,6 +2686,17 @@ class Tick:
                              " -- main carries its change: prune")
         self.line(S, summary[0])
 
+    def _class_order(self, S: str, stranded: list) -> list:
+        """The ORPHAN lines in open_driver.order's class order (hotfix, then outside or critical
+        path, then the rest), bus order within a class: the cap must not hide a hotfix (#3482).
+        The topic's group is open_driver.resolve's; an unread roster keeps bus order."""
+        rl, ros = self._roster(S, announce=False) if stranded and odrv is not None else (None, None)
+        if not ros:
+            return stranded
+        groups = set(rl.groups_of(ros))
+        items = [(l.split()[1], odrv.resolve(l.split()[1], groups, "")[0], i) for i, l in enumerate(stranded)]
+        return [stranded[i] for _, _, i in odrv.order(items, [], *odrv.classes(ros))]
+
     # --------------------------------------------------------------- CARRY
     def carry_sweep(self) -> None:
         """The weekly and closure carry sweep (finding-propagation.md; #2404's
@@ -4206,6 +4191,30 @@ def self_test() -> int:
                      tick(bus_refs=live11 + [summ25.replace("25", "11")], bus_rc=1)))),
         ])
         total, failed = total + a, failed + f
+        # ---- carry 0 (TICK-ORPHAN-CAP-CLASS-ORDER, #3482): open_driver's class order before the cap ----
+        cls_roster = tmp / "orphan-class-roster.json"
+        cls_roster.write_text(json.dumps({"groups": [
+            {"group": "R11-HOT", "hotfix": True, "resume": {"stage": "in-progress"}},
+            {"group": "R11-OUT", "source": "outside", "resume": {"stage": "in-progress"}}]}))
+        plain = [f"ORPHAN r10-plain-{i} {'c3' * 20} 6.0h uncovered=1 repair=opener" for i in range(70)]
+        seventy = plain[:60] + [f"ORPHAN r11-hot {'d4' * 20} 1.0h uncovered=1 repair=opener"] + plain[61:]
+        seventy[62] = f"ORPHAN r11-hotfix-loose {'e5' * 20} 1.0h uncovered=1 repair=opener"
+        seventy[65] = f"ORPHAN r11-out {'f6' * 20} 1.0h uncovered=1 repair=opener"
+        topics = lambda refs, ros=str(cls_roster): (lambda tt: (tt.orphans("REPLAN"), [
+            x["text"].split()[2] for x in tt.findings if x["text"].startswith("OWED handoff: ")])[1])(
+            tick(bus_refs=refs + [summ25.replace("25", str(len(refs)))], bus_rc=1, roster=ros))
+        cls_got, cls_null = topics(seventy), topics(plain)
+        a, f = check("OWED handoffs class order", [
+            ("70 orphans with a hotfix group's topic at position 60 print it first, inside the cap of 20",
+             len(cls_got) == CAP_ORPHANS and cls_got[0] == "r11-hot"),
+            ("an outside group's topic at 65 prints next, then the rest in bus order",
+             cls_got[1] == "r11-out" and cls_got[2:] == [f"r10-plain-{i}" for i in range(18)]),
+            ("an r11-hotfix- topic naming no roster group is no hotfix: it keeps its bus place (outside the cap)",
+             "r11-hotfix-loose" not in cls_got),
+            ("null control: with no hotfix, outside or critical-path topic the order is bus order",
+             cls_null == [f"r10-plain-{i}" for i in range(CAP_ORPHANS)]),
+        ])
+        total, failed = total + a, failed + f
         # ---- OWED handoffs carry the opener's last result; OPENER ABSENT; held by ruling ----
         op_dir = tmp / "state-op" / "open-driver"
         op_dir.mkdir(parents=True)
@@ -5321,13 +5330,8 @@ def self_test() -> int:
         unread, _ = vboard([(49, "CLEAN", [])], fail=(49,))
         owed, _ = vboard([
             (60, "BLOCKED:REVIEW_REQUIRED", [vc(100 + 60, f"Fix review: merge {h(60)}")]),
-            (61, "BLOCKED:REVIEW_REQUIRED", [vc(161, f"Fix review: merge {old_h}")]),
-            (62, "DIRTY:REVIEW_REQUIRED", [vc(162, f"Fix review: merge {h(62)}")]),
             (63, "CLEAN:APPROVED", [vc(163, f"Fix review: merge {h(63)}")]),
             (64, "BLOCKED:APPROVED", [vc(164, f"Fix review: merge {h(64)}")]),
-            (65, "UNKNOWN:REVIEW_REQUIRED", [vc(165, f"Fix review: merge {h(65)}")]),
-            (66, "BEHIND:REVIEW_REQUIRED", [vc(166, f"Fix review: merge {h(66)}")]),
-            (67, "BLOCKED:DRAFT", [vc(167, f"Fix review: merge {h(67)}")]),
             (68, "BLOCKED:REVIEW_REQUIRED", [vc(168, f"Fix review: merge {h(68)}")]),
             (69, "BLOCKED:APPROVED", [vc(169, f"Fix review: merge {h(69)}")]),
         ], unsettled=(68, 69))
@@ -5335,11 +5339,12 @@ def self_test() -> int:
         lvl = lambda n: [x for x in otx if x.startswith(("APPROVAL-OWED", "UNLEVELLED", "MERGE-READY")) and f"#{n} " in x]
         # P328: REVIEW STALLED, git only. {pr: minutes since the dispatch ref's tip}
         (tmp / "bus-st").mkdir()
-        st_ages = {70: 100, 71: 30, 72: 100, 73: 100, 74: 100}
+        st_ages = {70: 100, 71: 30, 72: 100, 73: 100, 74: 100, 75: 100}
         (tmp / "bus-st" / "dispatched").write_text("".join(
-            f"{n} {old_h if n == 73 else h(n)} thread {'0' * 32}\n" for n in (70, 71, 72, 73, 74)))
+            f"{n} {old_h if n == 73 else h(n)} thread {('aeb68873' if n == 75 else '0' * 8) + '0' * 24}\n"
+            for n in (70, 71, 72, 73, 74, 75)))
         st_specs = [(n, "BLOCKED", [vc(300 + n, f"Fix review: merge {h(n)}")] if n == 72 else [])
-                    for n in (70, 71, 72, 73, 74)]
+                    for n in (70, 71, 72, 73, 74, 75)]
         st_extra = [((f"issues/{n}/comments?per_page=100",), 0, json.dumps([c])) for n, _, c in st_specs]
         st_board = [pr_obj(n, h(n), ms="BLOCKED") for n, _, _ in st_specs]
         # The automatic carry's record: #72's newest carry names its head, #70's an older one.
@@ -5353,6 +5358,7 @@ def self_test() -> int:
             t_st._git.on(("log", "-1", "--format=%ct", f"{n:040x}"),
                          out=f"{int((NOW - datetime.timedelta(minutes=m)).timestamp())}\n")
         t_st._git.on(("fetch",), out="")
+        t_st._git.on(("ls-remote", "refs/heads/probe/rev-75-aeb68873"), out=f"{'f36a81b9' * 5}\trefs/heads/probe/x\n")
         t_st._git.on(("ls-remote",), out="")
         t_st.verdict_levels("PRS", st_board)
         stx = [l for l in t_st.sections.get("PRS", []) if l["text"].startswith("REVIEW STALLED")]
@@ -5389,6 +5395,9 @@ def self_test() -> int:
             ("P328: dispatched at the head, no verdict, tip 100 min old: REVIEW STALLED with the minutes, flagged",
              len(stall(70)) == 1 and stall(70)[0]["flag"] and stall(70)[0]["text"] == f"REVIEW STALLED: #70 {h(70)[:8]} 100m"),
             ("null control: a dispatch tip 30 min old prints no REVIEW STALLED", not stall(71)),
+            ("carry 1: the probe ref at #75's dispatch nonce prints REVIEW RETURNED, unflagged, no REVIEW STALLED",
+             not stall(75) and [(l["text"], l["flag"]) for l in t_st.sections.get("PRS", []) if "#75 " in l["text"]]
+             == [(f"REVIEW RETURNED: #75 {h(75)[:8]} probe f36a81b9 100m", False)]),
             ("null control: a verdict at the head (dispatch 100 min old) prints no REVIEW STALLED", not stall(72)),
             ("null control: a dispatch at an older head prints no REVIEW STALLED", not stall(73)),
             ("an unreadable dispatch ref is UNREADABLE, never a stall or silence",
@@ -5396,12 +5405,9 @@ def self_test() -> int:
                                    for l in t_st.sections.get("PRS", []))),
             ("BLOCKED + REVIEW_REQUIRED + merge at the head: APPROVAL-OWED, flagged, and nothing else",
              any(l["flag"] and l["text"] == f"APPROVAL-OWED: #60 {h(60)[:8]}" for l in owed) and len(lvl(60)) == 1),
-            ("null control: a stale-head merge verdict prints neither APPROVAL-OWED nor UNLEVELLED", not lvl(61)),
-            ("null control: DIRTY prints neither", not lvl(62)),
             ("null control: APPROVED + CLEAN prints MERGE-READY only", lvl(63) == [f"MERGE-READY: #63 {h(63)[:8]}"]),
             ("the catch-all: BLOCKED under APPROVED prints UNLEVELLED with the state",
              lvl(64) == [f"UNLEVELLED: #64 {h(64)[:8]} BLOCKED/APPROVED"]),
-            ("null control: a one-pass UNKNOWN, BEHIND and a draft print neither", not (lvl(65) or lvl(66) or lvl(67))),
             ("null control: a required check pending or red prints neither level",
              not (lvl(68) or lvl(69))),
         ])
@@ -5584,6 +5590,14 @@ def self_test() -> int:
         t_cr._carries = lambda v, hd: asked.append((v, hd)) or hd == h(64)
         t_cr.verdict_levels("PRS", cr_board)
         cr = [x for x in flagged(t_cr.sections.get("PRS", [])) if x.startswith("REVIEW OWED")]
+        # Carry 2: REVIEW OWED and the verdict level both ask the predicate; one run per (verdict, head).
+        t_mm = tick(prs=cr_board, gh_extra=cr_extra, bus_state=str(tmp / "bus-ro"))
+        t_mm._git.on(("ls-remote",), out="")
+        t_mm._git.on(("fetch",), rc=1, out="")
+        runs, mm_git = [], t_mm.git
+        t_mm.git = lambda argv, *a, **k: (runs.append(tuple(argv[-2:])) if argv[:4] == ["fetch", "-q", "origin", "main"]
+                                          else None) or mm_git(argv, *a, **k)
+        t_mm.verdict_levels("PRS", cr_board)
         # Carry 1 (P322): the record branch is never owed a review; a fix/ PR in the same state is.
         rec_board = [dict(pr_obj(66, h(66)), headRefName="record/autofix"), pr_obj(67, h(67))]
         rec_extra = [((f"issues/{n}/comments?per_page=100",), 0, json.dumps([[]])) for n in (66, 67)]
@@ -5600,7 +5614,12 @@ def self_test() -> int:
             ("of reviewed, dispatched and neither (a draft aside), exactly one line: the one with neither",
              ro == [f"REVIEW OWED: #62 {h(62)[:12]}"]),
             ("a head the newest merge verdict carries to owes no review; one it does not carry to does",
-             cr == [f"REVIEW OWED: #65 {h(65)[:12]}"] and asked == [(h(70), h(64)), (h(70), h(65))]),
+             cr == [f"REVIEW OWED: #65 {h(65)[:12]}"] and sorted(set(asked)) == [(h(70), h(64)), (h(70), h(65))]),
+            ("the carried verdict levels: #64's head prints MERGE-READY carried from the verdict, #65's none",
+             [x for x in flagged(t_cr.sections.get("PRS", [])) if x.startswith("MERGE-READY")]
+             == [f"MERGE-READY: #64 {h(64)[:8]} carried from {h(70)[:8]}"]),
+            ("the predicate runs once per (verdict, head) though REVIEW OWED and the level both ask; "
+             "a second head is a second run (null control)", sorted(runs) == [(h(70), h(64)), (h(70), h(65))]),
             ("P322: a record/autofix PR at an unverdicted head prints no REVIEW OWED; the fix/ PR beside it does",
              rec == [f"REVIEW OWED: #67 {h(67)[:12]}"]),
             ("an unreadable dispatch record is UNREADABLE and owes nothing it cannot know",
@@ -5930,8 +5949,8 @@ def self_test() -> int:
                                not any("R10-OI" in x for x in u_live))],
             "DESIGN-BUILD:": [("a dispatched build removes the line", [x.split()[1] for x in db] == ["R10-G1"])],
         }
-        debt = {"REVIEW OWED:", "RECORD-OWED:", "DISPATCH:", "OWNER FLAG:", "MERGE-READY:", "BLOCKED-UNFIXED:",
-                "APPROVAL-OWED:", "UNLEVELLED:", "REVIEW STALLED:"}
+        armed.update(_module("ledger_census", "tools/audit/seat/ledger.py").discharge_arms())
+        debt: set = set()
         a, f = check("repair-discharges-line census", [
             ("every owed-family kind is armed or debt, none both, none stale", set(armed) | debt == fam and not set(armed) & debt),
             ("every armed kind has at least one arm and each arm holds", all(arms and all(ok for _, ok in arms) for arms in armed.values())),
diff --git a/tools/audit/seat/owed_unactioned.py b/tools/audit/seat/owed_unactioned.py
index 420e0797ee..a9ed8e4e88 100644
--- a/tools/audit/seat/owed_unactioned.py
+++ b/tools/audit/seat/owed_unactioned.py
@@ -83,7 +83,8 @@ def key_of(line: str) -> "tuple[str, list[str]]":
     m = re.match(r"REVIEW OWED: (#\d+)", body)
     if m:
         return m.group(1), shas
-    m = re.match(r"(?:MERGE-READY|BLOCKED-UNFIXED|APPROVAL-OWED): (#\d+) ([0-9a-f]{8})$", body)
+    # a carried level (`... carried from <verdict8>`, ledger.verdict_levels) keys on (#N, head8): the verdict is no key
+    m = re.match(r"(?:MERGE-READY|BLOCKED-UNFIXED|APPROVAL-OWED): (#\d+) ([0-9a-f]{8})(?: carried from [0-9a-f]{8})?$", body)
     if m:
         return m.group(1), [m.group(2)]
     m = re.match(r"REVIEW STALLED: (#\d+) ([0-9a-f]{8}) \d+m$", body)  # the minutes grow each sweep: not in the key
@@ -92,7 +93,7 @@ def key_of(line: str) -> "tuple[str, list[str]]":
     m = re.match(r"RECORD-OWED: (#\d+) ([0-9a-f]{12}) \d+m$", body)  # the minutes grow, as above
     if m:
         return m.group(1), [m.group(2)]
-    m = re.match(r"UNLEVELLED: (#\d+) ([0-9a-f]{8}) \S+$", body)
+    m = re.match(r"UNLEVELLED: (#\d+) ([0-9a-f]{8}) \S+(?: carried from [0-9a-f]{8})?$", body)
     if m:
         return m.group(1), [m.group(2)]
     m = re.match(r"OWED handoff: (\S+) ", body)
@@ -383,6 +384,13 @@ def self_test() -> int:
         mr, bu = "-> MERGE-READY: #2896 5f3a5dd6", "-> BLOCKED-UNFIXED: #2933 1a2b3c4d"
         ao, ul = "-> APPROVAL-OWED: #3022 0a1b2c3d", "-> UNLEVELLED: #3029 4e5f6a7b BLOCKED/APPROVED"
         rs = "-> REVIEW STALLED: #3027 7c8d9e0f 315m"
+        def carried_keys():
+            try:
+                return [key_of(f"{l} carried from 99887766") for l in (mr, ao, ul)]
+            except Unreadable:
+                return None
+        check("a carried level keys on (#N, head8), the verdict's sha no part of it",
+              carried_keys() == [("#2896", ["5f3a5dd6"]), ("#3022", ["0a1b2c3d"]), ("#3029", ["4e5f6a7b"])])
         for name, line, key, h8 in (("MERGE-READY", mr, "#2896", "5f3a5dd6"),
                                     ("BLOCKED-UNFIXED", bu, "#2933", "1a2b3c4d"),
                                     ("APPROVAL-OWED", ao, "#3022", "0a1b2c3d"),
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 8a8874118c..297ab5ff14 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -6292,6 +6292,7 @@
     "tools/audit/seat/gh_read.py",
     "tools/audit/seat/ledger.py",
     "tools/audit/seat/merge_train.py",
+    "tools/audit/seat/open_driver.py",
     "tools/audit/seat/orchestrator_tick.py",
     "tools/audit/seat/owed_unactioned.py",
     "tools/audit/seat/owed_watch.py",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
