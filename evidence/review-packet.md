# Review packet #3954
head: 79be125908bce086803f3f151570bc8426419609
base: 1059c04a8b693920217315c9ca6d52fd6fc25990

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141268070594 success
arch-score / arch-score id=141267718793 success
arm id=141267485992 skipped
budget-raise-gate / budget-raise-gate id=141267718865 success
cancel-superseded id=141267492890 success
codeql id=141267719874 skipped
codeql / Analyze (actions) id=141267676009 success
codeql / Analyze (javascript-typescript) id=141267676020 success
codeql / Analyze (python) id=141267675974 success
gate id=141268299756 failure
governance id=141267719780 skipped
governance / env-matrix id=141267676001 success
governance / instrument-self-tests id=141267675987 success
governance / policy-docs id=141267676016 success
governance / record id=141267677485 skipped
governance / wave-script id=141267676003 success
hassfest id=141267720482 skipped
hassfest / hassfest id=141267675944 success
kernel-points id=141267719914 skipped
pr-contract id=141268301006 skipped
prelude id=141267493178 success
sweep-self id=141268712521 skipped
tests id=141267719999 skipped
tests / arch-instrument id=141268346844 success
tests / briefs id=141267676028 success
tests / browser id=141268346816 success
tests / claims-autofix id=141273803880 skipped
tests / closure-scope id=141267676160 success
tests / closures id=141268346810 success
tests / closures-autofix id=141277205011 skipped
tests / coverage id=141268346814 in_progress
tests / fast (3.14, 1/4) id=141268346796 success
tests / fast (3.14, 2/4) id=141268346820 success
tests / fast (3.14, 3/4) id=141268346790 success
tests / fast (3.14, 4/4) id=141268346806 success
tests / mutation id=141267676014 success
tests / mutation-autofix id=141268346356 skipped
tests / mutation-pins id=141268346466 skipped
tests / nightly-ha id=141268347974 skipped
tests / nightly-status id=141267676070 failure
tests / replay id=141268348267 skipped
tests / typing id=141268346807 success
validate id=141267720275 skipped
validate / validate-hacs id=141267675928 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at 79be125908bce086803f3f151570bc8426419609 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/remerge_main_selftest.py
             `tools/audit/seat/remerge_main_selftest.py` is in the tree at this head
  ok         bash tools/audit/seat/train.sh --self-test
             `tools/audit/seat/train.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         ./tests/derive_closures.sh --single tests/entities.py --record-only --out-dir D
             `tests/derive_closures.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/closure.py check --in-dir D --partial
             `tests/closure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/closure.py select
             `tests/closure.py` is in the tree at this head
  ok         tests/closure.py changes the gate itself
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 10 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/.github/workflows/pr-contract.yml b/.github/workflows/pr-contract.yml
index 4792a7ef1e..cf47c957f5 100644
--- a/.github/workflows/pr-contract.yml
+++ b/.github/workflows/pr-contract.yml
@@ -119,6 +119,7 @@ jobs:
             'tools/audit/seat/roster_lib.py' \
             'tools/audit/seat/merge_train.py' \
             'tools/audit/seat/gh_read.py' \
+            'tools/audit/seat/review_carry.py' \
             'tools/policy/fixtures/required-contexts.json' \
             'tests/run.sh' \
             'tools/policy/*.mjs' \
diff --git a/dev/programme/delivery/3954.md b/dev/programme/delivery/3954.md
new file mode 100644
index 0000000000..c22c169488
--- /dev/null
+++ b/dev/programme/delivery/3954.md
@@ -0,0 +1 @@
+- [#3954](https://github.com/tvofi/heatpump_optimizer/pull/3954) — **open**, Recarry head rule: carry a verdict only across heads the rule admits (R11-RECARRY-HEAD-RULE)
diff --git a/tests/closure.py b/tests/closure.py
index 4ea9bba4a8..5f6b3577a4 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -685,6 +685,13 @@ INERT_EXCEPT = (
     # plan_page.py: tools/audit/seat/ stays INERT, this file joins the recorded
     # closure, so an edit to the grammar selects tests/entities.py.
     "tools/audit/seat/topic_grammar.py",
+    # R11-RECARRY-HEAD-RULE: tests/entities.py's `_recarry_head_fixture` runs
+    # review_carry.py beside policy_lint.mjs's `carriedHead`. CI's closures job
+    # on #3954 was UNDER-SCOPED on it and closures-autofix ended skip-merge-failed
+    # (INERT and read). Same route as topic_grammar.py: tools/audit/seat/ stays
+    # INERT, this file joins the recorded closure, so a carry-rule edit selects
+    # tests/entities.py.
+    "tools/audit/seat/review_carry.py",
     # R9-RO-6: the device-fixture scripts moved under tools/devices/, which is
     # INERT. tests/entities.py and tests/features.py import them, so an edit
     # selects those scripts. Left inside the prefix they would be declared
diff --git a/tests/closures.json b/tests/closures.json
index fa9e1ef83f..0d2908b7de 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -2340,6 +2340,7 @@
    "tools/audit/seat/record_row.py",
    "tools/audit/seat/ref_privacy.py",
    "tools/audit/seat/resume_doc.py",
+   "tools/audit/seat/review_carry.py",
    "tools/audit/seat/roster_edit.py",
    "tools/audit/seat/roster_lib.py",
    "tools/audit/seat/roster_queue.py",
diff --git a/tests/entities.py b/tests/entities.py
index 38e04fd12b..42b1202df0 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -32867,6 +32867,120 @@ R.check(
     "forgeable, so a forged author must still be held by the subject, the "
     "parent count and the path set, each by itself",
 )
+# R11-RECARRY-HEAD-RULE (PC-1113-10, PC-1113-19): A HEAD THE REVIEW CARRIES TO IS
+# A HEAD THE BODY DESCRIBES. A recarry pushes main merged into the reviewed head
+# under a body naming the reviewed one; `checkPrBody` asks `review_carry.py`
+# (app_approve.sh --carry beneath it) of each commit `## Head` names, so the
+# contract and the verdict carry answer one predicate. The control is an
+# AGREEMENT PAIR over built chains: on every arm the contract passes exactly when
+# `review_carry.py` prints CARRY, and the arms span both answers. Built over a
+# bare origin, because app_approve.sh asks `git ls-remote` whether the head is a
+# branch tip of origin. The mutant is the tree without review_carry.py: the clean
+# recarry is then refused, so the carry arm is what admits it.
+def _recarry_head_fixture():
+    import shutil
+    import tempfile
+
+    d = Path(tempfile.mkdtemp(prefix="hpo-recarry-head-")).resolve()  # macOS: /var is a symlink, and policy_lint.mjs runs only as its resolved path
+    w, o = d / "w", d / "o.git"
+    seat, rec = ("seat", "seat@e"), ("tvofi", "70032254+tvofi@users.noreply.github.com")
+
+    def g(*a, who=seat):
+        return subprocess.run(
+            ["git", "-C", str(w), *a], capture_output=True, text=True,
+            env={**throwaway_git_env(), "GIT_AUTHOR_NAME": who[0], "GIT_AUTHOR_EMAIL": who[1],
+                 "GIT_COMMITTER_NAME": who[0], "GIT_COMMITTER_EMAIL": who[1]},
+        ).stdout.strip()
+
+    def commit(msg, edits, parent=None, who=seat):
+        if parent:
+            g("checkout", "-q", "--detach", parent)
+        for rel, text in edits.items():
+            (w / rel).write_text(text)
+        g("add", "-A")
+        g("commit", "-q", "-m", msg, who=who)
+        return g("rev-parse", "HEAD")
+
+    def recarry(onto, push=True, hand=None):
+        g("checkout", "-q", "--detach", onto)
+        g("merge", "-q", "--no-ff", "--no-edit", "origin/main", who=rec)
+        if hand:
+            (w / "other.txt").write_text(hand)
+            g("commit", "-q", "--amend", "-a", "--no-edit", who=rec)
+        h = g("rev-parse", "HEAD")
+        if push:
+            g("push", "-q", "-f", "origin", f"{h}:refs/heads/fix/x")
+        return h
+
+    def body(names):
+        return "".join(f"## {h}\n\n{names if h == 'Head' else 'none'}\n\n"
+                       for h in ("Head", "Mutation proof", "Null control", "Figures",
+                                 "Red checks", "Forward-carry", "Friction"))
+
+    def run(head, named):
+        (w / "body.md").write_text(body(f"`{named}`"))
+        p = subprocess.run(["node", str(w / "tools/policy/policy_lint.mjs"), "--pr-body", str(w / "body.md"),
+                            "--head", head], cwd=str(w), capture_output=True, text=True,
+                           env={**os.environ, **throwaway_git_env()})
+        q = subprocess.run(["python3", str(w / "tools/audit/seat/review_carry.py"), named, head],
+                           cwd=str(w), capture_output=True, text=True, env={**os.environ, **throwaway_git_env()}) \
+            if (w / "tools/audit/seat/review_carry.py").exists() else None
+        return p.returncode, p.stdout, None if q is None else q.returncode
+
+    try:
+        for sub in ("tools/policy", "tools/audit/seat", "tools/pr", "tests/golden"):
+            (w / sub).mkdir(parents=True)
+        _copy_policy_lint_tree(w / "tools/policy")
+        for f in ("tools/audit/seat/review_carry.py", "tools/audit/seat/gh_read.py", "tools/pr/app_approve.sh"):
+            shutil.copy(f, w / f)
+        (w / "tests/closures.json").write_text('{"closures": {}}\n')
+        (w / "tests/golden/claimed_drift.txt").write_text("# claims-for: 1.0\n")
+        (w / "tests/golden/card_claimed_drift.txt").write_text("# claims-for: 1.0\n")
+        (w / "other.txt").write_text("v1\n")
+        (w / ".gitignore").write_text("body.md\n")
+        throwaway_git_init(o, "-q", "--bare", "-b", "main")
+        throwaway_git_init(w, "-q", "-b", "main")
+        g("remote", "add", "origin", str(o))
+        base = commit("base", {})
+        g("push", "-q", "origin", f"{base}:refs/heads/main")
+        fixhead = commit("fix: own", {"other.txt": "fix\n"}, parent=base)
+        g("push", "-q", "origin", f"{fixhead}:refs/heads/fix/x")
+        mainline = commit("main moved", {"main.txt": "m\n"}, parent=base)
+        g("push", "-q", "origin", f"{mainline}:refs/heads/main")
+        g("fetch", "-q", "origin")
+        out = {}
+        out["clean"] = run(recarry(fixhead), fixhead)
+        out["unpushed"] = run(recarry(fixhead, push=False), fixhead)
+        out["hand"] = run(recarry(fixhead, hand="hand\n"), fixhead)
+        own = commit("fix: more", {"other.txt": "more\n"}, parent=recarry(fixhead))
+        g("push", "-q", "-f", "origin", f"{own}:refs/heads/fix/x")
+        out["own_commit"] = run(own, fixhead)
+        out["names_main"] = run(recarry(fixhead), base)
+        clean = recarry(fixhead)
+        (w / "tools/audit/seat/review_carry.py").unlink()
+        out["mutant_no_predicate"] = run(clean, fixhead)
+        return out
+    finally:
+        shutil.rmtree(d, ignore_errors=True)
+
+
+_RH = _recarry_head_fixture()
+_RH_WANT = {"clean": 0, "unpushed": 0, "hand": 1, "own_commit": 1, "names_main": 1}
+_RH_WRONG = {k: (_RH[k][0], _RH[k][2], _RH[k][1].strip()[-240:]) for k, want in _RH_WANT.items()
+             if _RH[k][0] != want or _RH[k][2] != want}
+R.check(
+    "pr-contract's `## Head` and review_carry.py agree on every built recarry chain: a clean merge of main "
+    "into the named head passes, pushed or not; a hand-resolved merge, a branch commit on it, and a body "
+    "naming only main's commit refuse (R11-RECARRY-HEAD-RULE)",
+    not _RH_WRONG and "review_carry.py carries it to" in _RH["clean"][1]
+    and all("Nor does the review carry to it" in _RH[k][1] for k in ("hand", "own_commit", "names_main")),
+    f"arms whose contract rc or review_carry rc is not the wanted one: {_RH_WRONG}",
+)
+R.check(
+    "and with review_carry.py absent the clean recarry is refused: the carry arm is what admits it (mutant)",
+    _RH["mutant_no_predicate"][0] == 1 and "Nor does the review carry to it" in _RH["mutant_no_predicate"][1],
+    f"rc={_RH['mutant_no_predicate'][0]}; {_RH['mutant_no_predicate'][1].strip()[-240:]!r}",
+)
 # The identity and messages are the autofix jobs' own. `checkPrBody` holds
 # them as constants rather than reading tests.yml, because the checkout it
 # runs in is the pull request's: a branch that edited the workflow would widen
