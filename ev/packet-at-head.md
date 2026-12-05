# Review packet #4107
head: 0446d0307358c1baeebfcb4b5fbe4f23eed5e3dd
base: d9347be5be62e27ec7a0629dad9342f6696afc30

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: green
CodeQL id=145682694311 success
arch-score / arch-score id=145695939813 success
budget-raise-gate / budget-raise-gate id=145695910875 success
cancel-superseded id=145695910234 success
codeql id=145695910970 skipped
codeql / Analyze (actions) id=145682284501 success
codeql / Analyze (javascript-typescript) id=145682284493 success
codeql / Analyze (python) id=145682284519 success
gate id=145695909963 success
governance id=145695910816 skipped
governance / env-matrix id=145682284509 success
governance / instrument-self-tests id=145682284502 success
governance / policy-docs id=145682284541 success
governance / record id=145682286004 skipped
governance / wave-script id=145682284521 success
hassfest id=145695910960 skipped
hassfest / hassfest id=145682284402 success
kernel-points id=145695942560 skipped
pr-contract id=145695910823 skipped
pr-contract / pr-contract id=145695060119 success
prelude id=145695910686 success
sweep-self id=145696279028 skipped
tests id=145695910979 skipped
tests / arch-instrument id=145683193462 success
tests / briefs id=145682284555 success
tests / browser id=145683193473 success
tests / ci-ratchet id=145695061064 skipped
tests / claims-autofix id=145688449092 skipped
tests / closure-scope id=145682284587 success
tests / closures id=145683193478 success
tests / closures-autofix id=145695061178 skipped
tests / coverage id=145683193522 success
tests / coverage-ratchet id=145683964345 success
tests / fast (3.14, 1/4) id=145683193597 success
tests / fast (3.14, 2/4) id=145683193589 success
tests / fast (3.14, 3/4) id=145683193581 success
tests / fast (3.14, 4/4) id=145683193571 success
tests / graders-head-copy id=145683964305 success
tests / lane-proofs id=145694790716 success
tests / mutation id=145682284532 success
tests / mutation-autofix id=145682852558 skipped
tests / mutation-pins id=145682851519 skipped
tests / nightly-ha id=145683194930 skipped
tests / nightly-status id=145682284581 success
tests / replay id=145683194740 skipped
tests / typing id=145683193552 success
validate id=145695910861 skipped
validate / validate-hacs id=145682284411 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4107's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE stale tree: 0446d0307358c1baeebfcb4b5fbe4f23eed5e3dd lacks origin/main 3d17024009b483b193bb7418f2eb9c3c14dcc109; roster read at origin/main
NOTE body item fda6671d: R11-INSTR-head-readiness-P3: R11-INSTR-head-readiness-P3 resolved on origin/handoff/audit-r11-roster
NOTE body item 888eee5a: dismissed:closed in this pull request
NOTE body item 5b2a78e0: dismissed:owned by design/R11-CARRY-MERGE-TRAIN part C per the approved design's section 1. A non-required red is named with its class on merge_pr.sh's `READY:` line; naming its owner is not derived by head_ready.
NOTE body item 5b2a78e0: R11-CARRY-MERGE-TRAIN-P3: R11-CARRY-MERGE-TRAIN-P3 resolved on origin/handoff/audit-r11-roster
NOTE body item c0546566: dismissed:closed in this pull request
NOTE body item 8b41b061: R11-CARRY-MERGE-TRAIN-P3: R11-CARRY-MERGE-TRAIN-P3 resolved on origin/handoff/audit-r11-roster
NOTE body item 84f8c80c: R11-CARRY-MERGE-TRAIN-P3: R11-CARRY-MERGE-TRAIN-P3 resolved on origin/handoff/audit-r11-roster
NOTE body item 863151b5: R11-INSTR-head-readiness-P4: R11-INSTR-head-readiness-P4 resolved on origin/handoff/audit-r11-roster
NOTE body item a9f6c4a1: R11-INSTR-head-readiness-P3: R11-INSTR-head-readiness-P3 resolved on origin/handoff/audit-r11-roster
NOTE body item f2419aec: dismissed:the deletion this handoff already performs clears it
NOTE body item 0d95b59e: dismissed:a harness setting outside this repository
CARRY-AUDIT: 10 finding item(s): 10 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/ci/shards.py --self-test
             `tools/ci/shards.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/review_packet.py --self-test
             `tools/audit/seat/review_packet.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff d9347be5be --workdir <d>
             `tests/closure.py` is in the tree at this head
  ok         bash tools/audit/seat/bus.sh --self-test
             `tools/audit/seat/bus.sh` is in the tree at this head
  ok         bash tools/audit/seat/merge_pr.sh --self-test
             `tools/audit/seat/merge_pr.sh` is in the tree at this head
  ok         python3 tools/audit/seat/queue_pre_flight.py --self-test
             `tools/audit/seat/queue_pre_flight.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/merge_train.py --self-test
             `tools/audit/seat/merge_train.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud_relay.sh --self-test
             `tools/audit/seat/cloud_relay.sh` is in the tree at this head
  ok         bash tools/audit/seat/ci-watch.sh --self-test
             `tools/audit/seat/ci-watch.sh` is in the tree at this head
  ok         python3 tools/audit/seat/cloud_dispatch.py --self-test
             `tools/audit/seat/cloud_dispatch.py` is in the tree at this head
  unverified git grep -o -h '[A-Z_]*CLASSIFY:-' <rev> -- tools/audit/seat | sort -u
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -c HPO_PACKET_CLASSIFY <rev> -- tools/audit/seat/review_packet.py
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -n 'os.environ.get("HPO_CLASSIFY")' HEAD -- tools/audit/seat
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 -I tools/audit/seat/merge_train.py --help
             `tools/audit/seat/merge_train.py` is in the tree at this head
  unverified python3 -I -c pass
             python3 runs an inline script rather than a file
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 659e9bd5d7 --workdir <d>
             `tests/closure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tools/pr/prepr.sh
             `tools/pr/prepr.sh` is in the tree at this head
  ok         python3 tools/ci/selftest_scope.py record --step review-packet
             `tools/ci/selftest_scope.py` is in the tree at this head

FIGURES: 18 resolved, 4 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/harnesses/r10_fly_raise_reviewable_carry.sh b/dev/audit/harnesses/r10_fly_raise_reviewable_carry.sh
index d18d307c3f..12b53b62b3 100755
--- a/dev/audit/harnesses/r10_fly_raise_reviewable_carry.sh
+++ b/dev/audit/harnesses/r10_fly_raise_reviewable_carry.sh
@@ -23,7 +23,7 @@ cat > "$T/packer" <<'P'
 while [ $# -gt 0 ]; do case $1 in --head) h=$2; shift 2 ;; --out) o=$2; shift 2 ;; *) shift ;; esac; done
 mkdir -p "$(dirname "$o")" && printf '# Review packet\nhead: %s\n' "$h" > "$o"
 P
-out=$(HPO_BUS_STATE=$T/state HPO_BUS_LEDGER=$T/ledger/cloud-relay.log HPO_BUS_CLASSIFY="bash $T/classifier" \
+out=$(HPO_BUS_STATE=$T/state HPO_BUS_LEDGER=$T/ledger/cloud-relay.log HPO_CLASSIFY="bash $T/classifier" \
       HPO_BUS_PACKER="bash $T/packer" bash "$co/tools/audit/seat/bus.sh" dispatch "$pr" "$h" harness-probe \
       --reviewed-head "$rh" --past-three "harness probe, scratch state" 2>&1); rc=$?
 printf '%s\n' "$out" | grep -E '^bus: (review-carry|REFUSE)' | sed 's/^/  /'
diff --git a/dev/programme/delivery/4107.md b/dev/programme/delivery/4107.md
new file mode 100644
index 0000000000..ef096f8abb
--- /dev/null
+++ b/dev/programme/delivery/4107.md
@@ -0,0 +1 @@
+- [#4107](https://github.com/tvofi/heatpump_optimizer/pull/4107) — **open**, R11-INSTR-head-readiness-P3: r11 instr head readiness p3 (R11-INSTR-head-readiness-P3)
diff --git a/tools/audit/seat/bus.sh b/tools/audit/seat/bus.sh
index 58a45f7fff..a114d582bd 100755
--- a/tools/audit/seat/bus.sh
+++ b/tools/audit/seat/bus.sh
@@ -209,7 +209,7 @@ dispatch_binding() { # verdict-file pr head -> 0 when the nonce binds to (pr, he
 # `REFUSE:` a retry loop re-tries (CARRY 17 card 3), but a moved head refuses; unreadable refuses.
 review_gate() { # pr head -> rc 0 to mint; else prints why on stderr and returns 3, 5 or 1
   local cls rc cause reds inh inh_rc why
-  cls=$(${HPO_BUS_CLASSIFY:-python3 "$ROOT/tools/audit/seat/merge_train.py"} classify "$2" --repo "$REPO" --pr "$1" --stage review 2>&1); rc=$?
+  cls=$(python3 -I "$ROOT/tools/audit/seat/merge_train.py" classify "$2" --repo "$REPO" --pr "$1" --stage review 2>&1); rc=$?
   cause=$(printf '%s\n' "$cls" | sed -n 's/.* stage: review [a-z-]* cause: \([a-z-]*\) reds: .*/\1/p' | tail -n 1)
   reds=$(printf '%s\n' "$cls" | sed -n 's/.* stage: review [a-z-]* cause: [a-z-]* reds: //p' | tail -n 1)
   # R11-CIRED-INHERITED: a pending head and a not-ready one are also asked whether the unit is
@@ -620,7 +620,7 @@ post_verdict() { # pr [expected sha] -> prints one BUS posted|refused|unsigned l
     "Fix review: merge "*)
       hsha=$(verdict_sha "$first") || hsha=
       if g=$(carry_head "$pr" "$hsha"); then at=$g; else g=$hsha; fi
-      cls=$(${HPO_BUS_CLASSIFY:-python3 "$ROOT/tools/audit/seat/merge_train.py"} classify "$g" --repo "$REPO" --pr "$pr" --stage verdict 2>&1); rc=$?
+      cls=$(python3 -I "$ROOT/tools/audit/seat/merge_train.py" classify "$g" --repo "$REPO" --pr "$pr" --stage verdict 2>&1); rc=$?
       case $rc in
         0|3|4) ;;
         1) printf 'BUS refused %s %s: a merge verdict at %s whose head%s is not ready: %s (card C8)\n' "$pr" "$c" "$hsha" \
@@ -820,8 +820,8 @@ dispatch() { # pr head reviewer [--reviewed-head <sha>] [--nonce N] [--model M]
   # A --nonce re-record of a relay-minted nonce is no new dispatch: its mint was judged.
   [ -n "$n" ] || carry_landed "$pr" || die "dispatch: #$pr's body routes a carry its group does not hold (CARRY-MISSING above); land the roster ops above, then dispatch"
   # THE REVIEWABLE HEAD (K15 (d); R11-INSTR-head-readiness part B): head_ready's review column,
-  # asked through `classify --stage review` (merge_train.py, the one owner; HPO_BUS_CLASSIFY
-  # replaces the command in self-tests). review_gate owns the answer and the dispatch obeys it.
+  # asked through `classify --stage review` (merge_train.py, the one owner; HPO_CLASSIFY,
+  # read in merge_train.py, replaces it for every caller in self-tests). review_gate owns the answer and the dispatch obeys it.
   review_gate "$pr" "$h" || exit $?
   # THE REVIEW CARRY (tvofi, 2026-10-27: "if there are no code changes, the
   # previous review can be carried"). A fresh nonce over a head whose range
@@ -1376,7 +1376,7 @@ P
   RH=$HOME
   run() { (cd "$W/seat" && HPO_BUS_STATE=$W/state HPO_BUS_POSTER=$W/poster HPO_BUS_REPO=o/r \
            HPO_BUS_LEDGER=$W/ledger/cloud-relay.log HPO_BUS_GH="${BUS_GH:-bash $W/ghstub}" HPO_BUS_PACKER="bash $W/packer" \
-           HPO_BUS_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" HPO_BUS_POSTED="bash $W/posted" HPO_STATE_DIR=${HPO_STATE_DIR:-$RH/.local/state/hpo} HOME=$W \
+           HPO_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" HPO_BUS_POSTED="bash $W/posted" HPO_STATE_DIR=${HPO_STATE_DIR:-$RH/.local/state/hpo} HOME=$W \
            HPO_IDENTITY_DIR=${BUS_ID:-$W/ap} bash "$ROOT/tools/audit/seat/bus.sh" "$@") 2>&1; }
   seat() { BUS_ID=$W/noid run "$@"; }
   calls() { grep -c . "$W/calls"; }
@@ -2700,7 +2700,7 @@ G
   chmod +x "$A/bin/gh" "$A/bin/lint" "$A/bin/carryaudit"
   adopt_run() { (cd "$A/seat" && AD=$A PATH="$A/bin:$PATH" HPO_BUS_GH="$A/bin/gh" HPO_BUS_GITHUB="$A/gh" HPO_BUS_STATE=$A/state \
                  HPO_BUS_POSTER=$W/poster HPO_BUS_REPO=o/r HPO_BUS_BODYLINT="$A/bin/lint" HPO_BUS_CARRYAUDIT="$A/bin/carryaudit" \
-                 HPO_BUS_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" HOME=$W HPO_IDENTITY_DIR=${BUS_ID:-$W/noid} bash "$ROOT/tools/audit/seat/bus.sh" "$@") 2>&1; }
+                 HPO_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" HOME=$W HPO_IDENTITY_DIR=${BUS_ID:-$W/noid} bash "$ROOT/tools/audit/seat/bus.sh" "$@") 2>&1; }
   atip() { git -C "$A/origin.git" rev-parse -q --verify refs/heads/review/7 2>/dev/null || echo none; }
   aset "$AH" "Fix review: merge $AH"
   out=$(adopt_run adopt 7 31); rc=$?
diff --git a/tools/audit/seat/ci-watch.sh b/tools/audit/seat/ci-watch.sh
index 0c27bfaaf7..a0ed64c56f 100755
--- a/tools/audit/seat/ci-watch.sh
+++ b/tools/audit/seat/ci-watch.sh
@@ -31,7 +31,7 @@ RULESET=main-protect-checks
 POLL_S=240
 # A red gate is re-read through merge_train's `classify` (Train.classify_at),
 # the train's own deferral reading: never a second copy of gate.py's `busy`.
-CLASSIFY=${CI_WATCH_CLASSIFY:-python3 -I $(dirname "$0")/merge_train.py classify}
+CLASSIFY="python3 -I $(dirname "$0")/merge_train.py classify"  # HPO_CLASSIFY, read there, replaces it
 gate_deferred() { # <sha>: 0 when classify reads the head WAIT with `gate` not red
   local out rc
   out=$($CLASSIFY "$1" --repo "$R" 2>/dev/null); rc=$?
@@ -240,10 +240,10 @@ EOF
 
   # W13-W15 (R10-HOTFIX-TRAIN-DEFER-WAIT): a red gate is re-read through
   # merge_train's `classify` (Train.classify_at: gate.py's own `busy`), stubbed
-  # here by CI_WATCH_CLASSIFY printing $FIX/classify and exiting $FIX/classify-rc.
+  # here by HPO_CLASSIFY printing $FIX/classify and exiting $FIX/classify-rc.
   printf '#!/bin/bash\ncat "$FIX/classify" 2>/dev/null\nexit "$(cat "$FIX/classify-rc" 2>/dev/null || echo 2)"\n' > "$TMP/bin/classify"
   chmod +x "$TMP/bin/classify"
-  cwatch() { PATH="$TMP/bin:$PATH" FIX="$1" CI_WATCH_STATE="$2" CI_WATCH_ONCE=1 CI_WATCH_CLASSIFY="$TMP/bin/classify" bash "$WATCH" 2>&1; }
+  cwatch() { PATH="$TMP/bin:$PATH" FIX="$1" CI_WATCH_STATE="$2" CI_WATCH_ONCE=1 HPO_CLASSIFY="$TMP/bin/classify" bash "$WATCH" 2>&1; }
   F=$TMP/w13; gatefix "$F" deferring <<EOF
 gate|completed|failure|2026-11-07T16:05:20Z|1
 tests / closures|in_progress||2026-11-07T16:11:23Z|2
diff --git a/tools/audit/seat/cloud_dispatch.py b/tools/audit/seat/cloud_dispatch.py
index 60ca4afc84..29d0a09aa8 100644
--- a/tools/audit/seat/cloud_dispatch.py
+++ b/tools/audit/seat/cloud_dispatch.py
@@ -1494,7 +1494,7 @@ def _group_checks(check) -> None:
         # GREEN here; bus.sh's self-test drives its RED, WAIT and unreadable arms.
         classifier = Path(td) / "classifier"
         classifier.write_text('#!/bin/sh\necho "GREEN $2 pending: none red: none"\n')
-        env["HPO_BUS_CLASSIFY"] = f"sh {classifier}"
+        env["HPO_CLASSIFY"] = f"sh {classifier}"
         (work / "dev/programme/delivery").mkdir(parents=True)
         for n in (7, 81):
             (work / f"dev/programme/delivery/{n}.md").write_text(f"- [#{n}](x) **open**\n")
diff --git a/tools/audit/seat/cloud_relay.sh b/tools/audit/seat/cloud_relay.sh
index ec8da630f9..f85d0799e6 100644
--- a/tools/audit/seat/cloud_relay.sh
+++ b/tools/audit/seat/cloud_relay.sh
@@ -285,7 +285,7 @@ relay() { # <pr> <nonce> <head> [<topic>]: with a topic, the verdict was returne
       fi
     fi
     rkey="$ref $sha $cl"
-    cls=$(${HPO_RELAY_CLASSIFY:-python3 -I "$HERE/merge_train.py" classify} "$cl" --repo "${HPO_RELAY_REPO:-tvofi/heatpump_optimizer}" --pr "$pr" 2>&1); crc=$?
+    cls=$(python3 -I "$HERE/merge_train.py" classify "$cl" --repo "${HPO_RELAY_REPO:-tvofi/heatpump_optimizer}" --pr "$pr" 2>&1); crc=$?
     case $crc in
       0|4) pending_red_clear "$state" "$rkey"; echo "cloud_relay: pending-ci draft for #$pr: CI at $cl is now GREEN (classify rc $crc)$carried; relaying" ;;
       3) pending_red_clear "$state" "$rkey"; echo "cloud_relay: HELD-PENDING-CI #$pr $cl: $(sed -n 's/^WAIT *//p' <<< "$cls" | head -n 1) (classify WAIT); the draft posts when CI is green"; return 75 ;;
@@ -1494,11 +1494,11 @@ EOF
   mkp() { mk 72 $h $h $n; rm -rf "$t/pr"; throwaway_git_init "$t/pr" -q; mkdir "$t/pr/ev"; echo "pc $h $((c=c+1))" > "$t/pr/ev/e"
     printf 'Fix review: merge %s\n\nbus-nonce: %s\npending-ci: tests / fast gate\n' "$h" "$n" > "$t/pr/verdict.md"
     git -C "$t/pr" add -A; git -C "$t/pr" commit -qm "verdict 72 $h"; git -C "$t/o.git" fetch -qf "$t/pr" "HEAD:refs/heads/probe/rev-72-${n:0:8}"; }
-  export HPO_RELAY_CLASSIFY=$clstub HPO_RELAY_PRHEAD=$phh; mkp
+  export HPO_CLASSIFY=$clstub HPO_RELAY_PRHEAD=$phh; mkp
   echo 3 > "$t/cls"; out=$(relay 72 $n $h 2>&1); rc=$?
   chk "a pending-ci draft over a WAIT head is held (rc 75), one HELD-PENDING-CI line naming the context" 0 test "$rc" = 75 -a -n "$(grep -m1 'HELD-PENDING-CI #72 .*tests / fast gate' <<< "$out")"
   chk "and nothing is pushed or recorded while it is held" 0 test ! -s "$t/pushed" -a ! -s "$t/state/cloud-relayed"
-  chk "classify was asked the head and the PR" 0 grep -qx "$h --repo tvofi/heatpump_optimizer --pr 72" "$t/classify.args"
+  chk "classify was asked the head and the PR" 0 grep -qx "classify $h --repo tvofi/heatpump_optimizer --pr 72" "$t/classify.args"
   echo 1 > "$t/cls"; out=$(relay 72 $n $h 2>&1); rc=$?
   chk "a pending-ci draft over a RED head is held (rc 75), naming the red, not refused (R10-REVIEW-DISPATCH-RESIDUE carry 23)" 0 test "$rc" = 75 -a -n "$(grep -m1 "HELD-PENDING-CI-RED #72 $h: tests / fast gate red: x (classify RED)" <<< "$out")"
   export HPO_RELAY_PRHEAD=$phm HPO_RELAY_CARRY=$cstubno; echo 0 > "$t/cls"; out=$(relay 72 $n $h 2>&1); rc=$?
@@ -1513,7 +1513,7 @@ EOF
   rm -f "$t/state/cloud-relayed" "$t/pushed" "$t/carry.args" "$t/classify.args"; mkp
   export HPO_RELAY_PRHEAD=$phm HPO_RELAY_CARRY=$cstubok; echo 0 > "$t/cls"; out=$(relay 72 $n $h 2>&1); rc=$?
   chk "moved head + review_carry CARRY + GREEN at the live head posts on #72, saying the verdict was carried" 0 test "$rc" = 0 -a "$(cat "$t/pushed")" = 72 -a -n "$(grep -m1 'GREEN.*verdict carried from' <<< "$out")"
-  chk "and review_carry was asked drafted head then live head, and classify the live head" 0 grep -qx "$h $PH --verdict-only" "$t/carry.args" -a "$(cut -d' ' -f1 "$t/classify.args")" = "$PH"
+  chk "and review_carry was asked drafted head then live head, and classify the live head" 0 grep -qx "$h $PH --verdict-only" "$t/carry.args" -a "$(cut -d' ' -f2 "$t/classify.args")" = "$PH"
   rm -f "$t/state/cloud-relayed" "$t/pushed"; mkp; export HPO_RELAY_CARRY=$cstubno; out=$(relay 72 $n $h 2>&1); rc=$?
   chk "moved head + review_carry FRESH-REVIEW + GREEN refuses (rc 2), posts nothing, owes the re-dispatch" 0 test "$rc" = 2 -a ! -s "$t/pushed" -a -n "$(grep -m1 "^cloud_relay: OWED re-dispatch #72 $PH" <<< "$out")"
   export HPO_RELAY_CARRY=$cstubun; out=$(relay 72 $n $h 2>&1); rc=$?
@@ -1543,7 +1543,7 @@ EOF
   export HPO_RELAY_PENDING_RED_SECS=60; out=$(relay 72 $n $h 2>&1); rc=$?
   chk "null control: a numeric bound at the same GREEN head posts" 0 test "$rc" = 0 -a "$(cat "$t/pushed")" = 72
   unset HPO_RELAY_PENDING_RED_SECS HPO_RELAY_CARRY; rm -f "$t/state/cloud-pending-red"
-  unset HPO_RELAY_CLASSIFY HPO_RELAY_PRHEAD
+  unset HPO_CLASSIFY HPO_RELAY_PRHEAD
   # the handoff arm (a bare origin holds PR branches, handoff/ and handoff-body/ refs)
   unset HPO_RELAY_PUSH; export HPO_RELAY_PUSH=$stub; LOG=$t/pass.log; : > "$LOG"; CONFIRM=
   prs=$t/prs.tsv; ustub=$t/ustub.sh; dstub=$t/dstub.sh; astub=$t/astub.sh; N40=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
diff --git a/tools/audit/seat/instruments/bus.sh.md b/tools/audit/seat/instruments/bus.sh.md
index 38dd8541c3..8e3717cbd1 100644
--- a/tools/audit/seat/instruments/bus.sh.md
+++ b/tools/audit/seat/instruments/bus.sh.md
@@ -39,7 +39,7 @@
   `bus: PENDING <head> waits on: <names>` and exits 3; none of them mints or
   records. An unreadable answer refuses and records nothing; APPROVAL-OWED (rc 4:
   the red is only a budget raise's approval, which follows the review) dispatches
-  and prints its line (`$HPO_BUS_CLASSIFY` replaces the command in self-tests).
+  and prints its line (`$HPO_CLASSIFY`, read in merge_train.py, replaces the command for every caller in self-tests).
   Pending and not-ready heads are also read by `dev/audit/rca/inherited_red.py`
   (R11-CIRED-INHERITED, against the main the head's run merged, which the
   classifier's red-at-main's-tip class does not read; `$HPO_BUS_INHERITED` in
diff --git a/tools/audit/seat/instruments/cloud_relay.sh.md b/tools/audit/seat/instruments/cloud_relay.sh.md
index 0e4a01242c..88c11c00f2 100644
--- a/tools/audit/seat/instruments/cloud_relay.sh.md
+++ b/tools/audit/seat/instruments/cloud_relay.sh.md
@@ -243,7 +243,7 @@
   `pending-ci: <why>` line (a reviewer whose review is done while CI at the head is pending) posts
   only when `merge_train.py classify` reads the head GREEN; WAIT holds it (rc 75, one
   `HELD-PENDING-CI` line, retried next pass), RED refuses it, and a PR head that moved since the
-  draft refuses it naming both heads. `HPO_RELAY_CLASSIFY` replaces the command. A fired session
+  draft refuses it naming both heads. `HPO_CLASSIFY`, read in merge_train.py, replaces the command (for every caller). A fired session
   with no return ref after the bounded window is `SEAT ENDED NO RETURN` (the no-return arm above).
 - Owed red text (OWED-RED-TEXT-TO-CLOUD): a cloud seat has no `gh`. When the
   carry-fold arm reads a stop naming
diff --git a/tools/audit/seat/instruments/merge_pr.sh.md b/tools/audit/seat/instruments/merge_pr.sh.md
index 2a48f6df0d..8a9f384a8b 100644
--- a/tools/audit/seat/instruments/merge_pr.sh.md
+++ b/tools/audit/seat/instruments/merge_pr.sh.md
@@ -14,7 +14,12 @@
   compared before whose head is read, and every file of the train's
   `OUTSIDE_MAIN_COPIES` before the contract; a stale copy refuses `OUTSIDE
   REFUSE: ... is not origin/main's copy`. Before its CI wait it runs
