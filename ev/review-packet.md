# Review packet #4073
head: 1b3daa11c6c7381f7e04952f0febbd97f2c80d39
base: e648b60aaeb6c4bd77fcbc8c9ecd2e235413c25e

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
cancel-superseded id=144687781803 queued
prelude id=144687782260 queued

## Refusals
none

## Advisories
none

## carry_audit at the head
NOTE body item 9d66a7d0: dismissed:fixed at base 6c4c5addcf
NOTE body item fe8b73c6: dismissed:fixed at base a9ff592964
NOTE body item 34eedc63: dismissed:the fixture reads green at this head
NOTE body item 21021f5c: dismissed:the tag carries it
NOTE body item 2d642e4b: dismissed:part 2 edits no required name
NOTE body item 3315dc7a: dismissed:built at base d198277611
NOTE body item 70f7e7b6: R11-CLOSEOUT-CLEANUP: R11-CLOSEOUT-CLEANUP resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 7 finding item(s): 7 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tools/audit/seat/merge_train.py --self-test
             `tools/audit/seat/merge_train.py` is in the tree at this head
  ok         bash tools/audit/seat/train.sh --self-test
             `tools/audit/seat/train.sh` is in the tree at this head
  ok         python3 tests/closure.py select --diff a5ce51741d
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff a5ce51741d
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD
             `tools/audit/machinery_ratchet.py` is in the tree at this head
  unverified git grep -nE 'train\.sh"? (--queue|add)|merge_train\.py"?\)? (batch|run|add|sweep)|auto_train_argv\(' -- tools .github ':!*.md'
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -n 'gh", "pr", "merge"\|gh pr merge' -- tools/audit/seat/ ':!*.md'
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         gh pr view
             gh pr view: every long flag accepted

