# Review packet #4037
head: 5e12e61e4551b4e9b465b376b5848ce1b345738a
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144012251630 success
arch-score / arch-score id=144011505084 success
budget-raise-gate / budget-raise-gate id=144011505074 success
cancel-superseded id=144011008224 success
codeql / Analyze (actions) id=144011504872 success
codeql / Analyze (javascript-typescript) id=144011504831 success
codeql / Analyze (python) id=144011504853 success
governance / env-matrix id=144011504912 success
governance / instrument-self-tests id=144011504992 success
governance / policy-docs id=144011504950 success
governance / record id=144011508238 skipped
governance / wave-script id=144011504939 success
hassfest / hassfest id=144011504829 success
kernel-points id=144011506815 skipped
prelude id=144011008028 success
tests / arch-instrument id=144013149495 success
tests / briefs id=144011504833 success
tests / browser id=144013149447 success
tests / claims-autofix id=144019574607 skipped
tests / closure-scope id=144011504923 success
tests / closures id=144013149489 in_progress
tests / coverage id=144013149511 in_progress
tests / fast (3.14, 1/4) id=144013149618 success
tests / fast (3.14, 2/4) id=144013149562 success
tests / fast (3.14, 3/4) id=144013149572 success
tests / fast (3.14, 4/4) id=144013149595 success
tests / mutation id=144011504865 failure
tests / mutation-pins (1) id=144012147997 in_progress
tests / nightly-ha id=144013151193 skipped
tests / nightly-status id=144011504825 failure
tests / replay id=144013149516 success
tests / typing id=144013149484 success
validate / validate-hacs id=144011504791 success

## Refusals
none

## Advisories
none

## carry_audit at the head
NOTE body item 1dbaf4b7: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item 1dbaf4b7: R11-OWNER-WOOD-COST-SAVING: R11-OWNER-WOOD-COST-SAVING resolved on origin/handoff/audit-r11-roster
NOTE body item 3f5ce8f0: dismissed:a textual neighbour the design names, resolved by the second merge
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         dev/audit/harnesses/r11_honest_starts_runs.py
             `dev/audit/harnesses/r11_honest_starts_runs.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r11_honest_starts_runs.py scan
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 95e30c6d40
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified git grep -n -e "_relaxed_plans(" -e "_commit_runs(" -e "solve_space(" -e "_better_objective(" -e "_space_avail = " -e "_dhw_requirement = " -e "_solve(" -- custom_components/heatpump_optimizer/optimizer.py
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh
             `tests/run.sh` is in the tree at this head

FIGURES: 5 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.BOOLOP.ceeaf644.json b/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.BOOLOP.ceeaf644.json
new file mode 100644
index 0000000000..f07ec0079b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.BOOLOP.ceeaf644.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_schedule.py:weekdays_before_steps BOOLOP ceeaf644",
+  "killed_by": "tests/features.py",
+  "old": "    if weekly_windows is None and day_windows is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if weekly_windows is None or day_windows is None:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.GUARD_OFF.ceeaf644.json b/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.GUARD_OFF.ceeaf644.json
new file mode 100644
index 0000000000..4edcd97edb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.GUARD_OFF.ceeaf644.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_schedule.py:weekdays_before_steps GUARD_OFF ceeaf644",
+  "killed_by": "tests/features.py",
+  "old": "    if weekly_windows is None and day_windows is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.solve_space.BOOLOP.c568936a.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.solve_space.BOOLOP.c568936a.json
new file mode 100644
index 0000000000..f2b1fe0bbc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.solve_space.BOOLOP.c568936a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_with_dhw.solve_space BOOLOP c568936a",
+  "killed_by": "tests/features_plan.py",
+  "old": "                *(() if arm == _BOTH and first is None else (arm, first)),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`*(() if arm == _BOTH or first is None else (arm, first)),`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.48a96de1.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.48a96de1.json
new file mode 100644
index 0000000000..35a9d221e8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.48a96de1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._solve_space GUARD_OFF 48a96de1",
+  "killed_by": "tests/features_plan.py",
+  "old": "                if first is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.bbd716b6.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.bbd716b6.json
new file mode 100644
index 0000000000..d8039655f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.bbd716b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._solve_space GUARD_OFF bbd716b6",
+  "killed_by": "tests/features_plan.py",
+  "old": "            if first:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.BOOLOP.5fdb76f3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.BOOLOP.5fdb76f3.json
deleted file mode 100644
index 6fcf17dc75..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.BOOLOP.5fdb76f3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize BOOLOP 5fdb76f3",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "        if power_caps is not None and throttling:",
-  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if power_caps is not None or throttling:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.5fdb76f3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.5fdb76f3.json
deleted file mode 100644
index d0ab60f390..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.5fdb76f3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 5fdb76f3",
-  "killed_by": "tests/features.py",
-  "old": "        if power_caps is not None and throttling:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.7596752b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.7596752b.json
new file mode 100644
index 0000000000..29fa392dbf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.7596752b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 7596752b",
+  "killed_by": "tests/features.py",
+  "old": "        if repairs_caps and power_caps is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_first_solve_branches.CMP_BOUND.dee3af5e.json b/tests/mutation_ledger/killed_by/optimizer.py/_first_solve_branches.CMP_BOUND.dee3af5e.json
new file mode 100644
index 0000000000..7e4b583c9f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_first_solve_branches.CMP_BOUND.dee3af5e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_first_solve_branches CMP_BOUND dee3af5e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return (opt.config.start_price > 0 and _priced_stops(opt) is not None and space_pins is None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return (opt.config.start_price >= 0 and _priced_stops(opt) is not None and space_pins is None`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_lowest_arm.RETURN_DEL.a7ecc46b.json b/tests/mutation_ledger/killed_by/optimizer.py/_lowest_arm.RETURN_DEL.a7ecc46b.json
new file mode 100644
index 0000000000..04c92440a9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_lowest_arm.RETURN_DEL.a7ecc46b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_lowest_arm RETURN_DEL a7ecc46b",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return shipped",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.088effa8.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.088effa8.json
new file mode 100644
index 0000000000..bafa74e790
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.088effa8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans BOOLOP 088effa8",
+  "killed_by": "tests/features.py",
+  "old": "    priced = opt.config.start_price > 0 and _priced_stops(opt) is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`priced = opt.config.start_price > 0 or _priced_stops(opt) is not None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.349c2f6c.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.349c2f6c.json
new file mode 100644
index 0000000000..a9779acec1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.349c2f6c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans BOOLOP 349c2f6c",
+  "killed_by": "tests/features.py",
+  "old": "    if arm != _OPERAND and priced:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if arm != _OPERAND or priced:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.8a6228d6.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.8a6228d6.json
deleted file mode 100644
index e519a6e949..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.8a6228d6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans BOOLOP 8a6228d6",
-  "killed_by": "tests/features.py",
-  "old": "    if opt.config.start_price > 0 and _priced_stops(opt) is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if opt.config.start_price > 0 or _priced_stops(opt) is not None:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.0d5ce844.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.0d5ce844.json
deleted file mode 100644
index 1092beacb8..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.0d5ce844.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans CLAMP_DROP 0d5ce844",
-  "killed_by": "tests/features.py",
-  "old": "    plans = [np.clip(res.x, 0.0, headroom)]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`plans = [(res.x)]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.66353a77.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.66353a77.json
new file mode 100644
index 0000000000..613e37e94e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.66353a77.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans CLAMP_DROP 66353a77",
+  "killed_by": "tests/features.py",
+  "old": "        plans.append(np.clip(res.x, 0.0, headroom))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`plans.append((res.x))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.088effa8.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.088effa8.json
new file mode 100644
index 0000000000..797a968d61
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.088effa8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans CMP_BOUND 088effa8",
+  "killed_by": "tests/features.py",
+  "old": "    priced = opt.config.start_price > 0 and _priced_stops(opt) is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`priced = opt.config.start_price >= 0 and _priced_stops(opt) is not None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.8a6228d6.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.8a6228d6.json
deleted file mode 100644
index 65bbbc0af9..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.8a6228d6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans CMP_BOUND 8a6228d6",
-  "killed_by": "tests/features.py",
-  "old": "    if opt.config.start_price > 0 and _priced_stops(opt) is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if opt.config.start_price >= 0 and _priced_stops(opt) is not None:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.8a6228d6.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.349c2f6c.json
similarity index 63%
rename from tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.8a6228d6.json
rename to tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.349c2f6c.json
index e7ac9d97ee..dc8162bc65 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.8a6228d6.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.349c2f6c.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans GUARD_OFF 8a6228d6",
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans GUARD_OFF 349c2f6c",
   "killed_by": "tests/features.py",
