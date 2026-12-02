# Review packet #4035
head: e492ae72a0877eb6f1b634c9f0eb2d2467373375
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
arch-score / arch-score id=143841416717 queued
arm id=143833463785 skipped
budget-raise-gate / budget-raise-gate id=143841416921 queued
cancel-superseded id=143838924690 queued
codeql / Analyze (actions) id=143841416643 queued
codeql / Analyze (javascript-typescript) id=143841416672 queued
codeql / Analyze (python) id=143841416679 queued
governance / env-matrix id=143841416767 queued
governance / instrument-self-tests id=143841416498 queued
governance / policy-docs id=143841416411 queued
governance / record id=143841419183 skipped
governance / wave-script id=143841416388 queued
hassfest / hassfest id=143841416651 queued
kernel-points id=143841419531 skipped
prelude id=143838925178 queued
tests / briefs id=143841416855 queued
tests / closure-scope id=143841416657 queued
tests / mutation id=143841416659 queued
tests / nightly-status id=143841416492 queued
validate / validate-hacs id=143841416674 queued

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 143841416498: queued has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         bash tools/audit/seat/body_push.sh --self-test
             `tools/audit/seat/body_push.sh` is in the tree at this head
  ok         python3 dev/audit/rca/open_prepr_receipts.py --self-test
             `dev/audit/rca/open_prepr_receipts.py` is in the tree at this head
  ok         bash tools/pr/prepr.sh --self-test
             `tools/pr/prepr.sh` is in the tree at this head
  ok         python3 dev/audit/rca/open_prepr_receipts.py tips --since 2026-11-15 --until 2026-12-03
             `dev/audit/rca/open_prepr_receipts.py` is in the tree at this head
  unverified git grep -c 'Prepr-absent\|receipt_fault' origin/main -- tools
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>
             `tools/pr/prepr.sh` is in the tree at this head
  ok         python3 tools/ci/selftest_scope.py record --step body-patch
             `tools/ci/selftest_scope.py` is in the tree at this head
  ok         tools/pr/app_push.sh
             `tools/pr/app_push.sh` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py --base origin/main --only under-scoped
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>
             `tools/pr/prepr.sh` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)
             `tools/audit/archscore/score.py` is in the tree at this head

FIGURES: 13 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/rca/open_prepr_receipts.py b/dev/audit/rca/open_prepr_receipts.py
index 817f0f1fd9..c06e683d18 100644
--- a/dev/audit/rca/open_prepr_receipts.py
+++ b/dev/audit/rca/open_prepr_receipts.py
@@ -13,7 +13,9 @@ merge), `non-merge` (an ancestor, a non-merge commit on that path), `not-ancesto
 delivery rows, the test app_push.sh's reuse_verdict applies; `<base>` is the
 newest commit on --main's first-parent chain the code contains, which, unlike
 merge-base, stays the main the code merged after the code lands on main. A code object absent
-from this clone is `missing`.
+from this clone is `missing`. A `never` row's last column is the tip's
+`Prepr-absent:` reason with its shas dropped (`local=no-file parent=no-trailer`),
+which body_push.sh writes since C2, else `unrecorded`; the summary counts each.
 
 `opens`: for every `record: the delivery row for #N` commit committed in the
 window, the latency is its committer time less the committer time of the newest
@@ -43,17 +45,19 @@ def git(repo, *a, ok=(0,)):
 
 
 def trailers(msg):
-    code = prepr = None
+    code = prepr = absent = None
     for line in msg.splitlines():
         if line.startswith("Code: "):
             code = line.split()[1]
         elif line.startswith("Prepr: ") and len(line.split()) == 3:
             prepr = line.split()[1]
-    return code, prepr
+        elif line.startswith("Prepr-absent: "):
+            absent = " ".join(w.split(":")[0] for w in line.split()[1:])
+    return code, prepr, absent
 
 
 def history(repo, ref):