-  `merge_train.py unstale` (below) at the head. `--self-test` also drives the whole
+  `merge_train.py unstale` (below) at the head. Then one
+  `merge_train.py classify --stage merge` decides (R11-INSTR-head-readiness
+  part D): ready proceeds, GitHub's UNSTABLE admitted exactly when every red
+  is non-required (the answer names each with its class); pending polls
+  (`HPO_MERGE_CLASSIFY_POLLS`, then `WAIT-EXHAUSTED`, exit 3); anything else
+  prints `NOT READY: <the line, its cause>` and exits 1. `--self-test` also drives the whole
   script offline over a scratch clone and a fake `gh`, so the `gh pr merge …
   --match-head-commit` line is pinned: replaced by `exit 0` it records no
   merge and the null control reddens (#2444).
diff --git a/tools/audit/seat/instruments/queue_pre_flight.py.md b/tools/audit/seat/instruments/queue_pre_flight.py.md
index 75a9f8f7d6..eae6086301 100644
--- a/tools/audit/seat/instruments/queue_pre_flight.py.md
+++ b/tools/audit/seat/instruments/queue_pre_flight.py.md
@@ -8,7 +8,10 @@
   request). When: before any `merge_train.py run`/`batch` — an admission-time
   refusal parks the entry here instead of stopping a live queue mid-run.
   Refusal: exit 1 unless every entry passed; the checks are the train's own
