# Review packet #4063
head: 2b14a32de4accfe296e647f0700cbe9eb01a9ab7
base: a5ce51741d5acbdb578cc77242b1d65a3e17c617

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144581167871 success
arch-score / arch-score id=144589901146 in_progress
budget-raise-gate / budget-raise-gate id=144589901204 in_progress
cancel-superseded id=144589087309 success
codeql id=144589904038 skipped
codeql / Analyze (actions) id=144580140029 success
codeql / Analyze (javascript-typescript) id=144580140405 success
codeql / Analyze (python) id=144580140129 success
gate id=144582718224 failure
governance id=144589903699 skipped
governance / env-matrix id=144580139705 success
governance / instrument-self-tests id=144580140642 in_progress
governance / policy-docs id=144580140032 success
governance / record id=144580142519 skipped
governance / wave-script id=144580140533 success
hassfest id=144589904412 skipped
hassfest / hassfest id=144580139927 success
kernel-points id=144589903818 skipped
pr-contract id=144582719329 skipped
prelude id=144589087751 success
sweep-self id=144583523613 skipped
tests id=144589903932 skipped
tests / arch-instrument id=144581527478 success
tests / briefs id=144580139876 success
tests / browser id=144581527595 success
tests / claims-autofix id=144589352543 skipped
tests / closure-scope id=144580139904 success
tests / closures id=144581527563 in_progress
tests / coverage id=144581527556 success
tests / coverage-ratchet id=144582648942 success
tests / fast (3.14, 1/4) id=144581527545 success
tests / fast (3.14, 2/4) id=144581527610 success
tests / fast (3.14, 3/4) id=144581527647 success
tests / fast (3.14, 4/4) id=144581527805 success
tests / graders-head-copy id=144582648779 success
tests / lane-proofs id=144589349285 success
tests / mutation id=144580139814 success
tests / mutation-autofix id=144581281542 skipped
tests / mutation-pins id=144581280297 skipped
tests / nightly-ha id=144581530864 skipped
tests / nightly-status id=144580139793 failure
tests / replay id=144581530963 skipped
tests / typing id=144581527454 success
validate id=144589904263 skipped
validate / validate-hacs id=144580139610 success

## Refusals
none

## Advisories
hot-file: HPO_BUS_TRAIN_STATE is unset, so every merge verdict reads unboarded
required-wait: required context `gate` reads concluded failure at 2b14a32de4accfe296e647f0700cbe9eb01a9ab7 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses
introduced-red: pending: head governance / instrument-self-tests job 144580140642: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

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
diff --git a/dev/programme/delivery/4063.md b/dev/programme/delivery/4063.md
new file mode 100644
index 0000000000..e538ca07d4
--- /dev/null
+++ b/dev/programme/delivery/4063.md
@@ -0,0 +1 @@
+- [#4063](https://github.com/tvofi/heatpump_optimizer/pull/4063) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
diff --git a/tools/audit/seat/cloud_relay.sh b/tools/audit/seat/cloud_relay.sh
index fa4a6c766b..0f7a4e093e 100644
--- a/tools/audit/seat/cloud_relay.sh
+++ b/tools/audit/seat/cloud_relay.sh
@@ -50,8 +50,8 @@
 # retried on later passes, HPO_RELAY_TRIES times in all (default 3; tries in
 # `<ledger>.tries`), and then refused. A refusal prints
 #   cloud_relay: REFUSED <ref> <sha> <reason>       (the relay's last stderr line)
-# and is `OWED <utc> probe-refused <ref> <sha> <reason>` in <log>.level until
-# disposed; one refused before reasons were kept (`<ledger>.refused-why`) stays
+# and is `OWED <utc> probe-refused <ref> <sha> <class> <reason>` in <log>.level until
+# disposed, <class> its branch's word in ledger.REFUSED_CLASSES (the tick orders the rows by it); one refused before reasons were kept (`<ledger>.refused-why`) stays
 # silent. A re-pushed ref has a new sha and is tried again. --once makes
 # one pass (the self-test's and cron's shape). Run it detached via daemonize.py.
 #
@@ -394,6 +394,8 @@ probe_arm() { # one pass over every probe/* ref: rev-* relays each unseen ref+sh
     why=$(last_line "$(cat "$state/cloud-relay-err.$$")"); echo "$ref $sha" >> "$led.tries"
     n=$(grep -cxF "$ref $sha" "$led.tries")
     if [ $rc = 2 ] || [ "$n" -ge "$max" ]; then
+      case $rc in 2) why="refused-ref $why" ;;  # refused class: its word leads the reason (ledger.REFUSED_CLASSES)
+        *) why="retries-spent $why" ;; esac  # refused class
       echo "$ref $sha" >> "$led.refused"; echo "$ref $sha $why" >> "$led.refused-why"
       level_line probe-refused "$ref" "$sha" "$why" >> "$state/cloud-level-refused.$$"; echo "cloud_relay: REFUSED $ref $sha $why"
     else echo "cloud_relay: relay of $ref $sha failed (rc=$rc, try $n of $max); the next pass retries: $why" >&2; fi
