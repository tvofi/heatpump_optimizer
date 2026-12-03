# Review packet #4036
head: efee1520370329f72624ff0ec731b0e610ba4dd9
base: a403cf39e2eda81bdc15b285abddb2065e9760a0

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144320541198 success
arch-score / arch-score id=144320362222 success
budget-raise-gate / budget-raise-gate id=144320362216 success
cancel-superseded id=144319678444 success
codeql id=144320364876 skipped
codeql / Analyze (actions) id=144320355498 success
codeql / Analyze (javascript-typescript) id=144320355401 success
codeql / Analyze (python) id=144320355623 success
gate id=144321657991 failure
governance id=144320365969 skipped
governance / env-matrix id=144320355543 in_progress
governance / instrument-self-tests id=144320355334 in_progress
governance / policy-docs id=144320355320 in_progress
governance / record id=144320358136 skipped
governance / wave-script id=144320355447 success
hassfest id=144320365425 skipped
hassfest / hassfest id=144320355408 success
kernel-points id=144320366532 skipped
pr-contract id=144321661063 skipped
prelude id=144319677833 success
sweep-self id=144322512561 skipped
tests id=144320365094 skipped
tests / arch-instrument id=144321181442 in_progress
tests / briefs id=144320355587 success
tests / browser id=144321181467 success
tests / closure-scope id=144320355571 success
tests / closures id=144321181874 in_progress
tests / coverage id=144321181863 success
tests / coverage-ratchet id=144322026309 success
tests / fast (3.14, 1/4) id=144321182504 success
tests / fast (3.14, 2/4) id=144321181840 in_progress
tests / fast (3.14, 3/4) id=144321181724 in_progress
tests / fast (3.14, 4/4) id=144321181787 in_progress
tests / graders-head-copy id=144322026233 success
tests / mutation id=144320355552 success
tests / mutation-autofix id=144321241077 skipped
tests / mutation-pins id=144321239841 skipped
tests / nightly-ha id=144321185327 skipped
tests / nightly-status id=144320355534 failure
tests / replay id=144321184881 skipped
tests / typing id=144321181679 success
validate id=144320364506 skipped
validate / validate-hacs id=144320355354 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at efee1520370329f72624ff0ec731b0e610ba4dd9 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses
introduced-red: pending: head governance / instrument-self-tests job 144320355334: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item 34ce239a: R11-CARRY-BEAT-RECORD: R11-CARRY-BEAT-RECORD resolved on origin/handoff/audit-r11-roster
NOTE body item d2fae44d: R11-CARRY-BEAT-RECORD: R11-CARRY-BEAT-RECORD resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified python3 -I tools/audit/seat/<file> --self-test
             the path `tools/audit/seat/<file>` is a template or an expansion, not a literal
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified git show origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r1{0,1}-groups.json | python3 -c '<Counter of group["kind"]>'
             `git show` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git show origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r1{0,1}-groups.json | python3 -c '<Counter of group["kind"]>'
             python3 runs an inline script rather than a file
  ok         python3 -I tools/audit/seat/roster_queue.py stats --state $HPO_STATE_DIR
             `tools/audit/seat/roster_queue.py` is in the tree at this head
  ok         tools/pr/prepr.sh
             `tools/pr/prepr.sh` is in the tree at this head
  ok         python3 tools/ci/selftest_scope.py record --step cloud-dispatcher|post-merge-bookkeeping|roster-queue-runner
             `tools/ci/selftest_scope.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/beat_jobs.py --self-test
             `tools/audit/seat/beat_jobs.py` is in the tree at this head
  unverified git grep -n 'roster-drain.queue\|write_roster(\|fetch_origin(\|fetch", "-q", "origin"' tools/audit/seat/
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 9 resolved, 4 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/README.md b/dev/README.md
index 804a2b4981..435a35b391 100644
--- a/dev/README.md
+++ b/dev/README.md
@@ -383,7 +383,7 @@ cites any file but that script.
 | bus.sh | runs | merge_train.py | `tools/audit/seat/bus.sh`: `merge_train.py"} add "$1" "$sha"` |
 | beat_jobs.py | runs | replan.py | `tools/audit/seat/beat_jobs.py`: `"tools/plan/replan.py", "--out"` |
 | beat_jobs.py | runs | state_docs.py | `tools/audit/seat/beat_jobs.py`: `"tools/audit/seat/state_docs.py", "--push"` |
-| beat_jobs.py | runs | roster_queue.py | `tools/audit/seat/beat_jobs.py`: `"tools/audit/seat/roster_queue.py", "run"` |
+| beat_jobs.py | runs | roster_queue.py | `tools/audit/seat/beat_jobs.py`: `"tools/audit/seat/roster_queue.py", "pass"` |
 | beat_jobs.py | runs | open_pr.sh | `tools/audit/seat/beat_jobs.py`: `"tools/audit/seat/open_driver.py", "--board"` |
 | state_docs.py | runs | plan_page.py | `tools/audit/seat/state_docs.py`: `str(SEAT / "plan_page.py")` |
 | state_docs.py | writes | state documents and plan page | `tools/audit/seat/state_docs.py`: `f"{commit}:refs/heads/{state_ref}"` |