-  methods (`bot_tip`, `policy_admits`, `app_approve.sh --carry`), never new ones.
+  methods (`bot_tip`, `fetch_head`, `policy_admits`, `app_approve.sh --carry`), never new ones.
+  `Train.fetch_head` fetches the head (by sha, then `refs/pull/<pr>/head`)
+  before the merge-base read, so a just-pushed or fork head is read, not
+  parked `files`; a head origin lacks parks on `head`.
   `policy_admits` is `policy_gate` as admission reaches it, after
   `policy_approve`: under the train's `--mandate`, in force for policy merging,
   the approval the train is due to post is judged unposted, so the policy head
diff --git a/tools/audit/seat/instruments/review_packet.py.md b/tools/audit/seat/instruments/review_packet.py.md
index 6a2da2f34a..f019466b4a 100644
--- a/tools/audit/seat/instruments/review_packet.py.md
+++ b/tools/audit/seat/instruments/review_packet.py.md
@@ -11,14 +11,19 @@
   and `not run` otherwise), and the mutation-ledger diff. When: through
   `bus.sh dispatch`, which runs it in the checkout it is dispatching for; a
   cloud reviewer, whose dispatcher's copy is a path on another machine,
-  renders its own from its dispatch prompt. Refusal: carry-audit, a `## Head`
+  renders its own from its dispatch prompt. Its first refusal is head_ready's
+  review stage (`classify --stage review`, the answer `bus.sh dispatch` mints
+  on; R11-INSTR-head-readiness part C): `head-ready: pending ... waits on:` or
+  `head-ready: not ready ...: <cause>, reds: <name>=<class>`, an unread
+  classifier failing closed. Refusal: carry-audit, a `## Head`
   not naming the head, a `tests/structure.py` refusal at the head merged with
   main, an unanswered concluded red, a required context concluded failure
   that `merge_train.py classify --pr` reads RED or cannot read (APPROVAL-OWED
   prints the `approval-owed` advisory instead, P345; WAIT or GREEN prints
   `required-wait`/`required-green`, #3379: classify decides, as in `bus.sh`), a host path, a hot file shared with an open pull request holding an
-  unboarded merge verdict, or a `fix/<t>` head lacking its `handoff/<t>` tip
-  (`handoff-not-applied`), a body line citing a carry as landed that the roster ref lacks at the cited sha (`carry-landed`), or an `instrument-self-tests` step red at the head that the diff's scope reaches (`introduced-red`, one line per INTRODUCED step or timeout, by `merge_train.introduced_at` through `ci_facts`: one filtered check-run read and one job-step read of the head, the scope by `merge_train.selftest_unreached` over the three-dot diff, which counts every red when git cannot read it; an unreadable head job or one still running refusing; R10-INTRODUCED-REDS-BARRIER, CI-4); a pending check never refuses. A `head-note` refusal names the repair (`update_pr.sh`). The packet closes on the `carry_audit.py check` self-audit a reviewer runs before its verdict. `handoff`, run by
+  unboarded merge verdict (with `HPO_BUS_TRAIN_STATE` unset the boarded fact
+  is unread: an advisory, never a refusal), or a `fix/<t>` head lacking its `handoff/<t>` tip
+  (`handoff-not-applied`), a body line citing a carry as landed that the roster ref lacks at the cited sha (`carry-landed`; a cited id that is no commit is that carry's own `unlanded: <id> is not a commit` line, a roster ref that is no object an unread advisory), or an `instrument-self-tests` step red at the head that the diff's scope reaches (`introduced-red`, one line per INTRODUCED step or timeout, by `merge_train.introduced_at` through `ci_facts`: one filtered check-run read and one job-step read of the head, the scope by `merge_train.selftest_unreached` over the three-dot diff, which counts every red when git cannot read it; an unreadable head job or one still running refusing; R10-INTRODUCED-REDS-BARRIER, CI-4); a pending check refuses only through the head-ready line above. A `head-note` refusal names the repair (`update_pr.sh`). The packet closes on the `carry_audit.py check` self-audit a reviewer runs before its verdict. `handoff`, run by
   `body_push.sh` before a PR body is pushed, refuses the structure and
   hot-file and `carry-landed` signals and `brief-carries` (a roster carry the body never names
   as `Carry N`). A refusal still
diff --git a/tools/audit/seat/merge_pr.sh b/tools/audit/seat/merge_pr.sh
index 07f39a0a5e..8b6a9c6a7f 100755
--- a/tools/audit/seat/merge_pr.sh
+++ b/tools/audit/seat/merge_pr.sh
@@ -379,23 +379,24 @@ case "$*" in
   "api repos/tvofi/heatpump_optimizer/pulls/42") printf '{"number": 42, "head": {"ref": "fix/x", "repo": {"full_name": "%s"}}}' "${FAKE_HEAD_REPO:-tvofi/heatpump_optimizer}" ;;
   *headRefOid*) echo "$FAKE_SHA" ;;
   *isDraft*) echo false ;;
