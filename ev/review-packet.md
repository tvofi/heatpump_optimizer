# Review packet #4079
head: efb14342dcfd38d925d8849c98a22d54e37d5946
base: 86fe6ee5e188310a49c72500ace72f60575b925c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
arch-score / arch-score id=145649875989 success
budget-raise-gate / budget-raise-gate id=145649881560 success
cancel-superseded id=145649895100 success
codeql id=145649865927 skipped
codeql / Analyze (actions) id=145649860835 success
codeql / Analyze (javascript-typescript) id=145649860968 success
codeql / Analyze (python) id=145649861442 success
gate id=145650771630 success
governance id=145649850997 skipped
governance / env-matrix id=145649888161 success
governance / instrument-self-tests id=145649860874 success
governance / policy-docs id=145649861982 success
governance / record id=145649861125 skipped
governance / wave-script id=145649860882 success
hassfest id=145649843399 skipped
hassfest / hassfest id=145649861369 success
kernel-points id=145649861216 skipped
pr-contract id=145649854543 skipped
pr-contract / pr-contract id=145650193992 success
prelude id=145649866588 success
sweep-self id=145651073415 skipped
tests id=145649868254 skipped
tests / arch-instrument id=145649861845 success
tests / briefs id=145649860683 success
tests / browser id=145649862203 success
tests / ci-ratchet id=145649863740 skipped
tests / claims-autofix id=145649863341 skipped
tests / closure-scope id=145649861587 success
tests / closures id=145649862018 success
tests / closures-autofix id=145649863430 skipped
tests / coverage id=145649862153 success
tests / coverage-ratchet id=145649863135 success
tests / fast (3.14, 1/3) id=145649862420 success
tests / fast (3.14, 2/3) id=145649862880 success
tests / fast (3.14, 3/3) id=145649862538 success
tests / graders-head-copy id=145649863820 success
tests / lane-proofs id=145649863078 success
tests / mutation id=145649861091 success
tests / mutation-autofix id=145649862846 skipped
tests / mutation-pins id=145649862081 skipped
tests / nightly-ha id=145649862343 skipped
tests / nightly-status id=145649860718 failure
tests / replay id=145649862442 skipped
tests / typing id=145649862519 success
validate id=145649846071 skipped
validate / validate-hacs id=145649860743 success

## Refusals
none

## Advisories
none

## carry_audit at the head
NOTE body item 1dab2178: R11-CARRY-BEAT-RECORD: R11-CARRY-BEAT-RECORD resolved on origin/handoff/audit-r11-roster
NOTE body item 4e90aa0c: R11-CARRY-BEAT-RECORD: R11-CARRY-BEAT-RECORD resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  unverified git merge-tree --write-tree origin/main HEAD
             `git merge-tree` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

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
diff --git a/dev/programme/HANDOVER.md b/dev/programme/HANDOVER.md
index 1adc1d3e35..74d1394f51 100644
--- a/dev/programme/HANDOVER.md
+++ b/dev/programme/HANDOVER.md
@@ -1,6 +1,6 @@
 # Handover — the open-issues programme
 
-updated-for: a39627da59acbfdcd576e87349167603e9dec734
+updated-for: 2a16b5437bd0654ea5448c16c8af82af3ab7ed5e
 
 This file is ruled by `dev/governance/rules/writing-for-agents.md` (generated
 into `.claude/rules/`, which the harness loads on this path). It holds what a
@@ -161,9 +161,8 @@ R10-USER-DOCS-VERIFY) re-reading README.md, the seven user pages and
 round 11 (overnight decision, 2026-11-14 ~21:20Z). R10-ARCH-DOCS-DELTA carries 0
 and 1 had been marked `implemented e901e9ef29` by `#3582` before that pass; the
 record of the architecture half of the re-read is the docs pass's own body,
-`#3596`. **`updated-for:` of this file names the v10.0.0 stamp commit,
-`13cbe48de4`**;
-it must be reachable from the record pull request's head (`tests/entities.py`).
+`#3596`. **`updated-for:` of this file names the merge the record pull request
+records**; it must be reachable from the record pull request's head (`tests/entities.py`).
 
 ### Delivered, and the stamp
 