diff --git a/tools/audit/seat/remerge_main.sh b/tools/audit/seat/remerge_main.sh
index dc0f33d8a5..bb8826373c 100755
--- a/tools/audit/seat/remerge_main.sh
+++ b/tools/audit/seat/remerge_main.sh
@@ -37,13 +37,25 @@ export GIT_AUTHOR_NAME=tvofi GIT_AUTHOR_EMAIL=70032254+tvofi@users.noreply.githu
 # MERGE CONFLICT is printed only for a merge that left unmerged paths (carry f7d2bf7c): a fetch that
 # spent its transient budget or git rejected, a refused reset, or a merge stopped for another reason
 # is REMERGE FAILED naming its step, with git's own words above it, and owes no fixer a resolution.
-step=fetch
-( cd "$W" && python3 "$SEAT/gh_read.py" --git-retry git fetch -q origin main "$SRC" ) && step=reset \
+# The tools this recarry runs are its checkout's (merge_train.py calls this script from there), so a
+# checkout behind origin/main under tools/ would recarry with tools main has since replaced
+# (PC-1113-10's first addendum: a train run from a checkout days behind main). Judged after the
+# fetch and before the reset: pr_args.sh's pr_tools_fresh, open_pr.sh's and update_pr.sh's rule and
+# its HPO_ALLOW_STALE_TOOLS override, its refusal one REMERGE FAILED line at step fresh.
+tools_fresh() {
+  fresh=$(PR_NAME=remerge pr_tools_fresh 2>&1) || return 1  # mut:remergefresh
+  :
+}
+step=fetch; fresh=""
+( cd "$W" && python3 "$SEAT/gh_read.py" --git-retry git fetch -q origin main "$SRC" ) && step=fresh \
+  && tools_fresh && step=reset \
   && git -C "$W" reset -q --hard "$TIP" && step=merge && git -C "$W" merge --no-edit -q origin/main
 rc=$?
