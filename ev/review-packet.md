# Review packet #4099
head: b6828434784ff78884502f9398f20e3d417135e8
base: 37086c73d85be71e3f64b801695be40ed9befa92

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: green
CodeQL id=145502244076 success
arch-score / arch-score id=145518049586 success
budget-raise-gate / budget-raise-gate id=145518069665 success
cancel-superseded id=145518080477 success
codeql id=145518059816 skipped
codeql / Analyze (actions) id=145518086357 success
codeql / Analyze (javascript-typescript) id=145518074061 success
codeql / Analyze (python) id=145518049024 success
gate id=145518049674 success
governance id=145518023977 skipped
governance / env-matrix id=145518075735 success
governance / instrument-self-tests id=145518079569 success
governance / policy-docs id=145518085201 success
governance / record id=145518082874 skipped
governance / wave-script id=145518074233 success
hassfest id=145518024259 skipped
hassfest / hassfest id=145518082593 success
kernel-points id=145518082787 skipped
pr-contract id=145518025214 skipped
pr-contract / pr-contract id=145518050840 success
prelude id=145518082628 success
sweep-self id=145518378603 skipped
tests id=145518052166 skipped
tests / arch-instrument id=145518049649 success
tests / briefs id=145518091635 success
tests / browser id=145518050097 success
tests / ci-ratchet id=145518050100 skipped
tests / claims-autofix id=145518050096 skipped
tests / closure-scope id=145518049647 success
tests / closures id=145518049753 success
tests / closures-autofix id=145518050060 skipped
tests / coverage id=145518050037 success
tests / coverage-ratchet id=145518050217 success
tests / fast (3.14, 1/2) id=145518049529 success
tests / fast (3.14, 2/2) id=145518049492 success
tests / graders-head-copy id=145518050045 success
tests / lane-proofs id=145518050010 success
tests / mutation id=145518083971 success
tests / mutation-autofix id=145518049928 skipped
tests / mutation-pins id=145518049846 skipped
tests / nightly-ha id=145518049500 skipped
tests / nightly-status id=145518048704 success
tests / replay id=145518050046 skipped
tests / typing id=145518049931 success
validate id=145518024153 skipped
validate / validate-hacs id=145518049301 success

## Refusals
none

## Advisories
hot-file: HPO_BUS_TRAIN_STATE is unset, so every merge verdict reads unboarded

## carry_audit at the head
NOTE body item 2ea37931: dismissed:no prototype exists to track (orchestrator's answer under mandate 6893738184), routed to the round-end instrument triage
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         bash tools/audit/seat/cloud_relay.sh --self-test
             `tools/audit/seat/cloud_relay.sh` is in the tree at this head
  ok         bash tools/audit/seat/update_pr.sh --self-test
             `tools/audit/seat/update_pr.sh` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir <d>
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  unverified git grep -n 'merge_main_with_drivers \|merge_or_conflict ' -- tools
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 5 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/harnesses/r11_relay_update_conflict_mutants.json b/dev/audit/harnesses/r11_relay_update_conflict_mutants.json
new file mode 100644
index 0000000000..17b9f19fcc
--- /dev/null
+++ b/dev/audit/harnesses/r11_relay_update_conflict_mutants.json
@@ -0,0 +1,50 @@
+[
+ {
+  "name": "conflictexit",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "if [ \"$urc\" = 76 ] && [ -n \"$cm\" ]; then  # mut:conflictexit",
+  "new": "if false; then  # mut:conflictexit"
+ },
+ {
+  "name": "conflictmain-hold",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "if [ -z \"$mainnow\" ] || [ \"$mainnow\" = \"$cm\" ]; then  # mut:conflictmain",
+  "new": "if true; then  # mut:conflictmain"
+ },
+ {
+  "name": "conflictmain-never",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "if [ -z \"$mainnow\" ] || [ \"$mainnow\" = \"$cm\" ]; then  # mut:conflictmain",
+  "new": "if false; then  # mut:conflictmain"
+ },
+ {
+  "name": "disposedkey",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "[ -f \"$f.disposed\" ] && grep -qxF \"$key\" \"$f.disposed\" && continue  # mut:disposedkey",
+  "new": ":  # mut:disposedkey"
+ },
+ {
+  "name": "disposerecord",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "| sort -u >> \"$hf.disposed\";; esac  # mut:disposerecord",
+  "new": "| sort -u > /dev/null;; esac  # mut:disposerecord"
+ },
+ {
+  "name": "stalefixer",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "case $3 in \"stale-verdict blocked \"*) ;; *) return 0;; esac  # mut:stalefixer",
+  "new": "return 0  # mut:stalefixer"
+ },
+ {
+  "name": "verdictkind",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "why=\"stale-verdict ${vk:-unread} verdict at handoff head",
+  "new": "why=\"stale-verdict verdict at handoff head"
+ },
+ {
+  "name": "replayfixer",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "{ level_line probe-refused \"$ref\" \"$sha\" \"$why\" >> \"$state/cloud-level-refused.$$\"; stale_fixer \"$ref\" \"$sha\" \"$why\"; }",
+  "new": "{ level_line probe-refused \"$ref\" \"$sha\" \"$why\" >> \"$state/cloud-level-refused.$$\"; }"
+ }
+]
\ No newline at end of file
diff --git a/dev/programme/delivery/4099.md b/dev/programme/delivery/4099.md
new file mode 100644
index 0000000000..5b45f2209c
--- /dev/null
+++ b/dev/programme/delivery/4099.md
@@ -0,0 +1 @@
+- [#4099](https://github.com/tvofi/heatpump_optimizer/pull/4099) — **open**, R11-RELAY-UPDATE-CONFLICT: a conflicted update goes to the fixer, a disposed refusal is not re-run (R11-RELAY-UPDATE-CONFLICT)
diff --git a/tools/audit/seat/cloud_relay.sh b/tools/audit/seat/cloud_relay.sh
index 46514af947..d026c48d99 100644
--- a/tools/audit/seat/cloud_relay.sh
+++ b/tools/audit/seat/cloud_relay.sh
@@ -347,6 +347,11 @@ dispose() { # dispose <ref> <sha>: a probe or handoff ref at that sha is handled
   case $1 in refs/heads/probe/?*|refs/heads/handoff/?*|refs/heads/handoff-body/?*|refs/heads/review/?*) ;; *) die "'$1' is not a refs/heads/probe/, handoff/, handoff-body/ or review/ ref"; return;; esac
   printf '%s' "$2" | grep -Eq '^[0-9a-f]{40}$' || { die "sha must be 40 lowercase hex"; return; }
   ledger dispose "$1" "$2" relay-dispose >/dev/null || return $?
+  # A handoff refusal disposed at its tip is recorded by key, so the handoff arm neither reruns nor re-owes it (P750 sweep,
+  # 2026-11-13T12:44Z: disposed body-only refusals came back); only keys refused before the dispose, never a later one.
+  case $1 in refs/heads/handoff/?*)
+    local hf=$state/cloud-handoff-failed
+    { cat "$hf" 2>/dev/null; cut -f1 "$hf.tries" "$hf.conflict" 2>/dev/null; } | awk -v p="${1#refs/heads/handoff/} $2 " 'index($0, p) == 1' | sort -u >> "$hf.disposed";; esac  # mut:disposerecord
   local lv; lv=$(relay_log).level   # owed no longer: off the level now, not at the next pass
   if [ -f "$lv" ]; then awk -v r="$1" -v s="$2" '!($4 == r && $5 == s)' "$lv" > "$lv.$$" && mv -f "$lv.$$" "$lv"; fi
   echo "cloud_relay: disposed $1 $2"