FIGURES: 9 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4073.md b/dev/programme/delivery/4073.md
new file mode 100644
index 0000000000..0933baa87f
--- /dev/null
+++ b/dev/programme/delivery/4073.md
@@ -0,0 +1 @@
+- [#4073](https://github.com/tvofi/heatpump_optimizer/pull/4073) — **open**, R11-CARRY-MERGE-TRAIN (part 2): r11 carry merge train p2 (R11-CARRY-MERGE-TRAIN)
diff --git a/tools/audit/seat/merge_train.py b/tools/audit/seat/merge_train.py
index fd2c177a7c..0e388212ab 100644
--- a/tools/audit/seat/merge_train.py
+++ b/tools/audit/seat/merge_train.py
@@ -279,6 +279,7 @@ import contextlib
 import datetime
 import fcntl
 import functools
+import io
 import json
 import os
 import re
@@ -550,6 +551,7 @@ FINAL_READERS = {
     ("tools/audit/seat/merge_train.py", "approval_owed"): "re-reads a head whose approval is owed: a deferral there is the policy gate's, not this read's",
     ("tools/audit/seat/merge_train.py", "Train.classify_at"): "the first read of the two-step: a red GATE is re-read against busy/sweep right after",
     ("tools/audit/seat/merge_train.py", "Train.wait_ci"): "the first read of the poll: a red GATE is re-read against busy right after",
+    ("tools/audit/seat/merge_train.py", "green_instant"): "a replay of a merged head's concluded history: every gate it reads is settled",
     ("tools/audit/seat/merge_train.py", "Train.main_green"): "main's tip: a push to main runs the full code run, no edit-run deferral exists there",
     ("tools/audit/seat/orchestrator_tick.py", "Tick._classify_reading"): "the fallback when classify_at cannot run: a red stays red (fail closed)",
 }
@@ -702,6 +704,51 @@ def green_gate_end(check_runs) -> "str | None":
         return None
 
 
+def green_instant(runs, required) -> "str | None":
+    """Carry 9, the recorder carry 0's benchmark reads: the earliest instant at
+    which `classify` reads GREEN over a head's check-run history (every attempt,
+    `filter=all`), replayed at each start and completion stamp -- a run started
+    by then and not completed reads in progress. Path-neutral: the chains and the
+    train landed heads whose history GitHub keeps alike. None: never GREEN."""
+    stamps = sorted({c[k] for c in runs for k in ("started_at", "completed_at") if c.get(k)})
+    for at in stamps:
+        seen = [c if c.get("completed_at") and c["completed_at"] <= at else dict(c, status="in_progress", conclusion=None)
+                for c in runs if c.get("started_at") and c["started_at"] <= at]
+        if classify(latest_runs(seen), required, FINAL)[0] == "green":  # mut:greenat
+            return at
+    return None
+
+
+def green_at_cmd(t: "Train", prs: "list[int]", out: Path) -> int:
+    """`green-at`: per merged pull request, `green_instant` at its merged head,
+    folded into <out> ({pr: iso}, the `merge_throughput.py flow --bench-green`
+    file); rc 1 when any pull request has no instant (left out: the bench reads
+    it unmatched, never a zero wait), 2 on an unreadable ruleset."""
+    try:
+        got = json.loads(out.read_text()) if out.exists() else {}
+        req = t.required(pr_head=True)
+    except (ValueError, OSError, Stop) as e:
+        print(f"REFUSE green-at: {e}")
+        return 2
+    rc = 0
+    for pr in prs:
+        # REST, never `gh pr view` (GraphQL, which a cloud seat's proxy refuses)
+        h = t.out("gh", "api", f"repos/{t.repo}/pulls/{pr}",
+                  "--jq", '(if .merged_at then "MERGED" else .state end) + " " + .head.sha').split()
+        merged = len(h) == 2 and h[0] == "MERGED"
+        code, runs, _ = (t.pages(f"repos/{t.repo}/commits/{h[1]}/check-runs?filter=all", "check_runs") if merged
+                         else (1, None, ""))
+        at = green_instant(runs, req) if code == 0 and runs else None
+        if at is None:
+            rc = 1
+            print(f"NO-GREEN #{pr} {' '.join(h)[:120] or 'unread'}")
+            continue
+        got[str(pr)] = at
+        print(f"GREEN #{pr} {h[1][:12]} {at}")
+    out.write_text(json.dumps(got, indent=1, sort_keys=True) + "\n")
+    return rc
+
+
 def sweep_settling(check_runs, now: float) -> bool:
     """Whether the newest green GATE suite completed at most SWEEP_SETTLE_SECONDS
     before <now> (epoch seconds), so gate-sweep's re-run of a red beside it may
@@ -1487,6 +1534,76 @@ def queue_lock(state: Path):
             fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
 
 
+# PC-1113-16 (carry 5 (b); 2026-11-14T00:57Z): with a train live under one state
+# dir, an automatic add started a second in the default state dir, because the
+# pidfile and QUEUE_LOCK are per state dir. One train per repository: a train on
+# main holds REPO_TRAINS/<owner>__<name> under an exclusive flock for its whole
+# life (the kernel drops it with the process, so no stale holder survives a
+# kill) and writes "<pid> <state dir>" into it; a second train on main for the
+# repository is refused whatever its state dir; `add --auto` and `sweep` given
+# no --state-dir read the live train's dir from it (`resolve_state_dir`).
+REPO_TRAINS = "merge_train.repos"
+
+
+def state_root() -> Path:
+    return Path(os.environ.get("HPO_STATE_DIR") or os.path.expanduser("~/.local/state/hpo"))
+
+
+def repo_train_file(repo: str) -> Path:
+    """The repository's train lock, beside the default state dir."""
+    return state_root() / REPO_TRAINS / repo.replace("/", "__")
+
+
+@contextlib.contextmanager
+def repo_train(repo: str, state: "str | Path"):
+    """Hold <repo>'s train lock while the body runs: yields None, or, when another
+    process holds it, the refusal naming that train's pid and state dir."""
+    f = repo_train_file(repo)
+    f.parent.mkdir(parents=True, exist_ok=True)
+    f.touch(exist_ok=True)
+    with open(f, "r+") as fh:
+        try:
+            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)  # mut:repolock
+        except OSError:
+            yield f"one train per repository: a live train holds {repo} ({fh.read().strip() or 'unread'})"
+            return
+        fh.truncate(0)
+        fh.write(f"{os.getpid()} {os.path.abspath(state)}\n")
+        fh.flush()
+        try:
+            yield None
+        finally:
+            fh.seek(0)
+            fh.truncate(0)
+            fh.flush()
+            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
+
+
+def live_train_dir(repo: str) -> "str | None":
+    """The state dir of <repo>'s live train, None when no train holds its lock."""
+    try:
+        fh = open(repo_train_file(repo))
+    except OSError:
+        return None
+    with fh:
+        try:
+            fcntl.flock(fh.fileno(), fcntl.LOCK_SH | fcntl.LOCK_NB)
+        except OSError:
+            held = fh.read().split(" ", 1)
+            return held[1].strip() or None if len(held) == 2 else None
+        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
+        return None
+
+
+def resolve_state_dir(a) -> str:
+    """--state-dir as given; else, for `add --auto` and `sweep`, the live train's
+    (`live_train_dir`); else the default under state_root()."""
+    if a.state_dir is not None:
+        return a.state_dir
+    live = live_train_dir(a.repo) if a.cmd == "sweep" or (a.cmd == "add" and a.auto) else None
+    return live or str(state_root() / "merge_train")
+
+
 def read_pid(path: Path) -> "int | None":
     try:
         return int(path.read_text().split()[0])