+[ -z "$fresh" ] || [ "$step" = fresh ] || printf '%s\n' "$fresh"  # the override's NOTICE
 if [ "$rc" -ne 0 ]; then
   why="MERGE CONFLICT $PR"
   { [ "$step" = merge ] && [ -n "$(git -C "$W" diff --name-only --diff-filter=U)" ]; } || why="REMERGE FAILED $PR at $step (rc=$rc)"  # mut:remergeconflict
+  [ "$step" != fresh ] || why="REMERGE FAILED $PR at fresh: ${fresh#remerge: REFUSE: }"
   git -C "$W" merge --abort 2>/dev/null || git -C "$W" reset -q --hard "$TIP" 2>/dev/null || :  # mut:remergeabort
   echo "$why"; exit 1
 fi
diff --git a/tools/audit/seat/remerge_main_selftest.py b/tools/audit/seat/remerge_main_selftest.py
index 228299408b..b9f2045920 100644
--- a/tools/audit/seat/remerge_main_selftest.py
+++ b/tools/audit/seat/remerge_main_selftest.py
@@ -16,8 +16,13 @@ refs/pull/1/head of the origin, beside a branch of OURS with the fork's branch
 name. remerge_main.sh must refuse before it fetches, mints a token, merges or
 pushes, whatever the fork's state (a stale head, a head main conflicts with),
 and a fake `curl` and fake tools/pr/app_mint.sh record any call. --mutant=<name>