-    """[(sha, ct, code, prepr)] newest first, along the ref's first parents."""
+    """[(sha, ct, code, prepr, absent)] newest first, along the ref's first parents."""
     _, out = git(repo, "log", "--first-parent", "--format=%H%x00%ct%x00%B%x01", ref)
     rows = []
     for rec in out.split("\x01"):
@@ -98,7 +102,7 @@ def tips(repo, since, until, main):
     rows = []
     for ref in body_refs(repo):
         h = history(repo, ref)
-        sha, ct, code, prepr = h[0]
+        sha, ct, code, prepr, absent = h[0]
         if not since <= ct < until:
             continue
         name = ref.split("handoff-body/", 1)[1]
@@ -108,7 +112,7 @@ def tips(repo, since, until, main):
             rows.append((name, sha[:9], "trailer", "")); continue
         earlier = next((r for r in h[1:] if r[3] is not None), None)
         if earlier is None:
-            rows.append((name, sha[:9], "never", "")); continue
+            rows.append((name, sha[:9], "never", absent or "unrecorded")); continue
         rec = earlier[3]
         if rec == code:
             rows.append((name, sha[:9], "same", "")); continue
@@ -134,7 +138,7 @@ def tips(repo, since, until, main):
 def opens(repo, since, until):
     index = {}
     for ref in body_refs(repo):
-        for sha, ct, code, prepr in history(repo, ref):
+        for sha, ct, code, prepr, _ in history(repo, ref):
             if code:
                 index.setdefault(code, set()).add((ct, prepr is not None))
     _, out = git(repo, "log", "--all", "--format=%H %ct %P%x00%s",
@@ -168,6 +172,8 @@ def summary_tips(rows):
           ("same", "merge-only", "non-merge", "not-ancestor", "never", "missing")))
     anc = [r for r in rows if r[2] in ("merge-only", "non-merge")]
     print(f"RESULT tree_equal={sum(r[3] == 'yes' for r in anc)} of={len(anc)}")
+    why = Counter(r[3] for r in rows if r[2] == "never")
+    print("RESULT never_by " + " ".join(f"{k.replace(' ', ',')}={n}" for k, n in sorted(why.items())))
 
 
 def summary_opens(rows):
@@ -242,11 +248,16 @@ def self_test():
         body("nonmerge", [f"b\n\nCode: {code}\n{rc}", f"b\n\nCode: {moved}"])
         body("notanc", [f"b\n\nCode: {code}\n{rc}", f"b\n\nCode: {other}"])
         body("never", [f"b\n\nCode: {other}"])
+        body("neverwhy", [f"b\n\nCode: {other}\nPrepr-absent: local=not-ancestor:{code[:12]} parent=no-parent"])
         got = {r[0]: (r[2], r[3]) for r in tips(d, T, T + 1000, "refs/remotes/origin/main")}
         for name, want in (("result", "result"), ("trailer", "trailer"), ("same", "same"),
                            ("mergeonly", "merge-only"), ("nonmerge", "non-merge"),
                            ("notanc", "not-ancestor"), ("never", "never")):
             check(f"{name} classed {want} (got {got.get(name)})", got.get(name, ("",))[0] == want)