@@ -3532,8 +3649,10 @@ class Train:
             raise Stop("preflight", "the title did not pass preflight.sh: " + pf.strip()[-200:])
         self.unstale(h)
         said, swept, carried, undrafted = "(no output)", False, False, False
-        for k in range(1, self.merge_tries + 1):
-            if k == 1:
+        k = waits = 0
+        while k < self.merge_tries:
+            k += 1
+            if k == 1 and not waits:
                 self.review_settle(pr, h)
             else:
                 self.sleep(30)
@@ -3575,6 +3694,12 @@ class Train:
                 self.log(f"#{pr} base-branch policy refusal, whole: {' '.join(whole.split()) or '(no output)'}; "
                          f"read: {why}")
                 if wait:
+                    # Carry 5 (d): a required context still pending is a wait, not a
+                    # spent attempt; the waits are bounded by `polls`, wait_ci's cap.
+                    if waits >= self.polls:
+                        raise Stop("merge", f"not merged after {k} attempt(s) and {waits} wait(s), each refusal "
+                                   f"read as a wait: {why}; the last refusal: {said}", cls=BRANCH_POLICY)
+                    waits, k = waits + 1, k - 1
                     continue
                 if approval and not carried:
                     carried = True
@@ -6278,8 +6403,10 @@ def _self_test() -> int:
           "required context(s) red at aaaaaaaa: fast" in lines[-1]
           and any("policy refusal, whole: X Pull request" in ln and "add --auto." in ln for ln in lines))
     rc, lines, calls = go({"merge_outs": [POL_REF] * 3, "merge": ["OPEN None"] * 3})
-    check("policy refusal null: an unreadable merge state retries as today, three attempts",
-          rc == 1 and n7(calls) == 3 and "[BRANCH-POLICY] not merged after 3 attempts" in lines[-1])
+    check("policy refusal null: an unreadable merge state is a wait (policy_refusal), retried with no attempt "
+          "spent up to `polls` (2) waits, then stopped naming the reading: three merges",
+          rc == 1 and n7(calls) == 3 and "[BRANCH-POLICY] not merged after 1 attempt(s) and 2 wait(s)" in lines[-1]
+          and "the merge state could not be read" in lines[-1])
     rc, lines, calls = go({"merge_outs": [POL_REF], "merge": ["OPEN None", "MERGED " + "e" * 40],
                            "policy_state": pstate(fast=("IN_PROGRESS", None))})
     check("policy refusal with a required context still running waits: the next attempt merges",
@@ -7162,6 +7289,10 @@ def _self_test() -> int:
     _review_settle_self_test(check)
     _pre_approve_self_test(check)
     _rollup_draft_self_test(check)
+    _pending_wait_self_test(check)
+    _stuck_attempt_self_test(check)
+    _repo_train_self_test(check)
+    _green_at_self_test(check)
     _gate_race_self_test(check)
     _gate_reader_barrier_self_test(check)
     _state_self_test(check, go, merged, throwaway_git_init)
@@ -8395,6 +8526,150 @@ def _rollup_draft_self_test(check) -> None:
           and 'STAMP_HOLD_REF = "refs/heads/stamp-hold"' in (ROOT / "tools/release/stamp.py").read_text())
 
 
