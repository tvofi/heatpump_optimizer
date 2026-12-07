# RESUME: r11-plan-capacity-pauses-4172-red

Code head 9ae9441f526b711990ab133dc18b604288a644bc (tree d2d9dc86039f9a46aa9bb63c43480e4c4f4fbcbb) was not delivered: handoff_push.sh printed `no handoff/r11-plan-capacity-pauses-4172-red` and no tracked instrument places that ref. Recreate it bit-for-bit in tree:

    git fetch origin fix/r11-plan-capacity-pauses   # e97887ba01f9b919c90da16f1f281a6bb81d81b1
    git checkout --detach e97887ba01f9b919c90da16f1f281a6bb81d81b1
    git show origin/handoff-body/r11-plan-capacity-pauses-4172-red:RESUME.md | sed -n "/^From [0-9a-f]\{40\} /,\$p" | git am
    test "$(git rev-parse HEAD^{tree})" = d2d9dc86039f9a46aa9bb63c43480e4c4f4fbcbb

The seven patches follow.

From 50fa9792909694fd9d3356ba3c06d19ad0447066 Mon Sep 17 00:00:00 2001
From: hpo-fixer <70032254+tvofi@users.noreply.github.com>
Date: Mon, 7 Dec 2026 04:13:03 +0000
Subject: [PATCH 1/7] replan: read the UTC stamp with gh_calls.STAMP, the one
 reader of that grammar

agreement.mjs refused the second copy of the YYYY-MM-DDTHH:MM:SSZ pattern
(UNREGISTERED in gh_calls.py and replan.py); replan already puts the seat
directory on sys.path, so it imports the reader instead of re-declaring it.
---
 tools/plan/replan.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)

diff --git a/tools/plan/replan.py b/tools/plan/replan.py
index 9176431311..84334aa1b2 100644
--- a/tools/plan/replan.py
+++ b/tools/plan/replan.py
@@ -116,6 +116,7 @@ from pathlib import Path
 sys.path.insert(0, os.environ.get("REPLAN_SEAT_DIR")
                or str(Path(__file__).resolve().parent.parent / "audit" / "seat"))
 import roster_lib  # noqa: E402 -- the one owner of which roster a tool reads
+from gh_calls import STAMP as _ISO_IN_TEXT  # noqa: E402 -- the one reader of a UTC `YYYY-MM-DDTHH:MM:SSZ` stamp
 
 sys.path.insert(0, str(Path(roster_lib.__file__).resolve().parents[2] / "release"))
 import stamp  # noqa: E402 -- the one owner of the version a stamp assigns
@@ -1812,7 +1813,6 @@ GROUP_COSTS_ENV = "HPO_GROUP_COSTS"
 #: The resume cost of a cut when the capacity file names none. Not measured:
 #: the plan records which figure it used (`capacity.straddle_resume_minutes`).
 STRADDLE_RESUME_MINUTES = 60
-_ISO_IN_TEXT = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")
 
 
 def _utc(s: str) -> dt.datetime:
-- 
2.43.0


From 3d77f9168c468a27f623f27d612a8f44f67f86a2 Mon Sep 17 00:00:00 2001
From: hpo-fixer <70032254+tvofi@users.noreply.github.com>
Date: Mon, 7 Dec 2026 04:13:04 +0000
Subject: [PATCH 2/7] group_costs: resolve the roster and round through
 roster_lib

The --roster-ref default named round 11 (roster_lib's no-round-in-a-default
check refused it), and the state paths hard-coded r11/. The roster is now
roster_lib.reader_ref/roster_path/show_roster's answer, with --repo,
--roster-ref and --roster-path overrides and a loud refusal; the default
state paths take the round from the roster (or --round with a --roster
fixture). The self-test pins the resolution and the refusal.
---
 tools/plan/group_costs.py | 63 +++++++++++++++++++++++++++++++--------
 1 file changed, 51 insertions(+), 12 deletions(-)

