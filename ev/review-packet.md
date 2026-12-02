# Review packet #4026
head: 6cb92c0abbad46b3cdaf426a1237eed110c483ff
base: 5b5d86ff383a44e8cb40b7a95c56aad619d40c66

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
arm id=143733958515 skipped
cancel-superseded id=143733973826 queued
prelude id=143733973423 queued

## Refusals
none

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tests/ci_ratchet.py --self-test
             `tests/ci_ratchet.py` is in the tree at this head
  ok         python3 -I tools/audit/seat/review_packet.py --self-test
             `tools/audit/seat/review_packet.py` is in the tree at this head
  ok         python3 -I dev/audit/harnesses/probe_verdict_census.py --seat-dir <DIR>/tools/audit/seat --max 20
             `dev/audit/harnesses/probe_verdict_census.py` is in the tree at this head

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
diff --git a/dev/audit/harnesses/probe_verdict_census.py b/dev/audit/harnesses/probe_verdict_census.py
new file mode 100644
index 0000000000..80161c4931
--- /dev/null
+++ b/dev/audit/harnesses/probe_verdict_census.py
@@ -0,0 +1,84 @@
+#!/usr/bin/env python3
+"""Every review verdict that sits only on a probe ref, and whether a review packet finds it.
+
+    python3 dev/audit/harnesses/probe_verdict_census.py --seat-dir DIR [--max N]
+
+Run in a clone whose `origin` is the repository. The set is a rule's output:
+every `refs/heads/probe/rev-<pr>-<nonce>` ref `git ls-remote origin` lists
+(cloud_relay.sh's review probe, carrying `verdict.md`) whose first line,
+parsed by `proof_watch.parse_verdict`, names a head that no commit of
+`verdict/<pr>` names in its VERDICT.md. For each (pr, head) of that set (the
+first N with `--max`), `previous_verdict(pr, head)` of the `review_packet.py`
+under DIR is called: a None renders a later round's packet `full` though a
+verdict on that head exists (R11-CARRY-MACHINERY-CHECK carry 4).
+
+Null control, printed on the same run: the newest head each `verdict/<pr>`
+tip names, which every copy of `previous_verdict` must find.
+
+Prints one `probe-only: pr P head H found|MISSED` line per member and
+RESULT lines: probe_refs, probe_only, found, missed, verdict_ref_found,
+verdict_ref_missed. Exit 0 always: an enumerator, not a gate.
+"""
+from __future__ import annotations
+
+import argparse
+import re
+import subprocess
+import sys
+from collections import defaultdict
+
+
+def git(*a: str) -> str:
+    return subprocess.run(["git", *a], capture_output=True, text=True).stdout
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--seat-dir", required=True)
+    ap.add_argument("--max", type=int, default=0)
+    a = ap.parse_args()
+    sys.path.insert(0, a.seat_dir)
+    import proof_watch
+    import review_packet
+
+    probes, verdicts = defaultdict(list), {}
+    for ln in git("ls-remote", "origin", "refs/heads/probe/rev-*", "refs/heads/verdict/*").splitlines():
+        sha, ref = ln.split("\t")
+        m = re.fullmatch(r"refs/heads/probe/rev-(\d+)-[0-9a-f]+", ref)
+        if m:
+            probes[int(m.group(1))].append(sha)
+        m = re.fullmatch(r"refs/heads/verdict/(\d+)", ref)
+        if m:
+            verdicts[int(m.group(1))] = sha
+    shas = sorted({s for v in probes.values() for s in v} | set(verdicts.values()))
+    for i in range(0, len(shas), 200):
+        subprocess.run(["git", "fetch", "-q", "origin", *shas[i:i + 200]], capture_output=True)
+
+    def head_of(text: str) -> "str | None":
+        v = proof_watch.parse_verdict(text.splitlines()[0]) if text.strip() else None
+        return v[1] if v else None
+
+    named = {pr: [head_of(git("show", f"{c}:VERDICT.md")) for c in git("log", "--format=%H", tip).split()]
+             for pr, tip in verdicts.items()}
+    members = sorted({(pr, h) for pr, ss in probes.items() for s in ss
+                      if (h := head_of(git("show", f"{s}:verdict.md"))) and h not in named.get(pr, ())})
+    sample = members[:a.max] if a.max else members
+    found = 0
+    for pr, h in sample:
+        hit = review_packet.previous_verdict(pr, h) is not None
+        found += hit
+        print(f"probe-only: pr {pr} head {h} {'found' if hit else 'MISSED'}")
+    controls = [(pr, next(h for h in hs if h)) for pr, hs in sorted(named.items()) if any(hs)]
+    controls = controls[:len(sample)] if a.max else controls
+    ctl_found = sum(review_packet.previous_verdict(pr, h) is not None for pr, h in controls)
+    print(f"RESULT probe_refs={sum(map(len, probes.values()))}")
+    print(f"RESULT probe_only={len(members)}")
+    print(f"RESULT found={found}")
+    print(f"RESULT missed={len(sample) - found}")
+    print(f"RESULT verdict_ref_found={ctl_found}")
+    print(f"RESULT verdict_ref_missed={len(controls) - ctl_found}")
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/dev/programme/delivery/4026.md b/dev/programme/delivery/4026.md
new file mode 100644
index 0000000000..f554df0c1e
--- /dev/null
+++ b/dev/programme/delivery/4026.md
@@ -0,0 +1 @@
+- [#4026](https://github.com/tvofi/heatpump_optimizer/pull/4026) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
diff --git a/tests/ci_ratchet.py b/tests/ci_ratchet.py
index 21ad86168d..93e7a8e6d8 100644
--- a/tests/ci_ratchet.py
+++ b/tests/ci_ratchet.py
@@ -787,19 +787,27 @@ def job_price(walls: list[float], reference: "list[float] | None") -> float:
     return statistics.median(kept) if reference else min(kept)
 
 
-def critical_path_minutes(runs_json: Path, stat: str = "grade") -> float:
+def critical_path_minutes(runs_json: Path, stat: str = "grade",
+                          unread: "list[str] | None" = None) -> float:
     """window_work_minutes over runs.json's push runs, newest first. Graded
     over the newest PUSH_WINDOW; recorded (`stat="record"`, over a wider
     `--gather-runs --window N`) at the largest value any PUSH_WINDOW
     consecutive runs of it read -- the budget's headroom is the statistic's
-    own window-to-window spread, never one window's luck."""
+    own window-to-window spread, never one window's luck.
+
+    The grade is a process check (loop-study card L3, the owner's 11-11
+    "advisory on a push to main"). A window run whose jobs cannot be read
+    (_walk's refusal) is left out with an `unread` line appended to <unread>,
+    never red. The completed runs newer than it are the grades that already
+    read it, so its third consecutive grade escalates
+    (tools/audit/seat/unread.py). A record refuses at once."""
     runs = sorted(json.loads(runs_json.read_text())["workflow_runs"],
                   key=lambda r: r.get("created_at") or "", reverse=True)
     if stat == "record":
         spans = [runs[i:i + PUSH_WINDOW]
                  for i in range(max(1, len(runs) - PUSH_WINDOW + 1))]
     else:
-        spans = [runs[:PUSH_WINDOW]]
+        spans = [_unread_left_out(runs[:PUSH_WINDOW], unread)]
     values = [v for v in map(window_work_minutes, spans) if v is not None]
     if not values:
         raise SystemExit("ci-ratchet: no completed push CI or Tests runs in "
@@ -808,8 +816,29 @@ def critical_path_minutes(runs_json: Path, stat: str = "grade") -> float:
     return max(values)
 
 
+def _unread_left_out(window: list, unread: "list[str] | None") -> list:
+    """<window> less each run _walk refuses, its unread line appended to
+    <unread>; the refusal itself, escalated, at its third consecutive grade."""
+    sys.path.insert(0, str(ROOT / "tools" / "audit" / "seat"))
+    import unread as l3  # noqa: E402
+    kept = []
+    for i, r in enumerate(window):
+        try:
+            _walk(r)
+        except SystemExit as exc:
+            grade = 1 + sum(1 for n in window[:i] if n.get("status") == "completed")
+            why = str(exc).removeprefix("ci-ratchet: ").removesuffix(" (fail closed)")
+            if l3.escalated(grade):
+                raise SystemExit(l3.line("ci-ratchet", why, grade))
+            if unread is not None:
+                unread.append(l3.line("ci-ratchet", why, grade))
+            continue
+        kept.append(r)
+    return kept
+
+
 def derive(metrics_dir: Path, runs_json: Path | None,
-           record: bool = False) -> dict[str, float]:
+           record: bool = False, unread: "list[str] | None" = None) -> dict[str, float]:
     derived: dict[str, float] = dict(archscore_metrics())
     events = read_metrics(metrics_dir)
     push_runs = [rows for (event, _), rows in events.items()
@@ -832,7 +861,7 @@ def derive(metrics_dir: Path, runs_json: Path | None,
         derived["script_runs_full_case_pr"] = max(full_pr)
     if runs_json is not None:
         derived["critical_path_minutes"] = critical_path_minutes(
-            runs_json, "record" if record else "grade")
+            runs_json, "record" if record else "grade", unread)
     return derived
 
 
@@ -1189,6 +1218,36 @@ def self_test() -> int:
         cp, msg = safe(lambda: critical_path_minutes(f))
         ck("an all-umbrella window, titled `CI code ...` by run-name, is measured "
            "by workflow path (its fastest run's 31)", cp == 31.0, msg or f"got {cp}")
+        # L3 (R11-CARRY-MACHINERY-CHECK): a run in the push window whose jobs
+        # cannot be read is UNREAD on the grade, never red, until the third
+        # consecutive grade that reads it; the newer completed runs are the
+        # grades that already read it. A record still refuses.
+        good = [ci_run(i, f"2026-10-22T{i:02d}:00:00Z", f"2026-10-22T{i:02d}:{30 + i:02d}:00Z")
+                for i in range(1, 9)]
+        bad = ci_run(50, "2026-10-22T09:00:00Z", "x", jobs=False)
+        for newer, want_red in ((0, False), (1, False), (2, True), (5, True)):
+            later = [ci_run(60 + k, f"2026-10-22T{10 + k:02d}:00:00Z", f"2026-10-22T{10 + k:02d}:31:00Z")
+                     for k in range(newer)]
+            f.write_text(json.dumps({"workflow_runs": good + [bad] + later}))
+            seen: list = []
+            cp, msg = safe(lambda: critical_path_minutes(f, unread=seen))
+            grade = newer + 1
+            if want_red:
+                ck(f"an unreadable run read by its grade {grade} escalates (fail closed)",
+                   cp is None and "escalated (fail closed)" in msg and "push run 50" in msg,
+                   msg or f"got {cp} unread={seen}")
+            else:
+                ck(f"an unreadable run read by its grade {grade} prints unread and grades the rest (31)",
+                   cp == 31.0 and len(seen) == 1 and f"unread ({grade} of 3" in seen[0]
+                   and "push run 50" in seen[0], msg or f"got {cp} unread={seen}")
+        f.write_text(json.dumps({"workflow_runs": good + [bad]}))
+        msg = refused(lambda: critical_path_minutes(f, "record", unread=[]))
+        ck("null: a record over an unreadable run still refuses at once",
+           "fail closed" in msg and "push run 50" in msg, msg or "no refusal")
+        f.write_text(json.dumps({"workflow_runs": [bad]}))
+        msg = refused(lambda: critical_path_minutes(f, unread=[]))
+        ck("null: a window whose every run is unread still refuses (nothing graded)",
+           "fail closed" in msg, msg or "no refusal")
         ck("a ci.yml run is kind CI whatever its title, a ref suffix included",
            run_kind({"name": "anything", "path": ".github/workflows/ci.yml@refs/heads/main"}) == "CI"
            and run_kind({"name": "CI", "path": ".github/workflows/card.yml"}) is None,
@@ -1599,7 +1658,10 @@ def main(argv: list[str] | None = None) -> int:
             print(f"ci-ratchet: refusing the budget table: {p}",
                   file=sys.stderr)
         return 1
-    derived = derive(metrics_dir, runs_json, record=record_reason is not None)
+    unread: list[str] = []
+    derived = derive(metrics_dir, runs_json, record=record_reason is not None, unread=unread)
+    for u in unread:
+        print(f"::warning::{u}")
     if record_reason is not None:
         head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                               capture_output=True, text=True,
diff --git a/tests/closures.json b/tests/closures.json
index 28949aacaa..afcffd95d6 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -5306,6 +5306,7 @@
    "tools/audit/seat/toolchain.py",
    "tools/audit/seat/toolchain_selftest.py",
    "tools/audit/seat/topic_grammar.py",
+   "tools/audit/seat/unread.py",
    "tools/audit/seat/verdict_audit.py",
    "tools/policy/budget_raise_gate.py",
    "tools/policy/figure_lint.mjs",
@@ -5385,6 +5386,7 @@
    "dev/audit/harnesses/owner_only_mutants.py",
    "dev/audit/harnesses/prepr_6d_arms.py",
    "dev/audit/harnesses/prepr_slot_nested.py",
+   "dev/audit/harnesses/probe_verdict_census.py",
    "dev/audit/harnesses/pulse_replay.py",
    "dev/audit/harnesses/r10_2205_replay_cost_arms.py",
    "dev/audit/harnesses/r10_advisor_degree.py",
diff --git a/tools/audit/seat/review_packet.py b/tools/audit/seat/review_packet.py
index e2f60214cf..6c4a4d4235 100644
--- a/tools/audit/seat/review_packet.py
+++ b/tools/audit/seat/review_packet.py
@@ -20,7 +20,7 @@ same facts is byte-identical.
 A LATER ROUND IS ITS DELTA (tvofi, 2026-11-09; fix-review.md step 12). With
 `--reviewed-head <rh>` (`bus.sh dispatch` passes its own), the packet holds
 `git diff <rh> <head>` and the VERDICT.md of the latest verdict/<pr> commit
-whose first line names <rh>, in place of the three-dot diff. A first round, an
+(else the verdict.md of the newest probe/rev-<pr>-* ref) whose first line names <rh>, in place of the three-dot diff. A first round, an
 <rh> that is not an ancestor of the head, or one no verdict names keeps the
 three-dot diff and says which (`review_scope`).
 
@@ -100,6 +100,7 @@ sys.path.insert(0, str(ROOT / "tools" / "audit" / "seat"))
 import proof_watch  # noqa: E402  (the one Python reader of the verdict grammar)
 import ref_privacy  # noqa: E402
 import topic_grammar  # noqa: E402  (the handoff topics a PR branch carries)
+import unread  # noqa: E402  (L3: an unreadable process input is unread, escalating after three)
 
 class Unavailable(Exception):
     """The packet's INPUTS are absent in this seat, not its facts bad.
@@ -231,9 +232,11 @@ def introduced_reading(head: str, base: str, read=None, git_read=None) -> tuple[
     merge_train.introduced_at: the one rule, which `classify --pr` reads too: one
     filtered check-run read and one job-step read of the head through `gh`, and
     only the listing when its job is not red; no merge-base job is read. A scope
-    git cannot read counts every red. A head input with no reading (unreadable, a
-    job-level cancelled, a job still running) is ([], "unreadable: ..."), which
-    `build` refuses: fail closed. `git_read(*args)` replaces git (stdout or None)."""
+    git cannot read counts every red. A job still running is ([], "pending: ..."),
+    which dispatches marked pending (PC-1113-15): the reviewer's bounded CI wait
+    and `classify --pr`'s WAIT carry the fail-closed read. A head input with no
+    reading (unreadable, a job-level cancelled) is ([], "unreadable: ..."), which
+    `build` reads by its unread count (L3). `git_read(*args)` replaces git (stdout or None)."""
     import merge_train
     read = read or gh
 
@@ -266,17 +269,30 @@ def introduced_reading(head: str, base: str, read=None, git_read=None) -> tuple[
     except ValueError as e:
         return [], f"unreadable: {e}: an introduced red cannot be ruled out (fail closed)"
     if names is None:
-        return [], f"unreadable: {how} has not concluded: an introduced red cannot be ruled out (fail closed)"
+        return [], (f"pending: {how} has not concluded: the reviewer's bounded CI wait reads it "
+                    "before a merge verdict, and classify --pr reads WAIT until it concludes")
     return names, how
 
 
-def ci_facts(pr: int, head: str, base: str, read=None, git_read=None) -> dict:
+def ci_facts(pr: int, head: str, base: str, read=None, git_read=None, state: Path | None = None) -> dict:
     """gather's check-run keys at <head>: the gate digest, classify's reading of
-    a required red, and the INTRODUCED reading scoped by <base>; `read` replaces gh."""
+    a required red, and the INTRODUCED reading scoped by <base>; `read` replaces gh.
+    With <state> (gather's `unread_state()`), the INTRODUCED read's consecutive
+    unread count on <pr> (unread.tally), which `build` reads; without it, none,
+    and an unreadable read refuses at once."""
     read = read or gh
     gate = gate_digest(read(f"repos/{REPO}/commits/{head}/check-runs?per_page=100").get("check_runs", []))
-    return {"gate": gate, "required_read": required_reading(pr, head) if set(gate[2]) & set(REQUIRED) else None,
-            "introduced": introduced_reading(head, base, read, git_read)}
+    intro = introduced_reading(head, base, read, git_read)
+    facts = {"gate": gate, "required_read": required_reading(pr, head) if set(gate[2]) & set(REQUIRED) else None,
+             "introduced": intro}
+    if state is not None:
+        facts["introduced_unread"] = unread.tally(state, f"introduced-red:{pr}", intro[1].startswith("unreadable"))
+    return facts
+
+
+def unread_state() -> Path:
+    """The clone's unread counts (unread.tally), in its git directory: never tracked."""
+    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")) / "hpo-unread.json"
 
 
 def head_named(body: str, head: str, base: str) -> bool:
@@ -453,21 +469,42 @@ def verdict_merge_head(sha: str, read=None) -> str | None:
     return v[1] if v and v[0] == "merge" else None
 
 
+def probe_tips(listing: str, pr: int) -> list[str]:
+    """The tips of <pr>'s review probe refs in `git ls-remote` output: cloud_relay.sh's
+    `probe/rev-<pr>-<nonce 8>`, never another pull request's or a topic's `probe/revt-`."""
+    rx = re.compile(rf"^([0-9a-f]{{40}})\trefs/heads/probe/rev-{pr}-[0-9a-f]+$")
+    return [m.group(1) for m in map(rx.match, listing.splitlines()) if m]
+
+
+def verdict_text(sha: str, show) -> str:
+    """A verdict commit's text: VERDICT.md on a verdict/<pr> commit, else the
+    verdict.md a probe ref carries (cloud_relay.sh); "" when neither is there.
+    `show(sha, path)` returns the file's text or ""."""
+    return show(sha, "VERDICT.md") or show(sha, "verdict.md")
+
+
 def previous_verdict(pr: int, rh: str, shas=None, read=None) -> str | None:
-    """VERDICT.md of the newest verdict/<pr> commit whose first line names <rh>,
-    parsed by `proof_watch.parse_verdict`; None when no verdict names it or the
-    ref is absent. An unreadable ref is UNAVAILABLE, never read as no verdict."""
+    """The verdict text of the newest verdict/<pr> commit whose first line names
+    <rh>, else of the newest review probe ref (probe/rev-<pr>-*) naming it -- a
+    handoff review's or a round whose verdict was never relayed to verdict/<pr>
+    (PR 3602's rounds 2 and 3) -- parsed by `proof_watch.parse_verdict`; None
+    when none names it. An unreadable ref is UNAVAILABLE, never read as no verdict."""
     if shas is None:
-        r = subprocess.run(["git", "ls-remote", "origin", f"refs/heads/verdict/{pr}"],
+        r = subprocess.run(["git", "ls-remote", "origin", f"refs/heads/verdict/{pr}",
+                            f"refs/heads/probe/rev-{pr}-*"],
                            cwd=repo(), capture_output=True, text=True)
         if r.returncode:
-            raise Unavailable(f"git ls-remote verdict/{pr}: {r.stderr.strip()[:200]}")
-        tip = r.stdout.split()[:1]
-        if not tip:
-            return None
-        git("fetch", "-q", "origin", f"refs/heads/verdict/{pr}")
-        shas = git("log", "--format=%H", tip[0]).split()
-    read = read or (lambda s: git("show", f"{s}:VERDICT.md", check=False))
+            raise Unavailable(f"git ls-remote verdict/{pr} probe/rev-{pr}-*: {r.stderr.strip()[:200]}")
+        tip = [ln.split("\t")[0] for ln in r.stdout.splitlines() if ln.endswith(f"\trefs/heads/verdict/{pr}")]
+        probes = probe_tips(r.stdout, pr)
+        shas = []
+        if tip:
+            git("fetch", "-q", "origin", f"refs/heads/verdict/{pr}")
+            shas = git("log", "--format=%H", tip[0]).split()
+        if probes:
+            git("fetch", "-q", "origin", *probes)
+            shas += git("log", "--no-walk", "--format=%H", *probes).split()
+    read = read or (lambda s: verdict_text(s, lambda c, p: git("show", f"{c}:{p}", check=False)))
     for sha in shas:
         text = read(sha)
         v = proof_watch.parse_verdict(text.splitlines()[0]) if text.strip() else None
@@ -485,7 +522,7 @@ def review_scope(rh: str | None, head: str, verdict: str | None, is_anc) -> tupl
     if not is_anc(rh, head):
         return "full", f"the reviewed head {rh} is not an ancestor of {head}, so its delta is no later round's"
     if verdict is None:
-        return "full", f"no verdict on verdict/<pr> names the reviewed head {rh}, so there is no finding to confirm resolved"
+        return "full", f"no verdict on verdict/<pr> or a probe/rev-<pr>-* ref names the reviewed head {rh}, so there is no finding to confirm resolved"
     return "delta", f"later round over the reviewed head {rh}"
 
 
@@ -726,14 +763,20 @@ def build(facts: dict) -> tuple[list[str], list[str], str]:
     for n in intro:
         refusals.append(f"introduced-red: INTRODUCED `{n}`: a step of the non-required instrument-self-tests job red at "
                         f"{head} that the diff's scope reaches ({intro_why}), a finding of this pull request (fix-review.md)")
+    intro_adv = [f"introduced-red: {intro_why}"] if intro_why.startswith("pending") else []
     if intro_why.startswith("unreadable"):
-        refusals.append(f"introduced-red: {intro_why}")
+        n = facts.get("introduced_unread")
+        if n is None:
+            refusals.append(f"introduced-red: {intro_why}")
+        else:
+            why = intro_why.removeprefix("unreadable: ").removesuffix(" (fail closed)")
+            (refusals if unread.escalated(n) else intro_adv).append(unread.line("introduced-red", why, n))
     for w in facts["host"]:
         refusals.append(f"host-path: {w}")
     refusals += facts.get("unlanded", [])
     if facts.get("handoff"):
         refusals.append(f"handoff-not-applied: {facts['handoff']}")
-    advisories = [a for a in facts.get("advisories", [])] + owed_adv
+    advisories = [a for a in facts.get("advisories", [])] + owed_adv + intro_adv
     parts = [
         f"# Review packet #{facts['pr']}",
         f"head: {head}", f"base: {facts['base']}", "",
@@ -791,7 +834,7 @@ def gather(a) -> dict:
         rref = fetch_roster_ref(None)
         on_roster, carries_at = roster_carry_reader(handoff_topics(branch), rref)
         unlanded = unlanded_carries(cites, carries_at, on_roster)
-    ci = ci_facts(a.pr, head, base)
+    ci = ci_facts(a.pr, head, base, state=unread_state())
     gate = ci["gate"]
     crc, cout = tool([sys.executable, "-I", "tools/audit/carry_audit.py", "check", "--body", "{BODY}"], body)
     frc, fout = tool(["node", "tools/policy/figure_lint.mjs", "--pr-body", "{BODY}", "--at", head], body)
@@ -1091,6 +1134,23 @@ def _self_test() -> int:
           previous_verdict(7, RH, ["s3", "s0", "s2", "s1"], vs.get) == pv
           and previous_verdict(7, B, ["s3", "s0", "s2", "s1"], vs.get) is None
           and previous_verdict(7, RH, [], vs.get) is None)
+    # R11-CARRY-MACHINERY-CHECK carry 4: PR 3602's rounds 2 and 3 were rendered
+    # full because their previous verdicts sit on probe refs (cloud_relay.sh's
+    # probe/rev-<pr>-<nonce 8>, carrying verdict.md), not on verdict/3602.
+    listing = ("13ade0bbbdda4ee4b61517dd128e9290715526e5\trefs/heads/probe/rev-3602-22e68b73\n"
+               "a372289a882463be87710f5706a5af7c87da42df\trefs/heads/probe/rev-3602-2bc4850d\n"
+               "0000000000000000000000000000000000000001\trefs/heads/probe/rev-36021-2bc4850d\n"
+               "0000000000000000000000000000000000000002\trefs/heads/probe/revt-3602-2bc4850d\n")
+    check("probe_tips: the probe/rev-<pr>-* tips of one pull request, never another's or a topic probe's",
+          probe_tips(listing, 3602) == ["13ade0bbbdda4ee4b61517dd128e9290715526e5",
+                                        "a372289a882463be87710f5706a5af7c87da42df"])
+    files = {("p1", "verdict.md"): pv, ("v1", "VERDICT.md"): f"Fix review: merge {H}\n"}
+    show = lambda s, f: files.get((s, f), "")  # noqa: E731
+    check("verdict_text: a verdict ref's VERDICT.md, else a probe ref's verdict.md; neither is empty",
+          verdict_text("p1", show) == pv and verdict_text("v1", show).startswith("Fix review: merge")
+          and verdict_text("x", show) == "")
+    check("previous_verdict reads a probe ref's verdict.md naming <rh> after the verdict ref's commits",
+          previous_verdict(7, RH, ["v1", "p1"], lambda s: verdict_text(s, show)) == pv)
 
     # EVIDENCE IS NEVER WITHHELD: a refusal still writes the packet, except the
     # one signal a written packet would defeat.
@@ -1555,17 +1615,53 @@ def _self_test() -> int:
           and [r.split("`")[1] for r in build({**clean, "introduced": got})[0]] == got[0])
     got = introduced_reading(H, B, reader(hang)[0], hang_git)
     check("a cancelled step inside a failed job is INTRODUCED", got[0] == ["hang"])
-    for why, concl in (("a job-level cancelled", "cancelled"), ("a job still running", "in_progress")):
-        read, reads = reader(hang, head_concl=concl)
-        if concl == "in_progress":
-            def read(path, _r=read):
-                got = _r(path)
-                for r in got.get("check_runs") or ():
-                    r["status"], r["conclusion"] = "in_progress", None
-                return got
-        got = introduced_reading(H, B, read, hang_git)
-        check(f"fail closed: {why} at the head refuses introduced-red, never reads clean",
-              got[0] == [] and refused("introduced-red", introduced=got))
+    got = introduced_reading(H, B, reader(hang, head_concl="cancelled")[0], hang_git)
+    check("fail closed: a job-level cancelled at the head, with no unread count, refuses introduced-red",
+          got[0] == [] and got[1].startswith("unreadable") and refused("introduced-red", introduced=got))
+    read, reads = reader(hang)
+
+    def running(path, _r=read):
+        got = _r(path)
+        for r in got.get("check_runs") or ():
+            r["status"], r["conclusion"] = "in_progress", None
+        return got
+    got = introduced_reading(H, B, running, hang_git)
+    r_p, adv_p, t_p = build({**clean, "introduced": got})
+    check("PC-1113-15: a job still running dispatches, the packet marked `introduced-red: pending`, never read clean",
+          got[0] == [] and got[1].startswith("pending") and r_p == []
+          and any(a.startswith("introduced-red: pending") for a in adv_p) and "introduced-red: pending" in t_p)
+    # L3: an unreadable head read is unread, never red, until its third
+    # consecutive result on one pull request (tools/audit/seat/unread.py).
+    unread_got = introduced_reading(H, B, reader(hs, broken=("/jobs/1",))[0], census)
+    for n, red in ((1, False), (2, False), (3, True)):
+        r_u, adv_u, _ = build({**clean, "introduced": unread_got, "introduced_unread": n})
+        if red:
+            check("L3: the third consecutive unread introduced-red read escalates, refusing",
+                  len(r_u) == 1 and r_u[0].startswith("introduced-red: unread 3 consecutive times, escalated"))
+        else:
+            check(f"L3: unread introduced-red read {n} of 3 is an advisory, not a refusal",
+                  r_u == [] and any(a.startswith(f"introduced-red: unread ({n} of 3") for a in adv_u))
+    import unread as l3  # the module: _self_test binds `unread` to a local
+    check("unread: results 1 and 2 pass, the third escalates; the lines say not red / fail closed",
+          [l3.escalated(n) for n in (1, 2, 3, 4)] == [False, False, True, True]
+          and "not red" in l3.line("c", "w", 2) and "escalated (fail closed): w" in l3.line("c", "w", 3))
+    with tempfile.TemporaryDirectory() as d:
+        st = Path(d) / "sub" / "l3.json"
+        got = [l3.tally(st, "k", True), l3.tally(st, "k", True), l3.tally(st, "o", True),
+               l3.tally(st, "k", True), l3.tally(st, "k", False), l3.tally(st, "k", True)]
+        st.write_text("not json")
+        check("l3.tally: one key's consecutive unread count, reset by a read, keys apart; "
+              "an unreadable state file restarts at this result",
+              got == [1, 2, 1, 3, 0, 1] and l3.tally(st, "k", True) == 1)
+    with tempfile.TemporaryDirectory() as d:
+        st = Path(d) / "unread.json"
+        bad = reader(hs, broken=("/jobs/1",))[0]
+        counts = [ci_facts(7, H, B, bad, census, state=st).get("introduced_unread") for _ in range(2)]
+        counts.append(ci_facts(8, H, B, bad, census, state=st).get("introduced_unread"))
+        counts.append(ci_facts(7, H, B, reader(hs)[0], census, state=st).get("introduced_unread"))
+        counts.append(ci_facts(7, H, B, bad, census, state=st).get("introduced_unread"))
+        check("L3: ci_facts counts one pull request's consecutive unread reads; another PR is apart; a read resets",
+              counts == [1, 2, 1, 0, 1])
     facts = ci_facts(7, H, B, reader(hs)[0], census)
     check("gather's ci_facts carries the INTRODUCED reading build refuses (M9: its wiring)",
           facts["introduced"][0] == ["census"] and facts["required_read"] is None
diff --git a/tools/audit/seat/unread.py b/tools/audit/seat/unread.py
new file mode 100644
index 0000000000..71479d1d7a
--- /dev/null
+++ b/tools/audit/seat/unread.py
@@ -0,0 +1,58 @@
+"""A machinery check that cannot read its input prints `unread`, never red (loop-study card L3).
+
+A library, no command: its rules are driven by review_packet.py's and
+tests/ci_ratchet.py's self-tests, the two programs that call it.
+
+A check that grades the process (the push-time CI ratchet, the review packet's
+introduced-red read) and cannot read its input -- a cancelled run, a job still
+running, a spent API budget, a stale checkout -- prints one `unread` line and
+passes; the third consecutive unread result of the same check on the same key
+escalates and fails closed, so an input that stays unreadable is not a silent
+pass. A product check keeps failing closed at once: this helper is only for the
+process checks that call it.
+
+The count is the caller's: the CI ratchet derives it from its push window (each
+newer completed push run graded the same unreadable run once), and the review
+packet keeps it per pull request in the clone's git directory (`tally`), where
+a clean read resets it.
+"""
+from __future__ import annotations
+
+import json
+from pathlib import Path
+
+ESCALATE_AFTER = 3   # consecutive unread results of one check on one key
+
+
+def escalated(count: int) -> bool:
+    """Whether the <count>-th consecutive unread result escalates."""
+    return count >= ESCALATE_AFTER
+
+
+def line(check: str, why: str, count: int) -> str:
+    """The one line a check prints for its <count>-th consecutive unread result."""
+    if escalated(count):
+        return (f"{check}: unread {count} consecutive times, escalated (fail closed): {why}")
+    return (f"{check}: unread ({count} of {ESCALATE_AFTER} before escalation; "
+            f"not red): {why}")
+
+
+def tally(state: Path, key: str, unread: bool) -> int:
+    """The consecutive unread count of <key> after this result, kept in the JSON
+    file <state>: an unread result adds one, a read resets it to 0. A state file
+    that cannot be read restarts the count at this result, never above it."""
+    try:
+        counts = json.loads(state.read_text())
+        counts = counts if isinstance(counts, dict) else {}
+    except (OSError, ValueError):
+        counts = {}
+    n = int(counts.get(key, 0)) + 1 if unread else 0
+    counts[key] = n
+    if not n:
+        counts.pop(key)
+    try:
+        state.parent.mkdir(parents=True, exist_ok=True)
+        state.write_text(json.dumps(counts, sort_keys=True) + "\n")
+    except OSError:
+        pass
+    return n
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 8a8874118c..364bbd3c7f 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -10070,6 +10070,7 @@
     "tools/audit/seat/review_packet.py",
     "tools/audit/seat/roster_lib.py",
     "tools/audit/seat/topic_grammar.py",
+    "tools/audit/seat/unread.py",
     "tools/ci/selftest_scope.py",
     "tools/policy/brief_lint.mjs",
     "tools/policy/counts.mjs",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