-deletes the line ending `# mut:<name>` (remergeforkrefuse) and expects the
-self-test to fail.
+deletes the line ending `# mut:<name>` (remergeforkrefuse, remergefresh) and
+expects the self-test to fail.
+
+The freshness cases (PC-1113-10): a commit lands on the origin's main after the
+clone, under tools/pr or tools/audit/seat (refused at step `fresh`, nothing merged
+or pushed), under docs/ (null control: pushes), or under tools/pr with
+HPO_ALLOW_STALE_TOOLS=1 (a NOTICE, then the push).
 """
 import os
 import shutil
@@ -36,7 +41,9 @@ def sh(*a, cwd=None, env=None):
     return subprocess.run(a, cwd=cwd, capture_output=True, text=True, env={**throwaway_git_env(), **(env or {})})
 
 
-def case(root, script, detached):
+def case(root, script, detached, main_adds=None, env=None):
+    """One remerge of fix/x. main_adds: a path committed on the origin's main after the clone, so
+    the checkout holding the tools is behind origin/main by one commit touching it."""
     o, r, w = root / "o", root / "r", root / "w"
     for d in (o, r, w):
         shutil.rmtree(d, ignore_errors=True)
@@ -74,8 +81,16 @@ def case(root, script, detached):
     # the script's sleep 5 is the real one; shorten it in the copy
     (r / "tools/audit/seat/remerge_main.sh").write_text(
         (r / "tools/audit/seat/remerge_main.sh").read_text().replace("sleep 5;", ""))
-    return sh("bash", "tools/audit/seat/remerge_main.sh", "1", str(w), "fix/x", str(body), cwd=r,
-              env={"PATH": f"{bindir}:{os.environ['PATH']}"})
+    if main_adds:
+        (o / main_adds).parent.mkdir(parents=True, exist_ok=True)
+        (o / main_adds).write_text("main moved\n")
+        sh("git", "add", main_adds, cwd=o)
+        sh("git", "commit", "-qm", "main: " + main_adds, cwd=o)
+    before = sh("git", "rev-parse", "HEAD", cwd=w).stdout
+    run = sh("bash", "tools/audit/seat/remerge_main.sh", "1", str(w), "fix/x", str(body), cwd=r,
+             env={"PATH": f"{bindir}:{os.environ['PATH']}", **(env or {})})
+    run.unmoved = sh("git", "rev-parse", "HEAD", cwd=w).stdout == before
+    return run
 
 
 FORK = "contributor/heatpump_optimizer"
@@ -173,11 +188,28 @@ def main():
         root = Path(d)
         det = case(root, script, True)
         att = case(root, script, False)
+        stale = case(root, script, False, "tools/pr/zz")
+        stale_seat = case(root, script, False, "tools/audit/seat/zz")
+        docs = case(root, script, False, "docs/zz")
+        allow = case(root, script, False, "tools/pr/zz", {"HPO_ALLOW_STALE_TOOLS": "1"})
         fork = fork_checks(root, script)
     checks = {
         "a refused push (detached worktree) exits non-zero and says REMERGE FAILED at push":
             det.returncode != 0 and "REMERGE FAILED 1 at push" in det.stdout,
         "null control: the attached worktree pushes and exits 0": att.returncode == 0 and "PUSHED" in att.stdout,
+        # PC-1113-10's first addendum: the tools' checkout behind origin/main under tools/ (pr_tools_fresh)
+        "a checkout behind origin/main by a commit under tools/pr refuses: one REMERGE FAILED line at fresh "
+        "naming STALE CHECKOUT and the count, nothing merged or pushed":
+            stale.returncode != 0 and "PUSHED" not in stale.stdout and stale.unmoved
+            and any(ln.startswith("REMERGE FAILED 1 at fresh: STALE CHECKOUT ") and "by 1 commit(s)" in ln
+                    for ln in stale.stdout.splitlines()),
+        "... and under tools/audit/seat alike":
+            stale_seat.returncode != 0 and "REMERGE FAILED 1 at fresh: STALE CHECKOUT" in stale_seat.stdout
+            and "PUSHED" not in stale_seat.stdout,
+        "null control: origin/main ahead only under docs/ is no refusal; the remerge pushes":
+            docs.returncode == 0 and "PUSHED" in docs.stdout and "STALE CHECKOUT" not in docs.stdout,
+        "HPO_ALLOW_STALE_TOOLS=1 names the stale tools in a NOTICE and goes on to the push":
+            allow.returncode == 0 and "PUSHED" in allow.stdout and "remerge: NOTICE: STALE CHECKOUT" in allow.stdout,
         **fork,
     }
     for k, v in checks.items():
diff --git a/tools/audit/seat/train.sh b/tools/audit/seat/train.sh
index a7a5e0aa92..31a3e7ec22 100755
--- a/tools/audit/seat/train.sh
+++ b/tools/audit/seat/train.sh
@@ -56,6 +56,22 @@ recommended() {
   grep '^RECOMMENDED = (' "$(dirname -- "$0")/merge_train.py" | grep -o '"--[a-z-]*"' | tr -d '"'
 }
 
+# The checkout's tools against origin/main (PC-1113-10's first addendum: a train run from a
+# checkout days behind main drove every recarry and merge with tools main had replaced). Every
+# tool the train runs is <checkout>'s: merge_train.py, remerge_main.sh, the App push. So after a
+# fetch of origin main INTO that checkout, pr_args.sh's pr_tools_fresh -- open_pr.sh's and
+# update_pr.sh's rule -- refuses a checkout that origin/main has commits over under tools/audit/seat
+# or tools/pr; HPO_ALLOW_STALE_TOOLS=1 names it and goes on. A plain git fetch, unretried: the
+# seat venv's python3 is first on PATH by now, and a refused launch is relaunched by its caller.
+checkout_fresh() { # <checkout>: rc 0 with any NOTICE printed, else the REFUSE via die
+  local f r=0
+  git -C "$1" fetch -q origin main 2>/dev/null \
+    || die "could not fetch origin main into $1, so whether its tools are behind main is unknown (fail closed): fetch it, then relaunch"
+  f=$(. "$(dirname -- "$0")/pr_args.sh" && PR_ARGS_DIR=$1 PR_NAME=train.sh pr_tools_fresh 2>&1) || r=$?
+  [ "$r" = 0 ] || die "${f#train.sh: REFUSE: }"  # mut:trainfresh
+  [ -z "$f" ] || printf '%s\n' "$f" >&2
+}
+
 selftest=0
 add_pr="" add_verdict="" add_comment="" add_prio="" add_front="" add_flags=()
 if [ "${1:-}" = add ]; then
@@ -126,6 +142,23 @@ effective="${set_flags[*]:-none}"
 
 if [ "$selftest" = 1 ]; then
   [ -n "${PR_BOUND:-}" ] || { . "$(dirname -- "$0")/pr_args.sh"; pr_bounded train bash "$0" --self-test; }  # pr_args.sh's self-test bound
+  # 0. every arm runs this script from a throwaway clone of a local origin, so each launch's
+  #    checkout_fresh fetches that origin, never this repository's: a branch behind main would
+  #    otherwise refuse its own self-test. The copy is of "$0", so a mutant is what runs. The
+  #    origin is a plain repository on main, and "main moved" is a commit made in it.
+  . "$(dirname -- "$0")/../../../tests/throwaway_git.sh" && throwaway_git_env
+  if [ -z "${TRAIN_FX:-}" ]; then
+    fx=$(mktemp -d)
+    throwaway_git_init "$fx/o" -q -b main && mkdir -p "$fx/o/tools/audit/seat" "$fx/o/tests" \
+      && cp "$0" "$fx/o/tools/audit/seat/train.sh" \
+      && cp "$(dirname -- "$0")/pr_args.sh" "$(dirname -- "$0")/merge_train.py" "$fx/o/tools/audit/seat/" \
+      && cp "$(dirname -- "$0")/../../../tests/throwaway_git.sh" "$fx/o/tests/" \
+      && git -C "$fx/o" add -A && git -C "$fx/o" commit -qm fixture && throwaway_git_clone -q "$fx/o" "$fx/c" \
+      || { rm -rf "$fx"; die "self-test: the fixture checkout could not be built"; }
+    TRAIN_FX=$fx bash "$fx/c/tools/audit/seat/train.sh" --self-test; rc=$?
+    rm -rf "$fx"; exit "$rc"
+  fi
+  fxclone() { throwaway_git_clone -q "$TRAIN_FX/o" "$1"; }  # a checkout of the fixture's origin
   # 1. missing required arguments refuse.
   for miss in "--repo x" "--state-dir x"; do
     if "$0" --queue /dev/null $miss >/dev/null 2>&1; then
@@ -328,7 +361,7 @@ if [ "$selftest" = 1 ]; then
   #    while a pid of the tree was still alive.
   for sig in TERM HUP; do
     st=$(mktemp -d)
-    mkdir -p "$st/venv-ci/bin" "$st/state" "$st/C/tools/audit/seat"
+    fxclone "$st/C"; mkdir -p "$st/venv-ci/bin" "$st/state" "$st/C/tools/audit/seat"
     ln -s "$(command -v python3)" "$st/venv-ci/bin/python3"
     printf '#!/bin/bash\necho $$ >> "%s/pids"\nbash -c '"'"'sleep 30; :'"'"' & echo $! >> "%s/pids"\nbash -c '"'"'sleep 30 & echo $! >> "$0"; wait'"'"' "%s/pids" & echo $! >> "%s/pids"\nwait\n' \
       "$st" "$st" "$st" "$st" > "$st/tree.sh"
@@ -361,7 +394,7 @@ if [ "$selftest" = 1 ]; then
   #     would cut short. The stub's child G marks a TERM it gets; the stub, TERMed,
   #     waits 0.5 s, writes "early" when G was TERMed beside it, then ends G.
   st=$(mktemp -d)
-  mkdir -p "$st/venv-ci/bin" "$st/state" "$st/C/tools/audit/seat"
+  fxclone "$st/C"; mkdir -p "$st/venv-ci/bin" "$st/state" "$st/C/tools/audit/seat"
   ln -s "$(command -v python3)" "$st/venv-ci/bin/python3"
   printf 'import os, signal, subprocess, sys, time\nopen("%s/pids", "a").write("%%d\\n" %% os.getpid())\ng = subprocess.Popen(["bash", "-c", "trap \\"echo G >> %s/marks; exit 0\\" TERM; while :; do sleep 0.1; done"])\nopen("%s/pids", "a").write("%%d\\n" %% g.pid)\ndef stop(*_):\n    time.sleep(0.5)\n    if "G" in open("%s/marks").read(): open("%s/marks", "a").write("early\\n")\n    g.terminate(); g.wait(); sys.exit(143)\nsignal.signal(signal.SIGTERM, stop)\nwhile True: time.sleep(0.1)\n' \
     "$st" "$st" "$st" "$st" "$st" > "$st/C/tools/audit/seat/merge_train.py"
@@ -398,8 +431,33 @@ if [ "$selftest" = 1 ]; then
     "-u|tools/audit/seat/merge_train.py|add|7|$sha|--repo|x/r|--state-dir|"*"|--verdict-comment|42|--front|--|--repo|x/r|--state-dir|"*"|--overlap|") : ;;
     *) die "self-test: add's argv shape wrong: $flags" ;;
   esac
+  # 12. the checkout's tools against origin/main (checkout_fresh). A commit lands on the fixture
+  #     origin's main after the checkout was cut: under docs/ the launch runs (null control); under
+  #     tools/pr the launch and `add` refuse STALE CHECKOUT before the child runs, and
+  #     HPO_ALLOW_STALE_TOOLS=1 names it and goes on. Last, because the origin stays moved.
+  st=$(mktemp -d)
+  mkdir -p "$st/venv-ci/bin" "$st/state"
+  printf '#!/bin/bash\nfor a in "$@"; do printf "%%s\\n" "$a" >> "%s/argv"; done\nexit 0\n' "$st" \
+    > "$st/venv-ci/bin/python3"
+  chmod +x "$st/venv-ci/bin/python3"
+  : > "$st/queue.json"
+  mainadds() { mkdir -p "$TRAIN_FX/o/$(dirname "$1")" && echo m > "$TRAIN_FX/o/$1" && git -C "$TRAIN_FX/o" add "$1" \
+    && git -C "$TRAIN_FX/o" commit -qm "main: $1"; }
+  launch() { rm -f "$st/argv"; out=$(HPO_STATE_DIR="$st" "$@" 2>&1); rc=$?; ran=$([ -s "$st/argv" ] && echo ran || echo unrun); }
+  mainadds docs/zz
+  launch "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state"
+  case "$rc $ran $out" in "0 ran "*STALE*) bad="docs: $rc $ran stale" ;; "0 ran "*) bad="" ;; *) bad="docs: $rc $ran $out" ;; esac
+  mainadds tools/pr/zz
+  launch "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state"
+  case "$rc $ran $out" in "2 unrun "*"train.sh: REFUSE: STALE CHECKOUT "*" by 1 commit(s) touching tools/audit/seat tools/pr"*) : ;; *) bad="$bad|stale: $rc $ran $out" ;; esac
+  launch "$0" add 7 "$sha" --repo x/r --state-dir "$st/state"
+  case "$rc $ran $out" in "2 unrun "*"REFUSE: STALE CHECKOUT"*) : ;; *) bad="$bad|add: $rc $ran $out" ;; esac
+  HPO_ALLOW_STALE_TOOLS=1 launch "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state"
+  case "$rc $ran $out" in "0 ran "*"train.sh: NOTICE: STALE CHECKOUT"*) : ;; *) bad="$bad|allow: $rc $ran $out" ;; esac
+  rm -rf "$st"
+  [ -z "$bad" ] || die "self-test: the checkout's freshness misjudged: $bad"
   echo "train.sh self-test: effective set of a bare launch: $want"
-  echo "train.sh self-test: ok (5 refusals shown, root and options reach the child, a bare launch runs the six-flag recommended set, --no-<flag> and the mandate file switch it, the child's exit is the train's, a stop reaps the tree, merge_train.py first, add takes no pidfile)"
+  echo "train.sh self-test: ok (5 refusals shown, root and options reach the child, a bare launch runs the six-flag recommended set, --no-<flag> and the mandate file switch it, the child's exit is the train's, a stop reaps the tree, merge_train.py first, add takes no pidfile, a checkout behind origin/main under tools/ refuses)"
   exit 0
 fi
 
@@ -412,6 +470,7 @@ if [ -n "$add_pr" ]; then
   PATH=$_HPO_STATE/venv-ci/bin:$PATH; export PATH
   [ -n "$checkout" ] || checkout=$(git -C "$(dirname "$0")" rev-parse --show-toplevel) || die "no repository around $0; pass --checkout"
   cd "$checkout" || die "checkout directory not found: $checkout"
+  checkout_fresh "$checkout"  # add starts a train when none is live
   mkdir -p "$state" || die "cannot create state dir $state"
   echo "mandate: $mandate_note"
   # No pidfile: `add` is no train. Its own lines go to the caller and to the train's log.
@@ -464,6 +523,7 @@ if [ -z "$checkout" ]; then
   checkout=$(git -C "$(dirname "$0")" rev-parse --show-toplevel) || die "no repository around $0; pass --checkout"
 fi
 [ -d "$checkout" ] || die "checkout directory not found: $checkout"
+checkout_fresh "$checkout"
 
 log=$state/train.log
 echo "train.sh: queue=$queue repo=$repo state=$state pid=$$ start=$(date -u +%FT%TZ)" >> "$log"
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 85f658791d..2dcfa0ef28 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -11339,12 +11339,17 @@
   "train-launcher": {
    "run_sha": "355bdc1a9838e18c3149643e9127300c16aec234aa95e15e88d57bb5da836aeb",
    "files": [
+    "tests/throwaway_git.sh",
     "tools/audit/seat/merge_train.py",
     "tools/audit/seat/pr_args.sh",
     "tools/audit/seat/train.sh"
    ],
    "probes": [
     ".",
+    "config",
+    "objects",
+    "refs",
+    "tests",
     "tools",
     "tools/.git",
     "tools/HEAD",
diff --git a/tools/policy/policy_lint.mjs b/tools/policy/policy_lint.mjs
index afb0693aba..c2b8f8baf1 100644
--- a/tools/policy/policy_lint.mjs
+++ b/tools/policy/policy_lint.mjs
@@ -6869,6 +6869,40 @@ function autofixChain(head, names) {
   }
 }
 
+// A HEAD THE BODY DOES NOT NAME IS STILL DESCRIBED WHEN THE REVIEW CARRIES TO IT
+// (R11-RECARRY-HEAD-RULE; PC-1113-10, PC-1113-19). A recarry (`remerge_main.sh`,
+// `app_push.sh --recarry`) or the merge-main bot moves the head under a body that
+// names the one measured, and pr-contract refused every such head until a seat
+// re-described it (#3556, #3561, #3569). The question is the one the ruling
+// already answers for a verdict -- "if there are no code changes, the previous
+// review can be carried" (tvofi, 2026-10-27) -- so it is asked of its one
+// predicate, `review_carry.py` (`app_approve.sh --carry` beneath it), never
+// copied: CARRY from a commit `## Head` names is a head the body describes.
+// Asked only of a named commit the head descends from and origin/main does not
+// hold (`git rev-list <head> --not origin/main`); the predicate answers its own fork question (a head no branch of origin
+// holds carries only the automatic merge of main), and anything but its exit 0
+// -- FRESH-REVIEW, cannot decide, no such program -- leaves the refusal.
+// `{ base, why }` on a carry, `{ why }` otherwise. `root` is the tree whose
+// review_carry.py answers: in CI the base's, which pr-contract restores.
+function carriedHead(head, names, root = ROOT) {
+  // The candidates are the head's own commits outside origin/main that `names`
+  // -- the direct check's own rule, a full SHA or its 7-character prefix --
+  // finds in the section: one naming rule for `## Head`, not a second grammar.
+  const named = git(['rev-list', head, '--not', 'origin/main'], { allowFail: true, quiet: true })
+    .split('\n').map((x) => x.trim()).filter((sha) => /^[0-9a-f]{40}$/.test(sha) && sha !== head && names(sha))
+  if (!named.length) return { why: 'the section names no commit this head descends from that origin/main does not hold' }
+  const whys = []
+  for (const sha of named) {
+    const r = spawnSync('python3', [path.join(root, 'tools', 'audit', 'seat', 'review_carry.py'), sha, head, '--main', 'origin/main'],
+      { cwd: ROOT, encoding: 'utf8', timeout: 300000 })
+    const lines = `${r.stdout ?? ''}`.split('\n').map((x) => x.trim()).filter(Boolean)
+    const why = (lines.find((x) => x.startsWith('why: ')) ?? '').slice(5) || (r.stderr || String(r.error ?? `rc ${r.status}`)).trim().split('\n').pop()
+    if (r.status === 0 && lines[lines.length - 1] === 'review_carry: CARRY') return { base: sha, why }
+    whys.push(`${sha.slice(0, 7)}: ${why}`)
+  }
+  return { why: `review_carry.py carries from none it names (${whys.join('; ')})` }
+}
+
 // ---------------------------------------------------------------------------
 // THE `## Red checks` OBLIGATION IS OVER EVERY HEAD, NOT ONLY THIS ONE (#1144).
 //
@@ -7270,12 +7304,15 @@ function checkPrBody(bodyPath, { base = '', head = '', title = '', red = [], pat
   const names = (sha) => headSec.includes(sha) || headSec.includes(sha.slice(0, 7))
   if (head && headSec && !names(head)) {
     const chain = autofixChain(head, names)
+    const carried = chain.base ? null : carriedHead(head, names)
     if (chain.base) {
       notes.push(`HEAD: \`## Head\` names ${chain.base.slice(0, 7)}; accepted autofix commit(s) on top of it: ${
         chain.accepted.map((c) => `${c.sha.slice(0, 7)} (${c.message})`).join(', ')}`)
+    } else if (carried.base) {
+      notes.push(`HEAD: \`## Head\` names ${carried.base.slice(0, 7)}; review_carry.py carries it to ${head.slice(0, 7)}: ${carried.why}`)
     } else {
       out.push({ severity: 'error', check: 'pr-body', where: bodyPath,
-        message: `\`## Head\` does not name ${head.slice(0, 7)}, which is the head this ran on. Evidence measured at another head describes another tree. Nor is it an autofix repair on a head the section names: ${chain.why}.` })
+        message: `\`## Head\` does not name ${head.slice(0, 7)}, which is the head this ran on. Evidence measured at another head describes another tree. Nor is it an autofix repair on a head the section names: ${chain.why}. Nor does the review carry to it: ${carried.why}.` })
     }
   }
 

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