diff --git a/tools/plan/group_costs.py b/tools/plan/group_costs.py
index 85cfaf0421..91b23fd803 100644
--- a/tools/plan/group_costs.py
+++ b/tools/plan/group_costs.py
@@ -1,7 +1,8 @@
 #!/usr/bin/env python3
 """Token cost per open roster group, in percent of account A's weekly limit.
 
-    python3 tools/plan/group_costs.py --state DIR [--roster FILE | --roster-ref REF:PATH]
+    python3 tools/plan/group_costs.py --state DIR [--roster FILE | [--repo DIR]
+        [--roster-ref REF] [--roster-path PATH]]
         [--tokens FILE] [--capacity FILE] [--out FILE] [--prev FILE] [--now ISO] [--sims N]
     python3 tools/plan/group_costs.py --self-test
 
@@ -56,8 +57,8 @@ import math
 import os
 import random
 import re
-import subprocess
 import sys
+from pathlib import Path
 from datetime import datetime, timedelta, timezone
 
 PRICE = {"opus": (5.0, 25.0), "fable": (10.0, 50.0), "sonnet": (3.0, 15.0), "haiku": (1.0, 5.0)}
@@ -194,12 +195,32 @@ def usage_samples(cap):
     return sorted(set(s))
 
 
+def _roster_lib():
+    """tools/audit/seat/roster_lib.py, the one owner of which roster a tool reads."""
+    seat = str(Path(__file__).resolve().parent.parent / "audit" / "seat")
+    if seat not in sys.path:
+        sys.path.insert(0, seat)
+    import roster_lib
+    return roster_lib
+
+
 def load_roster(args):
+    """(roster, round) -- `--roster FILE` wins, and names no round unless
+    `--round` does; otherwise the roster is `roster_lib`'s answer: read at
+    `--roster-ref` (default `roster_lib.reader_ref`'s, the newest round's
+    roster branch) from `--roster-path` (default the newest roster in that
+    ref's tree). No round is named here (owner ruling 2026-11-22); a roster
+    that cannot be found refuses, never falls back."""
     if args.roster:
-        return json.load(open(args.roster))
-    ref, path = args.roster_ref.split(":", 1)
-    out = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True, check=True)
-    return json.loads(out.stdout)
+        return json.load(open(args.roster)), args.round
+    rl = _roster_lib()
+    ref = rl.reader_ref(args.repo, args.roster_ref)
+    try:
+        path = rl.roster_path(args.repo, ref, args.roster_path)
+        roster = rl.show_roster(args.repo, ref, path)
+    except rl.RosterNotFound as exc:
+        raise SystemExit(f"group_costs: REFUSED: {exc}") from exc
+    return roster, args.round if args.round is not None else rl.roster_round(path)
 
 
 # ---------------------------------------------------------------- model
@@ -555,15 +576,29 @@ def self_test():
         assert r4["classes"][k]["blended_hours"] == r1["classes"][k]["blended_hours"]
     finally:
         KNOWN_WASTE = saved
-    print("group_costs self-test: ok (null control, zero-sample stability, spike isolation, clamp, min samples)")
+    # which roster, and so which round's state paths, is roster_lib's answer, never a literal
+    rl, repo = _roster_lib(), str(Path(__file__).resolve().parents[2])
+    ns = argparse.Namespace(roster=None, repo=repo, roster_ref="HEAD", roster_path=None, round=None)
+    got, rnd = load_roster(ns)
+    want = rl.roster_path(repo, "HEAD")
+    assert rnd == rl.roster_round(want) and got == rl.show_roster(repo, "HEAD", want), (rnd, want)
+    try:
+        load_roster(argparse.Namespace(**{**vars(ns), "roster_path": "dev/programme/rosters/wave-r0-absent.json"}))
+        raise AssertionError("a roster path the ref does not carry was read")
+    except SystemExit as exc:
+        assert "REFUSED" in str(exc), exc
+    print("group_costs self-test: ok (null control, zero-sample stability, spike isolation, clamp, min samples, roster resolution)")
 
 
 def main(argv=None):
     ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
     ap.add_argument("--state", default=os.environ.get("HPO_STATE"),
                     help="the orchestrator's state directory (default: $HPO_STATE)")
-    ap.add_argument("--roster")
-    ap.add_argument("--roster-ref", default="origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json")
+    ap.add_argument("--roster", help="a roster JSON file (a fixture); pass --round with it for the default paths")
+    ap.add_argument("--repo", default=".", help="the checkout the roster is read from (default: .)")
+    ap.add_argument("--roster-ref", help="the ref the roster is read at (default: roster_lib.reader_ref's)")
+    ap.add_argument("--roster-path", help="the roster's path at that ref (default: the newest roster there)")
+    ap.add_argument("--round", type=int, help="the round whose state paths are the defaults (default: the roster's)")
     ap.add_argument("--ledger")
     ap.add_argument("--tokens")
     ap.add_argument("--capacity")
@@ -579,13 +614,17 @@ def main(argv=None):
     if not a.state:
         ap.error("--state (or HPO_STATE) is required: the state directory holding the seat ledger")
     S = a.state
+    roster, round_n = load_roster(a)
+    if round_n is None and not (a.capacity and a.out):
+        ap.error("--roster FILE names no round: pass --round, or --capacity and --out")
+    rdir = os.path.join(S, f"r{round_n}", "capacity")
     ledger = a.ledger or os.path.join(S, "seat-ledger.md")
-    capf = a.capacity or os.path.join(S, "r11/capacity/capacity.json")
-    out = a.out or os.path.join(S, "r11/capacity/group-costs.json")
+    capf = a.capacity or os.path.join(rdir, "capacity.json")
+    out = a.out or os.path.join(rdir, "group-costs.json")
     prevf = a.prev or out
     prev = json.load(open(prevf)) if os.path.exists(prevf) else None
     now = iso(a.now) if a.now else datetime.now(timezone.utc).replace(microsecond=0)
-    res = build(a, open(ledger, errors="replace").read().splitlines(), load_roster(a),
+    res = build(a, open(ledger, errors="replace").read().splitlines(), roster,
                 load_tokens(a.tokens or os.path.join(S, "scorecard/tokens.tsv")),
                 json.load(open(capf)), prev, now)
     for c in res["classes"].values():
-- 
2.43.0


From 9c04f9141847b8cbfafebd3172580003e2b73ce0 Mon Sep 17 00:00:00 2001
From: hpo-fixer <70032254+tvofi@users.noreply.github.com>
Date: Mon, 7 Dec 2026 04:37:28 +0000
Subject: [PATCH 3/7] scopes: re-cut D5, tools/plan/** from s6 to s10

group_costs.py and the plan tools' growth put D5 s6 at 4547 M4 units, over
ledger.max_units 4500 (check_scopes.py: the live D5 and D6 pass the cap);
the ledger rule re-cuts a seat that grows past it. s6 now 4263, s10 4377.
---
 dev/audit/config/scopes.json | 3 ++-
 1 file changed, 2 insertions(+), 1 deletion(-)

diff --git a/dev/audit/config/scopes.json b/dev/audit/config/scopes.json
index 02f12b8db2..2b0bd96998 100644
--- a/dev/audit/config/scopes.json
+++ b/dev/audit/config/scopes.json
@@ -412,7 +412,7 @@
       "tools/audit/seat/{p,q,r,s,t,u,v,w,x,y,z}*",
       "tools/audit/*",
       "tools/audit/{archscore,round4}/**",
-      "tools/{ci,coverage,devices,merge,plan,release,replay,site}/**"
+      "tools/{ci,coverage,devices,merge,release,replay,site}/**"
      ],
      "steps": [
       "M1",
@@ -467,6 +467,7 @@
       ".claude/workflows/*.js",
       "dev/audit/harnesses/**",
       "tools/policy/**",
+      "tools/plan/**",
       "tests/g*"
      ],
      "steps": [
-- 
2.43.0


From 6d47bf304a739f18c02405670a50e2a70453d01d Mon Sep 17 00:00:00 2001
From: hpo-fixer <70032254+tvofi@users.noreply.github.com>
Date: Mon, 7 Dec 2026 04:48:59 +0000
Subject: [PATCH 4/7] group_costs: self-test drives main's default state paths

The --round arm writes under <state>/r<N>/capacity, and a --roster fixture
naming no round is refused (rc 2), never written under a guessed round.
---
 tools/plan/group_costs.py | 25 ++++++++++++++++++++++++-
 1 file changed, 24 insertions(+), 1 deletion(-)

diff --git a/tools/plan/group_costs.py b/tools/plan/group_costs.py
index 91b23fd803..438cb2034d 100644
--- a/tools/plan/group_costs.py
+++ b/tools/plan/group_costs.py
@@ -587,7 +587,30 @@ def self_test():
         raise AssertionError("a roster path the ref does not carry was read")
     except SystemExit as exc:
         assert "REFUSED" in str(exc), exc
-    print("group_costs self-test: ok (null control, zero-sample stability, spike isolation, clamp, min samples, roster resolution)")
+    # main's default state paths take the round from the roster, or --round with a --roster fixture
+    import tempfile
+    with tempfile.TemporaryDirectory() as td:
+        def state(n):
+            d = os.path.join(td, f"s{n}")
+            os.makedirs(os.path.join(d, f"r{n}", "capacity"))
+            with open(os.path.join(d, "seat-ledger.md"), "w") as fh:
+                fh.write("\n".join(ledger()) + "\n")
+            with open(os.path.join(d, f"r{n}", "capacity", "capacity.json"), "w") as fh:
+                json.dump(cap, fh)
+            return d
+        rf = os.path.join(td, "roster.json")
+        with open(rf, "w") as fh:
+            json.dump(roster, fh)
+        common = ["--now", "2026-12-07T00:00:00Z", "--sims", "50"]
+        d = state(7)
+        assert main(["--state", d, "--roster", rf, "--round", "7", *common]) is None
+        assert sorted(json.load(open(os.path.join(d, "r7", "capacity", "group-costs.json")))["groups"]) == ["G-NEW", "G-OPEN", "G-OWN"]
+        try:  # a fixture roster names no round: refused, never a guessed one
+            main(["--state", state(8), "--roster", rf, *common])
+            raise AssertionError("a --roster fixture with no --round wrote to a guessed round")
+        except SystemExit as exc:
+            assert exc.code == 2, exc
+    print("group_costs self-test: ok (null control, zero-sample stability, spike isolation, clamp, min samples, roster resolution, state paths)")
 
 
 def main(argv=None):
-- 
2.43.0


From 40ccf5562301bfd52922bc81a798f95336f5e9d7 Mon Sep 17 00:00:00 2001
From: hpo-fixer <70032254+tvofi@users.noreply.github.com>
Date: Mon, 7 Dec 2026 04:50:08 +0000
Subject: [PATCH 5/7] group_costs: pin roster resolution over a throwaway
 repository

The live repository's newest roster and main's agree with any literal round
and any ref, so the check could not tell a hard-coded 11 or an ignored
--roster-ref from the fix. A throwaway repo whose side branch alone carries
a round-7 roster over main's round 6 separates them; --roster-path and
--round are driven too.
---
 tools/plan/group_costs.py | 44 ++++++++++++++++++++++++++++-----------
 1 file changed, 32 insertions(+), 12 deletions(-)

diff --git a/tools/plan/group_costs.py b/tools/plan/group_costs.py
index 438cb2034d..f437d4b40b 100644
--- a/tools/plan/group_costs.py
+++ b/tools/plan/group_costs.py
@@ -576,19 +576,39 @@ def self_test():
         assert r4["classes"][k]["blended_hours"] == r1["classes"][k]["blended_hours"]
     finally:
         KNOWN_WASTE = saved
-    # which roster, and so which round's state paths, is roster_lib's answer, never a literal
-    rl, repo = _roster_lib(), str(Path(__file__).resolve().parents[2])
-    ns = argparse.Namespace(roster=None, repo=repo, roster_ref="HEAD", roster_path=None, round=None)
-    got, rnd = load_roster(ns)
-    want = rl.roster_path(repo, "HEAD")
-    assert rnd == rl.roster_round(want) and got == rl.show_roster(repo, "HEAD", want), (rnd, want)
-    try:
-        load_roster(argparse.Namespace(**{**vars(ns), "roster_path": "dev/programme/rosters/wave-r0-absent.json"}))
-        raise AssertionError("a roster path the ref does not carry was read")
-    except SystemExit as exc:
-        assert "REFUSED" in str(exc), exc
-    # main's default state paths take the round from the roster, or --round with a --roster fixture
+    # which roster, and so which round's state paths, is roster_lib's answer, never a literal:
+    # a throwaway repository whose `side` branch alone carries a round-7 roster over main's round 6
+    import subprocess
     import tempfile
+    rl = _roster_lib()
+    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
+    from throwaway_git import throwaway_git_environ, throwaway_git_init
+    with throwaway_git_environ(), tempfile.TemporaryDirectory() as td:
+        repo = os.path.join(td, "repo")
+        rdir = Path(repo) / rl.ROSTERS_DIR
+        rdir.mkdir(parents=True)
+        throwaway_git_init(repo, "-q", "-b", "main")
+
+        def commit(name, r):
+            (rdir / name).write_text(json.dumps(r), encoding="utf-8")
+            subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
+            subprocess.run(["git", "-C", repo, "commit", "-q", "-m", name], check=True)
+        r6 = {"groups": roster["groups"][:2]}
+        commit("wave-r6-groups.json", r6)
+        subprocess.run(["git", "-C", repo, "checkout", "-q", "-b", "side"], check=True)
+        commit("wave-r7-groups.json", roster)
+        subprocess.run(["git", "-C", repo, "checkout", "-q", "main"], check=True)
+        ns = argparse.Namespace(roster=None, repo=repo, roster_ref="side", roster_path=None, round=None)
+        assert load_roster(ns) == (roster, 7), "the newest roster at --roster-ref, and its round"
+        assert load_roster(argparse.Namespace(**{**vars(ns), "roster_path": f"{rl.ROSTERS_DIR}/wave-r6-groups.json"})) == (r6, 6)
+        assert load_roster(argparse.Namespace(**{**vars(ns), "roster_ref": "main"})) == (r6, 6), "null control: main's roster"
+        assert load_roster(argparse.Namespace(**{**vars(ns), "round": 9})) == (roster, 9), "--round overrides"
+        try:
+            load_roster(argparse.Namespace(**{**vars(ns), "roster_path": f"{rl.ROSTERS_DIR}/wave-r0-absent.json"}))
+            raise AssertionError("a roster path the ref does not carry was read")
+        except SystemExit as exc:
+            assert "REFUSED" in str(exc), exc
+    # main's default state paths take the round from the roster, or --round with a --roster fixture
     with tempfile.TemporaryDirectory() as td:
         def state(n):
             d = os.path.join(td, f"s{n}")
-- 
2.43.0


From a79bca5f6d9975ac4dc66186d829fe4be81cbb62 Mon Sep 17 00:00:00 2001
From: hpo-fixer <70032254+tvofi@users.noreply.github.com>
Date: Mon, 7 Dec 2026 05:10:34 +0000
Subject: [PATCH 6/7] selftest_closures: re-record self-tests-outside-seat

The PR's one added line (group_costs.py --self-test) changed the step's run
text; recorded under strace with selftest_scope.py record, 0 failed.
---
 tools/ci/selftest_closures.json | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)

diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 6844529915..9a0c842703 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -12792,7 +12792,7 @@
    "git": []
   },
   "self-tests-outside-seat": {
-   "run_sha": "62e1388a4dfcf2988d1468e21d4fe02aa9bcb38b2ad0eef5962ed7f0462bc153",
+   "run_sha": "72989b76e143996c8a9e090f7aa9c9e0cb2519fe685c6723c49a812c92114ca4",
    "files": [
     ".claude/hooks/**",
     ".claude/rules/**",
-- 
2.43.0


From 9ae9441f526b711990ab133dc18b604288a644bc Mon Sep 17 00:00:00 2001
From: hpo-fixer <70032254+tvofi@users.noreply.github.com>
Date: Mon, 7 Dec 2026 05:11:02 +0000
Subject: [PATCH 7/7] group_costs: carries-open draws the one-seat pool when no
 group closed

simulate's carries-open arm read dist['S'] or dist[size] with no default,
so a roster holding a size class with no closed group of size S or its own
crashed on random.choice(None); the other arm already fell back to one
fixer and one reviewer. Both now share ONE_SEAT_POOL; the self-test pins it.
---
 tools/plan/group_costs.py | 14 ++++++++++++--
 1 file changed, 12 insertions(+), 2 deletions(-)

diff --git a/tools/plan/group_costs.py b/tools/plan/group_costs.py
index f437d4b40b..58816aea93 100644
--- a/tools/plan/group_costs.py
+++ b/tools/plan/group_costs.py
@@ -372,6 +372,10 @@ def stage_of(g, opened):
     return s, pr
 
 
+#: The seat draw when no closed group of the size has fired: one fixer, one reviewer.
+ONE_SEAT_POOL = [{"fixer": 1, "reviewer": 1, "designer": 0, "design-reviewer": 0}]
+
+
 def simulate(g, stage, fired, dist, rev_corr, classes, scale, rng, sims):
     size = g.get("size") or "M"
     gm = g.get("model") or {}
@@ -379,10 +383,10 @@ def simulate(g, stage, fired, dist, rev_corr, classes, scale, rng, sims):
     if stage == "owner-act":
         return 0.0, 0.0, {}, None
     if stage == "carries-open":
-        pool, fired, size_used = dist.get("S") or dist.get(size), collections.Counter(), "S"
+        pool, fired, size_used = dist.get("S") or dist.get(size) or ONE_SEAT_POOL, collections.Counter(), "S"
     else:
         size_used = size if dist.get(size) else ("L" if size == "XL" and dist.get("L") else "M")
-        pool = dist.get(size_used) or [{"fixer": 1, "reviewer": 1, "designer": 0, "design-reviewer": 0}]
+        pool = dist.get(size_used) or ONE_SEAT_POOL
     minimum = collections.Counter()
     if stage == "pr-open":
         minimum["reviewer"] = 1
@@ -608,6 +612,12 @@ def self_test():
             raise AssertionError("a roster path the ref does not carry was read")
         except SystemExit as exc:
             assert "REFUSED" in str(exc), exc
+    # a group with open carries and no closed group of size S or its own size draws the one-seat
+    # default pool, as every other stage does, never an empty one
+    cls = {"fixer/opus/M": {"obs": [2.0], "blended_hours": 2.0},
+           "reviewer/opus/-": {"obs": [1.0], "blended_hours": 1.0}}
+    got = simulate({"size": "M"}, "carries-open", collections.Counter(), {}, 1.0, cls, 1.0, random.Random(1), 5)
+    assert got == (3.0, 3.0, {"fixer": 1.0, "reviewer": 1.0}, "S"), got
     # main's default state paths take the round from the roster, or --round with a --roster fixture
     with tempfile.TemporaryDirectory() as td:
         def state(n):
-- 
2.43.0

