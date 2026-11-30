# Review packet #3977
head: 4151765d639ac303f45936af57d264898978e0bf
base: 7a9d34db471064bb1fdbedcc1994e808d7c2198d

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141611629216 success
arch-score / arch-score id=141611540132 success
arm id=141611175278 skipped
budget-raise-gate / budget-raise-gate id=141611540118 success
cancel-superseded id=141611147869 success
codeql id=141611444380 skipped
codeql / Analyze (actions) id=141611540103 success
codeql / Analyze (javascript-typescript) id=141611540173 success
codeql / Analyze (python) id=141611540044 success
gate id=141612197247 failure
governance id=141611444015 skipped
governance / env-matrix id=141611540192 in_progress
governance / instrument-self-tests id=141611540210 in_progress
governance / policy-docs id=141611540092 success
governance / record id=141611541399 skipped
governance / wave-script id=141611540185 success
hassfest id=141611444075 skipped
hassfest / hassfest id=141611540219 success
kernel-points id=141611541629 skipped
pr-contract id=141612198974 skipped
prelude id=141611148148 success
sweep-self id=141612532470 skipped
tests id=141611443914 skipped
tests / arch-instrument id=141611970409 success
tests / briefs id=141611540138 success
tests / browser id=141611970480 success
tests / closure-scope id=141611540128 success
tests / closures id=141611970575 in_progress
tests / coverage id=141611970475 in_progress
tests / fast (3.14, 1/3) id=141611970498 in_progress
tests / fast (3.14, 2/3) id=141611970497 in_progress
tests / fast (3.14, 3/3) id=141611970495 in_progress
tests / mutation id=141611540199 success
tests / mutation-autofix id=141611945021 skipped
tests / mutation-pins id=141611945300 skipped
tests / nightly-ha id=141611972184 skipped
tests / nightly-status id=141611540141 failure
tests / replay id=141611972807 skipped
tests / typing id=141611970545 success
validate id=141611444776 skipped
validate / validate-hacs id=141611540113 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 141611540210: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
required-wait: required context `gate` reads concluded failure at 4151765d639ac303f45936af57d264898978e0bf in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
NOTE body item 56a91752: #3920
NOTE body item e8fe6e01: #3920
NOTE body item 4e09c2e3: #3755
NOTE body item 9aedf4cf: #3755
NOTE body item 2c061a2a: #3920
NOTE body item ebd8c7b5: #3755
NOTE body item 16417c35: #3755
CARRY-AUDIT: 7 finding item(s): 7 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         python3 tests/env_drift.py --claims-only da9dee363da26fbce2711517275e13be426ffbda
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tests/closure.py selftest
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/layout.py
             `tests/layout.py` is in the tree at this head
  ok         python3 tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  unverified cd tests && python3 -c "import mutation_table as m; b=m.load_budgets(); s=m.inventory(); print(m.layout_problems(), m.completeness_problems(b, s))"
             python3 runs an inline script rather than a file
  unverified python3 -I $EXPORT/dev/audit/rounds/round11/PLAN/d3_fnstate.py $EXPORT/dev/audit/rounds/round11/PLAN/D3-FOLD.json da9dee363da26fbce2711517275e13be426ffbda --group R11-D3-PINS-solver --ids
             the path `$EXPORT/dev/audit/rounds/round11/PLAN/d3_fnstate.py` is a template or an expansion, not a literal