-  *mergeStateStatus*) if [ -f "$FAKE_BLOCKED" ]; then rm -f "$FAKE_BLOCKED"; echo BLOCKED; else echo CLEAN; fi ;;
+  *mergeStateStatus*) echo "${FAKE_MSS:-CLEAN}" ;;
   *mergeCommit*) echo deadbeef ;;
   *title*) echo "a title" ;;
-  *length*) echo 0 ;;
-  *group_by*) echo "${FAKE_RED:-}" ;;
   *check-runs*) echo "" ;;
   "pr merge "*) [ "$FAKE_MERGE_FAIL" = 1 ] && exit 1; exit 0 ;;
   *) echo "fake gh: unexpected $*" >&2; exit 1 ;;
 esac
 G
   chmod +x "$T/bin2/gh"
+  # The merge stage's stand-in (HPO_CLASSIFY, read in merge_train.py): records its argv, answers
+  # WAIT (rc 3) for the first FAKE_CLS_WAITS polls, then by FAKE_CLS_END: 0 ready, 3 pending, 1 not ready.
+  printf '#!/bin/bash\necho "$*" > "$T_CLS.argv"; n=$(cat "$T_CLS" 2>/dev/null || echo 0); echo $((n+1)) > "$T_CLS"\nr="stage: merge"\n[ "$n" -lt "${FAKE_CLS_WAITS:-0}" ] && { echo "WAIT x $r pending cause: checks reds: none"; exit 3; }\ncase "${FAKE_CLS_END:-0}" in 0) echo "GREEN x $r ready cause: none reds: ${FAKE_CLS_REDS:-none}"; exit 0 ;; 3) echo "WAIT x $r pending cause: checks reds: none"; exit 3 ;; 2) echo "REFUSE ci: the check runs could not be read"; exit 2 ;; 4) echo "APPROVAL-OWED x $r pending cause: approval reds: none"; exit 4 ;; esac\necho "RED x $r not-ready cause: red-introduced reds: ${FAKE_CLS_REDS:-gate=introduced}"; exit 1\n' > "$T/cls.sh"
   flow() { # <merge fails 0|1> [verdict sha]: the whole script, offline
     : > "$T/gh2.log"; rm -f "$T/state2/posted" "$T/state2/postmerge.argv"
     if [ -n "${2:-}" ]; then printf '# Fix review: merge %s\n' "$2" > "$T/ev/VERDICT.md"
     else printf '# verdict\n' > "$T/ev/VERDICT.md"; fi
     HPO_STATE_DIR=$T/state2 PATH="$T/bin2:$PATH" FAKE_LOG2=$T/gh2.log FAKE_SHA=$msha \
-      FAKE_LOG=$T/check.log FAKE_BLOCKED=$T/blocked FAKE_COMMENTS=$T/comments FAKE_MERGE_FAIL=$1 FAKE_PM_RC=${FAKE_PM_RC:-0} bash "$mm/tools/audit/seat/merge_pr.sh" 42 "$msha" "$T/ev" app \
+      FAKE_LOG=$T/check.log FAKE_COMMENTS=$T/comments T_CLS=${T_CLS:-$T/cls.flow} HPO_CLASSIFY="bash $T/cls.sh" FAKE_MERGE_FAIL=$1 FAKE_PM_RC=${FAKE_PM_RC:-0} bash "$mm/tools/audit/seat/merge_pr.sh" 42 "$msha" "$T/ev" app \
       > "$T/flow.out" 2>&1
     echo $? > "$T/flow.rc"
   }
@@ -454,31 +455,50 @@ G
     && [ "$(grep -n '^merged ' "$T/flow.out" | cut -d: -f1)" -lt "$(grep -n '^OWED' "$T/flow.out" | cut -d: -f1)" ]
   if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   an owed post-merge step prints OWED after the merge line and fails the script"
   else fail=$((fail + 1)); echo "  FAIL an owed post-merge step prints OWED after the merge line and fails the script"; fi
