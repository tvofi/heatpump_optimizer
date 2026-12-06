Question: the return for this fire already landed from another seat. handoff/r11-docs-supported-installs is at 310e21a85e (four commits on 9ce0619f, 10:53Z to 11:14Z), and handoff-body is at c93dccaa06, which names it as `Code:`. Does the relay want this seat's head (12c8ef11ce) in place of it, or nothing more?

Seat: fixer-r11-docs-supported-installs, PR #4132, fired 2026-12-06T11:20Z with the orchestrator's option (b) answer to a7ca3700.

Refusing command (handoff push, not forced):
  git push origin HEAD:refs/heads/handoff/r11-docs-supported-installs   (HEAD 12c8ef11ce, parent chain c736ab20f1 -> 9ce0619f)
  ! [rejected] ... (fetch first) / hint: 'git pull' before pushing again.

This seat built the same repair independently, at 12c8ef11ce, not pushed (the patch is below, against 9ce0619f):
- c736ab20f1: enumerate.py stays stdlib-only. CARRIED = {"d12-installs": "tests/doc_claims.py"}. carried_self_test runs d12-installs's live arms, its planted arm and si_self_test. tests/doc_claims.py check_supported_installs_self_test calls it in-process. The bare self-test keeps "every universe has a planted arm" and adds an arm that reads, by AST, that the carrier calls carried_self_test.
- 12c8ef11ce: the same closures repair as 1ec0da15c7 (INERT_EXCEPT plus doc_claims's closure, 2 lines).

Runs at 12c8ef11ce:
- /usr/bin/python3 -I tools/audit/enumerate.py --self-test (3.13, no voluptuous): SELF-TEST passed (167 arms), rc 0. At 9ce0619f: rc 1, ModuleNotFoundError: No module named 'voluptuous'.
- python3 tests/doc_claims.py (venv): rc 0; "ok   every carried arm passes on the live tree and the planted one".
- Planted defect (d12installs drops the registry's last row): 3 carried arms fail ("d12-installs  planted: got 8, want 12", "d12-installs  one item deleted: got 4, want 8", "si the live registry prints one line per row and column: got 120, want 128"). Clean tree: 0 fail.
- Carrier-link null control: with doc_claims's call changed to si_self_test, the bare self-test fails "every carried universe's ... run in its carrier: got {'d12-installs': False}".
- d12-installs, --markdown, --installs: byte-identical to 9ce0619f.
- closure.py check --partial on a fresh doc_claims recording: committed closures cover every file this run touched.
- PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh: rc 0. vacuous_probe: PASS, 0 production files.

The difference for review: 310e21a85e names d12-installs as carried (PRODUCTION, plus a stderr line in the bare run), which the fire note accepts. No bare arm reads that doc_claims.py actually runs those arms, so dropping doc_claims's call leaves both runs green. 12c8ef11ce's carrier arm reds on that. This seat could not delete the step ref (the delete was refused), so this record fast-forwards a7ca3700.

```diff
diff --git a/tests/closure.py b/tests/closure.py
index 860ccb0a74..4ecff1fac2 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -621,6 +621,12 @@ INERT_EXCEPT = (
     # D5 unit enumerator. Same route as orchestrator_tick.py: tools/audit/ stays
     # INERT, this file joins the recorded closure.
     "tools/audit/text_ledger.py",
+    # R11-DOCS-SUPPORTED-INSTALLS: tests/doc_claims.py imports the d12-installs
+    # generator and runs its carried self-test arms, which read the registry; CI's
+    # closures job said INERT READS UNDER-APPROXIMATED. Same route: both files
+    # join the recorded closure, so an edit to either selects tests/doc_claims.py.
+    "tools/audit/enumerate.py",
+    "dev/audit/config/supported_installs.json",
     # R10-FLY-REPLAN-DEFECTS: tests/entities.py runs the orchestrator tick's
     # self-test, whose closure holds roster_lib.py (a roster_lib edit must run it).
     # CI's closures-autofix refused: INERT and read. Same route as the files below:
diff --git a/tests/closures.json b/tests/closures.json
index b6dbc81708..b32b63569a 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -1779,6 +1779,7 @@
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js",
    "dev/README.md",
+   "dev/audit/config/supported_installs.json",
    "dev/governance/roles/fix-review.md",
    "dev/programme/rosters/wave-r10-groups.json",
    "docs/CONTRIBUTING.md",
@@ -1938,6 +1939,7 @@
    "tools/audit/archscore/metrics/__init__.py",
    "tools/audit/archscore/metrics/card.py",
    "tools/audit/archscore/metrics/common.py",
+   "tools/audit/enumerate.py",
    "tools/audit/seat/beat_jobs.py",
    "tools/audit/seat/body_push.sh",
    "tools/audit/seat/bus.sh",
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index f428ffbcec..b2315080ca 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -5750,6 +5750,20 @@ def check_supported_installs() -> None:
             len(si_unreferenced(reg, lambda m: "x = 1\n")) == sum(r["gate"]["kind"] != "k4" for r in reg["rows"]))
 
 
+def si_carried_failures() -> list[str]:
+    """enumerate.py's carried arms (d12-installs live and planted, and the si arms), each failing
+    arm by name: they import the integration, so the bare --self-test leaves them to this venv."""
+    fails = []
+    si_universe.carried_self_test(lambda name, got, want: got == want or fails.append(f"{name}: got {got!r}, want {want!r}"), ROOT)
+    return fails
+
+
+def check_supported_installs_self_test() -> None:
+    R.section("enumerate.py's d12-installs live, planted and si arms, carried from its stdlib --self-test")
+    fails = si_carried_failures()
+    R.check("every carried arm passes on the live tree and the planted one", not fails, "; ".join(fails[:5]))
+
+
 def main() -> int:
     check_figures()
     check_product_page()
@@ -5803,6 +5817,7 @@ def main() -> int:
     check_comment_length()
     check_prefill_fault_hold()
     check_supported_installs()
+    check_supported_installs_self_test()
     return R.close("checks")
 
 
diff --git a/tools/audit/enumerate.py b/tools/audit/enumerate.py
index a6df46727d..7f5fc9cdf6 100644
--- a/tools/audit/enumerate.py
+++ b/tools/audit/enumerate.py
@@ -1031,6 +1031,61 @@ PLANTED = [
      both(put(f"{PKG}/services.yaml", ""), put(f"{PKG}/strings.json", "{}"), rm("blueprints/automation/b.yaml"))),
 ]
 
+#: Universes whose live and planted arms import the integration, which needs the pinned test
+#: requirements this stdlib-only --self-test is run without: the carrier runs them, in the test venv,
+#: by calling carried_self_test. The bare --self-test reads that the carrier makes that call.
+CARRIED = {"d12-installs": "tests/doc_claims.py"}
+
+
+def live_arm(arm, u, live, opt):
+    try:
+        with contextlib.redirect_stderr(io.StringIO()):
+            ls = run(u, live, **opt)
+    except Refuse as e:
+        ls = []
+        arm(f"live {u} {opt}: {e}", "Refuse", "passed")
+    arm(f"live {u} {opt}", (len(ls) >= 1, ls == sorted(ls), len(ls) == len(set(ls))), (True, True, True))
+
+
+def live_opts(u):
+    return ({}, *[o for n, o, *_ in PLANTED if n == u and o and "ast_only" not in o], *([{"plane": "price-weather"}] if u == "d0-grid" else []))
+
+
+def planted_arms(arm, u, opt, n, delete, after, empty):
+    for label, edit, want in (("planted", None, n), ("one item deleted", delete, after), ("source emptied", empty, "Refuse")):
+        t = Path(tempfile.mkdtemp())
+        try:
+            plant(t)
+            if edit:
+                edit(t)
+            try:
+                with contextlib.redirect_stderr(io.StringIO()):
+                    got = len(run(u, t, **opt))
+            except Refuse:
+                got = "Refuse"
+            arm(f"{u} {opt or ''} {label}", got, want)
+        finally:
+            shutil.rmtree(t, ignore_errors=True)
+
+
+def carries(carrier):
+    """Whether a carrier file calls carried_self_test."""
+    tree = ast.parse((Path(__file__).resolve().parents[2] / carrier).read_text())
+    return any(isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", None)) == "carried_self_test" for n in ast.walk(tree))
+
+
+def carried_self_test(arm, live=Path(".")):
+    """The CARRIED universes' live arms, their planted arms and the si arms, for a carrier that
+    imports the integration."""
+    for u in CARRIED:
+        for opt in live_opts(u):
+            live_arm(arm, u, live, opt)
+    for row in PLANTED:
+        if row[0] in CARRIED:
+            planted_arms(arm, *row)
+    si_self_test(arm)
+
+
 def si_self_test(arm):
     """The cell rule on planted gates over three planted axes x, y, z and two levels, and the
     registry's refusals on the live tree's registry, edited."""
@@ -1185,14 +1240,8 @@ def self_test():
 
     live = Path(".")
     for u in UNIVERSES:
-        for opt in ({}, *[o for n, o, *_ in PLANTED if n == u and o and "ast_only" not in o], *([{"plane": "price-weather"}] if u == "d0-grid" else [])):
-            try:
-                with contextlib.redirect_stderr(io.StringIO()):
-                    ls = run(u, live, **opt)
-            except Refuse as e:
-                ls = []
-                fails.append(f"live {u} {opt}: {e}")
-            arm(f"live {u} {opt}", (len(ls) >= 1, ls == sorted(ls), len(ls) == len(set(ls))), (True, True, True))
+        for opt in live_opts(u) if u not in CARRIED else ():
+            live_arm(arm, u, live, opt)
     try:
         with contextlib.redirect_stderr(io.StringIO()):
             d3_all = run("d3-sites", live)
@@ -1209,16 +1258,10 @@ def self_test():
     except Refuse as e:
         fails.append(f"live briefs: {e}")
     arm("every universe has a planted arm", sorted({n for n, *_ in PLANTED}), sorted(UNIVERSES))
-    for u, opt, n, delete, after, empty in PLANTED:
-        for label, edit, want in (("planted", None, n), ("one item deleted", delete, after), ("source emptied", empty, "Refuse")):
-            t = Path(tempfile.mkdtemp())
-            try:
-                plant(t)
-                if edit:
-                    edit(t)
-                arm(f"{u} {opt or ''} {label}", count(u, t, **opt), want)
-            finally:
-                shutil.rmtree(t, ignore_errors=True)
+    arm("every carried universe's live, planted and si arms run in its carrier", {u: carries(c) for u, c in CARRIED.items()}, {u: True for u in CARRIED})
+    for row in PLANTED:
+        if row[0] not in CARRIED:
+            planted_arms(arm, *row)
     t = Path(tempfile.mkdtemp())
     try:
         plant(t)
@@ -1417,7 +1460,6 @@ def self_test():
             shutil.rmtree(g, ignore_errors=True)
     finally:
         shutil.rmtree(t, ignore_errors=True)
-    si_self_test(arm)
     if fails:
         print("SELF-TEST FAILED: " + "; ".join(fails), file=sys.stderr)
         return 1
```