+        check(f"never split by its Prepr-absent reason, shas dropped (got {got.get('neverwhy')})",
+              got.get("neverwhy") == ("never", "local=not-ancestor parent=no-parent"))
+        check(f"null control: a never tip without one is unrecorded (got {got.get('never')})",
+              got.get("never") == ("never", "unrecorded"))
         check("merge-only receipt passes the tree test", got["mergeonly"][1] == "yes")
         check("null control: a non-merge commit past the receipt fails it", got["nonmerge"][1] == "no")
         check("window: no tip outside [since, until) is read",
diff --git a/dev/programme/delivery/4035.md b/dev/programme/delivery/4035.md
new file mode 100644
index 0000000000..d8257a687c
--- /dev/null
+++ b/dev/programme/delivery/4035.md
@@ -0,0 +1 @@
+- [#4035](https://github.com/tvofi/heatpump_optimizer/pull/4035) — **open**, R11-RECUT-prepr-receipt: prepr receipt reuse at PR open (RCA open-prepr-slow C1, C2) (R11-RECUT-prepr-receipt)
diff --git a/tools/audit/seat/body_push.sh b/tools/audit/seat/body_push.sh
index 48740052f3..34a4d20eff 100755
--- a/tools/audit/seat/body_push.sh
+++ b/tools/audit/seat/body_push.sh
@@ -22,9 +22,11 @@ if [ "${1:-}" = "--self-test" ]; then
   mkcopy() { mkdir -p "$W/$1/audit/seat" "$W/$1/pr"; cp "$SH/ref_privacy.py" "$W/$1/audit/seat/"
     case $2 in real) cp "$SELF" "$W/$1/audit/seat/body_push.sh";;
       privacy) sed '/# mut:privacy$/s/^\( *\)if .*/\1if false; then/' "$SELF" > "$W/$1/audit/seat/body_push.sh";;
+      parent) sed '/# mut:parent$/s/.*/      :/' "$SELF" > "$W/$1/audit/seat/body_push.sh";;
+      ancestor) sed '/# mut:ancestor$/s/.*/  [ "$2" = "$4" ] || { echo "not-ancestor:${2:0:12}"; return 0; }/' "$SELF" > "$W/$1/audit/seat/body_push.sh";;
       *) sed '/# mut:keep$/s/.*/    :/' "$SELF" > "$W/$1/audit/seat/body_push.sh";; esac
     printf '#!/bin/bash\n[ "$1" = --body-check ] && [ -f "$FLAGS/lint" ] && { echo lint-stub-refuses; exit 1; }\nexit 0\n' > "$W/$1/pr/prepr.sh"; }
-  mkcopy t real; mkcopy m mutant; mkcopy p privacy
+  mkcopy t real; mkcopy m mutant; mkcopy p privacy; mkcopy pa parent; mkcopy an ancestor
   printf '#!/bin/bash\nexit 0\n' > "$W/packer"; printf '#!/bin/bash\n[ -f "$FLAGS/packet" ] && exit 1\nexit 0\n' > "$W/packer"
   printf '#!/bin/bash\n[ -f "$FLAGS/landed" ] && exit 1\nexit 0\n' > "$W/landed"; chmod +x "$W/packer" "$W/landed"
   throwaway_git_init "$W/o.git" -q --bare; throwaway_git_init "$W/repo" -q