diff --git a/dev/programme/delivery/4036.md b/dev/programme/delivery/4036.md
new file mode 100644
index 0000000000..d457029d31
--- /dev/null
+++ b/dev/programme/delivery/4036.md
@@ -0,0 +1 @@
+- [#4036](https://github.com/tvofi/heatpump_optimizer/pull/4036) — **open**, roster_queue: the roster queue instrument (R11-INSTR-roster-queue) (R11-INSTR-roster-queue)
diff --git a/tools/audit/seat/beat_jobs.py b/tools/audit/seat/beat_jobs.py
index 024c3f8cea..e3fb937ba6 100644
--- a/tools/audit/seat/beat_jobs.py
+++ b/tools/audit/seat/beat_jobs.py
@@ -46,29 +46,16 @@ ROWS (the job table's `interval_s` in brackets):
                      per board: an unchanged provenance line is no pass.
   owed-check [1800]  owed_unactioned.py once per sweep, never per tick pass:
                      `UNACTIONED <key> sweeps=<n>` on rc 1, `UNREADABLE` on 2.
-  roster-drain [120] each pending op of `S/roster-drain.queue` through
-                     roster_queue.py `run`, one at a time; every `roster:` line
-                     it reports goes to the digest and the exact line (text and
-                     occurrence) is remembered in `state/` as soon as it ran,
-                     applied in roster-done.json, refused in roster-refused.json:
-                     a refusal is never retried, appends `ROSTER-REFUSED
-                     #<occurrence> <line>` to events.txt (the job file is
-                     replaced by the next pass that runs an op), and a pass
-                     killed mid-queue replays at most the op it was killed in.
-                     No op starts past ROSTER_PASS_BUDGET_S into a pass; the
-                     rest wait for the next. `hold <tree-path> <op...>` waits
-                     until `origin/main:<tree-path>` exists, and is
-                     `roster: HOLD-STALE` after HOLD_STALE_S. Done or refused is
-                     read from the exact line roster_queue's `--mark` rewrites
-                     (`#done <op>` / `#refused <op>`): an op it neither reported
-                     nor marked is `roster: UNRUN` and stays pending; a refusal
-                     because the worktree is on no origin ref (an earlier
-                     refusal's leftover) stays pending under one `roster:
-                     CASCADE` line. The lint clone is `S/roster-lint`, the
-                     orchestrator's to provision. Each op runs holding
-                     roster_lib's writer lease `S/roster-writer.lease`, taken
-                     without waiting: while an out-of-queue writer (carry_fold)
-                     holds it the pass starts no further op and writes no line.
+  roster-drain [120] one `roster_queue.py pass` over `S/roster-drain.queue`:
+                     that module owns the keys, the two op classes (gating
+                     first), the holds, the prune baseline and one JSONL record
+                     per resolved key in `S/` (`roster_queue.py status KEY`).
+                     Every `roster:` line it prints goes to the digest; each
+                     `EVENT ROSTER-REFUSED <key> <line> -- <reason>` goes to
+                     events.txt. The lint clone is `S/roster-lint`, the
+                     orchestrator's to provision; the pass takes roster_lib's
+                     writer lease once and starts no single op past
+                     ROSTER_PASS_BUDGET_S.
   plan-beat [1800]   replan.py `--out`, then state_docs.py `--push --mirror
                      --plan`; `plan-beat: PLAN UNAVAILABLE` on a replan failure
                      or state_docs rc 1, `plan-beat: REFUSED` on its rc 2; on
@@ -204,12 +191,10 @@ import time
 from pathlib import Path
 
 sys.path.insert(0, str(Path(__file__).resolve().parent))
-import roster_lib  # noqa: E402  the roster's one-writer lease
 
 ROWS = ("tick-digest", "owed-check", "roster-drain", "plan-beat", "gantt", "verdict-audit", "pulse",
         "cancel-sweep", "disk", "opener", "loop-cwd", "head-watch", "audit-dispatch", "outside-intake", "cp-owed", "bottleneck",
         "scorecard", "ci-attempt", "toolchain-promote", "darwin-selftest", "selftest-absorb")
-HOLD_STALE_S = 24 * 3600  # gap 6: a hold line never expired
 #: roster-drain starts no op past this many seconds into a pass; the rest wait for the next pass. At
 #: most half the row's timeout_s in beatd.jobs.json (the self-test pins it), so an op started just
 #: before it has as long again (the orchestrator saw ~45 s an op through roster_queue's lint gate).
@@ -411,98 +396,26 @@ def owed_check(ctx: Ctx) -> None:
     write_job(ctx, "owed-check", [f"owed-check: UNREADABLE {why}"])
 
 
-def on_main(ctx: Ctx, path: str) -> bool:
-    return ctx.run(["git", "-C", str(ctx.repo), "cat-file", "-e", f"origin/main:{path}"],
-                   ctx.repo, ctx.env)[0] == 0
-
-
 def roster_drain(ctx: Ctx) -> None:
-    done = set(ctx.memory("roster-done.json", []))
-    refused = set(ctx.memory("roster-refused.json", []))
-    holds = ctx.memory("roster-hold.json", {})
-    lines, count, ran, cascade = [], collections.Counter(), False, 0
-    # The queue is append-only. Only newline-terminated lines run: a last segment read mid-append waits
-    # for its newline. A queue with fewer terminated lines than a past pass drained was cleared or
-    # rotated, which would silently skip a re-queued op under its occurrence key: refuse it visibly.
-    whole = read(ctx.state / "roster-drain.queue").split("\n")[:-1]
-    seen = int(ctx.memory("roster-queue-lines.json", 0))
-
-    def save() -> None:  # after every op, not only at the pass's end: a killed pass keeps what it applied
-        ctx.remember("roster-queue-lines.json", len(whole), 0)
-        ctx.remember("roster-done.json", sorted(done), [])
-        ctx.remember("roster-refused.json", sorted(refused), [])
-        ctx.remember("roster-hold.json", holds, {})
-    if len(whole) < seen or ctx.memory("roster-shrank.json", False):
-        ctx.remember("roster-shrank.json", True, False)  # sticky: the op queued after the clear must not vanish
-        return write_job(ctx, "roster-drain", [
-            f"roster: QUEUE-SHRANK {len(whole)} terminated line(s) now, {seen} drained before; the queue is "
-            "append-only; nothing ran. Rebaseline by deleting roster-done.json, roster-refused.json, "
-            "roster-hold.json, roster-queue-lines.json and roster-shrank.json under the digest state"])
-    def refuse(key: str) -> None:  # the job file is replaced by the next pass that runs an op; events.txt is not
-        refused.add(key)
-        n, _, text = key.partition("\t")
-        event(ctx, f"ROSTER-REFUSED #{n} {text}")
-    start = ctx.clock()
-    for raw in whole:
-        text = raw.strip()
-        if not text or text.startswith("#"):
-            continue
-        count[text] += 1
-        key = f"{count[text]}\t{text}"
-        if key in done or key in refused:
-            continue
-        op = text
-        if text.startswith("hold "):
-            parts = text.split(None, 2)
-            if len(parts) < 3:
-                lines.append(f"roster: refused malformed hold line: {text}")
-                refuse(key)
-                continue
-            first = holds.setdefault(key, ctx.now)
-            if not on_main(ctx, parts[1]):
-                if ctx.now - first > HOLD_STALE_S:
-                    lines.append(f"roster: HOLD-STALE {parts[2]} waits on {parts[1]}")
-                continue
-            op = parts[2]
-        if ctx.clock() - start >= ROSTER_PASS_BUDGET_S:
-            break  # beatd kills the pass at timeout_s; this op and the rest run next pass
-        lease = roster_lib.writer_lease(ctx.state, 0)
-        if lease is None:
-            break  # an out-of-queue writer (carry_fold) holds the roster: this op and the rest run next pass
-        one, report = ctx.digest / "state" / "roster-one.queue", ctx.digest / "state" / "roster-report.txt"
-        atomic(one, op + "\n")
-        report.unlink(missing_ok=True)
-        ran = True
-        try:
-            rc, out, err = ctx.py("tools/audit/seat/roster_queue.py", "run", "1", "1", "--mark", "--queue", str(one),
-                                  "--report", str(report), "--edit-checkout", str(ctx.repo),
-                                  "--worktree", str(ctx.digest / "state" / "roster-wt"),
-                                  "--lint-clone", str(ctx.state / "roster-lint"))
-        finally:
-            os.close(lease)
-        said = [ln for ln in read(report).splitlines() if ln.startswith("roster: ")]
-        mark = read(one).split("\n", 1)[0]  # `--mark` rewrites the exact line `#done <op>` or `#refused <op>`
-        if not said and mark == op:  # no report line and no mark: roster_queue attempted nothing
-            lines.append(f"roster: UNRUN {op} rc={rc} no report line; stays pending")
-            continue
-        if mark == f"#refused {op}" and any("is on no origin ref" in ln for ln in said):
-            cascade += 1  # the worktree an earlier refusal left detached refused it, not the lint gate
-            continue
-        lines += said or [f"roster: {op} {mark.split()[0]} rc={rc} no report line"]
-        if mark == f"#refused {op}":
-            refuse(key)  # never retried past the lint gate, and durable past this pass's digest
-        elif mark != op or not any("no op attempted" in ln for ln in said):
-            done.add(key)  # applied: never re-run
-        else:
-            continue  # roster_queue attempted nothing: retried next pass
-        holds.pop(key, None)
-        save()
-    if cascade:
-        lines.append(f"roster: CASCADE {cascade} op(s) stay pending: the worktree "
-                     f"{ctx.digest / 'state' / 'roster-wt'} is on no origin ref after an earlier refusal; "
-                     "remove it to release them")
-    save()
-    if lines or ran or "HOLD-STALE" in read(ctx.digest / "jobs" / "roster-drain"):
+    """One drain pass through roster_queue.py (`pass`), which owns the queue's
+    keys, classes, order, holds and records; this row relays its report lines
+    to the digest and each `EVENT` line to events.txt."""
+    if not (ctx.state / "roster-drain.queue").exists():
+        return
+    rc, out, err = ctx.py("tools/audit/seat/roster_queue.py", "pass", "--state", str(ctx.state),
+                          "--edit-checkout", str(ctx.repo),
+                          "--worktree", str(ctx.digest / "state" / "roster-wt"),
+                          "--lint-clone", str(ctx.state / "roster-lint"),
+                          "--budget", str(ROSTER_PASS_BUDGET_S))
+    lines = []
+    for ln in out.splitlines():
+        if ln.startswith("EVENT "):
+            event(ctx, ln[len("EVENT "):])  # durable past this pass's digest, the reason in it
+        elif ln.startswith("roster: "):
+            lines.append(ln)
+    if rc != 0:
+        lines.append(f"roster: pass rc={rc} {(err.strip().splitlines() or [''])[-1][:300]}")
+    if lines or "HOLD-STALE" in read(ctx.digest / "jobs" / "roster-drain"):
         write_job(ctx, "roster-drain", lines)  # an idle pass keeps the last drain's lines
 
 
diff --git a/tools/audit/seat/beat_jobs_selftest.py b/tools/audit/seat/beat_jobs_selftest.py
index ff1a31c477..ccfbc0f9ce 100644
--- a/tools/audit/seat/beat_jobs_selftest.py
+++ b/tools/audit/seat/beat_jobs_selftest.py
@@ -279,192 +279,41 @@ def cases(bj) -> dict[str, bool]:
     res["a row whose overlay key is missing says so, and runs nothing"] = (
         digest(c) == "owed-check: UNREADABLE overlay lacks seat_ledger\n" and not f.calls)
 
-    # roster-drain
-    def roster(word):
-        def ans(argv):
-            rep = Path(argv[argv.index("--report") + 1])
-            op = Path(argv[argv.index("--queue") + 1]).read_text().split()
-            rep.write_text(f"roster: {op[0]} {op[1]} {word}\n")
-            if "--mark" in argv and "no op attempted" not in word:  # roster_queue marks the exact line it ran
-                q = Path(argv[argv.index("--queue") + 1])
-                tag = "#done" if " pushed " in f" {word}" else "#refused"
-                q.write_text(f"{tag} {q.read_text()}")
-            return 0, "", ""
-        return ans
-
-    c, f = fresh(answers={"roster_queue.py": roster("pushed 0123abcde")})
-    bj.roster_drain(c)
-    res["roster-drain null: no queue writes nothing"] = not files(c) and not f.calls
-    pre = "roster: set-stage G1 pushed" not in digest(c)
-    (c.state / "roster-drain.queue").write_text("# head\n\nset-stage G1 done\n")
-    bj.roster_drain(c)
-    first = digest(c)
-    bj.roster_drain(c)
-    res["roster-drain: a queue line drains once, is marked, and is not re-run"] = (
-        pre and first == "roster: set-stage G1 pushed 0123abcde\n" and f.ran("roster_queue.py") == 1)
-    (c.state / "roster-drain.queue").write_text("# head\n\nset-stage G1 done\nset-stage G1 done\n")
-    bj.roster_drain(c)
-    res["roster-drain: an identical second line is its own line"] = f.ran("roster_queue.py") == 2
-    c, f = fresh(answers={"roster_queue.py": roster("refused rc=1 lint gate: TOTAL: 1")})
-    (c.state / "roster-drain.queue").write_text("append-carry G2 @x\n")
-    bj.roster_drain(c)
-    bj.roster_drain(c)
-    res["roster-drain: a REFUSE line arrives in the digest and is never retried"] = (
-        "roster: append-carry G2 refused" in digest(c) and f.ran("roster_queue.py") == 1)
-    def ev(ctx):
-        return [ln.split(" ", 1)[1] for ln in bj.read(ctx.digest / "events.txt").splitlines()]
-    word = {"v": "refused rc=1 lint gate: TOTAL: 1"}
-    c, f = fresh(answers={"roster_queue.py": lambda a: roster(word["v"])(a)})
-    pre = not ev(c)
-    (c.state / "roster-drain.queue").write_text("append-group G9 @x\n")
-    bj.roster_drain(c)
-    word["v"] = "pushed 0123abcde"
-    (c.state / "roster-drain.queue").write_text("append-group G9 @x\nset-stage G1 done\n")
-    bj.roster_drain(c)
-    bj.roster_drain(c)
-    res["roster-drain: a refused op writes one events line that survives a following applied pass"] = (
-        pre and ev(c) == ["ROSTER-REFUSED #1 append-group G9 @x"]
-        and digest(c) == "roster: set-stage G1 pushed 0123abcde\n" and f.ran("roster_queue.py") == 2)
-    res["roster-drain: a refused key is remembered apart from the applied ones"] = (
-        c.memory("roster-refused.json", []) == ["1\tappend-group G9 @x"]
-        and c.memory("roster-done.json", []) == ["1\tset-stage G1 done"])
-    c, f = fresh(answers={"roster_queue.py": roster("pushed 0123abcde")})
-    (c.state / "roster-drain.queue").write_text("set-stage G1 done\nhold only-a-path\n")
-    bj.roster_drain(c)
-    res["roster-drain null: an applied op writes no events line; a malformed hold writes one"] = (
-        ev(c) == ["ROSTER-REFUSED #1 hold only-a-path"] and c.memory("roster-refused.json", []) == ["1\thold only-a-path"])
-    import roster_lib
-    seen_held = []
-
-    def probe(argv):  # while an op runs, a fold's non-waiting take of the lease must fail
-        fd = roster_lib.writer_lease(Path(argv[argv.index("--lint-clone") + 1]).parent, 0)
-        seen_held.append(fd is None)
-        if fd is not None:
-            os.close(fd)
-        return roster("pushed 0123abcde")(argv)
-    c, f = fresh(answers={"roster_queue.py": probe})
-    (c.state / "roster-drain.queue").write_text("set-stage G1 done\nset-stage G2 done\n")
-    fold_fd = roster_lib.writer_lease(c.state, 0)
-    t0 = time.monotonic()
-    bj.roster_drain(c)
-    yielded = f.ran("roster_queue.py") == 0 and not digest(c) and time.monotonic() - t0 < 0.5  # yields, never waits
-    os.close(fold_fd)
-    bj.roster_drain(c)
-    res["roster-drain: no op starts while an out-of-queue writer holds the roster lease; the next pass runs them"] = (
-        yielded and f.ran("roster_queue.py") == 2 and seen_held == [True, True])
-    c, f = fresh(answers={"roster_queue.py": roster("pushed 0123abcde")})
-    (c.state / "roster-drain.queue").write_text("set-stage G1 done\nset-stage G2 done\n")
-    bj.roster_drain(c)
-    after = roster_lib.writer_lease(c.state, 0)
-    res["roster-drain null: with no fold pending every op runs, and the lease is free after the pass"] = (
-        f.ran("roster_queue.py") == 2 and after is not None)
-    if after is not None:
-        os.close(after)
-    on = {"v": 1}
-    c, f = fresh(answers={"roster_queue.py": roster("pushed 0123abcde"), "git": lambda a: (on["v"], "", "")})
-    (c.state / "roster-drain.queue").write_text("hold dev/programme/triage/s9-batch1.md set-stage G3 x\n")
-    bj.roster_drain(c)
-    held = f.ran("roster_queue.py") == 0 and not digest(c)
-    c.now += bj.HOLD_STALE_S + 1
-    bj.roster_drain(c)
-    stale = "roster: HOLD-STALE set-stage G3 x waits on dev/programme/triage/s9-batch1.md" in digest(c)
-    on["v"] = 0
-    bj.roster_drain(c)
-    res["roster-drain: a hold waits for main, is HOLD-STALE past 24 h, then releases"] = (
-        held and stale and f.ran("roster_queue.py") == 1 and "pushed" in digest(c))
-    one = bj.read(c.digest / "state" / "roster-one.queue")
-    res["roster-drain: a released hold hands roster_queue the held op, not the hold line"] = (
-        one == "#done set-stage G3 x\n" and digest(c) == "roster: set-stage G3 pushed 0123abcde\n"
-        and c.memory("roster-hold.json", {}) == {})
-
-    c, f = fresh(answers={"roster_queue.py": roster("pushed 0123abcde")})
-    q = c.state / "roster-drain.queue"
-    q.write_text("hold only-a-path\n")
-    bj.roster_drain(c)
-    first = digest(c) == "roster: refused malformed hold line: hold only-a-path\n"
-    marked = bool(c.memory("roster-refused.json", []))
-    q.write_text("hold only-a-path\nset-stage G1 done\n")
-    bj.roster_drain(c)
-    res["roster-drain: a malformed hold line is refused once and marked, never re-printed"] = (
-        first and marked and f.ran("roster_queue.py") == 1
-        and digest(c) == "roster: set-stage G1 pushed 0123abcde\n")
-
-    c, f = fresh(answers={"roster_queue.py": roster("pushed 0123abcde")})
-    q = c.state / "roster-drain.queue"
-    q.write_text("append-carry G2 note text that is lo")
-    bj.roster_drain(c)
-    waits = f.ran("roster_queue.py") == 0 and not digest(c)
-    q.write_text("append-carry G2 note text that is long\n")
-    bj.roster_drain(c)
-    res["roster-drain: an unterminated last line waits for its newline and runs once, whole"] = (
-        waits and f.ran("roster_queue.py") == 1
-        and digest(c) == "roster: append-carry G2 pushed 0123abcde\n")
-    c, f = fresh(answers={"roster_queue.py": roster("pushed 0123abcde")})
-    q = c.state / "roster-drain.queue"
-    q.write_text("set-stage G1 done\n")
+    # roster-drain: the row runs one roster_queue.py pass and relays its lines
+    def drain_ev(c):
+        return [ln.split(" ", 1)[-1] for ln in bj.read(c.digest / "events.txt").splitlines()]
+
+    def drained(out, rc=0):
+        return lambda argv: (rc, out, "boom\n" if rc else "")
+    passed = ("roster: set-stage G1 pushed 0123abcde\n"
+              "EVENT ROSTER-REFUSED k9 append-group G9 @x -- append-group: G9 after names no group: ['NOPE']\n"
+              "roster: append-group G9 refused rc=2 append-group: G9 after names no group: ['NOPE']\n")
+    c, f = fresh(answers={"roster_queue.py": drained(passed)})
     bj.roster_drain(c)
-    q.write_text("")
-    bj.roster_drain(c)
-    shrank = "roster: QUEUE-SHRANK 0 terminated line(s) now, 1 drained before" in digest(c)
-    q.write_text("set-stage G1 done\nset-stage G2 done\n")  # re-queued past the old length: still refused
-    bj.roster_drain(c)
-    res["roster-drain: a cleared queue is refused as QUEUE-SHRANK, stays refused, and nothing runs"] = (
-        shrank and f.ran("roster_queue.py") == 1 and "QUEUE-SHRANK" in digest(c))
-    # A pass beatd kills at timeout_s (SIGTERM mid-op) keeps the ops it applied before the kill.
-    class Killed(BaseException):
-        pass
-
-    ops = ("set-stage G1 done", "append-carry G2 @x", "drop-carry G3 1")
-    applied, kill, tick = collections.Counter(), {"at": 2}, {"t": 0.0, "step": 0.0}
-
-    def killable(argv):
-        tick["t"] += tick["step"]
-        if kill["at"] == sum(applied.values()) + 1:
-            raise Killed
-        applied[Path(argv[argv.index("--queue") + 1]).read_text().strip()] += 1
-        return roster("pushed 0123abcde")(argv)
-
-    def fresh_queue():
-        c, f = fresh(answers={"roster_queue.py": killable})
-        c.clock = lambda: tick["t"]
-        (c.state / "roster-drain.queue").write_text("".join(o + "\n" for o in ops))
-        return c, f
-    c, f = fresh_queue()
-    try:
-        bj.roster_drain(c)
-        died = False
-    except Killed:
-        died = applied == collections.Counter(ops[:1])
-    kill["at"] = 0
-    bj.roster_drain(c)
-    res["roster-drain: a pass killed mid-queue keeps its applied ops; the next applies each once"] = (
-        died and applied == collections.Counter(ops) and f.ran("roster_queue.py") == len(ops) + 1)
-    applied.clear()
-    c, f = fresh_queue()
-    bj.roster_drain(c)
-    bj.roster_drain(c)
-    res["roster-drain null: a pass that completes applies each op exactly once"] = (
-        applied == collections.Counter(ops) and f.ran("roster_queue.py") == len(ops))
-    # The pass starts no op past ROSTER_PASS_BUDGET_S, so beatd's timeout_s does not land mid-queue.
-    applied.clear()
-    budget = getattr(bj, "ROSTER_PASS_BUDGET_S", 0)  # 0 (absent) fails both budget cases, never crashes them
-    tick["step"] = budget / 2 + 1  # each op takes over half the budget
-    c, f = fresh_queue()
+    res["roster-drain null: no queue writes nothing and runs nothing"] = not files(c) and not f.calls
+    (c.state / "roster-drain.queue").write_text("set-stage G1 done\n")
     bj.roster_drain(c)
-    first = collections.Counter(applied)
+    a = f.calls[0] if f.calls else []
+    res["roster-drain: one pass per beat, handed the state, the checkout, the lint clone and the budget"] = (
+        f.ran("roster_queue.py") == 1 and "pass" in a and arg(a, "--state") == str(c.state)
+        and arg(a, "--edit-checkout") == str(c.repo) and arg(a, "--lint-clone") == str(c.state / "roster-lint")
+        and arg(a, "--budget") == str(bj.ROSTER_PASS_BUDGET_S))
+    res["roster-drain: the pass's roster lines reach the digest, its EVENT line is not a digest line"] = (
+        digest(c) == "roster: set-stage G1 pushed 0123abcde\n"
+        "roster: append-group G9 refused rc=2 append-group: G9 after names no group: ['NOPE']\n")
+    res["roster-drain: a refusal's events line carries its reason and survives a following applied pass"] = (
+        drain_ev(c) == ["ROSTER-REFUSED k9 append-group G9 @x -- append-group: G9 after names no group: ['NOPE']"])
+    c2, _ = fresh(answers={"roster_queue.py": drained("roster: set-stage G1 pushed 0123abcde\n")})
+    (c2.state / "roster-drain.queue").write_text("set-stage G1 done\n")
+    bj.roster_drain(c2)
+    res["roster-drain null: an applied pass writes no events line"] = drain_ev(c2) == []
+    c, f = fresh(answers={"roster_queue.py": drained("", rc=1)})
+    (c.state / "roster-drain.queue").write_text("set-stage G1 done\n")
     bj.roster_drain(c)
-    res["roster-drain: a pass past ROSTER_PASS_BUDGET_S starts no op; the next pass resumes"] = (
-        first == collections.Counter(ops[:2]) and applied == collections.Counter(ops)
-        and f.ran("roster_queue.py") == len(ops))
-    tick["step"] = 0.0
+    res["roster-drain: a pass that fails says so in the digest"] = digest(c) == "roster: pass rc=1 boom\n"
     row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "roster-drain"]
     res["roster-drain: ROSTER_PASS_BUDGET_S is at most half the row's timeout_s"] = (
-        len(row) == 1 and 0 < 2 * budget <= row[0]["timeout_s"])
-    c, f = fresh(answers={"roster_queue.py": roster("no op attempted: lint clone not provisioned")})
-    (c.state / "roster-drain.queue").write_text("set-stage G1 done\n")
-    bj.roster_drain(c)
-    bj.roster_drain(c)
-    res["roster-drain: a no-op-attempted report is retried on the next pass"] = f.ran("roster_queue.py") == 2
+        len(row) == 1 and 0 < 2 * bj.ROSTER_PASS_BUDGET_S <= row[0]["timeout_s"])
 
     # plan-beat
     c, f = fresh()
@@ -722,36 +571,6 @@ def cases(bj) -> dict[str, bool]:
     res["toolchain-promote: an overlay without repo is UNREADABLE and runs nothing"] = (
         digest(c) == "toolchain-promote: UNREADABLE overlay lacks repo\n" and f.ran("toolchain.py") == 0)
 
-    # roster-drain: the exact-line mark, UNRUN and CASCADE (folded from the retired roster_drain.py)
-    c, f = fresh(answers={"roster_queue.py": (0, "", "")})
-    (c.state / "roster-drain.queue").write_text("set-stage G1 done\n")
-    pre = "roster: UNRUN" not in digest(c)
-    bj.roster_drain(c)
-    bj.roster_drain(c)
-    res["roster-drain: an op neither reported nor marked is UNRUN and stays pending"] = (
-        pre and digest(c).startswith("roster: UNRUN set-stage G1 done rc=0") and f.ran("roster_queue.py") == 2
-        and "--mark" in f.calls[0])
-    wt = "roster: set-stage G1 refused rc=1 x | /w HEAD 0123456789ab is on no origin ref; an unpushed edit"
-    det = {"v": True}
-    def cas(argv):
-        return (roster("refused rc=1 x | /w HEAD 0123456789ab is on no origin ref; an unpushed edit") if det["v"]
-                else roster("pushed 0123abcde"))(argv)
-    c, f = fresh(answers={"roster_queue.py": cas})
-    (c.state / "roster-drain.queue").write_text("set-stage G1 done\n")
-    pre = "roster: CASCADE" not in digest(c)
-    bj.roster_drain(c)
-    cascade = digest(c).startswith("roster: CASCADE 1 op(s) stay pending") and wt not in digest(c)
-    det["v"] = False
-    bj.roster_drain(c)
-    res["roster-drain: a refusal by a worktree on no origin ref is CASCADE, stays pending, then runs"] = (
-        pre and cascade and f.ran("roster_queue.py") == 2 and digest(c) == "roster: set-stage G1 pushed 0123abcde\n")
-    c, f = fresh(answers={"roster_queue.py": roster("refused rc=1 lint gate: TOTAL: 1")})
-    (c.state / "roster-drain.queue").write_text("set-stage G1 done\n")
-    bj.roster_drain(c)
-    bj.roster_drain(c)
-    res["roster-drain null: a lint refusal marked #refused is no CASCADE and no UNRUN, and is not retried"] = (
-        "CASCADE" not in digest(c) and "UNRUN" not in digest(c) and f.ran("roster_queue.py") == 1)
-
     # plan-beat: PLAN MOVED
     def page(text):
         def ans(argv):
@@ -1212,8 +1031,10 @@ def cases(bj) -> dict[str, bool]:
         bj.RUN[row](c)
         calls += f.calls
     git = [c for c in calls if c[0] == "git"]
+    # No row runs git itself since the drain's hold read moved into roster_queue.py's pass
+    # (R11-INSTR-roster-queue), so the set may be empty; any git a row adds is checked here.
     res["no row runs a git command that moves HEAD or the tree"] = (
-        bool(git) and not any(set(c) & set(MOVES) for c in git))
+        not any(set(c) & set(MOVES) for c in git))
     tmp.cleanup()
     # darwin-selftest
     tipa, tipb = SHA["a"], SHA["b"]
