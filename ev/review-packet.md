# Review packet #4257
head: 2b1930a90cc5a34502cfbd9e812aa5ac54024f30
base: 34f1196f9e2e5507311b30154e405ac13c212272

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
cancel-superseded id=150764077590 queued
prelude id=150764077248 queued

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4257's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 8ffdacdb: R11-TRAIN-THROUGHPUT-P2: R11-TRAIN-THROUGHPUT-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item 8f089ac0: R11-TRAIN-THROUGHPUT-P2: R11-TRAIN-THROUGHPUT-P2 resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tools/pr/merge_main_bot.py --self-test
             `tools/pr/merge_main_bot.py` is in the tree at this head
  unverified python3 -c "import sys; sys.path.insert(0,'tools/pr'); import merge_main_bot as b, json, subprocess; [print(p['number'], repr(b.merge_verdict('tvofi/heatpump_optimizer', p['number'], p['head']['sha']))) for p in json.loads(subprocess.run(['gh','api','repos/tvofi/heatpump_optimizer/pulls?state=open&per_page=100'],capture_output=True,text=True).stdout)]"
             python3 runs an inline script rather than a file
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 3 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4257.md b/dev/programme/delivery/4257.md
new file mode 100644
index 0000000000..1fca91e06d
--- /dev/null
+++ b/dev/programme/delivery/4257.md
@@ -0,0 +1 @@
+- [#4257](https://github.com/tvofi/heatpump_optimizer/pull/4257) — **open**, Leave a merge-verdict head to merge turn: the merge-main bot skips it and merges with the drivers (R11-CI-MERGEMAIN-VERDICT-SAFE)
diff --git a/tools/pr/merge_main_bot.py b/tools/pr/merge_main_bot.py
index f4adb63b01..a07892a468 100644
--- a/tools/pr/merge_main_bot.py
+++ b/tools/pr/merge_main_bot.py
@@ -26,6 +26,14 @@ IT PUSHES ONLY WHEN ALL OF THESE HOLD, and says which one failed otherwise:
     relayed under the status line: `claim_refusal`);
   - the push is a fast-forward of the head it read (never forced): a head that
     moved since is left for the next push to `main`;
+  - the head holds no merge verdict AT THAT HEAD, read as the train's queue
+    admission reads it (`merge_train.py posted-verdict`; `merge_verdict`), and
+    the read succeeded (R11-CI-MERGEMAIN-VERDICT-SAFE, tvofi 2026-12-12): a
+    push there moves the head off its verdict, which then needs a carry or a
+    re-review (#4224: verdict at 0954f066, and this bot's `ci: merge main`
+    97e37098 on it twelve minutes later). Such a head absorbs main at its merge turn
+    instead. A verdict naming an older head holds nothing at this one, so that
+    head merges as before; an unread verdict leaves the head alone;
   - no job of the mutation PIN CHAIN (`tests / mutation`, `tests /
     mutation-pins (*)`, `tests / mutation-autofix`: tests.yml's jobs as the
     umbrella ci.yml names them) is still queued or running at
@@ -141,9 +149,10 @@ def claim_refusal(driver_err: str) -> str:
 def decide(*, mergeable, same_repo: bool, contains_main: bool,
            text_conflicts: list[str], drivers: dict[str, str],
            driver_rc: int, driver_conflicts: list[str], driver_err: str,
-           pins: "list[str] | None" = ()) -> str:
-    """One pull request's status; only `merge` pushes. `pins` is the pin
-    chain still running at the head (`pins_running`), None when unread."""
+           verdict: "str | None" = "", pins: "list[str] | None" = ()) -> str:
+    """One pull request's status; only `merge` pushes. `verdict` is the merge
+    verdict held at the head (`merge_verdict`: "" none, None unread); `pins`
+    the pin chain still running there (`pins_running`), None when unread."""
     if not same_repo:
         return "skip-fork"
     if mergeable is not False:
@@ -158,6 +167,10 @@ def decide(*, mergeable, same_repo: bool, contains_main: bool,
     if driver_rc != 0 or driver_conflicts or "refused" in driver_err.lower():
         return ("skip-driver-refused " + ",".join(driver_conflicts or text_conflicts)
                 + claim_refusal(driver_err))
+    if verdict is None:
+        return "skip-verdict-unread"
+    if verdict:
+        return "skip-verdict-held " + verdict
     if pins is None:
         return "skip-pins-unread"
     if pins:
@@ -198,11 +211,44 @@ def pins_running(repo_slug: str, head: str, api=None) -> "list[str] | None":
         return None
 
 
+#: posted_verdict's answers that mean "no merge verdict at the bus tip" (rc 1):
+#: none is held, so the head merges as it did before the verdict rule. Any other
+#: rc-1 line is a read that failed, and fails closed. Each is a substring of a
+#: string merge_train.py writes, which the self-test reads in that file.
+NO_VERDICT = ("no confirmed verdict on the bus", "is confirmed and not posted",
+              "the newest posted verdict (comment", "the newest verdict is ",
+              "stale merge verdict: ")
+TRAIN = ROOT / "tools/audit/seat/merge_train.py"
+
+
+def _run(argv: list[str]) -> tuple[int, str]:
+    r = subprocess.run(argv, capture_output=True, text=True, cwd=ROOT)
+    return r.returncode, r.stdout + r.stderr
+
+
+def merge_verdict(repo_slug: str, n: int, head: str, run=None) -> "str | None":
+    """The merge verdict pull request <n> holds AT <head>, as the train reads
+    it (`merge_train.py posted-verdict`, the queue's own admission read):
+    `comment <id>` when it is a merge verdict naming <head>; "" when there is
+    none, or it names an older head (that verdict is already lost, and the
+    head merges as before); None when the read failed (fail closed)."""
+    rc, out = (run or _run)([sys.executable, "-I", str(TRAIN), "posted-verdict", str(n),
+                             "--repo", repo_slug])
+    line = next((ln for ln in out.splitlines() if ln.strip()), "")
+    f = line.split()
+    if rc == 0 and len(f) == 3 and f[0] == "VERDICT":
+        return f"comment {f[2]}" if f[1] == head else ""
+    if rc == 1 and any(r in line for r in NO_VERDICT):
+        return ""
+    return None
+
+
 def plan_one(repo: str, head: str, main: str, *, mergeable, same_repo: bool,
-             pins=lambda: None) -> tuple[str, str]:
+             verdict=lambda: None, pins=lambda: None) -> tuple[str, str]:
     """(status, merge tree) for one head against `main`, in a checkout of `main`.
-    `pins()` is read only when every other condition says merge; a caller that
-    passes none has not read the chain, which fails closed (skip-pins-unread)."""
+    `verdict()` and then `pins()` are read only when every other condition says
+    merge; a caller that passes none has read neither, which fails closed
+    (skip-verdict-unread, skip-pins-unread)."""
     drivers = driver_paths(repo, main)
     contains = git(repo, "merge-base", "--is-ancestor", main, head, check=False).returncode == 0
     rc0, _, c0, _ = merge_tree(repo, head, main, text_only=sorted(set(drivers.values())))
@@ -212,7 +258,10 @@ def plan_one(repo: str, head: str, main: str, *, mergeable, same_repo: bool,
                  driver_conflicts=c1, driver_err=err1)
     status = decide(**facts)
     if status == "merge":
-        status = decide(**facts, pins=pins())
+        v = verdict()
+        status = decide(**facts, verdict=v)
+        if status == "merge":
+            status = decide(**facts, verdict=v, pins=pins())
     return status, tree
 
 
@@ -244,10 +293,11 @@ def mergeable_of(repo_slug: str, n: int, tries: int = 6, wait: float = 10.0, api
 
 
 def plan_pr(repo_slug: str, p: dict, main: str, repo: str = ".", api=None,
-            fetch: bool = True) -> tuple[str, str, str]:
+            fetch: bool = True, run=None) -> tuple[str, str, str]:
     """(status, merge tree, head) for one open pull request `p` of the list:
-    its mergeable state, its head fetched, `plan_one` with the head's pin
-    chain read through `api` -- the one production caller of both."""
+    its mergeable state, its head fetched, `plan_one` with the head's merge
+    verdict read through `run` and its pin chain through `api` -- the one
+    production caller of all three."""
     n = p["number"]
     same = (p["head"].get("repo") or {}).get("full_name") == repo_slug
     if not same:
@@ -257,6 +307,7 @@ def plan_pr(repo_slug: str, p: dict, main: str, repo: str = ".", api=None,
     if fetch:
         git(repo, "fetch", "-q", "--no-tags", "origin", f"+refs/pull/{n}/head:refs/merge-main/{n}")
     status, tree = plan_one(repo, head, main, mergeable=pr.get("mergeable"), same_repo=True,
+                            verdict=lambda: merge_verdict(repo_slug, n, head, run=run),
                             pins=lambda: pins_running(repo_slug, head, api=api))
     return status, tree, head
 
@@ -357,6 +408,53 @@ def self_test() -> int:
     check("decide: the earlier refusals still decide first (a clean head is skip-not-dirty, pins or not)",
           decide(**{**base, "mergeable": True}, pins=["mutation-pins (1)"]) == "skip-not-dirty")
 
+    # THE MERGE VERDICT (R11-CI-MERGEMAIN-VERDICT-SAFE; tvofi, 2026-12-12): a head
+    # holding a merge verdict at that head is left untouched -- the bot's push
+    # moved #4224's head off its verdict at 0954f066 -- and absorbs main at its
+    # merge turn instead. `verdict` is merge_verdict's read: "" none, None unread.
+    check("decide: a head holding a merge verdict at that head is left alone",
+          decide(**base, verdict="comment 77") == "skip-verdict-held comment 77",
+          decide(**base, verdict="comment 77"))
+    check("decide: an unread verdict is left alone too (fail closed)",
+          decide(**base, verdict=None) == "skip-verdict-unread", decide(**base, verdict=None))
+    check("decide: a head with no merge verdict still merges, as before this change (null control)",
+          decide(**base, verdict="") == "merge" and decide(**base, verdict="", pins=[]) == "merge")
+    check("decide: the earlier refusals still decide first (a clean head is skip-not-dirty, verdict or not)",
+          decide(**{**base, "mergeable": True}, verdict="comment 77") == "skip-not-dirty")
+
+    def ran(rc, out):
+        return lambda argv: (rc, out)
+    H = "a" * 40
+    for label, rc, out, want in (
+            ("rc 0 naming this head", 0, f"VERDICT {H} 123\n", "comment 123"),
+            ("rc 0 naming an older head (the verdict this head lost)", 0, f"VERDICT {'b' * 40} 123\n", ""),
+            ("no confirmed verdict", 1, "no confirmed verdict on the bus (verdict/7)\n", ""),
+            ("a blocked newest verdict", 1, f"the newest verdict is blocked: Fix review: blocked {H} x\n", ""),
+            ("a confirmed, unposted tip", 1, f"verdict/7 at {H} is confirmed and not posted\n", ""),
+            ("a superseded posting", 1, f"the newest posted verdict (comment 9) is not verdict/7's tip {H}\n", ""),
+            ("a stale merge verdict", 1, "stale merge verdict: its nonce 1234abcd was dispatched at x\n", ""),
+            ("an undecidable stale verdict", 1, "stale merge verdict undecidable: verdict/7's history could not be read\n", None),
+            ("unreadable comments", 1, "its comments could not be read: HTTP 502\n", None),
+            ("an unreadable bus", 1, "the verdict bus could not be read: x\n", None),
+            ("a crash (rc 2, a traceback)", 2, "Traceback (most recent call last):\n", None),
+            ("rc 0 with no VERDICT line", 0, "\n", None)):
+        got = merge_verdict("o/r", 7, H, run=ran(rc, out))
+        check(f"merge_verdict: {label} reads {want!r}", got == want, repr(got))
+    got = _run([sys.executable, "-c", "import sys; print('VERDICT x 1'); print('why', file=sys.stderr); sys.exit(1)"])
+    check("_run (merge_verdict's default runner) returns the rc and stdout, then stderr, as text",
+          got == (1, "VERDICT x 1\nwhy\n"), repr(got))
+    seen = []
+    merge_verdict("o/r", 7, H, run=lambda argv: (seen.append(argv), (1, "no confirmed verdict on the bus"))[1])
+    check("merge_verdict asks the train's own reader: merge_train.py posted-verdict <pr> --repo <slug>",
+          seen and seen[0][-4:] == ["posted-verdict", "7", "--repo", "o/r"]
+          and seen[0][-5].endswith("tools/audit/seat/merge_train.py"), repr(seen))
+    # The no-verdict reasons are the train's strings: a rewording there must
+    # redden here, or every no-verdict head would read unread and never merge.
+    train_src = (ROOT / "tools/audit/seat/merge_train.py").read_text()
+    missing = [r for r in NO_VERDICT if r not in train_src]
+    check("every NO_VERDICT reason is a string merge_train.py's posted_verdict writes", not missing,
+          repr(missing))
+
     def api(world):
         def get(path):
             world.setdefault("reads", []).append(path)
@@ -441,12 +539,23 @@ def self_test() -> int:
         g("checkout", "-q", "main")
         Path(r, "led.json").write_text("a\nc\nz\n"); g("commit", "-qam", "m1")
         m1 = g("rev-parse", "HEAD").stdout.strip()
-        status, tree = plan_one(r, fix, m1, mergeable=False, same_repo=True, pins=lambda: [])
+        none = lambda: ""
+        status, tree = plan_one(r, fix, m1, mergeable=False, same_repo=True, verdict=none, pins=lambda: [])
         check("a ledger-only conflict the driver resolves is planned for a merge",
               status == "merge", status)
-        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True)
+        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True, verdict=none)
         check("plan_one with no pin read passed fails CLOSED (skip-pins-unread), never as settled",
               status == "skip-pins-unread", status)
