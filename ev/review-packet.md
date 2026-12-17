# Review packet #4327
head: e2a25025a041b3cf662b4db176c35ca76f48ab38
base: 99d5cea938fce3eb7836ee9f6c272274def7d642

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=154684060412 success
arch-score / arch-score id=154743534154 success
budget-raise-gate / budget-raise-gate id=154743519671 success
cancel-superseded id=154743518659 success
codeql id=154743447517 skipped
codeql / Analyze (actions) id=154743431229 success
codeql / Analyze (javascript-typescript) id=154743431249 success
codeql / Analyze (python) id=154743431597 success
gate id=154743446233 failure
governance id=154743534174 skipped
governance / env-matrix id=154743431660 success
governance / instrument-self-tests id=154743431051 success
governance / policy-docs id=154743431754 failure
governance / record id=154743431868 skipped
governance / wave-script id=154743430923 success
hassfest id=154743530234 skipped
hassfest / hassfest id=154743431413 success
kernel-points id=154743446974 skipped
pr-contract id=154743449189 skipped
pr-contract / pr-contract id=154743442941 success
prelude id=154743446322 success
sweep-self id=154744240405 skipped
tests id=154743448062 skipped
tests / arch-instrument id=154743439416 success
tests / briefs id=154743431179 success
tests / browser id=154743439492 success
tests / ci-ratchet id=154743440467 skipped
tests / claims-autofix id=154743441141 skipped
tests / closure-scope id=154743431571 success
tests / closures id=154743438310 success
tests / closures-autofix id=154743440770 skipped
tests / coverage id=154743439153 success
tests / coverage-ratchet id=154743440383 success
tests / fast (3.14, 1/2) id=154743439510 success
tests / fast (3.14, 2/2) id=154743439810 success
tests / graders-head-copy id=154743441272 success
tests / lane-proofs id=154743441402 success
tests / mutation id=154743432369 success
tests / mutation-autofix id=154743440310 skipped
tests / mutation-pins id=154743439873 skipped
tests / nightly-ha id=154743438621 skipped
tests / nightly-status id=154743431726 failure
tests / replay id=154743439675 skipped
tests / typing id=154743439023 success
validate id=154743447999 skipped
validate / validate-hacs id=154743431081 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4327's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
required-red: required context `gate` concluded failure at e2a25025a041b3cf662b4db176c35ca76f48ab38 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4327's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item 75c4ff91: R11-CLOSEOUT-BRANCH-CLEANUP: R11-CLOSEOUT-BRANCH-CLEANUP resolved on origin/handoff/audit-r11-roster
NOTE body item b492615a: dismissed:resolved by the merge of #4326 at this head
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tools/audit/seat/prune_refs.py --self-test
             `tools/audit/seat/prune_refs.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 173db735...
             `tests/closure.py` is in the tree at this head

FIGURES: 3 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4327.md b/dev/programme/delivery/4327.md
new file mode 100644
index 0000000000..03c3656ee0
--- /dev/null
+++ b/dev/programme/delivery/4327.md
@@ -0,0 +1 @@
+- [#4327](https://github.com/tvofi/heatpump_optimizer/pull/4327) — **open**, R11-CLOSEOUT-BRANCH-CLEANUP: lossless branch-pruning check with dry run recorded (R11-CLOSEOUT-BRANCH-CLEANUP)
diff --git a/tools/audit/seat/INSTRUMENTS.md b/tools/audit/seat/INSTRUMENTS.md
index 5990f8951d..f40b6f12ac 100644
--- a/tools/audit/seat/INSTRUMENTS.md
+++ b/tools/audit/seat/INSTRUMENTS.md
@@ -99,7 +99,7 @@ standing-seat liveness step keep the seats alive.
 - [`ci_rerun.py`](instruments/ci_rerun.py.md) — reruns only the failed required jobs of a PR head's newest runs, capped at attempt 6
 - [`ci_supersede.sh`](instruments/ci_supersede.sh.md) — the cancel-sweep of superseded PR runs, once or on a loop with a STOP file
 - [`closeout.py`](instruments/closeout.py.md) — the round's final act: archive, prune and clean up, a dry plan by default and refused while any other group is open
-- [`prune_refs.py`](instruments/prune_refs.py.md) — reconciles the remote branch refs down to main plus a few development branches at programme closure, archive-as-tags first
+- [`prune_refs.py`](instruments/prune_refs.py.md) — reconciles the remote branch refs down to main plus a few development branches at programme closure, archive-as-tags first; `--lossless --dry-run` is the round-closeout check that deletes only a ref proved merged
 - [`pulse.py`](instruments/pulse.py.md) — says whether the programme is still being driven
 - [`queue_pre_flight.py`](instruments/queue_pre_flight.py.md) — runs a merge queue's admission reads offline, before the train launches
 - [`record_row.py`](instruments/record_row.py.md) — the record-autofix generator
diff --git a/tools/audit/seat/closeout.py b/tools/audit/seat/closeout.py
index f78ede07d2..2cd6ba6c92 100644
--- a/tools/audit/seat/closeout.py
+++ b/tools/audit/seat/closeout.py
@@ -520,7 +520,8 @@ def self_test() -> int:
     check("open_issues reads REST and drops pull requests",
           rd.open_issues() == [{"number": 5, "title": "i"}])
     check("open_prs reads REST in the gh pr list shape",
-          rd.open_prs() == [{"number": 6, "state": "OPEN", "headRefName": "fix/p"}])
+          rd.open_prs() == [{"number": 6, "state": "OPEN", "headRefName": "fix/p",
+                             "baseRefName": None, "body": ""}])
     check("no reader asks GraphQL (`gh issue` / `gh pr`)",
           len(asked) == 2 and all(a[1] == "api" for a in asked))
     rd.gh_run = lambda argv: (1, "HTTP 403")
diff --git a/tools/audit/seat/instruments/prune_refs.py.md b/tools/audit/seat/instruments/prune_refs.py.md
index 4116ab73cf..4b696cceac 100644
--- a/tools/audit/seat/instruments/prune_refs.py.md
+++ b/tools/audit/seat/instruments/prune_refs.py.md
@@ -29,3 +29,15 @@
   A tag the remote holds at another sha (a lease refusal moved the ref after
   its tag went up) is not retargeted: the new tip is archived as
   `archive/<name>.<sha12>` and the delete check accepts either spelling.
+
+  `--lossless` (round 11 closeout) deletes a ref only on proof: its tip is in
+  main, or a pull request from it merged or closed and
+  `git merge-tree --write-tree main <tip>` returns main's own tree. Every
+  other ref is kept as `keep-unproven-unmerged`; it requires `--roster-file`.
+  In every mode a ref an open pull request names (head, base, a body token)
+  or a live roster group names (`branch_of`, a token of its record) is kept as
+  `keep-named-by-open-pr-or-group`. The text output ends with one line per
+  family: its refs, its deletions and each keep rule's count. The closeout
+  dry run is `prune_refs.py --lossless --dry-run --roster-file <roster>
+  --prs-file <prs.json>`, its PR file carrying `state`, `headRefName`,
+  `baseRefName` and `body`.
diff --git a/tools/audit/seat/prune_refs.py b/tools/audit/seat/prune_refs.py
index 70310305a5..e896ac34c5 100644
--- a/tools/audit/seat/prune_refs.py
+++ b/tools/audit/seat/prune_refs.py
@@ -6,7 +6,7 @@ development branches, archive-as-tags first, and never touch one a rule keeps.
         [--refs-file FILE] [--prs-file FILE]
         [--archive-scope {all,orphans}] [--keep-residue]
         [--verdicts-drained] [--roster-file FILE] [--via {push,api}]
-        [--topic T] [--apply]
+        [--topic T] [--lossless] [--apply | --dry-run]
     python3 tools/audit/seat/prune_refs.py --self-test
 
 WHY THIS EXISTS. The round-9 closure (#2086) leaves main plus at most three
@@ -90,7 +90,18 @@ refs of one topic (`handoff/T`, `handoff-body/T`, their `-rN` variants and
 its tips has a `+` line in `git cherry <main> <tip>` (content not on main) or
 when any ref of it has an open pull request.
 
-`--apply` is required to act; without it (the default) the run is a dry plan:
+THE LOSSLESS ARM (R11-CLOSEOUT-BRANCH-CLEANUP). `--lossless` deletes a ref
+only on proof that nothing unmerged is lost: its tip is reachable from main, or
+a pull request from it merged or closed and merging its tip into main yields
+main's own tree (`merge_adds_nothing`). Every other ref is kept as
+`keep-unproven-unmerged`, so the residue, an unmerged `handoff/*` ref and a
+`ci-probe/*` ref are kept unless proved. It requires `--roster-file`.
+
+THE NAMED KEEP. A ref an OPEN pull request names (its head, its base, or a
+token of its body) or a live roster group names (`branch_of`, or a token of
+its record) is kept in every mode: deleting it cuts a citation still followed.
+
+`--apply` is required to act; `--dry-run` states the default; without it (the default) the run is a dry plan:
 nothing remote is written and every action is printed. Reading the refs and
 the pull requests never writes: `--refs-file` / `--prs-file` are the offline
 path a seat uses to reproduce a plan, and the live path only reads
@@ -149,9 +160,12 @@ DELETE_CI_PROBE = "delete-ci-probe"
 DELETE_PREPR_RECEIPT = "delete-prepr-receipt"
 RESIDUE_CLOSED = "residue-closed-pr"
 RESIDUE_NONE = "residue-no-pr"
+KEEP_NAMED = "keep-named-by-open-pr-or-group"
+KEEP_UNPROVEN = "keep-unproven-unmerged"
+DELETE_CONTENT_ON_MAIN = "delete-pr-closed-content-on-main"
 
-_KEEP_RULES = {KEEP, KEEP_SESSION, KEEP_DESIGN, KEEP_YOUNG}
-_DELETE_RULES = {DELETE_MERGED, DELETE_HANDOFF_PR, DELETE_CI_PROBE}
+_KEEP_RULES = {KEEP, KEEP_SESSION, KEEP_DESIGN, KEEP_YOUNG, KEEP_NAMED, KEEP_UNPROVEN}
+_DELETE_RULES = {DELETE_MERGED, DELETE_HANDOFF_PR, DELETE_CI_PROBE, DELETE_CONTENT_ON_MAIN}
 _RESIDUE_RULES = {RESIDUE_CLOSED, RESIDUE_NONE}
 
 
@@ -233,8 +247,9 @@ def _gh_run(argv: list) -> tuple:
 
 
 def live_prs(repo: str, limit: int = 10000, run=_gh_run) -> list:
-    """Every pull request as `gh pr list --json number,state,headRefName` shapes
-    it, read over REST: a cloud seat's proxy refuses `gh pr list`'s GraphQL.
+    """Every pull request as `gh pr list --json
+    number,state,headRefName,baseRefName,body` shapes it, read over REST: a
+    cloud seat's proxy refuses `gh pr list`'s GraphQL.
     `gh_read.read_pages` owns the paging and refuses past `limit` rather than
     truncate; a failed read raises, never an empty list (an empty list reads
     every head as PR-less)."""
@@ -244,6 +259,8 @@ def live_prs(repo: str, limit: int = 10000, run=_gh_run) -> list:
     if code:
         raise RuntimeError(f"pull requests of {repo} unread: {why}")
     return [{"number": r["number"], "headRefName": r["head"]["ref"],
+             "baseRefName": (r.get("base") or {}).get("ref"),
+             "body": r.get("body") or "",
              "state": "OPEN" if r["state"] == "open"
              else "MERGED" if r.get("merged_at") else "CLOSED"} for r in rows]
 
@@ -275,6 +292,99 @@ def open_group_ids(roster_path: str) -> frozenset:
         return frozenset(roster_lib.open_groups(json.load(fh)))
 
 
+_TOKEN = re.compile(r"[A-Za-z0-9_./+-]+")
+
+
+def names_in(text: str, names) -> set:
+    """The members of `names` that `text` names as a whole token.
+
+    A token is a maximal run of ref-name characters, so `handoff/xt` never
+    names `handoff/x`; a trailing `.`/`,`/`-` and a `refs/heads/` or `origin/`
+    prefix are peeled, so prose and a fetch refspec both count.
+    """
+    found = set()
+    for tok in _TOKEN.findall(text or ""):
+        for t in {tok, tok.rstrip(".,-")}:
+            for pre in ("refs/heads/", "origin/"):
+                if t.startswith(pre):
+                    t = t[len(pre):]
+            if t in names:
+                found.add(t)
+    return found
+
+
+def named_refs(names, prs_list: list, roster: "dict | None") -> frozenset:
+    """The refs an OPEN pull request or a live (not done) roster group names.
+
+    An open pull request names its head, its base (a stacked PR's base dies
+    with it) and every ref its body cites; a live group names `branch_of` and
+    every ref its record cites (brief, resume, after). Deleting one would cut
+    a citation someone still follows, so `classify` keeps it.
+    """
+    names = set(names)
+    out = set()
+    for p in prs_list:
+        if p.get("state") != "OPEN":
+            continue
+        out |= {n for n in (p.get("headRefName"), p.get("baseRefName")) if n in names}
+        out |= names_in(p.get("body") or "", names)
+    if roster:
+        sys.path.insert(0, str(Path(__file__).resolve().parent))
+        import roster_lib
+        for g in roster_lib.open_groups(roster).values():
+            b = roster_lib.branch_of(g)
+            if b in names:
+                out.add(b)
+            out |= names_in(json.dumps(g), names)
+    return frozenset(out)
+
+
+def merge_adds_nothing(main: str, sha: str, git=subprocess.run) -> bool:
+    """True when merging `sha` into `main` yields main's own tree.
+
+    The content proof of `--lossless`: whatever the branch's history (a squash,
+    a superseded head whose content landed), nothing on it is missing from
+    main. A conflict, unrelated histories (an orphan body or brief commit) or
+    an unreadable object is no proof, so the ref is kept.
+    """
+    r = git(["git", "merge-tree", "--write-tree", main, sha],
+            capture_output=True, text=True)
+    t = git(["git", "rev-parse", main + "^{tree}"], capture_output=True, text=True)
+    out = r.stdout.split()
+    return (r.returncode == 0 and t.returncode == 0 and bool(out)
+            and out[0] == t.stdout.strip())
+
+
+def proven_rule(name: str, sha: str, slot: dict, main_reachable: set, on_main) -> str:
+    """`--lossless`: the deletion rule this ref PROVES, or KEEP_UNPROVEN.
+
+    Two proofs, nothing else: the tip is reachable from main, or a pull request
+    from the ref merged or closed and `on_main(sha)` holds (merging it adds
+    nothing). An unmerged commit with no such proof is kept, whatever the
+    ref's family or age.
+    """
+    if sha in main_reachable:
+        return DELETE_MERGED
+    if (slot.get("merged") or slot.get("closed")) and on_main is not None and on_main(sha):
+        return DELETE_CONTENT_ON_MAIN
+    return KEEP_UNPROVEN
+
+
+def family_summary(rows: list) -> list:
+    """One line per family: refs, deletions, and each keep rule's count."""
+    fams: dict = {}
+    for _n, _s, fam, rule, action in rows:
+        f = fams.setdefault(fam, {"refs": 0, "delete": 0, "keep": {}})
+        f["refs"] += 1
+        if action == "archive-delete":
+            f["delete"] += 1
+        else:
+            f["keep"][rule] = f["keep"].get(rule, 0) + 1
+    return [f"{fam:16} refs={v['refs']:4} delete={v['delete']:4} keep="
+            + (",".join(f"{r}:{c}" for r, c in sorted(v["keep"].items())) or "-")
+            for fam, v in sorted(fams.items())]
+
+
 def tip_ages(shas, now: float, git=subprocess.run) -> dict:
     """sha -> committer-date age in seconds, for the shas the local objects hold.
 
@@ -307,7 +417,7 @@ def tip_ages(shas, now: float, git=subprocess.run) -> dict:
 def classify(name: str, sha: str, prs: dict, main_reachable: set,
              done_branches: frozenset = frozenset(),
              open_groups: frozenset = frozenset(),
-             ages: "dict | None" = None) -> str:
+             ages: "dict | None" = None, named: frozenset = frozenset()) -> str:
     """The rule that settles one ref. Order is the precedence, not a detail.
 
     `main` and the `toolchain/*` tools ref first, then an open pull request (the keep that dominates), then a
@@ -334,6 +444,8 @@ def classify(name: str, sha: str, prs: dict, main_reachable: set,
     slot = prs.get(name) or {}
     if slot.get("open"):
         return KEEP
+    if name in named:
+        return KEEP_NAMED
     if name.startswith(CLAUDE_PREFIX):
         return KEEP_SESSION
     for pre in DESIGN_PREFIXES:
@@ -360,7 +472,8 @@ def plan(refs: dict, prs: dict, main_reachable: set, *, archive_scope: str,
          keep_residue: bool, verdicts_drained: bool,
          done_branches: frozenset = frozenset(),
          open_groups: frozenset = frozenset(),
-         ages: "dict | None" = None) -> dict:
+         ages: "dict | None" = None, named: frozenset = frozenset(),
+         lossless: bool = False, on_main=None) -> dict:
     """The ordered action list for a ref set, or raise on a refused plan.
 
     Returns {"rows": [(name, sha, family, rule, action)], "actions":
@@ -370,7 +483,10 @@ def plan(refs: dict, prs: dict, main_reachable: set, *, archive_scope: str,
     rows = []
     for name in sorted(refs):
         rule = classify(name, refs[name], prs, main_reachable, done_branches,
-                        open_groups, ages)
+                        open_groups, ages, named)
+        if lossless and (rule in _DELETE_RULES or rule in _RESIDUE_RULES):
+            rule = proven_rule(name, refs[name], prs.get(name) or {},
+                               main_reachable, on_main)
         if name == MAIN_REF and rule != KEEP:
             raise ValueError("a plan must never act on main")
         if rule in _RESIDUE_RULES:
@@ -744,6 +860,59 @@ def _self_test_keeps(results: list) -> None:
                topic_matches(name, topic) is want, results)
 
 
+def _self_test_lossless(results: list) -> None:
+    """--lossless proofs, the named-ref keep and the token matcher (pure)."""
+    in_main, orphan = "a" * 40, "b" * 40
+    reach = {in_main}
+    yes, no = (lambda _s: True), (lambda _s: False)
+    for slot, on_main, want, why in (
+            ({}, yes, DELETE_MERGED, "a tip in main proves alone"),
+            ({"closed": [1]}, yes, DELETE_CONTENT_ON_MAIN, "a closed PR with content on main proves"),
+            ({"merged": [1]}, yes, DELETE_CONTENT_ON_MAIN, "a merged PR with content on main proves"),
+            ({"closed": [1]}, no, KEEP_UNPROVEN, "null: a closed PR whose content is not on main keeps"),
+            ({}, yes, KEEP_UNPROVEN, "null: content on main with no PR keeps"),
+            ({"merged": [1]}, None, KEEP_UNPROVEN, "no content reader is no proof")):
+        sha = in_main if why.startswith("a tip") else orphan
+        _check(f"proven_rule: {why}", proven_rule("fix/x", sha, slot, reach, on_main) == want,
+               results)
+    refs = {"main": in_main, "handoff/x": orphan, "ci-probe/p": orphan, "fix/m": in_main}
+    pl = plan(refs, {"handoff/x": {"merged": [2]}}, reach, archive_scope="all",
+              keep_residue=False, verdicts_drained=False, lossless=True, on_main=no)
+    acts = {n: a for n, _s, _f, _r, a in pl["rows"]}
+    _check("lossless: an unmerged handoff ref of a merged PR and a ci-probe ref are kept",
+           acts["handoff/x"] == "keep" and acts["ci-probe/p"] == "keep", results)
+    _check("lossless: the tip in main still deletes, main never acts",
+           acts["fix/m"] == "archive-delete" and acts["main"] == "keep", results)
+    pd = plan(refs, {"handoff/x": {"merged": [2]}}, reach, archive_scope="all",
+              keep_residue=False, verdicts_drained=False)
+    _check("null control: the default plan deletes both of those refs",
+           all(r[4] == "archive-delete" for r in pd["rows"] if r[0] in ("handoff/x", "ci-probe/p")),
+           results)
+    names = {"handoff/x", "handoff/x-r2", "dispatch/a", "fix/b", "main"}
+    _check("names_in: backticked, refspec, origin/ and sentence-final forms",
+           names_in("see `handoff/x`, fetch refs/heads/dispatch/a; origin/fix/b.", names)
+           == {"handoff/x", "dispatch/a", "fix/b"}, results)
+    _check("null: names_in never matches a prefix or a longer name",
+           names_in("handoff/xt handoff/x-r22 fix/bb", names) == set(), results)
+    prs = [{"state": "OPEN", "headRefName": "fix/b", "baseRefName": "handoff/x-r2",
+            "body": "rides on dispatch/a"},
+           {"state": "CLOSED", "headRefName": "handoff/x", "baseRefName": "main",
+            "body": "dispatch/a"}]
+    roster = {"groups": [
+        {"group": "G-LIVE", "resume": {"stage": "not-started", "branch": "handoff/x"}},
+        {"group": "G-DONE", "resume": {"stage": "done", "branch": "main"},
+         "brief": "fix/b"}]}
+    _check("named_refs: an open PR's head, base and body cite",
+           named_refs(names, prs, None) == {"fix/b", "handoff/x-r2", "dispatch/a"}, results)
+    _check("named_refs: a live group's branch; a done group and a closed PR name nothing",
+           named_refs(names, prs[1:], roster) == {"handoff/x"}, results)
+    _check("classify: a named ref keeps, even with its tip in main",
+           classify("fix/m", in_main, {}, reach, named=frozenset({"fix/m"})) == KEEP_NAMED,
+           results)
+    _check("null: the same ref unnamed deletes",
+           classify("fix/m", in_main, {}, reach) == DELETE_MERGED, results)
+
+
 STUB_MODE = 0o700  # owner only; PATH lookup of `gh` needs the owner's execute bit
 
 
@@ -975,6 +1144,27 @@ def _self_test_git(results: list) -> None:
                and [v for v, _d in out] == ["tag"] * n + ["delete"] * n, results)
         os.environ.pop("GH_STUB_RC")
         os.environ.pop("GH_STUB_SHA")
+
+        # --lossless against real objects: the content proof is a merge into main
+        _check("merge_adds_nothing: a tip whose change main already holds proves",
+               merge_adds_nothing("main", ok_tip, runner), results)
+        _check("null control: a fixture branch with an unmerged commit does not prove",
+               not merge_adds_nothing("main", plus_tip, runner), results)
+        closed = {"handoff/t-ok": {"closed": [5]}, "handoff/t-plus": {"closed": [6]}}
+        pl = plan({"main": g("rev-parse", "main"), "handoff/t-ok": ok_tip,
+                   "handoff/t-plus": plus_tip}, closed, main_reach,
+                  archive_scope="all", keep_residue=False, verdicts_drained=False,
+                  lossless=True, on_main=lambda sha: merge_adds_nothing("main", sha, runner))
+        rules = {n: r for n, _s, _f, r, _a in pl["rows"]}
+        _check("lossless keeps the unmerged-commit branch and deletes the one on main",
+               rules["handoff/t-plus"] == KEEP_UNPROVEN
+               and rules["handoff/t-ok"] == DELETE_CONTENT_ON_MAIN
+               and [a[1] for a in pl["actions"] if a[0] == "delete"] == ["handoff/t-ok"],
+               results)
+        pd = plan({"handoff/t-plus": plus_tip}, closed, main_reach, archive_scope="all",
+                  keep_residue=False, verdicts_drained=False)
+        _check("null control: without --lossless the same unmerged branch is archive-deleted",
+               pd["rows"][0][4] == "archive-delete", results)
     finally:
         os.environ["PATH"] = saved_path
         import shutil
@@ -1152,7 +1342,8 @@ def _refused(fn, needle: str, exc=ValueError) -> bool:
 
 def _self_test_live_prs(results: list) -> None:
     """live_prs reads REST pages: a cloud seat's proxy refuses `gh pr list`'s GraphQL."""
-    rows = [{"number": 1, "state": "open", "merged_at": None, "head": {"ref": "fix/o"}},
+    rows = [{"number": 1, "state": "open", "merged_at": None, "head": {"ref": "fix/o"},
+             "base": {"ref": "handoff/b"}, "body": "rides on dispatch/a"},
             {"number": 2, "state": "closed", "merged_at": "2026-12-01T00:00:00Z",
              "head": {"ref": "fix/m"}},
             {"number": 3, "state": "closed", "merged_at": None, "head": {"ref": "fix/c"}}]
@@ -1169,9 +1360,16 @@ def _self_test_live_prs(results: list) -> None:
     except Exception as e:  # noqa: BLE001  a crash is this arm's FAIL, not the run's
         got = repr(e)
     _check("live_prs: REST rows map to the gh pr list shape (OPEN, MERGED, CLOSED)",
-           got == [{"number": 1, "state": "OPEN", "headRefName": "fix/o"},
-                   {"number": 2, "state": "MERGED", "headRefName": "fix/m"},
-                   {"number": 3, "state": "CLOSED", "headRefName": "fix/c"}], results)
+           got == [{"number": 1, "state": "OPEN", "headRefName": "fix/o",
+                    "baseRefName": "handoff/b", "body": "rides on dispatch/a"},
+                   {"number": 2, "state": "MERGED", "headRefName": "fix/m",
+                    "baseRefName": None, "body": ""},
+                   {"number": 3, "state": "CLOSED", "headRefName": "fix/c",
+                    "baseRefName": None, "body": ""}], results)
+    _check("live_prs feeds named_refs: an open PR's head, REST base and body cite",
+           isinstance(got, list) and named_refs(
+               {"fix/o", "handoff/b", "dispatch/a", "fix/m", "fix/c"}, got, None)
+           == {"fix/o", "handoff/b", "dispatch/a"}, results)
     _check("live_prs: no `gh pr` (GraphQL) call, one REST page of state=all",
            len(asked) == 1 and asked[0][:2] == ["gh", "api"]
            and asked[0][2].startswith("repos/o/r/pulls?state=all&"), results)
@@ -1385,6 +1583,7 @@ def self_test() -> int:
                 keep_residue=False, verdicts_drained=True)["tags"] == 1, results)
 
     _self_test_keeps(results)
+    _self_test_lossless(results)
     _self_test_git(results)
     _self_test_receipts(results)
 
@@ -1422,7 +1621,14 @@ def main(argv: list) -> int:
     ap.add_argument("--prepr-receipts", action="store_true",
                     help="only the refs/prepr-receipts/* family: delete the dead-tree "
                          "receipts over 24 h old (no archive tag)")
-    ap.add_argument("--apply", action="store_true")
+    mode = ap.add_mutually_exclusive_group()
+    mode.add_argument("--apply", action="store_true")
+    mode.add_argument("--dry-run", action="store_true",
+                      help="print the plan and write nothing (also the default)")
+    ap.add_argument("--lossless", action="store_true",
+                    help="delete only a ref proved lossless: tip in main, or a "
+                         "merged/closed PR whose merge into main adds nothing; "
+                         "requires --roster-file")
     ap.add_argument("--json", action="store_true")
     ap.add_argument("--self-test", action="store_true")
     args = ap.parse_args(argv)
@@ -1449,6 +1655,15 @@ def main(argv: list) -> int:
                      if args.roster_file else frozenset())
     open_groups = (open_group_ids(args.roster_file)
                    if args.roster_file else frozenset())
+    if args.lossless and not args.roster_file:
+        print("REFUSED: --lossless needs --roster-file: a live group's branch "
+              "is kept only when the roster is read", file=sys.stderr)
+        return 2
+    roster = None
+    if args.roster_file:
+        with open(args.roster_file, encoding="utf-8") as fh:
+            roster = json.load(fh)
+    named = named_refs(refs, prs_list, roster)
     ages = (None if args.refs_file
             else tip_ages(refs.values(), time.time()))
     try:
@@ -1461,7 +1676,8 @@ def main(argv: list) -> int:
                      keep_residue=args.keep_residue,
                      verdicts_drained=args.verdicts_drained,
                      done_branches=done_branches, open_groups=open_groups,
-                     ages=ages)
+                     ages=ages, named=named, lossless=args.lossless,
+                     on_main=lambda sha: merge_adds_nothing(args.main, sha))
     except ValueError as e:
         print(f"REFUSED: {e}", file=sys.stderr)
         return 2
@@ -1471,11 +1687,15 @@ def main(argv: list) -> int:
             "rows": [{"ref": n, "sha": s, "family": f, "rule": r,
                       "action": a} for n, s, f, r, a in p["rows"]],
             "tags": p["tags"], "deletes": p["deletes"],
+            "families": family_summary(p["rows"]),
             "actions": [{"verb": v, "arg": a, "sha": s}
                         for v, a, s in p["actions"]]}, indent=1))
     else:
         for n, s, f, r, a in p["rows"]:
             print(f"{a:14} {r:26} {f:12} {n}@{s[:12]}")
+        print()
+        for line in family_summary(p["rows"]):
+            print(line)
         print(f"\n{len(refs)} ref(s); {p['tags']} tag(s); "
               f"{p['deletes']} deletion(s)")
         print("the citation sweep (brief_lint) is a PREREQUISITE of these "

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