+def _pending_wait_self_test(check) -> None:
+    """Carry 5 (d) (PC-1113's train_guard.sh workaround, 2026-11-14): a merge
+    refused by base-branch policy that `policy_refusal` reads as `wait` (a
+    required context pending or unreported) spends no merge attempt; those
+    waits are bounded by `polls`, wait_ci's own cap, then the entry stops with
+    the last reading. A refusal that is not `wait` spends an attempt as before."""
+    H = "b" * 40
+
+    def land(refusals: int, wait: bool = True, polls: int = 6):
+        calls, lines, n = [], [], [0]
+
+        def run(argv, cwd=ROOT, stdin=None):
+            a = " ".join(argv)
+            calls.append(a)
+            if "gh pr merge" in a:
+                n[0] += 1
+                return (0, "") if n[0] > refusals else (1, "the base branch policy prohibits the merge")
+            if "preflight" in a:
+                return 0, "clean\n"
+            return 0, ""
+
+        def out(*argv):
+            return ("MERGED abc" if n[0] > refusals else "OPEN None") if "state,mergeCommit" in " ".join(argv) else ""
+        slept = [0]
+
+        def sleep(sec):  # a bound that never ends fails here, never hangs the self-test
+            slept[0] += 1
+            if slept[0] > 50:
+                raise Stop("probe", "the wait did not end within 50 sleeps")
+        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=sleep, log=lines.append,
+                  polls=polls, merge_tries=2, base="batch/x")
+        t.out, t.head, t.review_settle, t.unstale = out, (lambda pr: H), (lambda pr, h: None), (lambda h: None)
+        t.policy_refusal = lambda pr, h: (("required context(s) not yet green at bbbbbbbb: gate (x)", True, False)
+                                          if wait else ("required context(s) red at bbbbbbbb: gate (x)", False, False))
+        stop = None
+        try:
+            t.land(7, H, {"pr": 7}, [], lambda: None)
+        except Stop as s:
+            stop = s
+        return stop, sum("gh pr merge" in c for c in calls), lines
+    s, merges, _ = land(3)
+    check("carry 5 (d): three policy refusals read `wait` (a required context pending) spend no attempt of "
+          "merge_tries 2: the fourth merge lands",
+          s is None and merges == 4)
+    s, merges, _ = land(3, wait=False)
+    check("carry 5 (d) null: a refusal that is not `wait` (a red required context) parks after one attempt",
+          s is not None and merges == 1 and "parked" in s.why)
+    s, merges, lines = land(100, polls=3)
+    check("carry 5 (d) bound: a context pending forever stops after `polls` (wait_ci's cap) waits plus the "
+          "refusal past it, naming the last reading, under the not-merged prefix the serial recarry reads",
+          s is not None and merges == 4 and s.why.startswith("not merged after")
+          and "not yet green at bbbbbbbb: gate" in s.why and getattr(s, "cls", None) == BRANCH_POLICY)
+
+
+def _stuck_attempt_self_test(check) -> None:
+    """Carry 5 (e), #3492's deadlock (2026-11-13, ci.yml run 43167378212): a
+    failed gate of attempt 3 beside attempt 4's green in ONE check suite.
+    `latest_runs` keeps the newest-started gate per suite, so the suite reads
+    green; the attempts reversed read red, so the fixture is not vacuous.
+    (`classify` reads `latest_runs`' entry through the same `run_state`.)"""
+    def gate(conclusion, started, rid):
+        return {"id": rid, "name": GATE, "status": "completed", "conclusion": conclusion,
+                "started_at": started, "check_suite": {"id": 43167378212}}
+    a3, a4 = gate("failure", "2026-11-13T06:00:00Z", 3), gate("success", "2026-11-13T06:40:00Z", 4)
+    for label, runs in (("in listing order", [a3, a4]), ("reversed", [a4, a3])):
+        check(f"carry 5 (e) #3492: a failed attempt 3 beside attempt 4's green in one suite reads green ({label})",
+              run_state(latest_runs(runs)[GATE]) == "green")
+    b3, b4 = dict(a3, conclusion="success"), dict(a4, conclusion="failure")
+    check("carry 5 (e) null: the attempts' order reversed (the failure newest) reads red",
+          run_state(latest_runs([b3, b4])[GATE]) == "red")
+
+
+def _repo_train_self_test(check) -> None:
+    """Carry 5 (b), PC-1113-16: one train on main per repository, whatever its
+    state dir; `add --auto` and `sweep` with no --state-dir join the live one.
+    (main() points HPO_STATE_DIR at a temp dir for the self-test.)"""
+    d1, d2 = tempfile.mkdtemp(), tempfile.mkdtemp()
+    with repo_train("o/r", d1) as first:
+        with repo_train("o/r", d2) as second:
+            check("carry 5 (b): a second train for the repository under another state dir is refused, naming "
+                  "the live one's pid and state dir",
+                  first is None and second is not None and f"{os.getpid()} {d1}" in second)
+        with repo_train("o/other", d2) as other:
+            check("carry 5 (b) null: a train for another repository is not refused", other is None)
+        ns = lambda *a: _parser().parse_args(list(a))  # noqa: E731
+        check("carry 5 (b): `sweep` and `add --auto` given no --state-dir read the live train's dir",
+              [resolve_state_dir(ns("sweep", "--repo", "o/r")),
+               resolve_state_dir(ns("add", "7", "v", "--repo", "o/r", "--auto"))] == [d1, d1])
+        default = str(state_root() / "merge_train")
+        q = Path(tempfile.mkdtemp()) / "q.json"
+        q.write_text("[]\n")
+        out = io.StringIO()
+        with contextlib.redirect_stdout(out):
+            rcs = [main([cmd, str(q), "--repo", "o/r", "--state-dir", d2]) for cmd in ("run", "batch")]
+        check("carry 5 (b): `run` and `batch` on main beside the live train refuse (rc 2) before any train runs",
+              rcs == [2, 2] and out.getvalue().count("REFUSE one train per repository") == 2)
+        check("carry 5 (b) null: an explicit --state-dir stands, and a hand `add` (no --auto) keeps the default",
+              [resolve_state_dir(ns("sweep", "--repo", "o/r", "--state-dir", "x")),
+               resolve_state_dir(ns("add", "7", "v", "--repo", "o/r"))] == ["x", default])
+    with repo_train("o/r", d2) as again:
+        check("carry 5 (b) null: once the live train ends its lock is free: a train after it starts, and an "
+              "auto add reads the default dir",
+              again is None and resolve_state_dir(_parser().parse_args(["sweep", "--repo", "o/s"]))
+              == str(state_root() / "merge_train"))
+    check("carry 5 (b): no train holding the lock reads no live dir", live_train_dir("o/r") is None)
+
+
+def _green_at_self_test(check) -> None:
+    """Carry 9: `green_instant` over a merged head's check-run history, and the
+    `green-at` file merge_throughput.py's --bench-green reads."""
+    def cr(name, start, done=None, conclusion="success", suite=1):
+        return {"name": name, "started_at": start, "check_suite": {"id": suite},
+                **({"status": "completed", "completed_at": done, "conclusion": conclusion} if done else
+                   {"status": "in_progress", "conclusion": None})}
+    T = lambda hm: f"2026-11-20T{hm}:00Z"  # noqa: E731
+    req = [GATE, "fast"]
+    hist = [cr("fast", T("10:00"), T("10:20")), cr(GATE, T("10:00"), T("10:05"), "failure"),
+            cr(GATE, T("10:30"), T("10:50")), cr("slow-extra", T("10:00"), T("11:00"))]
+    check("carry 9: the instant classify first reads GREEN is the re-run gate's completion, not the failed "
+          "attempt's and not a later non-required completion", green_instant(hist, req) == T("10:50"))
+    check("carry 9 null: the re-run gate still in progress never reads GREEN",
+          green_instant(hist[:2] + [cr(GATE, T("10:30"))] + hist[3:], req) is None)
+    check("carry 9 null: a required context with no run never reads GREEN",
+          green_instant([c for c in hist if c["name"] != "fast"], req) is None)
+    check("carry 9 null: a red required context concluded after the gate keeps it RED",
+          green_instant(hist[1:] + [cr("fast", T("10:00"), T("10:55"), "failure")], req) is None)
+    d = Path(tempfile.mkdtemp())
+    f = d / "green.json"
+    f.write_text('{"5": "2026-11-01T00:00:00Z"}\n')
+    t = Train("o/r", d, None, "", (), 1, run=lambda *a, **k: (0, ""), sleep=lambda s: None, log=lambda m: None)
+    t.required = lambda pr_head=False: req
+    heads = {7: "MERGED " + "a" * 40, 8: "MERGED " + "b" * 40, 9: "OPEN " + "c" * 40}
+    t.out = lambda *a: heads[int(a[2].rsplit("/", 1)[1])] if a[:2] == ("gh", "api") else ""
+    seen: list = []
+    t.pages = lambda path, key="": (seen.append(path), (0, hist if "a" * 40 in path else hist[:2], ""))[1]
+    out = io.StringIO()
+    with contextlib.redirect_stdout(out):
+        rc = green_at_cmd(t, [7, 8, 9], f)
+    check("carry 9 green-at: a merged head's instant is folded into the file beside the entries already there; "
+          "a head never GREEN and an unmerged one are left out (rc 1), read over every attempt (filter=all)",
+          rc == 1 and json.loads(f.read_text()) == {"5": "2026-11-01T00:00:00Z", "7": T("10:50")}
+          and out.getvalue().count("NO-GREEN") == 2 and all("filter=all" in p for p in seen) and len(seen) == 2)
+
+
 def _pre_approve_self_test(check) -> None:
     """P628 / carry 1's acceptance (i)-(v), at `pre_approve` with every step 1-5
     read stubbed; (vi)'s ordering runs through the whole batch in `_self_test`."""