-  # P436: a required red the train's classify reads WAIT is waited out, not "RED"; the gate
-  # that is still red (RED rc 1) refuses; no red at all never asks classify. The stub answers
-  # WAIT (rc 3) twice, then the rc in FAKE_CLS_END.
-  printf '#!/bin/bash\nn=$(cat "$T_CLS" 2>/dev/null || echo 0); echo $((n+1)) > "$T_CLS"\n[ "$n" -lt 2 ] && { echo "WAIT x"; exit 3; }\n[ "$FAKE_CLS_END" = 3 ] && { echo "WAIT x"; exit 3; }\n[ "$FAKE_CLS_END" = 0 ] && { echo "GREEN x"; exit 0; }\necho "RED x"; exit 1\n' > "$T/cls.sh"
-  clsflow() { # <end rc: 0 green|1 red> <red name or empty>
-    rm -f "$T/cls.n"; [ -n "$2" ] && : > "$T/blocked"
-    T_CLS=$T/cls.n FAKE_CLS_END=$1 FAKE_RED=$2 HPO_MERGE_CLASSIFY="bash $T/cls.sh" flow 0
+  # P436 and R11-INSTR-head-readiness part D: the merge stage decides. A pending answer is waited
+  # out, not "RED"; a not-ready one refuses on its own line; the stage is asked at every head.
+  clsflow() { # <end: 0 ready|1 not ready|3 pending> [WAIT polls first, default 2]
+    rm -f "$T/cls.n" "$T/cls.n.argv"
+    T_CLS=$T/cls.n FAKE_CLS_END=$1 FAKE_CLS_WAITS=${2:-2} flow 0
   }
-  clsflow 0 gate
+  clsflow 0
   [ "$(cat "$T/flow.rc")" = 0 ] && [ "$(cat "$T/cls.n")" = 3 ] && grep -q '^pr merge 42' "$T/gh2.log"
-  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   a gate red that classify reads WAIT, then GREEN, is waited out and merges"
-  else fail=$((fail + 1)); echo "  FAIL a gate red that classify reads WAIT, then GREEN, is waited out and merges ($(tail -1 "$T/flow.out"))"; fi
-  clsflow 1 gate
-  [ "$(cat "$T/flow.rc")" != 0 ] && grep -q '^RED: gate' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
-  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   null control: a gate red classify reads RED refuses RED and does not merge"
-  else fail=$((fail + 1)); echo "  FAIL null control: a gate red classify reads RED refuses RED and does not merge"; fi
-  HPO_MERGE_CLASSIFY_POLLS=4 clsflow 3 gate
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   a head the merge stage reads pending, then ready, is waited out and merges"
+  else fail=$((fail + 1)); echo "  FAIL a head the merge stage reads pending, then ready, is waited out and merges ($(tail -1 "$T/flow.out"))"; fi
+  clsflow 1
+  [ "$(cat "$T/flow.rc")" != 0 ] && grep -q '^NOT READY: RED x stage: merge not-ready cause: red-introduced' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   null control: a not-ready answer refuses NOT READY with its cause and does not merge"
+  else fail=$((fail + 1)); echo "  FAIL null control: a not-ready answer refuses NOT READY with its cause and does not merge"; fi
+  HPO_MERGE_CLASSIFY_POLLS=4 clsflow 3
   [ "$(cat "$T/flow.rc")" = 3 ] && [ "$(cat "$T/cls.n")" = 4 ] && grep -q '^WAIT-EXHAUSTED' "$T/flow.out" \
-    && ! grep -q '^RED' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
-  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   a classify that still reads WAIT after the last poll exits 3 WAIT-EXHAUSTED, never RED, and does not merge"
-  else fail=$((fail + 1)); echo "  FAIL a classify that still reads WAIT after the last poll exits 3 WAIT-EXHAUSTED, never RED, and does not merge ($(tail -1 "$T/flow.out"))"; fi
-  clsflow 1 ""
-  [ "$(cat "$T/flow.rc")" = 0 ] && [ ! -f "$T/cls.n" ]
-  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   null control: no red at the head never asks classify"
-  else fail=$((fail + 1)); echo "  FAIL null control: no red at the head never asks classify"; fi
+    && ! grep -q '^NOT READY' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   a stage still pending after the last poll exits 3 WAIT-EXHAUSTED, never NOT READY, and does not merge"
+  else fail=$((fail + 1)); echo "  FAIL a stage still pending after the last poll exits 3 WAIT-EXHAUSTED, never NOT READY, and does not merge ($(tail -1 "$T/flow.out"))"; fi
+  clsflow 0 0
+  [ "$(cat "$T/flow.rc")" = 0 ] && [ "$(cat "$T/cls.n")" = 1 ] \
+    && [ "$(cat "$T/cls.n.argv")" = "classify $msha --repo $R --pr 42 --stage merge" ]
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   the merge stage is asked once, at the head, with --stage merge, and a ready answer merges"
+  else fail=$((fail + 1)); echo "  FAIL the merge stage is asked once, at the head, with --stage merge ($(cat "$T/cls.n.argv" 2>&1))"; fi
+  # D merge_pr.sh (carry 4): UNSTABLE with only a non-required red printed proceeding, then exited 1
+  # "not clean" on the merge state; the stage's ready answer admits UNSTABLE.
+  FAKE_MSS=UNSTABLE FAKE_CLS_REDS=composed-proof=inherited clsflow 0 0
+  [ "$(cat "$T/flow.rc")" = 0 ] && grep -qxF "state UNSTABLE" "$T/flow.out" && grep -q '^READY: .*reds: composed-proof=inherited' "$T/flow.out" \
+    && grep -q '^pr merge 42' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   UNSTABLE with every red non-required (the stage ready, the red named with its class) merges"
+  else fail=$((fail + 1)); echo "  FAIL UNSTABLE with every red non-required merges ($(tail -1 "$T/flow.out"))"; fi
+  FAKE_MSS=UNSTABLE clsflow 1 0
+  [ "$(cat "$T/flow.rc")" = 1 ] && grep -q '^NOT READY' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   null control: UNSTABLE with a required introduced red exits 1 and does not merge"
+  else fail=$((fail + 1)); echo "  FAIL null control: UNSTABLE with a required introduced red exits 1 and does not merge"; fi
+  clsflow 2 0; r2=$(cat "$T/flow.rc"); m2=$(grep -c '^pr merge' "$T/gh2.log")
+  clsflow 4 0
+  [ "$r2" = 1 ] && [ "$m2" = 0 ] && [ "$(cat "$T/flow.rc")" = 1 ] && grep -q '^NOT READY: APPROVAL-OWED' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   an unreadable stage (REFUSE rc 2) and an owed approval (rc 4) refuse NOT READY, never merge"
+  else fail=$((fail + 1)); echo "  FAIL an unreadable stage (REFUSE rc 2) and an owed approval (rc 4) refuse NOT READY, never merge"; fi
+  FAKE_MSS=BLOCKED clsflow 0 0
+  [ "$(cat "$T/flow.rc")" = 1 ] && grep -qxF "not clean" "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   null control: a ready stage beside GitHub's BLOCKED still exits 1 not clean"
+  else fail=$((fail + 1)); echo "  FAIL null control: a ready stage beside GitHub's BLOCKED still exits 1 not clean"; fi
   rm -rf "$T"
   echo "merge_pr self-test: $((pass + fail)) checks, $fail failed"
   [ "$fail" = 0 ]
@@ -517,32 +537,25 @@ else
 fi
 sleep 45
 unstale_head "$S" || { echo "STALE: a re-run did not clear #$PR's head"; exit 1; }
-for i in $(seq 1 60); do n=$(gh api "repos/$R/commits/$S/check-runs?per_page=100" --jq '[.check_runs[] | select(.status!="completed")] | length'); [ "$n" = 0 ] && break; sleep 60; done
-red=$(gh api "repos/$R/commits/$S/check-runs?per_page=100" --jq '[.check_runs | group_by(.name)[] | sort_by(.started_at) | last | select(.conclusion=="failure" or .conclusion=="cancelled" or .conclusion=="timed_out") | .name] | join(",")')
-if [ -n "$red" ]; then
-  # mergeStateStatus already encodes the ruleset's REQUIRED contexts: UNSTABLE/CLEAN =
-  # only optional checks fail or are pending (e.g. the non-required CodeQL umbrella on
-  # frozen evidence alerts, #1769). Exit only when GitHub itself says BLOCKED/BEHIND/UNKNOWN.
-  mss=$(gh pr view $PR --json mergeStateStatus --jq .mergeStateStatus)
-  case "$mss" in
-    UNSTABLE|CLEAN|HAS_HOOKS) echo "OPTIONAL-RED, proceeding (mergeState=$mss): $red" ;;
-    *) # A deferral red is provisional (P436): merge_train.py classify, the one reader of
-       # whether a required red is red, answers WAIT while a run it names is unfinished.
-       for i in $(seq 1 ${HPO_MERGE_CLASSIFY_POLLS:-20}); do
-         cls=$(${HPO_MERGE_CLASSIFY:-python3 -I tools/audit/seat/merge_train.py} classify "$S" --repo $R --pr $PR 2>&1); crc=$?
-         [ "$crc" = 3 ] || break
-         echo "WAIT: $cls"; sleep 60
-       done
-       # classify still WAIT after the last poll: the red is provisional, not final. A distinct
-       # line and exit 3 (the train's WAIT), never RED, so a caller retries rather than reads a refusal.
-       [ "$crc" = 3 ] && { echo "WAIT-EXHAUSTED: classify still reads WAIT after ${HPO_MERGE_CLASSIFY_POLLS:-20} polls; the red is a deferral not yet decided: $red"; exit 3; }
-       [ "$crc" = 0 ] || { echo "RED: $red"; exit 1; }
-       echo "DEFERRAL RED CLEARED (classify GREEN): $red" ;;
-  esac
-fi
+# THE MERGE STAGE (R11-INSTR-head-readiness part D): head_ready's merge column through
+# `merge_train.py classify --stage merge`, the one reader of whether the head may merge
+# (HPO_CLASSIFY, read there, is the self-tests' stub). Ready proceeds -- UNSTABLE admitted
+# exactly when every red is non-required, which the answer names with its class; pending
+# waits (a provisional deferral red, P436, or a required context still running); anything
+# else exits 1 on the answer's own line, its cause (moved, conflict, red-*, unread) in it.
+for i in $(seq 1 ${HPO_MERGE_CLASSIFY_POLLS:-60}); do
+  cls=$(python3 -I tools/audit/seat/merge_train.py classify "$S" --repo $R --pr $PR --stage merge 2>&1); crc=$?
+  [ "$crc" = 3 ] || break
+  echo "WAIT: $cls"; sleep 60
+done
+# Still pending after the last poll: not a refusal. A distinct line and exit 3 (the train's
+# WAIT), never RED, so a caller retries rather than reads a refusal.
+[ "$crc" = 3 ] && { echo "WAIT-EXHAUSTED: classify --stage merge still reads WAIT after ${HPO_MERGE_CLASSIFY_POLLS:-60} polls: $cls"; exit 3; }
+[ "$crc" = 0 ] || { echo "NOT READY: $cls"; exit 1; }  # mut:stage
+echo "READY: $cls"
 sleep 10
 for j in 1 2 3 4 5 6; do st=$(gh pr view $PR --json mergeStateStatus --jq .mergeStateStatus); [ "$st" != UNKNOWN ] && break; sleep 20; done; echo "state $st"
-[ "$st" = CLEAN ] || [ "$st" = HAS_HOOKS ] || { echo "not clean"; exit 1; }
+case "$st" in CLEAN|HAS_HOOKS|UNSTABLE) ;; *) echo "not clean"; exit 1 ;; esac  # mut:unstable
 gh pr view $PR --json title --jq .title | if test -f tools/audit/preflight.sh; then bash tools/audit/preflight.sh "$@" 2>&1; else bash tools/pr/preflight.sh "$@" 2>&1; fi| tail -1
 gh pr merge $PR --merge --match-head-commit $S || exit 1  # mut:merge
 sleep 8; echo "merged $(gh pr view $PR --json mergeCommit --jq .mergeCommit.oid)"
diff --git a/tools/audit/seat/merge_train.py b/tools/audit/seat/merge_train.py
index db22c2019a..df7c85d122 100644
--- a/tools/audit/seat/merge_train.py
+++ b/tools/audit/seat/merge_train.py
@@ -273,6 +273,20 @@ merge bot PRs automatically"; run and batch):
 
 from __future__ import annotations
 
+import os
+import sys
+
+if __name__ == "__main__" and sys.argv[1:2] == ["classify"] and os.environ.get("HPO_CLASSIFY"):
+    # THE classify hook (R11-INSTR-head-readiness, design section 2 A): every caller
+    # (bus.sh, cloud_relay.sh, merge_pr.sh, ci-watch.sh, review_packet.py) runs this
+    # file, so one variable replaces the command for all of them, a caller's own
+    # environment never the one that misses it. Read before the imports below, so a
+    # stubbed call costs an interpreter start and not this module's load.
+    import shlex
+    _hook = shlex.split(os.environ["HPO_CLASSIFY"])
+    _env = {k: v for k, v in os.environ.items() if k != "HPO_CLASSIFY"}
+    os.execvpe(_hook[0], [*_hook, *sys.argv[1:]], _env)
+
 import argparse
 import ast
 import contextlib
@@ -281,11 +295,9 @@ import fcntl
 import functools
 import io
 import json
-import os
 import re
 import signal
 import subprocess
-import sys
 import tempfile
 import time
 from pathlib import Path
@@ -4406,6 +4418,18 @@ class Train:
             raise Stop("proof", f"could not read {RULESET}'s required contexts; no proof is judged against a guessed list")
         return names
 
