# Review packet #4326
head: fa053d712aaa50638deca0eb2cd11b84ce549d5c
base: 173db73555bcffc771bffa235a073468fe63deec

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=154134882736 success
arch-score / arch-score id=154214893731 success
budget-raise-gate / budget-raise-gate id=154214870421 success
cancel-superseded id=154214875744 success
codeql id=154214808698 skipped
codeql / Analyze (actions) id=154214784485 success
codeql / Analyze (javascript-typescript) id=154214844908 success
codeql / Analyze (python) id=154214843146 success
gate id=154214808392 failure
governance id=154214809359 skipped
governance / env-matrix id=154214872927 success
governance / instrument-self-tests id=154214873563 success
governance / policy-docs id=154214785371 failure
governance / record id=154214880510 skipped
governance / wave-script id=154214852562 success
hassfest id=154214809231 skipped
hassfest / hassfest id=154214783369 success
kernel-points id=154214874963 skipped
pr-contract id=154214811866 skipped
pr-contract / pr-contract id=154214808691 failure
prelude id=154214910721 success
sweep-self id=154215838644 skipped
tests id=154214886104 skipped
tests / arch-instrument id=154214786339 success
tests / briefs id=154214857352 success
tests / browser id=154214785561 success
tests / ci-ratchet id=154214787191 skipped
tests / claims-autofix id=154214788189 skipped
tests / closure-scope id=154214886922 success
tests / closures id=154214786186 success
tests / closures-autofix id=154214787195 skipped
tests / coverage id=154214785336 success
tests / coverage-ratchet id=154214788098 success
tests / fast (3.14, 1/2) id=154214787219 success
tests / fast (3.14, 2/2) id=154214785679 success
tests / graders-head-copy id=154214787417 success
tests / lane-proofs id=154214787361 success
tests / mutation id=154214785588 success
tests / mutation-autofix id=154214786518 skipped
tests / mutation-pins id=154214786397 skipped
tests / nightly-ha id=154214786442 skipped
tests / nightly-status id=154214887007 failure
tests / replay id=154214787265 skipped
tests / typing id=154214785417 success
validate id=154214899379 skipped
validate / validate-hacs id=154214846739 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4326's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `pr-contract / pr-contract` is not named in ## Red checks
required-red: required context `gate` concluded failure at fa053d712aaa50638deca0eb2cd11b84ce549d5c (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4326's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified python3 -c "import sys;sys.path.insert(0,'tools/audit/seat');import prune_refs,collections;P=prune_refs.live_prs('tvofi/heatpump_optimizer');print(len(P),collections.Counter(p['state'] for p in P))"
             python3 runs an inline script rather than a file
  ok         python3 tools/audit/seat/closeout.py --self-test
             `tools/audit/seat/closeout.py` is in the tree at this head
  ok         python3 tools/audit/seat/prune_refs.py --self-test
             `tools/audit/seat/prune_refs.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 173db73555bcffc771bffa235a073468fe63deec
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 173db73555bcffc771bffa235a073468fe63deec
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head
  unverified python3 vacuous_probe.py --repo . --head HEAD --base 173db73555bcffc771bffa235a073468fe63deec
             `vacuous_probe.py` does not look like a path in this tree

FIGURES: 6 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4326.md b/dev/programme/delivery/4326.md
new file mode 100644
index 0000000000..c43a0afc6f
--- /dev/null
+++ b/dev/programme/delivery/4326.md
@@ -0,0 +1 @@
+- [#4326](https://github.com/tvofi/heatpump_optimizer/pull/4326) — **open**, R11-CLOSEOUT-CLEANUP: closeout derives the round's own group; dry plan recorded (R11-CLOSEOUT-CLEANUP)
diff --git a/tools/audit/seat/closeout.py b/tools/audit/seat/closeout.py
index e6c6c6a496..f78ede07d2 100644
--- a/tools/audit/seat/closeout.py
+++ b/tools/audit/seat/closeout.py
@@ -81,6 +81,7 @@ from pathlib import Path
 
 HERE = Path(__file__).resolve().parent
 sys.path.insert(0, str(HERE))
+import gh_read  # noqa: E402
 import prune_refs  # noqa: E402
 import roster_lib  # noqa: E402
 
@@ -156,19 +157,22 @@ class Ctx:
                 for ln in out.splitlines() if "refs/heads/" in ln}
 
     # -- reads that a test replaces --------------------------------------
-    def gh_json(self, *args):
-        r = subprocess.run(["gh", *args], capture_output=True, text=True)
-        return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None
+    #: REST only (`gh issue list` and `gh pr list` are GraphQL, which a cloud
+    #: seat's proxy refuses); an unread list is None, never empty.
+    gh_run = staticmethod(prune_refs._gh_run)
 
     def open_issues(self):
         if self.issues_file:
             return json.load(open(self.issues_file, encoding="utf-8"))
-        return self.gh_json("issue", "list", "--repo", self.repo, "--state", "open",
-                            "--limit", "1000", "--json", "number,title")
+        code, rows, _why = gh_read.read_pages(self.gh_run, f"repos/{self.repo}/issues?state=open")
+        return None if code else [{"number": r["number"], "title": r["title"]}
+                                  for r in rows if "pull_request" not in r]
 
     def open_prs(self):
-        return self.gh_json("pr", "list", "--repo", self.repo, "--state", "all",
-                            "--limit", "3000", "--json", "number,state,headRefName")
+        try:
+            return prune_refs.live_prs(self.repo, run=self.gh_run)
+        except RuntimeError:
+            return None
 
     def brief_lint(self):
         r = subprocess.run(["node", "tools/policy/brief_lint.mjs"], cwd=self.checkout,
@@ -497,6 +501,31 @@ def self_test() -> int:
     check("a round-11 roster proceeds past its own group and names R10's as a blocker",
           roster_blockers(r11, self_group_for("wave-r11-groups.json"))
           == ["R10-CLOSEOUT-CLEANUP"])
+    # The live readers go over REST (a cloud seat's proxy refuses GraphQL): an
+    # issue page's pull requests are dropped; a refused read is None, never [].
+    check("the live reader is prune_refs' REST runner",
+          getattr(Ctx, "gh_run", None) is prune_refs._gh_run)
+    rd = Ctx.__new__(Ctx)
+    rd.repo, rd.issues_file, asked = "o/r", "", []
+
+    def rest(argv):
+        asked.append(argv)
+        if argv[1] != "api":
+            return 1, "GraphQL refused"
+        if "/issues?" in argv[2]:
+            return 0, ('{"number": 5, "title": "i"}\n'
+                       '{"number": 6, "title": "p", "pull_request": {}}\n')
+        return 0, '{"number": 6, "state": "open", "merged_at": null, "head": {"ref": "fix/p"}}\n'
+    rd.gh_run = rest
+    check("open_issues reads REST and drops pull requests",
+          rd.open_issues() == [{"number": 5, "title": "i"}])
+    check("open_prs reads REST in the gh pr list shape",
+          rd.open_prs() == [{"number": 6, "state": "OPEN", "headRefName": "fix/p"}])
+    check("no reader asks GraphQL (`gh issue` / `gh pr`)",
+          len(asked) == 2 and all(a[1] == "api" for a in asked))
+    rd.gh_run = lambda argv: (1, "HTTP 403")
+    check("a refused read is None for both lists, never empty",
+          rd.open_issues() is None and rd.open_prs() is None)
     try:
         self_group_for("notes.json")
         refused = False
diff --git a/tools/audit/seat/prune_refs.py b/tools/audit/seat/prune_refs.py
index 9a46bd9749..70310305a5 100644
--- a/tools/audit/seat/prune_refs.py
+++ b/tools/audit/seat/prune_refs.py
@@ -227,12 +227,25 @@ def read_prs_file(path: str) -> list:
         return json.load(fh)
 
 
-def live_prs(repo: str, limit: int) -> list:
-    out = subprocess.run(
-        ["gh", "pr", "list", "--repo", repo, "--state", "all",
-         "--limit", str(limit), "--json", "number,state,headRefName"],
-        check=True, capture_output=True, text=True).stdout
-    return json.loads(out)
+def _gh_run(argv: list) -> tuple:
+    r = subprocess.run(argv, capture_output=True, text=True)
+    return r.returncode, r.stdout if r.returncode == 0 else r.stderr
+
+
+def live_prs(repo: str, limit: int = 10000, run=_gh_run) -> list:
+    """Every pull request as `gh pr list --json number,state,headRefName` shapes
+    it, read over REST: a cloud seat's proxy refuses `gh pr list`'s GraphQL.
+    `gh_read.read_pages` owns the paging and refuses past `limit` rather than
+    truncate; a failed read raises, never an empty list (an empty list reads
+    every head as PR-less)."""
+    import gh_read
+    code, rows, why = gh_read.read_pages(run, f"repos/{repo}/pulls?state=all",
+                                         max_pages=-(-limit // gh_read.PER_PAGE))
+    if code:
+        raise RuntimeError(f"pull requests of {repo} unread: {why}")
+    return [{"number": r["number"], "headRefName": r["head"]["ref"],
+             "state": "OPEN" if r["state"] == "open"
+             else "MERGED" if r.get("merged_at") else "CLOSED"} for r in rows]
 
 
 def done_group_branches(roster_path: str) -> frozenset:
@@ -1137,8 +1150,54 @@ def _refused(fn, needle: str, exc=ValueError) -> bool:
     return False
 
 
+def _self_test_live_prs(results: list) -> None:
+    """live_prs reads REST pages: a cloud seat's proxy refuses `gh pr list`'s GraphQL."""
+    rows = [{"number": 1, "state": "open", "merged_at": None, "head": {"ref": "fix/o"}},
+            {"number": 2, "state": "closed", "merged_at": "2026-12-01T00:00:00Z",
+             "head": {"ref": "fix/m"}},
+            {"number": 3, "state": "closed", "merged_at": None, "head": {"ref": "fix/c"}}]
+    asked: list = []
+
+    def rest(argv):
+        asked.append(argv)
+        if argv[:2] == ["gh", "pr"]:
+            return 1, "GraphQL refused"
+        return 0, "".join(json.dumps(r) + "\n" for r in rows)
+
+    try:
+        got = live_prs("o/r", 3000, run=rest)
+    except Exception as e:  # noqa: BLE001  a crash is this arm's FAIL, not the run's
+        got = repr(e)
+    _check("live_prs: REST rows map to the gh pr list shape (OPEN, MERGED, CLOSED)",
+           got == [{"number": 1, "state": "OPEN", "headRefName": "fix/o"},
+                   {"number": 2, "state": "MERGED", "headRefName": "fix/m"},
+                   {"number": 3, "state": "CLOSED", "headRefName": "fix/c"}], results)
+    _check("live_prs: no `gh pr` (GraphQL) call, one REST page of state=all",
+           len(asked) == 1 and asked[0][:2] == ["gh", "api"]
+           and asked[0][2].startswith("repos/o/r/pulls?state=all&"), results)
+    try:
+        live_prs("o/r", 3000, run=lambda argv: (1, "HTTP 403"))
+        raised = False
+    except RuntimeError:
+        raised = True
+    _check("live_prs: a failed read raises, never an empty list", raised, results)
+    full = "".join(json.dumps(dict(rows[0], number=n)) + "\n" for n in range(100))
+    pages: list = []
+    try:
+        live_prs("o/r", 100, run=lambda argv: (pages.append(argv), (0, full))[1])
+        raised = False
+    except RuntimeError:
+        raised = True
+    _check("live_prs: more than `limit` pull requests raises after limit/100 pages, never truncates",
+           raised and len(pages) == 1, results)
+    _check("null control: exactly `limit` on a short last page reads them all",
+           len(live_prs("o/r", 200, run=lambda argv: (0, full if argv[2].endswith("page=1") else ""))) == 100,
+           results)
+
+
 def self_test() -> int:
     results: list = []
+    _self_test_live_prs(results)
     # tip_ages: one missing sha leaves only itself unread (carry 1cb52cd3); the
     # fake git fails a batch holding the missing sha, as `git log --no-walk` does.
     held = {"1" * 40: 1000, "2" * 40: 2000}
@@ -1354,7 +1413,8 @@ def main(argv: list) -> int:
     ap.add_argument("--topic", default="",
                     help="restrict to one topic's refs; refused whole when "
                          "its content is not on main or it has an open PR")
-    ap.add_argument("--prs-limit", type=int, default=3000)
+    ap.add_argument("--prs-limit", type=int, default=10000,
+                    help="refused, never truncated, past this many")
     ap.add_argument("--archive-scope", choices=("all", "orphans", "none"),
                     default="all")
     ap.add_argument("--keep-residue", action="store_true")

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