@@ -12144,7 +12419,7 @@ def _parser() -> argparse.ArgumentParser:
                                  "Default: off -- the HOLDER refusal.")
     train_opts.add_argument("--approver-role", default="the orchestrator")
     train_opts.add_argument("--ignore-red", action="append", help="a check whose red does not stop the train (default tests / nightly-status)")
-    train_opts.add_argument("--state-dir", default=os.path.join(os.environ.get("HPO_STATE_DIR") or os.path.expanduser("~/.local/state/hpo"), "merge_train"))
+    train_opts.add_argument("--state-dir", help="default: `resolve_state_dir`")
     r = sub.add_parser("run", parents=[common, train_opts])
     r.add_argument("queue")
     b = sub.add_parser("batch", parents=[common, train_opts])
@@ -12201,7 +12476,7 @@ def _parser() -> argparse.ArgumentParser:
                              "train.sh launch, which runs RECOMMENDED")
     sw.add_argument("--mandate", help="passed to the started train; omit to never approve a code-owned head")
     sw.add_argument("--stamp", action="store_true", help="a stamp's sweep: record pull requests are added too")
-    sw.add_argument("--state-dir", default=train_opts.get_default("state_dir"))
+    sw.add_argument("--state-dir", help="default: the live train's (`resolve_state_dir`)")
     w = sub.add_parser("wait-ci", parents=[common])
     w.add_argument("sha")
     # K15: the classifier for a caller outside the train -- merge_pr.sh's