+    def fetch_head(self, pr: int, h: str) -> None:
+        """<h>, the head of <pr>, fetched into this clone, checked: the train's
+        admission and queue_pre_flight.py's `entry` read it locally, and a head
+        just pushed, or a fork's (only under refs/pull/<pr>/head), is absent
+        until fetched, which a merge-base read misreports as `PARK files`
+        (R11-INSTR-head-readiness part D). A Stop when neither fetch lands it."""
+        if not self.run(["git", "fetch", "-q", "origin", h])[0]:
+            return
+        code, out = self.run(["git", "fetch", "-q", "origin", f"refs/pull/{pr}/head"])
+        if code or self.run(["git", "cat-file", "-e", f"{h}^{{commit}}"])[0]:
+            raise Stop("head", f"could not fetch #{pr}'s head {h[:12]} from origin: {out.strip()[-160:]}")
+
     def admit(self, item: dict, base: str, graders: list[str], mf, head_req: list[str]) -> dict:
         """The pull request as a batch entry: its head, its own files, and the
         merge_fastpath classes that route it serial (empty: it joins the batch).
@@ -4425,7 +4449,7 @@ class Train:
         # turn, once the batch's own merges moved main, is the App push. A head
         # still containing main then is refused there, as before.
         bot = self.bot_tip(h)
-        self.run(["git", "fetch", "-q", "origin", h])
+        self.fetch_head(pr, h)
         files = self.git("diff", "--no-renames", "--name-only", self.git("merge-base", base, h), h).split()
         measured = self.structure_measured(pr, h, base, files)
         route = sorted({c for f in files if (c := mf.file_class(f, graders, measured))} | ({BOT_ROUTE} if bot else set()))
@@ -8319,9 +8343,18 @@ def _gate_reader_barrier_self_test(check) -> None:
           and rollup_red_after_pass([stamped("gate", "SUCCESS", G2), stamped("gate", "FAILURE", G1),
                                      stamped("other", "FAILURE", "2026-11-12T12:00:00Z")], "gate") is False
           and rollup_red_after_pass([stamped("gate", "SUCCESS", ""), stamped("gate", "FAILURE", G2)], "gate") is False)
+    import inspect
+    check("R11-INSTR-head-readiness part D: Train.admit and queue_pre_flight.py's entry fetch the head through "
+          "the one checked Train.fetch_head, never an unchecked fetch of their own",
+          "self.fetch_head(pr, h)" in inspect.getsource(Train.admit)
+          and '"fetch", "-q", "origin", h])' not in inspect.getsource(Train.admit)
+          and "self.t.fetch_head(pr, h)" in (ROOT / "tools/audit/seat/queue_pre_flight.py").read_text())
     sh = (ROOT / "tools/audit/seat/merge_pr.sh").read_text()
-    check("P436 barrier: merge_pr.sh's raw latest-check red read is followed by a classify WAIT-wait before RED",
-          sh.index('conclusion=="failure"') < sh.index("merge_train.py} classify") < sh.index('echo "RED: $red"'))
+    check("P436 barrier (R11-INSTR-head-readiness part D): merge_pr.sh reads no check run of its own; its one "
+          "decision is the merge stage's classify, whose WAIT-wait precedes NOT READY",
+          "check-runs" not in sh.split("[ \"${1:-}\" = --self-test ]")[-1]
+          and sh.index("merge_train.py classify \"$S\"") < sh.index('[ "$crc" = 3 ] && { echo "WAIT-EXHAUSTED')
+          < sh.index('echo "NOT READY: $cls"') and "--stage merge" in sh)
 
 
 def _rollup_draft_self_test(check) -> None:
@@ -12462,6 +12495,8 @@ def _parser() -> argparse.ArgumentParser:
                    help="a stamp's queue: the record pull requests every other queue holds HELD-FOR-STAMP "
                         "join it, so they merge in one batch before the tag (carry 15)")
     ad = sub.add_parser("add", parents=[common, train_opts],
+                        usage="merge_train.py add <pr> <verdict> [options] [-- train.sh flags]; <verdict> is owed "
+                              "except by --remove, and by --front on a spooled entry",
                         help="load one verdicted pull request into the state dir's live train (its next "
                              "batch), or start that train; the train.sh flags follow `--`")
     ad.add_argument("pr", type=int)
diff --git a/tools/audit/seat/queue_pre_flight.py b/tools/audit/seat/queue_pre_flight.py
index c92234067d..5d0897090d 100644
--- a/tools/audit/seat/queue_pre_flight.py
+++ b/tools/audit/seat/queue_pre_flight.py
@@ -144,6 +144,10 @@ class PreFlight:
             o = self.t.run(["bash", mt.tool("app_approve"), "--carry", v, h])[1]
             if "CARRY: yes" not in o:
                 return "PARK", "carry", (o.strip().splitlines() or ["(no output)"])[-1][:200]
+        try:  # the train's own checked fetch: a head absent here is not a missing merge base
+            self.t.fetch_head(pr, h)
+        except mt.Stop as s:
+            return "PARK", s.step, s.why
         code, base = self.t.run(["git", "merge-base", "origin/main", h])
         if code or not mt.is_sha(base.strip()):
             return "PARK", "files", "git merge-base failed: " + base.strip()[-160:]
@@ -323,10 +327,15 @@ def _self_test() -> int:
             if "--carry" in a:
                 return 0, world.get("carry", "CARRY: yes only automatic merges")
             if argv[:2] == ["git", "fetch"]:
+                if world.get("origin_lacks") or (world.get("sha_unadvertised") and "refs/pull/" not in a):
+                    return 128, "fatal: couldn't find remote ref"
+                world["fetched"] = True
                 return 0, ""
             if "--is-ancestor" in argv:  # Train.freeable's P184 read: is the holder's HEAD inside origin/<br>
                 return (0 if world.get("behind") else 1), ""
             if "merge-base" in argv:
+                if world.get("absent") and not world.get("fetched"):  # the head is not in this clone yet
+                    return 128, f"fatal: Not a valid commit name {argv[-1]}"
                 if world.get("no_base"):
                     return 1, "fatal: no merge base"
                 return 0, "e" * 40
@@ -399,6 +408,18 @@ def _self_test() -> int:
 
     check("null control: an open, verdicted, rowed, non-policy entry passes",
           go() == ("PASS", "", ""))
+    _w = {"absent": True}
+    check("D pre-flight: a head absent from this clone and present at origin is fetched first and passes "
+          "(it read `PARK files`, a missing merge base, unfetched)", go(_w) == ("PASS", "", "") and _w.get("fetched"))
+    _w = {"absent": True, "sha_unadvertised": True}
+    _plain = {}
+    check("D pre-flight: a head origin serves only under refs/pull/<pr>/head (a fork's) is fetched there and "
+          "passes; null: a head the sha fetch lands reads no pull ref at all",
+          go(_w) == ("PASS", "", "") and any("refs/pull/7/head" in c for c in _w["calls"])
+          and go(_plain) == ("PASS", "", "") and not any("refs/pull/" in c for c in _plain["calls"]))
+    _w = {"absent": True, "origin_lacks": True}
+    check("D pre-flight null: a head absent at origin too still parks, on the head it could not fetch",
+          go(_w)[:2] == ("PARK", "head") and "could not fetch #7's head" in go(_w)[2])
     check("a verdict that is not 40-hex is a FAIL, the train's queue wording",
           go(verdict="xyz") == ("FAIL", "queue", "verdict 'xyz' is not a 40-hex sha"))
     check("a pull request that is not open is a FAIL",
diff --git a/tools/audit/seat/review_packet.py b/tools/audit/seat/review_packet.py
index 7e9e3ed69f..759f465b74 100644
--- a/tools/audit/seat/review_packet.py
+++ b/tools/audit/seat/review_packet.py
@@ -208,13 +208,15 @@ def required_reading(pr: int, head: str) -> tuple[str, str]:
     red, or one beside a re-running unit, it reads WAIT) and of K15 (d)'s raise
     exception (P345). The packet's own latest-run-per-name digest never decides
     alone: bus.sh dispatches on this same answer, and the two disagreeing is
-    #3379's deadlock. A verdict whose word does not match its rc, a line naming
-    another head, or a classifier that cannot run is ("RED", why): fail closed.
-    HPO_PACKET_CLASSIFY replaces the command (the self-test's stub)."""
-    cmd = shlex.split(os.environ.get("HPO_PACKET_CLASSIFY", "")) or [
-        sys.executable, str(ROOT / "tools/audit/seat/merge_train.py")]
+    #3379's deadlock. Asked at head_ready's review stage (R11-INSTR-head-readiness
+    part C), the line bus.sh's dispatch mints on, so a hand-fired reviewer meets
+    the same answer (`stage_refusal`). A verdict whose word does not match its
+    rc, a line naming another head, or a classifier that cannot run is
+    ("RED", why): fail closed. HPO_CLASSIFY, read in merge_train.py, replaces
+    the command for every caller (the self-test's stub)."""
     try:
-        r = subprocess.run([*cmd, "classify", head, "--repo", REPO, "--pr", str(pr)],
+        r = subprocess.run([sys.executable, "-I", str(ROOT / "tools/audit/seat/merge_train.py"), "classify", head,
+                            "--repo", REPO, "--pr", str(pr), "--stage", "review"],
                            capture_output=True, text=True)
     except OSError as e:
         return "RED", f"classify could not run: {e}"
@@ -226,6 +228,32 @@ def required_reading(pr: int, head: str) -> tuple[str, str]:
     return "RED", f"classify unreadable (rc {r.returncode}): {last[:200]}"
 
 
+#: The suffix `classify --stage` appends (head_ready.Answer.suffix).
+STAGE_LINE = re.compile(r"\bstage: (\w+) (ready|pending|not-ready) cause: (\S+) reds: (.*)$")
+#: `required_reading`'s own fail-closed lines: no classify answer was read.
+CLASSIFY_UNREAD = ("classify unreadable", "classify could not run")
+
+
+def stage_refusal(read: "tuple[str, str] | None", head: str) -> "str | None":
+    """The packet's first refusal from `required_reading`'s line at the review
+    stage: pending names what it waits on, not ready its cause and classed reds,
+    an unread classifier fails closed. None when ready, or for a read with no
+    stage suffix (a facts dict built before the stage was asked)."""
+    if read is None:
+        return None
+    word, why = read
+    if why.startswith(CLASSIFY_UNREAD):
+        return f"head-ready: not ready at stage review: unread: {why}"
+    m = STAGE_LINE.search(why)
+    if not m or m.group(2) == "ready":
+        return None
+    tail = " (head_ready's review column, the answer bus.sh's dispatch mints on: re-render once it reads ready)"
+    if m.group(2) == "pending":
+        waits = why.removeprefix("pending: ").split(" red: ", 1)[0] if why.startswith("pending: ") else "none"
+        return f"head-ready: pending at stage review on {head}, waits on: {waits}" + tail
+    return f"head-ready: not ready at stage review on {head}: {m.group(3)}, reds: {m.group(4)}" + tail
+
+
 def introduced_reading(head: str, base: str, read=None, git_read=None) -> tuple[list[str], str]:
     """(INTRODUCED step names, how read) of the head's instrument-self-tests job,
     scoped by the diff <base>...<head> (merge_train.selftest_unreached, CI-4), by
@@ -274,16 +302,19 @@ def introduced_reading(head: str, base: str, read=None, git_read=None) -> tuple[
     return names, how
 
 
-def ci_facts(pr: int, head: str, base: str, read=None, git_read=None, state: Path | None = None) -> dict:
-    """gather's check-run keys at <head>: the gate digest, classify's reading of
-    a required red, and the INTRODUCED reading scoped by <base>; `read` replaces gh.
+def ci_facts(pr: int, head: str, base: str, read=None, git_read=None, state: Path | None = None,
+             classify=None) -> dict:
+    """gather's check-run keys at <head>: the gate digest, classify's review-stage
+    answer (asked at every head: a pending or moved head has no red to prompt
+    it), and the INTRODUCED reading scoped by <base>; `read` replaces gh and
+    `classify` `required_reading`.
     With <state> (gather's `unread_state()`), the INTRODUCED read's consecutive
     unread count on <pr> (unread.tally), which `build` reads; without it, none,
     and an unreadable read refuses at once."""
     read = read or gh
     gate = gate_digest(read(f"repos/{REPO}/commits/{head}/check-runs?per_page=100").get("check_runs", []))
     intro = introduced_reading(head, base, read, git_read)
-    facts = {"gate": gate, "required_read": required_reading(pr, head) if set(gate[2]) & set(REQUIRED) else None,
+    facts = {"gate": gate, "required_read": (classify or required_reading)(pr, head),
              "introduced": intro}
     if state is not None:
         facts["introduced_unread"] = unread.tally(state, f"introduced-red:{pr}", intro[1].startswith("unreadable"))
@@ -379,15 +410,28 @@ def landed_cites(body: str) -> list[tuple[int, str]]:
     return out
 
 
-def unlanded_carries(cites: list[tuple[int, str]], carries_at, on_roster) -> list[str]:
+def is_commit(rev: str) -> bool:
+    """Whether <rev> names a commit in this clone: review_carry.resolve_commit's own test."""
+    import review_carry
+    try:
+        review_carry.resolve_commit(str(repo()), rev)
+    except review_carry.Undecidable:
+        return False
+    return True
+
+
+def unlanded_carries(cites: list[tuple[int, str]], carries_at, on_roster, commit=lambda sha: True) -> list[str]:
     """Each cited carry that is not on the roster ref at its cited sha (L5).
     `on_roster(sha)`: the sha is on the roster ref; `carries_at(sha)`: how many
     carries the group's roster entry holds there (0 when it cannot be read). Both
     must hold: a sha off the ref cites a commit the round never took, and a sha
-    on it can predate the carry."""
+    on it can predate the carry. An id `commit(id)` (is_commit) does not resolve
+    is that carry's own line, never an ancestry read raising for the packet."""
     out = []
     for n, sha in cites:
-        if not on_roster(sha):
+        if not commit(sha):
+            out.append(f"carry-landed: unlanded: {sha} is not a commit (carry {n} is cited as landed at it)")
+        elif not on_roster(sha):
             out.append(f"carry-landed: carry {n} is cited as landed at {sha}, which is not on the roster ref")
         elif carries_at(sha) < n:
             out.append(f"carry-landed: carry {n} is cited as landed at {sha}, whose roster entry holds {carries_at(sha)}")
@@ -756,7 +800,7 @@ def build(facts: dict) -> tuple[list[str], list[str], str]:
             owed_adv.append(
                 f"required-{word.lower()}: required context `{n}` reads concluded failure at {head} in the "
                 f"digest, but merge_train.py classify --pr reads {word} ({why}): classify decides, as "
-                "bus.sh's dispatch does, and a pending check never refuses")
+                "bus.sh's dispatch does: a pending answer refuses only as the head-ready line")
         else:
             refusals.append(f"required-red: required context `{n}` concluded failure at {head}"
                             + (f" (merge_train.py classify --pr reads {word} {why})" if why else ""))
@@ -777,6 +821,8 @@ def build(facts: dict) -> tuple[list[str], list[str], str]:
     refusals += facts.get("unlanded", [])
     if facts.get("handoff"):
         refusals.append(f"handoff-not-applied: {facts['handoff']}")
+    staged = stage_refusal(facts.get("required_read"), head)
+    refusals = ([staged] if staged else []) + refusals
     advisories = [a for a in facts.get("advisories", [])] + owed_adv + intro_adv
     parts = [
         f"# Review packet #{facts['pr']}",
@@ -829,12 +875,12 @@ def gather(a) -> dict:
     handoff, snap_adv = handoff_not_applied(
         branch, head, origin_handoff_tip, is_ancestor, body, rr.removeprefix("origin/handoff/") if rr else None,
         lambda sha, tip: git("rev-list", "--count", f"{sha}..{tip}").strip())
-    unlanded: list[str] = []
+    unlanded, roster_adv = [], []
     cites = landed_cites(body)
     if cites:  # no roster read at all for a body that cites no landed carry
         rref = fetch_roster_ref(None)
         on_roster, carries_at = roster_carry_reader(handoff_topics(branch), rref)
-        unlanded = unlanded_carries(cites, carries_at, on_roster)
+        unlanded, roster_adv = landed_reading(cites, carries_at, on_roster)
     ci = ci_facts(a.pr, head, base, state=unread_state())
     gate = ci["gate"]
     crc, cout = tool([sys.executable, "-I", "tools/audit/carry_audit.py", "check", "--body", "{BODY}"], body)
@@ -845,6 +891,7 @@ def gather(a) -> dict:
     host = [w for w in [ref_privacy.body_refusal(body, ident)] if w]
     host += ref_privacy.content_refusals(ref_privacy.added_lines(base, head, repo()), ident)
     open_prs, boarded = hot_prs(touched)
+    hot, hot_adv = hot_reading(hot_file_refusals(touched, open_prs, boarded or set(), a.pr), boarded)
     return {
         "pr": a.pr, "head": head, "base": base, "body": body, **ci,
         "branch": branch, "unlanded": unlanded, "head_named": named,
@@ -852,10 +899,7 @@ def gather(a) -> dict:
         "pr_head": (pr.get("head") or {}).get("sha"),
         "structure": None if a.no_structure else structure_at_merge(main, head),
         "red_unanswered": red_unanswered, "host": host, "handoff": handoff,
-        "hot": hot_file_refusals(touched, open_prs, boarded, a.pr),
-        "advisories": ([] if os.environ.get("HPO_BUS_TRAIN_STATE") or not open_prs
-                       else ["hot-file: HPO_BUS_TRAIN_STATE is unset, so every merge verdict reads unboarded"])
-        + ([snap_adv] if snap_adv else []),
+        "hot": hot, "advisories": hot_adv + roster_adv + ([snap_adv] if snap_adv else []),
         "harness_label": label,
         "harness_base": run_harness(data, base, a.harness_arg) if data else "not run",
         "harness_head": run_harness(data, head, a.harness_arg) if data else "not run",
@@ -873,7 +917,7 @@ def scope_facts(pr: int, rh: str | None, base: str, head: str, read_verdict=None
             "diff": git("diff", rh, head) if delta else git("diff", f"{base}...{head}")}
 
 
-def hot_prs(touched: set[str]) -> tuple[list[dict], set[int]]:
+def hot_prs(touched: set[str]) -> "tuple[list[dict], set[int] | None]":
     """(open pull requests, boarded numbers) the hot-file rule reads; no read
     at all when the diff touches no hot file."""
     open_prs: list[dict] = []
@@ -911,19 +955,43 @@ def handoff(a) -> int:
     open_prs, boarded = hot_prs(touched)
     anc = lambda sha: subprocess.run(  # noqa: E731
         ["git", "merge-base", "--is-ancestor", sha, head], cwd=repo(), capture_output=True).returncode == 0
-    refusals = handoff_refusals(structure_at_merge(a.main, head),
-                                handoff_hot(touched, open_prs, boarded, a.topic, anc), unnamed,
-                                unlanded_carries(landed_cites(body), *reversed(roster_carry_reader([a.topic], ref))), base)
+    hot, hot_adv = hot_reading(handoff_hot(touched, open_prs, boarded or set(), a.topic, anc), boarded)
+    unlanded, roster_adv = landed_reading(landed_cites(body), *reversed(roster_carry_reader([a.topic], ref)))
+    refusals = handoff_refusals(structure_at_merge(a.main, head), hot, unnamed, unlanded, base)
+    for x in hot_adv + roster_adv:
+        print(f"review_packet: ADVISORY {x}", file=sys.stderr)
     for x in refusals:
         print(f"review_packet: REFUSE {x}", file=sys.stderr)
     print(f"review-packet handoff: {gid or 'no group'} at {head[:12]}, {live} live, {carries if isinstance(carries, int) else len(carries)} dispatched carries, {len(refusals)} refused")
     return 1 if refusals else 0
 
 
-def train_boarded() -> set[int]:
+def hot_reading(lines: list[str], boarded: "set[int] | None") -> tuple[list[str], list[str]]:
+    """(refusals, advisories) of the hot-file rule's lines: with the boarded
+    fact unread (`train_boarded` None, a cloud seat's unset train state) a
+    shared hot file is an advisory, never a refusal read off an empty train;
+    an `own-pr` note refuses either way."""
+    if boarded is not None:
+        return lines, []
+    return ([x for x in lines if x.startswith("own-pr:")],
+            [f"hot-file: unread: HPO_BUS_TRAIN_STATE is unset, so whether this merge verdict is boarded is unread: {x}"
+             for x in lines if not x.startswith("own-pr:")])
+
+
+def landed_reading(cites, carries_at, on_roster) -> tuple[list[str], list[str]]:
+    """(refusals, advisories) of the landed-carry rule: a roster ref that is not
+    an object here leaves every cite unread, an advisory, not the packet UNAVAILABLE."""
+    try:
+        return unlanded_carries(cites, carries_at, on_roster, is_commit), []
+    except Unavailable as e:
+        return [], [f"carry-landed: unread: the roster ref is not readable here: {e}"]
+
+
+def train_boarded() -> "set[int] | None":
+    """The pull requests boarded on the train; None (unread) when HPO_BUS_TRAIN_STATE is unset."""
     state = os.environ.get("HPO_BUS_TRAIN_STATE")
     if not state:
-        return set()
+        return None
     import merge_train
     st = Path(state)
     spooled, _ = merge_train.spool_read(st)
@@ -1060,8 +1128,8 @@ def _self_test() -> int:
     with tempfile.TemporaryDirectory() as d:
         stub = Path(d) / "classify.sh"
         stub.write_text('echo "$*" > "$(dirname "$0")/argv"; echo "${PK_OUT:-}"; exit "${PK_RC:-1}"\n')
-        saved = os.environ.get("HPO_PACKET_CLASSIFY")
-        os.environ["HPO_PACKET_CLASSIFY"] = f"bash {stub}"
+        saved = os.environ.get("HPO_CLASSIFY")
+        os.environ["HPO_CLASSIFY"] = f"bash {stub}"
         try:
             os.environ.update(PK_OUT=f"APPROVAL-OWED {H} 1 budget raise(s): why", PK_RC="4")
             got = required_reading(7, H)
@@ -1079,13 +1147,13 @@ def _self_test() -> int:
         finally:
             os.environ.pop("PK_OUT", None), os.environ.pop("PK_RC", None)
             if saved is None:
-                os.environ.pop("HPO_PACKET_CLASSIFY", None)
+                os.environ.pop("HPO_CLASSIFY", None)
             else:
-                os.environ["HPO_PACKET_CLASSIFY"] = saved
+                os.environ["HPO_CLASSIFY"] = saved
     check("P345: the reason is classify --pr's own APPROVAL-OWED line at rc 4, asked with the pull "
           "request; RED (rc 1), a line naming another head, and the line at any rc but 4 are RED (null controls)",
           got == ("APPROVAL-OWED", "1 budget raise(s): why") and argv[:2] == ["classify", H]
-          and argv[-2:] == ["--pr", "7"] and red_line == ("RED", "pending: none red: gate")
+          and argv[-4:] == ["--pr", "7", "--stage", "review"] and red_line == ("RED", "pending: none red: gate")
           and other[0] == "RED" and wrong_rc[0] == "RED")
     check("#3379: classify's WAIT line at rc 3 is WAIT; a REFUSE at rc 2 (unread) fails closed as RED, naming it",
           wait_line == ("WAIT", "pending: budget-raise-gate red: none")
@@ -1654,20 +1722,96 @@ def _self_test() -> int:
         check("l3.tally: one key's consecutive unread count, reset by a read, keys apart; "
               "an unreadable state file restarts at this result",
               got == [1, 2, 1, 3, 0, 1] and l3.tally(st, "k", True) == 1)
+    READY_READ = ("GREEN", "pending: none red: none stage: review ready cause: none reds: none")
+    asks: list = []
+
+    def asked(pr, head):  # classify's stand-in: records the ask, answers ready
+        asks.append((pr, head))
+        return READY_READ
     with tempfile.TemporaryDirectory() as d:
         st = Path(d) / "unread.json"
         bad = reader(hs, broken=("/jobs/1",))[0]
-        counts = [ci_facts(7, H, B, bad, census, state=st).get("introduced_unread") for _ in range(2)]
-        counts.append(ci_facts(8, H, B, bad, census, state=st).get("introduced_unread"))
-        counts.append(ci_facts(7, H, B, reader(hs)[0], census, state=st).get("introduced_unread"))
-        counts.append(ci_facts(7, H, B, bad, census, state=st).get("introduced_unread"))
+        counts = [ci_facts(7, H, B, bad, census, state=st, classify=asked).get("introduced_unread") for _ in range(2)]
+        counts.append(ci_facts(8, H, B, bad, census, state=st, classify=asked).get("introduced_unread"))
+        counts.append(ci_facts(7, H, B, reader(hs)[0], census, state=st, classify=asked).get("introduced_unread"))
+        counts.append(ci_facts(7, H, B, bad, census, state=st, classify=asked).get("introduced_unread"))
         check("L3: ci_facts counts one pull request's consecutive unread reads; another PR is apart; a read resets",
               counts == [1, 2, 1, 0, 1])
-    facts = ci_facts(7, H, B, reader(hs)[0], census)
-    check("gather's ci_facts carries the INTRODUCED reading build refuses (M9: its wiring)",
-          facts["introduced"][0] == ["census"] and facts["required_read"] is None
+    asks.clear()
+    facts = ci_facts(7, H, B, reader(hs)[0], census, classify=asked)
+    check("gather's ci_facts carries the INTRODUCED reading build refuses (M9: its wiring), and asks classify "
+          "the review stage at every head, a head with no required red included (part C)",
+          facts["introduced"][0] == ["census"] and facts["required_read"] == READY_READ and asks == [(7, H)]
           and refused("introduced-red", introduced=facts["introduced"]))
-
+    # R11-INSTR-head-readiness part C: the hand-fired reviewer meets head_ready's review answer
+    # as the packet's first refusal; the carry and hot-file reads refuse their own line, not the packet.
+    pend = ("WAIT", f"pending: tests / fast red: none stage: review pending cause: checks reds: none")
+    intro = ("RED", "pending: none red: gate stage: review not-ready cause: red-introduced reds: gate=introduced")
+    r_p, _, _ = build({**clean, "required_read": pend})
+    r_n, _, _ = build({**clean, "gate": gate_digest(redgate), "required_read": intro})
+    check("C packet: a head pending at the review stage refuses first, naming what it waits on; one not ready "
+          "refuses first with its cause and classed reds",
+          r_p[:1] == [r_p[0]] and r_p[0].startswith(f"head-ready: pending at stage review on {H}, waits on: tests / fast")
+          and r_n[0].startswith(f"head-ready: not ready at stage review on {H}: red-introduced, reds: gate=introduced"))
+    check("C packet null: a ready answer, and a read with no stage suffix (a facts dict built before the "
+          "stage was asked), add no head-ready refusal; an unread classifier fails closed",
+          build({**clean, "required_read": READY_READ})[0] == []
+          and not any(x.startswith("head-ready") for x in build({**clean, "required_read": ("WAIT", "pending: gate red: none")})[0])
+          and (stage_refusal(("RED", "classify unreadable (rc 2): REFUSE ci"), H) or "").startswith("head-ready: not ready at stage review: unread"))
+    domain = [(ans, cause, reds, waits) for ans in ("ready", "pending", "not-ready")
+              for cause in ("none", "checks", "approval", "moved", "conflict", "red-introduced", "red-inherited", "unread")
+              for reds in ("none", "tests / fast gate=introduced", "a=inherited b / c=unread")
+              for waits in ("none", "tests / lint (3.14) gate")]
+    wrong = [d for d in domain for got in [stage_refusal(
+        ({"ready": "GREEN", "pending": "WAIT"}.get(d[0], "RED"),
+         f"pending: {d[3]} red: x stage: review {d[0]} cause: {d[1]} reds: {d[2]}"), H)]
+        if (got is None) != (d[0] == "ready")
+        or (d[0] == "pending" and f"waits on: {d[3]} (" not in got)
+        or (d[0] == "not-ready" and f": {d[1]}, reds: {d[2]} (" not in got)]
+    check(f"C packet domain: every (answer, cause, reds, waits) of the stage suffix, {len(domain)} lines, names with "
+          "spaces included, refuses exactly when not ready, naming its waits or its cause and reds",
+          len(domain) == 144 and wrong == [])
+    real = git("rev-parse", "HEAD").strip()
+    try:
+        is_ancestor("deadbee0", "HEAD")
+        base_raised = False
+    except Unavailable:
+        base_raised = True
+    got_nc, adv_nc = landed_reading([(3, "deadbee0"), (2, real)], lambda sha: 9, lambda sha: is_ancestor(sha, "HEAD"))
+    check("C carry: a landed citation at an id that is not a commit (deadbee0) is that carry's own "
+          "`unlanded: <id> is not a commit` line, where the ancestry read raises for the whole packet; "
+          "null: a real commit beside it is read on, and `R11-CARRY-3` is no commit either",
+          base_raised and got_nc == ["carry-landed: unlanded: deadbee0 is not a commit (carry 3 is cited as landed at it)"]
+          and adv_nc == [] and not is_commit("R11-CARRY-3") and is_commit(real))
+    got_off, _ = landed_reading([(2, real)], lambda sha: 9, lambda sha: False)
+    got_un, adv_un = landed_reading([(2, real)], lambda sha: 9, lambda sha: is_ancestor(sha, "0" * 40))
+    check("C carry: a roster ref that is not an object leaves the cite unread, an advisory; null: a commit "
+          "off a readable roster ref still refuses",
+          got_un == [] and len(adv_un) == 1 and adv_un[0].startswith("carry-landed: unread:")
+          and len(got_off) == 1 and "not on the roster ref" in got_off[0])
+    held = [{"number": 9, "head": "c" * 40, "files": [HOT_FILES[0]], "merge_verdict_head": "c" * 40}]
+    lines = hot_file_refusals({HOT_FILES[0]}, held, set(), 7)
+    check("C hot-file: with the train state unset (boarded unread) a shared hot file is an advisory, not a "
+          "refusal; null: a read train that does not board it refuses",
+          hot_reading(lines, None)[0] == [] and len(hot_reading(lines, None)[1]) == 1
+          and hot_reading(lines, None)[1][0].startswith("hot-file: unread:")
+          and hot_reading(lines, set()) == (lines, []) and len(lines) == 1
+          and hot_reading(lines + ["own-pr: ambiguous, #1 and #2 both qualify"], None)[0] == ["own-pr: ambiguous, #1 and #2 both qualify"])
+
+    import inspect
+    saved_ts = os.environ.pop("HPO_BUS_TRAIN_STATE", None)
+    try:
+        unset_boarded = train_boarded()
+    finally:
+        if saved_ts is not None:
+            os.environ["HPO_BUS_TRAIN_STATE"] = saved_ts
+    g_src, h_src = inspect.getsource(gather), inspect.getsource(handoff)
+    check("C wiring: gather and handoff read the landed carries and the hot files through landed_reading and "
+          "hot_reading, and an unset train state is an unread boarded fact (None), not an empty train",
+          unset_boarded is None and "landed_reading(cites, carries_at, on_roster)" in g_src
+          and "unlanded, roster_adv = [], []" in g_src
+          and "hot_reading(hot_file_refusals(" in g_src and "landed_reading(landed_cites(body)" in h_src
+          and "hot_reading(handoff_hot(" in h_src)
     print(f"review_packet self-test: {passed + failed} checks, {failed} failed")
     return 1 if failed else 0
 
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 22b66e09eb..0d93cd532f 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -10177,6 +10177,7 @@
     "tools/audit/seat/merge_train.py",
     "tools/audit/seat/proof_watch.py",
     "tools/audit/seat/ref_privacy.py",
+    "tools/audit/seat/review_carry.py",
     "tools/audit/seat/review_packet.py",
     "tools/audit/seat/roster_lib.py",
     "tools/audit/seat/topic_grammar.py",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
