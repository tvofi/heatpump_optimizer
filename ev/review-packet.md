# Review packet #4029
head: fd36affc745570082fae6fc7cb1caf0099d406c5
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143866294321 success
arch-score / arch-score id=143855127523 success
arm id=143835768172 skipped
budget-raise-gate / budget-raise-gate id=143855127645 success
cancel-superseded id=143835763196 success
codeql id=143846846291 skipped
codeql / Analyze (actions) id=143855127206 success
codeql / Analyze (javascript-typescript) id=143855127512 success
codeql / Analyze (python) id=143855127242 success
gate id=143935742743 success
governance id=143846846111 skipped
governance / env-matrix id=143855127247 success
governance / instrument-self-tests id=143855127146 success
governance / policy-docs id=143855127310 success
governance / record id=143855129775 skipped
governance / wave-script id=143855127369 success
hassfest id=143846845842 skipped
hassfest / hassfest id=143855127159 success
kernel-points id=143855129600 skipped
pr-contract id=143856134447 skipped
pr-contract / pr-contract id=143928231087 success
prelude id=143835762728 success
sweep-self id=143938246801 skipped
tests id=143846846112 skipped
tests / arch-instrument id=143872793985 success
tests / briefs id=143855127312 success
tests / browser id=143872793756 success
tests / ci-ratchet id=143928231975 skipped
tests / claims-autofix id=143896994240 skipped
tests / closure-scope id=143855127332 success
tests / closures id=143872793655 success
tests / closures-autofix id=143928231738 skipped
tests / coverage id=143872793862 success
tests / coverage-ratchet id=143897392371 success
tests / fast (3.14, 1/4) id=143872793768 success
tests / fast (3.14, 2/4) id=143872793698 success
tests / fast (3.14, 3/4) id=143872793771 success
tests / fast (3.14, 4/4) id=143872793919 success
tests / graders-head-copy id=143897392353 success
tests / lane-proofs id=143903718852 success
tests / mutation id=143855127287 success
tests / mutation-autofix id=143874914626 skipped
tests / mutation-pins id=143874916237 skipped
tests / nightly-ha id=143872796048 skipped
tests / nightly-status id=143855127302 failure
tests / replay id=143872796977 skipped
tests / typing id=143872793677 success
validate id=143846846391 skipped
validate / validate-hacs id=143855127180 success

## Refusals
none

## Advisories
hot-file: HPO_BUS_TRAIN_STATE is unset, so every merge verdict reads unboarded