@@ -12229,6 +12504,12 @@ def _parser() -> argparse.ArgumentParser:
                         help="`VERDICT <head> <comment id>` (rc 0) when the newest posted verdict on <pr> is "
                              "verdict/<pr>'s tip and merge (the add check's read); else why not, rc 1")
     pv.add_argument("pr", type=int)
+    ga = sub.add_parser("green-at", parents=[common],
+                        help="carry 9: per merged pull request, the earliest instant classify reads GREEN over its "
+                             "merged head's check-run history, folded into OUT ({pr: iso}, merge_throughput.py "
+                             "flow --bench-green's file); rc 1 when any has none, 2 unreadable")
+    ga.add_argument("out")
+    ga.add_argument("prs", type=int, nargs="+")
     sub.add_parser("owed-reds", parents=[common],
                    help="the check names whose red a pull-request body owes an answer, one per line: "
                         "judged(gating_names(required(pr_head=True))); an unreadable ruleset is rc 2")
@@ -12260,6 +12541,8 @@ def main(argv: list[str]) -> int:
     if argv[:1] == ["add"] and "--" in argv:  # the train.sh flags a started train gets
         argv, rest = argv[:argv.index("--")], argv[argv.index("--") + 1:]
     a = _parser().parse_args(argv)
+    if hasattr(a, "state_dir"):
+        a.state_dir = resolve_state_dir(a)
     if a.cmd == "add":
         if a.auto and rest:
             print("REFUSE add: --auto is the started train's flags; give it or `-- <train.sh flags>`, not both")