-  "old": "    if opt.config.start_price > 0 and _priced_stops(opt) is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "old": "    if arm != _OPERAND and priced:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
 }
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.fd1f2d1f.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.fd1f2d1f.json
new file mode 100644
index 0000000000..819ee82ec0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.fd1f2d1f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans GUARD_OFF fd1f2d1f",
+  "killed_by": "tests/plan_view.py",
+  "old": "    if arm != _UNPRICED or not priced:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/dhw_schedule.py b/custom_components/heatpump_optimizer/dhw_schedule.py
index c1ce27230a..c980b47673 100644
--- a/custom_components/heatpump_optimizer/dhw_schedule.py
+++ b/custom_components/heatpump_optimizer/dhw_schedule.py
@@ -59,6 +59,8 @@ from collections.abc import Collection, Mapping
 from datetime import date, datetime, time, timedelta, timezone, tzinfo
 from typing import Any, Final
 
+import numpy as np
+
 from . import const
 from .drift import utc_elapsed_seconds, utc_instant
 
@@ -772,3 +774,23 @@ def parse_day_overrides(
             )
             days.append(None)
     return days if any(day is not None for day in days) else None
+
+
+def weekdays_before_steps(
+    weekly_windows: Any, day_windows: Any, step_datetimes: list[datetime], dt: float
+) -> np.ndarray | None:
+    """The weekday array weekly DHW windows (#3) and per-day overrides (#1260) need.
+
+    ``None`` when neither is configured -- the flat, no-override install
+    every entry was before either feature -- so nothing downstream pays for
+    it. The array carries n+1 entries: entry i is the weekday of the step
+    BEFORE step i (the pre-horizon step for i=0), entry i+1 the weekday of
+    step i itself. Those are the two lookups the window-start edge test needs,
+    without re-deriving datetimes inside the builder.
+    """
+    if weekly_windows is None and day_windows is None:
+        return None
+    return np.array(
+        [(step_datetimes[0] - timedelta(hours=dt)).weekday()]
+        + [d.weekday() for d in step_datetimes]
+    )
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index f8b11338e1..3c3b6e9630 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -49,6 +49,7 @@ from dataclasses import dataclass, field, replace
 from datetime import date, datetime, timedelta
 from functools import partial
 from collections.abc import Mapping
+from types import SimpleNamespace
 from typing import Any, Callable, Iterable
 
 import numpy as np
@@ -130,7 +131,7 @@ from .tariff import (
     realised_peak,
     window_factors,
 )
-from .dhw_schedule import format_resolved_day_spec
+from .dhw_schedule import format_resolved_day_spec, weekdays_before_steps
 from . import duty_legs, runs
 
 _LOGGER = logging.getLogger(__name__)
@@ -213,6 +214,16 @@ def _charge_runs(opt: HeatPumpOptimizer, running: bool) -> ChargeRuns | None:
 #: (:func:`_descent_pair`): without the start term, and without the
 #: duty-switch term as well.
 _RELAXED, _UNPRICED = "relaxed", "unpriced"