+        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True, pins=lambda: [])
+        check("plan_one with no verdict read passed fails CLOSED (skip-verdict-unread)",
+              status == "skip-verdict-unread", status)
+
+        def unasked():
+            raise AssertionError("the pin chain was read for a head its verdict already keeps")
+        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True,
+                             verdict=lambda: "comment 5", pins=unasked)
+        check("a driver-resolvable head holding its merge verdict is left untouched, its pins unread",
+              status == "skip-verdict-held comment 5", status)
         # THE PRODUCTION WIRE (review of #2297, M11): plan_pr is run()'s one
         # per-PR step; its pin read goes through the same api as its PR read.
         def bot_api(jobs, runs_pages=None):
@@ -460,20 +569,34 @@ def self_test() -> int:
                 return {"jobs": jobs}
             return get
         listed = {"number": 7, "head": {"sha": fix, "ref": "fix", "repo": {"full_name": "o/r"}}}
+        asked = []
+        no_v = lambda argv: (asked.append(argv[-3]), (1, "no confirmed verdict on the bus (verdict/7)"))[1]
         got = plan_pr("o/r", listed, m1, r, api=bot_api([{"name": "tests / mutation-pins (3)", "status": "in_progress"}]),
-                      fetch=False)
+                      fetch=False, run=no_v)
         check("plan_pr (run()'s per-PR step) reads the head's pin chain: a running shard is skip-pins-running",
               got[0] == "skip-pins-running tests / mutation-pins (3)", repr(got[0]))
         got = plan_pr("o/r", listed, m1, r, api=bot_api([{"name": "tests / mutation-pins (3)", "status": "completed"}]),
-                      fetch=False)
+                      fetch=False, run=no_v)
         check("... and the same head with its chain settled merges (null control)", got[0] == "merge", repr(got[0]))
-        hundred = [{"id": 900 + i, "status": "completed"} for i in range(100)]
+        check("plan_pr asks the verdict of the listed pull request's number", asked and set(asked) == {"7"},
+              repr(asked))
+        got = plan_pr("o/r", listed, m1, r, fetch=False,
+                      api=bot_api([{"name": "tests / mutation-pins (3)", "status": "completed"}]),
+                      run=lambda argv: (0, f"VERDICT {fix} 7612009375\n"))
+        check("plan_pr: the same settled head holding a merge verdict at that head is left untouched",
+              got[0] == "skip-verdict-held comment 7612009375", repr(got[0]))
         got = plan_pr("o/r", listed, m1, r, fetch=False,
+                      api=bot_api([{"name": "tests / mutation-pins (3)", "status": "completed"}]),
+                      run=lambda argv: (0, f"VERDICT {m1} 7612009375\n"))
+        check("plan_pr: a merge verdict at another head holds nothing at this one: it merges (null control)",
+              got[0] == "merge", repr(got[0]))
+        hundred = [{"id": 900 + i, "status": "completed"} for i in range(100)]
+        got = plan_pr("o/r", listed, m1, r, fetch=False, run=no_v,
                       api=bot_api([{"name": "tests / mutation-autofix", "status": "queued"}],
                                   runs_pages=[hundred, [{"id": 5, "status": "in_progress"}]]))
         check("the runs read pages past the first 100 runs (the Tests run on page 2 still holds the head)",
               got[0] == "skip-pins-running tests / mutation-autofix", repr(got[0]))
-        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True,
+        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True, verdict=none,
                              pins=lambda: ["mutation-pins (1)"])
         check("the same head with its pin chain running is not merged (plan_one asks the chain)",
               status == "skip-pins-running mutation-pins (1)", status)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