@@ -12295,6 +12578,8 @@ def main(argv: list[str]) -> int:
             got = f"{s.step}: {s.why}"
         print(got if isinstance(got, str) else f"VERDICT {got[0]} {got[1]}")
         return 1 if isinstance(got, str) else 0
+    if a.cmd == "green-at":
+        return green_at_cmd(Train(a.repo, Path("."), None, "", (), a.min_runs), a.prs, Path(a.out))
     if a.cmd == "owed-reds":
         rc, out = owed_reds(Train(a.repo, Path("."), None, "", (), a.min_runs))
         print(out)
@@ -12340,15 +12625,21 @@ def main(argv: list[str]) -> int:
     if a.cmd == "run" and queue and all(isinstance(b, list) for b in queue):
         print("REFUSE queue: `run` takes one flat queue; several batches are `batch`'s")
         return 2
-    ignore = tuple(a.ignore_red) if a.ignore_red else ("tests / nightly-status",)
-    opts = dict(approval_carry=a.approval_carry, main_moved_tries=a.main_moved_tries,
-                bot_prs=a.bot_prs, pre_flight=a.pre_flight, free_holders=a.free_holders)
-    wire_quiet(a, opts)
-    if a.cmd == "batch":
+    # A batch/ rehearsal merges nothing into main and takes no repository lock.
+    main_train = (a.base if a.cmd == "batch" else "main") == "main"
+    with (repo_train(a.repo, a.state_dir) if main_train else contextlib.nullcontext()) as refused:
+        if refused:
+            print(f"REFUSE {refused}")
+            return 2
+        ignore = tuple(a.ignore_red) if a.ignore_red else ("tests / nightly-status",)
+        opts = dict(approval_carry=a.approval_carry, main_moved_tries=a.main_moved_tries,
+                    bot_prs=a.bot_prs, pre_flight=a.pre_flight, free_holders=a.free_holders)
+        wire_quiet(a, opts)
+        if a.cmd == "batch":
+            return Train(a.repo, Path(a.state_dir), a.mandate, a.approver_role, ignore, a.min_runs,
+                         base=a.base, skip_bad=a.skip_bad, overlap=a.overlap, **opts).batch(queue, a.tag)
         return Train(a.repo, Path(a.state_dir), a.mandate, a.approver_role, ignore, a.min_runs,
-                     base=a.base, skip_bad=a.skip_bad, overlap=a.overlap, **opts).batch(queue, a.tag)
-    return Train(a.repo, Path(a.state_dir), a.mandate, a.approver_role, ignore, a.min_runs,
-                 **opts).train(queue)
+                     **opts).train(queue)
 
 
 #: Self-test only: Train wraps an injected `run` so a stub refuses a paged read
diff --git a/tools/audit/seat/train.sh b/tools/audit/seat/train.sh
index 43e9ce8eb2..f5b09450f5 100755
--- a/tools/audit/seat/train.sh
+++ b/tools/audit/seat/train.sh
@@ -31,6 +31,8 @@
 #     after a block buffer fills;
 #   * a pidfile per state dir refusing a second live train on the same state
 #     (two concurrent trains on one state dir have corrupted a queue mid-run);
+#     the train it runs takes merge_train.py's repository lock (`repo_train`),
+#     so a second train on main under another state dir refuses too;
 #   * the log and the exit code under the state dir (train.log, rc), so a
 #     detached caller and the next session read the same places.
 # A launch runs the recommended set, `RECOMMENDED` in merge_train.py (the merge

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