@@ -357,7 +362,7 @@ probe_arm() { # one pass over every probe/* ref: rev-* relays each unseen ref+sh
   led=$state/cloud-relayed; bus=${HPO_BUS_STATE:-$HOME/.zcode/bus}
   # a failed listing leaves the level as it was: unknown is not "nothing owed"
   git ls-remote origin 'refs/heads/probe/*' > "${TMPDIR:-/tmp}/cloud_relay_ls.$$" || { echo "cloud_relay: ls-remote failed; will retry" >&2; rm -f "${TMPDIR:-/tmp}/cloud_relay_ls.$$"; return 0; }
-  mkdir -p "$state"; : > "$state/cloud-level-probe.$$"; : > "$state/cloud-level-refused.$$"; : > "$state/cloud-torelay.$$"; : > "$state/cloud-level-vheld.$$"
+  mkdir -p "$state"; : > "$state/cloud-level-probe.$$"; : > "$state/cloud-level-refused.$$"; : > "$state/cloud-torelay.$$"; : > "$state/cloud-level-vheld.$$"; : > "$state/cloud-level-fixer.$$"
   # The levels are published before the serial relay loop, which is slow (a fetch and a push per ref):
   # written only at its end they were missing for a whole pass (2026-10-22, R10-RELAY-SWEEP carry 2).
   while read -r sha ref; do
@@ -369,13 +374,13 @@ probe_arm() { # one pass over every probe/* ref: rev-* relays each unseen ref+sh
     if [ -f "$led.refused" ] && grep -qxF "$ref $sha" "$led.refused"; then
       # a refusal is owed until disposed; one recorded before reasons were kept stays silent
       why=$(awk -v r="$ref" -v s="$sha" '$1 == r && $2 == s { $1 = $2 = ""; w = substr($0, 3) } END { print w }' "$led.refused-why" 2>/dev/null)
-      [ -z "$why" ] || disposed "$ref" "$sha" || level_line probe-refused "$ref" "$sha" "$why" >> "$state/cloud-level-refused.$$"
+      [ -z "$why" ] || disposed "$ref" "$sha" || { level_line probe-refused "$ref" "$sha" "$why" >> "$state/cloud-level-refused.$$"; stale_fixer "$ref" "$sha" "$why"; }
       continue
     fi
     echo "$sha $ref" >> "$state/cloud-torelay.$$"
   done < "${TMPDIR:-/tmp}/cloud_relay_ls.$$"
-  cp "$state/cloud-level-probe.$$" "$state/cloud-level-probe.$$.k"; cp "$state/cloud-level-refused.$$" "$state/cloud-level-refused.$$.k"
-  level_set probe-ref "$state/cloud-level-probe.$$.k"; level_set probe-refused "$state/cloud-level-refused.$$.k"
+  cp "$state/cloud-level-probe.$$" "$state/cloud-level-probe.$$.k"; cp "$state/cloud-level-refused.$$" "$state/cloud-level-refused.$$.k"; cp "$state/cloud-level-fixer.$$" "$state/cloud-level-fixer.$$.k"
+  level_set probe-ref "$state/cloud-level-probe.$$.k"; level_set probe-refused "$state/cloud-level-refused.$$.k"; level_set fixer-round "$state/cloud-level-fixer.$$.k"
   while read -r sha ref; do
     [ -n "$ref" ] || continue
     case $ref in refs/heads/probe/revt-*)
@@ -402,7 +407,7 @@ probe_arm() { # one pass over every probe/* ref: rev-* relays each unseen ref+sh
   done < "$state/cloud-torelay.$$"
   rm -f "${TMPDIR:-/tmp}/cloud_relay_ls.$$" "$state/cloud-relay-err.$$" "$state/cloud-torelay.$$"
   level_set probe-ref "$state/cloud-level-probe.$$"; level_set probe-refused "$state/cloud-level-refused.$$"
-  level_set handoff-verdict-held "$state/cloud-level-vheld.$$"
+  level_set handoff-verdict-held "$state/cloud-level-vheld.$$"; level_set fixer-round "$state/cloud-level-fixer.$$"
 }
 
 # A verdict returned at the handoff (Carry 0; bus.sh dispatch-handoff). Three outcomes, none a post unless the
@@ -413,8 +418,12 @@ probe_arm() { # one pass over every probe/* ref: rev-* relays each unseen ref+sh
 # it names. STALE: the PR head holds a commit of the branch's own (a conflict resolution, a code edit), so the
 # verdict is not posted, the ref is refused with the reason (owed until disposed), and the PR is re-dispatched at
 # its head by the ordinary `bus.sh dispatch <pr> <head>`. An unreadable PR head or range retries next pass.
+stale_fixer() { # <ref> <sha> <refusal why>: a blocked verdict held stale is the fixer's next round, `fixer-round` on the level
+  case $3 in "stale-verdict blocked "*) ;; *) return 0;; esac  # mut:stalefixer
+  level_line fixer-round "$1" "$2" "blocked ${3#stale-verdict blocked }" >> "${HPO_STATE_DIR:-$HOME/.local/state/hpo}/cloud-level-fixer.$$"
+}
 topic_verdict() { # <sha> <ref> <held-level-file> <refused-level-file>
-  local sha=$1 ref=$2 vheld=$3 vref=$4 k topic n8 rec head nonce pr prhead rc why out
+  local sha=$1 ref=$2 vheld=$3 vref=$4 k topic n8 rec head nonce pr prhead rc why out vk
   local state=${HPO_STATE_DIR:-$HOME/.local/state/hpo} led bus=${HPO_BUS_STATE:-$HOME/.zcode/bus}
   led=$state/cloud-relayed
   k=${ref#refs/heads/probe/revt-}; n8=${k##*-}; topic=${k%-*}
@@ -433,9 +442,13 @@ topic_verdict() { # <sha> <ref> <held-level-file> <refused-level-file>
   out=$(${HPO_RELAY_CARRY:-python3 -I "$HERE/review_carry.py"} "$head" "$prhead" --verdict-only 2>&1); rc=$?
   if [ "$rc" = 2 ]; then echo "cloud_relay: $ref $sha: cannot read $head..$prhead ($(last_line "$out")); retries next pass" >&2; return 0; fi
   if [ "$rc" != 0 ]; then  # mut:topiccarry
-    why="stale-verdict verdict at handoff head ${head:0:12} is stale against #$pr's head ${prhead:0:12} (review_carry: FRESH-REVIEW); re-dispatch: bus.sh dispatch $pr $prhead <reviewer>"  # refused class
+    # The verdict's kind (verdict.md's first line, `Fix review: merge|blocked <head>`) leads the reason, so a blocked one
+    # reaches the fixer queue (stale_fixer) rather than sitting in the refusal unread (P750 sweep, 2026-11-13T10:28Z).
+    git fetch -q origin "$ref" 2>/dev/null || :
+    vk=$(git show "$sha:verdict.md" 2>/dev/null | awk 'NR == 1 { if ($1 == "Fix" && $2 == "review:" && ($3 == "merge" || $3 == "blocked")) print $3; exit }')
+    why="stale-verdict ${vk:-unread} verdict at handoff head ${head:0:12} is stale against #$pr's head ${prhead:0:12} (review_carry: FRESH-REVIEW); re-dispatch: bus.sh dispatch $pr $prhead <reviewer>"  # refused class
     echo "$ref $sha" >> "$led.refused"; echo "$ref $sha $why" >> "$led.refused-why"
-    level_line probe-refused "$ref" "$sha" "$why" >> "$vref"; echo "cloud_relay: HELD-STALE $ref $sha $why"
+    level_line probe-refused "$ref" "$sha" "$why" >> "$vref"; echo "cloud_relay: HELD-STALE $ref $sha $why"; stale_fixer "$ref" "$sha" "$why"
     return 0
   fi
   echo "$(date -u +%FT%TZ) cloud_relay: relaying $ref $sha at #$pr (handoff head carries to ${prhead:0:12})"
@@ -643,7 +656,7 @@ job_live() { # <job dir>: rc 0 while the job has no status and its wrapper lives
 job_locks() { # the branch-lock names of the live relay jobs, as each job recorded it (never rebuilt from a branch)
   local jd; for jd in "${HPO_STATE_DIR:-$HOME/.local/state/hpo}"/relay-jobs/*/; do job_live "${jd%/}" && sed -n 8p "${jd%/}/fields"; done; return 0; }
 job_tail() { # <job dir> <rc>: one ended update's tail -- BUSY skip, content/retry record, the applied body, approve-held-runs, the reviewer dispatch
-  local jd=$1 urc=$2 pr br head topic hs bs bonly key tries n cls why nh nonce
+  local jd=$1 urc=$2 pr br head topic hs bs bonly key tries n cls why nh nonce cm
   { read -r pr; read -r br; read -r head; read -r topic; read -r hs; read -r bs; read -r bonly; } < "$jd/fields"
   [ "$bonly" != - ] || bonly=; key="$topic $hs $bs"
   tries=$(awk -F'\t' -v k="$key" '$1 == k { n = $2; t = $3 } END { print (n == "" ? "0 0" : n " " t) }' "$f.tries" 2>/dev/null)
@@ -651,6 +664,16 @@ job_tail() { # <job dir> <rc>: one ended update's tail -- BUSY skip, content/ret
   # 75 is update_pr.sh's BUSY: another run (the orchestrator's) holds this branch's worktree. Not
   # a failure, so it is not recorded and the next pass retries once that run has ended.
   if [ "$urc" = 75 ]; then skip_owed "$pr" "$topic" "$hs" "BUSY: update_pr: $(last_line "$(cat "$jd/update.out")")"; return 0; fi  # mut:skipbusy
+  # 76 is update_pr.sh's CONFLICT (pr_args.sh's PR_CONFLICT_RC): a merge of the code head or main stopped on
+  # conflicting paths. A fixer's reconcile, not a relay retry: kept with main's sha in $f.conflict, never counted
+  # as a try, and not relaunched until the handoff tip, its body or main moves (R11-RELAY-UPDATE-CONFLICT).
+  cm=$(sed -n 's/^.*: CONFLICT main=\([0-9a-f]\{40\}\) merging .*$/\1/p' "$jd/update.out" | tail -n 1)
+  if [ "$urc" = 76 ] && [ -n "$cm" ]; then  # mut:conflictexit
+    why=$(sed -n 's/^.*: CONFLICT main=[0-9a-f]\{40\} merging //p' "$jd/update.out" | tail -n 1)
+    why="CONFLICT main=${cm:0:12}: fixer reconcile, merging $why"
+    printf '%s\t%s\n' "$key" "$cm" >> "$f.conflict"; printf '%s\t%s\n' "$key" "$why" >> "$f.why"
+    level_line handoff-update "refs/heads/handoff/$topic" "$hs" "$why" >> "$state/cloud-level-update.$$"; return 0
+  fi
   if [ "$urc" != 0 ]; then
     why=$(grep REFUSE "$jd/update.out" | tail -n 1); [ -n "$why" ] || why=$(last_line "$(cat "$jd/update.out")")
     # A refusal of a body-content step (unpinned sites, carry, figures, the body contract) clears only when the body
@@ -696,7 +719,7 @@ job_on() { # <branch>: the unreaped job dir updating <branch>, if any (after job
   local jd; for jd in "$state"/relay-jobs/*/; do jd=${jd%/}; [ -f "$jd/fields" ] && [ "$(sed -n 2p "$jd/fields")" = "$1" ] && { echo "$jd"; return 0; }; done; return 1; }
 handoff_arm() { # one pass over open PRs: reaps the ended updates, then launches one for each PR whose handoff is ahead of its head
   local state=${HPO_STATE_DIR:-$HOME/.local/state/hpo} repo=${HPO_RELAY_REPO:-tvofi/heatpump_optimizer} f pr br head topic hs bs bd body iss urc held_prs released upd why code
-  local bf bonly key seed="" tries ht reaped="" jd slots=${HPO_RELAY_UPDATE_SLOTS:-1} k sl live
+  local bf bonly key seed="" tries ht reaped="" jd slots=${HPO_RELAY_UPDATE_SLOTS:-1} k sl live cm mainnow=""
   case $slots in ''|*[!0-9]*|0) echo "cloud_relay: HPO_RELAY_UPDATE_SLOTS must be a positive count; the handoff arm does not run" >&2; return 2;; esac
   f=$state/cloud-handoff-failed; mkdir -p "$state"
   # BODY-ONLY (R10-FLOW-BODY-ONLY part (c)): `<topic> <body sha>` per body this relay has applied, by an
@@ -757,6 +780,20 @@ handoff_arm() { # one pass over open PRs: reaps the ended updates, then launches
     # A failed run is keyed on the body sha too (P22, carry 8): a new body re-triggers it, and the reason stays.
     key="$topic $hs $bs"
     grep -qxF "$key" <<< "$reaped" && continue  # reaped this pass: its tail owed what it owes, and the listing predates its push
+    # A refusal the orchestrator disposed (dispose on handoff/<topic> at this tip records its refused keys): handled, so
+    # neither rerun nor owed again; a new body or tip is a new key (P750 sweep, 2026-11-13T12:44Z).
+    [ -f "$f.disposed" ] && grep -qxF "$key" "$f.disposed" && continue  # mut:disposedkey
+    # A conflict (76) waits for its handoff tip, body (both in the key) or main to move, owed meanwhile as the fixer's.
+    cm=$(awk -F'\t' -v k="$key" '$1 == k { m = $2 } END { print m }' "$f.conflict" 2>/dev/null)
+    if [ -n "$cm" ]; then
+      [ -n "$mainnow" ] || mainnow=$(git ls-remote origin refs/heads/main 2>/dev/null | awk 'NR == 1 { print $1 }')
+      if [ -z "$mainnow" ] || [ "$mainnow" = "$cm" ]; then  # mut:conflictmain -- unread main is not a moved main
+        why=$(awk -F'\t' -v k="$key" '$1 == k { w = $2 } END { print w }' "$f.why" 2>/dev/null)
+        level_line handoff-update "refs/heads/handoff/$topic" "$hs" "$why" >> "$state/cloud-level-update.$$"; continue
+      fi
+      awk -F'\t' -v k="$key" '$1 != k' "$f.conflict" > "$f.conflict.$$"; mv -f "$f.conflict.$$" "$f.conflict"
+      echo "cloud_relay: main moved past ${cm:0:12} (now ${mainnow:0:12}): #$pr's conflicted update runs again" >&2
+    fi
     if [ -f "$f" ] && grep -qxF "$key" "$f"; then
       why=$(awk -F'\t' -v k="$key" '$1 == k { w = $2 } END { print w }' "$f.why" 2>/dev/null)
       level_line handoff-update "refs/heads/handoff/$topic" "$hs" "$why" >> "$state/cloud-level-update.$$"; continue
@@ -1427,9 +1464,9 @@ EOF
   LOG=$t/topicv.log; LV=$LOG.level; : > "$LOG"; rm -f "$LV" "$t/state/cloud-relayed" "$t/state/cloud-relayed.refused" "$t/state/cloud-relayed.refused-why" "$t/state/cloud-relayed.tries"
   th=1111111111111111111111111111111111111111; tn=fedcba9876543210fedcba9876543210; PH=2222222222222222222222222222222222222222
   rm -f "$t/bus/dispatched" "$t/bus/rekeyed"; printf 'topic:tp-1 %s cthread %s 2026-11-08T00:00:00Z sonnet\n' "$th" "$tn" > "$t/bus/dispatched"
-  mkt() { # mkt <topic> <head>: the reviewer's probe/revt-<topic>-<n8> ref
+  mkt() { # mkt <topic> <head> [merge|blocked]: the reviewer's probe/revt-<topic>-<n8> ref
     rm -rf "$t/pr"; throwaway_git_init "$t/pr" -q; mkdir "$t/pr/ev"; echo "$((c=c+1)) $2" > "$t/pr/ev/e"
-    printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$2" "$tn" > "$t/pr/verdict.md"
+    printf 'Fix review: %s %s\n\nbus-nonce: %s\n' "${3:-merge}" "$2" "$tn" > "$t/pr/verdict.md"
     git -C "$t/pr" add -A; git -C "$t/pr" commit -qm "verdict $1 $2"
     git -C "$t/o.git" fetch -qf "$t/pr" "HEAD:refs/heads/probe/revt-$1-${tn:0:8}"; }
   mkt tp-1 $th; : > "$t/pushed"
@@ -1448,6 +1485,19 @@ EOF
   chk "the stale verdict is posted nowhere: nothing pushed" 0 test ! -s "$t/pushed"
   chk "and is refused with its reason in the level until disposed" 0 grep -q "^OWED .* probe-refused refs/heads/probe/revt-tp-1-${tn:0:8} [0-9a-f]* stale-verdict .*FRESH-REVIEW" "$LV"
   chk "the held level line is gone once the PR opened (a level is rewritten)" 1 grep -q "handoff-verdict-held" "$LV"
+  # P750 sweep (2026-11-13T10:28Z, #3520): a blocked handoff-time verdict held stale reaches the fixer queue, `fixer-round`
+  # on the level with the PR and both heads, every pass until disposed; a merge verdict held stale does not (null control).
+  chk "the stale reason names the verdict's kind (merge)" 0 grep -q "^OWED .* probe-refused refs/heads/probe/revt-tp-1-${tn:0:8} [0-9a-f]* stale-verdict merge verdict at handoff head" "$LV"
+  chk "  null control: a stale merge verdict is not the fixer's (no fixer-round line)" 1 grep -q " fixer-round " "$LV"
+  RB=refs/heads/probe/revt-tp-1-${tn:0:8}; rm -f "$t/state/cloud-relayed.refused" "$t/state/cloud-relayed.refused-why"; mkt tp-1 $th blocked; PB=$(git -C "$t/o.git" rev-parse "$RB"); out=$(probe_arm 2>&1)
+  chk "a stale blocked verdict is refused naming blocked" 0 grep -q "^OWED .* probe-refused $RB $PB stale-verdict blocked verdict at handoff head ${th:0:12} is stale against #71's head ${PH:0:12}" "$LV"
+  chk "  and reaches the fixer queue: fixer-round at the ref, naming #71 and both heads (mut:stalefixer)" 0 \
+    test "$(grep -c "^OWED [^ ]* fixer-round $RB $PB blocked verdict at handoff head ${th:0:12} is stale against #71's head ${PH:0:12} .*re-dispatch: bus.sh dispatch 71 $PH" "$LV")" = 1
+  probe_arm >/dev/null 2>&1
+  chk "  and stays there on the next pass, from the recorded refusal, once" 0 test "$(grep -c "^OWED [^ ]* fixer-round $RB $PB " "$LV")" = 1
+  dispose "$RB" "$PB" >/dev/null; probe_arm >/dev/null 2>&1
+  chk "  until disposed at its sha: neither line owed" 1 grep -q "$RB $PB" "$LV"
+  mkt tp-1 $th
   rm -f "$t/state/cloud-relayed.refused" "$t/state/cloud-relayed.refused-why" "$LV"; export HPO_RELAY_CARRY=$cstubun; out=$(probe_arm 2>&1)
   chk "an undecidable range retries next pass: not relayed, not refused" 0 test ! -s "$t/pushed" -a ! -e "$t/state/cloud-relayed.refused"
   export HPO_RELAY_CARRY=$cstubok; out=$(probe_arm 2>&1)
@@ -1781,7 +1831,7 @@ EOF
   bodyc() { git -C "$t/b" -c user.name=t -c user.email=t@t commit -q --allow-empty -m body ${1:+-m "Code: $1"}; mkref2; }
   # Carry 12: a refusal that clears with no ref moving is rerun after a backoff, three runs at most; a body-content refusal waits for the body.
   rt=$t/rt.sh; printf '#!/bin/sh\nn=$(cat "%s/rtn" 2>/dev/null || echo 0); echo $((n + 1)) > "%s/rtn"\ncase "$RT_MODE" in\n prepr) echo "  REFUSE   ci predict            r"; echo "  skip     unpinned sites        the diff adds no unpinned mutation site"; exit 1;;\n ok1) [ "$n" = 0 ] && { echo "update_pr: REFUSE: ancestry reds: r"; exit 1; }; exit 0;;\n *) echo "update_pr: REFUSE: $RT_MODE: r"; exit 1;;\nesac\n' "$t" "$t" > "$rt"; chmod +x "$rt"; HPO_RELAY_UPDATE=$rt
-  rtreset() { rm -f "$t/rtn" "$t/state/cloud-handoff-failed" "$t/state/cloud-handoff-failed.why" "$t/state/cloud-handoff-failed.tries"; : > "$LOG"; rm -f "$LOG.level"; }
+  rtreset() { rm -f "$t/rtn" "$t/state/cloud-handoff-failed" "$t/state/cloud-handoff-failed.why" "$t/state/cloud-handoff-failed.tries" "$t/state/cloud-handoff-failed.conflict" "$t/state/cloud-handoff-failed.disposed"; : > "$LOG"; rm -f "$LOG.level"; }
   rtcalls() { cat "$t/rtn" 2>/dev/null || echo 0; }
   export HPO_RELAY_RETRY_BACKOFF=0
   rtreset; RT_MODE=ok1; export RT_MODE; handoff_arm >/dev/null 2>&1; handoff_arm >/dev/null 2>&1
@@ -1801,6 +1851,33 @@ EOF
   chk "the backoff holds a retryable refusal back: one run in two passes" 0 test "$(rtcalls)" = 1
   chk "  and owes it meanwhile with its reason" 0 grep -q "handoff-update refs/heads/handoff/topic-a $HS2 update_pr: REFUSE: ancestry reds: r\$" "$LOG.level"
   export HPO_RELAY_RETRY_BACKOFF=0; rtreset; RT_MODE="ancestry reds"; handoff_arm >/dev/null 2>&1; handoff_arm >/dev/null 2>&1; handoff_arm >/dev/null 2>&1; handoff_arm >/dev/null 2>&1
+  # R11-RELAY-UPDATE-CONFLICT (design 3c, row iii): update_pr.sh's CONFLICT exit (76) is the fixer's reconcile, not a retry:
+  # with no backoff, two passes run it once, owed `CONFLICT main=<sha12>: fixer reconcile`; once main moves it runs again.
+  M0=$(git -C "$t/o.git" rev-parse refs/heads/main)
+  printf '#!/bin/sh
+n=$(cat "%s/rtn" 2>/dev/null || echo 0); echo $((n + 1)) > "%s/rtn"
+echo "update_pr: CONFLICT main=$(git --git-dir="%s/o.git" rev-parse refs/heads/main) merging origin/main: tests/features.py"
+exit 76
+' "$t" "$t" "$t" > "$t/cf.sh"; chmod +x "$t/cf.sh"
+  rtreset; HPO_RELAY_UPDATE=$t/cf.sh; handoff_arm >/dev/null 2>&1; handoff_arm >/dev/null 2>&1
+  chk "a CONFLICT exit is not rerun with its tip, body and main unmoved: one run in two passes (mut:conflictexit, mut:conflictmain)" 0 test "$(rtcalls)" = 1
+  chk "  and is owed as the fixer's reconcile, naming main and the paths" 0 grep -q "^OWED .* handoff-update refs/heads/handoff/topic-a $HS2 CONFLICT main=${M0:0:12}: fixer reconcile, merging origin/main: tests/features.py\$" "$LOG.level"
+  chk "  and spends no retry" 0 test ! -s "$t/state/cloud-handoff-failed.tries" -a ! -s "$t/state/cloud-handoff-failed"
+  git -C "$t/o.git" update-ref refs/heads/main "$HS2"; handoff_arm >/dev/null 2>&1
+  chk "  once main moves it runs again" 0 test "$(rtcalls)" = 2
+  chk "  and is owed at the new main" 0 grep -q "handoff-update refs/heads/handoff/topic-a $HS2 CONFLICT main=${HS2:0:12}: fixer reconcile" "$LOG.level"
+  git -C "$t/o.git" update-ref refs/heads/main "$M0"
+  # P750 sweep (2026-11-13T12:44Z, design row v): a handoff refusal disposed at its tip is neither rerun nor owed again;
+  # a refusal after the dispose, or at a new body, is (null controls).
+  HPO_RELAY_UPDATE=$rt; rtreset; RT_MODE="ancestry reds"; handoff_arm >/dev/null 2>&1; dispose refs/heads/handoff/topic-a "$HS2" >/dev/null; handoff_arm >/dev/null 2>&1
+  chk "a disposed retryable refusal is not rerun: one run in two passes, no backoff (mut:disposedkey, mut:disposerecord)" 0 test "$(rtcalls)" = 1
+  chk "  nor owed again" 1 grep -q "handoff-update refs/heads/handoff/topic-a" "$LOG.level"
+  rtreset; RT_MODE="unpinned sites"; handoff_arm >/dev/null 2>&1
+  chk "  null control: a refusal after the dispose is owed" 0 grep -q "handoff-update refs/heads/handoff/topic-a $HS2 update_pr: REFUSE: unpinned sites: r\$" "$LOG.level"
+  dispose refs/heads/handoff/topic-a "$HS2" >/dev/null; handoff_arm >/dev/null 2>&1
+  chk "  a disposed content refusal is not owed again either" 1 grep -q "handoff-update refs/heads/handoff/topic-a" "$LOG.level"
+  bodyc "$HS2"; handoff_arm >/dev/null 2>&1
+  chk "  a new body reruns it (a new key)" 0 test "$(rtcalls)" = 2
   unset HPO_RELAY_RETRY_BACKOFF; rtreset; HPO_RELAY_UPDATE=$hu; unset RT_MODE
   # V147: a failed update records why; a body updates only the code head its Code: trailer names
   rm -f "$t/state/cloud-handoff-failed" "$t/state/cloud-handoff-failed.why"; : > "$LOG"; rm -f "$t/state/cloud-handoff-failed.tries"
diff --git a/tools/audit/seat/instruments/cloud_relay.sh.md b/tools/audit/seat/instruments/cloud_relay.sh.md
index 6af538262b..2a469c922d 100644
--- a/tools/audit/seat/instruments/cloud_relay.sh.md
+++ b/tools/audit/seat/instruments/cloud_relay.sh.md
@@ -184,7 +184,14 @@
   exits 75 is BUSY (another `open_pr.sh` or `update_pr.sh` run holds the branch's
   `upd-<branch>.lock`, typically the orchestrator's own update of that PR, or an `open_pr.sh` between its two pushes): it is
   not recorded, is owed `handoff-skipped ... BUSY: update_pr: <last line>` for
-  that pass, and the next pass retries it. The update runs in a process
+  that pass, and the next pass retries it. An update that exits 76 (`update_pr: CONFLICT main=<sha> ...`) is a
+  fixer's reconcile, not a retry: kept with main's sha in `cloud-handoff-failed.conflict`, spending no try, owed
+  `handoff-update ... CONFLICT main=<sha12>: fixer reconcile, merging <what>: <paths>`, and not run again until
+  its handoff tip, its body or origin/main moves. `dispose refs/heads/handoff/<topic> <sha>` records that tip's
+  refused keys in `cloud-handoff-failed.disposed`, so a disposed refusal is neither rerun nor owed again; a later
+  refusal, or a new body, is. A handoff-time verdict held stale is refused as `stale-verdict <merge|blocked|unread>
+  ...`, its kind read from the verdict's first line; a blocked one is also `fixer-round <ref> <sha> blocked ...` on
+  the level, the fixer's queue, until disposed. The update runs in a process
   group of its own, so a signal to the loop's whole group reaches it only
   through the loop's reap, and a KILL to that group leaves it to finish. The
   `handoff-no-pr` lines in `<log>.level` are `ledger.py level`'s fold of
diff --git a/tools/audit/seat/instruments/update_pr.sh.md b/tools/audit/seat/instruments/update_pr.sh.md
index 52ac828c37..5d087a2be6 100644
--- a/tools/audit/seat/instruments/update_pr.sh.md
+++ b/tools/audit/seat/instruments/update_pr.sh.md
@@ -20,7 +20,8 @@
   A body carrying a stored figure block (one written before `pr-contract` rendered the registered figures) has it cut (`figure_block.py strip`, as `open_pr.sh` does) before app_push.sh or body_patch.sh, on both paths; a failed strip refuses, pushing and patching nothing; a body with no block is untouched.
   When: updating a PR after review prep or a main merge, or re-bodying it.
   Refusal: as `remerge_main.sh` — a conflict stops, it is never resolved
-  silently; no open PR at the branch stops before any push. Up front, each an
+  silently: a merge of the code head or of origin/main stopped on conflicting paths is aborted and exits 76
+  (`pr_args.sh`'s `merge_or_conflict`), printing `update_pr: CONFLICT main=<sha> merging <what>: <paths>`; no open PR at the branch stops before any push. Up front, each an
   `update_pr: REFUSE:` line (`pr_args.sh`): fewer than three arguments; a
   code sha other than `-` that is not 40-hex, names no commit, or is not an
   ancestor of `origin/handoff/<topic>` (the topic `HANDOFF_TOPIC`, else the
diff --git a/tools/audit/seat/pr_args.sh b/tools/audit/seat/pr_args.sh
index 6345725ec2..50bda54153 100644
--- a/tools/audit/seat/pr_args.sh
+++ b/tools/audit/seat/pr_args.sh
@@ -64,6 +64,18 @@ merge_main_with_drivers() { # <worktree> <ref> [git merge args]: install the cla
   ( cd "$w" && python3 tests/env_drift.py --install-merge-driver >/dev/null && python3 tools/merge/ledger_merge.py --install >/dev/null ) || return 1  # mut:mdinstall
   git -c user.name=tvofi -c user.email=70032254+tvofi@users.noreply.github.com -C "$w" merge --no-edit "$@" "$r"
 }
+PR_CONFLICT_RC=76  # a merge stopped on a conflict: neither BUSY (75) nor a refusal (1); cloud_relay.sh holds that update until its handoff, body or main moves
+merge_or_conflict() { # <worktree> <ref> <what> [git merge args]: merge_main_with_drivers; a merge stopped on conflicting paths prints
+  # `<PR_NAME>: CONFLICT main=<origin/main sha> merging <what>: <paths>` and exits PR_CONFLICT_RC, the merge left for the lock's
+  # holder to abort (pr_branch_lock's detach, P276); any other failure returns its status (errexit's stop)
+  local w=$1 r=$2 what=$3 rc=0 u; shift 3
+  merge_main_with_drivers "$w" "$r" "$@" || rc=$?
+  [ "$rc" != 0 ] || return 0
+  u=$(git -C "$w" diff --name-only --diff-filter=U 2>/dev/null | tr '\n' ' ')
+  [ -n "$u" ] || return "$rc"  # mut:conflictpaths
+  printf '%s: CONFLICT main=%s merging %s: %s\n' "${PR_NAME:-pr}" "$(git -C "$w" rev-parse -q --verify origin/main 2>/dev/null || echo unread)" "$what" "${u% }" >&2
+  exit "$PR_CONFLICT_RC"
+}
 pr_opened_by_run() { # <pr> <repo> <branch> <start epoch>: 0 for a PR this run opened (head ref, origin repo, App author, created since the start); else says why
   local why
   why=$(gh pr view "$1" -R "$2" --json headRefName,headRepository,headRepositoryOwner,author,createdAt 2>/dev/null | python3 -c '
@@ -1680,9 +1692,9 @@ STUBF
   rm -f "$wsd/dirty"; printf 'main side\n' > "$o/v" && git -C "$o" add v && git -C "$o" commit -q -m "main: v conflicts"
   for g in CLEAN msfail; do
     [ "$g" = CLEAN ] || touch "$wsd/msfail"; upd - -
-    [ "$(cat "$t/rc")" = 1 ] && grep -q "update_pr: STOPPED: .* merge --no-edit " "$t/out" \
+    [ "$(cat "$t/rc")" = 76 ] && grep -q "^update_pr: CONFLICT main=$(git -C "$o" rev-parse main) merging origin/main: v$" "$t/out" \
       && [ "$(pushes)" = 3 ] && [ "$(bpcalls)" = 4 ] && [ "$(cat "$t/vbefore")" = "$(cat "$t/vafter")" ]
-    ck "update_pr: main conflicting with the head while gh answers ${g/msfail/an error} is merged: the run stops, patching and pushing nothing" $?
+    ck "update_pr: main conflicting with the head while gh answers ${g/msfail/an error} is merged: the run stops CONFLICT (76) naming main and the path, patching and pushing nothing (was: STOPPED, 1)" $?
   done
   rm -f "$wsd/msfail"; git -C "$o" reset -q --hard HEAD~1
   printf '#!/bin/sh\n[ -e "%s/gh.fail" ] && { echo "HTTP 403" >&2; exit 1; }\ncase "$*" in *--head*) echo 5 ;; "pr list"*) cat "%s/prs.json" ;; "pr view"*) echo "a title" ;; "pr edit"*|"pr ready"*) exit 0 ;; *) exit 99 ;; esac\n' "$t" "$t" > "$t/bin/gh"
@@ -2067,6 +2079,27 @@ STUB
       && printf '#!/bin/bash\necho "$*" > "%s/argv"; exit 1\n' "$t" > "$o/tools/pr/app_push.sh" \
       && git -C "$o" add tools/pr/app_push.sh && git -C "$o" commit -q -m stub && git -C "$o" checkout -q main && touch "$t/fixw"
   fi
+  # R11-RELAY-UPDATE-CONFLICT: update_pr.sh's two merges exit 76 on conflicting paths, naming main and the paths, never 1
+  # (errexit's STOPPED, which the relay retried as any refusal). fix/cf and handoff/cf each rewrite `a` from base; main's
+  # row moves origin/main to a commit rewriting `a` too, for that row only.
+  if [ ! -e "$t/fixcf" ]; then
+    { git -C "$o" checkout -q -b handoff/cf "$base" && printf 'cf\n' > "$o/a" && git -C "$o" commit -qam cf \
+      && git -C "$o" checkout -q -b fix/cf "$base" && printf 'fx\n' > "$o/a" && git -C "$o" commit -qam fx \
+      && git -C "$o" checkout -q -b mainx "$base" && printf 'mx\n' > "$o/a" && git -C "$o" commit -qam mx \
+      && git -C "$o" checkout -q main && touch "$t/fixcf"; } >/dev/null 2>&1
+  fi
+  cfcode=$(git -C "$o" rev-parse handoff/cf); cfmain=$(git -C "$o" rev-parse main)
+  cfrun() { cp "$t/body.md" "$t/b.md"; HANDOFF_TOPIC=cf run "$1" update_pr.sh fix/cf "$2" "$t/b.md"; }
+  cfrun - "$cfcode"; [ "$(cat "$t/rc")" = 76 ] && grep -qxF "update_pr: CONFLICT main=$cfmain merging the authored code head $cfcode: a" "$t/out"
+  ck "update_pr: a code head conflicting with the branch exits 76, naming main and the path" $?
+  cfrun updcodeconflict "$cfcode"; [ "$(cat "$t/rc")" != 76 ]
+  ck "  mutant mut:updcodeconflict (its line deleted): no 76" $?
+  git -C "$o" update-ref refs/heads/main "$(git -C "$o" rev-parse mainx)"
+  cfrun - -; [ "$(cat "$t/rc")" = 76 ] && grep -qxF "update_pr: CONFLICT main=$(git -C "$o" rev-parse mainx) merging origin/main: a" "$t/out"
+  ck "update_pr: an origin/main conflicting with the branch exits 76, naming main and the path" $?
+  cfrun updconflict -; [ "$(cat "$t/rc")" != 76 ]
+  ck "  mutant mut:updconflict (its line deleted): no 76" $?
+  git -C "$o" update-ref refs/heads/main "$cfmain"; git -C "$m" update-ref refs/remotes/origin/main "$cfmain"
   rowrun() { # <mutant> <code-sha|->: update_pr.sh on fix/w; the stub's arguments in $t/argv
     rm -f "$t/argv"; cp "$t/body.md" "$t/b.md"; HANDOFF_TOPIC=x run "$1" update_pr.sh fix/w "$2" "$t/b.md"; }
   rowrun - -; [[ $(cat "$t/argv" 2>/dev/null) == "--row-only tvofi/heatpump_optimizer "* ]]
@@ -2188,6 +2221,26 @@ STUB
   ck "merge_main_with_drivers: a failing driver installer stops the merge, which does not run" $?
   ( . "$t/pa-mut.sh"; merge_main_with_drivers "$t/md" side -q ) >/dev/null 2>&1; [ "$(git -C "$t/md" rev-parse HEAD)" != "$mdhead" ]
   ck "  mutant mut:mdinstall (its line deleted): the merge runs with no driver installed" $?
+  # R11-RELAY-UPDATE-CONFLICT: a merge stopped on conflicting paths exits PR_CONFLICT_RC naming main and the paths, its merge
+  # aborted; a clean merge returns 0 (null control); a failure with no conflicting path (the installer) keeps its own status.
+  { throwaway_git_init "$t/mc" -q -b main && mkdir -p "$t/mc/tests" "$t/mc/tools/merge" && printf 'import sys\n' > "$t/mc/tests/env_drift.py" \
+    && cp "$t/mc/tests/env_drift.py" "$t/mc/tools/merge/ledger_merge.py" && printf 'a\n' > "$t/mc/f" && git -C "$t/mc" add -A && git -C "$t/mc" commit -qm base \
+    && git -C "$t/mc" checkout -q -b side && printf 's\n' > "$t/mc/f" && git -C "$t/mc" commit -qam side && git -C "$t/mc" checkout -q -b clean main \
+    && printf 'c\n' > "$t/mc/c" && git -C "$t/mc" add c && git -C "$t/mc" commit -qm clean && git -C "$t/mc" checkout -q main \
+    && printf 'm\n' > "$t/mc/f" && git -C "$t/mc" commit -qam main && git -C "$t/mc" update-ref refs/remotes/origin/main main; } >/dev/null 2>&1
+  mchead=$(git -C "$t/mc" rev-parse HEAD); grep -v '# mut:conflictpaths$' "$seat/pr_args.sh" > "$t/pa-mc.sh"
+  mco=$( ( . "$seat/pr_args.sh"; PR_NAME=update_pr; merge_or_conflict "$t/mc" side origin/main -q ) 2>&1 >/dev/null ); mcr=$?
+  [ "$mcr" = 76 ] && [ "$(printf '%s\n' "$mco" | tail -n 1)" = "update_pr: CONFLICT main=$mchead merging origin/main: f" ] \
+    && [ "$(git -C "$t/mc" rev-parse HEAD)" = "$mchead" ]
+  ck "merge_or_conflict: a conflicting merge exits 76 naming origin/main's sha and the path, the head unmoved" $?
+  git -C "$t/mc" merge --abort 2>/dev/null
+  ( . "$seat/pr_args.sh"; merge_or_conflict "$t/mc" clean origin/main -q ) >/dev/null 2>&1; [ $? = 0 ] && [ "$(git -C "$t/mc" rev-parse HEAD^2)" = "$(git -C "$t/mc" rev-parse clean)" ]
+  ck "  null control: a clean merge returns 0 and merges" $?
+  git -C "$t/mc" reset -q --hard "$mchead"; printf 'import sys\nsys.exit(1)\n' > "$t/mc/tests/env_drift.py"
+  ( . "$seat/pr_args.sh"; merge_or_conflict "$t/mc" side origin/main -q ) >/dev/null 2>&1; mcr=$?; [ "$mcr" != 0 ] && [ "$mcr" != 76 ]
+  ck "  a failure with no conflicting path (a failing driver installer) keeps its own status, never 76" $?
+  ( . "$t/pa-mc.sh"; merge_or_conflict "$t/mc" side origin/main -q ) >/dev/null 2>&1; [ $? = 76 ]
+  ck "  mutant mut:conflictpaths (its line deleted): the installer's failure reads as a conflict" $?
   # R10-TRAIN-MERGE-LOOP-2: the recarry's fetch rides git's transient stderr out on gh_read.py's rule;
   # unretried, one 502 printed MERGE CONFLICT and the train stopped on a merge that was clean.
   printf '%s\n' "fatal: unable to access 'https://github.com/o/r/': The requested URL returned error: 502" > "$t/rmgitfail"
diff --git a/tools/audit/seat/update_pr.sh b/tools/audit/seat/update_pr.sh
index 9b64966c59..f335de5545 100755
--- a/tools/audit/seat/update_pr.sh
+++ b/tools/audit/seat/update_pr.sh
@@ -31,6 +31,9 @@
 # (pass it as the code sha); HPO_UPDATE_BODY_ONLY=1 (the relay's) refuses any run that would move the
 # head, pushing nothing. pr-contract re-runs on the `edited` event. HPO_BODY_PATCH replaces
 # body_patch.sh (the self-test's stub).
+# CONFLICT (R11-RELAY-UPDATE-CONFLICT): a merge of the code head or of origin/main stopped on conflicting paths is
+# aborted and exits 76 (pr_args.sh's merge_or_conflict, PR_CONFLICT_RC), printing `update_pr: CONFLICT main=<sha>
+# merging <what>: <paths>`: a fixer's reconcile, which cloud_relay.sh does not rerun until the handoff, its body or main moves.
 # --self-test runs delivery_row.sh's self-test, then pr_args.sh's, under pr_args.sh's self-test bound.
 . "$(dirname -- "$0")/delivery_row.sh"; . "$(dirname -- "$0")/pr_args.sh"
 [ "${1:-}" = --self-test ] && { [ -n "${PR_BOUND:-}" ] || pr_bounded update_pr bash "$0" --self-test  # pr_args.sh's bound
@@ -86,7 +89,7 @@ N=${PR_N:-$(gh pr list -R $R --head "$BR" --state open --json number -q '.[0].nu
 [ -n "$N" ] || { echo "no open pull request at $BR, so no row to check"; exit 1; }
 pr_not_merged "$N" $R
 NOTE=""
-if [ "$C" != "-" ]; then merge_main_with_drivers . $C -q; NOTE="merges the authored code head \`$C\`"; fi
+if [ "$C" != "-" ]; then merge_or_conflict . $C "the authored code head $C" -q; NOTE="merges the authored code head \`$C\`"; fi  # mut:updcodeconflict
 OLD=$(git rev-parse HEAD)
 # Ruling R4 (Lean flow K12): origin/main is merged only when the pull request is DIRTY or the merge
 # would conflict; a clean head is not moved to absorb main (fixer.md step 6, orchestrator.md section 6). An
@@ -95,7 +98,7 @@ ST=$(gh pr view "$N" -R $R --json mergeStateStatus -q .mergeStateStatus 2>/dev/n
 MAIN=""
 git merge-tree --write-tree origin/main HEAD >/dev/null 2>&1 || MAIN=1
 [ "$ST" != DIRTY ] || MAIN=1
-[ -z "$MAIN" ] || merge_main_with_drivers . origin/main -q
+[ -z "$MAIN" ] || merge_or_conflict . origin/main origin/main -q  # mut:updconflict
 # Keys taken at the code sha, or at the previous head when none was given, re-keyed where the merges
 # only shifted their lines (ci_predict.py --rekey-body; open_pr.sh's why).
 python3 "$PRT/ci_predict.py" --rekey-body "$B" --from "$([ "$C" = - ] && echo "$OLD" || echo "$C")" || echo "update_pr: the unpinned-site re-key did not run; prepr reads the body as written" >&2

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