+#: A stage call's descent arms beside ``_UNPRICED`` (:func:`_relaxed_plans`).
+_BOTH, _OPERAND = "both", "operand"
+
+
+def _first_solve_branches(opt: HeatPumpOptimizer, space_pins: Any, dhw_pins: Any, repairs_caps: bool) -> bool:
+    """Whether a cycle's first solve runs each descent arm through every stage
+    call (R11-SEAM-solver-coopt): a stop is priced, and no pin release or cap
+    repair re-solves under other constraints after it."""
+    return (opt.config.start_price > 0 and _priced_stops(opt) is not None and space_pins is None
+            and dhw_pins is None and not repairs_caps)
 
 
 def _descent_pair(
@@ -237,6 +248,7 @@ def _descent_pair(
 def _relaxed_plans(
     opt: HeatPumpOptimizer, rescope: Callable[[np.ndarray | None], tuple[np.ndarray, _Scope]],
     scope: _Scope, headroom: np.ndarray, starts: list[np.ndarray], dhw_plan: np.ndarray,
+    arm: str = _BOTH,
 ) -> tuple[Any, list[np.ndarray]]:
     """The multi-start's result for a space solve beside ``dhw_plan``, and the
     relaxed plans the candidate stage commits.
@@ -247,18 +259,24 @@ def _relaxed_plans(
     true objective in starts, so the descent that avoids a switch can commit
     to a plan the true objective scores above the one that kept it (measured
     on R10-DUTY-SWITCH-PLANNER-PRICE's fixture). The true objective judges
-    the candidates of both.
+    the candidates of both. ``arm`` drops one descent where a stop is priced
+    (R11-SEAM-solver-coopt); the result is then that descent's own.
     """
-    pair = _descent_pair(opt, scope[1], scope[2])
-    res = _multi_start_minimize(
-        pair[0], starts, scope[0], args=(dhw_plan,), maxiter=300, batch_objective=pair[1])
-    plans = [np.clip(res.x, 0.0, headroom)]
-    if opt.config.start_price > 0 and _priced_stops(opt) is not None:
+    priced = opt.config.start_price > 0 and _priced_stops(opt) is not None
+    res, plans = None, []
+    if arm != _UNPRICED or not priced:
+        pair = _descent_pair(opt, scope[1], scope[2])
+        res = _multi_start_minimize(
+            pair[0], starts, scope[0], args=(dhw_plan,), maxiter=300, batch_objective=pair[1])
+        plans.append(np.clip(res.x, 0.0, headroom))
+    if arm != _OPERAND and priced:
         free_room, free = rescope(None)
         pair = _descent_pair(opt, free[1], free[2], _UNPRICED)
-        plans.append(np.clip(_multi_start_minimize(
+        free_res = _multi_start_minimize(
             pair[0], [np.minimum(x, free_room) for x in starts], free[0], args=(dhw_plan,),
-            maxiter=300, batch_objective=pair[1]).x, 0.0, free_room))
+            maxiter=300, batch_objective=pair[1])
+        plans.append(np.clip(free_res.x, 0.0, free_room))
+        res = free_res if res is None else res
     return res, plans
 
 
@@ -779,31 +797,6 @@ def _holiday_flags_for(
     )
 
 
-def _dhw_step_weekdays(
-    params: ThermalParameters,
-    step_datetimes: list[datetime],
-    dt: float,
-) -> np.ndarray | None:
-    """The weekday array weekly DHW windows and per-day overrides need.
-
-    ``None`` when neither is configured -- the flat, no-override install
-    every entry was before either feature -- so nothing downstream pays for
-    it. The array carries n+1 entries: entry i is the weekday of the step
-    BEFORE step i (the pre-horizon step for i=0), entry i+1 the weekday of
-    step i itself -- the two lookups the window-start edge test needs,
-    without re-deriving datetimes inside the builder.
-    """
-    if (
-        params.dhw_weekly_windows is None
-        and params.dhw_day_windows is None
-    ):
-        return None
-    return np.array(
-        [(step_datetimes[0] - timedelta(hours=dt)).weekday()]
-        + [d.weekday() for d in step_datetimes]
-    )
-
-
 def _dhw_resolved_publish(params: ThermalParameters) -> dict[str, Any]:
     """The resolved day-aware spec for ``predictive_info``, or nothing.
 
@@ -2135,10 +2128,21 @@ def _cap_tighten_starts(
     return clipped, bang_bang
 
 
-def _better_objective(
-    left: OptimizationResult, right: OptimizationResult
-) -> OptimizationResult:
-    """The plan with the lower finite objective; ties keep ``left``."""
+def _lowest_arm(opt: HeatPumpOptimizer, through: Callable[[str, list[Any] | None], Any], branch: bool) -> Any:
+    """The both arm ``through`` every stage call and, on a ``branch``, the lower of it
+    and each arm alone, ties to the both arm (today's solve), its state restored
+    (R11-SEAM-solver-coopt): published, at most each arm's alone."""
+    entry, first = (opt._space_avail, opt._dhw_requirement), list[Any]() if branch else None
+    shipped = through(_BOTH, first)
+    for arm in (_OPERAND, _UNPRICED) if first else ():
+        opt._space_avail, opt._dhw_requirement = entry
+        shipped = _better_objective(shipped, through(arm, first))
+    opt._space_avail, opt._dhw_requirement = shipped.kept
+    return shipped
+
+
+def _better_objective(left: Any, right: Any) -> Any:
+    """The plan with the lower finite ``objective_value``; ties keep ``left``."""
     lo = float(left.objective_value)
     ro = float(right.objective_value)
     if np.isfinite(ro) and (not np.isfinite(lo) or ro < lo - 1e-9):
@@ -2645,7 +2649,9 @@ class OptimizationResult:
     wood_temp_trajectory: list[float] = field(default_factory=list)
     # The achieved objective value of this plan, for candidate comparison --
     # two solves under different valve schedules are two controls priced by
-    # the same physics, so the smaller wins. NaN when a solve failed.
+    # the same physics, so the smaller wins. NaN when a solve failed. At most
+    # each descent arm's alone on a solve ``_first_solve_branches`` admits (the
+    # hold candidate keeps it); elsewhere, each stage call's lower descent.
     objective_value: float = float("nan")
     # Two-zone trajectories
     upper_temp_trajectory: list[float] = field(default_factory=list)
@@ -3113,6 +3119,8 @@ class _Horizon:
         return self.prices if self.raw_prices is None else self.raw_prices
     #: ``SolveInputs.compressor_running``.
     compressor_running: bool = False
+    #: :func:`_first_solve_branches` on a cycle's first solve, else False.
+    branch_descents: bool = False
 
     @property
     def timestamps(self) -> list[datetime]:
@@ -4553,12 +4561,8 @@ class HeatPumpOptimizer:
         # Hour of day at each step, computed once: the comfort target, both
         # temperature bounds and the DHW draw pattern all key off it.
         step_datetimes, step_hours = _step_clock(start_time, n_steps, dt)
-        # Weekday per step, for weekly DHW windows (#3) and the per-weekday
-        # overrides (#1260); the helper returns None unless either is
-        # configured, so the flat no-override install pays nothing.
-        step_weekdays = _dhw_step_weekdays(
-            self.model.params, step_datetimes, dt
-        )
+        step_weekdays = weekdays_before_steps(
+            self.model.params.dhw_weekly_windows, self.model.params.dhw_day_windows, step_datetimes, dt)
         holiday_flags = _holiday_flags_for(
             step_datetimes, self.config.holiday_dates
         )
@@ -4597,6 +4601,7 @@ class HeatPumpOptimizer:
         throttling, power_caps, caps_extra_arr = self._build_space_power_caps(
             n_steps, power_caps_extra, space_blocked, off_steps
         )
+        repairs_caps = power_caps is not None and throttling
 
         # Per-step valve target schedule, set by the hold-candidate pass below
         # and read by every solve and re-simulation through the closure.
@@ -4608,7 +4613,7 @@ class HeatPumpOptimizer:
         # clamping a step off does not actually protect the house or tank — only
         # re-solving with the offending pin freed does.
         def _solve(
-            extra_starts: tuple[np.ndarray, ...] | None = None,
+            extra_starts: tuple[np.ndarray, ...] | None = None, branch: bool = False,
         ) -> OptimizationResult:
             horizon = _Horizon(
                 initial_state=initial_state,
@@ -4647,6 +4652,7 @@ class HeatPumpOptimizer:
                 room_lifts=floors[2],
                 raw_prices=raw_prices,
                 compressor_running=inputs.compressor_running,
+                branch_descents=branch,
             )
             if dhw_enabled:
                 return self._optimize_with_dhw(horizon, planner)
@@ -4655,7 +4661,9 @@ class HeatPumpOptimizer:
         # #1295: the plan the caller hands in -- the coordinator seeds it from
         # the last shipped plan -- is one extra candidate on the FIRST solve
         # only; ``_warm_start_starts`` says why later solves get none.
-        result = _solve(self._warm_start_starts(n_steps))
+        # Later rungs ship per stage call's lowest (``_first_solve_branches``).
+        result = _solve(self._warm_start_starts(n_steps), branch=_first_solve_branches(
+            self, space_pins, dhw_pins, repairs_caps))
 
         # A blocked channel is withheld from the release loop entirely. Its
         # floor IS breached — that is the whole point, and the plan reports it
@@ -4779,7 +4787,7 @@ class HeatPumpOptimizer:
                 else:
                     valve_targets = None
 
-        if power_caps is not None and throttling:
+        if repairs_caps and power_caps is not None:
             result = self._repair_throttled_buffer_caps(
                 weather, initial_state, result, power_caps, dt,
                 prices, step_hours, valve_targets, _solve,
@@ -5070,13 +5078,18 @@ class HeatPumpOptimizer:
         warm_start: np.ndarray | None,
         h: _Horizon,
         p_max: float,
-        dt: float,
-        prices: np.ndarray,
         init_base: np.ndarray,
         objective: Callable[..., float],
         objective_batch: Callable[..., np.ndarray],
+        arm: str = _BOTH,
+        first: list[tuple[Any, list[np.ndarray]]] | None = None,
     ) -> tuple[np.ndarray, str, float]:
-        """Optimize space heating around a fixed DHW schedule."""
+        """Optimize space heating around a fixed DHW schedule, descending on ``arm``.
+
+        An empty ``first`` takes this call's result and relaxed plans; a filled
+        one, the both arm's, gives ``arm``'s plan and that result, no descent.
+        """
+        dt, prices = h.dt, h.prices
         guess = init_base if warm_start is None else warm_start
         rescope = partial(
             _space_scope, self, h, dhw_plan=dhw_plan, p_max=p_max,
@@ -5115,7 +5128,12 @@ class HeatPumpOptimizer:
             starts.append(_lower_bound_start(bounds))
         descent = _descent_pair(self, objective, objective_batch)[0]
         try:
-            res, relaxed = _relaxed_plans(self, rescope, scope, headroom, starts, dhw_plan)
+            if first:
+                res, relaxed = first[0][0], first[0][1][:1] if arm == _OPERAND else first[0][1][-1:]
+            else:
+                res, relaxed = _relaxed_plans(self, rescope, scope, headroom, starts, dhw_plan, arm)
+                if first is not None:
+                    first.append((res, relaxed))
             power, shipped = _commit_runs(
                 self, h, scope, relaxed, dhw_plan, 300,
                 (lambda start: rescope(start)[1]) if _priced_stops(self) else None,
@@ -5904,7 +5922,7 @@ class HeatPumpOptimizer:
 
         def solve_space(
             dhw_plan: np.ndarray, warm_start: np.ndarray | None,
-            tank_exo_kw: np.ndarray | None = None,
+            tank_exo_kw: np.ndarray | None = None, arm: str = _BOTH, first: list[Any] | None = None,
         ) -> tuple[np.ndarray, str, float]:
             # Combi: the space solve sees this DHW plan's flux into the store.
             exo = _combi_dhw_exo(self.model, h, dhw_plan, dhw_draw_rates, tank_exo_kw)
@@ -5913,12 +5931,11 @@ class HeatPumpOptimizer:
                 warm_start,
                 h,
                 p_max,
-                dt,
-                prices,
                 init_base,
                 objective if exo is None else partial(objective, buffer_exo_kw=exo),
                 objective_batch if exo is None
                 else partial(objective_batch, buffer_exo_kw=exo),
+                *(() if arm == _BOTH and first is None else (arm, first)),
             )
 
         # The seam between the DHW LP stage above and the gradient space
@@ -5927,61 +5944,42 @@ class HeatPumpOptimizer:
         # begins (see _multi_start_minimize). No effect on any result.
         time.sleep(0.002)
 
-        optimal_space, status, best_score = solve_space(optimal_dhw, None)
-        optimal_space, optimal_dhw, status = self._co_optimize(
-            h,
-            space_power=optimal_space,
-            dhw_power=optimal_dhw,
-            status=status,
-            best_score=best_score,
-            solve_space=solve_space,
-            p_max=p_max,
-            planner=planner,
-            draw_rates=dhw_draw_rates,
-        )
-        optimal_space, optimal_dhw, status = _avoid_priced_switches(
-            self, h, planner, solve_space, objective, p_max,
-            (optimal_space, optimal_dhw, status),
-        )
-        optimal_space, optimal_dhw = _realize_joint(
-            self.config.clamp_planned_levels, optimal_space, optimal_dhw,
-            p_min, p_max,
-        )
-        # Received through the vector the adopted solve scored with, never a
-        # rebuilt one; the schedule and the achieved objective keep the level.
-        heat_space = optimal_space if self._space_avail is None else duty_legs.delivered_space(
-            optimal_space, optimal_dhw, self._space_avail, _duty_floor(self))
-
-        # Simulate with optimal schedule
-        published_end: list[ThermalState] = []
-        (
-            room_temps,
-            slab_temps,
-            upper_temps,
-            lower_temps,
-            dhw_temps,
-            buffer_temps,
-            wood_temps,
-        ) = self.model.simulate_trajectory_with_dhw(
-            initial_state=initial_state,
-            space_power_schedule=heat_space,
-            dhw_power_schedule=optimal_dhw,
-            weather=WeatherSeries.from_horizon(h),
-            step_hours=step_hours,
-            dt_hours=dt,
-            dhw_draw_rates=dhw_draw_rates,
-            valve_targets=h.valve_targets,
-            end_state=published_end,
-        )
-        # The achieved objective, for candidate comparison across valve
-        # schedules; in combi, at the hot-water flux of the published walk.
-        achieved_objective = float(objective(
-            optimal_space, optimal_dhw,
-            combi_dhw_net_series(
-                self.model, buffer_temps, optimal_dhw, dhw_draw_rates, outdoor_temps, h.humidity)
-            if self.model.params.dhw_store.combi else None,
-            self._space_avail,
-        ))
+        def arm_through(arm: str, first: list[Any] | None) -> SimpleNamespace:
+            """One descent arm through every stage call, the hot-water re-plans and the published walk."""
+            space_of = partial(solve_space, arm=arm)
+            space, status, best_score = space_of(optimal_dhw, None, first=first)
+            space, dhw, status = self._co_optimize(
+                h, space_power=space, dhw_power=optimal_dhw, status=status, best_score=best_score,
+                solve_space=space_of, p_max=p_max, planner=planner, draw_rates=dhw_draw_rates,
+            )
+            space, dhw, status = _avoid_priced_switches(
+                self, h, planner, space_of, objective, p_max, (space, dhw, status))
+            space, dhw = _realize_joint(self.config.clamp_planned_levels, space, dhw, p_min, p_max)
+            # Received through the vector the adopted solve scored with, never a
+            # rebuilt one; the schedule and the achieved objective keep the level.
+            heat = space if self._space_avail is None else duty_legs.delivered_space(
+                space, dhw, self._space_avail, _duty_floor(self))
+            end: list[ThermalState] = []
+            walk = self.model.simulate_trajectory_with_dhw(
+                initial_state=initial_state, space_power_schedule=heat, dhw_power_schedule=dhw,
+                weather=WeatherSeries.from_horizon(h), step_hours=step_hours, dt_hours=dt,
+                dhw_draw_rates=dhw_draw_rates, valve_targets=h.valve_targets, end_state=end,
+            )
+            # The achieved objective, for candidate comparison across valve
+            # schedules and descent arms; in combi, at the published walk's flux.
+            return SimpleNamespace(
+                space=space, dhw=dhw, status=status, heat=heat, walk=walk, end=end,
+                kept=(self._space_avail, self._dhw_requirement), objective_value=float(objective(
+                    space, dhw,
+                    combi_dhw_net_series(self.model, walk[5], dhw, dhw_draw_rates, outdoor_temps, h.humidity)
+                    if self.model.params.dhw_store.combi else None,
+                    self._space_avail,
+                )))
+
+        shipped = _lowest_arm(self, arm_through, h.branch_descents)
+        optimal_space, optimal_dhw, status, heat_space = shipped.space, shipped.dhw, shipped.status, shipped.heat
+        published_end, achieved_objective = shipped.end, shipped.objective_value
+        room_temps, slab_temps, upper_temps, lower_temps, dhw_temps, buffer_temps, wood_temps = shipped.walk
 
         # Baseline cost. The reference holds the comfort schedule, not the comfort the plan
         # delivered (#2255): the baseline must not move with the plan's start.
diff --git a/dev/audit/harnesses/r11_honest_starts_runs.py b/dev/audit/harnesses/r11_honest_starts_runs.py
index 13bb61c94f..ead07321ab 100644
--- a/dev/audit/harnesses/r11_honest_starts_runs.py
+++ b/dev/audit/harnesses/r11_honest_starts_runs.py
@@ -1,7 +1,7 @@
 """R11-OUTSIDE-HONEST-STARTS-RUNS: what the committed runs ship, measured on one tree.
 
     PYTHONPATH=tests/hastub:custom_components:tests \\
-        python3 dev/audit/harnesses/r11_honest_starts_runs.py fixtures|c1|descents|grid|defaults|gradient|stress|kernels|identity|stage|scan|gap
+        python3 dev/audit/harnesses/r11_honest_starts_runs.py fixtures|c1|descents|grid|defaults|gradient|stress|kernels|identity|stage|scan|gap|coopt
 
 Synthetic throughout; no private data. The finding is outside pull request
 3529 (Bankaifan), which has no finder harness; this one reproduces the pull
@@ -141,6 +141,15 @@ than 1e-4, with the largest excess. Null: the empty pair, whose three arms
 must ship one plan on every day; exits 1 on a null day that differs. The
 ``stage`` mode reads the same comparison per candidate-stage call.
 
+``coopt [install ...]`` (R11-SEAM-solver-coopt; outside pull request 3529,
+Bankaifan's): one ``optimize`` per ``scan`` day with both descents, and one
+on the -2 degC day with a smart_write valve on the 750 l store (the hold
+rung's install): per install and valve, the mean process CPU seconds per
+cycle and that times ``PI_FACTOR``, the ``_optimize_with_dhw`` calls per
+cycle and how many ran with ``branch_descents``. Run it with
+``OPENBLAS_NUM_THREADS=1`` on an otherwise idle core; on a tree without the
+flag every solve reads unbranched, which is the cost's null.
+
 ``gap`` (R11-DHW-CANDIDATE-STAGE carry 3, #3849 case 6): the ``descents``
 house made on/off (``clamp_planned_levels``) at a 0.53 kW floor, no duty
 switch, outdoor means -4 to 6 degC in 2 K steps, at a start price of 1.0
@@ -212,9 +221,10 @@ def c1() -> int:
         om._engaged = kept
 
 
-def _switch_solve(clamp: bool, p_min: float, pair, arm: str, phase: int, out_mean: float, cost: float = 0.3):
+def _switch_solve(clamp: bool, p_min: float, pair, arm: str, phase: int, out_mean: float, cost: float = 0.3,
+                  valve: str = "none"):
     params = ThermalParameters()
-    params.mixing_valve_mode, params.buffer_tank_volume = "none", 750.0
+    params.mixing_valve_mode, params.buffer_tank_volume = valve, 750.0
     params.min_electrical_power, params.max_electrical_power = p_min, 5.5
     params.dhw_enabled = True
     cfg = om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost)
@@ -223,7 +233,8 @@ def _switch_solve(clamp: bool, p_min: float, pair, arm: str, phase: int, out_mea
     kept, counts = om._relaxed_plans, []
 
     def plans(*args):
-        res, relaxed = kept(*args)
+        # An arm alone descends both and keeps one, never the solve's own arm switch.
+        res, relaxed = kept(*(args if arm == "both" else args[:6]))
         counts.append(len(relaxed))
         return res, {"operand": relaxed[:1], "unpriced": relaxed[-1:]}.get(arm, relaxed)
 
@@ -749,6 +760,43 @@ def scan() -> int:
     return 1 if null_bad else 0
 
 
+#: Raspberry-Pi-class seconds per host CPU second, the assumption D9-criteria.md states.
+PI_FACTOR = 5.0
+
+
+def coopt() -> int:
+    """CPU per cycle and the solves that branch (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)."""
+    from heatpump_optimizer import mixing_valve
+
+    real = om.HeatPumpOptimizer._optimize_with_dhw
+    names = sys.argv[2:] or ["duty-cycle", "modulating clamped"]
+    for name, clamp, p_min in (i for i in INSTALLS if i[0] in names):
+        for valve, days in (("none", SCAN_DAYS), (mixing_valve.MODE_SMART_WRITE, (-2.0,))):
+            calls, branched, spent = [], [], []
+
+            def counted(self, h, planner):
+                calls[-1] += 1
+                branched[-1] += bool(getattr(h, "branch_descents", False))
+                return real(self, h, planner)
+
+            om.HeatPumpOptimizer._optimize_with_dhw = counted
+            try:
+                for out_mean in days:
+                    calls.append(0)
+                    branched.append(0)
+                    start = time.process_time()
+                    _switch_solve(clamp, p_min, PAIR, "both", 30, out_mean, valve=valve)
+                    spent.append(time.process_time() - start)
+            finally:
+                om.HeatPumpOptimizer._optimize_with_dhw = real
+            mean = sum(spent) / len(spent)
+            print(f"{name} valve {valve}: {len(days)} cycle(s), mean CPU s per cycle {mean:.2f}"
+                  f" (x{PI_FACTOR:g} = {mean * PI_FACTOR:.1f} Pi s), largest {max(spent):.2f};"
+                  f" _optimize_with_dhw calls per cycle {sorted(set(calls))},"
+                  f" of them branched {sorted(set(branched))}", flush=True)
+    return 0
+
+
 GAP_FLOOR_KW, GAP_DAYS = 0.53, (-4.0, -2.0, 0.0, 2.0, 4.0, 6.0)
 
 
@@ -860,4 +908,4 @@ def kernels() -> int:
 if __name__ == "__main__":
     sys.exit({"fixtures": fixtures, "c1": c1, "descents": descents, "grid": grid, "defaults": defaults, "gradient": gradient,
               "stress": stress_cost, "kernels": kernels,
-              "identity": identity, "stage": stage, "scan": scan, "gap": gap}[sys.argv[1]]())
+              "identity": identity, "stage": stage, "scan": scan, "gap": gap, "coopt": coopt}[sys.argv[1]]())
diff --git a/dev/programme/delivery/4037.md b/dev/programme/delivery/4037.md
new file mode 100644
index 0000000000..91c8aac9b2
--- /dev/null
+++ b/dev/programme/delivery/4037.md
@@ -0,0 +1 @@
+- [#4037](https://github.com/tvofi/heatpump_optimizer/pull/4037) — **open**, solver: the co-optimisation seam (R11-SEAM-solver-coopt) (R11-SEAM-solver-coopt)
diff --git a/tests/features.py b/tests/features.py
index 1400b30f96..581213de4b 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -38855,8 +38855,8 @@ def _ss_run(dhw, warm=None, h=None, stub=_ss_stub):
         return _ss_opt._solve_space(
             np.asarray(dhw, dtype=float),
             None if warm is None else np.asarray(warm, dtype=float),
-            h if h is not None else _ss_h,
-            _ss_pmax, _ss_dt, _ss_prices, _ss_init, _ss_obj, _ss_batch,
+            _SsNS(**vars(h if h is not None else _ss_h), dt=_ss_dt, prices=_ss_prices),
+            _ss_pmax, _ss_init, _ss_obj, _ss_batch,
         )
     finally:
         _ss_mod._multi_start_minimize = _ss_real
@@ -98583,6 +98583,7 @@ def _dsp_solve(pair=(0.0, 0.0), off=(0.0, 0.0), *, pins=None, legionella_h=20.0,
     """One full ``optimize``; the planner builds, the published simulation's
     inputs and the objective closures are recorded beside the result."""
     opt = _dsp_opt(pair, off, unlatched=unlatched, **install)
+    opt._optimize_with_dhw = lambda h, planner, run=opt._optimize_with_dhw: run(_dhw_store_with(h, branch_descents=False), planner)
     seen = _DspNS(
         builds=[], sims=[], objectives=[], solves=[], solved=[], min_runs=[],
         energy=[None], vectors=[0], vectors_outside=[0], solving=[0], stages=[], opt=opt,
@@ -98590,7 +98591,6 @@ def _dsp_solve(pair=(0.0, 0.0), off=(0.0, 0.0), *, pins=None, legionella_h=20.0,
     real_build, real_stage = _DspPlanner._build_dhw_requirements, _dsp_om._commit_runs
     real_sim, real_objectives = opt.model.simulate_trajectory_with_dhw, opt._solve_objectives
     real_solve, real_min_run = opt._solve_space, _DspPlanner._apply_dhw_min_run
-
     real_energy, real_vector = opt._energy_cost_fn, _dsp_om._stop_availability
 
     def solve_space(*args):
@@ -99259,7 +99259,7 @@ _DSP_E_STARTS = {
 def _dsp_e_solve(seen, start):
     args = seen.solves[0]
     power, status, score = seen.opt._solve_space(_dsp_e_tank, start, *args[2:])
-    return power, status, score, float(args[7](start, _dsp_e_tank))
+    return power, status, score, float(args[5](start, _dsp_e_tank))
 
 
 _dsp_e_runs = {
diff --git a/tests/features_plan.py b/tests/features_plan.py
index d92821e24f..93adabe3a9 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -2352,4 +2352,185 @@ R.check(
     f"{len(_ret_previous.quarter_days_seen)} window {_RET_WINDOW}",
 )
 
+R.section("R11-SEAM-solver-coopt: a first solve publishes at most each descent arm alone")
+# Rests on outside pull request 3529 (Bankaifan's two descents). The stage
+# shipped the lower plan per stage call, and the hot-water re-plans after it
+# were handed that plan. So a solve could publish above one descent arm run
+# alone through every stage call. Where a stop is priced and no pin or
+# throttled cap can re-solve after it, the first solve runs each arm through
+# every call and ships the lowest. The house is the finder's
+# (dev/audit/harnesses/r11_honest_starts_runs.py, scan mode, price phase 30).
+# At -2 degC the duty-cycle install published 0.06 above its operand arm on
+# all four kernel classes the design measured.
+import heatpump_optimizer.optimizer as _sco_om  # noqa: E402
+
+_SCO_PAIR, _SCO_OFF, _SCO_STEPS = (1.0, 0.0), (501.0, 0.0), np.arange(96)
+_sco_real_plans, _sco_real_better = _sco_om._relaxed_plans, _sco_om._better_objective
+_sco_real_owd = _sco_om.HeatPumpOptimizer._optimize_with_dhw
+_sco_real_caps = _sco_om.HeatPumpOptimizer._build_space_power_caps
+
+
+def _sco_solve(clamp=False, pair=_SCO_PAIR, cost=0.3, valve="none", pins=None):
+    """The scan's house at -2 degC: the optimizer and its published result."""
+    params = _sco_om.ThermalParameters()
+    params.mixing_valve_mode, params.buffer_tank_volume = valve, 750.0
+    params.min_electrical_power, params.max_electrical_power, params.dhw_enabled = 1.5, 5.5, True
+    cfg = _sco_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost)
+    cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = pair, _SCO_OFF
+    opt = _sco_om.HeatPumpOptimizer(_sco_om.ThermalModel(params), cfg)
+    outdoor = -2.0 + 3.0 * np.sin(2 * np.pi * (_SCO_STEPS - 50) / 96.0)
+    return opt, opt.optimize(inputs=solve_inputs(
+        initial_state=_sco_om.ThermalState(
+            room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
+            slab_temperature=21.0, outdoor_temperature=float(outdoor[0]), buffer_tank_temperature=30.0,
+            dhw_temperature=45.0, dhw_hours_since_legionella=20.0),
+        prices=1.3 + 0.9 * np.sin(2 * np.pi * (_SCO_STEPS - 30) / 96.0), outdoor_temps=outdoor,
+        start_time=datetime(2026, 1, 10, tzinfo=timezone.utc), dhw_pins=pins))
+
+
+def _sco_arm(arm):
+    """``arm`` alone, or both: each one descends both and keeps one, never the
+    production arm switch, so a mutant of that switch moves one side only.
+    Returns the solve, each stage call's (starts, arm, plans, result), and the score
+    of each arm ranked against its incumbent."""
+    calls, scored = [], []
+
+    def plans(*args):
+        res, relaxed = _sco_real_plans(*(args if arm == "both" else args[:6]))
+        calls.append((len(args[4]), args[6] if len(args) > 6 else "both", len(relaxed), res is not None))
+        return res, {"operand": relaxed[:1], "unpriced": relaxed[-1:]}.get(arm, relaxed)
+
+    def better(left, right):
+        scored.append(float(right.objective_value))
+        return _sco_real_better(left, right)
+
+    _sco_om._relaxed_plans, _sco_om._better_objective = plans, better
+    try:
+        return _sco_solve(), calls, scored
+    finally:
+        _sco_om._relaxed_plans, _sco_om._better_objective = _sco_real_plans, _sco_real_better
+
+
+def _sco_same(a, b):
+    return (a is None and b is None) or (a is not None and b is not None and np.array_equal(a, b))
+
+
+_sco = {arm: _sco_arm(arm) for arm in ("both", "operand", "unpriced")}
+_sco_of = {arm: float(got[0][1].objective_value) for arm, got in _sco.items()}
+_sco_win = min(("operand", "unpriced"), key=_sco_of.get)
+R.check(
+    "a first solve with a stop priced publishes at most each descent arm run alone "
+    "through every stage call (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)",
+    _sco_of["both"] <= min(_sco_of["operand"], _sco_of["unpriced"]) + 1e-9,
+    f"{_sco_of}",
+)
+_sco_both_opt, _sco_calls, _sco_scored = _sco["both"][0][0], _sco["both"][1], _sco["both"][2]
+R.check(
+    "the branched solve scores the operand and the unpriced arm exactly as each runs alone, "
+    "descends once from the first call's starts, one descent and its result per single-arm stage call, "
+    "and ships the winning arm's availability and hot-water requirement (R11-SEAM-solver-coopt)",
+    _sco_scored == [_sco_of["operand"], _sco_of["unpriced"]]
+    and sum(n > 2 for n, *_ in _sco_calls) == 1
+    and all(plans == (2 if arm == "both" else 1) and res for _, arm, plans, res in _sco_calls)
+    and {arm for _, arm, *_ in _sco_calls} == {"both", "operand", "unpriced"}
+    and _sco_same(_sco_both_opt._space_avail, _sco[_sco_win][0][0]._space_avail)
+    and _sco_same(_sco_both_opt._dhw_requirement, _sco[_sco_win][0][0]._dhw_requirement),
+    f"scored {_sco_scored} arms {_sco_of} calls {_sco_calls} winner {_sco_win}",
+)
+
+# ``_lowest_arm`` alone, with a ``through`` that records the state each arm
+# starts from and leaves its own.
+_sco_lo_opt = SimpleNamespace(_space_avail="entry avail", _dhw_requirement="entry requirement")
+_sco_lo_seen = []
+
+
+def _sco_lo_through(arm, first):
+    _sco_lo_seen.append((arm, _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement))
+    if first is not None and not first:
+        first.append("the both arm's first stage call")
+    _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement = f"avail {arm}", f"requirement {arm}"
+    return SimpleNamespace(objective_value={"both": 3.0, "operand": 1.0, "unpriced": 2.0}[arm], arm=arm,
+                           kept=(f"avail {arm}", f"requirement {arm}"))
+
+
+_sco_lo = getattr(_sco_om, "_lowest_arm", None)
+_sco_lo_branched = _sco_lo and _sco_lo(_sco_lo_opt, _sco_lo_through, True)
+_sco_lo_state = (_sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement)
+_sco_lo_entries = list(_sco_lo_seen)
+_sco_lo_seen.clear()
+_sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement = "entry avail", "entry requirement"
+_sco_lo_plain = _sco_lo and _sco_lo(_sco_lo_opt, _sco_lo_through, False)
+R.check(
+    "each descent arm starts from the solve's entry availability and requirement, the lowest "
+    "ships with its own, and an unbranched solve runs the both arm alone (R11-SEAM-solver-coopt)",
+    _sco_lo is not None
+    and [a for a, *_ in _sco_lo_entries] == ["both", "operand", "unpriced"]
+    and all(entry[1:] == ("entry avail", "entry requirement") for entry in _sco_lo_entries)
+    and _sco_lo_branched.arm == "operand" and _sco_lo_state == ("avail operand", "requirement operand")
+    and [a for a, *_ in _sco_lo_seen] == ["both"] and _sco_lo_plain.arm == "both",
+    f"{_sco_lo_entries} {_sco_lo_state} {_sco_lo_seen}",
+)
+_sco_flags = []
+
+
+def _sco_flagged(self, h, planner):
+    _sco_flags.append(getattr(h, "branch_descents", None))
+    return _sco_real_owd(self, h, planner)
+
+
+def _sco_unbranched(self, h, planner):
+    """``_optimize_with_dhw`` as a solve that never branches over the arms."""
+    return _sco_real_owd(self, _hdr_with(h, branch_descents=False) if hasattr(h, "branch_descents") else h, planner)
+
+
+def _sco_with(owd, throttled=False, **kw):
+    _sco_om.HeatPumpOptimizer._optimize_with_dhw = owd
+    if throttled:
+        _sco_om.HeatPumpOptimizer._build_space_power_caps = lambda self, n, *a: (True, np.full(n, 5.5), None)
+    try:
+        return _sco_solve(**kw)[1]
+    finally:
+        _sco_om.HeatPumpOptimizer._optimize_with_dhw = _sco_real_owd
+        _sco_om.HeatPumpOptimizer._build_space_power_caps = _sco_real_caps
+
+
+# Running every arm from the same first stage call must not publish above the
+# solve that never branches. An arm set without the both arm did, by 0.1152 on
+# the modulating clamped install at -2 degC (the design's fix2).
+_sco_mod_branched = _sco_with(_sco_flagged, clamp=True)
+_sco_mod_today = _sco_with(_sco_unbranched, clamp=True)
+R.check(
+    "a branched first solve publishes at most the same solve unbranched, and only the first "
+    "solve branches (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)",
+    float(_sco_mod_branched.objective_value) <= float(_sco_mod_today.objective_value) + 1e-9
+    and _sco_flags[:1] == [True] and not any(_sco_flags[1:]),
+    f"{_sco_mod_branched.objective_value} {_sco_mod_today.objective_value} {_sco_flags}",
+)
+# The flag's off side. A manual pin, a throttled cap, an unpriced stop or an
+# unpriced start leaves every solve on today's path, bit for bit. A smart_write
+# valve on the store throttles, so its first solve, its hold candidate and its
+# cap repair all stay there.
+_sco_off = {}
+for _sco_cell, _sco_kw in (
+    ("pinned", {"pins": np.r_[np.zeros(4), np.full(92, np.nan)]}),
+    ("throttled", {"throttled": True}),
+    ("no stop", {"pair": (0.0, 0.0)}),
+    ("no start", {"cost": 0.0}),
+    ("store", {"valve": "smart_write"}),
+):
+    _sco_flags.clear()
+    _sco_on = _sco_with(_sco_flagged, **_sco_kw)
+    _sco_plain = _sco_with(_sco_unbranched, **_sco_kw)
+    _sco_off[_sco_cell] = (list(_sco_flags), _sco_on.power_schedule == _sco_plain.power_schedule
+                           and _sco_on.dhw_power_schedule == _sco_plain.dhw_power_schedule
+                           and _sco_on.objective_value == _sco_plain.objective_value
+                           and _sco_on.status == _sco_plain.status)
+R.check(
+    "no solve branches over the descent arms under a manual pin, a throttled cap, no priced "
+    "stop or no priced start, and each ships today's plan bit for bit (R11-SEAM-solver-coopt)",
+    all(flags and not any(flags) and same for flags, same in _sco_off.values())
+    and len(_sco_off["store"][0]) >= 2,
+    f"{_sco_off}",
+)
+
 sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.BOOLOP.ceeaf644.json b/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.BOOLOP.ceeaf644.json
new file mode 100644
index 0000000000..f07ec0079b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.BOOLOP.ceeaf644.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_schedule.py:weekdays_before_steps BOOLOP ceeaf644",
+  "killed_by": "tests/features.py",
+  "old": "    if weekly_windows is None and day_windows is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if weekly_windows is None or day_windows is None:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.GUARD_OFF.ceeaf644.json b/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.GUARD_OFF.ceeaf644.json
new file mode 100644
index 0000000000..4edcd97edb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_schedule.py/weekdays_before_steps.GUARD_OFF.ceeaf644.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_schedule.py:weekdays_before_steps GUARD_OFF ceeaf644",
+  "killed_by": "tests/features.py",
+  "old": "    if weekly_windows is None and day_windows is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.solve_space.BOOLOP.c568936a.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.solve_space.BOOLOP.c568936a.json
new file mode 100644
index 0000000000..f2b1fe0bbc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.solve_space.BOOLOP.c568936a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_with_dhw.solve_space BOOLOP c568936a",
+  "killed_by": "tests/features_plan.py",
+  "old": "                *(() if arm == _BOTH and first is None else (arm, first)),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`*(() if arm == _BOTH or first is None else (arm, first)),`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.48a96de1.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.48a96de1.json
new file mode 100644
index 0000000000..35a9d221e8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.48a96de1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._solve_space GUARD_OFF 48a96de1",
+  "killed_by": "tests/features_plan.py",
+  "old": "                if first is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.bbd716b6.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.bbd716b6.json
new file mode 100644
index 0000000000..d8039655f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.bbd716b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._solve_space GUARD_OFF bbd716b6",
+  "killed_by": "tests/features_plan.py",
+  "old": "            if first:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.BOOLOP.5fdb76f3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.BOOLOP.5fdb76f3.json
deleted file mode 100644
index 6fcf17dc75..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.BOOLOP.5fdb76f3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize BOOLOP 5fdb76f3",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "        if power_caps is not None and throttling:",
-  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if power_caps is not None or throttling:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.5fdb76f3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.5fdb76f3.json
deleted file mode 100644
index d0ab60f390..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.5fdb76f3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 5fdb76f3",
-  "killed_by": "tests/features.py",
-  "old": "        if power_caps is not None and throttling:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.7596752b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.7596752b.json
new file mode 100644
index 0000000000..29fa392dbf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.7596752b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 7596752b",
+  "killed_by": "tests/features.py",
+  "old": "        if repairs_caps and power_caps is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_first_solve_branches.CMP_BOUND.dee3af5e.json b/tests/mutation_ledger/killed_by/optimizer.py/_first_solve_branches.CMP_BOUND.dee3af5e.json
new file mode 100644
index 0000000000..7e4b583c9f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_first_solve_branches.CMP_BOUND.dee3af5e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_first_solve_branches CMP_BOUND dee3af5e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return (opt.config.start_price > 0 and _priced_stops(opt) is not None and space_pins is None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return (opt.config.start_price >= 0 and _priced_stops(opt) is not None and space_pins is None`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_lowest_arm.RETURN_DEL.a7ecc46b.json b/tests/mutation_ledger/killed_by/optimizer.py/_lowest_arm.RETURN_DEL.a7ecc46b.json
new file mode 100644
index 0000000000..04c92440a9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_lowest_arm.RETURN_DEL.a7ecc46b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_lowest_arm RETURN_DEL a7ecc46b",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return shipped",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.088effa8.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.088effa8.json
new file mode 100644
index 0000000000..bafa74e790
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.088effa8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans BOOLOP 088effa8",
+  "killed_by": "tests/features.py",
+  "old": "    priced = opt.config.start_price > 0 and _priced_stops(opt) is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`priced = opt.config.start_price > 0 or _priced_stops(opt) is not None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.349c2f6c.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.349c2f6c.json
new file mode 100644
index 0000000000..a9779acec1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.349c2f6c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans BOOLOP 349c2f6c",
+  "killed_by": "tests/features.py",
+  "old": "    if arm != _OPERAND and priced:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if arm != _OPERAND or priced:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.8a6228d6.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.8a6228d6.json
deleted file mode 100644
index e519a6e949..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.BOOLOP.8a6228d6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans BOOLOP 8a6228d6",
-  "killed_by": "tests/features.py",
-  "old": "    if opt.config.start_price > 0 and _priced_stops(opt) is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if opt.config.start_price > 0 or _priced_stops(opt) is not None:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.0d5ce844.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.0d5ce844.json
deleted file mode 100644
index 1092beacb8..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.0d5ce844.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans CLAMP_DROP 0d5ce844",
-  "killed_by": "tests/features.py",
-  "old": "    plans = [np.clip(res.x, 0.0, headroom)]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`plans = [(res.x)]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.66353a77.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.66353a77.json
new file mode 100644
index 0000000000..613e37e94e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CLAMP_DROP.66353a77.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans CLAMP_DROP 66353a77",
+  "killed_by": "tests/features.py",
+  "old": "        plans.append(np.clip(res.x, 0.0, headroom))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`plans.append((res.x))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.088effa8.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.088effa8.json
new file mode 100644
index 0000000000..797a968d61
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.088effa8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans CMP_BOUND 088effa8",
+  "killed_by": "tests/features.py",
+  "old": "    priced = opt.config.start_price > 0 and _priced_stops(opt) is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`priced = opt.config.start_price >= 0 and _priced_stops(opt) is not None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.8a6228d6.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.8a6228d6.json
deleted file mode 100644
index 65bbbc0af9..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.CMP_BOUND.8a6228d6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans CMP_BOUND 8a6228d6",
-  "killed_by": "tests/features.py",
-  "old": "    if opt.config.start_price > 0 and _priced_stops(opt) is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if opt.config.start_price >= 0 and _priced_stops(opt) is not None:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.8a6228d6.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.349c2f6c.json
similarity index 63%
rename from tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.8a6228d6.json
rename to tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.349c2f6c.json
index e7ac9d97ee..dc8162bc65 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.8a6228d6.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.349c2f6c.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans GUARD_OFF 8a6228d6",
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans GUARD_OFF 349c2f6c",
   "killed_by": "tests/features.py",
-  "old": "    if opt.config.start_price > 0 and _priced_stops(opt) is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "old": "    if arm != _OPERAND and priced:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
 }
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.fd1f2d1f.json b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.fd1f2d1f.json
new file mode 100644
index 0000000000..819ee82ec0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_relaxed_plans.GUARD_OFF.fd1f2d1f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans GUARD_OFF fd1f2d1f",
+  "killed_by": "tests/plan_view.py",
+  "old": "    if arm != _UNPRICED or not priced:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 149a624be9..0f187a3900 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 17053,
+ "class_excess_loc": 17043,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,9 +16,9 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21803,
+ "module_excess_loc": 21801,
  "name_kept_members": 38,
- "recorded_at": "e7c66fb4a447acfc5a30405da855cdcd5f467611",
+ "recorded_at": "95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc",
  "seam_cut_total": 414,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