## carry_audit at the head
NOTE body item 0e299e45: dismissed:fixed at base a9ff592964
NOTE body item 3f7418db: R11-CARRY-MERGE-TRAIN: R11-CARRY-MERGE-TRAIN resolved on origin/handoff/audit-r11-roster
NOTE body item 9f82a16a: R11-CARRY-MERGE-TRAIN: R11-CARRY-MERGE-TRAIN resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 dev/audit/harnesses/budget_share.py . v10.0.0 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc
             `dev/audit/harnesses/budget_share.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/budget_share.py . v10.0.0 6aee1e5b9277ca4291223fa50a1e3fd9221d8072
             `dev/audit/harnesses/budget_share.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/refresh_covering_reruns.py --repo tvofi/heatpump_optimizer --since 2026-11-28T16:43:18Z --until 2026-12-02T14:17:31Z
             `dev/audit/harnesses/refresh_covering_reruns.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 95e30c6d40
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tools/audit/seat/merge_train.py --self-test
             `tools/audit/seat/merge_train.py` is in the tree at this head
  ok         python3 tools/audit/seat/orchestrator_tick.py --self-test
             `tools/audit/seat/orchestrator_tick.py` is in the tree at this head
  ok         python3 tools/audit/merge_throughput.py --self-test
             `tools/audit/merge_throughput.py` is in the tree at this head
  ok         tests/closure.py select --diff 95e30c6d40
             `tests/closure.py` is in the tree at this head
  ok         tools/ci/gate.py changes the gate itself
             `tools/ci/gate.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tools/ci/gate.py --self-test
             `tools/ci/gate.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD
             `tools/audit/machinery_ratchet.py` is in the tree at this head
  unverified git merge-base --is-ancestor <sha> HEAD
             `git merge-base` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 14 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/harnesses/budget_share.py b/dev/audit/harnesses/budget_share.py
new file mode 100644
index 0000000000..1f4b2bf6a6
--- /dev/null
+++ b/dev/audit/harnesses/budget_share.py
@@ -0,0 +1,111 @@
+#!/usr/bin/env python3
+"""Carry 3 of R11-CARRY-MERGE-TRAIN (design figure M1): of the pull requests
+merged in a range, how many the train's admission routes serial, how many
+for the budget class alone, and of those how many change only
+tests/structure_budgets.json with no cap up -- the entries
+`Train.structure_measured` lets join a batch.
+
+RULE. Per first-parent merge commit M in <from>..<to> whose subject starts
+`Merge pull request #`: the PR's own files are `git diff --name-only
+merge-base(M^1, M^2) M^2`; graders are `merge_fastpath.grader_specs` over the
+workflows at M^1; the classes are `merge_fastpath.file_class(f, graders)` with
+nothing measured, as `Train.admit` called it before carry 3. Serial: any
+class. Budget-only: the class set is exactly {budget}. Structure-only: the
+budget files are exactly tests/structure_budgets.json and
+`budget_raise_gate.raises_between` over the PR (merge base to M^2) reads no
+raise. The bot-head route needs the API and is not counted: a bot-head entry
+with no file class is outside every count here.
+
+NULL CONTROL. `--self-test` classifies a planted file set per row: a lowered
+structure cap is structure-only, a raised one and a second budget file are
+budget-only but not structure-only, a workflow change beside the budget is
+not budget-only.
+
+Usage: budget_share.py <repo-dir> <from-rev> <to-rev> | --self-test
+"""
+import json
+import subprocess
+import sys
+
+
+
+def repo_root(start):
+    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
+    from pathlib import Path
+    here = Path(start).resolve()
+    if here.is_file():
+        here = here.parent
+    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
+    for cand in (here, *here.parents):
+        if (cand / marker).is_file():
+            return cand
+    raise RuntimeError(f"no repository root above {start}")
+
+
+ROOT = repo_root(__file__)
+sys.path[:0] = [str(ROOT / "tools/audit"), str(ROOT / "tools/policy")]
+import merge_fastpath  # noqa: E402
+import budget_raise_gate  # noqa: E402
+
+SB = "tests/structure_budgets.json"
+
+
+def classify(files, graders, raises) -> str:
+    """'batch', 'serial', 'budget-only' or 'structure-only' for one PR."""
+    cls = {c for f in files if (c := merge_fastpath.file_class(f, graders))}
+    if not cls:
+        return "batch"
+    if cls != {"budget"}:
+        return "serial"
+    budgets = [f for f in files if f.endswith("_budgets.json")]
+    return "structure-only" if budgets == [SB] and not raises else "budget-only"
+
+
+def main(argv) -> int:
+    if argv[:1] == ["--self-test"]:
+        g = []
+        rows = [(["a.py", SB], [], "structure-only"), (["a.py", SB], ["x up"], "budget-only"),
+                ([SB, "tests/x_budgets.json"], [], "budget-only"), ([SB, ".github/w.yml"], [], "serial"),
+                (["a.py"], [], "batch")]
+        ok = all(classify(f, g, r) == want for f, r, want in rows)
+        print(f"self-test: {'ok' if ok else 'FAIL'} over {len(rows)} planted rows")
+        return 0 if ok else 1
+    repo, lo, hi = argv
+
+    def git(*a):
+        return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout
+
+    merges = [ln.split(" ", 1) for ln in git("log", "--first-parent", "--format=%H %s", f"{lo}..{hi}").splitlines()
+              if ln.split(" ", 1)[1].startswith("Merge pull request #")]
+    count = {"batch": 0, "serial": 0, "budget-only": 0, "structure-only": 0}
+    names = {"budget-only": [], "structure-only": []}
+    for m, subj in merges:
+        p1, p2 = f"{m}^1", f"{m}^2"
+        mb = git("merge-base", p1, p2).strip()
+        files = git("diff", "--no-renames", "--name-only", mb, p2).split()
+        graders = merge_fastpath.grader_specs(merge_fastpath.workflow_texts(p1, git))
+        raises = []
+        if SB in files:
+            trees = {}
+
+            def ls(sha):
+                trees[sha] = set(git("ls-tree", "-r", "--name-only", sha).splitlines())
+                return sorted(trees[sha])
+
+            def show(sha, path):
+                return git("show", f"{sha}:{path}") if path in trees[sha] else None
+            raises = budget_raise_gate.raises_between(mb, git("rev-parse", p2).strip(), ls, show)[1]
+        c = classify(files, graders, raises)
+        count[c] += 1
+        if c in names:
+            names[c].append(subj.split()[3])
+    serial = count["serial"] + count["budget-only"] + count["structure-only"]
+    print(f"PR merges {lo}..{hi[:10]}: {len(merges)}")
+    print(f"serial by file class: {serial}")
+    print(f"serial for the budget class alone: {count['budget-only'] + count['structure-only']}")
+    print(f"of those, only {SB} with no cap up: {count['structure-only']} {' '.join(names['structure-only'])}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/audit/harnesses/refresh_covering_reruns.py b/dev/audit/harnesses/refresh_covering_reruns.py
new file mode 100644
index 0000000000..b2344ca155
--- /dev/null
+++ b/dev/audit/harnesses/refresh_covering_reruns.py
@@ -0,0 +1,104 @@
+#!/usr/bin/env python3
+"""Carry 2 of R11-CARRY-MERGE-TRAIN (part C's build condition): how many gate
+re-runs `tools/ci/gate.py` `refresh` posted at a gate job that had already
+started after the event the refreshing run answers.
+
+WHY IT EXISTS. The design builds part C only if this count is above zero in the
+window; M2's run counts do not attribute a re-run to `refresh` (the sweep and
+the bot dispatches also re-run gates). This reads attribution from `refresh`'s
+own log: each `RERUN run <id> gate job <job>` line its step printed in a
+`cancel-superseded` job, the job that carries the step.
+
+RULE. Per ci.yml run X created in [--since, --until] with event pull_request
+or pull_request_review, every attempt's `cancel-superseded` job log is read;
+each RERUN line names the gate job re-run, whose `started_at` is read. The
+event instant is X's `created_at` (a re-run attempt of X answers the same
+event). A re-run is COVERING when that gate job started at or after the event
+instant: it already judged a state that included the event.
+
+NULL CONTROL. `--self-test` drives `classify` on a gate started before the
+event (not covering) and one started after (covering); a perturbation that
+swaps the comparison reads both wrong.
+
+Usage: refresh_covering_reruns.py --repo tvofi/heatpump_optimizer
+         --since 2026-11-28T16:43:18Z --until 2026-12-02T14:17:31Z
+       refresh_covering_reruns.py --self-test
+Prints the logs read, RERUN lines found, covering and not-covering counts.
+"""
+import argparse
+import json
+import re
+import subprocess
+import sys
+
+RERUN = re.compile(r"RERUN run (\d+) gate job (\d+): HTTP")
+
+
+def gh(path: str, raw: bool = False):
+    r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
+    if r.returncode:
+        return None
+    return r.stdout if raw else json.loads(r.stdout)
+
+
+def classify(event_at: str, gate_started_at: str) -> str:
+    """ISO-8601 Z strings compare lexically; covering when the gate started at or after the event."""
+    return "covering" if gate_started_at >= event_at else "stale"
+
+
+def runs(repo: str, since: str, until: str) -> list:
+    out, page = [], 1
+    while True:
+        d = gh(f"repos/{repo}/actions/workflows/ci.yml/runs?created={since[:10]}..{until[:10]}&per_page=100&page={page}")
+        if not d or not d.get("workflow_runs"):
+            return out
+        out += [r for r in d["workflow_runs"] if since <= r["created_at"] <= until]
+        page += 1
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--repo")
+    ap.add_argument("--since")
+    ap.add_argument("--until")
+    ap.add_argument("--self-test", action="store_true")
+    a = ap.parse_args()
+    if a.self_test:
+        ok = (classify("2026-12-01T10:00:00Z", "2026-12-01T09:59:00Z") == "stale"
+              and classify("2026-12-01T10:00:00Z", "2026-12-01T10:00:30Z") == "covering"
+              and RERUN.findall("2026 RERUN run 12 gate job 34: HTTP 201\nFAIL rerun run 5 gate job 6: HTTP 403")
+              == [("12", "34")])
+        print(f"self-test: {'ok' if ok else 'FAIL'}")
+        return 0 if ok else 1
+    xs = [r for r in runs(a.repo, a.since, a.until) if r["event"] in ("pull_request", "pull_request_review")]
+    logs = unread = 0
+    counts = {"covering": 0, "stale": 0, "unread-gate": 0}
+    for x in xs:
+        jobs = gh(f"repos/{a.repo}/actions/runs/{x['id']}/jobs?filter=all&per_page=100") or {}
+        for j in jobs.get("jobs", []):
+            if j["name"] != "cancel-superseded" or j.get("conclusion") in (None, "skipped"):
+                continue
+            log = gh(f"repos/{a.repo}/actions/jobs/{j['id']}/logs", raw=True)
+            if log is None:
+                unread += 1
+                continue
+            logs += 1
+            for run_id, job_id in RERUN.findall(log):
+                g = gh(f"repos/{a.repo}/actions/jobs/{job_id}")
+                if not g or not g.get("started_at"):
+                    counts["unread-gate"] += 1
+                    continue
+                c = classify(x["created_at"], g["started_at"])
+                counts[c] += 1
+                if c == "covering":
+                    print(f"COVERING run {x['id']} ({x['event']}, created {x['created_at']}) re-ran run {run_id} "
+                          f"gate job {job_id} started {g['started_at']}")
+    print(f"runs read: {len(xs)} (pull_request + pull_request_review, {a.since}..{a.until})")
+    print(f"cancel-superseded logs read: {logs}; unreadable: {unread}")
+    print(f"refresh re-runs: covering={counts['covering']} stale={counts['stale']} "
+          f"gate-unread={counts['unread-gate']}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/programme/delivery/4029.md b/dev/programme/delivery/4029.md
new file mode 100644
index 0000000000..a5d1c59d18
--- /dev/null
+++ b/dev/programme/delivery/4029.md
@@ -0,0 +1 @@
+- [#4029](https://github.com/tvofi/heatpump_optimizer/pull/4029) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
diff --git a/tests/closures.json b/tests/closures.json
index 21baba1895..b6a7b31390 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -5445,6 +5445,7 @@
    "dev/audit/harnesses/boost_press_tail_walk.py",
    "dev/audit/harnesses/boost_replay_fork_parity.py",
    "dev/audit/harnesses/boost_tail_mutants.py",
+   "dev/audit/harnesses/budget_share.py",
    "dev/audit/harnesses/case_select_p3_gain.py",
    "dev/audit/harnesses/case_select_p3_mutants.py",
    "dev/audit/harnesses/ceiling_probe.py",
@@ -5793,6 +5794,7 @@
    "dev/audit/harnesses/record_api_calls.sh",
    "dev/audit/harnesses/record_batch_measure.py",
    "dev/audit/harnesses/record_burst_replay.py",
+   "dev/audit/harnesses/refresh_covering_reruns.py",
    "dev/audit/harnesses/room_lift_solve.py",
    "dev/audit/harnesses/roster_queue_stale_lint.py",
    "dev/audit/harnesses/sav_reasons_booking.py",
diff --git a/tools/audit/merge_throughput.py b/tools/audit/merge_throughput.py
index 0f52fa1eb4..37627c6a0e 100644
--- a/tools/audit/merge_throughput.py
+++ b/tools/audit/merge_throughput.py
@@ -216,6 +216,23 @@ def _bench_self_test(check) -> None:
           ("retire the chains", {"train": 0, "chain": 1}))
     rs = rows(2, 100, 10)
     b = merge_wait_bench(rs, {100: t0}, {}, None)
+    serial = rows(10, 300, 20) + rows(10, 310, 20)  # 20 serial entries, waits equal by parity
+    fast = [r for r in rows(20, 400, 1) if r["pr"] % 2]  # batch entries the train never routed serial
+    green = {r["pr"]: t0 for r in serial + fast}
+    log = "".join(f"#{r['pr']} serial: budget\n" for r in serial) + "#400 admitted at abc\n"
+    sset = train_serial(log)
+    check("carry 0 bench forced-serial null: the train's serial entries split by parity read retired, "
+          "the fast batched entries left out",
+          (len(sset), forced_serial_null(serial + fast, green, sset)["decision"]), (20, "retire the chains"))
+    check("carry 0 bench forced-serial positive control: a planted 30% chain gain over the same entries reads "
+          "a proposal", forced_serial_null(serial + fast, green, sset, BENCH_PLANTED_GAIN)["decision"],
+          "proposal into P750 and P754")
+    check("carry 0 bench forced-serial: entries the train batched stay out of the null arm (their odd rows "
+          "would read a gain)", forced_serial_null(serial + fast, green, {r["pr"] for r in serial + fast})["decision"],
+          "proposal into P750 and P754")
+    check("carry 0 bench: TRAIN_SERIAL_RE reads admit's and build's serial lines, never a dropped or batch line",
+          train_serial("#5 serial: budget, grader\n#6 serial: conflict onto abcd1234\n#7 dropped to serial: x\n"
+                       "serial: #8 #9\n"), {5, 6})
     check("carry 0 bench: a merge with no GREEN instant is unmatched, never a zero wait",
           (b["waits"], b["unmatched"]), ({"train": [], "chain": [15.0]}, 1))
     log = f"#7 MERGED {'a' * 40}\n#8 OPEN None\nx #9 MERGED {'b' * 40}\n"
@@ -225,6 +242,9 @@ def _bench_self_test(check) -> None:
     check("carry 0 bench: TRAIN_MERGED_RE reads the line `land` writes (its log call and its state read are "
           "in merge_train.py)", ('self.log(f"#{pr} {st}")' in src, '"\\\\(.state) \\\\(.mergeCommit.oid)"' in src),
           (True, True))
+    check("carry 0 bench: TRAIN_SERIAL_RE's lines are the ones merge_train.py writes (admit's route, build's "
+          "conflict)", ('self.log(f"#{pr} serial: {\', \'.join(route)}")' in src,
+                        'self.log(f"#{a[\'pr\']} serial: conflict onto' in src), (True, True))
 
 
 def self_test() -> int:
@@ -1298,6 +1318,38 @@ def merge_wait_bench(rows: list, green_at: dict, by_train: dict, train_skips: in
             "decision": "proposal into P750 and P754" if beats else "retire the chains"}
 
 
+#: `admit`'s serial line (`self.log(f"#{pr} serial: {', '.join(route)}")`) and
+#: `build`'s conflict line: the entries the train routed serial.
+TRAIN_SERIAL_RE = re.compile(r"^#(\d+) serial: ", re.M)
+#: The forced-serial arm's planted chain gain, its positive control: above BENCH_MARGIN.
+BENCH_PLANTED_GAIN = 0.30
+
+
+def train_serial(text: str) -> "set[int]":
+    """Every pull request a train log routed serial."""
+    return {int(m.group(1)) for m in TRAIN_SERIAL_RE.finditer(text)}
+
+
+def forced_serial_null(rows: list, green_at: dict, serial: "set[int]", gain: float = 0.0) -> dict:
+    """Carry 0's null arm, the train forced serial: only the rows the train
+    routed serial (`train_serial`), split against themselves by pull-request
+    parity -- even labelled `train`, odd `chain` -- through the same
+    `merge_wait_bench` rule, which must read retired. With `gain` each odd
+    row's wait is cut by that share: BENCH_PLANTED_GAIN is the positive
+    control, which must read a proposal."""
+    rs = []
+    for r in rows:
+        if r["pr"] not in serial:
+            continue
+        r = dict(r)
+        g = green_at.get(r["pr"])
+        if gain and r["pr"] % 2 and g is not None:
+            start = max(r["verdict_at"], g)
+            r["merged"] = start + (r["merged"] - start) * (1 - gain)
+        rs.append(r)
+    return merge_wait_bench(rs, green_at, {r["pr"]: "serial" for r in rs if r["pr"] % 2 == 0}, None)
+
+
 def render_bench(b: dict) -> str:
     """The benchmark's lines: per path its count, median minutes, wrong merges and refusals."""
     out = []
@@ -1684,6 +1736,10 @@ def flow_main(argv: list[str]) -> int:
         green = {int(k): parse_iso(v) for k, v in json.loads(Path(a.bench_green).read_text()).items()}
         skips = sum(len(b["skips"]) for b in train_batches(log))
         sys.stdout.write(render_bench(merge_wait_bench(mw[0][0], green, train_merged(log), skips)))
+        for label, gain in (("null (train forced serial, split by parity)", 0.0),
+                            (f"planted {int(BENCH_PLANTED_GAIN * 100)}% chain gain (positive control)", BENCH_PLANTED_GAIN)):
+            nb = forced_serial_null(mw[0][0], green, train_serial(log), gain)
+            print(f"bench {label}: n={sum(map(len, nb['waits'].values()))} decision: {nb['decision']}")
         return 0
     text = render_board(board(ctx, until))
     if a.out:
diff --git a/tools/audit/seat/merge_train.py b/tools/audit/seat/merge_train.py
index 5effbbdc15..f1a095de6c 100644
--- a/tools/audit/seat/merge_train.py
+++ b/tools/audit/seat/merge_train.py
@@ -1205,6 +1205,9 @@ def grade_reason(o: str) -> str:
 GRADE_POLICY = (".claude/workflows/policy_lint.mjs", "tools/policy/policy_lint.mjs")
 GRADE_STRUCTURE = "tests/structure.py"
 GRADE_CLOSURES = "tests/closures.json"
+# Carry 3: the one budget file a batch may carry, when it raises nothing and the
+# proof runs structure.py (`Train.structure_measured`); every other budget routes serial.
+STRUCTURE_BUDGETS = "tests/structure_budgets.json"
 # CI's own order (`test -f .claude/workflows/... || test -f tools/policy/...`),
 # so the grade runs the linter the gate would run, at the merge tree's copy.
 POLICY_LINT_REL = next((p for p in GRADE_POLICY if (ROOT / p).is_file()), GRADE_POLICY[-1])
@@ -4241,7 +4244,8 @@ class Train:
         bot = self.bot_tip(h)
         self.run(["git", "fetch", "-q", "origin", h])
         files = self.git("diff", "--no-renames", "--name-only", self.git("merge-base", base, h), h).split()
-        route = sorted({c for f in files if (c := mf.file_class(f, graders))} | ({BOT_ROUTE} if bot else set()))
+        measured = self.structure_measured(pr, h, base, files)
+        route = sorted({c for f in files if (c := mf.file_class(f, graders, measured))} | ({BOT_ROUTE} if bot else set()))
         a = dict(item, pr=pr, head=h, files=files, route=route)
         if route:
             self.log(f"#{pr} serial: {', '.join(route)}")
@@ -4273,6 +4277,29 @@ class Train:
         self.log(f"#{pr} admitted at {h[:8]}")
         return a
 
+    def structure_measured(self, pr: int, h: str, base: str, files: "list[str]") -> frozenset:
+        """The `measured` set `admit` hands `merge_fastpath.file_class` (carry 3):
+        the structure budgets' closure unit, so a head whose only budget change
+        is STRUCTURE_BUDGETS joins the batch, exactly when budget_raise_gate
+        reads no raise at <h> (`raise_hold`, the train's one reading of a
+        raise) and the gate's own selection runs structure.py over the head's
+        merge with <base> (`structure_reaches` on `merge_tree`), so the batch
+        proof grades every cap against the combined tree: a lowered cap beside
+        another entry's growth reddens the proof and drops to serial. Any raise,
+        an unread budget, a conflicting or unread merge, or a selection missing
+        structure.py: the empty set, and the file routes serial as before."""
+        if STRUCTURE_BUDGETS not in files:
+            return frozenset()
+        try:
+            if self.raise_hold(pr, h, files)[0]:
+                return frozenset()
+            m = self.merge_tree(base, h)
+            if m is None or m[1] or not self.structure_reaches(m[0], files):
+                return frozenset()
+        except Stop:
+            return frozenset()
+        return frozenset({_fastpath().closure.unit_of(STRUCTURE_BUDGETS)})
+
     def build(self, base: str, entries: list[dict]) -> tuple[list[dict], list[str], list[dict]]:
         """Proof commits over <base>: P_i is the merge GitHub will make of P_(i-1)
         and entry i's head -- git's own text merge in place of every driver
@@ -9799,11 +9826,14 @@ def _batch_self_test(check) -> None:
                 "led.json": "1\n2\n3\n4\n5\n6\n", ".gitattributes": "led.json merge=led\n",
                 ".github/workflows/t.yml": "      run: |\n        git checkout \"$PINNED\" -- \\\n          'tools/grader.sh'\n",
                 "tools/grader.sh": "g\n",
+                # The structure ratchet's budget: the stub's cap is its `units`
+                # leaf where lower than cap.txt (carry 3's batch arms).
+                STRUCTURE_BUDGETS: '{"units": %d}\n' % cap,
                 # tests/structure.py's entry: the overlap-grade arms drive the
                 # closure rule the gate itself selects the ratchet by.
                 "tests/closures.json": json.dumps({"closures": {
                     "tests/ratchet.py": ["tests/ratchet.py", "units/b"],
-                    "tests/structure.py": ["tests/structure.py"]}})}
+                    "tests/structure.py": ["tests/structure.py", STRUCTURE_BUDGETS]}})}
         for f, t in tree.items():
             (R / f).parent.mkdir(parents=True, exist_ok=True)
             (R / f).write_text(t)
@@ -9832,7 +9862,9 @@ def _batch_self_test(check) -> None:
     def ci(w: dict, sha: str) -> list[dict]:
         L = w["L"]
         units = g(L, "ls-tree", "-r", "--name-only", sha, "units/")[1].split()
-        over = len(units) > int(g(L, "show", f"{sha}:cap.txt")[1] or 0) or sha in w["red"]
+        cap = min(int(g(L, "show", f"{sha}:cap.txt")[1] or 0),
+                  json.loads(g(L, "show", f"{sha}:{STRUCTURE_BUDGETS}")[1] or "{}").get("units", 1 << 30))
+        over = len(units) > cap or sha in w["red"]
         # The --overlap no-jump arm's clock: an entry the world holds PENDING
         # reports its runs in_progress until its head has been polled twice
         # (wait_ci's first poll sees it incomplete, its second green).
@@ -10094,6 +10126,30 @@ def _batch_self_test(check) -> None:
           w["rc"] == 0 and sorted(w["merged"]) == [1, 6]
           and all(any(f"#{n} serial: {c}" in ln for ln in w["lines"])
                   for n, c in ((2, "workflow"), (3, "claim"), (4, "budget"), (5, "grader"))))
+    sb = STRUCTURE_BUDGETS
+    w = go({1: {sb: '{"units": 1}\n'}, 2: {"b.txt": "B\n"}}, base="main")
+    check("structure-budget batching: a head whose only budget change lowers a structure cap joins the batch (no raise, the "
+          "proof's selection runs structure.py) and both merge proved",
+          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and len(w["pushed"]) == 1
+          and not any(ln.startswith("#1 serial") for ln in w["lines"]))
+    w = go({1: {sb: '{"units": 3}\n'}, 2: {"b.txt": "B\n"}}, base="main")
+    check("structure-budget batching null: the same file with a cap up stays serial: budget (raise_hold reads the raise)",
+          any(ln == "#1 serial: budget" for ln in w["lines"]))
+    w = go({1: {sb: '{"units": 1}\n', "tests/x_budgets.json": "{}\n"}, 2: {"b.txt": "B\n"}}, base="main")
+    check("structure-budget batching null: a second budget file beside a lowered structure cap stays serial: budget",
+          any(ln == "#1 serial: budget" for ln in w["lines"]))
+    def unreached(w):  # main's closure table stops selecting structure.py for the budget file
+        (w["R"] / GRADE_CLOSURES).write_text(json.dumps({"closures": {GRADE_STRUCTURE: [GRADE_STRUCTURE]}}))
+        g(w["R"], "commit", "-qam", "structure.py no longer reads its budgets")
+    w = go({1: {sb: '{"units": 1}\n'}, 2: {"b.txt": "B\n"}}, base="main", setup=unreached)
+    check("structure-budget batching null: where the gate's selection would not run structure.py over the "
+          "merge, a lowered structure cap stays serial: budget", any(ln == "#1 serial: budget" for ln in w["lines"]))
+    w = go({1: {sb: '{"units": 1}\n'}, 2: {"units/b": "b\n"}}, base="main")
+    check("structure-budget batching planted pair: a lowered cap beside another entry's growth past it reddens the combined "
+          "proof (both admitted to it) and drops the later entry to serial; only the first merges",
+          len(w["pushed"]) >= 1 and list(w["merged"]) == [1]
+          and any(ln.startswith("#2 dropped to serial: the proof is red") for ln in w["lines"])
+          and not any(ln.startswith("#1 serial") for ln in w["lines"]))
     w = go({1: {"a.txt": "A\n"}, 2: {"a.txt": "B\n"}, 3: {"b.txt": "B\n"}})
     check("an entry that conflicts with one before it goes serial; the rest are proved and merge",
           w["rc"] == 0 and sorted(w["merged"]) == [1, 3] and any("#2 serial: conflict" in ln for ln in w["lines"]))
diff --git a/tools/audit/seat/orchestrator_tick.py b/tools/audit/seat/orchestrator_tick.py
index 94cdbacdf1..5737b44dc6 100644
--- a/tools/audit/seat/orchestrator_tick.py
+++ b/tools/audit/seat/orchestrator_tick.py
@@ -1352,7 +1352,11 @@ class Tick:
         # carry 2): every lane concluded green also reads WAIT while a required one has no run.
         reading = (self._classify_reading(head, runs, getattr(self, "_req_pr", None) or required)
                    if not run and not red and runs and required is not None else None)
-        state = (f"RUN:{','.join(run)}" if run else f"RED:{','.join(red)}" if red else
+        # RED names only the reds classify keeps (`_red`); a gate red it defers
+        # (WAIT beside a busy run) reads RUN, never RED (carry 1 (i)).
+        kept = self._red.get(n, red) if runs is not None else red
+        busy = run + [r for r in red if r not in kept]
+        state = (f"RUN:{','.join(busy)}" if busy else f"RED:{','.join(kept)}" if kept else
                  "GREEN" if reading is not None and reading[0] == "green" else
                  f"WAIT:{','.join(reading[1])}" if reading is not None else "UNJUDGED")
         self.line(S, f"#{n} [{pr.get('headRefName')}] {state}")
@@ -4425,8 +4429,12 @@ def self_test() -> int:
                 mt.Train.classify_at = stub
                 t = tick(prs=[pr_obj(77, H1)], runs_at={H1: [run_obj("gate", conclusion="failure")]})
                 t.one_pr("PRS", pr_obj(77, H1), None, ["gate"])
+                line = [l["text"] for l in t.sections["PRS"] if l["text"].startswith("#77 [")]
+                state = "RED:gate" if want else "RUN:gate"
                 a, f = check(f"carry 9 one_pr: {label}", [
-                    (f"_red[77] is {want}", t._red.get(77) == want)])
+                    (f"_red[77] is {want}", t._red.get(77) == want),
+                    (f"the state line reads {state} (carry 1 (i): RED names only the reds classify keeps)",
+                     [x.split("] ", 1)[-1] for x in line] == [state])])
                 total, failed = total + a, failed + f
         finally:
             mt.Train.classify_at = _was9
diff --git a/tools/ci/gate.py b/tools/ci/gate.py
index c81a0877e7..a2f70f2874 100644
--- a/tools/ci/gate.py
+++ b/tools/ci/gate.py
@@ -378,7 +378,12 @@ def judge(ctx: dict, claim: dict, get, reaches=reaches_custom_components, sleep=
 
 
 def refresh(ctx: dict, get, post) -> tuple[int, list[str]]:
-    """Re-run the `gate` of every completed run at this live head whose latest gate is green."""
+    """Re-run the `gate` of every completed run at this live head whose latest
+    gate is green and started before this run's event: a gate that started at
+    or after it already judged a state holding the event, and its re-run is a
+    deferral red only the sweep clears (carry 2). The event's instant is this
+    run's own `created_at` in the same listing; a listing without this run
+    re-runs every green gate, as before."""
     _, pr, _ = derive(ctx)
     if ctx["event_name"] not in ("pull_request", "pull_request_review") or not pr:
         return 0, ["NOTICE refresh acts on pull_request and review events only"]
@@ -388,7 +393,9 @@ def refresh(ctx: dict, get, post) -> tuple[int, list[str]]:
     if lp["head"]["sha"] != ctx["head"]:
         return 0, [f"NOTICE PR {pr} has moved past {ctx['head'][:12]}; nothing to refresh"]
     rc, log = 0, []
-    for r in ghapi.paginate(f"repos/{ctx['repo']}/actions/workflows/ci.yml/runs", {"head_sha": ctx["head"]}, get=get):
+    runs = list(ghapi.paginate(f"repos/{ctx['repo']}/actions/workflows/ci.yml/runs", {"head_sha": ctx["head"]}, get=get))
+    event_at = next((r.get("created_at") for r in runs if r["id"] == ctx["run_id"]), None)
+    for r in runs:
         if r["id"] == ctx["run_id"] or r["status"] != "completed":
             continue
         g = [j for j in ghapi.paginate(f"repos/{ctx['repo']}/actions/runs/{r['id']}/jobs", {"filter": "latest"}, get=get)
@@ -398,6 +405,9 @@ def refresh(ctx: dict, get, post) -> tuple[int, list[str]]:
         if int(r.get("run_attempt", 1)) >= ATTEMPT_CAP:
             log.append(f"SKIP run {r['id']} at attempt {r['run_attempt']}: push a new commit")
             continue
+        if event_at and (g[0].get("started_at") or "") >= event_at:
+            log.append(f"SKIP run {r['id']}: its gate started {g[0]['started_at']}, at or after this event ({event_at})")
+            continue
         st, _, _ = post(f"repos/{ctx['repo']}/actions/jobs/{g[0]['id']}/rerun")
         log.append(f"{'RERUN' if st in (201, 204) else 'FAIL rerun'} run {r['id']} gate job {g[0]['id']}: HTTP {st}")
         rc |= st not in (201, 204)
@@ -1138,6 +1148,25 @@ def self_test() -> int:
     check("refresh re-runs a completed green gate, never one at the cap, never its own run",
           (rc, posted), (0, [f"repos/{repo}/actions/jobs/9/rerun"]))
     check("refresh at a fork head is a notice", refresh(ctx, fake(lp=fork), None)[0], 0)
+    # Carry 2: a green gate that started at or after this run's event (its own created_at) already
+    # judged the event; only one that started before it is stale and re-run (null control).
+    def gate_started(at):
+        base = fake(runs=[{"id": 50, "status": "completed", "run_attempt": 1},
+                          {"id": 100, "status": "in_progress", "run_attempt": 1, "created_at": "2026-12-01T10:00:00Z"}])
+
+        def get(path, params=None):
+            st, h, body = base(path, params)
+            if path.endswith("/runs/50/jobs"):
+                body = {"jobs": [{**body["jobs"][0], "started_at": at}]}
+            return st, h, body
+        return get
+    for label, at, want in (("a gate started after this run's event is not re-run", "2026-12-01T10:00:30Z", []),
+                            ("null: a gate started at the event's own second is not re-run", "2026-12-01T10:00:00Z", []),
+                            ("null: a gate started before the event is re-run", "2026-12-01T09:59:00Z",
+                             [f"repos/{repo}/actions/jobs/9/rerun"])):
+        posted = []
+        rc, log = refresh(ctx, gate_started(at), lambda p, b=None: (posted.append(p), (201, {}, None))[1])
+        check(f"refresh, carry 2: {label}", (rc, posted), (0, want))
     # GATE-BUSY-REQUEUED-NEEDS: a gate re-run re-queues its skipped needs; the run is then busy() to
     # every other gate until they finish. The constructed two-attempt fixture (attempt 1 every need
     # concluded, attempt 2 `pr-contract / pr-contract` queued) is read through read_api().

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
