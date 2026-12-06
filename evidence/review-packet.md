# Review packet #4146
head: 604a0cbefcc15928767ba5f3551fb7c403de5615
base: 4ef23b9b357b33eca3eb6579e20842faab287f6d

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=146095298081 success
arch-score / arch-score id=146114404486 success
budget-raise-gate / budget-raise-gate id=146114444348 success
cancel-superseded id=146114453714 success
codeql id=146114427816 skipped
codeql / Analyze (actions) id=146094882186 success
codeql / Analyze (javascript-typescript) id=146094882170 success
codeql / Analyze (python) id=146094882178 success
gate id=146114403125 success
governance id=146114452438 skipped
governance / env-matrix id=146094882115 success
governance / instrument-self-tests id=146094882055 success
governance / policy-docs id=146094882095 success
governance / record id=146094883405 skipped
governance / wave-script id=146094882193 success
hassfest id=146114408342 skipped
hassfest / hassfest id=146094882062 success
kernel-points id=146114456409 skipped
pr-contract id=146114440178 skipped
pr-contract / pr-contract id=146113293300 success
prelude id=146114403880 success
sweep-self id=146114760907 skipped
tests id=146114443215 skipped
tests / arch-instrument id=146095300245 success
tests / briefs id=146094882153 success
tests / browser id=146095300201 success
tests / ci-ratchet id=146112950724 skipped
tests / claims-autofix id=146099474838 skipped
tests / closure-scope id=146094882225 success
tests / closures id=146095300229 success
tests / closures-autofix id=146101939976 skipped
tests / coverage id=146095300220 success
tests / coverage-ratchet id=146112949079 success
tests / fast (3.14, 1/3) id=146095300215 success
tests / fast (3.14, 2/3) id=146095300183 success
tests / fast (3.14, 3/3) id=146095300254 success
tests / graders-head-copy id=146112949082 success
tests / lane-proofs id=146112949083 success
tests / mutation id=146094882167 success
tests / mutation-autofix id=146095362038 skipped
tests / mutation-pins id=146095361822 skipped
tests / nightly-ha id=146095301254 skipped
tests / nightly-status id=146094882201 failure
tests / replay id=146095301799 skipped
tests / typing id=146095300214 success
validate id=146114453424 skipped
validate / validate-hacs id=146094882377 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4146's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
structure: tests/structure.py refuses the head merged with main: head does not merge cleanly with origin/main: ['100644 f6719088d3501847bd7610f0986ec710fc94330b 1\ttests/guard_pins.py', '100644 2618db2237ee39fef11bc2740841ab2554af072d 2\ttests/guard_pins.py']

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/mutation_table.py --list <OP> | grep 'heatpump_optimizer/topology.py' | grep -c UNPINNED
             `tests/mutation_table.py` is in the tree at this head
  unverified git diff 8a9c9a5e54 -- tests/mutation_survivors.json
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tests/closure.py select --diff 8a9c9a5e54
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 7 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/topology.py/_advisor_replay.RETURN_DEL.fee1234a.json b/tests/mutation_ledger/killed_by/topology.py/_advisor_replay.RETURN_DEL.fee1234a.json
new file mode 100644
index 0000000000..3d1d5a7574
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_advisor_replay.RETURN_DEL.fee1234a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_advisor_replay RETURN_DEL fee1234a",
+  "killed_by": "tests/env_drift.py",
+  "old": "    return state",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=10."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_sensor_gap_lines.GUARD_OFF.e757547d.json b/tests/mutation_ledger/killed_by/topology.py/_sensor_gap_lines.GUARD_OFF.e757547d.json
new file mode 100644
index 0000000000..159fdaf863
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_sensor_gap_lines.GUARD_OFF.e757547d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_sensor_gap_lines GUARD_OFF e757547d",
+  "killed_by": "tests/features.py",
+  "old": "    if not ranked:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.19d00597.json b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.19d00597.json
new file mode 100644
index 0000000000..323741dcf4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.19d00597.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_slot_lines GUARD_OFF 19d00597",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if slot[\"place\"] != place:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.e4322dcb.json b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.e4322dcb.json
new file mode 100644
index 0000000000..c8da7b3dc0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.e4322dcb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_slot_lines GUARD_OFF e4322dcb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not slot[\"entity\"] and slot.get(\"manual_setpoint\") is not None:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/layout_edges.GUARD_OFF.ca80a601.json b/tests/mutation_ledger/killed_by/topology.py/layout_edges.GUARD_OFF.ca80a601.json
new file mode 100644
index 0000000000..bfb7a463c2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/layout_edges.GUARD_OFF.ca80a601.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:layout_edges GUARD_OFF ca80a601",
+  "killed_by": "tests/env_drift.py",
+  "old": "    if dhw:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/looks_like_pulse_power.GUARD_OFF.624a2695.json b/tests/mutation_ledger/killed_by/topology.py/looks_like_pulse_power.GUARD_OFF.624a2695.json
new file mode 100644
index 0000000000..61e57b8fdf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/looks_like_pulse_power.GUARD_OFF.624a2695.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:looks_like_pulse_power GUARD_OFF 624a2695",
+  "killed_by": "tests/features.py",
+  "old": "    if str(device_class or \"\").lower() != \"power\":",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.CMP_BOUND.d3739792.json b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.CMP_BOUND.d3739792.json
new file mode 100644
index 0000000000..ba487e05e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.CMP_BOUND.d3739792.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:outdoor_cop_miss_sek CMP_BOUND d3739792",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if cop_true <= 0.0 or cop_guess <= 0.0:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): CMP_BOUND (`if cop_true < 0.0 or cop_guess <= 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1; CMP_BOUND (`if cop_true <= 0.0 or cop_guess < 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.GUARD_OFF.d3739792.json b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.GUARD_OFF.d3739792.json
new file mode 100644
index 0000000000..cc7c3f2d74
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.GUARD_OFF.d3739792.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:outdoor_cop_miss_sek GUARD_OFF d3739792",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if cop_true <= 0.0 or cop_guess <= 0.0:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/peak_miss_sek.RETURN_DEL.b2319fea.json b/tests/mutation_ledger/killed_by/topology.py/peak_miss_sek.RETURN_DEL.b2319fea.json
new file mode 100644
index 0000000000..9fb0d2e1f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/peak_miss_sek.RETURN_DEL.b2319fea.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:peak_miss_sek RETURN_DEL b2319fea",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return max(0.0, (true_peak - blind_peak) * float(price_per_kw) / max(int(count), 1))",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/rank_sensor_advisor.GUARD_OFF.78863994.json b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_advisor.GUARD_OFF.78863994.json
new file mode 100644
index 0000000000..e7808dde31
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_advisor.GUARD_OFF.78863994.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:rank_sensor_advisor GUARD_OFF 78863994",
+  "killed_by": "tests/entities.py",
+  "old": "    if not candidates:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/rank_sensor_gaps.RETURN_DEL.d0d73124.json b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_gaps.RETURN_DEL.d0d73124.json
new file mode 100644
index 0000000000..78b41ea995
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_gaps.RETURN_DEL.d0d73124.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:rank_sensor_gaps RETURN_DEL d0d73124",
+  "killed_by": "tests/env_drift.py",
+  "old": "    return ranked",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.38068798.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.38068798.json
new file mode 100644
index 0000000000..c0a43e48d0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.38068798.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF 38068798",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if gap_lines:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.75061fb1.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.75061fb1.json
new file mode 100644
index 0000000000..3be2dbfecf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.75061fb1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF 75061fb1",
+  "killed_by": "tests/features.py",
+  "old": "        if not two_tank:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.9415431e.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.9415431e.json
new file mode 100644
index 0000000000..645e4d6162
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.9415431e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF 9415431e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if valve:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.a97a8002.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.a97a8002.json
new file mode 100644
index 0000000000..b19ab4703e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.a97a8002.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF a97a8002",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if setup[\"two_zone\"]:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.GUARD_OFF.84888766.json b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.GUARD_OFF.84888766.json
new file mode 100644
index 0000000000..ab0317a6ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.GUARD_OFF.84888766.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:suggest_house_power_entity GUARD_OFF 84888766",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not entity_id:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.RETURN_DEL.da9e8e97.json b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.RETURN_DEL.da9e8e97.json
new file mode 100644
index 0000000000..f9fbf87f76
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.RETURN_DEL.da9e8e97.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:suggest_house_power_entity RETURN_DEL da9e8e97",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return None",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.39926352.json b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.39926352.json
new file mode 100644
index 0000000000..e942d13603
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.39926352.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_window_peak GUARD_OFF 39926352",
+  "old": "    if not series:",
+  "reason": "Equivalent. With the guard off, an empty series reaches tariff.metering_windows as a size-0 array, which that function returns unchanged (its `house.size == 0` early return), and _window_peak's next guard `if windows.size == 0: return 0.0` returns the same 0.0; a non-empty series takes one path either way. The one input the two could tell apart is a numpy array, where `not series` raises: the only production caller, rank_sensor_gaps via peak_miss_sek, is fed lists (SensorGapAdvisorSensor._gaps passes sensor._numeric_samples' list, describe_setup the empty-tuple default). Driven by tools/audit/seat/mutant_run.py --spec with tests/guard_pins.py at the R11-MUTPIN-topology head: SURVIVED beside nine KILLED mutants of the module.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json
new file mode 100644
index 0000000000..97e6388fdc
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_window_peak GUARD_OFF e2ff8077",
+  "old": "    if windows.size == 0:",
+  "reason": "Equivalent. The guard is reached only with a non-empty series (the `if not series` guard above returns first), and tariff.metering_windows never returns an empty array for a non-empty input: it returns the input itself when a window holds one step, and otherwise appends the head, the full windows and the tail, falling back to `np.array([house.mean()])` when no piece formed. So `windows.max()` never meets an empty array and the guard's arm is unreachable; it stays as the local guard against that cross-module contract changing. Driven by tools/audit/seat/mutant_run.py --spec with tests/guard_pins.py at the R11-MUTPIN-topology head: SURVIVED beside nine KILLED mutants of the module.",
+  "verdict": "equivalent"
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4146.md b/dev/programme/delivery/4146.md
new file mode 100644
index 0000000000..854f49ca2f
--- /dev/null
+++ b/dev/programme/delivery/4146.md
@@ -0,0 +1 @@
+- [#4146](https://github.com/tvofi/heatpump_optimizer/pull/4146) — **open**, R11-MUTPIN-topology: pin the topology.py survivors (R11-MUTPIN-topology)
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index f6719088d3..529938a009 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -5792,6 +5792,97 @@ def _sidE_pins() -> dict[str, bool]:
     return {name: _sidD_safe(fn) for name, fn in table}
 
 
+def _summary_sections(text: str) -> dict[str, list[str]]:
+    """``render_text_summary``'s fenced body, one heading -> its slot labels."""
+    body = text.removeprefix("```\n").removesuffix("\n```")
+    out: dict[str, list[str]] = {}
+    for section in body.split("\n\n"):
+        head, *rows = section.split("\n")
+        out[head] = [row[4:].split(": ", 1)[0] for row in rows]
+    return out
+
+
+def _topology_pins() -> dict[str, bool]:
+    """R11-MUTPIN-topology: the topology.py sites no closure driver killed.
+
+    Each check reads what the guard puts on the page (or the number it
+    returns), so the mutant that switches the guard off reads differently.
+    """
+    full_cfg = {
+        "indoor_temp_entity": "sensor.indoor",
+        "outdoor_temp_entity": "sensor.outdoor",
+        "upper_floor_thermal_mass": 3.0,
+        "lower_floor_thermal_mass": 4.5,
+        "mixing_valve_mode": "manual",
+        "buffer_tank_volume": 750.0,
+        "mixing_valve_target": 21.0,
+    }
+    full = topology.describe_setup(full_cfg)
+    one = topology.describe_setup({"indoor_temp_entity": "sensor.indoor"})
+    full_sec = _summary_sections(topology.render_text_summary(full))
+    one_sec = _summary_sections(topology.render_text_summary(one))
+    full_text = topology.render_text_summary(full)
+
+    def labels(setup: dict, *places: str) -> list[str]:
+        return [s["label"] for s in setup["slots"] if s["place"] in places]
+
+    valve_row = next(s for s in full["slots"]
+                     if s["key"] == "mixing_valve_target_entity")
+    # A house-meter gap priced by the production ranking, not a literal: the
+    # setup page's own describe_setup prices every gap at zero (no probe
+    # history), so the panel shows only for a setup carrying measured gaps.
+    # The hourly house peak is 4 kW against a 2 kW heat-pump-only peak:
+    # (4 - 2) kW x 90 per kW over 3 counted peaks prices 60 a month.
+    priced = dict(full, sensor_gaps=topology.rank_sensor_gaps(
+        full_cfg, house_kw=[2.0, 2.0, 2.0, 10.0], hp_kw=[2.0] * 4,
+        peak_price=90.0, peak_window=60, peak_count=3))
+    priced_text = topology.render_text_summary(priced)
+
+    def cop_miss(cop_true: float, cop_guess: float) -> float | str:
+        try:
+            return topology.outdoor_cop_miss_sek(2.0, 120.0, 1.0, cop_true, cop_guess)
+        except ZeroDivisionError as exc:
+            return repr(exc)
+
+    pulse = {"name": "Tibber Pulse", "device_class": "power", "domain": "sensor"}
+    return {
+        # _slot_lines: `if slot["place"] != place` (726)
+        "each heading lists only the slots at its own place":
+            full_sec["Outside"] == labels(full, "outdoor")
+            and full_sec["Heat pump"] == labels(full, "heat_pump"),
+        # _slot_lines: the manual-setpoint arm (729)
+        "a valve target with no entity shows its manual setpoint":
+            f"  - {valve_row['label']}: 21 °C" in full_text.split("\n"),
+        # render_text_summary: `if setup["two_zone"]` (772)
+        "a two-zone house lists the lower zone and floor loop, one zone does not":
+            full_sec["House: two zones"]
+            == labels(full, "upper_zone") + labels(full, "lower_zone")
+            + labels(full, "floor_loop")
+            and one_sec["House: one zone"] == labels(one, "upper_zone"),
+        # render_text_summary: `if valve` (793)
+        "a throttling valve is named with its mode and its slots":
+            "  * Mixing valve: manual" in full_text.split("\n")
+            and "none (delivery is not throttled)" not in full_text
+            and "Mixing valve" in one_sec["Buffer tank: 35 L"],
+        # render_text_summary: `if gap_lines` (833)
+        "a priced sensor gap adds the gap panel; an unpriced one does not":
+            "Sensor-gap cost (empty slots, estimated extra / month)" in priced_text
+            and "  - Whole-house power: 60" in priced_text.split("\n")
+            and "Sensor-gap cost" not in full_text,
+        # outdoor_cop_miss_sek: `if cop_true <= 0.0 or cop_guess <= 0.0` (875)
+        "a zero or negative COP prices no miss instead of dividing by it":
+            cop_miss(0.0, 2.6) == 0.0 and cop_miss(3.2, 0.0) == 0.0
+            and cop_miss(-1.0, 2.6) == 0.0 and cop_miss(3.2, -1.0) == 0.0
+            and cop_miss(3.2, 2.6) > 0.0,
+        # suggest_house_power_entity: `if not entity_id` (997)
+        "a Pulse-shaped candidate with no entity id is skipped, not proposed":
+            topology.suggest_house_power_entity(
+                None, ({**pulse, "entity_id": ""},
+                       {**pulse, "entity_id": "sensor.pulse_power"}))
+            == "sensor.pulse_power",
+    }
+
+
 def main() -> int:
     R = Results("Guard pins (#805 non-coordinator)")
     R.check(
@@ -5890,6 +5981,8 @@ def main() -> int:
         R.check(f"R11-D3-mutant-survivors {name}", ok)
     for name, ok in _sidE_pins().items():
         R.check(f"R11-RECUT-sysid {name}", ok)
+    for name, ok in _topology_pins().items():
+        R.check(f"R11-MUTPIN-topology {name}", ok)
     return R.close("GUARD PIN CHECKS")
 
 
diff --git a/tests/mutation_ledger/killed_by/topology.py/_advisor_replay.RETURN_DEL.fee1234a.json b/tests/mutation_ledger/killed_by/topology.py/_advisor_replay.RETURN_DEL.fee1234a.json
new file mode 100644
index 0000000000..3d1d5a7574
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_advisor_replay.RETURN_DEL.fee1234a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_advisor_replay RETURN_DEL fee1234a",
+  "killed_by": "tests/env_drift.py",
+  "old": "    return state",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=10."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_sensor_gap_lines.GUARD_OFF.e757547d.json b/tests/mutation_ledger/killed_by/topology.py/_sensor_gap_lines.GUARD_OFF.e757547d.json
new file mode 100644
index 0000000000..159fdaf863
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_sensor_gap_lines.GUARD_OFF.e757547d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_sensor_gap_lines GUARD_OFF e757547d",
+  "killed_by": "tests/features.py",
+  "old": "    if not ranked:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.19d00597.json b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.19d00597.json
new file mode 100644
index 0000000000..323741dcf4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.19d00597.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_slot_lines GUARD_OFF 19d00597",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if slot[\"place\"] != place:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.e4322dcb.json b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.e4322dcb.json
new file mode 100644
index 0000000000..c8da7b3dc0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.e4322dcb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_slot_lines GUARD_OFF e4322dcb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not slot[\"entity\"] and slot.get(\"manual_setpoint\") is not None:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/layout_edges.GUARD_OFF.ca80a601.json b/tests/mutation_ledger/killed_by/topology.py/layout_edges.GUARD_OFF.ca80a601.json
new file mode 100644
index 0000000000..bfb7a463c2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/layout_edges.GUARD_OFF.ca80a601.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:layout_edges GUARD_OFF ca80a601",
+  "killed_by": "tests/env_drift.py",
+  "old": "    if dhw:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/looks_like_pulse_power.GUARD_OFF.624a2695.json b/tests/mutation_ledger/killed_by/topology.py/looks_like_pulse_power.GUARD_OFF.624a2695.json
new file mode 100644
index 0000000000..61e57b8fdf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/looks_like_pulse_power.GUARD_OFF.624a2695.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:looks_like_pulse_power GUARD_OFF 624a2695",
+  "killed_by": "tests/features.py",
+  "old": "    if str(device_class or \"\").lower() != \"power\":",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.CMP_BOUND.d3739792.json b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.CMP_BOUND.d3739792.json
new file mode 100644
index 0000000000..ba487e05e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.CMP_BOUND.d3739792.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:outdoor_cop_miss_sek CMP_BOUND d3739792",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if cop_true <= 0.0 or cop_guess <= 0.0:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): CMP_BOUND (`if cop_true < 0.0 or cop_guess <= 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1; CMP_BOUND (`if cop_true <= 0.0 or cop_guess < 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.GUARD_OFF.d3739792.json b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.GUARD_OFF.d3739792.json
new file mode 100644
index 0000000000..cc7c3f2d74
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.GUARD_OFF.d3739792.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:outdoor_cop_miss_sek GUARD_OFF d3739792",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if cop_true <= 0.0 or cop_guess <= 0.0:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/peak_miss_sek.RETURN_DEL.b2319fea.json b/tests/mutation_ledger/killed_by/topology.py/peak_miss_sek.RETURN_DEL.b2319fea.json
new file mode 100644
index 0000000000..9fb0d2e1f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/peak_miss_sek.RETURN_DEL.b2319fea.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:peak_miss_sek RETURN_DEL b2319fea",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return max(0.0, (true_peak - blind_peak) * float(price_per_kw) / max(int(count), 1))",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/rank_sensor_advisor.GUARD_OFF.78863994.json b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_advisor.GUARD_OFF.78863994.json
new file mode 100644
index 0000000000..e7808dde31
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_advisor.GUARD_OFF.78863994.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:rank_sensor_advisor GUARD_OFF 78863994",
+  "killed_by": "tests/entities.py",
+  "old": "    if not candidates:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/rank_sensor_gaps.RETURN_DEL.d0d73124.json b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_gaps.RETURN_DEL.d0d73124.json
new file mode 100644
index 0000000000..78b41ea995
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_gaps.RETURN_DEL.d0d73124.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:rank_sensor_gaps RETURN_DEL d0d73124",
+  "killed_by": "tests/env_drift.py",
+  "old": "    return ranked",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.38068798.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.38068798.json
new file mode 100644
index 0000000000..c0a43e48d0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.38068798.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF 38068798",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if gap_lines:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.75061fb1.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.75061fb1.json
new file mode 100644
index 0000000000..3be2dbfecf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.75061fb1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF 75061fb1",
+  "killed_by": "tests/features.py",
+  "old": "        if not two_tank:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.9415431e.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.9415431e.json
new file mode 100644
index 0000000000..645e4d6162
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.9415431e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF 9415431e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if valve:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.a97a8002.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.a97a8002.json
new file mode 100644
index 0000000000..b19ab4703e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.a97a8002.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF a97a8002",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if setup[\"two_zone\"]:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.GUARD_OFF.84888766.json b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.GUARD_OFF.84888766.json
new file mode 100644
index 0000000000..ab0317a6ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.GUARD_OFF.84888766.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:suggest_house_power_entity GUARD_OFF 84888766",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not entity_id:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.RETURN_DEL.da9e8e97.json b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.RETURN_DEL.da9e8e97.json
new file mode 100644
index 0000000000..f9fbf87f76
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.RETURN_DEL.da9e8e97.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:suggest_house_power_entity RETURN_DEL da9e8e97",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return None",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.39926352.json b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.39926352.json
new file mode 100644
index 0000000000..e942d13603
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.39926352.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_window_peak GUARD_OFF 39926352",
+  "old": "    if not series:",
+  "reason": "Equivalent. With the guard off, an empty series reaches tariff.metering_windows as a size-0 array, which that function returns unchanged (its `house.size == 0` early return), and _window_peak's next guard `if windows.size == 0: return 0.0` returns the same 0.0; a non-empty series takes one path either way. The one input the two could tell apart is a numpy array, where `not series` raises: the only production caller, rank_sensor_gaps via peak_miss_sek, is fed lists (SensorGapAdvisorSensor._gaps passes sensor._numeric_samples' list, describe_setup the empty-tuple default). Driven by tools/audit/seat/mutant_run.py --spec with tests/guard_pins.py at the R11-MUTPIN-topology head: SURVIVED beside nine KILLED mutants of the module.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json
new file mode 100644
index 0000000000..97e6388fdc
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_window_peak GUARD_OFF e2ff8077",
+  "old": "    if windows.size == 0:",
+  "reason": "Equivalent. The guard is reached only with a non-empty series (the `if not series` guard above returns first), and tariff.metering_windows never returns an empty array for a non-empty input: it returns the input itself when a window holds one step, and otherwise appends the head, the full windows and the tail, falling back to `np.array([house.mean()])` when no piece formed. So `windows.max()` never meets an empty array and the guard's arm is unreachable; it stays as the local guard against that cross-module contract changing. Driven by tools/audit/seat/mutant_run.py --spec with tests/guard_pins.py at the R11-MUTPIN-topology head: SURVIVED beside nine KILLED mutants of the module.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_survivors.json b/tests/mutation_survivors.json
index bc5797e5a6..dd94267da8 100644
--- a/tests/mutation_survivors.json
+++ b/tests/mutation_survivors.json
@@ -609,16 +609,6 @@
     "old": "    frsi = min(max(frsi, 0.3), 0.98)",
     "run": "47457229117"
   },
-  "custom_components/heatpump_optimizer/topology.py:outdoor_cop_miss_sek CMP_BOUND d3739792": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "    if cop_true <= 0.0 or cop_guess <= 0.0:",
-    "run": "47457229117"
-  },
-  "custom_components/heatpump_optimizer/topology.py:suggest_house_power_entity GUARD_OFF 84888766": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "        if not entity_id:",
-    "run": "47242562693"
-  },
   "custom_components/heatpump_optimizer/wood_fuel.py:_scan_wood_night CMP_BOUND 2e10144a": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if (hour >= 18.0 or hour < 6.0) and margin > best_margin:",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