@@ -35,7 +37,7 @@ if [ "${1:-}" = "--self-test" ]; then
   # A hook that refuses any push to handoff-wip/, installed for the failed-keep arm only.
   printf '#!/bin/sh\nwhile read o n r; do case $r in refs/heads/handoff-wip/*) exit 1;; esac; done\n' > "$W/hook"; chmod +x "$W/hook"
   run() { # copy -> rc ; FLAGS names the refusal switches, out in $W/out
-    ( cd "$W/repo" && throwaway_git_env && W="$W" FLAGS="$W/flags" HPO_HANDOFF_PACKER="$W/packer" HPO_HANDOFF_LANDED="$W/landed" \
+    ( cd "${RD:-$W/repo}" && throwaway_git_env && W="$W" FLAGS="$W/flags" HPO_HANDOFF_PACKER="$W/packer" HPO_HANDOFF_LANDED="$W/landed" \
         bash "$W/$1/audit/seat/body_push.sh" t "$W/body.md" > "$W/out" 2>&1 ); }
   keepsha() { git -C "$W/o.git" rev-parse -q --verify refs/heads/handoff-wip/t-body 2>/dev/null || echo none; }
   drop() { git -C "$W/o.git" update-ref -d refs/heads/handoff-wip/t-body 2>/dev/null; rm -rf "$W/flags"; mkdir -p "$W/flags"; }
@@ -96,22 +98,91 @@ if [ "${1:-}" = "--self-test" ]; then
   st "$(git -C "$W/o.git" rev-parse -q --verify refs/heads/handoff-body/t 2>/dev/null || echo none)" none "... and nothing is pushed to handoff-body/t"
   printf '## Head\n\n%s\n' "$CODE" > "$W/body.md"; drop; run t; rc=$?
   st "$rc$(grep -c head-stale "$W/out")" 00 "(null) a ## Head naming the code sha passes the head check"
+  # C1 and C2 of R10-RCA-OPEN-PREPR-SLOW section 6: the trailer each receipt writes, read off the
+  # published body commit. K is the receipted code, Mn main's next commit, M the clean merge of
+  # the two from a second clone (R2) holding no receipt, N a non-merge commit past M.
+  G=$(git -C "$W/repo" rev-parse --absolute-git-dir)/hpo-prepr-receipt
+  ptr() { git -C "$W/o.git" log -1 --format="%(trailers:key=$1,valueonly)" refs/heads/handoff-body/t 2>/dev/null | sed '/^[[:space:]]*$/d'; }
+  fresh() { git -C "$W/o.git" update-ref -d refs/heads/handoff-body/t 2>/dev/null; drop; }
+  at() { git -C "${RD:-$W/repo}" push -q -f origin HEAD:refs/heads/handoff/t; printf '## Head\n\n%s\n' "$(git -C "${RD:-$W/repo}" rev-parse HEAD)" > "$W/body.md"; }
+  tri() { local g=$W/repo; [ ! -d "$W/r2" ] || g=$W/r2; printf '%s %s' "$1" "$(git -C "$g" rev-parse "$2^{tree}")"; }
+  ( cd "$W/repo" && throwaway_git_env && echo k > k && git add k && git commit -qm fix ) >/dev/null 2>&1
+  K=$(git -C "$W/repo" rev-parse HEAD); RD=; at; rm -f "$G"; fresh; run t; rc=$?
+  st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0||local=no-file parent=no-parent" "C2 no-file: no receipt and a first body write Prepr-absent local=no-file parent=no-parent"
+  st "$(grep -c '^body_push: no Prepr: trailer -- Prepr-absent: local=no-file parent=no-parent, so the open runs the full prepr$' "$W/out")" 1 "... and the line names it"
+  echo "$(tri "$K" "$K")" > "$G"; fresh; run t; rc=$?
+  st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0|$(tri "$K" "$K")|" "(null) a valid receipt at the code head writes Prepr and no Prepr-absent"
+  ( cd "$W/repo" && throwaway_git_env && git checkout -q -b side "$CODE" && echo m > m && git add m && git commit -qm main \
+    && git push -q origin HEAD:refs/heads/main && git checkout -q - ) >/dev/null 2>&1
+  throwaway_git_clone "$W/o.git" "$W/r2" -q >/dev/null 2>&1
+  ( cd "$W/r2" && throwaway_git_env && git checkout -q --detach "$K" && git merge -q --no-edit origin/main ) >/dev/null 2>&1
+  M=$(git -C "$W/r2" rev-parse HEAD); RD=$W/r2; at; drop; RD=$W/r2 run t; rc=$?
+  st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0|$(tri "$K" "$K")|" "C1: a second clone with no receipt, at a clean merge of main past it, keeps the parent tip's Prepr"
+  eval "$(sed -n '/^reuse_verdict() {/,/^}/p' "$SH/../../pr/app_push.sh")"
+  reuse_verdict "$W/r2" "[]" fix/t > "$W/why"; rc=$?
+  st "$rc|$RV_C" "0|$K" "... and app_push.sh's reuse_verdict reuses it ($(cat "$W/why"))"
+  drop; RD=$W/r2 run pa; st "$(ptr Prepr)" "" "  MUTANT mut:parent (the parent arm never returns): no Prepr, so the C1 arm would fail"
+  fresh; RD=; echo "$(tri "$K" "$K")" > "$G"; git -C "$W/repo" checkout -q --detach "$K"; at; run t; RD=$W/r2; at; drop; RD=$W/r2 run an
+  st "$(ptr Prepr)" "" "  MUTANT mut:ancestor (equality for ancestry): no Prepr at the merge, so the C1 arm would fail"
+  RD=; at; drop; run t
+  ( cd "$W/r2" && throwaway_git_env && echo n > n && git add n && git commit -qm more ) >/dev/null 2>&1
+  RD=$W/r2; at; drop; RD=$W/r2 run t; rc=$?
+  st "$rc|$(ptr Prepr)" "0|$(tri "$K" "$K")" "(null) a non-merge commit past the receipt keeps the trailer"
+  reuse_verdict "$W/r2" "[]" fix/t > "$W/why"; rc=$?
+  st "$rc|$RV_C|$(grep -c 'is not the clean merge of code' "$W/why")" "1||1" "... and reuse_verdict refuses it at the tree test, so the full prepr runs ($(cat "$W/why"))"
+  G2=$(git -C "$W/r2" rev-parse --absolute-git-dir)/hpo-prepr-receipt
+  O=$(git -C "$W/r2" commit-tree "$(git -C "$W/r2" rev-parse "$CODE^{tree}")" -p "$CODE" -m other)
+  for c in "not-ancestor:${O:0:12}|$(tri "$O" "$CODE")" "tree-mismatch:${K:0:12}|$(tri "$K" "$CODE")" "malformed|not a receipt"; do
+    printf '%s\n' "${c#*|}" > "$G2"; fresh; RD=$W/r2 run t; rc=$?
+    st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0||local=${c%%|*} parent=no-parent" "C2 ${c%%[:|]*}: a local receipt that fails names local=${c%%|*}"
+  done
+  rm -f "$G2"; drop; RD=$W/r2 run t; rc=$?
+  st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0||local=no-file parent=no-trailer" "C2 no-trailer: a parent tip holding only Prepr-absent is no receipt"
+  PB=$(git -C "$W/r2" commit-tree "$(git -C "$W/r2" rev-parse "$CODE^{tree}")" -m "$(printf 'body: t\n\nCode: %s\nPrepr: %s' "$O" "$(tri "$O" "$O")")")
+  git -C "$W/r2" push -q -f origin "$PB:refs/heads/handoff-body/t" 2>/dev/null; drop; RD=$W/r2 run t; rc=$?
+  st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0||local=no-file parent=not-ancestor:${O:0:12}" "(null) a parent receipt on a non-ancestor writes no Prepr, and names it"
+  RD=
   echo "body_push self-test: $N checks, $FAILS failed"; [ "$FAILS" = 0 ]; exit $?
 fi
 TOPIC=${1:?topic}; BODY=${2:?body file}; NOTE=${3:-}
 REF=handoff-body/$TOPIC
-# The receipt (P386): prepr.sh's last passing full run in this checkout wrote
-# `<sha> <tree>` to hpo-prepr-receipt in its git dir. When that sha is the code
-# head this body describes and that tree is the head's, the body commit carries
-# it as a `Prepr: <sha> <tree>` trailer, which app_push.sh --reuse reads so the
-# run is not repeated at open or update. Anything else carries none.
-prepr_trailer() { # checkout root, code head -> `Prepr: <sha> <tree>`, or nothing
-  local f s t
+# The receipt (P386; C1 and C2 of dev/audit/rca/R10-RCA-OPEN-PREPR-SLOW.md): a candidate
+# `<sha> <tree>` from prepr.sh's last passing full run in this checkout (hpo-prepr-receipt in its
+# git dir), else from the one `Prepr:` trailer on the parent body tip, qualifies when its sha is an
+# ancestor of the code head this body describes (equal included) and its tree is that sha's tree.
+# So a re-push from a second clone, or a clean merge of main past the receipt, keeps the trailer
+# app_push.sh --reuse reads. reuse_verdict re-proves the rest from git objects and fails closed: a
+# receipt carried past a non-merge commit is written and still runs the full prepr. Anything else
+# writes `Prepr-absent: local=<why> parent=<why>`, each why one of no-file, no-parent, no-trailer,
+# malformed, not-ancestor:<sha12> or tree-mismatch:<sha12>, which open_prepr_receipts.py splits.
+receipt_fault() { # root, sha, tree, code head -> the failed condition, or nothing
+  [[ $2 =~ ^[0-9a-f]{40}$ && $3 =~ ^[0-9a-f]{40}$ ]] || { echo malformed; return 0; }
+  git -C "$1" merge-base --is-ancestor "$2" "$4" 2>/dev/null || { echo "not-ancestor:${2:0:12}"; return 0; }  # mut:ancestor
+  [ "$3" = "$(git -C "$1" rev-parse "$2^{tree}" 2>/dev/null)" ] || echo "tree-mismatch:${2:0:12}"
+}
+prepr_trailer() { # checkout root, code head, parent body tip or "" -> `Prepr: <sha> <tree>` or `Prepr-absent: ...`
+  local f s="" t="" tr lw pw
   f=$(git -C "$1" rev-parse --absolute-git-dir 2>/dev/null)/hpo-prepr-receipt
-  [ -f "$f" ] && read -r s t _ < "$f" || return 0
-  [[ $s =~ ^[0-9a-f]{40}$ && $t =~ ^[0-9a-f]{40}$ ]] || return 0
-  [ "$s" = "$2" ] && [ "$t" = "$(git -C "$1" rev-parse "$2^{tree}" 2>/dev/null)" ] || return 0
-  printf 'Prepr: %s %s' "$s" "$t"
+  if [ -f "$f" ]; then
+    read -r s t _ < "$f" || true
+    lw=$(receipt_fault "$1" "$s" "$t" "$2")
+    [ -n "$lw" ] || { printf 'Prepr: %s %s' "$s" "$t"; return 0; }
+  else
+    lw=no-file
+  fi
+  if [ -z "${3:-}" ]; then
+    pw=no-parent
+  else
+    tr=$(git -C "$1" log -1 --format='%(trailers:key=Prepr,valueonly)' "$3" 2>/dev/null | sed '/^[[:space:]]*$/d')
+    if [ "$(printf '%s\n' "$tr" | grep -c .)" != 1 ]; then
+      pw=no-trailer
+    else
+      read -r s t _ <<<"$tr"
+      pw=$(receipt_fault "$1" "$s" "$t" "$2")
+      [ -n "$pw" ] || { printf 'Prepr: %s %s' "$s" "$t"; return 0; }  # mut:parent
+    fi
+  fi
+  printf 'Prepr-absent: local=%s parent=%s' "$lw" "$pw"
 }
 [ -f "$BODY" ] || { echo "body_push: no body at $BODY" >&2; exit 2; }
 [ -z "$NOTE" ] || [ -f "$NOTE" ] || { echo "body_push: no note at $NOTE" >&2; exit 2; }
@@ -272,12 +343,12 @@ rm -f "${TMPDIR:-/tmp}/body_push.$$"
 # naming the handoff it applies (V147). A result body names none.
 MSG="body: $TOPIC"
 [ -z "$HREF" ] || MSG=$(printf 'body: %s\n\nCode: %s' "$TOPIC" "$HREF")
-PT=""; [ -z "$HREF" ] || PT=$(prepr_trailer "$ROOT" "$HREF")
-if [ -n "$PT" ]; then
-  MSG=$(printf '%s\n%s' "$MSG" "$PT"); echo "body_push: $PT (prepr's receipt at this code head)"
-elif [ -n "$HREF" ]; then
-  echo "body_push: no Prepr: trailer -- no receipt of a passing full prepr.sh run at ${HREF:0:12} in this checkout, so the open runs the full prepr"
-fi
+PT=""; [ -z "$HREF" ] || PT=$(prepr_trailer "$ROOT" "$HREF" "$tip")
+[ -z "$PT" ] || MSG=$(printf '%s\n%s' "$MSG" "$PT")
+case $PT in
+  "Prepr: "*) echo "body_push: $PT (a passing full prepr.sh run at an ancestor of this code head)";;
+  ?*) echo "body_push: no Prepr: trailer -- $PT, so the open runs the full prepr";;
+esac
 # shellcheck disable=SC2086 # $P is empty or exactly "-p <sha>"
 C=$(git commit-tree "$TREE" $P -m "$MSG")
 # The topic names the ref and the message: refuse one that names this host
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 8a8874118c..aecff24548 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -2817,7 +2817,8 @@
     "tools/audit/seat/ref_privacy.py",
     "tools/audit/seat/roster_edit.py",
     "tools/audit/seat/roster_lib.py",