FIGURES: 9 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.04dca0d7.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.04dca0d7.json
new file mode 100644
index 0000000000..781e03a1ad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.04dca0d7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run CLAMP_DROP 04dca0d7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            jointly_raised: np.ndarray = np.clip(joint, 0.0, p_dhw_max)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`jointly_raised: np.ndarray = (joint)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.f846d9a6.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.f846d9a6.json
new file mode 100644
index 0000000000..847c568723
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.f846d9a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run CLAMP_DROP f846d9a6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        repaired: np.ndarray = np.clip(plan, 0.0, p_dhw_max)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`repaired: np.ndarray = (plan)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CLAMP_DROP.367cf0ae.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CLAMP_DROP.367cf0ae.json
new file mode 100644
index 0000000000..1a232ff259
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CLAMP_DROP.367cf0ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_pins CLAMP_DROP 367cf0ae",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        for i in range(min(len(out), len(dhw_pins))):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`for i in range((len(out))):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CMP_BOUND.cccc7c43.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CMP_BOUND.cccc7c43.json
new file mode 100644
index 0000000000..c73cfc49ba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CMP_BOUND.cccc7c43.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_pins CMP_BOUND cccc7c43",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if pin >= 0.5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if pin > 0.5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.8fce8521.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.8fce8521.json
new file mode 100644
index 0000000000..fa9fed505e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.8fce8521.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CMP_BOUND 8fce8521",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if need <= floor_temps[m]:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if need < floor_temps[m]:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.fe16bdce.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.fe16bdce.json
new file mode 100644
index 0000000000..9f107be629
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.fe16bdce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CMP_BOUND fe16bdce",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if need > boost_top:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if need >= boost_top:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.fe16bdce.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.fe16bdce.json
new file mode 100644
index 0000000000..85d55289bf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.fe16bdce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings GUARD_OFF fe16bdce",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if need > boost_top:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.9496f4ac.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.9496f4ac.json
new file mode 100644
index 0000000000..e704806a7e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.9496f4ac.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CMP_BOUND 9496f4ac",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if deadline_step < n_steps:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if deadline_step <= n_steps:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.a50b59e0.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.a50b59e0.json
new file mode 100644
index 0000000000..0dbc17e2cb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.a50b59e0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CMP_BOUND a50b59e0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            hot = np.where(ramp[1:] >= params.dhw_legionella_temp - 1e-6)[0]",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`hot = np.where(ramp[1:] > params.dhw_legionella_temp - 1e-6)[0]`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.GUARD_OFF.f408412b.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.GUARD_OFF.f408412b.json
new file mode 100644
index 0000000000..7c3a061968
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.GUARD_OFF.f408412b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due GUARD_OFF f408412b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if known is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CLAMP_DROP.1c3ac54a.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CLAMP_DROP.1c3ac54a.json
new file mode 100644
index 0000000000..73fe8f5b68
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CLAMP_DROP.1c3ac54a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_planning_prices CLAMP_DROP 1c3ac54a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            surplus = np.clip(surplus - space_demand[: len(prices)], 0.0, None)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`surplus = (surplus - space_demand[: len(prices)])`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CMP_BOUND.6e5e1a9f.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CMP_BOUND.6e5e1a9f.json
new file mode 100644
index 0000000000..22a23bb990
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CMP_BOUND.6e5e1a9f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_planning_prices CMP_BOUND 6e5e1a9f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if surplus is None or not np.any(surplus[: len(prices)] > 1e-6):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if surplus is None or not np.any(surplus[: len(prices)] >= 1e-6):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_raise_fits.CMP_BOUND.655157d4.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_raise_fits.CMP_BOUND.655157d4.json
new file mode 100644
index 0000000000..f24cc0cc6d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_raise_fits.CMP_BOUND.655157d4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_raise_fits CMP_BOUND 655157d4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if not bool(np.all(candidate[pos + 1: end + 1] <= limit + 1e-9)):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not bool(np.all(candidate[pos + 1: end + 1] < limit + 1e-9)):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CLAMP_DROP.20b0b7a8.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CLAMP_DROP.20b0b7a8.json
new file mode 100644
index 0000000000..5c45fe8570
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CLAMP_DROP.20b0b7a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._effective_dhw_windows CLAMP_DROP 20b0b7a8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        threshold = max(1.0, float(np.percentile(pattern, 60)))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`threshold = (1.0)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CMP_BOUND.d8dd626d.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CMP_BOUND.d8dd626d.json
new file mode 100644
index 0000000000..eb39c4ab58
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CMP_BOUND.d8dd626d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._effective_dhw_windows CMP_BOUND d8dd626d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        busy_hours = [h for h in range(24) if pattern[h] >= threshold]",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`busy_hours = [h for h in range(24) if pattern[h] > threshold]`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.GUARD_OFF.c70bc11d.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.GUARD_OFF.c70bc11d.json
new file mode 100644
index 0000000000..5172a483f6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.GUARD_OFF.c70bc11d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._effective_dhw_windows GUARD_OFF c70bc11d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not busy_hours:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.e0d7cd6a.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.e0d7cd6a.json
new file mode 100644
index 0000000000..23a9243c3e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.e0d7cd6a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first CLAMP_DROP e0d7cd6a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return np.clip(plan, 0.0, p_dhw_max)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`return (plan)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.f29a02b3.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.f29a02b3.json
new file mode 100644
index 0000000000..4ae57ff278
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.f29a02b3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first CLAMP_DROP f29a02b3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                j for j in range(max(0, k - max_lead_steps), k + 1) if usable(j)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`j for j in range((0), k + 1) if usable(j)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CMP_BOUND.e98f78ec.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CMP_BOUND.e98f78ec.json
new file mode 100644
index 0000000000..37c28f7268
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CMP_BOUND.e98f78ec.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first CMP_BOUND e98f78ec",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if take <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if take < 1e-6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.GUARD_OFF.4d962260.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.GUARD_OFF.4d962260.json
new file mode 100644
index 0000000000..28a90c44db
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.GUARD_OFF.4d962260.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first GUARD_OFF 4d962260",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if not candidates:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.5ec2f40f.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.5ec2f40f.json
new file mode 100644
index 0000000000..90d5f1735c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.5ec2f40f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first.usable CMP_BOUND 5ec2f40f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    and temps[j + 1] < ceiling[j] - 0.1",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`and temps[j + 1] <= ceiling[j] - 0.1`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.cc3b33a8.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.cc3b33a8.json
new file mode 100644
index 0000000000..5ba13f3f29
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.cc3b33a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first.usable CMP_BOUND cc3b33a8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    plan[j] < p_dhw_max - 1e-6",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`plan[j] <= p_dhw_max - 1e-6`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.CMP_BOUND.c97627da.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.CMP_BOUND.c97627da.json
new file mode 100644
index 0000000000..b2cea85e73
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.CMP_BOUND.c97627da.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CMP_BOUND c97627da",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            pinned = np.where(temps[: b + 1] >= ceiling[: b + 1] - 0.1)[0]",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`pinned = np.where(temps[: b + 1] > ceiling[: b + 1] - 0.1)[0]`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.GUARD_OFF.0cdf6545.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.GUARD_OFF.0cdf6545.json
new file mode 100644
index 0000000000..6be3b5034c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.GUARD_OFF.0cdf6545.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor GUARD_OFF 0cdf6545",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if np.array_equal(plan, before):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.16060c16.json b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.16060c16.json
new file mode 100644
index 0000000000..622ec8562c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.16060c16.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:<module> CONST 16060c16",
+  "killed_by": "tests/guard_pins.py",
+  "old": "_SAFETY_REPAIR_ROUNDS = 3",
+  "reason": "Recorded by `mutation_table.py --anchor`: CONST (`_SAFETY_REPAIR_ROUNDS = 6`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.18a90105.json b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.18a90105.json
new file mode 100644
index 0000000000..f23c3f60c9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.18a90105.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:<module> CONST 18a90105",
+  "killed_by": "tests/guard_pins.py",
+  "old": "PRICE_MEAN_GUESS_EPS = 1e-3",
+  "reason": "Recorded by `mutation_table.py --anchor`: CONST (`PRICE_MEAN_GUESS_EPS = 0.002e-3`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.2207fee4.json b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.2207fee4.json
new file mode 100644
index 0000000000..594e84c194
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.2207fee4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:<module> CONST 2207fee4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "_MIN_MODULATION_BAND_KW = 0.1",
+  "reason": "Recorded by `mutation_table.py --anchor`: CONST (`_MIN_MODULATION_BAND_KW = 0.2`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.2c70991a.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.2c70991a.json
new file mode 100644
index 0000000000..02fa40753c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.2c70991a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._anticipatory_weights CMP_BOUND 2c70991a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if future_loss > 1.1:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if future_loss >= 1.1:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.5cc529ac.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.5cc529ac.json
new file mode 100644
index 0000000000..9e9c6eadca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.5cc529ac.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._anticipatory_weights CMP_BOUND 5cc529ac",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if future_solar > 0.5:  # > 0.5 kW solar gain is significant",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if future_solar >= 0.5:  # > 0.5 kW solar gain is significant`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CLAMP_DROP.511f384f.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CLAMP_DROP.511f384f.json
new file mode 100644
index 0000000000..24730d6836
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CLAMP_DROP.511f384f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CLAMP_DROP 511f384f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        lo = max(20.0, float(p.cop_flow_reference_temp))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`lo = (20.0)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.c05d6fd2.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.c05d6fd2.json
new file mode 100644
index 0000000000..308d3e5ffd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.c05d6fd2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CMP_BOUND c05d6fd2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if net(mid) > 0.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if net(mid) >= 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.ed6b71df.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.ed6b71df.json
new file mode 100644
index 0000000000..8f1f773f43
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.ed6b71df.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CMP_BOUND ed6b71df",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if net(hi) > 0.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if net(hi) >= 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json
new file mode 100644
index 0000000000..6d7a3c4c00
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._co_optimize CMP_BOUND 50b6e4ab",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if score < best_score - 1e-9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if score <= best_score - 1e-9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.674746fd.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.674746fd.json
new file mode 100644
index 0000000000..b0bafe9a7a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.674746fd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._co_optimize CMP_BOUND 674746fd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            pinned = (dhw_power > 1e-6) & (space_power >= headroom - 1e-3)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`pinned = (dhw_power >= 1e-6) & (space_power >= headroom - 1e-3)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.1cd73243.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.1cd73243.json
new file mode 100644
index 0000000000..1a8a22c3b6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.1cd73243.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._derive_hold_schedule GUARD_OFF 1cd73243",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not bool(hold.any()):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.d4fe0ab5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.d4fe0ab5.json
new file mode 100644
index 0000000000..92d1526025
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.d4fe0ab5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._derive_hold_schedule GUARD_OFF d4fe0ab5",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if p85 <= p25 * 1.05:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._energy_cost_fn.CMP_BOUND.6e5e1a9f.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._energy_cost_fn.CMP_BOUND.6e5e1a9f.json
new file mode 100644
index 0000000000..4d3eb2d2b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._energy_cost_fn.CMP_BOUND.6e5e1a9f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._energy_cost_fn CMP_BOUND 6e5e1a9f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if surplus is None or not np.any(surplus[: len(prices)] > 1e-6):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if surplus is None or not np.any(surplus[: len(prices)] >= 1e-6):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._normalise_pins.CLAMP_DROP.c634563f.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._normalise_pins.CLAMP_DROP.c634563f.json
new file mode 100644
index 0000000000..702f052e74
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._normalise_pins.CLAMP_DROP.c634563f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._normalise_pins CLAMP_DROP c634563f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        take = min(n_steps, src.size)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`take = (n_steps)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pin_on_power.CLAMP_DROP.9265c988.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pin_on_power.CLAMP_DROP.9265c988.json
new file mode 100644
index 0000000000..b10601fe66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pin_on_power.CLAMP_DROP.9265c988.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._pin_on_power CLAMP_DROP 9265c988",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        floor = max(float(self.model.params.min_electrical_power), 0.1)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`floor = (float(self.model.params.min_electrical_power))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CLAMP_DROP.b85d473a.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CLAMP_DROP.b85d473a.json
new file mode 100644
index 0000000000..37d6ed7c5f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CLAMP_DROP.b85d473a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CLAMP_DROP b85d473a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        alpha = float(np.clip(self.config.dt_hours / tau, 0.0, 1.0))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`alpha = float((self.config.dt_hours / tau))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json
new file mode 100644
index 0000000000..5f0e4af353
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 557edcd3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                        np.max(np.clip(req[:steps] - planned[:steps], 0.0, None))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`np.max((req[:steps] - planned[:steps]))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.BOOLOP.9384ba6e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.BOOLOP.9384ba6e.json
new file mode 100644
index 0000000000..874fb3cb29
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.BOOLOP.9384ba6e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps BOOLOP 9384ba6e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                pinned_off = not _pin_is_free(pin) and pin < 0.5",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`pinned_off = not _pin_is_free(pin) or pin < 0.5`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.2f71906b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.2f71906b.json
new file mode 100644
index 0000000000..bef5752ec6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.2f71906b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 2f71906b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if temp >= float(req[i]) - 0.5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if temp > float(req[i]) - 0.5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.41f5c052.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.41f5c052.json
new file mode 100644
index 0000000000..318bf59c43
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.41f5c052.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 41f5c052",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    breach = temp <= floor + 0.15",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`breach = temp < floor + 0.15`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.87ffe47e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.87ffe47e.json
new file mode 100644
index 0000000000..899758982e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.87ffe47e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 87ffe47e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    breach = temp < floor - 0.25",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`breach = temp <= floor - 0.25`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.GUARD_OFF.e1c03d20.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.GUARD_OFF.e1c03d20.json
new file mode 100644
index 0000000000..b4847c03fa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.GUARD_OFF.e1c03d20.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps GUARD_OFF e1c03d20",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if pinned_off:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.BOOLOP.796b2800.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.BOOLOP.796b2800.json
new file mode 100644
index 0000000000..adaa3e2796
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.BOOLOP.796b2800.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps._preceding_off BOOLOP 796b2800",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if not _pin_is_free(pin) and pin < 0.5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if not _pin_is_free(pin) or pin < 0.5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.f6038118.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.f6038118.json
new file mode 100644
index 0000000000..1cc428e3f3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.f6038118.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps._preceding_off CMP_BOUND f6038118",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            while j >= 0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`while j > 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.CLAMP_DROP.2094fe44.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.CLAMP_DROP.2094fe44.json
new file mode 100644
index 0000000000..047e8bd7c1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.CLAMP_DROP.2094fe44.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._settlement_caps CLAMP_DROP 2094fe44",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    float(p.buffer_max_temp), max(ceiling, float(initial))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`float(p.buffer_max_temp), (ceiling)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.GUARD_OFF.9c547538.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.GUARD_OFF.9c547538.json
new file mode 100644
index 0000000000..2c37715048
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.GUARD_OFF.9c547538.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._settlement_caps GUARD_OFF 9c547538",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if initial is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.BOOLOP.99240c85.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.BOOLOP.99240c85.json
new file mode 100644
index 0000000000..2763f46231
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.BOOLOP.99240c85.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._stash_price_horizon BOOLOP 99240c85",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if price_sigma is not None and self.config.price_risk_lambda > 0.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if price_sigma is not None or self.config.price_risk_lambda > 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.164830ff.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.164830ff.json
new file mode 100644
index 0000000000..50f7fe0b7b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.164830ff.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._stash_price_horizon CMP_BOUND 164830ff",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if np.any(risk > 0.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if np.any(risk >= 0.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.c413675c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.c413675c.json
new file mode 100644
index 0000000000..22a14fddf0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.c413675c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._tighten_buffer_caps CMP_BOUND c413675c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if new_cap < float(power_caps[i]) - 1e-9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if new_cap <= float(power_caps[i]) - 1e-9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.cb7e8100.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.cb7e8100.json
new file mode 100644
index 0000000000..aace9a6788
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.cb7e8100.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._tighten_buffer_caps CMP_BOUND cb7e8100",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        for i in np.nonzero(refused > 1e-9)[0]:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`for i in np.nonzero(refused >= 1e-9)[0]:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.d629fd84.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.d629fd84.json
new file mode 100644
index 0000000000..b034063ca1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.d629fd84.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._tighten_buffer_caps CMP_BOUND d629fd84",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                int(np.count_nonzero(refused > 1e-9)),",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`int(np.count_nonzero(refused >= 1e-9)),`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.4ae5aa94.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.4ae5aa94.json
new file mode 100644
index 0000000000..6cd5ac367b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.4ae5aa94.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND 4ae5aa94",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            step_s = starts[1] - starts[0] if len(starts) > 1 else 900.0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`step_s = starts[1] - starts[0] if len(starts) >= 1 else 900.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.83c9652a.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.83c9652a.json
new file mode 100644
index 0000000000..26e300ad88
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.83c9652a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND 83c9652a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.dhw_power_schedule and i < len(result.dhw_power_schedule):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.dhw_power_schedule and i <= len(result.dhw_power_schedule):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8458ecd6.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8458ecd6.json
new file mode 100644
index 0000000000..98bd2d4aed
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8458ecd6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND 8458ecd6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.lower_setpoints and i < len(result.lower_setpoints):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.lower_setpoints and i <= len(result.lower_setpoints):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8f65ad5c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8f65ad5c.json
new file mode 100644
index 0000000000..4764b81dbf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8f65ad5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND 8f65ad5c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.upper_setpoints and i < len(result.upper_setpoints):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.upper_setpoints and i <= len(result.upper_setpoints):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.a03c614c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.a03c614c.json
new file mode 100644
index 0000000000..54db029c6b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.a03c614c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND a03c614c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if result.displace_schedule and i < len(result.displace_schedule)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.displace_schedule and i <= len(result.displace_schedule)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.b8bcfb6f.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.b8bcfb6f.json
new file mode 100644
index 0000000000..c7d632bc4e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.b8bcfb6f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND b8bcfb6f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif p_norm < 0.4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`elif p_norm <= 0.4:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.bc6f9600.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.bc6f9600.json
new file mode 100644
index 0000000000..1898861a6f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.bc6f9600.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND bc6f9600",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            action[\"dhw_heating_active\"] = dhw_power > 0.1",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`action[\"dhw_heating_active\"] = dhw_power >= 0.1`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.c9af7d41.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.c9af7d41.json
new file mode 100644
index 0000000000..e1e1d2b239
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.c9af7d41.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND c9af7d41",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif p_norm < 0.9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`elif p_norm <= 0.9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.cd97bc87.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.cd97bc87.json
new file mode 100644
index 0000000000..ddd0f6f93a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.cd97bc87.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND cd97bc87",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.valve_target_schedule and i < len(result.valve_target_schedule):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.valve_target_schedule and i <= len(result.valve_target_schedule):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ec1be445.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ec1be445.json
new file mode 100644
index 0000000000..5c1c6b0532
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ec1be445.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND ec1be445",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if starts[0] - now_s > step_s:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if starts[0] - now_s >= step_s:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ee25a6ee.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ee25a6ee.json
new file mode 100644
index 0000000000..62ba57cb14
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ee25a6ee.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND ee25a6ee",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.solar_gain_trajectory and i < len(result.solar_gain_trajectory):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.solar_gain_trajectory and i <= len(result.solar_gain_trajectory):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f18d7d5c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f18d7d5c.json
new file mode 100644
index 0000000000..02f847ffcf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f18d7d5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND f18d7d5c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.dhw_temp_trajectory and i < len(result.dhw_temp_trajectory):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.dhw_temp_trajectory and i <= len(result.dhw_temp_trajectory):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f6fcebcb.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f6fcebcb.json
new file mode 100644
index 0000000000..4ff134370e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f6fcebcb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND f6fcebcb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif p_norm < 0.7:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`elif p_norm <= 0.7:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json
new file mode 100644
index 0000000000..8737248f1e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 119f45d8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.predictive_info.get(\"dhw_target_temperature\") is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.6a806a7b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.6a806a7b.json
new file mode 100644
index 0000000000..eecef91360
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.6a806a7b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 6a806a7b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.predictive_info:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.c9af7d41.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.c9af7d41.json
new file mode 100644
index 0000000000..727f145150
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.c9af7d41.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF c9af7d41",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif p_norm < 0.9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`elif False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.f6fcebcb.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.f6fcebcb.json
new file mode 100644
index 0000000000..4c817c8f54
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.f6fcebcb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF f6fcebcb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif p_norm < 0.7:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`elif False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.1350ebfe.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.1350ebfe.json
new file mode 100644
index 0000000000..d1bf44e280
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.1350ebfe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig._comfort_pair GUARD_OFF 1350ebfe",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if self.holiday_day_end_hour is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.22a69ea5.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.22a69ea5.json
new file mode 100644
index 0000000000..c16c7dfeae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.22a69ea5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig._comfort_pair GUARD_OFF 22a69ea5",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if self.day_end_hour_weekend is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.5bcbbf50.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.5bcbbf50.json
new file mode 100644
index 0000000000..2040d8d60d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.5bcbbf50.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig._comfort_pair GUARD_OFF 5bcbbf50",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if self.day_start_hour_weekend is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.68bf32a9.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.68bf32a9.json
new file mode 100644
index 0000000000..b862b1a8aa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.68bf32a9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig._comfort_pair GUARD_OFF 68bf32a9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if self.holiday_comfort_night is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.RETURN_DEL.10a0eb35.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.RETURN_DEL.10a0eb35.json
new file mode 100644
index 0000000000..2639ed3f8f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.RETURN_DEL.10a0eb35.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig._comfort_pair RETURN_DEL 10a0eb35",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return day, night, start, end",
+  "reason": "Recorded by `mutation_table.py --anchor`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CLAMP_DROP.aea7690f.json b/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CLAMP_DROP.aea7690f.json
new file mode 100644
index 0000000000..22092eedff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CLAMP_DROP.aea7690f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_apply_pins_to_bounds CLAMP_DROP aea7690f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            out[i] = (min(min_on_power, high), high)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`out[i] = ((min_on_power), high)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_better_objective.GUARD_OFF.26cd5e23.json b/tests/mutation_ledger/killed_by/optimizer.py/_better_objective.GUARD_OFF.26cd5e23.json
new file mode 100644
index 0000000000..c39fdc2875
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_better_objective.GUARD_OFF.26cd5e23.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_better_objective GUARD_OFF 26cd5e23",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if np.isfinite(ro) and (not np.isfinite(lo) or ro < lo - 1e-9):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.36e1fff9.json b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.36e1fff9.json
new file mode 100644
index 0000000000..31984dbebd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.36e1fff9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CMP_BOUND 36e1fff9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    forward = (upper_dist >= lower_dist) & ~fitting",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`forward = (upper_dist > lower_dist) & ~fitting`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.4b490ea1.json b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.4b490ea1.json
new file mode 100644
index 0000000000..d0a62db1cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.4b490ea1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CMP_BOUND 4b490ea1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    backward = (upper_dist < lower_dist) & ~fitting",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`backward = (upper_dist <= lower_dist) & ~fitting`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.GUARD_OFF.69bbbda7.json b/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.GUARD_OFF.69bbbda7.json
new file mode 100644
index 0000000000..7075242966
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.GUARD_OFF.69bbbda7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_mark_manual_reasons GUARD_OFF 69bbbda7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if _pin_is_free(pin) or pin < 0.5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.1608f006.json b/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.1608f006.json
new file mode 100644
index 0000000000..e7a2b56523
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.1608f006.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_power_fraction CMP_BOUND 1608f006",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if p_max - p_min >= _MIN_MODULATION_BAND_KW:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if p_max - p_min > _MIN_MODULATION_BAND_KW:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.5c0bd2a0.json b/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.5c0bd2a0.json
new file mode 100644
index 0000000000..fe06551d8a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.5c0bd2a0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_power_fraction CMP_BOUND 5c0bd2a0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    elif p_max > 0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`elif p_max >= 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CLAMP_DROP.f3416292.json b/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CLAMP_DROP.f3416292.json
new file mode 100644
index 0000000000..74d230c6b6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CLAMP_DROP.f3416292.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_price_guess_weights CLAMP_DROP f3416292",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return 1.0 - 0.8 * ranks / float(max(len(prices) - 1, 1))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`return 1.0 - 0.8 * ranks / float((len(prices) - 1))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CMP_BOUND.6313667e.json b/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CMP_BOUND.6313667e.json
new file mode 100644
index 0000000000..41f96cfece
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CMP_BOUND.6313667e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_price_guess_weights CMP_BOUND 6313667e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if float(np.mean(prices)) > PRICE_MEAN_GUESS_EPS:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if float(np.mean(prices)) >= PRICE_MEAN_GUESS_EPS:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_price_ranked_start.GUARD_OFF.26c7dead.json b/tests/mutation_ledger/killed_by/optimizer.py/_price_ranked_start.GUARD_OFF.26c7dead.json
new file mode 100644
index 0000000000..5bcad39094
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_price_ranked_start.GUARD_OFF.26c7dead.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_price_ranked_start GUARD_OFF 26c7dead",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if remaining <= 0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CLAMP_DROP.6d06f326.json b/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CLAMP_DROP.6d06f326.json
new file mode 100644
index 0000000000..c03524b526
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CLAMP_DROP.6d06f326.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_savings_percentage CLAMP_DROP 6d06f326",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return float(np.clip(savings / baseline_cost * 100.0, -100.0, 100.0))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`return float((savings / baseline_cost * 100.0))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CMP_BOUND.8d209fd1.json b/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CMP_BOUND.8d209fd1.json
new file mode 100644
index 0000000000..79e3ce9142
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CMP_BOUND.8d209fd1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_savings_percentage CMP_BOUND 8d209fd1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if baseline_cost <= 0.01:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if baseline_cost < 0.01:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.af803eea.json b/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.af803eea.json
new file mode 100644
index 0000000000..39f6c1196b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.af803eea.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:classify_space_steps CMP_BOUND af803eea",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if room <= temp_min_bounds[i] + 0.15:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if room < temp_min_bounds[i] + 0.15:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/rounds/round11/D3/pins-solver/A.json b/dev/audit/rounds/round11/D3/pins-solver/A.json
new file mode 100644
index 0000000000..22bf23cbcf
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-solver/A.json
@@ -0,0 +1,116 @@
+[
+ {
+  "name": "b143b01c4ea02159",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        elif p_norm < 0.7:\n",
+  "new": "        elif False:\n"
+ },
+ {
+  "name": "a581feadd69c6c42",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        elif p_norm < 0.9:\n",
+  "new": "        elif False:\n"
+ },
+ {
+  "name": "f3126cd40dc76143",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            step_s = starts[1] - starts[0] if len(starts) > 1 else 900.0\n",
+  "new": "            step_s = starts[1] - starts[0] if len(starts) >= 1 else 900.0\n"
+ },
+ {
+  "name": "f58c6d034aa31e46",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if starts[0] - now_s > step_s:\n",
+  "new": "            if starts[0] - now_s >= step_s:\n"
+ },
+ {
+  "name": "6aec51dc6f670787",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if result.displace_schedule and i < len(result.displace_schedule)\n",
+  "new": "            if result.displace_schedule and i <= len(result.displace_schedule)\n"
+ },
+ {
+  "name": "b2e075c0da35240d",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        elif p_norm < 0.4:\n",
+  "new": "        elif p_norm <= 0.4:\n"
+ },
+ {
+  "name": "57f696b2f988d5a9",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        elif p_norm < 0.7:\n",
+  "new": "        elif p_norm <= 0.7:\n"
+ },
+ {
+  "name": "e96ae75a1f1f213e",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        elif p_norm < 0.9:\n",
+  "new": "        elif p_norm <= 0.9:\n"
+ },
+ {
+  "name": "d0de1c16101369f5",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if result.valve_target_schedule and i < len(result.valve_target_schedule):\n",
+  "new": "        if result.valve_target_schedule and i <= len(result.valve_target_schedule):\n"
+ },
+ {
+  "name": "f8b7db7badd35158",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if result.upper_setpoints and i < len(result.upper_setpoints):\n",
+  "new": "        if result.upper_setpoints and i <= len(result.upper_setpoints):\n"
+ },
+ {
+  "name": "cd766b55c44ca3ee",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if result.lower_setpoints and i < len(result.lower_setpoints):\n",
+  "new": "        if result.lower_setpoints and i <= len(result.lower_setpoints):\n"
+ },
+ {
+  "name": "724471c27310230f",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if result.solar_gain_trajectory and i < len(result.solar_gain_trajectory):\n",
+  "new": "        if result.solar_gain_trajectory and i <= len(result.solar_gain_trajectory):\n"
+ },
+ {
+  "name": "970ed4d74c36caa1",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if result.dhw_power_schedule and i < len(result.dhw_power_schedule):\n",
+  "new": "        if result.dhw_power_schedule and i <= len(result.dhw_power_schedule):\n"
+ },
+ {
+  "name": "1d11f24436471959",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            action[\"dhw_heating_active\"] = dhw_power > 0.1\n",
+  "new": "            action[\"dhw_heating_active\"] = dhw_power >= 0.1\n"
+ },
+ {
+  "name": "e16ae8a6fd6cea40",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if result.dhw_temp_trajectory and i < len(result.dhw_temp_trajectory):\n",
+  "new": "        if result.dhw_temp_trajectory and i <= len(result.dhw_temp_trajectory):\n"
+ },
+ {
+  "name": "119b25afdd5d4988",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if result.predictive_info.get(\"dhw_target_temperature\") is not None:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "35d104f30f878131",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if result.predictive_info:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "64629e9b22df0c16",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    if p_max - p_min >= _MIN_MODULATION_BAND_KW:\n",
+  "new": "    if p_max - p_min > _MIN_MODULATION_BAND_KW:\n"
+ },
+ {
+  "name": "0a673ba4467a184c",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    elif p_max > 0:\n",
+  "new": "    elif p_max >= 0:\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-solver/B.json b/dev/audit/rounds/round11/D3/pins-solver/B.json
new file mode 100644
index 0000000000..3d8a193ef4
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-solver/B.json
@@ -0,0 +1,98 @@
+[
+ {
+  "name": "00298af0aa9d1903",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if not bool(hold.any()):\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "6309f3e4a0a6c45f",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        floor = max(float(self.model.params.min_electrical_power), 0.1)\n",
+  "new": "        floor = (float(self.model.params.min_electrical_power))\n"
+ },
+ {
+  "name": "ce686724ef107650",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "                pinned_off = not _pin_is_free(pin) and pin < 0.5\n",
+  "new": "                pinned_off = not _pin_is_free(pin) or pin < 0.5\n"
+ },
+ {
+  "name": "8fd14c249b86abf7",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "                if pinned_off:\n",
+  "new": "                if False:\n"
+ },
+ {
+  "name": "856aa341a89a6ab0",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            while j >= 0:\n",
+  "new": "            while j > 0:\n"
+ },
+ {
+  "name": "fe3e41de6bdc640a",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "                if not _pin_is_free(pin) and pin < 0.5:\n",
+  "new": "                if not _pin_is_free(pin) or pin < 0.5:\n"
+ },
+ {
+  "name": "d128afa0c1ce3d28",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            out[i] = (min(min_on_power, high), high)\n",
+  "new": "            out[i] = ((min_on_power), high)\n"
+ },
+ {
+  "name": "b94f040a7b0aed92",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if _pin_is_free(pin) or pin < 0.5:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "ad01ae06d7ea84ec",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if p85 <= p25 * 1.05:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "be3a3a75280c7b7e",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        take = min(n_steps, src.size)\n",
+  "new": "        take = (n_steps)\n"
+ },
+ {
+  "name": "0120a5a672990611",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "                    breach = temp <= floor + 0.15\n",
+  "new": "                    breach = temp < floor + 0.15\n"
+ },
+ {
+  "name": "0ecb763c4bcb0828",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "                    breach = temp < floor - 0.25\n",
+  "new": "                    breach = temp <= floor - 0.25\n"
+ },
+ {
+  "name": "bc3a42f14c903439",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "                if temp >= float(req[i]) - 0.5:\n",
+  "new": "                if temp > float(req[i]) - 0.5:\n"
+ },
+ {
+  "name": "8171db177f51df33",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if room <= temp_min_bounds[i] + 0.15:\n",
+  "new": "        if room < temp_min_bounds[i] + 0.15:\n"
+ },
+ {
+  "name": "2aff1f5c0b10dffa",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if surplus is not None and i < len(surplus) and surplus[i] > 1e-6:\n",
+  "new": "        if surplus is not None and i < len(surplus) and surplus[i] >= 1e-6:\n"
+ },
+ {
+  "name": "000221f3921dd956",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if i < len(heat_loss_factors) and heat_loss_factors[i] > 1.1:\n",
+  "new": "        if i < len(heat_loss_factors) and heat_loss_factors[i] >= 1.1:\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-solver/C.json b/dev/audit/rounds/round11/D3/pins-solver/C.json
new file mode 100644
index 0000000000..32e62d5a37
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-solver/C.json
@@ -0,0 +1,116 @@
+[
+ {
+  "name": "c40e66fc9831672f",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        lo = max(20.0, float(p.cop_flow_reference_temp))\n",
+  "new": "        lo = (20.0)\n"
+ },
+ {
+  "name": "ef9a378b671791ca",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        alpha = float(np.clip(self.config.dt_hours / tau, 0.0, 1.0))\n",
+  "new": "        alpha = float((self.config.dt_hours / tau))\n"
+ },
+ {
+  "name": "70791cdb98f8ddd7",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if initial is not None:\n",
+  "new": "            if False:\n"
+ },
+ {
+  "name": "7516dd3d9e66d3ef",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "                    float(p.buffer_max_temp), max(ceiling, float(initial))\n",
+  "new": "                    float(p.buffer_max_temp), (ceiling)\n"
+ },
+ {
+  "name": "d800d2857a698d22",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if future_solar > 0.5:  # > 0.5 kW solar gain is significant\n",
+  "new": "            if future_solar >= 0.5:  # > 0.5 kW solar gain is significant\n"
+ },
+ {
+  "name": "176e4dd6d5aec097",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if future_loss > 1.1:\n",
+  "new": "            if future_loss >= 1.1:\n"
+ },
+ {
+  "name": "7add4cd79387ec24",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if net(hi) > 0.0:\n",
+  "new": "        if net(hi) >= 0.0:\n"
+ },
+ {
+  "name": "bf2229e3f179f4b6",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if net(mid) > 0.0:\n",
+  "new": "            if net(mid) >= 0.0:\n"
+ },
+ {
+  "name": "7da20bf51cc217e6",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "                        np.max(np.clip(req[:steps] - planned[:steps], 0.0, None))\n",
+  "new": "                        np.max((req[:steps] - planned[:steps]))\n"
+ },
+ {
+  "name": "ce5b92d704397d85",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if price_sigma is not None and self.config.price_risk_lambda > 0.0:\n",
+  "new": "        if price_sigma is not None or self.config.price_risk_lambda > 0.0:\n"
+ },
+ {
+  "name": "aab0b73e229ad900",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if np.any(risk > 0.0):\n",
+  "new": "            if np.any(risk >= 0.0):\n"
+ },
+ {
+  "name": "56de38e47369b2b7",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        for i in np.nonzero(refused > 1e-9)[0]:\n",
+  "new": "        for i in np.nonzero(refused >= 1e-9)[0]:\n"
+ },
+ {
+  "name": "df066a5f3f3d3e0f",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if new_cap < float(power_caps[i]) - 1e-9:\n",
+  "new": "            if new_cap <= float(power_caps[i]) - 1e-9:\n"
+ },
+ {
+  "name": "bbcded8a73c6a2f1",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "                int(np.count_nonzero(refused > 1e-9)),\n",
+  "new": "                int(np.count_nonzero(refused >= 1e-9)),\n"
+ },
+ {
+  "name": "977021e3b3964277",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if self.holiday_comfort_night is not None:\n",
+  "new": "            if False:\n"
+ },
+ {
+  "name": "10de422e4e1024a7",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if self.holiday_day_end_hour is not None:\n",
+  "new": "            if False:\n"
+ },
+ {
+  "name": "e4affa9b9b540588",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            return day, night, start, end\n",
+  "new": "            pass\n"
+ },
+ {
+  "name": "0fcdd4bdabc205ea",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if self.day_start_hour_weekend is not None:\n",
+  "new": "            if False:\n"
+ },
+ {
+  "name": "8365c2592bae9886",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if self.day_end_hour_weekend is not None:\n",
+  "new": "            if False:\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-solver/D.json b/dev/audit/rounds/round11/D3/pins-solver/D.json
new file mode 100644
index 0000000000..7f28cb0dad
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-solver/D.json
@@ -0,0 +1,104 @@
+[
+ {
+  "name": "e670e7e026a9f4ec",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    return float(np.clip(savings / baseline_cost * 100.0, -100.0, 100.0))\n",
+  "new": "    return float((savings / baseline_cost * 100.0))\n"
+ },
+ {
+  "name": "eee37674711fa45f",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "PRICE_MEAN_GUESS_EPS = 1e-3\n",
+  "new": "PRICE_MEAN_GUESS_EPS = 0.002e-3\n"
+ },
+ {
+  "name": "23b144fb9583c5c7",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "_MIN_MODULATION_BAND_KW = 0.1\n",
+  "new": "_MIN_MODULATION_BAND_KW = 0.2\n"
+ },
+ {
+  "name": "68ef00f470ecea8d",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "_SAFETY_REPAIR_ROUNDS = 3\n",
+  "new": "_SAFETY_REPAIR_ROUNDS = 6\n"
+ },
+ {
+  "name": "3652dbb5880d62c8",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            pinned = (dhw_power > 1e-6) & (space_power >= headroom - 1e-3)\n",
+  "new": "            pinned = (dhw_power > 1e-6) & (space_power > headroom - 1e-3)\n"
+ },
+ {
+  "name": "b1926550efd8eac4",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            pinned = (dhw_power > 1e-6) & (space_power >= headroom - 1e-3)\n",
+  "new": "            pinned = (dhw_power >= 1e-6) & (space_power >= headroom - 1e-3)\n"
+ },
+ {
+  "name": "fd57e13959b23a4c",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "            if score < best_score - 1e-9:\n",
+  "new": "            if score <= best_score - 1e-9:\n"
+ },
+ {
+  "name": "a4f4c88e7480a514",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if surplus is None or not np.any(surplus[: len(prices)] > 1e-6):\n",
+  "new": "        if surplus is None or not np.any(surplus[: len(prices)] >= 1e-6):\n"
+ },
+ {
+  "name": "0a40fc8d3d37f2ba",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    if np.isfinite(ro) and (not np.isfinite(lo) or ro < lo - 1e-9):\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "f077d8a96cc1e3ed",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    violated = (x < lb) | (x > ub)\n",
+  "new": "    violated = (x < lb) | (x >= ub)\n"
+ },
+ {
+  "name": "6a32950e7b3e62f2",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    forward = (upper_dist >= lower_dist) & ~fitting\n",
+  "new": "    forward = (upper_dist > lower_dist) & ~fitting\n"
+ },
+ {
+  "name": "c5abe60d7c7ca966",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    backward = (upper_dist < lower_dist) & ~fitting\n",
+  "new": "    backward = (upper_dist <= lower_dist) & ~fitting\n"
+ },
+ {
+  "name": "62abf71b9686f2b8",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    if float(np.mean(prices)) > PRICE_MEAN_GUESS_EPS:\n",
+  "new": "    if float(np.mean(prices)) >= PRICE_MEAN_GUESS_EPS:\n"
+ },
+ {
+  "name": "9e9ab1d6567ff65b",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    return 1.0 - 0.8 * ranks / float(max(len(prices) - 1, 1))\n",
+  "new": "    return 1.0 - 0.8 * ranks / float((len(prices) - 1))\n"
+ },
+ {
+  "name": "01e740ed4f78ae95",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    if energy_kwh <= 0 or p_max <= 0 or dt <= 0:\n",
+  "new": "    if energy_kwh <= 0 or p_max <= 0 or dt < 0:\n"
+ },
+ {
+  "name": "09e80cfe3036223e",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "        if remaining <= 0:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "8206a42b98c8dd86",
+  "file": "custom_components/heatpump_optimizer/optimizer.py",
+  "old": "    if baseline_cost <= 0.01:\n",
+  "new": "    if baseline_cost < 0.01:\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-solver/E.json b/dev/audit/rounds/round11/D3/pins-solver/E.json
new file mode 100644
index 0000000000..1ea1aa495e
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-solver/E.json
@@ -0,0 +1,152 @@
+[
+ {
+  "name": "f1549576a94b99be",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "                if need > boost_top:\n",
+  "new": "                if False:\n"
+ },
+ {
+  "name": "35d61c87783ebe66",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "                if known is not None:\n",
+  "new": "                if False:\n"
+ },
+ {
+  "name": "7da9151a6a79c43e",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "            if not candidates:\n                candidates = [j for j in range(0, k + 1) if usable(j)]\n",
+  "new": "            if False:\n                candidates = [j for j in range(0, k + 1) if usable(j)]\n"
+ },
+ {
+  "name": "936bcb2da6441e86",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "                if np.array_equal(plan, before):\n",
+  "new": "                if False:\n"
+ },
+ {
+  "name": "df4de55e12588fdf",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "        weak = np.where((plan > 1e-6) & (plan < min_run_power))[0]\n",
+  "new": "        weak = np.where((plan >= 1e-6) & (plan < min_run_power))[0]\n"
+ },
+ {
+  "name": "3685cdbd27c1680f",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "            jointly_raised: np.ndarray = np.clip(joint, 0.0, p_dhw_max)\n",
+  "new": "            jointly_raised: np.ndarray = (joint)\n"
+ },
+ {
+  "name": "1c0e818b4bb24fcd",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "        repaired: np.ndarray = np.clip(plan, 0.0, p_dhw_max)\n",
+  "new": "        repaired: np.ndarray = (plan)\n"
+ },
+ {
+  "name": "0b51e1d1975513aa",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "        for i in range(min(len(out), len(dhw_pins))):\n",
+  "new": "        for i in range((len(out))):\n"
+ },
+ {
+  "name": "0e3fc2bc64c2bf63",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "            if pin >= 0.5:\n",
+  "new": "            if pin > 0.5:\n"
+ },
+ {
+  "name": "a1ebeff0870dfa76",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "                if need > boost_top:\n",
+  "new": "                if need >= boost_top:\n"
+ },
+ {
+  "name": "7cd9b966a3bd0008",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "                if need <= floor_temps[m]:\n",
+  "new": "                if need < floor_temps[m]:\n"
+ },
+ {
+  "name": "31c1881164f2dcdf",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "            hot = np.where(ramp[1:] >= params.dhw_legionella_temp - 1e-6)[0]\n",
+  "new": "            hot = np.where(ramp[1:] > params.dhw_legionella_temp - 1e-6)[0]\n"
+ },
+ {
+  "name": "7640e80a994db479",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "            if deadline_step < n_steps:\n",
+  "new": "            if deadline_step <= n_steps:\n"
+ },
+ {
+  "name": "8fc6a207d6600867",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "        if surplus is None or not np.any(surplus[: len(prices)] > 1e-6):\n",
+  "new": "        if surplus is None or not np.any(surplus[: len(prices)] >= 1e-6):\n"
+ },
+ {
+  "name": "72882f2ac25c19b1",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "            surplus = np.clip(surplus - space_demand[: len(prices)], 0.0, None)\n",
+  "new": "            surplus = (surplus - space_demand[: len(prices)])\n"
+ },
+ {
+  "name": "a21e5757eab163a7",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "            if not bool(np.all(candidate[pos + 1: end + 1] <= limit + 1e-9)):\n",
+  "new": "            if not bool(np.all(candidate[pos + 1: end + 1] < limit + 1e-9)):\n"
+ },
+ {
+  "name": "41000bf52dbaa1ad",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "        threshold = max(1.0, float(np.percentile(pattern, 60)))\n",
+  "new": "        threshold = (1.0)\n"
+ },
+ {
+  "name": "88d911d796fdd71d",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "        busy_hours = [h for h in range(24) if pattern[h] >= threshold]\n",
+  "new": "        busy_hours = [h for h in range(24) if pattern[h] > threshold]\n"
+ },
+ {
+  "name": "3ec31b99309ca722",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "        if not busy_hours:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "84eb14f49ff66736",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "                j for j in range(max(0, k - max_lead_steps), k + 1) if usable(j)\n",
+  "new": "                j for j in range((0), k + 1) if usable(j)\n"
+ },
+ {
+  "name": "50ae25437a296deb",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "                if take <= 1e-6:\n",
+  "new": "                if take < 1e-6:\n"
+ },
+ {
+  "name": "61862d35b6b2885d",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "        return np.clip(plan, 0.0, p_dhw_max)\n",
+  "new": "        return (plan)\n"
+ },
+ {
+  "name": "5b123e9e5b76ebc3",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "                    plan[j] < p_dhw_max - 1e-6\n",
+  "new": "                    plan[j] <= p_dhw_max - 1e-6\n"
+ },
+ {
+  "name": "4f1f941124291aeb",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "                    and temps[j + 1] < ceiling[j] - 0.1\n",
+  "new": "                    and temps[j + 1] <= ceiling[j] - 0.1\n"
+ },
+ {
+  "name": "91617fb42e33ebdf",
+  "file": "custom_components/heatpump_optimizer/dhw_planner.py",
+  "old": "            pinned = np.where(temps[: b + 1] >= ceiling[: b + 1] - 0.1)[0]\n",
+  "new": "            pinned = np.where(temps[: b + 1] > ceiling[: b + 1] - 0.1)[0]\n"
+ }
+]
\ No newline at end of file
diff --git a/dev/audit/rounds/round11/D3/pins-solver/run.sh b/dev/audit/rounds/round11/D3/pins-solver/run.sh
new file mode 100644
index 0000000000..a510b568d0
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-solver/run.sh
@@ -0,0 +1,15 @@
+#!/bin/bash
+# R11-D3-PINS-solver mutation proof: each spec beside this file through the tracked mutant driver.
+# Run from the repository root:  bash dev/audit/rounds/round11/D3/pins-solver/run.sh [A B C D E]
+# Every spec entry is one wave finding's one-line patch (D3 wave judge, a826f55f8c), its `old` widened
+# by neighbouring lines until it occurs once; mutant_run.py runs its NULL mutant first. A KILLED line is
+# a pin failing under the patch; the NULL line SURVIVED is the same command passing on the unedited tree.
+set -u
+here=dev/audit/rounds/round11/D3/pins-solver
+rc=0
+for n in ${*:-A B C D E}; do
+  echo "== $n"
+  python3 tools/audit/seat/mutant_run.py --spec "$here/$n.json" \
+    --cmd "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py" || rc=1
+done
+exit $rc
diff --git a/dev/programme/delivery/3977.md b/dev/programme/delivery/3977.md
new file mode 100644
index 0000000000..8ef65a029e
--- /dev/null
+++ b/dev/programme/delivery/3977.md
@@ -0,0 +1 @@
+- [#3977](https://github.com/tvofi/heatpump_optimizer/pull/3977) — **open**, test: R11 D3 pins for the solver seam (R11-D3-PINS-solver)
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 2301856426..7efddf4593 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -1728,6 +1728,1024 @@ def _money_pins() -> dict[str, bool]:
     }
 
 
+# >>> R11-D3-PINS-solver D
+def _solver_safe(fn):
+    try:
+        return bool(fn())
+    except Exception:  # noqa: BLE001
+        return False
+
+
+def _pin_e670e7e0():
+    """_savings_percentage: savings beyond the baseline read +/-100 %, never more (e670e7e0)."""
+    from heatpump_optimizer.optimizer import _savings_percentage
+    return (_savings_percentage(2.0, 1.0) == 100.0 and _savings_percentage(-3.0, 1.0) == -100.0
+            and abs(_savings_percentage(0.4, 1.0) - 40.0) < 1e-9)
+
+
+def _svd_opt(n=4, **params):
+    return HeatPumpOptimizer(ThermalModel(ThermalParameters(**params)), OptimizationConfig(
+        horizon_hours=n, time_step_minutes=60, target_temp=21.0, min_temp=19.0, max_temp=23.0))
+
+
+def _svd_coopt(space0, dhw0, score):
+    """(re-plan asked for, re-plan adopted) from _co_optimize on a 4-step plan, 5 kW ceiling, best score 10."""
+    import heatpump_optimizer.optimizer as om
+    built, new = [], np.array([0.0, 1.0, 0.0, 0.0])
+    planner = SimpleNamespace(_dhw_coil_wood_forecast=lambda *a: None)
+    with mock.patch.object(om.duty_legs, "space_headroom", lambda *a: np.full(4, 5.0)), \
+            mock.patch.object(om, "_dhw_build", lambda *a, **k: (
+                built.append(1) or SimpleNamespace(schedule=new), None)):
+        out = _svd_opt(dhw_enabled=True)._co_optimize(
+            None, space_power=np.array([space0, 1.0, 1.0, 1.0]), dhw_power=np.array([dhw0, 0.0, 0.0, 0.0]),
+            status="ok", best_score=10.0, solve_space=lambda r, s: (s, "cand", score), p_max=5.0,
+            planner=planner)
+    return bool(built), bool(np.array_equal(out[1], new))
+
+
+def _svd_fd(x0, eps, lb, ub):
+    from heatpump_optimizer.optimizer import _fd_steps
+    return float(_fd_steps(np.array([x0]), eps, [(lb, ub)])[0][0])
+
+
+def _svd_weights(*prices):
+    from heatpump_optimizer.optimizer import _price_guess_weights
+    return _price_guess_weights(np.array(prices, dtype=float)).tolist()
+
+
+def _svd_start(energy, p_max, dt):
+    from heatpump_optimizer.optimizer import _price_ranked_start
+    return _price_ranked_start(np.array([3.0, 1.0, 2.0, 4.0]), energy, p_max, dt).tolist()
+
+
+def _pin_eee37674():
+    """<module>: a 1e-4 SEK/kWh horizon mean is below PRICE_MEAN_GUESS_EPS and gets the rank guess (eee37674)."""
+    return (np.allclose(_svd_weights(0.0, 0.0, 0.0, 4e-4), [1.0, 2.2 / 3, 1.4 / 3, 0.2])
+            and _svd_weights(1.0, 1.0, 1.0, 5.0) == [1.0, 1.0, 1.0, 0.2])
+
+
+def _pin_23b144fb():
+    """<module>: a 0.15 kW modulation band clears _MIN_MODULATION_BAND_KW and is graded in-band (23b144fb)."""
+    from heatpump_optimizer.optimizer import _power_fraction
+    pump = lambda lo, hi: SimpleNamespace(min_electrical_power=lo, max_electrical_power=hi)  # noqa: E731
+    return (abs(_power_fraction(1.10, pump(1.0, 1.15)) - 2 / 3) < 1e-6
+            and abs(_power_fraction(1.25, pump(1.0, 1.5)) - 0.5) < 1e-9
+            and abs(_power_fraction(0.5, pump(1.0, 1.0)) - 0.5) < 1e-9)
+
+
+def _pin_68ef00f4():
+    """<module>: a manual plan that never repairs is checked 3 rounds + once, then abandoned (68ef00f4)."""
+    from heatpump_optimizer.optimizer import ForecastSeries, SolveInputs, SolveLimits
+
+    def run(pins):
+        calls = []
+
+        def release(self, result, tmin, sp, dp):
+            calls.append(1)
+            return ([] if sp is None else [i for i, v in enumerate(sp) if v < 0.5][:1]), []
+
+        with mock.patch.object(HeatPumpOptimizer, "_safety_release_steps", release):
+            res = _svd_opt(6).optimize(inputs=SolveInputs(
+                state=ThermalState(room_temperature=20.0, slab_temperature=22.0, outdoor_temperature=-10.0),
+                start_time=datetime(2026, 1, 15, 12, 0),
+                forecast=ForecastSeries(prices=np.full(6, 2.0), outdoor_temps=np.full(6, -10.0)),
+                limits=SolveLimits(space_pins=pins)))
+        return len(calls), len(res.manual_released_space)
+
+    return run(np.zeros(6)) == (4, 6) and run(None)[1] == 0
+
+
+def _pin_3652dbb5():
+    """_co_optimize: space power exactly 1e-3 under its headroom counts as pinned and re-plans (3652dbb5)."""
+    return _svd_coopt(5.0 - 1e-3, 1.0, 9.0) == (True, True) and _svd_coopt(1.0, 1.0, 9.0) == (False, False)
+
+
+def _pin_b1926550():
+    """_co_optimize: a step with exactly 1e-6 kW of hot water is not a contended step (b1926550)."""
+    return _svd_coopt(5.0, 1e-6, 9.0) == (False, False) and _svd_coopt(5.0, 1.0, 9.0) == (True, True)
+
+
+def _pin_fd57e139():
+    """_co_optimize: a re-plan scoring exactly 1e-9 better is not adopted, a clearly better one is (fd57e139)."""
+    return _svd_coopt(5.0, 1.0, 10.0 - 1e-9) == (True, False) and _svd_coopt(5.0, 1.0, 9.0) == (True, True)
+
+
+def _pin_a4f4c88e():
+    """_energy_cost_fn: a PV surplus of exactly 1e-6 kW is priced grid-only, 2e-6 is credited (a4f4c88e)."""
+    opt = _svd_opt()
+
+    def cost(peak):
+        opt._pv_surplus = np.array([0.0, peak, peak, 0.0])
+        return opt._energy_cost_fn(np.full(4, 2.0), 1.0)(np.ones(4))
+
+    return cost(1e-6) == 8.0 and cost(0.0) == 8.0 and 8.0 - 1e-5 < cost(2e-6) < 8.0
+
+
+def _pin_0a40fc8d():
+    """_better_objective: the right plan wins when it is finite and lower, or the left is not finite (0a40fc8d)."""
+    from heatpump_optimizer.optimizer import _better_objective
+    lo, hi, bad = (SimpleNamespace(objective_value=v) for v in (1.0, 2.0, float("inf")))
+    return (_better_objective(hi, lo) is lo and _better_objective(bad, hi) is hi
+            and _better_objective(lo, hi) is lo and _better_objective(lo, bad) is lo)
+
+
+def _pin_f077d8a9():
+    """_fd_steps: a forward step landing exactly on the upper bound is kept, one past it is flipped (f077d8a9)."""
+    return _svd_fd(0.5, 0.25, 0.0, 0.75) == 0.25 and _svd_fd(0.5, 0.25, 0.0, 0.625) == -0.25
+
+
+def _pin_6a32950e():
+    """_fd_steps: centred in a box narrower than 2*eps, the step shrinks to the upper distance (6a32950e)."""
+    return _svd_fd(0.5, 0.25, 0.375, 0.625) == 0.125 and _svd_fd(0.5, 0.25, 0.375, 0.75) == 0.25
+
+
+def _pin_c5abe60d():
+    """_fd_steps: centred in a box narrower than 2*eps, the step goes forward, never backward (c5abe60d)."""
+    return _svd_fd(1.0, 0.5, 0.75, 1.25) == 0.25 and _svd_fd(1.0, 0.5, 0.75, 1.125) == -0.25
+
+
+def _pin_62abf71b():
+    """_price_guess_weights: a horizon mean of exactly PRICE_MEAN_GUESS_EPS takes the rank guess (62abf71b)."""
+    return np.allclose(_svd_weights(1e-3, 1e-3), [1.0, 0.2]) and _svd_weights(1.0, 3.0) == [1.0, 0.2]
+
+
+def _pin_9e9ab1d6():
+    """_price_guess_weights: a one-step non-positive horizon weighs 1.0, not NaN (9e9ab1d6)."""
+    return _svd_weights(0.0) == [1.0] and _svd_weights(-0.5) == [1.0] and np.allclose(_svd_weights(-1.0, -3.0, -2.0), [0.2, 1.0, 0.6])
+
+
+def _pin_01e740ed():
+    """_price_ranked_start: a zero-length step yields the all-off schedule, not a division by zero (01e740ed)."""
+    return _svd_start(1.0, 2.0, 0.0) == [0.0] * 4 and _svd_start(1.0, 2.0, 0.5) == [0.0, 2.0, 0.0, 0.0]
+
+
+def _pin_09e80cfe():
+    """_price_ranked_start: once the energy is placed no later step is written, even on a float residue (09e80cfe)."""
+    sched = _svd_start(0.1, 0.7, 1.0 / 12.0)
+    return (min(sched) == 0.0 and sched[0] == 0.0 and sched[3] == 0.0 and sched[1] == 0.7
+            and 0.0 < sched[2] < 0.7 and _svd_start(3.0, 2.0, 0.5) == [2.0, 2.0, 2.0, 0.0])
+
+
+def _pin_8206a42b():
+    """_savings_percentage: a baseline of exactly 0.01 is still too small to quote a percentage (8206a42b)."""
+    from heatpump_optimizer.optimizer import _savings_percentage
+    return _savings_percentage(0.005, 0.01) == 0.0 and abs(_savings_percentage(0.005, 0.02) - 25.0) < 1e-9
+
+
+def _solver_pins_D() -> dict[str, bool]:
+    names = {
+        "e670e7e0 savings percentage stays in [-100, 100]": _pin_e670e7e0,
+        "eee37674 near-zero price mean takes the rank guess": _pin_eee37674,
+        "23b144fb 0.15 kW band graded in-band": _pin_23b144fb,
+        "68ef00f4 manual plan repaired at most three rounds": _pin_68ef00f4,
+        "3652dbb5 space at headroom tolerance edge is pinned": _pin_3652dbb5,
+        "b1926550 1e-6 kW hot water is not contention": _pin_b1926550,
+        "fd57e139 re-plan 1e-9 better is not adopted": _pin_fd57e139,
+        "a4f4c88e 1e-6 kW surplus priced grid-only": _pin_a4f4c88e,
+        "0a40fc8d lower finite objective on the right wins": _pin_0a40fc8d,
+        "f077d8a9 step onto the upper bound kept": _pin_f077d8a9,
+        "6a32950e narrow-box tie steps the upper distance": _pin_6a32950e,
+        "c5abe60d narrow-box tie never steps backward": _pin_c5abe60d,
+        "62abf71b mean equal to eps takes the rank guess": _pin_62abf71b,
+        "9e9ab1d6 one-step rank weight is 1.0": _pin_9e9ab1d6,
+        "01e740ed zero dt gives the all-off start": _pin_01e740ed,
+        "09e80cfe no step written after the energy is placed": _pin_09e80cfe,
+        "8206a42b baseline of exactly 0.01 reads 0 %": _pin_8206a42b,
+    }
+    return {name: _solver_safe(fn) for name, fn in names.items()}
+# <<< R11-D3-PINS-solver D
+
+
+# >>> R11-D3-PINS-solver B
+_SVB_NAN = float("nan")
+
+
+def _svb_opt(min_kw=1.0, dhw_req=None):
+    """A real optimizer whose model's minimum power and hot-water requirement are set."""
+    params = ThermalParameters()
+    params.min_electrical_power = min_kw
+    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(
+        horizon_hours=6, time_step_minutes=60, target_temp=21.0, min_temp=18.0, max_temp=24.0))
+    opt._dhw_requirement = None if dhw_req is None else np.array(dhw_req, dtype=float)
+    return opt
+
+
+def _svb_release(room_after, pins, dhw_after=None, dhw_pins=None, dhw_req=None):
+    """_safety_release_steps over a 20 C floor; ``room_after[i]`` is the room after step i."""
+    n = len(room_after)
+    result = SimpleNamespace(
+        power_schedule=[0.0] * n, sensor_trajectory=lambda _two: [21.0, *room_after],
+        dhw_power_schedule=[0.0] * len(dhw_after or []), dhw_temp_trajectory=[55.0, *(dhw_after or [])])
+    return _svb_opt(dhw_req=dhw_req)._safety_release_steps(
+        result, np.full(n, 20.0), np.array(pins, dtype=float),
+        None if dhw_pins is None else np.array(dhw_pins, dtype=float))
+
+
+def _svb_hold(prices):
+    """_derive_hold_schedule for a plan charging in its first two of eight steps."""
+    opt = _svb_opt()
+    p_max = opt.model.params.max_electrical_power
+    out = opt._derive_hold_schedule(
+        np.array([p_max, p_max, 0, 0, 0, 0, 0, 0], dtype=float), np.array(prices, dtype=float), np.full(8, 19.0))
+    if out is None:
+        return None
+    top = float(out.max())
+    return ["hold" if v == 19.0 else "default" if v == top else "other" for v in out]
+
+
+def _svb_reason(room1=22.0, surplus0=None, loss0=1.0):
+    """classify_space_steps' reason for a running, cheapest step 0 of twenty."""
+    from heatpump_optimizer.optimizer import classify_space_steps
+    power = np.zeros(20)
+    power[0] = 2.0
+    prices = np.full(20, 2.0)
+    prices[0] = 1.0
+    rooms = np.full(21, 22.0)
+    rooms[1] = room1
+    surplus = None
+    if surplus0 is not None:
+        surplus = np.zeros(20)
+        surplus[0] = surplus0
+    loss = np.ones(20)
+    loss[0] = loss0
+    return classify_space_steps(power, prices, rooms, np.full(20, 20.0), loss, surplus, 20)[0]
+
+
+def _pin_00298af0():
+    """_derive_hold_schedule: charging that runs straight into the peak has no hold step and no candidate (00298af0)."""
+    return (_svb_hold([1, 1, 5, 5, 5, 5, 5, 5]) is None
+            and _svb_hold([1, 1, 3, 3, 3, 3, 5, 5]) == ["default"] * 2 + ["hold"] * 4 + ["default"] * 2)
+
+
+def _pin_ad01ae06():
+    """_derive_hold_schedule: a price spread under 5 % yields no candidate (ad01ae06)."""
+    return (_svb_hold([1.0, 1.0, 1.02, 1.02, 1.02, 1.02, 1.04, 1.04]) is None
+            and _svb_hold([1.0, 1.0, 1.5, 1.5, 1.5, 1.5, 2.0, 2.0]) is not None)
+
+
+def _pin_6309f3e4():
+    """_pin_on_power: a forced-on step is at least 0.1 kW even when the pump's minimum is 0 (6309f3e4)."""
+    return (_svb_opt(0.0)._pin_on_power(5.0) == 0.1 and _svb_opt(0.8)._pin_on_power(5.0) == 0.8
+            and _svb_opt(0.8)._pin_on_power(0.05) == 0.05)
+
+
+def _pin_be3a3a75():
+    """_normalise_pins: a pin array shorter than the horizon is padded with free steps (be3a3a75)."""
+    short = HeatPumpOptimizer._normalise_pins(np.array([1.0, 0.0]), 4)
+    same = HeatPumpOptimizer._normalise_pins(np.array([1.0, 0.0]), 2)
+    return (short.tolist()[:2] == [1.0, 0.0] and bool(np.isnan(short[2:]).all()) and len(short) == 4
+            and same.tolist() == [1.0, 0.0])
+
+
+def _pin_d128afa0():
+    """_apply_pins_to_bounds: a forced-on step with no headroom keeps a (0, 0) bound (d128afa0)."""
+    from heatpump_optimizer.optimizer import _apply_pins_to_bounds
+    out = _apply_pins_to_bounds([(0.0, 0.0), (0.0, 3.0)], np.array([1.0, 1.0]), 0.8)
+    return out == [(0.0, 0.0), (0.8, 3.0)]
+
+
+def _pin_b94f040a():
+    """_mark_manual_reasons: free and forced-off steps keep their reason, a forced-on one reads manual_plan (b94f040a)."""
+    from heatpump_optimizer.optimizer import _mark_manual_reasons
+    out = _mark_manual_reasons(["idle_coasting", "cheap_price", "cheap_price", "comfort_floor"],
+                               np.array([_SVB_NAN, 0.0, 1.0, 1.0]))
+    return out == ["idle_coasting", "cheap_price", "manual_plan", "comfort_floor"]
+
+
+def _pin_ce686724():
+    """_safety_release_steps: a forced-ON step sitting at the floor releases nothing (ce686724)."""
+    return (_svb_release([22.0, 20.0], [0.0, 1.0]) == ([], [])
+            and _svb_release([22.0, 19.0], [0.0, 1.0]) == ([0], []))
+
+
+def _pin_8fd14c24():
+    """_safety_release_steps: a forced-off step 0.1 K above the floor is released (8fd14c24)."""
+    return (_svb_release([20.1, 22.0], [0.0, _SVB_NAN]) == ([0], [])
+            and _svb_release([21.0, 22.0], [0.0, _SVB_NAN]) == ([], []))
+
+
+def _pin_856aa341():
+    """_safety_release_steps: a breach at a forced-off step 0 releases step 0 itself (856aa341)."""
+    return (_svb_release([19.0], [0.0]) == ([0], [])
+            and _svb_release([22.0, 19.0], [_SVB_NAN, 0.0]) == ([1], []))
+
+
+def _pin_fe3e41de():
+    """_safety_release_steps: a breach behind a forced-on step still releases the off-block before it (fe3e41de)."""
+    return (_svb_release([22.0, 22.0, 22.0, 19.0], [0.0, 0.0, 1.0, _SVB_NAN]) == ([0, 1], [])
+            and _svb_release([22.0, 22.0, 22.0, 19.0], [1.0, 1.0, 1.0, _SVB_NAN]) == ([], []))
+
+
+def _pin_0120a5a6():
+    """_safety_release_steps: a forced-off step at exactly floor + 0.15 is released (0120a5a6)."""
+    return (_svb_release([20.15], [0.0]) == ([0], []) and _svb_release([20.2], [0.0]) == ([], []))
+
+
+def _pin_0ecb763c():
+    """_safety_release_steps: a free step at exactly floor - 0.25 is not a breach (0ecb763c)."""
+    return (_svb_release([22.0, 19.75], [0.0, _SVB_NAN]) == ([], [])
+            and _svb_release([22.0, 19.7], [0.0, _SVB_NAN]) == ([0], []))
+
+
+def _pin_bc3a42f1():
+    """_safety_release_steps: hot water at exactly requirement - 0.5 releases no hot-water pin (bc3a42f1)."""
+    def dhw(temp):
+        return _svb_release([22.0], [_SVB_NAN], dhw_after=[temp], dhw_pins=[0.0], dhw_req=[50.0])
+    return dhw(49.5) == ([], []) and dhw(49.4) == ([], [0])
+
+
+def _pin_8171db17():
+    """classify_space_steps: a running step ending exactly 0.15 K above its floor reads comfort_floor (8171db17)."""
+    return _svb_reason(room1=20.15) == "comfort_floor" and _svb_reason(room1=20.2) == "cheap_price"
+
+
+def _pin_2aff1f5c():
+    """classify_space_steps: a PV surplus of exactly 1e-6 kW is not solar_surplus (2aff1f5c)."""
+    return _svb_reason(surplus0=1e-6) == "cheap_price" and _svb_reason(surplus0=0.5) == "solar_surplus"
+
+
+def _pin_000221f3():
+    """classify_space_steps: a heat-loss factor of exactly 1.1 is not preheat_weather (000221f3)."""
+    return _svb_reason(loss0=1.1) == "cheap_price" and _svb_reason(loss0=1.3) == "preheat_weather"
+
+
+def _solver_pins_B() -> dict[str, bool]:
+    return {
+        "00298af0 no hold step, no hold schedule": _solver_safe(_pin_00298af0),
+        "6309f3e4 forced-on power floor 0.1 kW": _solver_safe(_pin_6309f3e4),
+        "ce686724 forced-on step at floor releases nothing": _solver_safe(_pin_ce686724),
+        "8fd14c24 forced-off step near floor released": _solver_safe(_pin_8fd14c24),
+        "856aa341 release walk reaches step 0": _solver_safe(_pin_856aa341),
+        "fe3e41de release walk passes a forced-on step": _solver_safe(_pin_fe3e41de),
+        "d128afa0 forced-on bound clamped to headroom": _solver_safe(_pin_d128afa0),
+        "b94f040a manual reason only on forced-on steps": _solver_safe(_pin_b94f040a),
+        "ad01ae06 flat prices, no hold schedule": _solver_safe(_pin_ad01ae06),
+        "be3a3a75 short pins padded free": _solver_safe(_pin_be3a3a75),
+        "0120a5a6 forced-off breach tie floor+0.15": _solver_safe(_pin_0120a5a6),
+        "0ecb763c free-step breach tie floor-0.25": _solver_safe(_pin_0ecb763c),
+        "bc3a42f1 hot-water release tie requirement-0.5": _solver_safe(_pin_bc3a42f1),
+        "8171db17 comfort_floor tie": _solver_safe(_pin_8171db17),
+        "2aff1f5c solar_surplus tie": _solver_safe(_pin_2aff1f5c),
+        "000221f3 preheat_weather tie": _solver_safe(_pin_000221f3),
+    }
+# <<< R11-D3-PINS-solver B
+
+
+# >>> R11-D3-PINS-solver C
+_SVC_STATE = ThermalState(room_temperature=21.0, slab_temperature=25.0, outdoor_temperature=-5.0)
+
+
+def _svc_opt(lam=0.0, **params):
+    return HeatPumpOptimizer(ThermalModel(ThermalParameters(**params)), OptimizationConfig(
+        horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0,
+        price_risk_lambda=lam))
+
+
+def _svc_pair(day):
+    """_comfort_pair on 2026-01-<day> noon: weekday 21/19.5 07-22, weekend 22/20 09-23, holiday
+    20/17 08-20; Wed 14 and Sat 17 are holidays, Wed 21 and Sat 24 are not."""
+    cfg = OptimizationConfig(
+        comfort_temp_day=21.0, comfort_temp_night=19.5, day_start_hour=7, day_end_hour=22,
+        comfort_temp_day_weekend=22.0, comfort_temp_night_weekend=20.0, day_start_hour_weekend=9,
+        day_end_hour_weekend=23, holiday_comfort_day=20.0, holiday_comfort_night=17.0,
+        holiday_day_start_hour=8, holiday_day_end_hour=20,
+        holiday_dates=frozenset({datetime(2026, 1, 14).date(), datetime(2026, 1, 17).date()}))
+    when = datetime(2026, 1, day, 12, tzinfo=timezone.utc)
+    return cfg._comfort_pair(when), cfg.get_comfort_temp(21.0, when)
+
+
+def _svc_caps(initial):
+    """The buffer settlement cap of a 750 L valve tank on a -20 C day (charge ceiling 35 C)."""
+    o = _svc_opt(two_zone_enabled=True, buffer_tank_volume=750.0, mixing_valve_mode="manual",
+                 buffer_max_temp=70.0)
+    o._initial_buffer_temp = initial
+    return o._settlement_caps(np.full(96, -20.0))["buffer"]
+
+
+def _svc_ceiling(cop):
+    """_buffer_charge_ceiling with no house draw (25 C outside), no standby loss (the tank's
+    room hotter than the tank) and the pump's COP answered by ``cop(store_temp)``."""
+    import heatpump_optimizer.optimizer as om
+    o = _svc_opt()
+    with mock.patch.object(om, "TANK_ROOM_AMBIENT_TEMP", 100.0), mock.patch.object(
+            o.model, "marginal_cop", lambda *a, store_temp, **k: cop(store_temp)):
+        return o._buffer_charge_ceiling(25.0)
+
+
+def _svc_stash(sigma):
+    prices = [1.0, 2.0, 3.0, 4.0]
+    out = _svc_opt(lam=0.5)._stash_price_horizon(
+        _SVC_STATE, 4, [True, True, False, False], sigma, prices, [0.0] * 4)
+    return out, prices
+
+
+def _svc_tighten(refused, caps):
+    """(changed, caps, logged counts) of _tighten_buffer_caps, the simulation answering ``refused``."""
+    import heatpump_optimizer.optimizer as om
+    o, caps, seen = _svc_opt(), np.array(caps, dtype=float), []
+    h = logging.Handler(logging.DEBUG)
+    h.emit = lambda r: seen.append(r.args[0]) if str(r.msg).startswith("Buffer cap tightened") else None
+    old = om._LOGGER.level
+    om._LOGGER.addHandler(h)
+    om._LOGGER.setLevel(logging.DEBUG)
+    try:
+        with mock.patch.object(o.model, "simulate_trajectory",
+                               lambda **kw: (None,) * 5 + (np.asarray(refused, dtype=float), None)):
+            changed = o._tighten_buffer_caps(
+                SimpleNamespace(outdoor_temps=np.full(4, -5.0), humidity=None), _SVC_STATE,
+                SimpleNamespace(power_schedule=np.full(4, 2.0)), caps, 0.25)
+    finally:
+        om._LOGGER.removeHandler(h)
+        om._LOGGER.setLevel(old)
+    return changed, caps.tolist(), seen
+
+
+def _pin_c40e66fc():
+    """_buffer_charge_ceiling: a pump that cannot charge at -30 C keeps the 35 C flow reference (c40e66fc)."""
+    o = _svc_opt()
+    return o._buffer_charge_ceiling(-30.0) == 35.0 and o._buffer_charge_ceiling(15.0) == 70.0
+
+
+def _pin_ef9a378b():
+    """_power_to_displace_schedule: a PID constant under the step follows the command, no ringing (ef9a378b)."""
+    def run(tau):
+        o = _svc_opt(ecl110_pid_time_constant_hours=tau)
+        pw = np.array([0.0] * 4 + [o.model.params.max_electrical_power] * 4 + [0.0] * 4)
+        return o._power_to_displace_schedule(pw, np.full(12, -5.0))
+    want = [-19.6] * 4 + [20.0] * 4 + [-19.6] * 4
+    return run(0.1) == want and run(0.25) == want
+
+
+def _pin_70791cdb():
+    """_settlement_caps: a tank starting at 60 C above the 35 C charge ceiling is valued to 60 C (70791cdb)."""
+    return _svc_caps(60.0) == 60.0 and _svc_caps(None) == 35.0
+
+
+def _pin_7516dd3d():
+    """_settlement_caps: the start temperature raises the buffer cap, bounded by the 70 C rating (7516dd3d)."""
+    return _svc_caps(80.0) == 70.0 and _svc_caps(50.0) == 50.0 and _svc_caps(30.0) == 35.0
+
+
+def _pin_d800d285():
+    """_anticipatory_weights: exactly 0.5 kW of coming sun leaves the weight at 1 (d800d285)."""
+    w = _svc_opt()._anticipatory_weights
+    return (w(2, 0.25, np.full(2, 0.5), np.ones(2)).tolist() == [1.0, 1.0]
+            and w(2, 0.25, np.full(2, 1.0), np.ones(2)).tolist() == [0.7, 0.7])
+
+
+def _pin_176e4dd6():
+    """_anticipatory_weights: a loss factor of exactly 1.1 leaves the weight at 1 (176e4dd6)."""
+    w = _svc_opt()._anticipatory_weights
+    return (w(2, 0.25, np.zeros(2), np.full(2, 1.1)).tolist() == [1.0, 1.0]
+            and w(2, 0.25, np.zeros(2), np.full(2, 1.25)).tolist() == [1.25, 1.25])
+
+
+def _pin_7add4cd7():
+    """_buffer_charge_ceiling: a net charge rate of exactly 0 at the rating is not chargeable (7add4cd7)."""
+    return _svc_ceiling(lambda t: 0.0) == 35.0 and _svc_ceiling(lambda t: 1.0) == 70.0
+
+
+def _pin_bf2229e3():
+    """_buffer_charge_ceiling: bisection stops below a midpoint whose net charge rate is exactly 0 (bf2229e3)."""
+    return 52.0 < _svc_ceiling(lambda t: 1.0 if t < 52.5 else 0.0) < 52.5
+
+
+def _pin_7da20bf5():
+    """_publish_breach_reports: a DHW-blocked tank that stays above its requirement reports 0 (7da20bf5)."""
+    def run(traj):
+        o = _svc_opt()
+        o._dhw_requirement = np.full(4, 45.0)
+        res = SimpleNamespace(sensor_trajectory=lambda two_zone: [21.0] * 5,
+                              dhw_temp_trajectory=traj, predictive_info={})
+        o._publish_breach_reports(res, None, False, True, 4, np.full(4, 19.0))
+        return res.predictive_info["dhw_floor_breach_c"]
+    return run([60.0, 59.0, 58.0, 57.0, 56.0]) == 0.0 and run([60.0, 50.0, 44.0, 42.5, 46.0]) == 2.5
+
+
+def _pin_ce5b92d7():
+    """_stash_price_horizon: a risk lambda with no price sigma leaves the prices untouched (ce5b92d7)."""
+    out, prices = _svc_stash(None)
+    return out is prices and _svc_stash([0.5] * 4)[0].tolist() == [1.0, 2.0, 3.25, 4.25]
+
+
+def _pin_aab0b73e():
+    """_stash_price_horizon: a NaN sigma on an unpublished step adds no risk to the prices (aab0b73e)."""
+    out, prices = _svc_stash([0.0, 0.0, float("nan"), 0.0])
+    return out is prices
+
+
+def _pin_56de38e4():
+    """_tighten_buffer_caps: a step refusing exactly 1e-9 kW is not tightened (56de38e4)."""
+    return (_svc_tighten([1e-9, 0, 0, 0], [3.0] * 4)[:2] == (False, [3.0] * 4)
+            and _svc_tighten([0.5, 0, 0, 0], [3.0] * 4)[0] is True)
+
+
+def _pin_df066a5f():
+    """_tighten_buffer_caps: a cap exactly 1e-9 above the new cap is left alone (df066a5f)."""
+    new = _svc_tighten([0.5, 0, 0, 0], [1e9] * 4)[1][0]
+    tie = new + 1e-9
+    for _ in range(64):
+        if tie - 1e-9 == new:
+            break
+        tie = float(np.nextafter(tie, np.inf if tie - 1e-9 < new else -np.inf))
+    return (tie - 1e-9 == new and 0.0 < new < 3.0
+            and _svc_tighten([0.5, 0, 0, 0], [tie, 3.0, 3.0, 3.0])[:2] == (False, [tie, 3.0, 3.0, 3.0])
+            and _svc_tighten([0.5, 0, 0, 0], [3.0] * 4)[:2] == (True, [new, 3.0, 3.0, 3.0]))
+
+
+def _pin_bbcded8a():
+    """_tighten_buffer_caps: the tightened-step count it logs leaves out a 1e-9 kW refusal (bbcded8a)."""
+    return _svc_tighten([1e-9, 0.5, 0, 0], [3.0] * 4)[2] == [1]
+
+
+def _pin_977021e3():
+    """_comfort_pair: a holiday's night comfort override applies (977021e3)."""
+    return _svc_pair(14)[0][1] == 17.0 and _svc_pair(21)[0] == (21.0, 19.5, 7, 22)
+
+
+def _pin_10de422e():
+    """_comfort_pair: a holiday's day-end hour override applies, so 21:00 is night (10de422e)."""
+    return _svc_pair(14)[0][3] == 20 and _svc_pair(14)[1] == 17.0 and _svc_pair(21)[1] == 21.0
+
+
+def _pin_e4affa9b():
+    """_comfort_pair: a holiday on a Saturday keeps the holiday values over the weekend's (e4affa9b)."""
+    return _svc_pair(17)[0] == (20.0, 17.0, 8, 20)
+
+
+def _pin_0fcdd4bd():
+    """_comfort_pair: the weekend day-start hour override applies on a plain Saturday (0fcdd4bd)."""
+    return _svc_pair(24)[0][2] == 9 and _svc_pair(21)[0][2] == 7
+
+
+def _pin_8365c259():
+    """_comfort_pair: the weekend day-end hour override applies on a plain Saturday (8365c259)."""
+    return _svc_pair(24)[0][3] == 23 and _svc_pair(24)[1] == 22.0 and _svc_pair(21)[0][3] == 22
+
+
+def _solver_pins_C() -> dict[str, bool]:
+    return {
+        "c40e66fc charge ceiling floored at the flow reference": _solver_safe(_pin_c40e66fc),
+        "ef9a378b displace filter alpha capped at 1": _solver_safe(_pin_ef9a378b),
+        "70791cdb settlement cap floored at a hot start tank": _solver_safe(_pin_70791cdb),
+        "7516dd3d settlement cap start floor bounded by rating": _solver_safe(_pin_7516dd3d),
+        "d800d285 warm-start weight at 0.5 kW solar": _solver_safe(_pin_d800d285),
+        "176e4dd6 warm-start weight at loss factor 1.1": _solver_safe(_pin_176e4dd6),
+        "7add4cd7 charge ceiling at net(hi) == 0": _solver_safe(_pin_7add4cd7),
+        "bf2229e3 charge ceiling at net(mid) == 0": _solver_safe(_pin_bf2229e3),
+        "7da20bf5 dhw floor breach never negative": _solver_safe(_pin_7da20bf5),
+        "ce5b92d7 risk lambda without sigma": _solver_safe(_pin_ce5b92d7),
+        "aab0b73e NaN sigma adds no risk": _solver_safe(_pin_aab0b73e),
+        "56de38e4 1e-9 kW refusal not tightened": _solver_safe(_pin_56de38e4),
+        "df066a5f cap 1e-9 above new cap kept": _solver_safe(_pin_df066a5f),
+        "bbcded8a tightened-step count logged": _solver_safe(_pin_bbcded8a),
+        "977021e3 holiday night comfort": _solver_safe(_pin_977021e3),
+        "10de422e holiday day-end hour": _solver_safe(_pin_10de422e),
+        "e4affa9b holiday beats weekend": _solver_safe(_pin_e4affa9b),
+        "0fcdd4bd weekend day-start hour": _solver_safe(_pin_0fcdd4bd),
+        "8365c259 weekend day-end hour": _solver_safe(_pin_8365c259),
+    }
+# <<< R11-D3-PINS-solver C
+
+
+# >>> R11-D3-PINS-solver A
+_SVA_T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
+
+
+def _sva_act(at_s=900, n=4, power=2.0, **extra):
+    """The action a hand-built n-step 15-minute plan gives ``at_s`` seconds after its start, on a 0.5..3.0 kW pump."""
+    from heatpump_optimizer.optimizer import OptimizationResult
+    r = OptimizationResult(
+        power_schedule=[power] * n, room_temp_trajectory=[21.0] * (n + 1), slab_temp_trajectory=[22.0] * (n + 1),
+        timestamps=[_SVA_T0 + timedelta(minutes=15 * k) for k in range(n)], prices=[1.0] * n,
+        predicted_cost=1.0, baseline_cost=1.0, predicted_savings=0.0, savings_percentage=0.0,
+        optimal_setpoints=[21.0] * n, status="optimal", heat_pump_on_schedule=[True] * n)
+    for k, v in extra.items():
+        setattr(r, k, v)
+    opt = HeatPumpOptimizer(ThermalModel(ThermalParameters(min_electrical_power=0.5, max_electrical_power=3.0)),
+                            OptimizationConfig())
+    return opt.get_current_action(r, _SVA_T0 + timedelta(seconds=at_s))
+
+
+def _sva_mode(power):
+    return _sva_act(power=power)["mode"]
+
+
+def _sva_short(field, key, past="absent"):
+    """A two-entry ``field`` on a four-step plan: read inside it at step 1, not at step 2 (index == length)."""
+    return (_sva_act(900, **{field: [0.5, 0.5]}).get(key, "absent") == 0.5
+            and _sva_act(1800, **{field: [0.5, 0.5]}).get(key, "absent") == past)
+
+
+def _sva_frac(power, lo, hi):
+    from heatpump_optimizer.optimizer import _power_fraction
+    return _power_fraction(power, ThermalParameters(min_electrical_power=lo, max_electrical_power=hi))
+
+
+def _pin_b143b01c():
+    """get_current_action: a step at 0.6 of the band is mode normal, one at 0.84 pre_heat (b143b01c)."""
+    return _sva_mode(2.0) == "normal" and _sva_mode(2.6) == "pre_heat"
+
+
+def _pin_a581fead():
+    """get_current_action: a step at 0.8 of the band is mode pre_heat, one at 0.6 normal (a581fead)."""
+    return _sva_mode(2.5) == "pre_heat" and _sva_mode(2.0) == "normal"
+
+
+def _pin_f3126cd4():
+    """get_current_action: a one-step plan read 300 s early clamps to its step, as a two-step one does (f3126cd4)."""
+    return all(_sva_act(-300, n=n)["mode"] == "normal" for n in (1, 2))
+
+
+def _pin_f58c6d03():
+    """get_current_action: exactly one step before the plan still clamps to step 0, one second more idles (f58c6d03)."""
+    return (_sva_act(-900)["mode"] == "normal" and _sva_act(-300)["mode"] == "normal"
+            and _sva_act(-901)["mode"] == "idle")
+
+
+def _pin_6aec51dc():
+    """get_current_action: displace_value past a short displace_schedule is 0.0 (6aec51dc)."""
+    return _sva_short("displace_schedule", "displace_value", 0.0)
+
+
+def _pin_b2e075c0():
+    """get_current_action: p_norm exactly 0.4 is mode normal, 0.3 eco (b2e075c0)."""
+    return _sva_mode(1.5) == "normal" and _sva_mode(1.25) == "eco"
+
+
+def _pin_57f696b2():
+    """get_current_action: p_norm exactly 0.7 is mode pre_heat, 0.6 normal (57f696b2)."""
+    return _sva_mode(2.25) == "pre_heat" and _sva_mode(2.0) == "normal"
+
+
+def _pin_e96ae75a():
+    """get_current_action: p_norm exactly 0.9 is mode boost, 0.84 pre_heat (e96ae75a)."""
+    return _sva_mode(2.75) == "boost" and _sva_mode(2.6) == "pre_heat"
+
+
+def _pin_d0de1c16():
+    """get_current_action: no valve_target past a short valve_target_schedule (d0de1c16)."""
+    return _sva_short("valve_target_schedule", "valve_target")
+
+
+def _pin_f8b7db7b():
+    """get_current_action: no upper_setpoint past a short upper_setpoints (f8b7db7b)."""
+    return _sva_short("upper_setpoints", "upper_setpoint")
+
+
+def _pin_cd766b55():
+    """get_current_action: no lower_setpoint past a short lower_setpoints (cd766b55)."""
+    return _sva_short("lower_setpoints", "lower_setpoint")
+
+
+def _pin_724471c2():
+    """get_current_action: no solar_gain_kw past a short solar_gain_trajectory (724471c2)."""
+    return _sva_short("solar_gain_trajectory", "solar_gain_kw")
+
+
+def _pin_970ed4d7():
+    """get_current_action: no dhw_power past a short dhw_power_schedule (970ed4d7)."""
+    return _sva_short("dhw_power_schedule", "dhw_power")
+
+
+def _pin_1d11f244():
+    """get_current_action: DHW at exactly 0.1 kW is not dhw_heating_active, at 0.2 kW it is (1d11f244)."""
+    return (_sva_act(dhw_power_schedule=[0.1] * 4)["dhw_heating_active"] is False
+            and _sva_act(dhw_power_schedule=[0.2] * 4)["dhw_heating_active"] is True)
+
+
+def _pin_e16ae8a6():
+    """get_current_action: no dhw_temperature past a short dhw_temp_trajectory (e16ae8a6)."""
+    return _sva_short("dhw_temp_trajectory", "dhw_temperature")
+
+
+def _pin_119b25af():
+    """get_current_action: predictive_info's dhw_target_temperature rides in the action, absent without it (119b25af)."""
+    return (_sva_act(predictive_info={"dhw_target_temperature": 55.0}).get("dhw_target_temperature") == 55.0
+            and "dhw_target_temperature" not in _sva_act(predictive_info={"pre_heat_urgency": 0.5}))
+
+
+def _pin_35d104f3():
+    """get_current_action: a plan's predictive_info puts the three predictive keys in the action, an empty one none (35d104f3)."""
+    keys = ("solar_reduction_factor", "wind_anticipation_factor", "pre_heat_urgency")
+    act = _sva_act(predictive_info={"wind_anticipation_factor": 1.06, "pre_heat_urgency": 0.16})
+    return ([act.get(k) for k in keys] == [1.0, 1.06, 0.16]
+            and not any(k in _sva_act(predictive_info={}) for k in keys))
+
+
+def _pin_64629e9b():
+    """_power_fraction: a band of exactly 0.1 kW is graded across the band, a narrower one against max power (64629e9b)."""
+    return _sva_frac(0.1, 0.1, 0.2) == 0.0 and _sva_frac(1.0, 2.0, 2.0) == 0.5 and _sva_frac(1.75, 0.5, 3.0) == 0.5
+
+
+def _pin_0a673ba4():
+    """_power_fraction: a pump with no power at all grades 0.0, a fixed-speed one against its one power (0a673ba4)."""
+    return _sva_frac(0.0, 0.0, 0.0) == 0.0 and _sva_frac(1.0, 2.0, 2.0) == 0.5
+
+
+def _solver_pins_A() -> dict[str, bool]:
+    pins = {
+        "b143b01c mode normal band": _pin_b143b01c, "a581fead mode pre_heat band": _pin_a581fead,
+        "f3126cd4 one-step plan read early": _pin_f3126cd4, "f58c6d03 pre-horizon gap of one step": _pin_f58c6d03,
+        "6aec51dc displace_schedule bound": _pin_6aec51dc, "b2e075c0 eco/normal edge": _pin_b2e075c0,
+        "57f696b2 normal/pre_heat edge": _pin_57f696b2, "e96ae75a pre_heat/boost edge": _pin_e96ae75a,
+        "d0de1c16 valve_target_schedule bound": _pin_d0de1c16, "f8b7db7b upper_setpoints bound": _pin_f8b7db7b,
+        "cd766b55 lower_setpoints bound": _pin_cd766b55, "724471c2 solar_gain_trajectory bound": _pin_724471c2,
+        "970ed4d7 dhw_power_schedule bound": _pin_970ed4d7, "1d11f244 dhw_heating_active at 0.1 kW": _pin_1d11f244,
+        "e16ae8a6 dhw_temp_trajectory bound": _pin_e16ae8a6, "119b25af dhw_target_temperature copied": _pin_119b25af,
+        "35d104f3 predictive keys in the action": _pin_35d104f3, "64629e9b modulation band threshold": _pin_64629e9b,
+        "0a673ba4 zero max power": _pin_0a673ba4,
+    }
+    return {name: _solver_safe(fn) for name, fn in pins.items()}
+# <<< R11-D3-PINS-solver A
+
+
+# >>> R11-D3-PINS-solver E
+def _sve_planner(lossless=False, known=None, surplus=None, **kw):
+    """(DhwPlanner, params) for a 200 L tank; ``lossless`` drops the standing loss, so an idle tank holds its exact temperature."""
+    from dataclasses import replace
+    from heatpump_optimizer.thermal_model import dhw_store_of
+    cls = ThermalParameters
+    if lossless:
+        class cls(ThermalParameters):
+            dhw_store = property(lambda self: replace(dhw_store_of(self), ua_kw_per_c=0.0))
+    p = cls(**{"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_cooling_rate": 0.3, **kw})
+    cfg = OptimizationConfig(horizon_hours=24, time_step_minutes=60)
+    return DhwPlanner(ThermalModel(p), cfg, surplus, known), p
+
+
+def _sve_ctx(p, prices, lead=24, mrp=0.1, pmax=3.0, cap=None, outdoor=-5.0):
+    from dataclasses import replace
+    from heatpump_optimizer.dhw_planner import _DhwPlanContext
+    prices = np.asarray(prices, dtype=float)
+    store = p.dhw_store if cap is None else replace(p.dhw_store, capacity_kwh_per_c=cap)
+    return _DhwPlanContext(
+        prices=prices, import_prices=prices, outdoor_temps=np.full(prices.size, outdoor), humidity=None,
+        n_steps=prices.size, dt=1.0, store=store, p_dhw_max=pmax, min_run_power=mrp, max_lead_steps=lead)
+
+
+def _sve_greedy(prices, need, t0=45.0, max_temp=65.0, fo=None, ip=None, draws=None, lossless=False, **ctx):
+    """The cheapest-first plan for ``need`` = {step: required tank C}, ``draws`` = {step: kW}."""
+    pl, p = _sve_planner(lossless=lossless)
+    n = len(prices)
+    req, dr, mx = np.zeros(n), np.zeros(n), np.full(n, 65.0)
+    for arr, items in ((req, need), (dr, draws or {}), (mx, max_temp if isinstance(max_temp, dict) else {})):
+        for k, v in items.items():
+            arr[k] = v
+    return pl._plan_dhw_cheapest_first(_sve_ctx(p, prices, **ctx), t0, req, dr, mx, initial_plan=ip, forced_off=fo)
+
+
+def _sve_h(n, tank, since, dt=0.25):
+    return SimpleNamespace(
+        initial_state=ThermalState(dhw_temperature=tank, dhw_hours_since_legionella=since),
+        n_steps=n, dt=dt, outdoor_temps=np.zeros(n), humidity=None)
+
+
+def _sve_due(tank, since, cheap, n=96, dt=0.25, p_run=4.0, **kw):
+    """(due, hour, step) of the legionella decision; the one cheap price sits on step ``cheap``."""
+    pl, p = _sve_planner(**kw)
+    prices = np.where(np.arange(n) == cheap, 0.1, 2.0)
+    return pl._dhw_legionella_due(
+        _sve_h(n, tank, since, dt), params=p, hours_mod=np.arange(n) * dt % 24.0, draw_rates=np.zeros(n),
+        ready_temps=np.zeros(n), p_dhw_run=p_run, dhw_prices=prices)
+
+
+def _sve_ceil(step, n=96, draw=None, floor=None, p_run=4.0, **kw):
+    pl, p = _sve_planner(**kw)
+    return pl._dhw_legionella_ceilings(
+        _sve_h(n, 48.0, 20.0), params=p, draw_rates=np.zeros(n) if draw is None else draw,
+        floor_temps=np.full(n, 20.0) if floor is None else floor, p_dhw_run=p_run,
+        legionella_due=True, legionella_hour=step * 0.25, legionella_step=step)
+
+
+def _sve_minrun(plan, t0):
+    pl, _p = _sve_planner()
+    n = len(plan)
+    return pl._apply_dhw_min_run(
+        plan=np.array(plan, dtype=float), initial_temp=t0, outdoor_temps=np.full(n, -5.0), draw_rates=np.zeros(n),
+        dt=0.25, p_dhw_max=3.0, min_run_power=0.6, max_temp=np.full(n, 55.0)).tolist()
+
+
+def _sve_windows(pattern):
+    p = ThermalParameters(dhw_enabled=True, dhw_schedule_enabled=True, dhw_windows=[], dhw_hourly_draw_pattern=pattern)
+    return DhwPlanner(ThermalModel(p), None)._effective_dhw_windows()
+
+
+def _sve_repair(t0, need, draws, prices, mrp=0.6):
+    """The floor repair of an empty 4 h plan under a flat 65 C ceiling (the store's own rating is 60 C)."""
+    pl, p = _sve_planner(dhw_cooling_rate=3.0)
+    req, dr = np.zeros(4), np.zeros(4)
+    for arr, items in ((req, need), (dr, draws)):
+        for k, v in items.items():
+            arr[k] = v
+    return pl._repair_dhw_floor(
+        _sve_ctx(p, prices, mrp=mrp, outdoor=5.0), plan=np.zeros(4), initial_temp=t0, draw_rates=dr,
+        requirement=req, max_temp=np.full(4, 65.0))
+
+
+_SVE_EARLY = [0.1] + [5.0] * 11  # the cheapest hour is 10 h before the need at step 10
+
+
+def _pin_f1549576():
+    """_dhw_legionella_ceilings: a ramp the pump cannot carry past a heavy draw writes no run-up, raises one ceiling (f1549576)."""
+    draw = np.zeros(96)
+    draw[36:41] = 20.0
+    cut, carried = _sve_ceil(40, draw=draw), _sve_ceil(40)
+    return (not cut.runup_temps.any() and int((cut.max_temp >= 60.0).sum()) == 1
+            and 20.0 < carried.runup_temps[39] <= 60.0)
+
+
+def _pin_35d61c87():
+    """_dhw_legionella_due: the elastic cycle is not booked on a prior-estimated cheap step, only on a published one (35d61c87)."""
+    kw = dict(n=24, dt=1.0, p_run=3.0, known=np.arange(24) < 12, dhw_legionella_enabled=True,
+              dhw_elastic_legionella_enabled=True, dhw_legionella_price_ceiling=1.0)
+    return _sve_due(55.0, 130.0, 20, **kw) == (False, None, None) and _sve_due(55.0, 130.0, 5, **kw) == (True, 5.0, 5)
+
+
+def _pin_7da9151a():
+    """_plan_dhw_cheapest_first: an Off pin over the whole lead window is bought ahead of it, not left unbought (7da9151a)."""
+    fo = np.zeros(12, dtype=bool)
+    fo[8:11] = True
+    plan = _sve_greedy(_SVE_EARLY, {10: 55.0}, lead=2, fo=fo)
+    return plan[:8].sum() > 1.0 and not plan[8:].any()
+
+
+def _pin_84eb14f4():
+    """_plan_dhw_cheapest_first: a far cheaper hour outside the lead window is not charged; inside a wide one it is (84eb14f4)."""
+    held, wide = _sve_greedy(_SVE_EARLY, {10: 55.0}, lead=2), _sve_greedy(_SVE_EARLY, {10: 55.0}, lead=24)
+    return held[8:].any() and not held[:8].any() and wide[0] > 0.0
+
+
+def _pin_936bcb2d():
+    """_repair_dhw_floor: a breach above the store's rating is skipped and the later closable one is still bought (936bcb2d)."""
+    late = _sve_repair(60.0, {1: 62.0, 3: 50.0}, {2: 4.0}, [1.0, 1.0, 1.0, 0.1])
+    alone = _sve_repair(60.0, {3: 50.0}, {2: 4.0}, [1.0, 1.0, 1.0, 0.1])
+    return late[3] > 0.5 and alone[3] > 0.5
+
+
+def _pin_91617fb4():
+    """_repair_dhw_floor: a step held exactly 0.1 K under its ceiling counts as full, so the top-up lands behind it (91617fb4)."""
+    tie = _sve_repair(64.9, {3: 58.0}, {2: 4.0}, [0.1, 1.0, 1.0, 1.0], mrp=0.1)
+    return bool(tie[1:].any())
+
+
+def _pin_df4de55e():
+    """_apply_dhw_min_run: a slot at exactly 1e-6 kW is not a weak slot; a 0.3 kW one is raised to the minimum run (df4de55e)."""
+    return _sve_minrun([0, 0, 1e-6, 0], 35.0)[2] == 1e-6 and _sve_minrun([0, 0, 0.3, 0], 35.0)[2] == 0.6
+
+
+def _pin_3685cdbd():
+    """_apply_dhw_min_run: the jointly-raised plan is held to [0, p_dhw_max] (3685cdbd)."""
+    return (_sve_minrun([5.0, 0.1, 0, 0], 30.0) == [3.0, 0.6, 0.0, 0.0]
+            and _sve_minrun([-1.0, 0.1, 0, 0], 30.0) == [0.0, 0.6, 0.0, 0.0])
+
+
+def _pin_1c0e818b():
+    """_apply_dhw_min_run: the per-slot repair (a weak slot zeroed on a full tank) is held to [0, p_dhw_max] (1c0e818b)."""
+    return _sve_minrun([0.0, 3.0, 3.0, -1.0, 0.1, 5.0, 0.3, -1.0], 49.0) == [0.0, 3.0, 3.0, 0.0, 0.0, 3.0, 0.6, 0.0]
+
+
+def _pin_0b51e1d1():
+    """_apply_dhw_pins: pins shorter than the plan overlay their own steps and leave the rest (0b51e1d1)."""
+    return DhwPlanner._apply_dhw_pins(np.array([0.0, 0.0, 2.0, 2.0]), np.array([1.0, 0.0]), 0.6).tolist() == [0.6, 0.0, 2.0, 2.0]
+
+
+def _pin_0e3fc2bc():
+    """_apply_dhw_pins: a pin of exactly 0.5 forces the step on; 0.25 forces it off (0e3fc2bc)."""
+    pins = DhwPlanner._apply_dhw_pins(np.array([0.0, 2.0]), np.array([0.5, 0.25]), 0.6)
+    return pins.tolist() == [0.6, 0.0]
+
+
+def _pin_a1ebeff0():
+    """_dhw_legionella_ceilings: a need exactly on the boost top keeps the run-up walking (a1ebeff0)."""
+    tie = _sve_ceil(3, n=6, p_run=0.0, lossless=True)  # no loss, no charge, no draw: the need stays 60 C
+    return tie.runup_temps.tolist() == [60.0, 60.0, 60.0, 0.0, 0.0, 0.0]
+
+
+def _pin_7cd9b966():
+    """_dhw_legionella_ceilings: a need exactly on the availability floor stops the run-up walk there (7cd9b966)."""
+    ref = _sve_ceil(40).runup_temps
+    floor = np.full(96, 20.0)
+    floor[38] = ref[38]
+    return np.flatnonzero(ref).size > 2 and np.flatnonzero(_sve_ceil(40, floor=floor).runup_temps).tolist() == [38, 39]
+
+
+def _pin_31c18811():
+    """_dhw_legionella_due: a tank exactly on the reach threshold is reachable at step 0; one a kelvin under is not (31c18811)."""
+    kw = dict(p_run=0.0, lossless=True)  # an idle lossless tank: the ramp is the start temperature
+    return _sve_due(60.0 - 1e-6, 150.0, 5, **kw)[2] == 5 and _sve_due(59.0, 150.0, 5, **kw)[2] == 0
+
+
+def _pin_7640e80a():
+    """_dhw_legionella_due: a deadline exactly at the horizon's end is not inside it; one step earlier is (7640e80a)."""
+    return _sve_due(48.0, 144.0, 90) == (False, None, None) and _sve_due(48.0, 144.25, 90)[0] is True
+
+
+def _pin_8fc6a207():
+    """_dhw_planning_prices: a largest PV surplus of exactly 1e-6 kW discounts nothing; 1 kW does (8fc6a207)."""
+    prices = np.array([2.0, 1.0, 1.5, 0.5])
+    tie = _sve_planner(surplus=np.array([1e-6, 0.0, 0.0, 0.0]))[0]._dhw_planning_prices(prices, 3.0)
+    sun = _sve_planner(surplus=np.array([1.0, 0.0, 0.0, 0.0]))[0]._dhw_planning_prices(prices, 3.0)
+    return tie.tolist() == prices.tolist() and sun[0] < 1.9
+
+
+def _pin_72882f2a():
+    """_dhw_planning_prices: space demand above the PV surplus leaves the import price, never a dearer one (72882f2a)."""
+    pl = _sve_planner(surplus=np.array([1.0, 0.0, 0.0, 0.0]))[0]
+    prices = np.array([2.0, 2.5, 3.0, 3.5])
+    over = pl._dhw_planning_prices(prices, 3.0, np.array([3.0, 0.0, 0.0, 0.0]))
+    under = pl._dhw_planning_prices(prices, 3.0, np.array([0.5, 0.0, 0.0, 0.0]))
+    return over.tolist() == prices.tolist() and under[0] < 1.95
+
+
+def _pin_a21e5757():
+    """_dhw_raise_fits: a trajectory exactly on its limit + 1e-9 fits; a kelvin over does not (a21e5757)."""
+    pl, _p = _sve_planner(lossless=True)
+
+    def fits(ceiling):
+        return pl._dhw_raise_fits(  # an idle lossless tank holds 50 + 1e-9 C exactly
+            np.full(5, 50.0 + 1e-9), np.zeros(5), np.full(5, ceiling), 0, np.zeros(4), np.zeros(4), np.zeros(4), 1.0, None)
+    return fits(50.0) is True and fits(49.0) is False
+
+
+def _pin_41000bf5():
+    """_effective_dhw_windows: shoulder hours between 1.0 and the 60th percentile stay out of the learned window (41000bf5)."""
+    return _sve_windows([0.518] * 11 + [1.1] * 3 + [1.5] * 10) == ([(14.0, 24.0)], True)
+
+
+def _pin_88d911d7():
+    """_effective_dhw_windows: a plateau exactly on the threshold is busy (88d911d7)."""
+    return _sve_windows([0.5] * 8 + [1.25] * 16) == ([(8.0, 24.0)], True)
+
+
+def _pin_3ec31b99():
+    """_effective_dhw_windows: a pattern with every hour under 1 falls back to the full day, learned (3ec31b99)."""
+    return _sve_windows([0.5] * 24) == ([(0.0, 24.0)], True)
+
+
+def _pin_50ae2543():
+    """_plan_dhw_cheapest_first: a top-up of exactly 1e-6 kWh is skipped; 2e-6 kWh is bought (50ae2543)."""
+    def step0(room):  # lossless 50 C tank; step 1's ceiling leaves ``room`` K, times 1e-6 * 2**20 kWh/K
+        return _sve_greedy(
+            [1.0] * 4, {2: 49.0}, t0=50.0, max_temp={1: 51.0 + room}, draws={2: 1.0}, lossless=True,
+            fo=np.array([False, True, True, True]), cap=1e-6 * 2.0 ** 20)[0]
+    return step0(2.0 ** -20) == 0.0 and step0(2.0 ** -19) > 0.0
+
+
+def _pin_61862d35():
+    """_plan_dhw_cheapest_first: a minimum run above p_dhw_max is returned at p_dhw_max (61862d35)."""
+    return _sve_greedy(_SVE_EARLY, {10: 55.0}, mrp=3.5).max() == 3.0
+
+
+def _pin_5b123e9e():
+    """usable: a step planned at exactly p_dhw_max - 1e-6 is full; one at p_dhw_max - 2e-6 is topped up (5b123e9e)."""
+    def step7(kw):
+        ip = np.zeros(12)
+        ip[7] = kw
+        return _sve_greedy([3.0] * 7 + [0.1] + [3.0] * 4, {10: 60.0}, max_temp=70.0, ip=ip)[7]
+    return step7(3.0 - 1e-6) == 3.0 - 1e-6 and step7(3.0 - 2e-6) > 3.0 - 1.5e-6
+
+
+def _pin_4f1f9411():
+    """usable: a tank exactly 0.1 K under a step's ceiling is not charged there; 0.9 K lower it is (4f1f9411)."""
+    def plan(t0):  # lossless tank; step 1 is the cheap one and its ceiling is 55 C; a draw opens the need at step 3
+        return _sve_greedy([3.0, 0.1, 3.0, 3.0], {3: 50.0}, t0=t0, max_temp={1: 56.0}, draws={3: 2.0}, lossless=True)
+    tie = plan(54.9)
+    return tie[1] == 0.0 and tie[3] > 0.0 and plan(54.0)[1] > 0.0
+
+
+def _solver_pins_E() -> dict[str, bool]:
+    pins = {
+        "f1549576 legionella run-up cut when the ramp cannot be carried": _pin_f1549576,
+        "35d61c87 elastic cycle waits for a published price": _pin_35d61c87,
+        "7da9151a off-pinned lead window bought ahead": _pin_7da9151a,
+        "936bcb2d unreachable breach skipped, later one repaired": _pin_936bcb2d,
+        "df4de55e 1e-6 kW slot is not weak": _pin_df4de55e,
+        "3685cdbd joint min-run clipped": _pin_3685cdbd,
+        "1c0e818b per-slot min-run clipped": _pin_1c0e818b,
+        "0b51e1d1 short pins overlay": _pin_0b51e1d1,
+        "0e3fc2bc pin 0.5 forces on": _pin_0e3fc2bc,
+        "a1ebeff0 need on the boost top walks on": _pin_a1ebeff0,
+        "7cd9b966 need on the floor stops the walk": _pin_7cd9b966,
+        "31c18811 reach threshold inclusive": _pin_31c18811,
+        "7640e80a deadline at horizon end is outside": _pin_7640e80a,
+        "8fc6a207 1e-6 kW surplus discounts nothing": _pin_8fc6a207,
+        "72882f2a surplus net of space demand floors at zero": _pin_72882f2a,
+        "a21e5757 raise fits on limit + 1e-9": _pin_a21e5757,
+        "41000bf5 learned window uses the 60th percentile": _pin_41000bf5,
+        "88d911d7 threshold plateau is busy": _pin_88d911d7,
+        "3ec31b99 no busy hour falls back to the full day": _pin_3ec31b99,
+        "84eb14f4 lead window holds the charge": _pin_84eb14f4,
+        "50ae2543 1e-6 kWh top-up skipped": _pin_50ae2543,
+        "61862d35 cheapest-first clipped to p_dhw_max": _pin_61862d35,
+        "5b123e9e step at p_dhw_max - 1e-6 is full": _pin_5b123e9e,
+        "4f1f9411 step 0.1 K under its ceiling is not usable": _pin_4f1f9411,
+        "91617fb4 step 0.1 K under its ceiling is pinned": _pin_91617fb4,
+    }
+    return {name: _solver_safe(fn) for name, fn in pins.items()}
+# <<< R11-D3-PINS-solver E
+
+
 def main() -> int:
     R = Results("Guard pins (#805 non-coordinator)")
     R.check(
@@ -1794,6 +2812,16 @@ def main() -> int:
         R.check(name, ok)
     for name, ok in _money_pins().items():
         R.check(f"R11-D3-PINS-money {name}", ok)
+    for name, ok in _solver_pins_D().items():
+        R.check(f"R11-D3-PINS-solver {name}", ok)
+    for name, ok in _solver_pins_B().items():
+        R.check(f"R11-D3-PINS-solver {name}", ok)
+    for name, ok in _solver_pins_C().items():
+        R.check(f"R11-D3-PINS-solver {name}", ok)
+    for name, ok in _solver_pins_A().items():
+        R.check(f"R11-D3-PINS-solver {name}", ok)
+    for name, ok in _solver_pins_E().items():
+        R.check(f"R11-D3-PINS-solver {name}", ok)
     return R.close("GUARD PIN CHECKS")
 
 
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.04dca0d7.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.04dca0d7.json
new file mode 100644
index 0000000000..781e03a1ad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.04dca0d7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run CLAMP_DROP 04dca0d7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            jointly_raised: np.ndarray = np.clip(joint, 0.0, p_dhw_max)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`jointly_raised: np.ndarray = (joint)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.f846d9a6.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.f846d9a6.json
new file mode 100644
index 0000000000..847c568723
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_min_run.CLAMP_DROP.f846d9a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run CLAMP_DROP f846d9a6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        repaired: np.ndarray = np.clip(plan, 0.0, p_dhw_max)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`repaired: np.ndarray = (plan)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CLAMP_DROP.367cf0ae.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CLAMP_DROP.367cf0ae.json
new file mode 100644
index 0000000000..1a232ff259
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CLAMP_DROP.367cf0ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_pins CLAMP_DROP 367cf0ae",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        for i in range(min(len(out), len(dhw_pins))):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`for i in range((len(out))):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CMP_BOUND.cccc7c43.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CMP_BOUND.cccc7c43.json
new file mode 100644
index 0000000000..c73cfc49ba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._apply_dhw_pins.CMP_BOUND.cccc7c43.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_pins CMP_BOUND cccc7c43",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if pin >= 0.5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if pin > 0.5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.8fce8521.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.8fce8521.json
new file mode 100644
index 0000000000..fa9fed505e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.8fce8521.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CMP_BOUND 8fce8521",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if need <= floor_temps[m]:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if need < floor_temps[m]:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.fe16bdce.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.fe16bdce.json
new file mode 100644
index 0000000000..9f107be629
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.CMP_BOUND.fe16bdce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CMP_BOUND fe16bdce",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if need > boost_top:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if need >= boost_top:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.fe16bdce.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.fe16bdce.json
new file mode 100644
index 0000000000..85d55289bf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.fe16bdce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings GUARD_OFF fe16bdce",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if need > boost_top:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.9496f4ac.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.9496f4ac.json
new file mode 100644
index 0000000000..e704806a7e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.9496f4ac.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CMP_BOUND 9496f4ac",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if deadline_step < n_steps:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if deadline_step <= n_steps:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.a50b59e0.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.a50b59e0.json
new file mode 100644
index 0000000000..0dbc17e2cb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.CMP_BOUND.a50b59e0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CMP_BOUND a50b59e0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            hot = np.where(ramp[1:] >= params.dhw_legionella_temp - 1e-6)[0]",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`hot = np.where(ramp[1:] > params.dhw_legionella_temp - 1e-6)[0]`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.GUARD_OFF.f408412b.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.GUARD_OFF.f408412b.json
new file mode 100644
index 0000000000..7c3a061968
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_legionella_due.GUARD_OFF.f408412b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due GUARD_OFF f408412b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if known is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CLAMP_DROP.1c3ac54a.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CLAMP_DROP.1c3ac54a.json
new file mode 100644
index 0000000000..73fe8f5b68
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CLAMP_DROP.1c3ac54a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_planning_prices CLAMP_DROP 1c3ac54a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            surplus = np.clip(surplus - space_demand[: len(prices)], 0.0, None)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`surplus = (surplus - space_demand[: len(prices)])`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CMP_BOUND.6e5e1a9f.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CMP_BOUND.6e5e1a9f.json
new file mode 100644
index 0000000000..22a23bb990
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_planning_prices.CMP_BOUND.6e5e1a9f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_planning_prices CMP_BOUND 6e5e1a9f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if surplus is None or not np.any(surplus[: len(prices)] > 1e-6):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if surplus is None or not np.any(surplus[: len(prices)] >= 1e-6):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_raise_fits.CMP_BOUND.655157d4.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_raise_fits.CMP_BOUND.655157d4.json
new file mode 100644
index 0000000000..f24cc0cc6d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_raise_fits.CMP_BOUND.655157d4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_raise_fits CMP_BOUND 655157d4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if not bool(np.all(candidate[pos + 1: end + 1] <= limit + 1e-9)):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not bool(np.all(candidate[pos + 1: end + 1] < limit + 1e-9)):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CLAMP_DROP.20b0b7a8.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CLAMP_DROP.20b0b7a8.json
new file mode 100644
index 0000000000..5c45fe8570
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CLAMP_DROP.20b0b7a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._effective_dhw_windows CLAMP_DROP 20b0b7a8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        threshold = max(1.0, float(np.percentile(pattern, 60)))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`threshold = (1.0)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CMP_BOUND.d8dd626d.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CMP_BOUND.d8dd626d.json
new file mode 100644
index 0000000000..eb39c4ab58
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.CMP_BOUND.d8dd626d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._effective_dhw_windows CMP_BOUND d8dd626d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        busy_hours = [h for h in range(24) if pattern[h] >= threshold]",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`busy_hours = [h for h in range(24) if pattern[h] > threshold]`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.GUARD_OFF.c70bc11d.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.GUARD_OFF.c70bc11d.json
new file mode 100644
index 0000000000..5172a483f6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._effective_dhw_windows.GUARD_OFF.c70bc11d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._effective_dhw_windows GUARD_OFF c70bc11d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not busy_hours:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.e0d7cd6a.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.e0d7cd6a.json
new file mode 100644
index 0000000000..23a9243c3e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.e0d7cd6a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first CLAMP_DROP e0d7cd6a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return np.clip(plan, 0.0, p_dhw_max)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`return (plan)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.f29a02b3.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.f29a02b3.json
new file mode 100644
index 0000000000..4ae57ff278
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CLAMP_DROP.f29a02b3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first CLAMP_DROP f29a02b3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                j for j in range(max(0, k - max_lead_steps), k + 1) if usable(j)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`j for j in range((0), k + 1) if usable(j)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CMP_BOUND.e98f78ec.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CMP_BOUND.e98f78ec.json
new file mode 100644
index 0000000000..37c28f7268
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.CMP_BOUND.e98f78ec.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first CMP_BOUND e98f78ec",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if take <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if take < 1e-6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.GUARD_OFF.4d962260.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.GUARD_OFF.4d962260.json
new file mode 100644
index 0000000000..28a90c44db
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.GUARD_OFF.4d962260.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first GUARD_OFF 4d962260",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if not candidates:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.5ec2f40f.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.5ec2f40f.json
new file mode 100644
index 0000000000..90d5f1735c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.5ec2f40f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first.usable CMP_BOUND 5ec2f40f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    and temps[j + 1] < ceiling[j] - 0.1",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`and temps[j + 1] <= ceiling[j] - 0.1`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.cc3b33a8.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.cc3b33a8.json
new file mode 100644
index 0000000000..5ba13f3f29
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_cheapest_first.usable.CMP_BOUND.cc3b33a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first.usable CMP_BOUND cc3b33a8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    plan[j] < p_dhw_max - 1e-6",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`plan[j] <= p_dhw_max - 1e-6`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.CMP_BOUND.c97627da.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.CMP_BOUND.c97627da.json
new file mode 100644
index 0000000000..b2cea85e73
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.CMP_BOUND.c97627da.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CMP_BOUND c97627da",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            pinned = np.where(temps[: b + 1] >= ceiling[: b + 1] - 0.1)[0]",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`pinned = np.where(temps[: b + 1] > ceiling[: b + 1] - 0.1)[0]`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.GUARD_OFF.0cdf6545.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.GUARD_OFF.0cdf6545.json
new file mode 100644
index 0000000000..6be3b5034c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._repair_dhw_floor.GUARD_OFF.0cdf6545.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor GUARD_OFF 0cdf6545",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if np.array_equal(plan, before):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.16060c16.json b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.16060c16.json
new file mode 100644
index 0000000000..622ec8562c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.16060c16.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:<module> CONST 16060c16",
+  "killed_by": "tests/guard_pins.py",
+  "old": "_SAFETY_REPAIR_ROUNDS = 3",
+  "reason": "Recorded by `mutation_table.py --anchor`: CONST (`_SAFETY_REPAIR_ROUNDS = 6`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.18a90105.json b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.18a90105.json
new file mode 100644
index 0000000000..f23c3f60c9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.18a90105.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:<module> CONST 18a90105",
+  "killed_by": "tests/guard_pins.py",
+  "old": "PRICE_MEAN_GUESS_EPS = 1e-3",
+  "reason": "Recorded by `mutation_table.py --anchor`: CONST (`PRICE_MEAN_GUESS_EPS = 0.002e-3`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.2207fee4.json b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.2207fee4.json
new file mode 100644
index 0000000000..594e84c194
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.2207fee4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:<module> CONST 2207fee4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "_MIN_MODULATION_BAND_KW = 0.1",
+  "reason": "Recorded by `mutation_table.py --anchor`: CONST (`_MIN_MODULATION_BAND_KW = 0.2`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.2c70991a.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.2c70991a.json
new file mode 100644
index 0000000000..02fa40753c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.2c70991a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._anticipatory_weights CMP_BOUND 2c70991a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if future_loss > 1.1:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if future_loss >= 1.1:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.5cc529ac.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.5cc529ac.json
new file mode 100644
index 0000000000..9e9c6eadca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.5cc529ac.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._anticipatory_weights CMP_BOUND 5cc529ac",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if future_solar > 0.5:  # > 0.5 kW solar gain is significant",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if future_solar >= 0.5:  # > 0.5 kW solar gain is significant`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CLAMP_DROP.511f384f.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CLAMP_DROP.511f384f.json
new file mode 100644
index 0000000000..24730d6836
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CLAMP_DROP.511f384f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CLAMP_DROP 511f384f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        lo = max(20.0, float(p.cop_flow_reference_temp))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`lo = (20.0)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.c05d6fd2.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.c05d6fd2.json
new file mode 100644
index 0000000000..308d3e5ffd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.c05d6fd2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CMP_BOUND c05d6fd2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if net(mid) > 0.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if net(mid) >= 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.ed6b71df.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.ed6b71df.json
new file mode 100644
index 0000000000..8f1f773f43
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.ed6b71df.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CMP_BOUND ed6b71df",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if net(hi) > 0.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if net(hi) >= 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json
new file mode 100644
index 0000000000..6d7a3c4c00
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._co_optimize CMP_BOUND 50b6e4ab",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if score < best_score - 1e-9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if score <= best_score - 1e-9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.674746fd.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.674746fd.json
new file mode 100644
index 0000000000..b0bafe9a7a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.674746fd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._co_optimize CMP_BOUND 674746fd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            pinned = (dhw_power > 1e-6) & (space_power >= headroom - 1e-3)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`pinned = (dhw_power >= 1e-6) & (space_power >= headroom - 1e-3)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.1cd73243.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.1cd73243.json
new file mode 100644
index 0000000000..1a8a22c3b6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.1cd73243.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._derive_hold_schedule GUARD_OFF 1cd73243",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not bool(hold.any()):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.d4fe0ab5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.d4fe0ab5.json
new file mode 100644
index 0000000000..92d1526025
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.d4fe0ab5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._derive_hold_schedule GUARD_OFF d4fe0ab5",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if p85 <= p25 * 1.05:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._energy_cost_fn.CMP_BOUND.6e5e1a9f.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._energy_cost_fn.CMP_BOUND.6e5e1a9f.json
new file mode 100644
index 0000000000..4d3eb2d2b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._energy_cost_fn.CMP_BOUND.6e5e1a9f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._energy_cost_fn CMP_BOUND 6e5e1a9f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if surplus is None or not np.any(surplus[: len(prices)] > 1e-6):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if surplus is None or not np.any(surplus[: len(prices)] >= 1e-6):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._normalise_pins.CLAMP_DROP.c634563f.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._normalise_pins.CLAMP_DROP.c634563f.json
new file mode 100644
index 0000000000..702f052e74
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._normalise_pins.CLAMP_DROP.c634563f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._normalise_pins CLAMP_DROP c634563f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        take = min(n_steps, src.size)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`take = (n_steps)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pin_on_power.CLAMP_DROP.9265c988.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pin_on_power.CLAMP_DROP.9265c988.json
new file mode 100644
index 0000000000..b10601fe66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pin_on_power.CLAMP_DROP.9265c988.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._pin_on_power CLAMP_DROP 9265c988",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        floor = max(float(self.model.params.min_electrical_power), 0.1)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`floor = (float(self.model.params.min_electrical_power))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CLAMP_DROP.b85d473a.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CLAMP_DROP.b85d473a.json
new file mode 100644
index 0000000000..37d6ed7c5f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CLAMP_DROP.b85d473a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CLAMP_DROP b85d473a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        alpha = float(np.clip(self.config.dt_hours / tau, 0.0, 1.0))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`alpha = float((self.config.dt_hours / tau))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json
new file mode 100644
index 0000000000..5f0e4af353
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 557edcd3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                        np.max(np.clip(req[:steps] - planned[:steps], 0.0, None))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`np.max((req[:steps] - planned[:steps]))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.BOOLOP.9384ba6e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.BOOLOP.9384ba6e.json
new file mode 100644
index 0000000000..874fb3cb29
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.BOOLOP.9384ba6e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps BOOLOP 9384ba6e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                pinned_off = not _pin_is_free(pin) and pin < 0.5",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`pinned_off = not _pin_is_free(pin) or pin < 0.5`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.2f71906b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.2f71906b.json
new file mode 100644
index 0000000000..bef5752ec6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.2f71906b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 2f71906b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if temp >= float(req[i]) - 0.5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if temp > float(req[i]) - 0.5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.41f5c052.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.41f5c052.json
new file mode 100644
index 0000000000..318bf59c43
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.41f5c052.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 41f5c052",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    breach = temp <= floor + 0.15",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`breach = temp < floor + 0.15`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.87ffe47e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.87ffe47e.json
new file mode 100644
index 0000000000..899758982e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.87ffe47e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 87ffe47e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    breach = temp < floor - 0.25",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`breach = temp <= floor - 0.25`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.GUARD_OFF.e1c03d20.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.GUARD_OFF.e1c03d20.json
new file mode 100644
index 0000000000..b4847c03fa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.GUARD_OFF.e1c03d20.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps GUARD_OFF e1c03d20",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if pinned_off:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.BOOLOP.796b2800.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.BOOLOP.796b2800.json
new file mode 100644
index 0000000000..adaa3e2796
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.BOOLOP.796b2800.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps._preceding_off BOOLOP 796b2800",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if not _pin_is_free(pin) and pin < 0.5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if not _pin_is_free(pin) or pin < 0.5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.f6038118.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.f6038118.json
new file mode 100644
index 0000000000..1cc428e3f3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.f6038118.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps._preceding_off CMP_BOUND f6038118",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            while j >= 0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`while j > 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.CLAMP_DROP.2094fe44.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.CLAMP_DROP.2094fe44.json
new file mode 100644
index 0000000000..047e8bd7c1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.CLAMP_DROP.2094fe44.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._settlement_caps CLAMP_DROP 2094fe44",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    float(p.buffer_max_temp), max(ceiling, float(initial))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`float(p.buffer_max_temp), (ceiling)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.GUARD_OFF.9c547538.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.GUARD_OFF.9c547538.json
new file mode 100644
index 0000000000..2c37715048
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.GUARD_OFF.9c547538.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._settlement_caps GUARD_OFF 9c547538",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if initial is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.BOOLOP.99240c85.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.BOOLOP.99240c85.json
new file mode 100644
index 0000000000..2763f46231
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.BOOLOP.99240c85.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._stash_price_horizon BOOLOP 99240c85",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if price_sigma is not None and self.config.price_risk_lambda > 0.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if price_sigma is not None or self.config.price_risk_lambda > 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.164830ff.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.164830ff.json
new file mode 100644
index 0000000000..50f7fe0b7b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.164830ff.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._stash_price_horizon CMP_BOUND 164830ff",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if np.any(risk > 0.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if np.any(risk >= 0.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.c413675c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.c413675c.json
new file mode 100644
index 0000000000..22a14fddf0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.c413675c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._tighten_buffer_caps CMP_BOUND c413675c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if new_cap < float(power_caps[i]) - 1e-9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if new_cap <= float(power_caps[i]) - 1e-9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.cb7e8100.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.cb7e8100.json
new file mode 100644
index 0000000000..aace9a6788
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.cb7e8100.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._tighten_buffer_caps CMP_BOUND cb7e8100",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        for i in np.nonzero(refused > 1e-9)[0]:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`for i in np.nonzero(refused >= 1e-9)[0]:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.d629fd84.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.d629fd84.json
new file mode 100644
index 0000000000..b034063ca1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.CMP_BOUND.d629fd84.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._tighten_buffer_caps CMP_BOUND d629fd84",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                int(np.count_nonzero(refused > 1e-9)),",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`int(np.count_nonzero(refused >= 1e-9)),`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.4ae5aa94.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.4ae5aa94.json
new file mode 100644
index 0000000000..6cd5ac367b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.4ae5aa94.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND 4ae5aa94",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            step_s = starts[1] - starts[0] if len(starts) > 1 else 900.0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`step_s = starts[1] - starts[0] if len(starts) >= 1 else 900.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.83c9652a.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.83c9652a.json
new file mode 100644
index 0000000000..26e300ad88
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.83c9652a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND 83c9652a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.dhw_power_schedule and i < len(result.dhw_power_schedule):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.dhw_power_schedule and i <= len(result.dhw_power_schedule):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8458ecd6.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8458ecd6.json
new file mode 100644
index 0000000000..98bd2d4aed
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8458ecd6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND 8458ecd6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.lower_setpoints and i < len(result.lower_setpoints):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.lower_setpoints and i <= len(result.lower_setpoints):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8f65ad5c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8f65ad5c.json
new file mode 100644
index 0000000000..4764b81dbf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.8f65ad5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND 8f65ad5c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.upper_setpoints and i < len(result.upper_setpoints):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.upper_setpoints and i <= len(result.upper_setpoints):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.a03c614c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.a03c614c.json
new file mode 100644
index 0000000000..54db029c6b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.a03c614c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND a03c614c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if result.displace_schedule and i < len(result.displace_schedule)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.displace_schedule and i <= len(result.displace_schedule)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.b8bcfb6f.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.b8bcfb6f.json
new file mode 100644
index 0000000000..c7d632bc4e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.b8bcfb6f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND b8bcfb6f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif p_norm < 0.4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`elif p_norm <= 0.4:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.bc6f9600.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.bc6f9600.json
new file mode 100644
index 0000000000..1898861a6f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.bc6f9600.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND bc6f9600",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            action[\"dhw_heating_active\"] = dhw_power > 0.1",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`action[\"dhw_heating_active\"] = dhw_power >= 0.1`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.c9af7d41.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.c9af7d41.json
new file mode 100644
index 0000000000..e1e1d2b239
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.c9af7d41.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND c9af7d41",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif p_norm < 0.9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`elif p_norm <= 0.9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.cd97bc87.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.cd97bc87.json
new file mode 100644
index 0000000000..ddd0f6f93a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.cd97bc87.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND cd97bc87",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.valve_target_schedule and i < len(result.valve_target_schedule):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.valve_target_schedule and i <= len(result.valve_target_schedule):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ec1be445.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ec1be445.json
new file mode 100644
index 0000000000..5c1c6b0532
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ec1be445.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND ec1be445",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if starts[0] - now_s > step_s:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if starts[0] - now_s >= step_s:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ee25a6ee.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ee25a6ee.json
new file mode 100644
index 0000000000..62ba57cb14
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.ee25a6ee.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND ee25a6ee",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.solar_gain_trajectory and i < len(result.solar_gain_trajectory):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.solar_gain_trajectory and i <= len(result.solar_gain_trajectory):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f18d7d5c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f18d7d5c.json
new file mode 100644
index 0000000000..02f847ffcf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f18d7d5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND f18d7d5c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.dhw_temp_trajectory and i < len(result.dhw_temp_trajectory):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if result.dhw_temp_trajectory and i <= len(result.dhw_temp_trajectory):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f6fcebcb.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f6fcebcb.json
new file mode 100644
index 0000000000..4ff134370e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.f6fcebcb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND f6fcebcb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif p_norm < 0.7:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`elif p_norm <= 0.7:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json
new file mode 100644
index 0000000000..8737248f1e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 119f45d8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.predictive_info.get(\"dhw_target_temperature\") is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.6a806a7b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.6a806a7b.json
new file mode 100644
index 0000000000..eecef91360
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.6a806a7b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 6a806a7b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.predictive_info:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.c9af7d41.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.c9af7d41.json
new file mode 100644
index 0000000000..727f145150
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.c9af7d41.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF c9af7d41",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif p_norm < 0.9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`elif False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.f6fcebcb.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.f6fcebcb.json
new file mode 100644
index 0000000000..4c817c8f54
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.f6fcebcb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF f6fcebcb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif p_norm < 0.7:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`elif False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.1350ebfe.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.1350ebfe.json
new file mode 100644
index 0000000000..d1bf44e280
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.1350ebfe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig._comfort_pair GUARD_OFF 1350ebfe",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if self.holiday_day_end_hour is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.22a69ea5.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.22a69ea5.json
new file mode 100644
index 0000000000..c16c7dfeae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.22a69ea5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig._comfort_pair GUARD_OFF 22a69ea5",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if self.day_end_hour_weekend is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.5bcbbf50.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.5bcbbf50.json
new file mode 100644
index 0000000000..2040d8d60d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.5bcbbf50.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig._comfort_pair GUARD_OFF 5bcbbf50",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if self.day_start_hour_weekend is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.68bf32a9.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.68bf32a9.json
new file mode 100644
index 0000000000..b862b1a8aa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.GUARD_OFF.68bf32a9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig._comfort_pair GUARD_OFF 68bf32a9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if self.holiday_comfort_night is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.RETURN_DEL.10a0eb35.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.RETURN_DEL.10a0eb35.json
new file mode 100644
index 0000000000..2639ed3f8f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig._comfort_pair.RETURN_DEL.10a0eb35.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig._comfort_pair RETURN_DEL 10a0eb35",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return day, night, start, end",
+  "reason": "Recorded by `mutation_table.py --anchor`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CLAMP_DROP.aea7690f.json b/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CLAMP_DROP.aea7690f.json
new file mode 100644
index 0000000000..22092eedff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CLAMP_DROP.aea7690f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_apply_pins_to_bounds CLAMP_DROP aea7690f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            out[i] = (min(min_on_power, high), high)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`out[i] = ((min_on_power), high)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_better_objective.GUARD_OFF.26cd5e23.json b/tests/mutation_ledger/killed_by/optimizer.py/_better_objective.GUARD_OFF.26cd5e23.json
new file mode 100644
index 0000000000..c39fdc2875
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_better_objective.GUARD_OFF.26cd5e23.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_better_objective GUARD_OFF 26cd5e23",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if np.isfinite(ro) and (not np.isfinite(lo) or ro < lo - 1e-9):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.36e1fff9.json b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.36e1fff9.json
new file mode 100644
index 0000000000..31984dbebd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.36e1fff9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CMP_BOUND 36e1fff9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    forward = (upper_dist >= lower_dist) & ~fitting",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`forward = (upper_dist > lower_dist) & ~fitting`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.4b490ea1.json b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.4b490ea1.json
new file mode 100644
index 0000000000..d0a62db1cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.4b490ea1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CMP_BOUND 4b490ea1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    backward = (upper_dist < lower_dist) & ~fitting",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`backward = (upper_dist <= lower_dist) & ~fitting`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.GUARD_OFF.69bbbda7.json b/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.GUARD_OFF.69bbbda7.json
new file mode 100644
index 0000000000..7075242966
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.GUARD_OFF.69bbbda7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_mark_manual_reasons GUARD_OFF 69bbbda7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if _pin_is_free(pin) or pin < 0.5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.1608f006.json b/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.1608f006.json
new file mode 100644
index 0000000000..e7a2b56523
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.1608f006.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_power_fraction CMP_BOUND 1608f006",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if p_max - p_min >= _MIN_MODULATION_BAND_KW:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if p_max - p_min > _MIN_MODULATION_BAND_KW:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.5c0bd2a0.json b/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.5c0bd2a0.json
new file mode 100644
index 0000000000..fe06551d8a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_power_fraction.CMP_BOUND.5c0bd2a0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_power_fraction CMP_BOUND 5c0bd2a0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    elif p_max > 0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`elif p_max >= 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CLAMP_DROP.f3416292.json b/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CLAMP_DROP.f3416292.json
new file mode 100644
index 0000000000..74d230c6b6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CLAMP_DROP.f3416292.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_price_guess_weights CLAMP_DROP f3416292",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return 1.0 - 0.8 * ranks / float(max(len(prices) - 1, 1))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`return 1.0 - 0.8 * ranks / float((len(prices) - 1))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CMP_BOUND.6313667e.json b/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CMP_BOUND.6313667e.json
new file mode 100644
index 0000000000..41f96cfece
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_price_guess_weights.CMP_BOUND.6313667e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_price_guess_weights CMP_BOUND 6313667e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if float(np.mean(prices)) > PRICE_MEAN_GUESS_EPS:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if float(np.mean(prices)) >= PRICE_MEAN_GUESS_EPS:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_price_ranked_start.GUARD_OFF.26c7dead.json b/tests/mutation_ledger/killed_by/optimizer.py/_price_ranked_start.GUARD_OFF.26c7dead.json
new file mode 100644
index 0000000000..5bcad39094
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_price_ranked_start.GUARD_OFF.26c7dead.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_price_ranked_start GUARD_OFF 26c7dead",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if remaining <= 0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CLAMP_DROP.6d06f326.json b/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CLAMP_DROP.6d06f326.json
new file mode 100644
index 0000000000..c03524b526
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CLAMP_DROP.6d06f326.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_savings_percentage CLAMP_DROP 6d06f326",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return float(np.clip(savings / baseline_cost * 100.0, -100.0, 100.0))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`return float((savings / baseline_cost * 100.0))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CMP_BOUND.8d209fd1.json b/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CMP_BOUND.8d209fd1.json
new file mode 100644
index 0000000000..79e3ce9142
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_savings_percentage.CMP_BOUND.8d209fd1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_savings_percentage CMP_BOUND 8d209fd1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if baseline_cost <= 0.01:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if baseline_cost < 0.01:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.af803eea.json b/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.af803eea.json
new file mode 100644
index 0000000000..39f6c1196b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.af803eea.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:classify_space_steps CMP_BOUND af803eea",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if room <= temp_min_bounds[i] + 0.15:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if room < temp_min_bounds[i] + 0.15:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