@@ -886,12 +885,13 @@ scheduled, deferred or refused disposition (`delivery-status-tracking.md` item
   in every shell that commits, because the session environment pre-sets them to
   the owner and beats `git config` and `-c`. Check `git log -1
   --format='%an <%ae>'` after each commit.
-- **Standing seats**, each on its own contract in `dev/governance/roles/`:
-  `standing-merge.md` (operates the train, never chooses what merges) and
-  `standing-dispatch.md` (dispatch, relay, verdict confirm), plus
-  `proposal-triage.md` (opus; a proposal gets a ruling before it is routed).
-  The tick and roster seats are retired into the `tick-digest` and
-  `roster-drain` beat rows (`standing-tick.md`, `standing-roster.md`): read the
+- **Standing seats**, each on its own contract in `dev/governance/roles/`, all
+  sharing the terms in `standing.md`: `standing-merge.md` (operates the train,
+  never chooses what merges) and `standing-dispatch.md` (dispatch, relay,
+  verdict confirm), plus `proposal-triage.md` (opus; a proposal gets a ruling
+  before it is routed). The tick and roster seats are retired into the
+  `tick-digest` and `roster-drain` beat rows (`standing-tick.md`,
+  `standing-roster.md`, both retired contracts): read the
   digest, queue roster ops for the job. The orchestrator sends queue lines and acts on
   reports; `tools/audit/seat/pulse.py` and the sweep's liveness step restart an
   absent one. **The orchestrator never runs `train.sh add`, a roster op or a
diff --git a/dev/programme/delivery/4079.md b/dev/programme/delivery/4079.md
new file mode 100644
index 0000000000..1a0b43e280
--- /dev/null
+++ b/dev/programme/delivery/4079.md
@@ -0,0 +1 @@
+- [#4079](https://github.com/tvofi/heatpump_optimizer/pull/4079) — **open**, Record beat reads the thread; class_wait_s 900; HANDOVER seats cite standing.md (R11-CARRY-BEAT-RECORD)
diff --git a/tools/audit/seat/beat_jobs_selftest.py b/tools/audit/seat/beat_jobs_selftest.py
index ccfbc0f9ce..c05ef20b74 100644
--- a/tools/audit/seat/beat_jobs_selftest.py
+++ b/tools/audit/seat/beat_jobs_selftest.py
@@ -314,6 +314,12 @@ def cases(bj) -> dict[str, bool]:
     row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "roster-drain"]
     res["roster-drain: ROSTER_PASS_BUDGET_S is at most half the row's timeout_s"] = (
         len(row) == 1 and 0 < 2 * bj.ROSTER_PASS_BUDGET_S <= row[0]["timeout_s"])
+    shipped = json.loads((HERE / "beatd.jobs.json").read_text())
+    longest = lambda t: max(r["timeout_s"] for r in t["jobs"] if r.get("class"))
+    res["class_wait_s is at least the longest class row's timeout_s (a class job waits out its peers, not busy)"] = (
+        shipped["class_wait_s"] >= longest(shipped))
+    res["class_wait_s null control: a table at 60 beside a class row at 900 fails the pin"] = not (
+        60 >= longest({"jobs": [{"class": "orch-checkout", "timeout_s": 900}]}))
 
     # plan-beat
     c, f = fresh()
diff --git a/tools/audit/seat/beatd.jobs.json b/tools/audit/seat/beatd.jobs.json
index 5a2f10c545..93980d056f 100644
--- a/tools/audit/seat/beatd.jobs.json
+++ b/tools/audit/seat/beatd.jobs.json
@@ -1,6 +1,6 @@
 {
   "version": 1,
-  "class_wait_s": 60,
+  "class_wait_s": 900,
   "jobs": [
     {
       "name": "tick-digest",
diff --git a/tools/audit/seat/record_beat.py b/tools/audit/seat/record_beat.py
index a2d2c447f7..eb725f9e04 100644
--- a/tools/audit/seat/record_beat.py
+++ b/tools/audit/seat/record_beat.py
@@ -22,6 +22,13 @@ comment and for `postmerge.py`'s `set-stage owed` line: the group whose
 equality and never a prefix), else the group whose `resume.pr` is the merged
 number, else `no-group`. It never guesses a near match.
 
+Before any post, and again before a refused post is raised, `record` reads the
+record issue's thread (`thread_holds`): a comment starting `Merged #<pr> ` and
+holding the 40-character sha is the record, so the merge is recorded, nothing is
+posted and a `--retry` posts nothing either (the 2026-11-11 gh-shim refusal came
+after three posts landed, and the retries left three duplicates). An unreadable
+thread is no evidence either way: the post goes as before.
+
 A failure here is the caller's to print as OWED; it never undoes the merge.
 """
 from __future__ import annotations
@@ -120,6 +127,22 @@ def body_path(state_dir: Path, pr: int) -> Path:
     return d / f"record-{pr}.md"
 
 
+def thread_holds(repo: str, pr: int, sha: str, run=sh) -> "bool | None":
+    """Whether the record issue's thread already carries this merge's record: a
+    comment starting `Merged #<pr> ` and holding the full sha. None when the
+    thread cannot be read, which settles nothing."""
+    code, o = run(["gh", "api", "--paginate", "--slurp",
+                   f"/repos/{repo}/issues/{RECORD_ISSUE}/comments?per_page=100"])
+    try:
+        pages = json.loads(o) if code == 0 else None
+        comments = [c for page in pages for c in page]
+    except (ValueError, TypeError):
+        return None
+    head = f"Merged #{pr} "
+    return any(isinstance(c, dict) and (c.get("body") or "").startswith(head)
+               and sha in (c.get("body") or "") for c in comments)
+
+
 def record(pr: int, repo: str, state_dir: Path, f: dict, group: str, dry: bool, run=sh,
            out=print) -> str:
     """Post (or, dry, print) the comment; the body text. Owed on a refused post."""
@@ -132,8 +155,14 @@ def record(pr: int, repo: str, state_dir: Path, f: dict, group: str, dry: bool,
         out("DRY-RUN comment: " + text.rstrip("\n"))
         out("DRY-RUN command: " + " ".join(cmd))
         return text
+    if thread_holds(repo, pr, f["sha"], run):
+        out(f"#{pr} {f['sha']} already on #{RECORD_ISSUE}: nothing posted")
+        return text
     code, o = run(cmd)
     if code != 0:
+        if thread_holds(repo, pr, f["sha"], run):
+            out(f"#{pr} {f['sha']} is on #{RECORD_ISSUE} though the post exited {code}: recorded")
+            return text
         raise Owed(f"the #{RECORD_ISSUE} comment was refused ({o.strip()[-160:] or 'no output'})")
     return text
 
@@ -190,8 +219,8 @@ def self_test() -> int:
           resolve_group(roster, "weird/branch", 77) == "R10-PRN")
     check("no roster readable names no group", resolve_group(None, "fix/r9-fr-1", 11) == NO_GROUP)
 
-    def fake(rc_comment=0, state="MERGED", oid=full, resolves=True):
-        log = []
+    def fake(rc_comment=0, state="MERGED", oid=full, resolves=True, thread=None, thread_after=None):
+        log, reads = [], [0]
 
         def run(argv, stdin=None, cwd=None):
             log.append(argv)
@@ -203,6 +232,10 @@ def self_test() -> int:
                                       **({"body": "the merged body"} if "body" in argv[-1].split(",") else {})})
             if "rev-parse" in j:
                 return (0, full + "\n") if resolves else (1, "")
+            if argv[:2] == ["gh", "api"] and thread is not None:
+                reads[0] += 1
+                seen = thread_after if (reads[0] > 1 and thread_after is not None) else thread
+                return 0, json.dumps([[{"body": b} for b in seen]])
             if "gh_comment.py" in j:
                 return rc_comment, "refused: read-back differs" if rc_comment else "ok"
             return 0, ""
@@ -238,6 +271,36 @@ def self_test() -> int:
             check("a refused comment is owed", False)
         except Owed as e:
             check("a refused comment (read-back mismatch) is owed", "refused" in str(e), e)
+        line = f"Merged #7 {full} (R9-FR-1). Closed issues: #3 #9. Leaves #{RECORD_ISSUE} open.\n"
+        posts = lambda lg: sum("gh_comment.py" in " ".join(a) for a in lg)
+        for name, kw, want_posts, want_say in (
+                ("a thread already holding the record: zero posts, even a clean run", dict(thread=[line]), 0, "nothing posted"),
+                ("a post that exits 1 while the thread holds the record: recorded, not owed",
+                 dict(thread=[line], rc_comment=1), 0, "nothing posted"),
+                ("a thread lacking the record before the post and holding it after a post that exits 1: one post, recorded, not owed",
+                 dict(thread=["Merged #8 x"], thread_after=[line], rc_comment=1), 1, "though the post exited 1: recorded"),
+                ("a thread holding this PR's number with another sha is not the record: posts once",
+                 dict(thread=[f"Merged #7 {'f' * 40} (R9-FR-1)."]), 1, None),
+                ("a thread holding another PR's number with this sha is not the record: posts once",
+                 dict(thread=[f"Merged #8 {full} (R9-FR-1)."]), 1, None),
+                ("a comment quoting the record line after its start is not the record: posts once",
+                 dict(thread=[f"Correction: Merged #7 {full} (R9-FR-1)."]), 1, None),
+                ("a thread holding #70 with this sha is not #7's record: posts once",
+                 dict(thread=[f"Merged #70 {full} (R9-FR-1)."]), 1, None),
+                ("null control: a thread without the record posts exactly once", dict(thread=["Merged #8 x"]), 1, None)):
+            r3, lg = fake(**kw)
+            said = []
+            try:
+                record(7, DEFAULT_REPO, Path(td), f, "R9-FR-1", False, r3, said.append)
+                check(name, posts(lg) == want_posts and (want_say is None or want_say in " ".join(said)), (lg, said))
+            except Owed as e:
+                check(name, False, e)
+        r4, lg = fake(rc_comment=1, thread=["Merged #8 x"])
+        try:
+            record(7, DEFAULT_REPO, Path(td), f, "R9-FR-1", False, r4)
+            check("null control: exit 1 with no record in the thread stays owed", False)
+        except Owed:
+            check("null control: exit 1 with no record in the thread stays owed", posts(lg) == 1)
         for kw, why in ((dict(state="OPEN"), "not merged"), (dict(resolves=False), "full sha")):
             r2, _ = fake(**kw)
             try:
@@ -245,6 +308,26 @@ def self_test() -> int:
                 check(f"owed: {why}", False)
             except Owed as e:
                 check(f"owed: {why}", why in str(e), e)
+    # gh per argv: --paginate --slurp is a list of pages; --paginate alone merges the pages
+    # into one flat list; neither flag is page 1 only. The record sits on page 2.
+    rec = {"body": f"Merged #7 {full} (R9-FR-1)."}
+    pages = [[{"body": f"Merged #8 {'e' * 40}"}] * 100, [None, "not a comment", rec]]
+
+    def gh_pages(rc=0):
+        def run(argv):
+            if "--paginate" in argv and "--slurp" in argv:
+                return rc, json.dumps(pages)
+            return rc, json.dumps(pages[0] + pages[1] if "--paginate" in argv else pages[0])
+        return run
+    for name, sha, rc, want in (
+            ("a record on page 2 beside non-dict elements is read, under --paginate --slurp", full, 0, True),
+            ("null control: the same thread under another sha is not the record", "f" * 40, 0, False),
+            ("gh exiting 1 while printing a list holding the record settles nothing", full, 1, None)):
+        try:
+            got = thread_holds(DEFAULT_REPO, 7, sha, gh_pages(rc))
+        except Exception as e:  # a non-dict element must not raise
+            got = e
+        check(name, got is want, got)
     print(f"record_beat self-test: {n[0]} checks, {len(fails)} failed")
     return 1 if fails else 0
 

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