@@ -1372,28 +1193,16 @@ MUTANTS = {
     "unflagged_lines_read": ('if ln.startswith("-> ") and FAMILY', 'if FAMILY',
                              "the fixture board's digest is exactly its recorded actionable set"),
     "owed_rc1_dropped": ("    if rc == 1:\n", "    if rc == 9:\n", "owed-check: an UNACTIONED exit lands in new.txt"),
-    "roster_no_mark": ("            done.add(key)  # applied", "            pass  # applied",
-                       "roster-drain: a queue line drains once, is marked, and is not re-run"),
-    "roster_lease_ignored": ("        if lease is None:\n            break", "        if lease is None:\n            lease = os.open(os.devnull, 0)",
-                             "roster-drain: no op starts while an out-of-queue writer holds the roster lease; the next pass runs them"),
-    "roster_lease_released_early": ("        lease = roster_lib.writer_lease(ctx.state, 0)\n",
-                                    "        lease = roster_lib.writer_lease(ctx.state, 0)\n        lease = lease and os.close(lease) or (None if lease is None else os.open(os.devnull, 0))\n",
-                                    "roster-drain: no op starts while an out-of-queue writer holds the roster lease; the next pass runs them"),
-    "roster_refusal_no_event": ('        event(ctx, f"ROSTER-REFUSED #{n} {text}")', '        pass',
-                                "roster-drain: a refused op writes one events line that survives a following applied pass"),
-    "roster_refused_as_done": ("    def refuse(key: str) -> None:  # the job file is replaced by the next pass that runs an op; events.txt is not\n        refused.add(key)",
-                               "    def refuse(key: str) -> None:  # the job file is replaced by the next pass that runs an op; events.txt is not\n        done.add(key)",
-                               "roster-drain: a refused key is remembered apart from the applied ones"),
-    "roster_refused_retried": ("        if key in done or key in refused:", "        if key in done:",
-                               "roster-drain: a refused op writes one events line that survives a following applied pass"),
-    "roster_saved_at_pass_end": ("        holds.pop(key, None)\n        save()\n", "        holds.pop(key, None)\n",
-                                 "roster-drain: a pass killed mid-queue keeps its applied ops; the next applies each once"),
-    "roster_pass_unbounded": ("        if ctx.clock() - start >= ROSTER_PASS_BUDGET_S:", "        if False:",
-                              "roster-drain: a pass past ROSTER_PASS_BUDGET_S starts no op; the next pass resumes"),
+    "roster_event_dropped": ('            event(ctx, ln[len("EVENT "):])', '            pass',
+                             "roster-drain: a refusal's events line carries its reason and survives a following applied pass"),
+    "roster_event_as_digest": ('        elif ln.startswith("roster: "):', '        if True:',
+                               "roster-drain: the pass's roster lines reach the digest, its EVENT line is not a digest line"),
+    "roster_rc_silent": ('    if rc != 0:\n        lines.append(f"roster: pass rc=', '    if False:\n        lines.append(f"roster: pass rc=',
+                         "roster-drain: a pass that fails says so in the digest"),
+    "roster_no_queue_runs": ('    if not (ctx.state / "roster-drain.queue").exists():\n        return\n', '',
+                             "roster-drain null: no queue writes nothing and runs nothing"),
     "roster_budget_over_timeout": ("ROSTER_PASS_BUDGET_S = 450", "ROSTER_PASS_BUDGET_S = 451",
                                    "roster-drain: ROSTER_PASS_BUDGET_S is at most half the row's timeout_s"),
-    "roster_hold_ignored": ("            if not on_main(ctx, parts[1]):", "            if False:",
-                            "roster-drain: a hold waits for main, is HOLD-STALE past 24 h, then releases"),
     "plan_cap_unread": ('    cap = ["--coordinator-cap", str(ctx.overlay["plan_coordinator_cap"])] if ctx.overlay.get("plan_coordinator_cap") else []',
                         "    cap = []", "plan-beat: the overlay's plan_coordinator_cap is handed to replan as --coordinator-cap"),
     "plan_rc1_silent": ("    if rc != 0:\n        said = ", "    if rc not in (0, 1):\n        said = ",
@@ -1483,14 +1292,6 @@ MUTANTS = {
                                  "tick-digest: a board without its provenance line is UNREADABLE, never clean"),
     "owed_tick_wrong": ('"--tick", str(ctx.board)', '"--tick", str(ctx.state)',
                         "owed-check: the instrument is handed the board and the ledger"),
-    "roster_partial_runs": ('.split("\\n")[:-1]', '.split("\\n")',
-                            "roster-drain: an unterminated last line waits for its newline and runs once, whole"),
-    "roster_shrank_not_sticky": (' or ctx.memory("roster-shrank.json", False):', ':',
-                                "roster-drain: a cleared queue is refused as QUEUE-SHRANK, stays refused, and nothing runs"),
-    "roster_shrink_ignored": ("    if len(whole) < seen or ", "    if False and ",
-                              "roster-drain: a cleared queue is refused as QUEUE-SHRANK, stays refused, and nothing runs"),
-    "roster_noop_marked": ('        elif mark != op or not any("no op attempted" in ln for ln in said):', '        elif True:',
-                           "roster-drain: a no-op-attempted report is retried on the next pass"),
     "plan_rc2_unavailable": ('word = "PLAN UNAVAILABLE" if rc == 1 else "REFUSED"', 'word = "PLAN UNAVAILABLE"',
                              "plan-beat: state_docs rc 2 is REFUSED, not PLAN UNAVAILABLE"),
     "plan_replan_args_dropped": ('"--out", plan, "--slots", slots, "--seats", seats,\n                        *cap, *evidence)', '"--out", plan,\n                        *cap, *evidence)',
@@ -1516,11 +1317,6 @@ MUTANTS = {
     "transient_not_reviewable_dropped": ('TRANSIENT = re.compile(r"^#\\d+: (?:NOT REVIEWABLE|RED unanswered)")',
                                          'TRANSIENT = re.compile(r"^#\\d+: (?:RED unanswered)")',
                                          "tick-digest: a transient NOT REVIEWABLE gives nothing; on a second board it appears"),
-    "roster_hold_op_unstripped": ("            op = parts[2]\n", "",
-                                  "roster-drain: a released hold hands roster_queue the held op, not the hold line"),
-    "roster_malformed_hold_retried": ('lines.append(f"roster: refused malformed hold line: {text}")\n                refuse(key)',
-                                      'lines.append(f"roster: refused malformed hold line: {text}")',
-                                      "roster-drain: a malformed hold line is refused once and marked, never re-printed"),
     "plan_mirror_dropped": ('"--push", "--mirror", mirror, "--plan", plan, *train)', '"--push", "--plan", plan, *train)',
                             "plan-beat: state_docs is handed the mirror and the plan"),
     "pulse_ledger_dropped": ('        args += ["--launch-ledger", str(o["launch_ledger"])]', '        pass',
@@ -1551,12 +1347,6 @@ MUTANTS = {
                                 "audit-dispatch: output whose only GUARDRAIL line is the unclassified one is UNREADABLE"),
     "audit_rc_ignored": ("    if rc != 0 or not arms:", "    if not arms:",
                          "audit-dispatch: a failed run is UNREADABLE, never a dispatch"),
-    "roster_unrun_marked": ("        if not said and mark == op:", "        if False:",
-                            "roster-drain: an op neither reported nor marked is UNRUN and stays pending"),
-    "roster_mark_dropped": ('"run", "1", "1", "--mark", "--queue"', '"run", "1", "1", "--queue"',
-                            "roster-drain: an op neither reported nor marked is UNRUN and stays pending"),
-    "roster_cascade_marked": ('        if mark == f"#refused {op}" and any("is on no origin ref"', '        if False and any("is on no origin ref"',
-                              "roster-drain: a refusal by a worktree on no origin ref is CASCADE, stays pending, then runs"),
     "plan_moved_dropped": ("        moved = sha and sha != ctx.memory(", "        moved = False and sha != ctx.memory(",
                            "plan-beat: a changed PLAN.html is PLAN MOVED once; an unchanged one is no line"),
     "plan_moved_every_pass": ('        ctx.remember("plan-page.json", sha, "")\n', "",
diff --git a/tools/audit/seat/cloud_dispatch.py b/tools/audit/seat/cloud_dispatch.py
index f5625a73e4..db8979e45b 100644
--- a/tools/audit/seat/cloud_dispatch.py
+++ b/tools/audit/seat/cloud_dispatch.py
@@ -679,6 +679,38 @@ def design_line(group_id: str, sha: str, part: bool) -> str:
     return line
 
 
+def stage_refusal(role: str, group_id: str, group: dict, repo_dir: str, environ) -> "str | None":
+    """Why `group` may not be dispatched now, read right after the roster
+    (R11-INSTR-roster-queue), else None. No override flag reaches these:
+    a fixer for a finished group (the 2026-11-28 re-dispatch of merged work);
+    any seat while a stage op for the group waits in the drain queue
+    (PENDING-STAGE: the roster read would be stale); any seat while the
+    group's `tree_gate` path is absent at origin/main. A queue this seat
+    cannot read (no HPO_STATE_DIR: a cloud seat) is said, not refused on."""
+    stage = (group.get("resume") or {}).get("stage")
+    if role == "fixer" and stage in roster_lib.FINISHED_STAGES:
+        return (f"{group_id} is {stage}: its work is merged or folded, and a fixer would rebuild it; "
+                "a remaining carry is a later part or another group's")
+    state = environ.get("HPO_STATE_DIR")
+    roster_queue = _sibling("roster_queue")  # the queue's one reader, loaded where it is read
+    try:
+        pending = roster_queue.pending_stage_ops(state, group_id) if state else None
+    except OSError as e:
+        pending = None
+        state = f"{state} ({e.strerror or e})"
+    if pending is None:
+        print(f"cloud_dispatch: the roster drain queue was not read ({state or 'no HPO_STATE_DIR'}); "
+              "no PENDING-STAGE check", file=sys.stderr)
+    elif pending:
+        return (f"PENDING-STAGE {group_id}: `{pending[0]}` is queued and not yet applied; "
+                "dispatch once the drain applies it (roster_queue.py status)")
+    unmet = roster_lib.tree_gate_unmet(group, lambda p: subprocess.run(
+        ["git", "-C", str(repo_dir), "cat-file", "-e", f"origin/main:{p}"], capture_output=True).returncode == 0)
+    if unmet:
+        return f"{group_id}'s {roster_lib.TREE_GATE} {unmet} is absent at origin/main; it gates every dispatch"
+    return None
+
+
 def dispatch_group(role: str, group_id: str, model: str, *, repo_dir: str = ".",
                    roster_ref: str | None = None, head: str = "", pr: str = "", nonce: str = "",
                    overlay: str | None = None, environ=None, design_exempt: str = "",
@@ -704,6 +736,9 @@ def dispatch_group(role: str, group_id: str, model: str, *, repo_dir: str = ".",
     group = roster_lib.groups_of(roster).get(group_id)
     if group is None:
         raise Refusal(f"{group_id} is not a group of the roster at {roster_ref}")
+    why = stage_refusal(role, group_id, group, repo_dir, os.environ if environ is None else environ)
+    if why:
+        raise Refusal(why)
     if model:
         why = model_refusal(role, group, model)
         if why:
@@ -875,7 +910,10 @@ def _group_checks(check) -> None:
                  "carry": [f"Self {i}." for i in range(8)]}
         # R11-PRE-TOOLCHAIN-PIN carry 10: an L group split into parts, its design approved below.
         dsplit = {"group": "R10-DSPLIT", "size": "L", "brief": "Redesign in parts.\n", "carry": [f"Seam {i}." for i in range(8)]}
-        land([grp, bad, big, dsplit, two, cbad, ruled, legacy, prod, cons, share, donec, many, five, clash, clash2, alias, selfp])
+        gate = {"group": "R10-GATE", "brief": "Gated.\n", roster_lib.TREE_GATE: "docs/gate.md"}
+        pend = {"group": "R10-PEND", "brief": "Pending.\n", "resume": {"stage": "in-progress"}}
+        land([grp, bad, big, dsplit, two, cbad, ruled, legacy, prod, cons, share, donec, many, five, clash, clash2, alias,
+              selfp, gate, pend])
         git(work, "remote", "add", "origin", str(origin))
         tip = git(work, "rev-parse", "origin/main").strip()
 
@@ -893,6 +931,34 @@ def _group_checks(check) -> None:
                 return str(e) or "refused"
             return ""
 
+        # R11-INSTR-roster-queue: stage before dispatch
+        qstate = Path(td) / "state"
+        qstate.mkdir()
+        (qstate / "roster-drain.queue").write_text("set-stage R10-PEND done --at-sha abc1234  # key=pm1\n"
+                                                   "set-stage R10-X done  # key=x1\n")
+        (qstate / "roster-applied.jsonl").write_text(json.dumps({"key": "x1", "tag": "applied"}) + "\n")
+        qenv = {**env, "HPO_STATE_DIR": str(qstate)}
+        check("dispatch: a fixer for a done group is refused (the re-dispatch of merged work)",
+              "R10-DONEC is done" in reason("R10-DONEC"))
+        with contextlib.redirect_stderr(io.StringIO()):  # the no-HPO_STATE_DIR note
+            others = [stage_refusal(r, "R10-DONEC", donec, str(work), {}) for r in ROLES if r != "fixer"]
+        check("dispatch null: a finished stage refuses only the fixer; every other role for the done group "
+              "passes the stage check, and a probe for it dispatches",
+              others == [None] * (len(ROLES) - 1) and not refused("R10-DONEC", "probe"))
+        check("dispatch: a group with a queued, unapplied set-stage is refused PENDING-STAGE, naming the op",
+              reason("R10-PEND", environ=qenv).startswith("PENDING-STAGE R10-PEND: `set-stage R10-PEND done")
+              and reason("R10-PEND", role="designer", environ=qenv).startswith("PENDING-STAGE"))
+        check("dispatch: an unmet tree_gate is refused for every role",
+              "tree_gate docs/gate.md is absent at origin/main" in reason("R10-GATE")
+              and "tree_gate" in reason("R10-GATE", role="designer"))
+        check("dispatch null: no finished stage, an applied queued stage op and no gate dispatch as today",
+              not refused("R10-X", environ=qenv) and not refused("R10-PEND"))
+        err = io.StringIO()
+        with contextlib.redirect_stderr(err):
+            stage_refusal("fixer", "R10-PEND", pend, str(work), {})
+        check("dispatch: a seat with no drain state says the queue was not read, and does not refuse on it",
+              "drain queue was not read (no HPO_STATE_DIR)" in err.getvalue())
+
         @contextlib.contextmanager
         def _env(extra):  # main() reads os.environ, as the orchestrator's shell gives it
             saved = dict(os.environ)
diff --git a/tools/audit/seat/instruments/roster_queue.py.md b/tools/audit/seat/instruments/roster_queue.py.md
index 75ff158cd6..0591c30260 100644
--- a/tools/audit/seat/instruments/roster_queue.py.md
+++ b/tools/audit/seat/instruments/roster_queue.py.md
@@ -18,3 +18,12 @@
   the editor's environment, which `roster_edit.py` requires for its structural ops.
   `show [GROUP] [--ref R] [--stage S]` and `diff REF_A REF_B` read the roster at a
   ref with `git show` and write nothing (`diff` exits 1 when the refs differ).
+  The drain (one writer of the round roster, state in `$HPO_STATE_DIR`):
+  `enqueue LINE --by SEAT --edit-checkout DIR` appends one keyed line only after
+  the editor's own refusal at the roster tip passes (rc 2 and the reason
+  otherwise, nothing appended); `pass` is the beat's `roster-drain` row, every
+  pending key in one batch, gating ops first, one JSONL record per resolved key;
+  `status KEY` prints a key's record and a refusal's reason; `rebaseline`
+  records a deliberate prune; `pending-stage GROUP` lists a group's queued stage
+  ops (`cloud_dispatch.py`'s PENDING-STAGE); `stats` prints the refused share
+  and the gating wait from the records.
diff --git a/tools/audit/seat/postmerge.py b/tools/audit/seat/postmerge.py
index 2e47c01d27..882fa42653 100644
--- a/tools/audit/seat/postmerge.py
+++ b/tools/audit/seat/postmerge.py
@@ -27,14 +27,16 @@ the merge is confirmed. It runs, in order, and a failure in any is printed as
            from 0. KEY must be contained in exactly one carry of the group; a
            line naming no key, or one hitting zero or two carries, prints
            `OWED mark: ...` and queues nothing. A carry already marked is
-           skipped. Marks queue before the stage op, so `done` reads them.
+           skipped. The drain applies gating ops first, so the stage op lands
+           first, written `carries-open` over the pending marks, and the last
+           mark closes it to `done` (roster_edit.close_discharged).
 
 THE QUEUE is `<state dir>/roster-drain.queue`, the file beat_jobs.py's
-roster-drain row runs. Every line postmerge appends ends `# postmerge <merge
-sha>` (roster_queue's grammar drops a `#` word and what follows); a line
-already in the queue, marked or not, is not appended again, so a rerun for one
-merge queues nothing. The new lines go in one `O_APPEND` write, each
-newline-terminated: the drain runs only terminated lines.
+roster-drain row drains. Each line goes through roster_queue.py's `enqueue`:
+the editor's own refusal at the roster tip refuses it now (owed, with the
+reason), and its key is `postmerge_key(<merge sha>, <op>)`, so a line already
+queued for the merge -- keyed, marked, or the older `# postmerge <sha>` form --
+is not appended again. Each line is one newline-terminated `O_APPEND` write.
   main     `merge_train.py classify <merge sha> --main`: main's own suite
            state, the one rule the train and the sweep read (no third). RED or
            unreadable is owed; WAIT (the push's checks still running) is not.
@@ -116,27 +118,36 @@ def derive_marks(body: str, roster: "dict | None", group: str, sha: str) -> "tup
     return ops, owed
 
 
-def enqueue(state_dir: Path, ops: "list[str]", sha: str) -> "list[str]":
-    """Append each op not already queued for this merge; return the appended lines."""
-    path = state_dir / QUEUE
-    have = set()
-    for raw in (path.read_text().splitlines() if path.exists() else ()):
-        text = raw.strip()
-        for pre in ("#done ", "#refused ", "#held "):
-            text = text[len(pre):] if text.startswith(pre) else text
-        have.add(text)
-    new = [line for line in (f"{op}  # postmerge {sha}" for op in ops) if line not in have]
-    if new:
-        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
-        try:
-            os.write(fd, "".join(line + "\n" for line in new).encode())
-        finally:
-            os.close(fd)
-    return new
+def enqueue(state_dir: Path, ops: "list[str]", sha: str, check) -> "tuple[list[str], list[str]]":
+    """(appended lines, refusals): each op through roster_queue's validated
+    enqueue, keyed per merge and op (`postmerge_key`), so an op already queued
+    for this merge -- keyed, or the legacy `# postmerge <sha>` form -- appends
+    nothing, and an op the editor refuses at the roster tip is refused now
+    with its reason. Raises OSError when the queue cannot be written."""
+    import roster_queue
+    new, refused = [], []
+    for op in ops:
+        rc, msg = roster_queue.enqueue(state_dir, op, "postmerge", check,
+                                       key=roster_queue.postmerge_key(sha, op))
+        if rc:
+            refused.append(f"{op}: {msg}")
+        elif msg.startswith("QUEUED "):
+            new.append(msg.split(" ", 2)[2])
+    return new, refused
+
+
+def roster_check(checkout="."):
+    """The editor's refusal at the roster tip (roster_queue.editor_check),
+    built once per run; a tip that cannot be read refuses every op."""
+    import roster_queue
+    try:
+        return roster_queue.editor_check(argparse.Namespace(editor=None, edit_checkout=checkout, branch=None))
+    except Exception as e:  # noqa: BLE001 - said in each refusal, never a silent pass
+        return lambda argv, why=f"the roster tip is unreadable: {e}"[:300]: why
 
 
 def postmerge(pr: int, repo: str, state_dir: Path, dry: bool, retry: bool = False,
-              run=rb.sh, out=print, roster=None) -> int:
+              run=rb.sh, out=print, roster=None, check=None) -> int:
     owed: "list[tuple[str, str]]" = []
     try:
         f = rb.facts(pr, repo, run)
@@ -169,7 +180,7 @@ def postmerge(pr: int, repo: str, state_dir: Path, dry: bool, retry: bool = Fals
             try:
                 if group == rb.NO_GROUP:
                     raise OSError("no group to queue")
-                new = enqueue(state_dir, queued, sha)
+                new, refused = enqueue(state_dir, queued, sha, check or roster_check())
             except OSError as e:
                 if code == 0:
                     owed.append(("mark", f"queue: {e}"))
@@ -181,6 +192,8 @@ def postmerge(pr: int, repo: str, state_dir: Path, dry: bool, retry: bool = Fals
                 out(f"stage refused rc {code}: {last}")
             for line in new:
                 out(f"{'stage' if line.startswith('set-stage ') else 'mark'} QUEUED {line}")
+            owed += [("stage" if why.startswith("set-stage ") else "mark", f"queue refused {why}"[:300])
+                     for why in refused]
             continue
         if code != 0:
             owed.append((name, f"rc {code}: {last}"))
@@ -220,15 +233,12 @@ def main(argv=None) -> int:
 #: (site, replacement, the case it must turn red), each run on a temp copy.
 MUTANTS = {
     "null": ("", "", ""),  # no edit: the copy must pass whole, or a crash would read as every kill
-    "no_newline": ('os.write(fd, "".join(line + "\\n" for line in new).encode())',
-                   'os.write(fd, "".join(line for line in new).encode())',
-                   "(i) a refused or raced stage queues exactly one terminated line for the merge, owing nothing"),
-    "no_idempotence_key": ('    new = [line for line in (f"{op}  # postmerge {sha}" for op in ops) if line not in have]',
-                           '    new = [line for line in (f"{op}  # postmerge {sha}" for op in ops)]',
+    "queue_unvalidated": ("                new, refused = enqueue(state_dir, queued, sha, check or roster_check())",
+                          "                new, refused = enqueue(state_dir, queued, sha, lambda argv: None)",
+                          "a queued op the editor refuses at the roster tip is owed with its reason, never queued"),
+    "no_idempotence_key": ("                                       key=roster_queue.postmerge_key(sha, op))",
+                           "                                       key=None)",
                            "(ii) a second postmerge run for that merge queues nothing, the first line marked or not"),
-    "queue_world_readable": ("os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)",
-                             "os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)",
-                             "the queue enqueue creates is owner-only under umask 022"),
     "marks_by_index": ('        hits = [c for c in g.get("carry", []) if key and key in c]',
                        '        hits = [c for c in g.get("carry", [])[int(n):int(n) + 1]]\n        key = hits[0][:20] if hits else key',
                        "(i) #3470's body yields exactly the two marks batch 236 queued by hand, keyed on text"),
@@ -280,7 +290,7 @@ def self_test(mutants: bool = True) -> int:
             return 0, ""
         return run, log
 
-    def go(rc=None, dry=False, retry=False, said=None, state=None, body="", ros=None):
+    def go(rc=None, dry=False, retry=False, said=None, state=None, body="", ros=None, chk=lambda argv: None):
         run, log = fake(rc, said)
         lines = []
         real = rb.facts
@@ -288,7 +298,7 @@ def self_test(mutants: bool = True) -> int:
         try:
             with tempfile.TemporaryDirectory() as td:
                 code = postmerge(7, rb.DEFAULT_REPO, Path(state or td), dry, retry, run, lines.append,
-                                 roster if ros is None else ros)
+                                 roster if ros is None else ros, chk)
         finally:
             rb.facts = real
         return code, lines, [" ".join(map(str, a)) for a in log]
@@ -315,22 +325,33 @@ def self_test(mutants: bool = True) -> int:
         check(f"... and opens postmerge-owed for the pull request and the full merge sha ({step})",
               any(f"ledger.py open postmerge-owed 7 {full} " in c for c in log), log)
     import roster_queue as rq
-    stage_line = f"set-stage R10-X done --at-sha {full}  # postmerge {full}"
+    stage_op = f"set-stage R10-X done --at-sha {full}"
+    stage_key = rq.postmerge_key(full, stage_op)
     with tempfile.TemporaryDirectory() as st:
         q = Path(st) / QUEUE
         code, lines, _ = go({"roster_sync.py": 1}, state=st)
         first = q.read_text() if q.exists() else ""
         check("(i) a refused or raced stage queues exactly one terminated line for the merge, owing nothing",
-              code == 0 and first == stage_line + "\n" and f"stage QUEUED {stage_line}" in lines
+              code == 0 and first.count("\n") == 1 and first.endswith("\n")
+              and first.startswith(f"{stage_op}  # key={stage_key} class=gating by=postmerge at=")
+              and f"stage QUEUED {first.strip()}" in lines
               and not any(l.startswith("OWED") for l in lines), (first, lines))
         check("... and that line parses as the set-stage op it names, replay-safe",
               rq.parse_line(first) == ("set-stage", "R10-X", "done", ["--at-sha", full])
               and rq.replay_unsafe("set-stage", ["--at-sha", full]) is None, rq.parse_line(first))
-        q.write_text(f"#done {first}" + "set-stage R10-Y done\n")
+        code, lines, _ = go({"roster_sync.py": 1}, state=st)
+        unmarked = q.read_text() == first and not any("QUEUED" in l for l in lines)
+        q.write_text(f"#done {stage_op}  # postmerge {full}\n" + "set-stage R10-Y done\n")
         code, lines, _ = go({"roster_sync.py": 1}, state=st)
         check("(ii) a second postmerge run for that merge queues nothing, the first line marked or not",
-              q.read_text() == f"#done {stage_line}\nset-stage R10-Y done\n"
+              unmarked and q.read_text() == f"#done {stage_op}  # postmerge {full}\nset-stage R10-Y done\n"
               and not any("QUEUED" in l for l in lines), lines)
+    with tempfile.TemporaryDirectory() as st:
+        code, lines, _ = go({"roster_sync.py": 1}, state=st, chk=lambda argv: "no roster group 'R10-X'")
+        check("a queued op the editor refuses at the roster tip is owed with its reason, never queued",
+              code == 1 and not (Path(st) / QUEUE).exists()
+              and any(l.startswith("OWED stage: queue refused set-stage R10-X") and "no roster group" in l
+                      for l in lines), lines)
     with tempfile.TemporaryDirectory() as st:
         code, lines, _ = go(state=st)
         check("(iii) null control: a sync that landed queues nothing and creates no queue",
@@ -361,7 +382,8 @@ def self_test(mutants: bool = True) -> int:
     with tempfile.TemporaryDirectory() as st:
         old_umask = os.umask(0o022)
         try:
-            enqueue(Path(st), [f"set-stage R10-OUTSIDE-DIAG-REDACT-LOCATION done --at-sha {merged}"], merged)
+            enqueue(Path(st), [f"set-stage R10-OUTSIDE-DIAG-REDACT-LOCATION done --at-sha {merged}"], merged,
+                    lambda argv: None)
         finally:
             os.umask(old_umask)
         got = (Path(st) / QUEUE).read_text()
@@ -408,9 +430,9 @@ def self_test(mutants: bool = True) -> int:
         code, lines, _ = go({"roster_sync.py": 1}, state=st, body=body3470,
                             ros={"groups": [{**r3470["groups"][0], "group": "R10-X", "resume": {"branch": "fix/r10-x"}}]})
         got = (Path(st) / QUEUE).read_text().splitlines()
-        check("the marks queue before the stage op, all in one append, each ending the merge's tag",
+        check("the marks and the stage op queue one terminated line each, each keyed on the merge",
               [g.split()[0] for g in got] == ["mark-carry", "mark-carry", "set-stage"]
-              and all(g.endswith(f"  # postmerge {full}") for g in got)
+              and all(f"  # key=pm-{full[:12]}-" in g for g in got)
               and sum(l.startswith("mark QUEUED ") for l in lines) == 2, (got, lines))
     code, lines, _ = go(body="- Carry 1: built here (NOPE)\n")
     check("an unkeyed body line is owed as `OWED mark:` and the run exits non-zero",
diff --git a/tools/audit/seat/r10_roster_ops_mutants.py b/tools/audit/seat/r10_roster_ops_mutants.py
index 565a622ae6..fa2c0f1215 100644
--- a/tools/audit/seat/r10_roster_ops_mutants.py
+++ b/tools/audit/seat/r10_roster_ops_mutants.py
@@ -234,8 +234,8 @@ PLANTS = {
            '        elif isinstance(x, dict) and isinstance(x.get("number"), int):  # R5\n'),
     "H1": ("    if held:\n        g[\"resume\"][\"stage\"] = HOLD_STAGE\n",
            "    if False:  # H1\n        g[\"resume\"][\"stage\"] = HOLD_STAGE\n"),
-    "H2": ('        if closed or a.op == "set-stage" or (a.op == "set-resume" and a.field == "stage"):\n',
-           '        if closed or a.op == "set-stage":  # H2\n'),
+    "H2": ('        if hold and (closed or a.op == "set-stage" or (a.op == "set-resume" and a.field == "stage")):\n',
+           '        if hold and (closed or a.op == "set-stage"):  # H2\n'),
 }
 
 
@@ -301,8 +301,8 @@ PLANTS.update({
             '    if False:\n        raise Refuse(f"set-stage: {group} absorbed needs'),
     "W15": (LIB, "    if phase != tail:  # handoff", "    if False:  # handoff"),
     "Q1": (RQ, "    t = _split(ln)\n", "    t = shlex.split(ln)\n"),
-    "Q2": (RQ, '            mark_line(a.queue, ln, "done" if ok else "refused")\n',
-           '            Path(a.queue).write_text("\\n".join((("#done " if ok else "#refused ") + x) if x == ln else x for x in qlines))\n'),
+    "Q2": (RQ, '        resolve(a, ln, "done" if ok else "refused", (seen or [""])[-1])\n',
+           '        Path(a.queue).write_text("\\n".join((("#done " if ok else "#refused ") + x) if x == ln else x for x in qlines)) if mark else None\n'),
     "Q3": (RQ, 'return t[0], t[1], (rest[0] if rest else ""), rest[1:]',
            'return t[0], t[1], " ".join(rest), []'),
     "Q4": (RQ, "        if files and all(_git(", "        if True or all(_git("),
diff --git a/tools/audit/seat/roster_edit.py b/tools/audit/seat/roster_edit.py
index a0105cef96..c197857ece 100644
--- a/tools/audit/seat/roster_edit.py
+++ b/tools/audit/seat/roster_edit.py
@@ -379,6 +379,32 @@ def op_unwire_issue(roster, group, issue, field="issues"):
     g[field] = [i for i in held if i != n]
 
 
+def op_move_finding(roster, group, dest, issue):
+    """Move one issue from `group` to `dest` in one edit: out of each of
+    `issues` and `fixes` that holds it, into the same field of `dest`. Refused
+    when `group` holds it in neither, `dest` is `group`, or `dest`'s stage is
+    finished (its work is merged, so nothing would build the finding)."""
+    g, d = _need(roster, group), _need(roster, dest)
+    if dest == group:
+        raise Refuse(f"move-finding: {group} is both source and destination")
+    stage = (d.get("resume") or {}).get("stage")
+    if stage in roster_lib.FINISHED_STAGES:
+        raise Refuse(f"move-finding: {dest} is {stage}; a finished group builds nothing")
+    try:
+        n = int(issue)
+    except ValueError:
+        raise Refuse(f"issue must be an integer: {issue!r}")
+    moved = [f for f in WIRE_FIELDS if n in (g.get(f) or [])]
+    if not moved:
+        raise Refuse(f"move-finding: {group} holds #{n} in neither {' nor '.join(WIRE_FIELDS)}")
+    for f in moved:
+        g[f] = [i for i in g[f] if i != n]
+        if n not in (d.get(f) or []):
+            d.setdefault(f, []).append(n)
+            d[f].sort()
+    _note_append(d, f"move-finding #{n} from {group} ({', '.join(moved)})")
+
+
 #: Files an overlap does not count (carry 5): the instrument index and the
 #: per-instrument notes every instrument group touches.
 INDEX_FILES = ("tools/audit/seat/INSTRUMENTS.md",)
@@ -461,7 +487,8 @@ def op_append_group(roster, json_file, rel="", sizes=(), reason=None):
 
 
 #: `set-field`'s fields (P268): the per-group mapping the CI-priority rule reads through roster_lib.
-SET_FIELDS = ("source", "hotfix", "hotfix_by", "savings", "savings_source", "class", "gates_finders") + roster_lib.CONVERGENCE_FIELDS
+SET_FIELDS = ("source", "hotfix", "hotfix_by", "savings", "savings_source", "class", "gates_finders",
+              "kind", roster_lib.TREE_GATE) + roster_lib.CONVERGENCE_FIELDS
 CITATION = re.compile(r"^[\w./-]+\.md#\w+$")
 REQUIRED_CONTEXTS = Path(__file__).resolve().parents[3] / "tools" / "policy" / "fixtures" / "required-contexts.json"
 
@@ -539,6 +566,15 @@ def op_set_field(roster, group, field, raw):
         why = roster_lib.convergence_why(field, new, g, {x.get("group") for x in roster.get("groups", [])})
         if why:
             raise Refuse(f"set-field: {why}")
+    elif field == "kind":
+        if raw not in roster_lib.KINDS:
+            raise Refuse(f"set-field: {raw!r} is not a kind; one of {', '.join(roster_lib.KINDS)}")
+        new = raw
+    elif field == roster_lib.TREE_GATE:
+        why = roster_lib.tree_gate_why(raw)
+        if why:
+            raise Refuse(f"set-field: {why}")
+        new = raw
     elif field == "source":
         if raw not in roster_lib.SOURCES:
             raise Refuse(f"set-field: {raw!r} is not a source; one of {', '.join(roster_lib.SOURCES)}")
@@ -764,6 +800,8 @@ def apply_op(roster, op, group, value, field, at_sha, match=None, rel="",
     elif op == "mark-carry":
         kind, *arg = list(rest) or [""]
         op_mark_carry(roster, group, value, match, kind, " ".join(arg))
+    elif op == "move-finding":
+        op_move_finding(roster, group, value, (list(rest) or [""])[0])
     else:
         op_append_carry(roster, group, value)
 
@@ -1157,9 +1195,17 @@ LOCK_RACE_RE = re.compile(
     r"\Aerror: cannot lock ref '[^']+': is at [0-9a-f]+ but expected [0-9a-f]+\Z")
 
 
-def _fetch_once(checkout):
-    r = subprocess.run(["git", "-C", str(checkout), "fetch", "-q", "origin",
-                        "+refs/heads/*:refs/remotes/origin/*"],
+def refspecs(refs) -> list:
+    """One `+refs/heads/X:refs/remotes/origin/X` per named branch, never a
+    glob: the drain's path fetches main and the roster branch only."""
+    out = [f"+refs/heads/{r}:refs/remotes/origin/{r}" for r in dict.fromkeys(refs) if r]
+    if not out or any("*" in r for r in out):
+        raise Refuse(f"fetch_origin names its branches, not {list(refs)!r}")
+    return out
+
+
+def _fetch_once(checkout, refs):
+    r = subprocess.run(["git", "-C", str(checkout), "fetch", "-q", "origin", *refspecs(refs)],
                        capture_output=True, text=True)
     return r.returncode, r.stdout, r.stderr
 
@@ -1171,23 +1217,42 @@ def _is_lock_race(rc, out, err) -> bool:
     return rc != 0 and bool(lines) and all(LOCK_RACE_RE.match(x) for x in lines)
 
 
-def fetch_origin(checkout) -> None:
-    """Fetch every origin head. A ref-lock race (another process sharing the
+def fetch_origin(checkout, refs) -> None:
+    """Fetch the named origin branches, in one git call. A ref-lock race (another process sharing the
     repository moved a remote-tracking ref mid-fetch) is transient: retried
     with a short backoff, `FETCH_ATTEMPTS` at most. Any other failure, and a
     race outlasting the bound, refuses as before."""
     for attempt in range(FETCH_ATTEMPTS):
-        rc, out, err = _fetch_once(checkout)
+        rc, out, err = _fetch_once(checkout, refs)
         if rc == 0:
             return
         if attempt + 1 == FETCH_ATTEMPTS or not _is_lock_race(rc, out, err):
             break
         time.sleep(FETCH_BACKOFF[attempt])
     raise Refuse(f"git -C {checkout} fetch -q origin "
-                 f"+refs/heads/*:refs/remotes/origin/* (in .) failed: "
+                 f"{' '.join(refspecs(refs))} (in .) failed: "
                  f"{(err or out).strip()[:400]}")
 
 
+MISSING_REF = "couldn't find remote ref"
+
+
+def fetch_target(checkout, roster_ref, branch, roster_path):
+    """(ref, branch) as `roster_target` names them, each fetched: the ref
+    first, because the round branch is read from the roster at
+    origin/<ref> (a branch fetched first would be named from a stale roster),
+    then the branch."""
+    fetch_origin(checkout, [roster_ref or "main"])
+    ref, br = roster_target(checkout, roster_ref, branch, roster_path)
+    if br != ref:
+        try:
+            fetch_origin(checkout, [br])
+        except Refuse as e:  # a round's first edit: no roster branch yet, so the base is origin/<ref>
+            if MISSING_REF not in str(e):
+                raise
+    return ref, br
+
+
 def roster_target(checkout, roster_ref, branch, roster_path):
     """(ref, branch): `--roster-ref` defaults to main; `--branch` to the
     given `--roster-ref`, else to the round's roster branch -- the newest
@@ -1370,7 +1435,7 @@ def write_roster(checkout, ref, branch, worktree, roster_path, msg, push,
             print(f"pushed {branch} at {head}")
             return 0
         why = (r.stderr or r.stdout).strip()[:400]
-        fetch_origin(checkout)
+        fetch_origin(checkout, [branch])
         tip = subprocess.run(
             ["git", "-C", str(checkout), "rev-parse", "--verify",
              "--quiet", f"origin/{branch}"],
@@ -1395,7 +1460,7 @@ def build_parser():
                                   "edit-brief", "append-carry", "set-resume",
                                   "set-after", "drop-carry", "mark-carry",
                                   "set-size", "set-files", "set-source", "set-field",
-                                  "set-price"))
+                                  "set-price", "move-finding"))
     p.add_argument("group")
     p.add_argument("value", nargs="?")
     p.add_argument("rest", nargs="*",
@@ -1454,7 +1519,9 @@ def parse_op(argv):
         rest, a.value = [a.value] + rest, None
     if a.op == "set-field" and (len(rest) != 1 or a.value is None):
         p.error("set-field needs <group> <field> <value>")
-    if rest and a.op not in ("mark-carry", "set-field"):
+    if a.op == "move-finding" and (len(rest) != 1 or a.value is None):
+        p.error("move-finding needs <group> <dest-group> <issue>")
+    if rest and a.op not in ("mark-carry", "set-field", "move-finding"):
         p.error(f"{a.op} takes one value; extra arguments: {rest}")
     if a.op == "mark-carry" and not rest:
         p.error("mark-carry needs implemented <sha>, moved <GROUP> or "
@@ -1497,8 +1564,10 @@ def parse_op(argv):
     return a, value, rest
 
 
-def make_edit(a, value, rest):
-    """The `edit(roster, rel)` callback of one parsed op, for write_roster."""
+def make_edit(a, value, rest, hold=True):
+    """The `edit(roster, rel)` callback of one parsed op, for write_roster.
+    `hold=False` (enqueue validation, `check_op`) skips the done hold, which
+    reads issue state over the network and holds rather than refuses."""
     def edit(roster, rel) -> bool:
         sizes = ()
         if a.op == "append-group":
@@ -1526,7 +1595,7 @@ def make_edit(a, value, rest):
         apply_op(roster, a.op, a.group, value, a.field, a.at_sha, a.match,
                  rel, sizes, legacy, rest, a.into, a.reason)
         closed = a.op == "mark-carry" and close_discharged(roster, a.group, legacy)
-        if closed or a.op == "set-stage" or (a.op == "set-resume" and a.field == "stage"):
+        if hold and (closed or a.op == "set-stage" or (a.op == "set-resume" and a.field == "stage")):
             try:
                 held = hold_done(roster, a.group, a.worktree, carry_audit.issue_reader(
                     roster.get("repo") or carry_audit.REPO, a.issue_state))
@@ -1564,11 +1633,64 @@ def batch_edit(edits):
     return edit, results
 
 
+def check_op(checkout, argv, ref, branch) -> "str | None":
+    """Why the editor refuses the op `argv` at the roster's origin tip, else
+    None: the parser, then the op and the write path's triage and privacy
+    gates, on the roster at origin/<branch> (origin/<ref> before the branch
+    exists), in a throwaway detached worktree -- no lint, commit or push. The
+    enqueue verb's check (roster_queue.py enqueue); the caller fetches."""
+    err = io.StringIO()
+    try:
+        with contextlib.redirect_stderr(err):
+            a, value, rest = parse_op(list(argv) + ["--worktree", "-"])
+    except SystemExit:
+        return (err.getvalue().strip().splitlines() or ["unparsable"])[-1]
+    with tempfile.TemporaryDirectory(prefix="roster-check.") as td:
+        wt = Path(td) / "wt"
+        try:
+            prepare_worktree(checkout, ref, branch, wt)
+            a.worktree, a.checkout = str(wt), str(checkout)
+            rel = roster_lib.roster_path(str(wt), None, None)
+            text = (wt / rel).read_text(encoding="utf-8")
+            roster, before = json.loads(text), json.loads(text)
+            with contextlib.redirect_stdout(io.StringIO()):
+                make_edit(a, value, rest, hold=False)(roster, rel)
+            return (triage_refusal(added_texts(before, roster), ruling_reader(wt, checkout))
+                    or privacy_refusal(added_texts(before, roster) + added_resume(before, roster)))
+        except (Refuse, roster_lib.RosterNotFound) as e:
+            return str(e)
+        finally:
+            subprocess.run(["git", "-C", str(checkout), "worktree", "remove", "--force", str(wt)],
+                           capture_output=True)
+
+
 # The roster seat's lane (P215): the queue runner sets LANE_ENV in the child's
 # environment; the structural ops refuse any caller that does not carry it.
 LANE_ENV, LANE_VALUE = "HPO_ROSTER_LANE", "queue-runner"
 STRUCTURAL_OPS = ("wire-issue", "unwire-issue", "edit-brief", "append-carry",
-                  "set-after", "drop-carry", "set-source", "set-field")
+                  "set-after", "drop-carry", "set-source", "set-field", "move-finding")
+#: The queue's two op classes (roster_queue.py drains gating ops first in each
+#: pass): an op a dispatch reads -- a stage, a resume field, an after-edge, a
+#: new group, and a gate field -- is gating; every other op is bookkeeping.
+#: This table decides; a `class=` word on a queue line is only informational.
+GATING_OPS = ("set-stage", "set-resume", "set-after", "append-group")
+GATE_FIELDS = (roster_lib.TREE_GATE, "gates_finders")
+
+
+def op_class(op, value="") -> str:
+    """`gating` or `bookkeeping` for one queue op; `value` is set-field's field."""
+    if op in GATING_OPS or (op == "set-field" and value in GATE_FIELDS):
+        return "gating"
+    return "bookkeeping"
+
+
+def _raises_exit(f) -> bool:
+    try:
+        with contextlib.redirect_stderr(io.StringIO()):
+            f()
+    except SystemExit:
+        return True
+    return False
 
 
 def lane_refusal(op, group):
@@ -1608,9 +1730,8 @@ def main(argv=None) -> int:
         why = lane_refusal(a.op, a.group)
         if why:
             raise Refuse(why)
-        fetch_origin(a.checkout)
-        ref, branch = roster_target(a.checkout, a.roster_ref, a.branch,
-                                    a.roster_path)
+        ref, branch = fetch_target(a.checkout, a.roster_ref, a.branch,
+                                   a.roster_path)
         msg = a.message or f"roster_edit {a.op} {a.group} ({SELF})"
         why = ref_privacy.refusal(branch, (("the message", msg),))
         if why:
@@ -3259,12 +3380,12 @@ def _self_test() -> int:
         seq, napped[:] = list(script), []
         calls = []
 
-        def once(checkout):
+        def once(checkout, refs):
             calls.append(1)
             return seq[min(len(calls), len(seq)) - 1]
         _fetch_once, time.sleep = once, napped.append
         try:
-            fetch_origin("x")
+            fetch_origin("x", ["main"])
             return "ok", len(calls), list(napped)
         except Refuse as e:
             return str(e), len(calls), list(napped)
@@ -3397,6 +3518,54 @@ def _self_test() -> int:
             os.environ.pop(LANE_ENV, None)
         else:
             os.environ[LANE_ENV] = saved_lane
+    # R11-INSTR-roster-queue: move-finding, kind, tree_gate, op classes
+    def rost():
+        return {"groups": [{"group": "A", "issues": [3, 4], "fixes": [4], "resume": {"stage": "in-progress"}},
+                           {"group": "B", "issues": [1], "resume": {"stage": "not-started"}},
+                           {"group": "D", "issues": [], "resume": {"stage": "done"}}]}
+
+    def refused(f):
+        try:
+            f()
+        except Refuse as e:
+            return str(e)
+        return None
+    r = rost()
+    op_move_finding(r, "A", "B", "4")
+    ga, gb = r["groups"][0], r["groups"][1]
+    check("move-finding: the issue leaves each field of the source and joins the same field of the destination",
+          ga["issues"] == [3] and ga["fixes"] == [] and gb["issues"] == [1, 4] and gb["fixes"] == [4]
+          and "move-finding #4 from A" in gb["resume"]["note"])
+    r = rost()
+    check("move-finding: refused when the source holds the issue in neither field, the roster unchanged",
+          "holds #9 in neither" in (refused(lambda: op_move_finding(r, "A", "B", "9")) or "") and r == rost())
+    check("move-finding: refused into a finished group",
+          "D is done" in (refused(lambda: op_move_finding(r, "A", "D", "3")) or "") and r == rost())
+    check("move-finding: refused when source and destination are one group, the roster unchanged (no note)",
+          "A is both source and destination" in (refused(lambda: op_move_finding(r, "A", "A", "3")) or "")
+          and r == rost())
+    check("move-finding parses as <group> <dest> <issue> (null: a missing issue is a parse error)",
+          parse_op(["move-finding", "A", "B", "4", "--worktree", "w"])[1:] == ("B", ["4"])
+          and _raises_exit(lambda: parse_op(["move-finding", "A", "B", "--worktree", "w"])))
+    r = rost()
+    op_set_field(r, "A", "kind", "bug")
+    op_set_field(r, "B", "kind", "owner-step")
+    check("set-field kind accepts bug and owner-step",
+          r["groups"][0]["kind"] == "bug" and r["groups"][1]["kind"] == "owner-step")
+    check("set-field kind refuses a word outside roster_lib.KINDS (null: `-` clears it)",
+          "not a kind" in (refused(lambda: op_set_field(r, "A", "kind", "bugfix")) or "")
+          and (op_set_field(r, "A", "kind", "-") or "kind" not in r["groups"][0]))
+    op_set_field(r, "A", roster_lib.TREE_GATE, "tools/audit/x/gate.md")
+    check("set-field tree_gate accepts a relative path and refuses an absolute one",
+          r["groups"][0][roster_lib.TREE_GATE] == "tools/audit/x/gate.md"
+          and "relative repository path" in (refused(lambda: op_set_field(r, "B", roster_lib.TREE_GATE, "/etc/x")) or ""))
+    check("op_class: stage, resume, after, new group and gate fields are gating; the rest bookkeeping",
+          [op_class(o, v) for o, v in (("set-stage", "done"), ("set-resume", ""), ("set-after", ""),
+                                       ("append-group", ""), ("set-field", roster_lib.TREE_GATE),
+                                       ("set-field", "gates_finders"))] == ["gating"] * 6
+          and [op_class(o, v) for o, v in (("mark-carry", ""), ("append-carry", ""), ("set-field", "kind"),
+                                           ("move-finding", "B"), ("wire-issue", "3"))] == ["bookkeeping"] * 5)
+
     print(f"roster_edit self-test: {passed} checks, "
           f"{len(failed)} failed")
     for f in failed:
diff --git a/tools/audit/seat/roster_lib.py b/tools/audit/seat/roster_lib.py
index 5997af9b14..78128718f9 100644
--- a/tools/audit/seat/roster_lib.py
+++ b/tools/audit/seat/roster_lib.py
@@ -91,6 +91,16 @@ DONE_STAGES = tuple(w for w, k in STAGE_KIND if k == "done")
 #: `refuted` stays open: it names a finding, not a group's work.
 FINISHED_STAGES = DONE_STAGES + ("absorbed",)
 CLOSED_STAGES = FINISHED_STAGES + ("refused", "deferred")
+#: A group's `kind` vocabulary, beside the stage registry by the same
+#: vocabulary-drift rule: every value the r10 and r11 rosters carry at
+#: handoff/audit-r11-roster 36859d8ea8 (21 words; 3 r10 groups carry
+#: none), which includes each one code
+#: reads (`owner-step` here, `bug` and `hotfix` in scorecard.py, `doc` in
+#: tools/plan/replan.py). `set-field kind` writes no other word.
+KINDS = ("arch", "bug", "chore", "defect", "doc", "docs", "feature", "fix",
+         "hotfix", "improvement", "instrument", "owner", "owner-step", "policy",
+         "product", "production", "rca", "record", "refactor", "study",
+         "tooling")
 #: Human dispositions: nothing derives, clears or overwrites one.
 DISPOSITION = tuple(w for w, k in STAGE_KIND if k == "disposition")
 #: The stages in which a group's work is under way, for the planner's live
@@ -1288,6 +1298,32 @@ def writer_lease(state_dir, wait_s: float, sleep=None, clock=None):
             sleep(1)
 
 
+#: A group's tree gate: a repository path that must exist on origin/main
+#: before any seat of the group is dispatched (asked for 2026-11-15). A sibling
+#: of `owner_gate`, which is free text about a human decision no program can
+#: verify; this one a dispatch checks. `gates` (the after-edge) never reads it,
+#: so a gated group holds back no dependent.
+TREE_GATE = "tree_gate"
+TREE_GATE_RE = re.compile(r"\A(?!/)(?!.*(?:^|/)\.\.(?:/|$))[\w.@+-][\w./@+-]*\Z")
+
+
+def tree_gate_why(value) -> "str | None":
+    """Why `value` is no tree gate (a relative repository path), else None."""
+    if not isinstance(value, str) or not TREE_GATE_RE.match(value):
+        return f"{TREE_GATE} is a relative repository path with no `..`, not {value!r}"
+    return None
+
+
+def tree_gate_unmet(group: dict, exists) -> "str | None":
+    """The `tree_gate` path of `group` that `exists(path)` reports absent, else
+    None (no gate, or a gate met). `exists` reads origin/main; the caller owns
+    the read (cloud_dispatch.py, `git cat-file -e`)."""
+    path = (group or {}).get(TREE_GATE)
+    if not path:
+        return None
+    return None if exists(path) else path
+
+
 # ------------------------------------------------------------------ self-test
 def _self_test() -> int:
     """Which roster, offline in a throwaway repository: the newest of two
@@ -1305,6 +1341,20 @@ def _self_test() -> int:
         if not ok:
             fails.append(f"{name} (got: {got})")
 
+    # the tree gate: a stubbed reader of origin/main
+    present = {"docs/x.md"}
+    gated = {"group": "G", TREE_GATE: "docs/y.md", "resume": {"stage": "not-started"}}
+    check("tree_gate_unmet: an absent path is returned",
+          tree_gate_unmet(gated, present.__contains__) == "docs/y.md")
+    check("tree_gate_unmet null: a present path, and no field, are None",
+          tree_gate_unmet({**gated, TREE_GATE: "docs/x.md"}, present.__contains__) is None
+          and tree_gate_unmet({"group": "G"}, lambda p: False) is None)
+    check("gates is unchanged by a tree_gate: the after-edge reads the stage alone",
+          gates(gated) == gates({k: v for k, v in gated.items() if k != TREE_GATE}))
+    check("tree_gate_why: relative paths pass; absolute, `..` and empty are refused",
+          tree_gate_why("tools/x.py") is None
+          and all(tree_gate_why(v) for v in ("/abs", "a/../b", "..", "", " a", None)))
+    check("KINDS holds every kind code reads", {"owner-step", "bug", "hotfix", "doc"} <= set(KINDS))
     bo = [branch_of(g) for g in ({"group": "R11-INSTR-ref-names"}, {"group": "r11-a"},
                                   {"group": "R11-A", "resume": {"branch": "fix/R11-A"}})]
     check("branch_of: the grammar's one lower-case topic, a lower-case id unchanged, a recorded branch as recorded",
diff --git a/tools/audit/seat/roster_queue.py b/tools/audit/seat/roster_queue.py
index b7488de900..84faf8e925 100644
--- a/tools/audit/seat/roster_queue.py
+++ b/tools/audit/seat/roster_queue.py
@@ -10,8 +10,27 @@
     python3 -I tools/audit/seat/roster_queue.py unwired --edit-checkout DIR --open-issues FILE [--ref REF]
     python3 -I tools/audit/seat/roster_queue.py show --edit-checkout DIR [--ref REF] [--stage S] [GROUP]
     python3 -I tools/audit/seat/roster_queue.py diff --edit-checkout DIR REF_A REF_B
+    python3 -I tools/audit/seat/roster_queue.py enqueue LINE --by SEAT --edit-checkout DIR [--key K] [--state S]
+    python3 -I tools/audit/seat/roster_queue.py pass --edit-checkout DIR --worktree WT --lint-clone LC [--state S]
+    python3 -I tools/audit/seat/roster_queue.py status KEY [--state S]
+    python3 -I tools/audit/seat/roster_queue.py rebaseline [--state S]
+    python3 -I tools/audit/seat/roster_queue.py pending-stage GROUP [--state S]
+    python3 -I tools/audit/seat/roster_queue.py stats [--state S]
     python3 -I tools/audit/seat/roster_queue.py --self-test
 
+THE DRAIN (one writer of the round roster; S is $HPO_STATE_DIR). `enqueue`
+appends one line `<op>  # key=K class=gating|bookkeeping by=SEAT at=UTC` to
+S/roster-drain.queue only after `parse_line`, `replay_unsafe` and the editor's
+own refusal at the roster tip (roster_edit.check_op: no lint, no push) pass;
+a refusal is rc 2 with the editor's reason and nothing appended, a key already
+queued appends nothing. `pass` (beat_jobs.py's roster-drain row) runs every
+pending key through ONE `run --batch`, gating ops first (roster_edit.op_class),
+under roster_lib's writer lease, and writes one JSONL record per resolved key
+(S/roster-applied.jsonl, S/roster-refused.jsonl with the reason, which `status`
+prints). A pruned queue loses only resolved keys; while an occurrence-keyed
+legacy line is pending a shrink waits for `rebaseline`. `pending-stage` lists
+a group's queued stage ops (cloud_dispatch.py's PENDING-STAGE refusal).
+
 `show` and `diff` are read-only (`git show` of the roster at a ref, nothing
 written, nothing fetched): one line per group or every field of one group, and
 what changed between two refs (added, removed and changed groups and fields,
@@ -209,6 +228,33 @@ def replay_unsafe(op, extra):
     return None
 
 
+def resolve(a, ln, tag, why=""):
+    """One applied (`done`) or refused line: marked under --mark, and handed to
+    the caller's `on_resolve(line, tag, why)` (the pass's durable record) at
+    once, so a pass killed later keeps what it resolved."""
+    if getattr(a, "mark", False):
+        mark_line(a.queue, ln, tag)
+    cb = getattr(a, "on_resolve", None)
+    if cb:
+        cb(ln, tag, why)
+
+
+def op_class(p):
+    """The class of one parsed line by roster_edit's table (`op_class`)."""
+    import roster_edit
+    return roster_edit.op_class(p[0], p[2])
+
+
+def gating_first(lines):
+    """`lines` reordered gating ops first, queue order kept within each class
+    (a stable sort); blank and `#` lines keep no position. The batch and its
+    single-op fallback both run in this order."""
+    def rank(ln):
+        p = parse_line(ln)
+        return 0 if p and op_class(p) == "gating" else 1
+    return sorted((ln for ln in lines if parse_line(ln)), key=rank)
+
+
 def mark_line(queue, ln, tag):
     """Rewrite the first unmarked line equal to `ln` as `#<tag> <ln>`. The
     queue is re-read at write time, so a line another writer appended since
@@ -268,7 +314,11 @@ def run_queue(a, python=None):
             print(msg, file=sys.stderr)
             rep(msg)
             return 2
-    sh("git", "fetch", "-q", "origin")  # fetch only: the edit checkout is never moved
+    try:  # fetch only, main and the roster branch: the edit checkout is never moved
+        import roster_edit
+        roster_edit.fetch_target(a.edit_checkout, None, a.branch, None)
+    except Exception:  # noqa: BLE001 - unchecked, as the fetch always was: each op refetches
+        pass
     mark = getattr(a, "mark", False)
     allq = str(a.first) == "all"
     if allq and not mark:
@@ -276,27 +326,30 @@ def run_queue(a, python=None):
               file=sys.stderr)
         return 2
     qlines = Path(a.queue).read_text().split("\n")
-    lines = qlines if allq else qlines[int(a.first) - 1:int(a.last)]
+    lines = gating_first(qlines if allq else qlines[int(a.first) - 1:int(a.last)])
     if getattr(a, "batch", False):
         return _run_batch(a, sh, rep, py, editor, lines, mark)
+    import time
+    deadline = getattr(a, "deadline", None)
     for ln in lines:
         p = parse_line(ln)
         if not p:
             continue
+        if deadline is not None and time.monotonic() >= deadline:
+            break  # the pass's budget: this op and the rest run next pass
         op, g, arg, extra = p
         why = replay_unsafe(op, extra)
         if why:
             rep(f"roster: {op} {g} refused rc=2 {why}")
-            if mark:
-                mark_line(a.queue, ln, "refused")
+            resolve(a, ln, "refused", why)
             continue
+        seen = []
         try:
-            ok = _run_op(a, sh, rep, py, editor, op, g, arg, extra)
+            ok = _run_op(a, sh, lambda x: (seen.append(x), rep(x)), py, editor, op, g, arg, extra)
         except Exception as e:  # noqa: BLE001 - every op attempted writes one line
             rep(f"roster: {op} {g} FAILED {type(e).__name__}: {e}"[:400].replace("\n", " "))
             return 1
-        if mark:
-            mark_line(a.queue, ln, "done" if ok else "refused")
+        resolve(a, ln, "done" if ok else "refused", (seen or [""])[-1])
     return 0
 
 
@@ -312,8 +365,7 @@ def _run_batch(a, sh, rep, py, editor, lines, mark):
         why = p and replay_unsafe(p[0], p[3])
         if why:
             rep(f"roster: {p[0]} {p[1]} refused rc=2 {why}")
-            if mark:
-                mark_line(a.queue, ln, "refused")
+            resolve(a, ln, "refused", why)
         elif p:
             items.append((ln, p))
     if not items:
@@ -337,16 +389,14 @@ def _run_batch(a, sh, rep, py, editor, lines, mark):
                 # one line the parser refuses: name it, batch the rest (P417)
                 why = (err.getvalue().strip().splitlines() or [str(e)])[-1]
                 rep(f"roster: {op} {g} refused rc=2 {why[:300]}")
-                if mark:
-                    mark_line(a.queue, ln, "refused")
+                resolve(a, ln, "refused", why[:300])
         items = good
         if not items:
             return 0
         edit, results = re_.batch_edit(edits)
-        _git("fetch", "-q", "origin", cwd=a.lint_clone)
+        _git("fetch", "-q", "origin", "+refs/heads/main:refs/remotes/origin/main", cwd=a.lint_clone)
         _git("checkout", "-q", "--detach", "origin/main", cwd=a.lint_clone)
-        re_.fetch_origin(a.edit_checkout)
-        ref, branch = re_.roster_target(a.edit_checkout, None, a.branch, None)
+        ref, branch = re_.fetch_target(a.edit_checkout, None, a.branch, None)
         buf = io.StringIO()
         with contextlib.redirect_stdout(buf):
             rc = re_.write_roster(a.edit_checkout, ref, branch, a.worktree, None,
@@ -367,8 +417,7 @@ def _run_batch(a, sh, rep, py, editor, lines, mark):
             rep(f"roster: {op} {g} pushed {(m.group(1)[:9] if m else 'no-change')}")
         else:
             rep(f"roster: {op} {g} refused rc=2 {why[:300]}")
-        if mark:
-            mark_line(a.queue, ln, "done" if why is None else "refused")
+        resolve(a, ln, "done" if why is None else "refused", why[:300] if why else "")
     return 0
 
 
@@ -581,6 +630,343 @@ def diff_rosters(a, b):
     return out
 
 
+# ------------------------------------------------- the keyed drain (one writer)
+# The drain's state lives in its state directory (the beat's HPO_STATE_DIR):
+# the append-only queue, one JSONL record per resolved key, the holds, and the
+# baseline a deliberate prune records. beat_jobs.py's row calls `pass` once.
+QUEUE = "roster-drain.queue"
+APPLIED, REFUSED = "roster-applied.jsonl", "roster-refused.jsonl"
+HOLDS, BASELINE, FIRST_SEEN = "roster-hold.json", "roster-baseline.json", "roster-first-seen.json"
+#: The drain's pre-key memories (beat_jobs.py before this module owned the
+#: drain): their occurrence keys still count as resolved, so a queue drained
+#: under them is not re-run. Read only, never written.
+LEGACY_DONE, LEGACY_REFUSED = "digest/state/roster-done.json", "digest/state/roster-refused.json"
+KEY_RE = re.compile(r"(?:^|\s)#\s*key=(\S+)")
+AT_RE = re.compile(r"\sat=(\S+)")
+BY_RE = re.compile(r"\sby=(\S+)")
+PM_RE = re.compile(r"(?:^|\s)#\s*postmerge\s+([0-9a-f]{7,40})\b")
+HOLD_STALE_S = 24 * 3600
+NO_ORIGIN = "is on no origin ref"
+
+
+def op_text(text):
+    """A queue line less its `# key=` or `# postmerge <sha>` comment."""
+    cut = [m.start() for m in (KEY_RE.search(text), PM_RE.search(text)) if m]
+    return text[:min(cut)].rstrip() if cut else text
+
+
+def postmerge_key(sha, op):
+    """The key of a postmerge op: its merge sha and its op text, so the legacy
+    `  # postmerge <sha>` comment and a `# key=` line for that op are one key."""
+    import hashlib
+    return f"pm-{sha[:12]}-{hashlib.sha1(' '.join(_split(op)).encode()).hexdigest()[:10]}"
+
+
+def line_key(text, occurrence):
+    """A line's key: its `# key=` comment, else its `# postmerge <sha>`, else
+    the legacy occurrence key `<n>\t<text>` (the n-th equal line)."""
+    m = KEY_RE.search(text)
+    if m:
+        return m.group(1)
+    m = PM_RE.search(text)
+    if m:
+        return postmerge_key(m.group(1), text[:m.start()])
+    return f"{occurrence}\t{text}"
+
+
+def utc(t=None):
+    import time
+    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if t is None else t))
+
+
+def _load(path, default):
+    try:
+        return json.loads(Path(path).read_text())
+    except (OSError, ValueError):
+        return default
+
+
+def _save(path, value):
+    Path(path).parent.mkdir(parents=True, exist_ok=True)
+    tmp = Path(f"{path}.{os.getpid()}")
+    tmp.write_text(json.dumps(value, sort_keys=True))
+    os.replace(tmp, path)
+
+
+def records(state):
+    """{key: record} of every resolved key; a refused record has `reason`.
+    Legacy occurrence keys from the pre-key memories are resolved too."""
+    out = {}
+    for name, tag in ((LEGACY_DONE, "applied"), (LEGACY_REFUSED, "refused")):
+        for k in _load(Path(state) / name, []):
+            out[k] = {"key": k, "tag": tag, "legacy": True}
+    for name in (APPLIED, REFUSED):
+        try:
+            text = (Path(state) / name).read_text()
+        except OSError:
+            continue
+        for ln in text.splitlines():
+            try:
+                r = json.loads(ln)
+            except ValueError:
+                continue  # a record cut by a kill: its key stays pending
+            out[r["key"]] = r
+    return out
+
+
+def entries(state):
+    """[(key, text, op, parsed, is_legacy)] for every terminated op line of
+    the queue, in queue order. A last segment with no newline is mid-append
+    and waits for it."""
+    whole = (Path(state) / QUEUE).read_text().split("\n")[:-1]
+    count, out = {}, []
+    for raw in whole:
+        text = raw.strip()
+        if not text or text.startswith("#"):
+            continue
+        count[text] = count.get(text, 0) + 1
+        key = line_key(text, count[text])
+        op = text.split(None, 2)[2] if text.startswith("hold ") and len(text.split(None, 2)) == 3 else text
+        out.append((key, text, op, parse_line(op), "\t" in key))
+    return out, len(whole)
+
+
+def pending_stage_ops(state, group):
+    """The queued, unresolved gating stage ops of `group` (set-stage, and
+    set-resume --field stage): the lines a dispatch must not run ahead of.
+    Raises OSError when the queue cannot be read."""
+    done = records(state)
+    out = []
+    for key, text, op, p, _ in entries(state)[0]:
+        if key in done or not p or p[1] != group:
+            continue
+        if p[0] == "set-stage" or (p[0] == "set-resume" and "--field" in p[3]
+                                   and p[3][p[3].index("--field") + 1:][:1] == ["stage"]):
+            out.append(op_text(op))
+    return out
+
+
+def enqueue(state, line, by, check, key=None, now=None):
+    """Append one validated op line; (rc, message). rc 2 and nothing appended
+    when the line is malformed, replay-unsafe, or `check(argv)` (the editor's
+    refusal at the roster tip, roster_edit.check_op) names a reason; rc 0 and
+    nothing appended when its key is already queued (idempotent)."""
+    text = line.strip()
+    held = text.startswith("hold ")
+    op = text.split(None, 2)[2] if held and len(text.split(None, 2)) == 3 else ("" if held else text)
+    p = parse_line(op)
+    if not p or "\n" in line.rstrip("\n"):
+        return 2, f"REFUSED malformed line: {text[:200]!r}"
+    if KEY_RE.search(text):
+        return 2, "REFUSED the line carries its own key= comment; pass --key"
+    why = replay_unsafe(p[0], p[3]) or check([p[0], p[1]] + ([p[2]] if p[2] else []) + p[3])
+    if why:
+        return 2, f"REFUSED {why}"
+    if not key and PM_RE.search(text):
+        key = line_key(text, 0)
+    if not key:
+        import hashlib
+        key = "q-" + hashlib.sha1(f"{text}\0{by}\0{now or utc()}\0{os.getpid()}".encode()).hexdigest()[:12]
+    if not re.fullmatch(r"[\w.:-]+", key):
+        return 2, f"REFUSED key {key!r} is not [A-Za-z0-9_.:-]+"
+    try:  # a marked line (`#done`, `#refused`, `#held`, the pre-key drain's) keeps its key too
+        known = {k for k, *_ in entries(state)[0]} | set(records(state))
+        for raw in (Path(state) / QUEUE).read_text().splitlines():
+            for pre in ("#done ", "#refused ", "#held "):
+                if raw.startswith(pre) and (KEY_RE.search(raw) or PM_RE.search(raw)):
+                    known.add(line_key(raw[len(pre):], 0))
+    except OSError:
+        known = set()
+    if key in known:
+        return 0, f"already queued: key={key}"
+    out = f"{op_text(text)}  # key={key} class={op_class(p)} by={by} at={now or utc()}\n"
+    fd = os.open(Path(state) / QUEUE, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
+    try:
+        os.write(fd, out.encode())  # one write of one terminated line: atomic for O_APPEND
+    finally:
+        os.close(fd)
+    return 0, f"QUEUED key={key} {out.strip()}"
+
+
+def status(state, key):
+    """The line for one key: its record (`applied` / `refused` with reason),
+    `pending`, or `unknown`."""
+    r = records(state).get(key)
+    if r:
+        tail = f" reason: {r['reason']}" if r.get("reason") else ""
+        return f"{r.get('tag')} key={key} at {r.get('resolved_at', '?')}: {r.get('line', '')}{tail}"
+    if any(k == key for k, *_ in entries(state)[0]):
+        return f"pending key={key}"
+    return f"unknown key={key}"
+
+
+def stats(state):
+    """The drain's two figures from its own state: the share of resolved keys
+    refused (the pre-key memories count, under their occurrence keys), and
+    the wait from queueing to application of each gating key that carries
+    both stamps (median and max, seconds). One line."""
+    import statistics
+    import calendar
+    import time as _t
+    recs = list(records(state).values())
+    ref = sum(r.get("tag") == "refused" for r in recs)
+
+    def ts(x):
+        return calendar.timegm(_t.strptime(x, "%Y-%m-%dT%H:%M:%SZ"))
+    waits = [ts(r["resolved_at"]) - ts(r["queued_at"]) for r in recs
+             if r.get("class") == "gating" and r.get("tag") == "applied"
+             and r.get("queued_at") and r.get("resolved_at")]
+    share = f"{ref}/{len(recs)} = {100 * ref / len(recs):.1f}%" if recs else "0/0"
+    wait = (f"median {statistics.median(waits):.0f} s max {max(waits):.0f} s over {len(waits)}"
+            if waits else "none stamped")
+    return f"refused {share} of resolved keys; gating wait {wait}"
+
+
+def rebaseline(state):
+    """Record a deliberate prune: the queue's terminated line count now."""
+    n = entries(state)[1]
+    _save(Path(state) / BASELINE, {"lines": n, "at": utc()})
+    return n
+
+
+def on_main(checkout, path):
+    return _git("cat-file", "-e", f"origin/main:{path}", cwd=checkout).returncode == 0
+
+
+def drain_pass(a, now=None, runner=None):
+    """One drain pass (`pass`): every pending key, gating ops first, through
+    ONE `run --batch` (one lint, one push; its fallback keeps the order),
+    under the writer lease taken once. Each resolution is one JSONL record at
+    once, a refusal with its reason and an `EVENT ROSTER-REFUSED` line the
+    beat appends to events.txt. Returns the report lines."""
+    import time
+    state = Path(a.state)
+    now = time.time() if now is None else now
+    if not (state / QUEUE).exists():
+        return []
+    done = records(state)
+    ents, nlines = entries(state)
+    holds, seen = _load(state / HOLDS, {}), _load(state / FIRST_SEEN, {})
+    base = _load(state / BASELINE, {}).get("lines", 0)
+    lines, run_lines, ref = [], [], {}
+    pend = [e for e in ents if e[0] not in done]
+    shrank = nlines < base and any(e[4] for e in pend)
+    if shrank:
+        lines.append(f"roster: QUEUE-SHRANK {nlines} terminated line(s) now, {base} before; the "
+                     "occurrence-keyed lines wait (a prune would re-key them); keyed lines run. "
+                     "`roster_queue.py rebaseline` records a deliberate prune")
+    else:
+        _save(state / BASELINE, {"lines": nlines, "at": utc(now)})
+
+    def record(key, text, tag, why=""):
+        p = parse_line(text) if not text.startswith("hold ") else None
+        r = {"key": key, "line": op_text(text), "tag": "applied" if tag == "done" else "refused",
+             "class": op_class(p) if p else "bookkeeping", "by": (BY_RE.findall(text) or ["-"])[0],
+             "queued_at": (AT_RE.findall(text) or [seen.get(key, utc(now))])[0],
+             "resolved_at": utc()}
+        if tag != "done":
+            r["reason"] = why or "refused (no reason reported)"
+        with open(state / (APPLIED if tag == "done" else REFUSED), "a") as f:
+            f.write(json.dumps(r, sort_keys=True) + "\n")
+        done[key] = r
+        holds.pop(key, None)
+        seen.pop(key, None)
+        if tag != "done":
+            print(f"EVENT ROSTER-REFUSED {key.replace(chr(9), ' #', 1) if chr(9) in key else key} "
+                  f"{r['line'][:160]} -- {r['reason'][:240]}")
+
+    for key, text, op, p, legacy in pend:
+        seen.setdefault(key, utc(now))
+        if legacy and shrank:
+            continue
+        if text.startswith("hold "):
+            parts = text.split(None, 2)
+            if len(parts) < 3 or not p:
+                lines.append(f"roster: refused malformed hold line: {text}")
+                record(key, text, "refused", "malformed hold line")
+                continue
+            first = holds.setdefault(key, now)
+            if not on_main(a.edit_checkout, parts[1]):
+                if now - first > HOLD_STALE_S:
+                    lines.append(f"roster: HOLD-STALE {parts[2]} waits on {parts[1]}")
+                continue
+        run_lines.append(op)
+        ref.setdefault(op, []).append((key, text))
+    _save(state / HOLDS, holds)
+    _save(state / FIRST_SEEN, seen)
+    if not run_lines:
+        return lines
+    lease = roster_lib.writer_lease(state, 0)
+    if lease is None:
+        return lines  # an out-of-queue writer (carry_fold) holds the roster: every op runs next pass
+    cascade = []
+
+    def on_resolve(ln, tag, why):
+        keys = ref.get(ln)
+        if not keys:
+            return
+        key, text = keys.pop(0)
+        if tag != "done" and NO_ORIGIN in why:
+            cascade.append(key)  # the worktree an earlier refusal left detached refused it: stays pending
+            return
+        record(key, text, tag, why)
+    work = state / "roster-pass.queue"
+    work.write_text("".join(ln + "\n" for ln in gating_first(run_lines)))
+    report = state / "roster-report.txt"
+    report.unlink(missing_ok=True)
+    b = argparse.Namespace(first="all", last=None, mark=True, batch=True, queue=str(work),
+                           report=str(report), edit_checkout=a.edit_checkout, worktree=a.worktree,
+                           lint_clone=a.lint_clone, alive=None, branch=a.branch, editor=a.editor,
+                           on_resolve=on_resolve, deadline=time.monotonic() + a.budget)
+    try:
+        (runner or run_queue)(b)
+    finally:
+        os.close(lease)
+    lines += [ln for ln in (report.read_text() if report.exists() else "").splitlines()
+              if ln.startswith("roster: ")]
+    if cascade:
+        lines.append(f"roster: CASCADE {len(cascade)} op(s) stay pending: the worktree {a.worktree} "
+                     "is on no origin ref after an earlier refusal; remove it to release them")
+    return lines
+
+
+def editor_check(a):
+    """The editor's refusal at the roster's origin tip, for `enqueue`: one
+    fetch of main and the roster branch, then roster_edit.check_op per line."""
+    ed = load_editor(resolve_editor(a))
+    ref, branch = ed.fetch_target(a.edit_checkout, None, a.branch, None)
+    return lambda argv: ed.check_op(a.edit_checkout, argv, ref, branch)
+
+
+def state_verb(a):
+    """The CLI of the keyed drain's verbs; rc 2 is a refusal."""
+    if a.cmd == "pass":
+        for ln in drain_pass(a):
+            print(ln)
+        return 0
+    if a.cmd == "status":
+        line = status(a.state, a.key)
+        print(line)
+        return 0 if not line.startswith("unknown") else 1
+    if a.cmd == "stats":
+        print(stats(a.state))
+        return 0
+    if a.cmd == "rebaseline":
+        print(f"rebaseline: {rebaseline(a.state)} terminated line(s) recorded")
+        return 0
+    if a.cmd == "pending-stage":
+        print("\n".join(pending_stage_ops(a.state, a.group)))
+        return 0
+    try:
+        check = editor_check(a)
+    except Exception as e:  # noqa: BLE001 - a roster tip that cannot be read refuses the line
+        print(f"enqueue: REFUSED the roster tip is unreadable: {e}", file=sys.stderr)
+        return 2
+    rc, msg = enqueue(a.state, a.line, a.by, check, a.key)
+    print(msg, file=sys.stderr if rc else sys.stdout)
+    return rc
+
+
 def _raises(f):
     try:
         f()
@@ -660,12 +1046,13 @@ def _self_test():
         run_queue(a, python=sys.executable)
         rep = (t / "rep").read_text().strip().split("\n")
         calls = (t / "calls").read_text().strip().split("\n")
+        # gating ops first (the two set-stage lines), queue order within each class
         ck("run: one report line per op", len(rep) == 4)
-        ck("run: moved main retried (first op called twice)", calls[0] == calls[1])
-        ck("run: pushed + readback on append-carry", rep[0].startswith("roster: append-carry G pushed " + sha[:9])
-           and "exact-match-index=[1]" in rep[0])
-        ck("run: refusal reported, not retried", "refused rc=2" in rep[1] and sum("BAD" in c for c in calls) == 1)
-        ck("run: later op still runs", rep[2] == f"roster: set-stage G pushed {sha[:9]}")
+        ck("run: moved main retried (the first op reaching the push called twice)", calls[1] == calls[2], calls)
+        ck("run: pushed + readback on append-carry", rep[2].startswith("roster: append-carry G pushed " + sha[:9])
+           and "exact-match-index=[1]" in rep[2], rep)
+        ck("run: refusal reported, not retried", "refused rc=2" in rep[0] and sum("BAD" in c for c in calls) == 1)
+        ck("run: later op still runs", rep[1] == f"roster: set-stage G pushed {sha[:9]}")
         dl = [x for x in (t / "argv").read_text().split("\n") if x.startswith("drop-carry")]
         ck("run: drop-carry --match reaches the editor as a flag, not a value",
            len(dl) == 1 and dl[0].startswith("drop-carry G --match x.py:1-2 --checkout ")
@@ -1008,10 +1395,333 @@ def _self_test():
         loop_queue(run_a, once=True, python=sys.executable)
         ck("loop: a missing lint clone is re-provisioned from origin, then the pass runs",
            (lc / ".git").exists() and (t / "q.txt").read_text().startswith("#done 1 set-stage G done"))
+    _drain_tests(ck)
     print(f"roster_queue self-test: {n[0]} checks, {len(fails)} failed")
     return 1 if fails else 0
 
 
+STUB_EDITOR = """
+import argparse, pathlib, sys
+LOG = pathlib.Path(%r)
+FAIL = pathlib.Path(%r)
+SELF = "stub"
+class Refuse(Exception):
+    pass
+def parse_op(argv):
+    a = argparse.Namespace(op=argv[0], group=argv[1])
+    return a, (argv[2] if len(argv) > 2 and not argv[2].startswith("--") else None), []
+def make_edit(a, value, rest):
+    def edit(roster, rel):
+        LOG.open("a").write(a.op + " " + a.group + chr(10))
+    return edit
+def batch_edit(edits):
+    results = [None] * len(edits)
+    def edit(roster, rel):
+        for e in edits:
+            e(roster, rel)
+        return True
+    return edit, results
+def fetch_target(checkout, ref, branch, path):
+    return "main", "handoff/x"
+def roster_target(checkout, ref, branch, path):
+    return "main", "handoff/x"
+def write_roster(checkout, ref, branch, wt, path, msg, push, lint, label, edit):
+    LOG.open("a").write("WRITE" + chr(10))
+    if FAIL.exists():
+        return 3
+    edit({}, "r")
+    print("pushed handoff/x at %s")
+    return 0
+if __name__ == "__main__":
+    LOG.open("a").write(sys.argv[1] + " " + sys.argv[2] + chr(10))
+    print("pushed handoff/x at %s")
+"""
+
+
+def _drain_tests(ck):
+    """The keyed drain: class order on both paths, enqueue validation,
+    durable refusals, keys, prune, holds, lease, kill (R11-INSTR-roster-queue)."""
+    import roster_edit
+    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
+    from throwaway_git import throwaway_git_init
+    rel = f"{roster_lib.ROSTERS_DIR}/wave-r12-groups.json"  # no carry cut-over: no legacy read
+    with tempfile.TemporaryDirectory() as td:
+        t = Path(td)
+        repo = t / "repo"
+        env = throwaway_git_init(repo, "-q", "-b", "main")
+        (repo / rel).parent.mkdir(parents=True)
+        (repo / rel).write_text(json.dumps({"groups": [
+            {"group": "G", "issues": [5], "carry": ["alpha one", "beta two"],
+             "resume": {"stage": "in-progress"}},
+            {"group": "H", "issues": [], "resume": {"stage": "not-started"}}]}, indent=1))
+        (repo / roster_lib.DURATIONS).parent.mkdir(parents=True)
+        (repo / roster_lib.DURATIONS).write_text(json.dumps({"sizes_hours": {"S": 1}}))
+        ruling = "dev/programme/triage/r12-batch1.md"  # (b) the enqueue path's triage gate reads it
+        (repo / ruling).parent.mkdir(parents=True)
+        (repo / ruling).write_text("# r12 batch 1\n\n## P1: an accepted carry\nVerdict: ACCEPT -> G (carry)\n\n"
+                                   "## P2: a rejected watcher\nVerdict: REJECT\n")
+        _git("add", "-A", cwd=repo, env=env)
+        _git("commit", "-qm", "r", cwd=repo, env=env)
+        sha = _git("rev-parse", "HEAD", cwd=repo, env=env).stdout.strip()
+        _git("update-ref", "refs/remotes/origin/main", sha, cwd=repo, env=env)
+        log, fail = t / "log", t / "fail"
+        stub = t / "stub_editor.py"
+        stub.write_text(STUB_EDITOR % (str(log), str(fail), sha, sha))
+        book = [f"append-carry G note{i}" for i in range(5)]
+        mixed = book[:3] + ["set-resume G --field next_step go"] + book[3:]
+
+        def run_on(lines, batch):
+            q = t / "q"
+            q.write_text("".join(x + "\n" for x in lines))
+            log.write_text("")
+            run_queue(argparse.Namespace(first="all", last=None, mark=True, batch=batch, queue=str(q),
+                                         report=str(t / "rep"), edit_checkout=str(repo),
+                                         worktree=str(t / "wt"), lint_clone=str(repo), alive=None,
+                                         branch=None, editor=str(stub)), python=sys.executable)
+            return [x for x in log.read_text().splitlines() if x != "WRITE"]
+        want = ["set-resume G"] + [f"append-carry G"] * 5
+        ck("(a) batch: a set-resume queued behind bookkeeping ops is applied first",
+           run_on(mixed, True) == want, log.read_text())
+        ck("(e) a pass of six ops is one write, so one lint gate (the write path lints once)",
+           log.read_text().count("WRITE") == 1)
+        fail.write_text("")
+        ck("(a) fallback: the single-op path after a batch failure keeps the gating-first order",
+           run_on(mixed, True) == want and "fell back" in (t / "rep").read_text(), log.read_text())
+        fail.unlink()
+        ck("(a) null control: bookkeeping alone applies in queue order on both paths",
+           run_on(book, True) == ["append-carry G"] * 5 and run_on(book, False) == ["append-carry G"] * 5
+           and [ln.split()[-1] for ln in (t / "q").read_text().splitlines()] == [f"note{i}" for i in range(5)])
+        ck("(a) the order is gating_first's: queue order within a class, comments dropped",
+           gating_first(["a G x", "# c", "set-stage H done", "b G y", "set-after H G"])
+           == ["set-stage H done", "set-after H G", "a G x", "b G y"])
+
+        # (b) enqueue validates at the roster tip with the editor's own refusals
+        st = t / "state"
+        st.mkdir()
+        (st / QUEUE).write_text("")
+        check = lambda argv: roster_edit.check_op(str(repo), argv, "main", "handoff/audit-r12-roster")  # noqa: E731
+        grp = t / "newgrp.json"
+        newg = {"group": "N", "lane": "l", "source": roster_lib.SOURCES[0], "size": "S", "brief": "b", "files": []}
+        grp.write_text(json.dumps({**newg, "after": ["NOPE"]}))
+        okg = t / "okgrp.json"
+        okg.write_text(json.dumps({**newg, "after": ["G"]}))
+        ck("(b) the editor's own reason: an unknown after-group, and the same group after G passes (null)",
+           "after names no group: ['NOPE']" in (check(["append-group", "N", f"@{grp}"]) or "")
+           and check(["append-group", "N", f"@{okg}"]) is None, check(["append-group", "N", f"@{grp}"]))
+        # (b) check_op runs the write path's triage and privacy gates, not only the op:
+        # each refusal reaches enqueue, and its null (an ACCEPT citation, a scrubbed
+        # path) passes the same gate, so deleting either gate turns its refusal None.
+        rejected = f"proposal P2: a watcher. triage: {ruling}#P2"
+        accepted = f"proposal P1: a carry. triage: {ruling}#P1"
+        hostpath = "evidence in /" + "Users/someone/sweep/run.log"  # built, not spelled
+        ck("(b) check_op: a carry citing a REJECT ruling is refused by the triage gate",
+           "is not an ACCEPT ruling (REJECT)" in (check(["append-carry", "G", rejected]) or ""),
+           check(["append-carry", "G", rejected]))
+        ck("(b) check_op null: the same carry citing its ACCEPT ruling passes",
+           check(["append-carry", "G", accepted]) is None, check(["append-carry", "G", accepted]))
+        ck("(b) check_op: a carry naming a host path is refused by the privacy gate",
+           "scrub the path" in (check(["append-carry", "G", hostpath]) or ""),
+           check(["append-carry", "G", hostpath]))
+        ck("(b) check_op: a resume value naming a host path is refused by the privacy gate",
+           "scrub the path" in (check(["set-resume", "G", hostpath, "--field", "note"]) or ""),
+           check(["set-resume", "G", hostpath, "--field", "note"]))
+        ck("(b) check_op null: the same carry scrubbed passes",
+           check(["append-carry", "G", "evidence in the sweep's run.log"]) is None)
+        before = (st / QUEUE).read_bytes()
+        bad = [("a carry citing a REJECT triage ruling", f"append-carry G {shlex.quote(rejected)}"),
+               ("a carry naming a host path", f"append-carry G {shlex.quote(hostpath)}"),
+               ("a malformed line", "set-stage"), ("a mark-carry by index", "mark-carry G 0 dismissed x"),
+               ("an append-group with an unknown after-group", f"append-group N @{grp}"),
+               ("a wire to an unknown group", "wire-issue NOPE 7"),
+               ("a move-finding the source does not hold", "move-finding G H 99")]
+        for name, line in bad:
+            rc, msg = enqueue(st, line, "self-test", check)
+            ck(f"(b) enqueue refuses {name}: rc 2, a reason, the queue byte-identical",
+               rc == 2 and msg.startswith("REFUSED ") and len(msg) > 9
+               and (st / QUEUE).read_bytes() == before, msg)
+        rc, msg = enqueue(st, "wire-issue G 7", "self-test", check, key="k1", now="2026-12-02T10:00:00Z")
+        q = (st / QUEUE).read_text()
+        ck("(b) a valid line appends exactly one terminated, keyed line (null control)",
+           rc == 0 and q == "wire-issue G 7  # key=k1 class=bookkeeping by=self-test at=2026-12-02T10:00:00Z\n", q)
+        rc, msg = enqueue(st, "wire-issue G 7", "self-test", check, key="k1")
+        ck("(b) the same key queued twice appends nothing", rc == 0 and (st / QUEUE).read_text() == q, msg)
+
+        # (g) a postmerge line and its keyed form are one key
+        pm = f"set-stage G done --at-sha {sha}"
+        ck("(g) `# postmerge <sha>` and `# key=` lines for one merge op parse to one key",
+           line_key(f"{pm}  # postmerge {sha}", 1) == line_key(f"{pm}  # key={postmerge_key(sha, pm)}", 1)
+           == postmerge_key(sha, pm) != postmerge_key(sha, "set-stage G carries-open"))
+        ck("(g) null: an unkeyed line keeps its occurrence key", line_key("set-stage G done", 2) == "2\tset-stage G done")
+
+        # pass: an injected runner resolves each line as told
+        verdict = {}
+
+        def runner(b):
+            with open(b.report, "a") as f:
+                for ln in [x for x in Path(b.queue).read_text().splitlines() if x]:
+                    v = verdict.get(parse_line(ln)[1], "done")
+                    if v == "kill":
+                        raise KeyboardInterrupt
+                    why = "" if v == "done" else v
+                    f.write(f"roster: {ln} {'pushed abc' if v == 'done' else 'refused rc=2 ' + why}\n")
+                    b.on_resolve(ln, "done" if v == "done" else "refused", why)
+        pa = argparse.Namespace(state=str(st), edit_checkout=str(repo), worktree=str(t / "wt"),
+                                lint_clone=str(repo), branch=None, editor=None, budget=450.0)
+        (st / QUEUE).write_text("append-carry G x  # key=b1\nset-stage Z done  # key=z1\nset-stage G done  # key=g1\n")
+        verdict.update(Z="REFUSED: no group Z")
+        out = io.StringIO()
+        with contextlib.redirect_stdout(out):
+            lines = drain_pass(pa, runner=runner)
+        ck("(d) a refusal prints one EVENT line carrying its reason; an applied op prints none (null)",
+           out.getvalue().splitlines() == ["EVENT ROSTER-REFUSED z1 set-stage Z done -- REFUSED: no group Z"],
+           out.getvalue())
+        (st / QUEUE).write_text((st / QUEUE).read_text() + "set-stage H done  # key=h1\n")
+        drain_pass(pa, runner=runner)
+        ck("(d) a refused key's status still prints its reason after a later applied pass",
+           status(st, "z1").startswith("refused key=z1") and "no group Z" in status(st, "z1")
+           and status(st, "h1").startswith("applied key=h1") and status(st, "nope") == "unknown key=nope")
+        ck("stats: the refused share and the gating wait read from the records",
+           stats(st).startswith("refused 1/4 = 25.0% of resolved keys; gating wait median ")
+           and stats(t / "nostate") == "refused 0/0 of resolved keys; gating wait none stamped", stats(st))
+        ck("a resolved key is never re-run, a refusal never retried",
+           drain_pass(pa, runner=runner) == [] and len(records(st)) == 4)
+        recs = [json.loads(x) for x in (st / APPLIED).read_text().splitlines()]
+        ck("records: applied keys carry class and queued/resolved stamps; refused ones live apart",
+           [r["key"] for r in recs] == ["g1", "b1", "h1"] and recs[0]["class"] == "gating"
+           and all(r.get("queued_at") and r.get("resolved_at") for r in recs)
+           and [json.loads(x)["key"] for x in (st / REFUSED).read_text().splitlines()] == ["z1"])
+        # (c) prune: keyed lines drain with no shrink line; a pending legacy line waits for a rebaseline
+        (st / QUEUE).write_text("set-stage H in-progress  # key=h2\n")
+        ck("(c) a pruned queue of keyed lines drains with no shrink line",
+           not any("SHRANK" in x for x in drain_pass(pa, runner=runner)) and "h2" in records(st))
+        (st / QUEUE).write_text("".join(f"append-carry G n{i}  # key=p{i}\n" for i in range(4)))
+        drain_pass(pa, runner=runner)
+        (st / QUEUE).write_text("append-carry G legacy\n")
+        got = drain_pass(pa, runner=runner)
+        ck("(c) a prune with an occurrence-keyed line pending: one QUEUE-SHRANK line, that line waits",
+           len(got) == 1 and got[0].startswith("roster: QUEUE-SHRANK 1") and "1\tappend-carry G legacy" not in records(st), got)
+        ck("(c) ... and a rebaseline releases it (not sticky)",
+           rebaseline(st) == 1 and not any("SHRANK" in x for x in drain_pass(pa, runner=runner))
+           and "1\tappend-carry G legacy" in records(st))
+        # legacy memories still count as resolved
+        (st / "digest/state").mkdir(parents=True)
+        (st / LEGACY_DONE).write_text(json.dumps(["1\tset-stage G old"]))
+        (st / QUEUE).write_text((st / QUEUE).read_text() + "set-stage G old\n")
+        verdict["G"] = "kill"
+        ck("a key the pre-key memory resolved is not re-run", drain_pass(pa, runner=runner) == [])
+        # kill mid-pass: what resolved before the kill is recorded
+        verdict.clear()
+        verdict["H"] = "kill"
+        (st / QUEUE).write_text((st / QUEUE).read_text() + "set-stage G x  # key=k2\nappend-carry H y  # key=k3\n")
+        try:
+            drain_pass(pa, runner=runner)
+        except KeyboardInterrupt:
+            pass
+        ck("a pass killed mid-batch keeps the records written before the kill; the rest stay pending",
+           "k2" in records(st) and "k3" not in records(st))
+        verdict.clear()
+        drain_pass(pa, runner=runner)
+        ck("... and the next pass applies the rest once", "k3" in records(st)
+           and sum(1 for x in (st / APPLIED).read_text().splitlines() if '"k2"' in x) == 1)
+        # CASCADE: a refusal by a worktree on no origin ref stays pending, then runs; an op the
+        # runner never resolved (no report, no mark) stays pending too (the old UNRUN)
+        verdict["G"] = f"refused rc=1 x | /w HEAD 0123456789ab {NO_ORIGIN}; an unpushed edit"
+        (st / QUEUE).write_text((st / QUEUE).read_text() + "set-stage G cas  # key=c1\n")
+        got = drain_pass(pa, runner=runner)
+        cas = "c1" not in records(st) and got[-1].startswith("roster: CASCADE 1 op(s) stay pending")
+        drain_pass(pa, runner=lambda b: None)
+        unrun = "c1" not in records(st)
+        verdict.clear()
+        drain_pass(pa, runner=runner)
+        ck("a refusal by a worktree on no origin ref is CASCADE and stays pending; an unresolved op too; then it runs",
+           cas and unrun and records(st)["c1"]["tag"] == "applied")
+        verdict["G"] = "lint gate: TOTAL: 1"
+        (st / QUEUE).write_text((st / QUEUE).read_text() + "set-stage G lint  # key=c2\n")
+        got = drain_pass(pa, runner=runner)
+        verdict.clear()
+        ck("null: a lint refusal is recorded refused, no CASCADE line",
+           records(st)["c2"]["tag"] == "refused" and not any("CASCADE" in x for x in got))
+        # an unterminated last line waits for its newline
+        (st / QUEUE).write_text((st / QUEUE).read_text() + "append-carry G half")
+        drain_pass(pa, runner=runner)
+        ck("an unterminated last line waits for its newline", not any("half" in k for k in records(st)))
+        # the lease: an out-of-queue writer holds it, nothing runs, the next pass does
+        (st / QUEUE).write_text((st / QUEUE).read_text() + "\n")
+        fd = roster_lib.writer_lease(st, 0)
+        drain_pass(pa, runner=runner)
+        held = not any("half" in k for k in records(st))
+        os.close(fd)
+        drain_pass(pa, runner=runner)
+        ck("no op starts while another writer holds the lease; the next pass runs it",
+           held and any("half" in k for k in records(st)))
+        # holds: wait for main, HOLD-STALE past a day, malformed refused
+        (st / QUEUE).write_text((st / QUEUE).read_text() + "hold dev/x.md set-stage G y\nhold only-a-path\n")
+        got = drain_pass(pa, runner=runner, now=1000.0)
+        hk = "1\thold dev/x.md set-stage G y"
+        ck("a hold waits for its path on main; a malformed hold is refused once",
+           hk not in records(st) and "roster: refused malformed hold line: hold only-a-path" in got
+           and records(st)["1\thold only-a-path"]["tag"] == "refused")
+        ck("a hold past a day is HOLD-STALE",
+           "roster: HOLD-STALE set-stage G y waits on dev/x.md" in drain_pass(pa, runner=runner, now=1000.0 + HOLD_STALE_S + 1))
+        (repo / "dev/x.md").write_text("x")
+        _git("add", "-A", cwd=repo, env=env)
+        _git("commit", "-qm", "x", cwd=repo, env=env)
+        _git("update-ref", "refs/remotes/origin/main", "HEAD", cwd=repo, env=env)
+        drain_pass(pa, runner=runner, now=2000.0)
+        ck("a hold whose path landed runs its op", records(st)[hk]["line"] == "hold dev/x.md set-stage G y")
+        # pending-stage reader (cloud_dispatch's PENDING-STAGE)
+        (st / QUEUE).write_text((st / QUEUE).read_text()
+                                + "set-stage G done  # key=s1\nset-resume H --field stage done  # key=s2\n"
+                                + "set-resume H --field note x  # key=s3\n")
+        ck("pending_stage_ops: a queued set-stage, and set-resume --field stage, are pending stage ops",
+           pending_stage_ops(st, "G") == ["set-stage G done"]
+           and pending_stage_ops(st, "H") == ["set-resume H --field stage done"])
+        drain_pass(pa, runner=runner)
+        ck("pending_stage_ops null: none once applied", pending_stage_ops(st, "G") == [])
+
+        # (f) gating first: postmerge's set-stage done applies before its marks and ends at done
+        r = json.loads((repo / rel).read_text())
+        order = gating_first([f"mark-carry G --match 'alpha one' implemented {sha}",
+                              f"mark-carry G --match 'beta two' implemented {sha}",
+                              f"set-stage G done --at-sha {sha}"])
+        with contextlib.redirect_stdout(io.StringIO()):
+            for ln in order:
+                op, g, v, fl = parse_line(ln)
+                a, value, rest = roster_edit.parse_op([op, g] + ([v] if v else []) + fl + ["--worktree", "-"])
+                roster_edit.apply_op(r, a.op, a.group, value, a.field, a.at_sha, a.match, rel, (), {}, rest)
+                if op == "mark-carry":
+                    roster_edit.close_discharged(r, g, {})
+        ck("(f) set-stage done and two marks in one pass: set-stage first, then the last mark closes it to done",
+           order[0].startswith("set-stage") and roster_lib.groups_of(r)["G"]["resume"]["stage"] == "done",
+           roster_lib.groups_of(r)["G"]["resume"])
+
+        # the refspec spy: no fetch on the drain's path names refs/heads/*
+        seen, real = [], subprocess.run
+
+        def spy(c, *x, **k):
+            if isinstance(c, (list, tuple)) and "fetch" in c:
+                seen.append([w for w in c if w.startswith("+") or w == "main"])
+            return real(c, *x, **k)
+        subprocess.run = spy
+        try:
+            run_on(mixed, False)
+            run_on(mixed, True)
+            for call in (lambda: roster_edit.fetch_target(str(repo), None, None, None),
+                         lambda: roster_edit.fetch_origin(str(repo), ["handoff/audit-r12-roster"])):
+                try:  # the throwaway repository has no origin: the spy reads the argv, not the result
+                    call()
+                except roster_edit.Refuse:
+                    pass
+        finally:
+            subprocess.run = real
+        names = {w.split(":")[0].replace("+refs/heads/", "") if w != "main" else "main"
+                 for ws in seen for w in ws}
+        ck("refspec spy: every fetch on run_queue, the batch and fetch_target names main or the roster branch",
+           bool(seen) and all(ws for ws in seen) and names <= {"main", "handoff/audit-r12-roster"}
+           and not any("*" in w for ws in seen for w in ws), seen)
+        ck("refspecs refuses a glob (null control for the spy)", _raises(lambda: roster_edit.refspecs(["*"])))
+
+
 def main(argv=None):
     if argv is None:
         argv = sys.argv[1:]
@@ -1053,11 +1763,37 @@ def main(argv=None):
     df.add_argument("--edit-checkout", required=True)
     df.add_argument("ref_a")
     df.add_argument("ref_b")
+    for name in ("enqueue", "pass", "status", "rebaseline", "pending-stage", "stats"):
+        sp = sub.add_parser(name)
+        sp.add_argument("--state", default=os.environ.get("HPO_STATE_DIR"),
+                        help="the drain's state directory (default $HPO_STATE_DIR)")
+        if name == "enqueue":
+            sp.add_argument("line", help="one queue line: `<op> <group> ...` or `hold <path> <op ...>`")
+            sp.add_argument("--by", required=True, help="the queuing seat")
+            sp.add_argument("--key", help="the idempotence key (default: derived)")
+        if name in ("enqueue", "pass"):
+            sp.add_argument("--edit-checkout", required=True)
+            sp.add_argument("--branch")
+            sp.add_argument("--editor")
+        if name == "pass":
+            sp.add_argument("--worktree", required=True)
+            sp.add_argument("--lint-clone", required=True)
+            sp.add_argument("--budget", type=float, default=450.0,
+                            help="seconds into the pass past which no single op starts")
+        if name == "status":
+            sp.add_argument("key")
+        if name == "pending-stage":
+            sp.add_argument("group")
     b = sub.add_parser("readback")
     b.add_argument("sha")
     b.add_argument("group")
     b.add_argument("file")
     a = p.parse_args(argv)
+    if a.cmd in ("enqueue", "pass", "status", "rebaseline", "pending-stage", "stats"):
+        if not a.state:
+            print(f"roster_queue {a.cmd}: no --state and no HPO_STATE_DIR", file=sys.stderr)
+            return 2
+        return state_verb(a)
     if a.cmd == "run":
         if a.first != "all" and (a.last is None or not a.first.isdigit()):
             p.error("run needs FIRST LAST, or `all` with --mark")
diff --git a/tools/audit/seat/roster_sync.py b/tools/audit/seat/roster_sync.py
index 16b4e8459a..4de5652cd5 100644
--- a/tools/audit/seat/roster_sync.py
+++ b/tools/audit/seat/roster_sync.py
@@ -642,11 +642,19 @@ def sync(a) -> int:
                          "branch to push; give --roster-ref to write")
         prs, note = load_prs(a.repo, a.pr_state, a.limit)
         print(f"roster_sync: {note}")
-        try:
-            roster_edit.fetch_origin(a.checkout)
+        base_ref = a.roster_ref or "main"
+        base_ref = base_ref[len("origin/"):] if base_ref.startswith("origin/") else base_ref
+        try:  # the ref first: the round branch is named from the roster at origin/<ref>
+            roster_edit.fetch_origin(a.checkout, [base_ref])
+            ref, branch = target(a.checkout, a.roster_ref, a.branch, a.roster_path)
+            try:
+                if branch != base_ref:
+                    roster_edit.fetch_origin(a.checkout, [branch])
+            except roster_edit.Refuse as e:  # a round's first write: no roster branch yet
+                if roster_edit.MISSING_REF not in str(e):
+                    raise
         except roster_edit.Refuse as e:  # not this module's class: it would
             raise Refuse(str(e))         # escape and kill a beat's loop
-        ref, branch = target(a.checkout, a.roster_ref, a.branch, a.roster_path)
         msg = a.message or (f"roster_sync: derive stages from pull requests "
                             f"({SELF})")
         why = ref_privacy.refusal(branch, (("the message", msg),))
diff --git a/tools/audit/seat/state_docs.py b/tools/audit/seat/state_docs.py
index f779b048b5..b92be08094 100644
--- a/tools/audit/seat/state_docs.py
+++ b/tools/audit/seat/state_docs.py
@@ -1360,9 +1360,9 @@ def self_test() -> int:
         calls = []
 
         def racing(n_races):
-            def once(checkout):
-                calls.append(1)
-                return race if len(calls) <= n_races else real_once(checkout)
+            def once(checkout, refs):
+                calls.append(tuple(refs))
+                return race if len(calls) <= n_races else real_once(checkout, refs)
             return once
 
         re_.time.sleep = lambda _s: None
@@ -1375,7 +1375,7 @@ def self_test() -> int:
                 rc = f"raised {type(e).__name__}: {e}"
             ok("sync arm 4: the beat outlives one injected lock race", rc == 0, rc)
             ok("sync arm 4: the race was retried once, not skipped",
-               len(calls) == 2, len(calls))
+               len(calls) == 2, calls)
             calls.clear()
             re_._fetch_once = racing(10 ** 6)
             tipfile.unlink(missing_ok=True)
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index b341f62489..ac75dbc7df 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -3213,6 +3213,7 @@
     "tools/audit/seat/ref_privacy.py",
     "tools/audit/seat/review_packet.py",
     "tools/audit/seat/roster_lib.py",
+    "tools/audit/seat/roster_queue.py",
     "tools/audit/seat/token_ledger.py",
     "tools/audit/seat/topic_grammar.py"
    ],
@@ -7994,22 +7995,26 @@
     "dev/governance/roles/orchestrator.md",
     "dev/governance/roles/standing-merge.md",
     "tests/layout.py",
+    "tools/audit/carry_audit.py",
     "tools/audit/seat/postmerge.py",
     "tools/audit/seat/record_beat.py",
+    "tools/audit/seat/ref_privacy.py",
+    "tools/audit/seat/roster_edit.py",
     "tools/audit/seat/roster_lib.py",
     "tools/audit/seat/roster_queue.py",
     "tools/policy/budget_raise_gate.py"
    ],
    "probes": [
     ".",
+    "<unknown>",
     "tests",
     "tools",
     "tools/audit",
-    "tools/audit/seat",
     "tools/policy"
    ],
    "dirs": [
     "tests",
+    "tools/audit",
     "tools/audit/seat",
     "tools/policy"
    ],
@@ -10247,6 +10252,7 @@
   "roster-queue-runner": {
    "run_sha": "d5cd705b4d2a5ded00be29cdd0c36a43a31afc42011bdb9205b6cf665468041f",
    "files": [
+    "dev/audit/config/scopes.json",
     "tests/layout.py",
     "tests/throwaway_git.py",
     "tools/audit/carry_audit.py",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