-    "tools/pr/app_mint.sh"
+    "tools/pr/app_mint.sh",
+    "tools/pr/app_push.sh"
    ],
    "probes": [],
    "dirs": [
diff --git a/tools/pr/prepr.sh b/tools/pr/prepr.sh
index 49e733e5e1..951401cad9 100755
--- a/tools/pr/prepr.sh
+++ b/tools/pr/prepr.sh
@@ -4301,15 +4301,17 @@ exit $rc'*) r=0 ;; *) r=1 ;; esac
   st "$(rw 0 body.md '')" "" "receipt: a run whose start HEAD was not read writes none"
   (cd "$RQ/wt" && rm -f "$(receipt_file)" && bash "$OLDPWD/tools/pr/prepr.sh" --body-check "$RQ/none.md" >/dev/null 2>&1)
   st "$([ -f "$(git -C "$RQ/wt" rev-parse --absolute-git-dir)/hpo-prepr-receipt" ] && echo written)" "" "receipt: --body-check writes none"
-  # body_push.sh's trailer, extracted from it: only the receipt at this code head, with its tree.
-  eval "$(sed -n '/^prepr_trailer() {/,/^}/p' tools/audit/seat/body_push.sh)"
+  # body_push.sh's trailer, extracted from it: a receipt at an ancestor of the code head (the head
+  # included) with that sha's tree, else Prepr-absent naming the failed condition (its own self-test
+  # drives the parent-tip arm).
+  eval "$(sed -n '/^receipt_fault() {/,/^}/p;/^prepr_trailer() {/,/^}/p' tools/audit/seat/body_push.sh)"
   (cd "$RQ/wt" && say() { :; } && receipt_write 0 body.md "$RH")
   st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD)")" "Prepr: $RH" "body_push: the receipt at the code head becomes the Prepr: trailer"