@@ -431,7 +433,7 @@ topic_verdict() { # <sha> <ref> <held-level-file> <refused-level-file>
   out=$(${HPO_RELAY_CARRY:-python3 -I "$HERE/review_carry.py"} "$head" "$prhead" --verdict-only 2>&1); rc=$?
   if [ "$rc" = 2 ]; then echo "cloud_relay: $ref $sha: cannot read $head..$prhead ($(last_line "$out")); retries next pass" >&2; return 0; fi
   if [ "$rc" != 0 ]; then  # mut:topiccarry
-    why="verdict at handoff head ${head:0:12} is stale against #$pr's head ${prhead:0:12} (review_carry: FRESH-REVIEW); re-dispatch: bus.sh dispatch $pr $prhead <reviewer>"
+    why="stale-verdict verdict at handoff head ${head:0:12} is stale against #$pr's head ${prhead:0:12} (review_carry: FRESH-REVIEW); re-dispatch: bus.sh dispatch $pr $prhead <reviewer>"  # refused class
     echo "$ref $sha" >> "$led.refused"; echo "$ref $sha $why" >> "$led.refused-why"
     level_line probe-refused "$ref" "$sha" "$why" >> "$vref"; echo "cloud_relay: HELD-STALE $ref $sha $why"
     return 0
@@ -441,7 +443,7 @@ topic_verdict() { # <sha> <ref> <held-level-file> <refused-level-file>
   [ "$rc" = 0 ] || [ "$rc" = 75 ] && return 0
   echo "$ref $sha" >> "$led.tries"
   if [ "$rc" = 2 ] || [ "$(grep -cxF "$ref $sha" "$led.tries")" -ge "${HPO_RELAY_TRIES:-3}" ]; then
-    why="relay of the held handoff verdict failed (rc=$rc)"
+    why="held-relay relay of the held handoff verdict failed (rc=$rc)"  # refused class
     echo "$ref $sha" >> "$led.refused"; echo "$ref $sha $why" >> "$led.refused-why"
     level_line probe-refused "$ref" "$sha" "$why" >> "$vref"; echo "cloud_relay: REFUSED $ref $sha $why"
   fi
@@ -1275,12 +1277,12 @@ EOF
   rm -f "$t/flaky.calls"; mk 5 $h $h $n; P5=$(git -C "$t/o.git" rev-parse refs/heads/probe/rev-5-${n:0:8})
   for k in 1 2; do FLAKY_FAILS=9 probe_arm >/dev/null 2>&1; done; out=$(FLAKY_FAILS=9 probe_arm 2>/dev/null)
   chk "a push failing every pass is refused on the third try" 0 grep -qxF "refs/heads/probe/rev-5-${n:0:8} $P5" "$t/state/cloud-relayed.refused"
-  chk "and prints REFUSED with the ref and its reason" 0 grep -q "^cloud_relay: REFUSED refs/heads/probe/rev-5-${n:0:8} $P5 error: RPC failed; HTTP 400 curl 22$" <<< "$out"
+  chk "and prints REFUSED with the ref and its reason" 0 grep -q "^cloud_relay: REFUSED refs/heads/probe/rev-5-${n:0:8} $P5 retries-spent error: RPC failed; HTTP 400 curl 22$" <<< "$out"
   FLAKY_FAILS=9 probe_arm >/dev/null 2>&1
   chk "and is not tried a fourth time" 0 test "$(wc -l < "$t/flaky.calls" | tr -d ' ')" = 3
-  chk "the refusal is owed in the level file, once, with its reason" 0 test "$(grep -c "^OWED .* probe-refused refs/heads/probe/rev-5-${n:0:8} $P5 error: RPC failed; HTTP 400 curl 22$" "$LV")" = 1
+  chk "the refusal is owed in the level file, once, with its reason" 0 test "$(grep -c "^OWED .* probe-refused refs/heads/probe/rev-5-${n:0:8} $P5 retries-spent error: RPC failed; HTTP 400 curl 22$" "$LV")" = 1
   HPO_RELAY_PUSH=$stub; mk 5 $h $h ffffffffffffffffffffffffffffffff; P5B=$(git -C "$t/o.git" rev-parse refs/heads/probe/rev-5-${n:0:8}); probe_arm >/dev/null 2>&1
-  chk "a refusal of the ref itself (rc 2) is refused at once, with its reason" 0 grep -q "^OWED .* probe-refused refs/heads/probe/rev-5-${n:0:8} $P5B cloud_relay: refused: nonce mismatch" "$LV"
+  chk "a refusal of the ref itself (rc 2) is refused at once, with its reason" 0 grep -q "^OWED .* probe-refused refs/heads/probe/rev-5-${n:0:8} $P5B refused-ref cloud_relay: refused: nonce mismatch" "$LV"
   dispose refs/heads/probe/rev-5-${n:0:8} "$P5B" >/dev/null; probe_arm >/dev/null 2>&1
   chk "a disposed refusal is not owed" 1 grep -q "probe-refused" "$LV"
   # the tree the relay expects is the one the real bus.sh push-verdict builds (no stub)
@@ -1348,7 +1350,7 @@ EOF
   export HPO_RELAY_CARRY=$cstubno; out=$(probe_arm 2>&1)
   chk "a PR head that does not carry (a conflict resolution) is HELD-STALE, naming the re-dispatch" 0 grep -q "HELD-STALE refs/heads/probe/revt-tp-1-${tn:0:8} .*re-dispatch: bus.sh dispatch 71 $PH" <<< "$out"
   chk "the stale verdict is posted nowhere: nothing pushed" 0 test ! -s "$t/pushed"
-  chk "and is refused with its reason in the level until disposed" 0 grep -q "^OWED .* probe-refused refs/heads/probe/revt-tp-1-${tn:0:8} .*FRESH-REVIEW" "$LV"
+  chk "and is refused with its reason in the level until disposed" 0 grep -q "^OWED .* probe-refused refs/heads/probe/revt-tp-1-${tn:0:8} [0-9a-f]* stale-verdict .*FRESH-REVIEW" "$LV"
   chk "the held level line is gone once the PR opened (a level is rewritten)" 1 grep -q "handoff-verdict-held" "$LV"
   rm -f "$t/state/cloud-relayed.refused" "$t/state/cloud-relayed.refused-why" "$LV"; export HPO_RELAY_CARRY=$cstubun; out=$(probe_arm 2>&1)
   chk "an undecidable range retries next pass: not relayed, not refused" 0 test ! -s "$t/pushed" -a ! -e "$t/state/cloud-relayed.refused"
diff --git a/tools/audit/seat/ledger.py b/tools/audit/seat/ledger.py
index 868a0c495b..7b2f141e46 100644
--- a/tools/audit/seat/ledger.py
+++ b/tools/audit/seat/ledger.py
@@ -370,6 +370,32 @@ def fold(rows: list, live: "dict | None" = None, readback: "dict | None" = None)
     return out, closed
 
 
+#: cloud_relay.sh's refusal classes, the first word of a probe-refused reason, in the order the
+#: tick prints them: a stale verdict owes a re-dispatch, a refused ref a read of its reason, spent
+#: retries a look at the push path, a failed held relay the same; an unclassed reason (one written
+#: before the class) comes last.
+REFUSED_CLASSES = ("stale-verdict", "refused-ref", "retries-spent", "held-relay")
+REV_REF = re.compile(r"^refs/heads/probe/rev-(\d+)-")
+
+
+def refused_order(level_rows: list, rank) -> list:
+    """The level rows with the probe-refused ones after the rest, ordered by class
+    (REFUSED_CLASSES), then by `rank(pr)` (the caller's CI-priority order, the critical path
+    first) of the PR a `rev-<N>-` ref names; a ref naming no PR ranks last. With fewer than
+    two refusals the rows come back as they were and `rank` is never asked."""
+    ref = [r for r in level_rows if r.split()[2:3] == ["probe-refused"]]
+    if len(ref) < 2:
+        return list(level_rows)
+
+    def key(row):
+        f = row.split()
+        cls = f[5] if len(f) > 5 else ""
+        m = REV_REF.match(f[3]) if len(f) > 3 else None
+        return (REFUSED_CLASSES.index(cls) if cls in REFUSED_CLASSES else len(REFUSED_CLASSES),
+                rank(m.group(1)) if m else (float("inf"),))  # mut:refusedrank
+    return [r for r in level_rows if r not in ref] + sorted(ref, key=key)
+
+
 def render(ob: tuple) -> str:
     kind, subj, sha, when, text = ob
     return text if text.startswith("OWED ") else f"OWED {when} {kind} {subj} {sha} {text}"
@@ -1565,7 +1591,30 @@ def self_test() -> int:
         check("open_pr.sh carries both attempt lines", len(wired) == 2)
         check("a TERMed opener records started then unopened on its handoff ref", killed == ["started", "unopened"])
         check("null control: an opener that ends records opened,PR=<n>", clean[2:] == ["started", "opened,PR=9"])
-        # ---- the relay's level writers each have a ledger kind
+          # ---- probe-refused rows: class, then the caller's rank (carry 7; #3327 and #3330's shape)
+        rr = lambda n, c, why="x": f"OWED 2026-11-10T00:00:00Z probe-refused refs/heads/probe/rev-{n}-0123abcd {A} {c} {why}"
+        crit_rank = lambda n: (0,) if n == "3330" else (2,)
+        asked: list = []
+        rows = ["OWED 2026-11-10T00:00:00Z probe-ref refs/heads/probe/scan-x " + B,
+                rr(3327, "retries-spent"), rr(3330, "retries-spent"), rr(3331, "stale-verdict"),
+                "OWED 2026-11-10T00:00:00Z probe-refused refs/heads/probe/revt-tp-0123abcd " + A + " held-relay y",
+                rr(3332, "unclassed")]
+        got = [r.split()[3] for r in refused_order(rows, crit_rank)]
+        check("probe-refused rows: a stale verdict first, then the critical-path PR ahead within its class, "
+              "an unclassed reason last, every other row ahead and in place",
+              got == ["refs/heads/probe/scan-x", "refs/heads/probe/rev-3331-0123abcd", "refs/heads/probe/rev-3330-0123abcd",
+                      "refs/heads/probe/rev-3327-0123abcd", "refs/heads/probe/revt-tp-0123abcd",
+                      "refs/heads/probe/rev-3332-0123abcd"])
+        one = [rows[0], rr(3327, "retries-spent")]
+        check("null control: one refusal keeps the order and asks no rank",
+              refused_order(one, lambda n: asked.append(n) or (0,)) == one and asked == [])
+        check("null control: with every rank equal, a class keeps the level's order (a stable sort)",
+              [r.split()[3] for r in refused_order(rows[1:3], lambda n: (1,))]
+              == ["refs/heads/probe/rev-3327-0123abcd", "refs/heads/probe/rev-3330-0123abcd"])
+        relay_src = (ROOT / "tools/audit/seat/cloud_relay.sh").read_text()
+        check("every class cloud_relay.sh writes is a REFUSED_CLASSES word, and every word is written",
+              set(re.findall(r'why="([a-z-]+) [^\n]*# refused class', relay_src)) == set(REFUSED_CLASSES))
+      # ---- the relay's level writers each have a ledger kind
         writers = relay_writers((ROOT / "tools/audit/seat/cloud_relay.sh").read_text())
         used = {k for _, k, _ in writers}
         check("the census reads both sinks of the relay (ledger_open events, level_line levels)",
diff --git a/tools/audit/seat/open_driver.py b/tools/audit/seat/open_driver.py
index 613b0a3768..4a4ef28bf2 100644
--- a/tools/audit/seat/open_driver.py
+++ b/tools/audit/seat/open_driver.py
@@ -35,8 +35,8 @@ a stripped match, `<GROUP>: <topic words>` for an exact one.
 
 ORDER (P337 rule 2, P350): `open-priority.txt` lists topics, one per line (`#`
 comments), `open-cap.txt` the cap (default 2); both are re-read every pass. A
-hotfix topic (R10-HOTFIX-*, or a group `roster_lib.is_hotfix` counts, which
-includes `kind` "bug"), then an outside one (`roster_lib.is_outside`) or a
+hotfix topic (R10-HOTFIX-*, or a group `roster_lib.is_hotfix` counts: the
+flag or the name), then an outside one (`roster_lib.is_outside`) or a
 critical-path one (`roster_lib.critical_path`), one class unordered between
 them (owner rulings tvofi 2026-11-07, triage P420, and 2026-11-08), is never
 behind a topic of a later class, whatever the file says. Within a class a
@@ -130,7 +130,7 @@ def default_class(topic: str, group: str | None, critical, outside=frozenset(),
     record, 3 the rest. Owner rulings tvofi 2026-11-07 (triage P420) and
     2026-11-08: hotfix, then the outside requests with the critical path, then
     today's order. A hotfix is a hotfix topic or group name, or a group in
-    `hotfix` (`roster_lib.is_hotfix`, which also counts `kind` "bug")."""
+    `hotfix` (`roster_lib.is_hotfix`: the flag or the name only)."""
     if topic.startswith("r10-hotfix-") or (group or "").startswith("R10-HOTFIX-"):
         return 0
     if group and roster_lib.norm_group(group) in hotfix:
diff --git a/tools/audit/seat/open_driver_selftest.py b/tools/audit/seat/open_driver_selftest.py
index f3e0ba27ff..7d60e7be51 100644
--- a/tools/audit/seat/open_driver_selftest.py
+++ b/tools/audit/seat/open_driver_selftest.py
@@ -181,23 +181,24 @@ def run():
     go(osd, ow, oboard)
     check("run_pass: an outside group opens in the critical path's class, cap 2",
           [t for t, _, _ in ow.launched] == ["r10-a-out", "r10-cp"])
-    # A kind "bug" group is a hotfix by roster_lib.is_hotfix with no HOTFIX in its
+    # A `hotfix: true` group is a hotfix by roster_lib.is_hotfix with no HOTFIX in its
     # name (#3304 round 2): it opens ahead of the outside group, as the plan and
-    # dispatch_rank order it; with no kind it is the rest and the outside opens first.
+    # dispatch_rank order it; `kind` "bug" alone is the rest and the outside opens first.
     bros = roster("R10-OUT", "R10-BUGFIX")
-    bros["groups"][0]["source"], bros["groups"][1]["kind"] = "outside", "bug"
+    bros["groups"][0]["source"], bros["groups"][1]["hotfix"] = "outside", True
     bheads = [("r10-out", sha("1")), ("r10-bugfix", sha("2"))]
     bboard = "\n".join(line(t, s) for t, s in bheads)
     bsd, bw = world(bboard, ros=bros, heads=bheads)
     (bsd / "open-cap.txt").write_text("1\n")
     go(bsd, bw, bboard)
-    check("run_pass: a kind-bug group with no HOTFIX name opens ahead of an outside group, cap 1",
+    check("run_pass: a hotfix-flagged group with no HOTFIX name opens ahead of an outside group, cap 1",
           [t for t, _, _ in bw.launched] == ["r10-bugfix"])
-    bros["groups"][1].pop("kind")
+    bros["groups"][1].pop("hotfix")
+    bros["groups"][1]["kind"] = "bug"
     bsd, bw = world(bboard, ros=bros, heads=bheads)
     (bsd / "open-cap.txt").write_text("1\n")
     go(bsd, bw, bboard)
-    check("run_pass null: the same group with no kind waits behind the outside group",
+    check("run_pass null: the same group of kind bug and no flag waits behind the outside group",
           [t for t, _, _ in bw.launched] == ["r10-out"])
     nros = roster("R10-CP", "R10-INST", "R10-A-OUT", after={"R10-INST": ["R10-CP"]})
     nsd, nw = world(oboard, ros=nros, heads=oheads)
diff --git a/tools/audit/seat/orchestrator_tick.py b/tools/audit/seat/orchestrator_tick.py
index 0b96c315e6..ccff1fa1ca 100644
--- a/tools/audit/seat/orchestrator_tick.py
+++ b/tools/audit/seat/orchestrator_tick.py
@@ -225,10 +225,6 @@ ANSI_ESC = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
 ERR_LINE = re.compile(r"error|FAILED|refused|fail", re.I)
 DEFERRED_STAGES = ("deferred", "refused")
 UNBLOCKABLE_STAGES = (None, "", "not-started")
-#: UNDISPATCHED reads these too: a `carries-open` group's own part merged and
-#: its carries still owe a seat, which UNBLOCKABLE_STAGES (not-started) never named.
-SEATLESS_STAGES = UNBLOCKABLE_STAGES + ("carries-open",)
-START_AFTER = re.compile(r"start after #(\d+)")
 SEAT_REFS = ("refs/heads/dispatch/fixer-*", "refs/heads/handoff/*", "refs/heads/handoff-wip/*",
              "refs/heads/handoff-body/*", "refs/heads/fix/*")
 #: The shared actions whose pin the whole lane rides; a pin drift on one of
@@ -1179,7 +1175,17 @@ class Tick:
         except OSError as e:
             level = []
             self.unreadable(S, "cloud-relay level", str(e)[:100])
-        for row in level:
+        read: list = []  # the roster, read once and only for a line that escalates or refusals to rank
+
+        def roster():
+            if not read:
+                read.append(self._roster(S, announce=False) if hasattr(self, "_roster") else (None, None))
+            return read[0]
+
+        def rank(n):  # ci_priority's order of the PR a probe/rev-<N> refusal names (critical path first)
+            rl, rost = roster()
+            return self._owed_rank(rl, rost, rl.critical_path(rost) if rl else (), rl.group_for_pr(rost, n) if rl else None, None)
+        for row in lg.refused_order(level, rank):
             f = row.split()
             if len(f) > 2 and f[2] in lg.KINDS:
                 self.line(S, f"OWED: {row}", flag=True)
@@ -1190,12 +1196,8 @@ class Tick:
         except lg.Refused as e:
             aging = None
             self.unreadable(S, "handoff aging", str(e))
-        read: list = []  # the roster, read once and only for a line that escalates
-
         def group_of(t):
-            if not read:
-                read.append(self._roster(S, announce=False) if hasattr(self, "_roster") else (None, None))
-            rl, rost = read[0]
+            rl, rost = roster()
             return rl.group_for_branch(rost, f"handoff/{t}") if rl else None
         last_open = self.last_opening(S) if aging and any(" handoff-no-pr " in r for r in level) else None
         for text in lg.escalate(level, getattr(self, "now", None) or datetime.datetime.now(datetime.timezone.utc),
@@ -1662,6 +1664,8 @@ class Tick:
         open_g = rl.open_groups(roster)
         self.line(S, f"{len(open_g)} open group(s) of {len(groups)}")
         self.outside_chain_idle(S, rl, roster)
+        owed = self.undispatched(S, rl, roster)
+        seats = self._seats(S, rl, roster, "undispatched groups") if owed is not None else {}
         for gid, g in groups.items():
             stage = (g.get("resume") or {}).get("stage")
             # roster_lib closes refused and deferred groups (is_open is
@@ -1676,47 +1680,28 @@ class Tick:
                 self.line(S, f"{gid}: blocked by {', '.join(blockers)} "
                              f"(stage {stage})")
             elif stage in UNBLOCKABLE_STAGES:
-                self.line(S, f"{gid}: UNBLOCKED, not started -- start a fixer "
-                             f"on {rl.branch_of(g)}", flag=True)
+                if gid not in (owed or ()) and gid not in seats:  # UNDISPATCHED names it, or a seat is on it
+                    self.line(S, f"{gid}: UNBLOCKED, not started -- start a fixer "
+                                 f"on {rl.branch_of(g)}", flag=True)
             else:
                 self.line(S, f"{gid}: in progress (stage {stage})")
         self.design_builds(S, rl, roster)
         self.designs_owed(S, rl, roster)
-        self.undispatched(S, rl, roster)
-
-    def undispatched(self, S: str, rl, roster: dict) -> None:
-        """`UNDISPATCHED:[ CP] <group> <age>`: an open group in SEATLESS_STAGES
-        whose `after` groups are all done or carries-open (a) or whose pending
-        carry reads `start after #N` with #N merged (b), and that no seat ref
-        (dispatch/fixer-<topic>, handoff/<topic>, handoff-wip/<topic>) has
-        touched since its gate opened: its own merge (`resume.commit`) or #N's.
-        A ref whose time cannot be read counts as a live seat; a failed ref
-        listing is UNREADABLE, never an empty list."""
+
+    def undispatched(self, S: str, rl, roster: dict):
+        """`UNDISPATCHED:[ CP] <group> <age>`, decided by owed_watch.undispatched over this
+        pass's one seat listing (dispatch/fixer-<topic>, handoff/<topic>, handoff-wip/<topic>).
+        Returns those groups, or None when the listing failed (UNREADABLE, never an empty list)."""
         seats = self._seats(S, rl, roster, "undispatched groups")
         if seats is None:
-            return
-        groups, open_g = rl.groups_of(roster), rl.open_groups(roster)
+            return None
         critical = set(rl.critical_path(roster))
-        clear = rl.RELEASING_STAGES + ("carries-open",)
-        for gid, g in groups.items():
-            res = g.get("resume") or {}
-            if gid not in open_g or res.get("stage") not in SEATLESS_STAGES:
-                continue
-            opened = None
-            if res.get("stage") == "carries-open" and all(
-                    (groups[a].get("resume") or {}).get("stage") in clear for a in g.get("after") or [] if a in groups):
-                opened = self._commit_at(res.get("commit"))
-            for c in g.get("carry") or []:
-                m = START_AFTER.search(c) if rl.carry_mark(c) is None else None
-                if m and opened is None:
-                    opened = self._merged_at(m.group(1))
-            if opened is None:
-                continue
-            if any((at := self._commit_at("origin/" + r)) is None or at >= opened for r in seats.get(gid, [])):
-                continue
-            hours = (self.now - opened).total_seconds() / 3600.0
+        owed = owatch.undispatched(rl.groups_of(roster), rl.open_groups(roster), seats,
+                                   self._commit_at, self._merged_at, self.now)
+        for gid, hours in owed.items():
             self.line(S, f"UNDISPATCHED:{' CP' if gid in critical else ''} {gid} {hours:.1f}h -- no dispatch, "
                          "handoff or handoff-wip ref since its gate opened; dispatch the next part", flag=True)
+        return owed
 
     def _opener_last(self, od: Path, topic: str) -> str:
         """` -- opener last: <log line>` (open_driver's own open-driver.log, its newest
@@ -1739,7 +1724,9 @@ class Tick:
     def _seats(self, S: str, rl, roster: dict, what: str):
         """{group: [seat refs]} over SEAT_REFS, one ls-remote; None (after the
         UNREADABLE line) when it fails, never an empty map."""
-        code, o = self.git(["ls-remote", "origin", *SEAT_REFS])
+        if getattr(self, "_seat_ls", None) is None:  # one listing per pass, however many levels ask
+            self._seat_ls = self.git(["ls-remote", "origin", *SEAT_REFS])
+        code, o = self._seat_ls
         if code:
             return self.unreadable(S, what, o.strip()[-100:])
         seats: dict = {}
@@ -2377,7 +2364,7 @@ class Tick:
             # method is stated and the self-test's gh stub asserts it.
             code2, o2 = self.gh(["api", "--method", "GET", "search/issues",
                                  "--jq", ".total_count",
-                                 "-f", f"q={sha} repo:{self.repo} type:comment"])
+                                 "-f", f"q={sha} repo:{self.repo} is:issue in:comments"])
             if code2:
                 self.unreadable(S, f"record search for {sha[:12]}",
                                 o2.strip()[-80:])
@@ -3104,6 +3091,9 @@ def self_test() -> int:
         # NOT carrying --method GET, so an arm fails loudly on the POST form
         gh.on(lambda argv: "search/issues" in argv and "--method" not in argv,
               rc=1, out="HTTP 404: search is GET-only")
+        # and refuses a query naming no `is:issue` with GitHub's 422 (`type:comment` read UNREADABLE every pass)
+        gh.on(lambda argv: "search/issues" in argv and not any(a.startswith("q=") and " is:issue " in a + " " for a in argv),
+              rc=1, out="HTTP 422: Query must include 'is:issue' or 'is:pull-request'")
         for q, total in (search_counts or {}).items():
             gh.on(("--method", "GET", "search/issues", f"q={q}"),
                   out=str(total))
@@ -3946,16 +3936,22 @@ def self_test() -> int:
         total, failed = total + a, failed + f
 
         # ---- unrecorded-merge all-clear (search finds every sha) ----
-        t = tick(handover=old, merges="{'d'*0}".replace("'", '"'),
-                 search_counts={})
-        t = tick(handover=old,
+        t = tick(handover=old, behind_handover=3,
                  merges=f"{'d' * 40} Merge pull request #78 from tvofi/y",
                  search_counts={"d" * 40: 1})
         t.state()
+        searched = [c for c in t._gh.calls if "search/issues" in c]
+        legacy = t._gh(["api", "--method", "GET", "search/issues", "--jq", ".total_count",
+                        "-f", f"q={'d' * 40} repo:{t.repo} type:comment"])
         a, f = check("unrecorded all-clear", [
             ("recorded merge not flagged", not any("record beat owed"
                                                    in x["text"]
                                                    for x in t.findings)),
+            ("the record search reads (is:issue in:comments): no UNREADABLE record search",
+             not any("record search" in x["text"] for x in t.findings)
+             and any(f"q={'d' * 40} repo:{t.repo} is:issue in:comments" in " ".join(c) for c in searched)),
+            ("null control: the type:comment form is GitHub's 422 in the stub, which the tick prints UNREADABLE",
+             legacy[0] == 1 and "422" in legacy[1]),
         ])
         total, failed = total + a, failed + f
 
@@ -4720,7 +4716,7 @@ def self_test() -> int:
             {"group": "GB", "resume": {"stage": "not-started"}, "after": ["GA"]},
             {"group": "GZ", "resume": {"stage": "not-started"}},
             {"group": "GO", "source": "outside", "resume": {"stage": "not-started"}},
-            {"group": "GH", "kind": "bug", "resume": {"stage": "not-started"}}]}))
+            {"group": "GH", "hotfix": True, "resume": {"stage": "not-started"}}]}))
         _, o_ro = oboard2([], extra=[gpr(99, "gz"), gpr(100, "gb"), gpr(102, "go"), gpr(103, "gh")],
                           extra_read=(99, 100, 102, 103), roster=str(orf2))
         _, o_rn = oboard2([], extra=[gpr(99, "gz"), gpr(100, "gb")], extra_read=(99, 100), roster=str(orf))
@@ -5475,6 +5471,22 @@ def self_test() -> int:
             return t.sections.get("PRS", []), home
         flagged = lambda ls: [l["text"] for l in ls if l["flag"]]
         o1 = f"OWED 2026-10-18T19:00:00Z 7 {'a' * 40} bus.sh confirm failed; run it by hand"
+        # carry 7: probe-refused rows print in ledger.refused_order, ranked by _owed_rank over the one roster read
+        pref = lambda n: (f"OWED 2026-11-10T00:00:00Z probe-refused refs/heads/probe/rev-{n}-0123abcd {'a' * 40} "
+                          "retries-spent error: RPC failed\n")
+        prg = [{"group": "GA", "resume": {"stage": "not-started"}},
+               {"group": "GB", "after": ["GA"], "resume": {"stage": "in-progress", "pr": 3330}},
+               {"group": "GZ", "resume": {"stage": "in-progress", "pr": 3327}}]
+        pr_two, _ = owed_lines(level=pref(3327) + pref(3330), roster_groups=prg)
+        pr_one, _ = owed_lines(level=pref(3327), roster_groups=prg)
+        pr_order = [x.split()[4] for x in flagged(pr_two) if " probe-refused " in x]
+        a, f = check("OWED probe-refused order (carry 7)", [
+            ("the critical-path PR's refusal prints first within its class, whatever the level's order",
+             pr_order == ["refs/heads/probe/rev-3330-0123abcd", "refs/heads/probe/rev-3327-0123abcd"]),
+            ("null control: one refusal prints as it was", [x.split()[4] for x in flagged(pr_one) if " probe-refused " in x]
+             == ["refs/heads/probe/rev-3327-0123abcd"]),
+        ])
+        total, failed = total + a, failed + f
         o2 = "OWED 2026-10-18T19:05:00Z 8 - push-verdict printed no 40-hex review commit"
         p1 = f"POSTED 2026-10-18T19:10:00Z 7 {'a' * 40}"
         o3 = f"OWED 2026-10-18T19:20:00Z 7 {'b' * 40} confirm failed"
@@ -5903,6 +5915,31 @@ def self_test() -> int:
              ou.key_of("-> " + u_none[0])[0] in ("R10-OI", "R10-LATE") and bool(ou.FAMILY.match("-> " + u_none[0]))),
         ])
         total, failed = total + a, failed + f
+        # carry 5: PLAN asks owed_watch.undispatched, so a not-started group whose after group merged prints
+        # UNDISPATCHED and not UNBLOCKED; a seat ref silences both; one seat listing serves every level
+        nsf = tmp / "undispatched-roster.json"
+        nsf.write_text(json.dumps({"groups": [{"group": "R11-A", "resume": {"stage": "done", "commit": "e" * 40}},
+                                              {"group": "R11-N", "after": ["R11-A"], "resume": {"stage": "not-started"}},
+                                              {"group": "R11-Q", "resume": {"stage": "not-started"}}]}))
+
+        def nboard(refs=""):
+            t = tick(roster=str(nsf))
+            t._git.h.insert(0, (("ls-remote", "refs/heads/dispatch/fixer-*"), 0, refs))
+            t._git.h.insert(0, (("log", "-1", "--format=%cI", "e" * 40), 0, iso(ud_at) + "\n"))
+            t._git.h.insert(0, (("log", "-1", "--format=%cI", "origin/"), 0, iso(NOW - datetime.timedelta(hours=1)) + "\n"))
+            t.plan()
+            return [x for x in flagged(t.sections.get("PLAN", [])) if "R11-" in x], t
+        n_none, n_t = nboard()
+        n_seat, _ = nboard(f"{A40}\trefs/heads/handoff/r11-n\n")
+        a, f = check("UNDISPATCHED not-started (carry 5)", [
+            ("a not-started group whose after group merged, with no seat, prints UNDISPATCHED and no UNBLOCKED",
+             any(x.startswith("UNDISPATCHED: CP R11-N 8.0h") for x in n_none) and not any("R11-N: UNBLOCKED" in x for x in n_none)),
+            ("null control: a not-started group with no gate still prints UNBLOCKED", any("R11-Q: UNBLOCKED" in x for x in n_none)),
+            ("a seat ref on the group prints neither line", not any("R11-N" in x for x in n_seat)),
+            ("one seat listing for the pass", sum(c[:1] == ["ls-remote"] and "refs/heads/dispatch/fixer-*" in c
+                                                  for c in n_t._git.calls) == 1),
+        ])
+        total, failed = total + a, failed + f
 
         # ---- OUTSIDE-CHAIN-IDLE: an outside group's blocking path ends in no live seat ----
         ocr = {"groups": [
diff --git a/tools/audit/seat/owed_watch.py b/tools/audit/seat/owed_watch.py
index 5d6cb62b74..13af767907 100644
--- a/tools/audit/seat/owed_watch.py
+++ b/tools/audit/seat/owed_watch.py
@@ -62,6 +62,9 @@ FIRED_STAMP = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d(?::\d\d)?Z?)")
 GRACE_MIN = {"merge-no-approval": 10, "approved-unmerged": 45, "blocked-no-fire": 15,
              "head-no-dispatch": 25, "UNFIRED": FIRE_GRACE_MIN, "DESIGN-REVIEW-OWED": 10,
              "FIXER-OWED": 10, "SEAT-SILENT": 90}
+#: Roster stages with no seat yet; an UNDISPATCHED group is at one of them (moved from the tick).
+SEATLESS_STAGES = (None, "", "not-started", "carries-open")
+START_AFTER = re.compile(r"start after #(\d+)")
 FIX_VERDICT = re.compile(r"^Fix review: (merge|blocked) ([0-9a-f]{40})(?: |$)")
 DESIGN_VERDICT = re.compile(r"^Design review: ([a-z-]+) ([0-9a-f]{40})(.*)$")
 DESIGN_BLOCKED = "Design blocked:"
@@ -121,6 +124,40 @@ def seat_on(n: int, topics: list, heads: dict, rows: list, now, age_min, blocked
     return False
 
 
+def undispatched(groups: dict, open_g, seats: dict, commit_at, merged_at, now) -> dict:
+    """{group: hours since its gate opened} for each open group at a SEATLESS_STAGES stage
+    that no seat ref has touched since then. The gate opens at: a `carries-open` group's own
+    merge (`resume.commit`), a not-started group's newest `after` group `resume.commit` once
+    every `after` group is RELEASING or carries-open, else the merge of the `start after #N`
+    carry's #N. `seats` is {group: [ref]}; `commit_at(ref_or_sha)` and `merged_at(n)` are the
+    caller's reads, None when unreadable. A ref whose time cannot be read is a live seat; an
+    unreadable after-group commit opens no gate."""
+    clear = roster_lib.RELEASING_STAGES + ("carries-open",)
+    out = {}
+    for gid, g in groups.items():
+        res = g.get("resume") or {}
+        if gid not in open_g or res.get("stage") not in SEATLESS_STAGES:
+            continue
+        after = [a for a in g.get("after") or [] if a in groups]
+        opened = None
+        if all((groups[a].get("resume") or {}).get("stage") in clear for a in after):
+            if res.get("stage") == "carries-open":
+                opened = commit_at(res.get("commit"))
+            elif after:
+                at = [commit_at((groups[a].get("resume") or {}).get("commit")) for a in after]
+                opened = max(at) if None not in at else None  # mut:afteropens
+        for c in g.get("carry") or []:
+            m = START_AFTER.search(c) if roster_lib.carry_mark(c) is None else None
+            if m and opened is None:
+                opened = merged_at(m.group(1))
+        if opened is None:
+            continue
+        if any((at := commit_at("origin/" + r)) is None or at >= opened for r in seats.get(gid, [])):  # mut:udseat
+            continue
+        out[gid] = (now - opened).total_seconds() / 3600.0
+    return out
+
+
 def fire_owed(payload_dir, rows: list, now) -> "list[str]":
     """FIRE-OWED: a rendered payload file older than FIRE_GRACE_MIN that no FIRED line names."""
     out = []
@@ -400,6 +437,25 @@ def _aged(world):
 
 def cases(mod) -> "dict[str, bool]":
     res = {}
+    # UNDISPATCHED (carry 5): a not-started group's gate opens with its last `after` group's merge
+    t0 = datetime.datetime(2026, 11, 15, 12, 0, tzinfo=datetime.timezone.utc)
+    ug = {"A": {"group": "A", "resume": {"stage": "done", "commit": "a" * 40}},
+          "B": {"group": "B", "resume": {"stage": "in-progress"}},
+          "N": {"group": "N", "after": ["A"], "resume": {"stage": "not-started"}},
+          "H": {"group": "H", "after": ["A", "B"], "resume": {"stage": "not-started"}},
+          "P": {"group": "P", "resume": {"stage": "not-started"}}}
+    at = {"a" * 40: t0 - datetime.timedelta(hours=8), "origin/handoff/r11-n": t0 - datetime.timedelta(hours=1),
+          "origin/handoff/old": t0 - datetime.timedelta(hours=20)}
+    ud = lambda seats, reader=at.get: mod.undispatched(ug, {"B", "N", "H", "P"}, seats, reader, lambda n: None, t0)
+    res["undispatched: a not-started group whose after group merged and no seat ref is owed, aged from that merge"] = (
+        ud({}) == {"N": 8.0})
+    res["undispatched: a seat ref since the gate opened is a seat: nothing owed"] = ud({"N": ["handoff/r11-n"]}) == {}
+    res["undispatched: null control, a seat ref older than the gate opening is no seat"] = (
+        ud({"N": ["handoff/old"]}) == {"N": 8.0})
+    res["undispatched: null control, an open after group or no gate at all owes nothing"] = (
+        "H" not in ud({}) and "P" not in ud({}))
+    res["undispatched: an unreadable after-group merge opens no gate"] = (
+        ud({}, lambda r: None if r == "a" * 40 else at.get(r)) == {})
     run = lambda arm, g0=True: mod.cp_owed(*_world(arm, g0))
     base = run("none")
     res["null: every step answered, nothing is owed (grace 0)"] = base == []
@@ -488,6 +544,10 @@ MUTANTS = {
                       "rank: inside one rank the critical path is ahead of outside"),
     "rank_dropped": ('owed.append(((g["rank"], "CP" not in g["tags"], -age),', 'owed.append((("CP" not in g["tags"], -age),',
                      "rank: a hotfix group ahead of a critical-path one (roster_lib.dispatch_rank)"),
+    "undispatched_seat": ('if any((at := commit_at("origin/" + r)) is None or at >= opened for r in seats.get(gid, [])):  # mut:udseat',
+                          "if False:  # mut:udseat", "undispatched: a seat ref since the gate opened is a seat: nothing owed"),
+    "undispatched_after": ("opened = max(at) if None not in at else None  # mut:afteropens", "opened = None  # mut:afteropens",
+                           "undispatched: a not-started group whose after group merged and no seat ref is owed, aged from that merge"),
 }
 
 
diff --git a/tools/audit/seat/plan_page.py b/tools/audit/seat/plan_page.py
index 5929f58ee5..cd49f134c6 100644
--- a/tools/audit/seat/plan_page.py
+++ b/tools/audit/seat/plan_page.py
@@ -1236,14 +1236,15 @@ def _self_test() -> int:
             hot_roster = copy.deepcopy(roster)
             for e_ in hot_roster["groups"]:
                 if e_["group"] == "R9-PART":
-                    e_["kind"] = "bug"
+                    e_["hotfix"] = True
                 if e_["group"] == cg:
                     e_["after"] = list(e_["after"]) + ["R9-PART"]
             hot_rows = {r["g"]: r for r in build_rows(hot_roster, plan, snap)}
             cold_roster = copy.deepcopy(hot_roster)
             for e_ in cold_roster["groups"]:
-                if e_["group"] == "R9-PART":
-                    e_["kind"] = "defect"
+                if e_["group"] == "R9-PART":  # kind bug and no flag: no hotfix (roster_lib.is_hotfix)
+                    e_.pop("hotfix")
+                    e_["kind"] = "bug"
             cold_rows = {r["g"]: r for r in build_rows(cold_roster, plan, snap)}
             def marked(roster_, plan_=plan):
                 """The rows whose rendered name cell carries the hotfix mark."""
@@ -1263,7 +1264,7 @@ def _self_test() -> int:
             off_cp = copy.deepcopy(roster)
             for e_ in off_cp["groups"]:
                 if e_["group"] == "R9-PART":
-                    e_["kind"] = "bug"
+                    e_["hotfix"] = True
                 if e_["group"] == nc:
                     e_["after"] = list(e_.get("after") or []) + ["R9-PART"]
             dis_plan = copy.deepcopy(plan)
diff --git a/tools/audit/seat/roster_lib.py b/tools/audit/seat/roster_lib.py
index 0880021e2c..2ab251b860 100644
--- a/tools/audit/seat/roster_lib.py
+++ b/tools/audit/seat/roster_lib.py
@@ -995,14 +995,13 @@ def is_outside(group: dict) -> bool:
 
 
 def is_hotfix(group: dict) -> bool:
-    """Whether the group is a hotfix: `hotfix` is True, `kind` "bug" (the
-    user-reported finding) or a `HOTFIX` in its name. A hotfix outranks an
-    outside group (owner ruling tvofi 2026-11-07, triage P420: "unless i call
-    the owner one a hotfix"). `set-field hotfix` admits True only under one of
-    HOTFIX_RULES, with its evidence."""
+    """Whether the group is a hotfix: `hotfix` is True or a `HOTFIX` in its
+    name, never by `kind` alone (a `bug` is a finding, not a hotfix). A hotfix
+    outranks an outside group (owner ruling tvofi 2026-11-07, triage P420:
+    "unless i call the owner one a hotfix"). `set-field hotfix` admits True
+    only under one of HOTFIX_RULES, with its evidence."""
     return isinstance(group, dict) and (
-        group.get("hotfix") is True or group.get("kind") == "bug"
-        or "HOTFIX" in str(group.get("group") or "").upper())
+        group.get("hotfix") is True or "HOTFIX" in str(group.get("group") or "").upper())
 
 
 def touches_production(group: dict) -> bool:
@@ -1599,18 +1598,20 @@ def _self_test() -> int:
         rp = {"groups": [{"group": "R10-F", "resume": {"pr": 7}}, {"group": "R10-G", "resume": {"pr": "8"}},
                          {"group": "R10-H", "resume": {"pr": None}}, {"group": "R10-I"},
                          {"group": "R10-BOOL", "resume": {"pr": True}}, {"group": "R10-ONE", "resume": {"pr": 1}}]}
-        rk = {"groups": [{"group": "H1", "kind": "bug"}, {"group": "R10-HOTFIX-N"},
+        rk = {"groups": [{"group": "H1", "hotfix": True}, {"group": "R10-HOTFIX-N"},
                          {"group": "O1", "source": "outside"}, {"group": "O2", "source": "outside", "kind": "bug"},
                          {"group": "C1"}, {"group": "P1"}]}
         check("dispatch_rank: hotfix, then outside and critical as one rank, then other, unknown "
               "or none; a hotfix beats outside",
               [dispatch_rank(rk, g, {"c1", "o1"}) for g in ("H1", "R10-HOTFIX-N", "O1", "O2", "C1", "P1", "ZZ", None)]
-              == [RANK_HOTFIX, RANK_HOTFIX, RANK_TOP, RANK_HOTFIX, RANK_TOP, RANK_OTHER, RANK_OTHER, RANK_OTHER]
+              == [RANK_HOTFIX, RANK_HOTFIX, RANK_TOP, RANK_TOP, RANK_TOP, RANK_OTHER, RANK_OTHER, RANK_OTHER]
               and RANK_HOTFIX < RANK_TOP < RANK_OTHER
               and dispatch_rank(rk, "C1", set()) == RANK_OTHER
               and dispatch_rank(rk, "O1", set()) == RANK_TOP
               # no group id is RANK_OTHER even where a roster row carries no id and is a hotfix
-              and dispatch_rank({"groups": [{"group": None, "kind": "bug"}]}, None, set()) == RANK_OTHER)
+              and dispatch_rank({"groups": [{"group": None, "hotfix": True}]}, None, set()) == RANK_OTHER
+              # kind bug alone is no hotfix: an outside bug ranks with outside, a plain bug with the rest
+              and dispatch_rank({"groups": [{"group": "B1", "kind": "bug"}]}, "B1", set()) == RANK_OTHER)
         check("P268 readers: hotfix True and an R10-HOTFIX- name are hotfixes; a source-user request touching only dev/ is not",
               is_hotfix({"group": "A", "hotfix": True}) and is_hotfix({"group": "R10-HOTFIX-Q"})
               and not is_hotfix({"group": "B", "source": "user", "files": ["dev/x.md"]}))
@@ -1687,8 +1688,10 @@ def _self_test() -> int:
               recorded({**cg, "found_by": "owner", "owned_by": "none"}, ("found_by", "owned_by"), cn, froot)
               and not recorded({**cg, "found_by": "owner"}, ("found_by", "owned_by"), cn, froot)
               and not recorded({**cg, "found_by": "nobody", "owned_by": "none"}, ("found_by", "owned_by"), cn, froot))
-        check("is_hotfix: kind bug or HOTFIX in the name only",
-              is_hotfix({"group": "X", "kind": "bug"}) and is_hotfix({"group": "r10-hotfix-x"})
+        check("is_hotfix: the flag or HOTFIX in the name only, never kind bug alone",
+              not is_hotfix({"group": "X", "kind": "bug"}) and is_hotfix({"group": "r10-hotfix-x"})
+              and is_hotfix({"group": "X", "kind": "bug", "hotfix": True})
+              and is_hotfix({"group": "R11-HOTFIX-X", "kind": "bug"})
               and not is_hotfix({"group": "X"}) and not is_hotfix(None))
         check("group_for_pr: resume.pr maps int or digit string; unrecorded, bool, junk are None",
               group_for_pr(rp, 7) == "R10-F" and group_for_pr(rp, "7") == "R10-F"
diff --git a/tools/plan/replan.py b/tools/plan/replan.py
index 69fb58e098..3fdeb797d9 100644
--- a/tools/plan/replan.py
+++ b/tools/plan/replan.py
@@ -454,7 +454,7 @@ def dispatch_tier(group: dict, on_cp: bool, savings: float | None) -> tuple[int,
     """(tier, the roster fields that decided it) for one open group.
 
     Read from the roster alone: `kind` "main" or a `-MAIN-FIX`/`-MAIN-RED`
-    name is main; `roster_lib.is_hotfix` (a `kind` "bug" or a HOTFIX name, of
+    name is main; `roster_lib.is_hotfix` (the `hotfix` flag or a HOTFIX name, of
     any work class) is a hotfix; `on_cp` (`critical_path()`'s output, never a
     stored list) or a `source` of outside (`roster_lib.is_outside`, never a
     list of names) is the top tier; `work_class` production, or an
@@ -893,7 +893,7 @@ def selftest_model() -> int:
     # once, and A, the path's head, still starts with it, exempt from the cap.
     tail = build_plan({"groups": [grp("A", "L", "instrument"),
                                   grp("B", "S", "instrument", after=["A"]),
-                                  grp("H", "M", "bug")]}, M, dict(caps1, slots=1), start, "v1.0.0", round_n=2)
+                                  grp("H", "M", "bug", hotfix=True)]}, M, dict(caps1, slots=1), start, "v1.0.0", round_n=2)
     T = tail["groups"]
     expect("a hotfix outranks the critical path, which still starts past the cap",
            tail["critical_path"] == ["A", "B"] and T["H"]["sort_key"] < T["A"]["sort_key"]
diff --git a/tools/pr/gate_priority.py b/tools/pr/gate_priority.py
index 3bf0f43136..29c04d5588 100644
--- a/tools/pr/gate_priority.py
+++ b/tools/pr/gate_priority.py
@@ -216,7 +216,7 @@ def _self_test() -> int:
             {"group": "R10-CRIT", "resume": {"branch": "handoff/r10-crit"}},
             {"group": "R10-OTHER", "resume": {"branch": "handoff/r10-other"}},
             {"group": "R10-OUT", "source": "outside", "resume": {"branch": "handoff/r10-out"}},
-            {"group": "R10-HOT", "kind": "bug", "resume": {"branch": "handoff/r10-hot"}},
+            {"group": "R10-HOT", "hotfix": True, "resume": {"branch": "handoff/r10-hot"}},
             {"group": "R10-OUTCRIT", "source": "outside", "resume": {"branch": "handoff/r10-outcrit"}},
         ]}
         (rosters / "wave-r10-groups.json").write_text(json.dumps(roster))
diff --git a/tools/pr/prepr.sh b/tools/pr/prepr.sh
index aa66b9b3e6..b03bacaa22 100755
--- a/tools/pr/prepr.sh
+++ b/tools/pr/prepr.sh
@@ -4369,7 +4369,7 @@ exit $rc'*) r=0 ;; *) r=1 ;; esac
   ( set -e; throwaway_git_env; cd "$HC"; throwaway_git_init . -q -b main
     export GIT_AUTHOR_NAME=st GIT_AUTHOR_EMAIL=st@st GIT_COMMITTER_NAME=st GIT_COMMITTER_EMAIL=st@st
     mkdir -p dev/programme/rosters
-    printf '%s\n' '{"groups": [{"group": "R10-HOT", "kind": "bug", "resume": {"branch": "handoff/r10-hot"}},
+    printf '%s\n' '{"groups": [{"group": "R10-HOT", "hotfix": true, "resume": {"branch": "handoff/r10-hot"}},
       {"group": "R10-OUT", "source": "outside", "resume": {"branch": "handoff/r10-out"}},
       {"group": "R10-CRIT", "resume": {"branch": "handoff/r10-crit"}},
       {"group": "R10-OTHER", "resume": {"branch": "handoff/r10-other"}}]}' > dev/programme/rosters/wave-r10-groups.json

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