-  st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD~1)")" "" "body_push: a receipt at another sha gives none"
+  st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD~1)")" "Prepr-absent: local=not-ancestor:${RH:0:12} parent=no-parent" "body_push: a receipt at a sha not in the code head gives none, and names it"
   printf '%s %s\n' "$(git -C "$RQ/wt" rev-parse HEAD)" "$(git -C "$RQ/wt" rev-parse 'HEAD~1^{tree}')" > "$(git -C "$RQ/wt" rev-parse --absolute-git-dir)/hpo-prepr-receipt"
-  st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD)")" "" "body_push: a receipt whose tree is not the head's gives none"
+  st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD)")" "Prepr-absent: local=tree-mismatch:${RH:0:12} parent=no-parent" "body_push: a receipt whose tree is not the head's gives none, and names it"
   printf '%s %s\n' "$(git -C "$RQ/wt" rev-parse HEAD~1)" "$(git -C "$RQ/wt" rev-parse 'HEAD^{tree}')" > "$(git -C "$RQ/wt" rev-parse --absolute-git-dir)/hpo-prepr-receipt"
-  st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD)")" "" "body_push: a receipt whose tree is the head's but whose sha is not gives none"
+  st "$(prepr_trailer "$RQ/wt" "$(git -C "$RQ/wt" rev-parse HEAD)")" "Prepr-absent: local=tree-mismatch:$(git -C "$RQ/wt" rev-parse --short=12 HEAD~1) parent=no-parent" "body_push: a receipt whose tree is the head's but whose sha (an ancestor) is not gives none"
   # (a): a PREPR_SKIP_CODE run takes no heavy slot and runs no code-keyed step, but
   # runs the merged-tree steps through the main flow's own call; and, given a body,
   # it removes an earlier receipt first, so a run that writes none leaves none.

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
