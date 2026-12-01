# Review packet #3998
head: cb1c70c96c0a3e6ed972da56aa5325e42c21a020
base: 32a92978692f931f667b72da2dc6b2932ec2a75f

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=142560807316 neutral
arch-score / arch-score id=142560119155 success
arm id=142558719636 skipped
budget-raise-gate / budget-raise-gate id=142560118467 failure
cancel-superseded id=142558744182 success
codeql id=142560120036 skipped
codeql / Analyze (actions) id=142560119171 success
codeql / Analyze (javascript-typescript) id=142560119060 success
codeql / Analyze (python) id=142560119334 in_progress
governance id=142560120460 skipped
governance / env-matrix id=142560118715 in_progress
governance / instrument-self-tests id=142560118693 in_progress
governance / policy-docs id=142560118577 in_progress
governance / record id=142560121046 skipped
governance / wave-script id=142560118753 success
hassfest id=142560119819 skipped
hassfest / hassfest id=142560118671 success
kernel-points id=142560121620 skipped
prelude id=142558744778 success
tests id=142560120020 skipped
tests / arch-instrument id=142560779518 queued
tests / briefs id=142560119069 in_progress
tests / browser id=142560779462 in_progress
tests / closure-scope id=142560119275 success
tests / closures id=142560779593 queued
tests / coverage id=142560779403 queued
tests / fast (3.14, 1/4) id=142560779473 in_progress
tests / fast (3.14, 2/4) id=142560779504 in_progress
tests / fast (3.14, 3/4) id=142560779497 queued
tests / fast (3.14, 4/4) id=142560779521 in_progress
tests / mutation id=142560118945 failure
tests / mutation-pins (1) id=142560724757 in_progress
tests / mutation-pins (2) id=142560725269 in_progress
tests / mutation-pins (3) id=142560724631 in_progress
tests / mutation-pins (4) id=142560724625 in_progress
tests / mutation-pins (5) id=142560724604 queued
tests / nightly-ha id=142560782075 skipped
tests / nightly-status id=142560118913 success
tests / replay id=142560782728 skipped
tests / typing id=142560779370 in_progress
validate id=142560120172 skipped
validate / validate-hacs id=142560118531 success

## Refusals
red-unanswered: concluded red check `budget-raise-gate / budget-raise-gate` is not named in ## Red checks
red-unanswered: concluded red check `tests / mutation` is not named in ## Red checks
introduced-red: unreadable: head governance / instrument-self-tests job 142560118693: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
none

## carry_audit at the head
NOTE body item a19590f6: dismissed:ruled and applied in this diff
NOTE body item 3c3a001e: dismissed:inside bound
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified NULL CONTROL: none differs from full on 7 press arm(s); |C(120x1, none)| 0.0496 vs bound 0.0052: SEES
             no segment of this names a program this check knows
  unverified BOUND press_10x1_production: C +0.0049, equal to press_10x1_basecap: UNCHANGED
             no segment of this names a program this check knows
  unverified BOUND press_30x1_production: C +0.0079, equal to press_30x1_basecap: UNCHANGED
             no segment of this names a program this check knows
  unverified BOUND press_60x1_production: |C -0.0013| vs 0.0052: PASS
             no segment of this names a program this check knows
  unverified BOUND press_120x1_production: |C -0.0026| vs 0.0052: PASS
             no segment of this names a program this check knows
  unverified BOUND press_10x4_production: |C -0.0031| vs 0.0052: PASS
             no segment of this names a program this check knows
  unverified BOUND press_240x1_production: |C -0.0004| vs 0.0052: PASS
             no segment of this names a program this check knows
  unverified BOUND press_480x1_production: |C -0.0024| vs 0.0052: PASS
             no segment of this names a program this check knows
  unverified PERTURBATION press_240x1_none: |C +0.0548| vs 0.0052: FAIL (seen)
             no segment of this names a program this check knows
  unverified BASECAP press_240x1_basecap: C -0.0012, equal to press_240x1_full (informational, ungated)
             no segment of this names a program this check knows
  ok         PYTHONPATH=tests/hastub:tests:custom_components python3 -u dev/audit/harnesses/boost_press_tail_walk.py
             `dev/audit/harnesses/boost_press_tail_walk.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/boost_duration.py
             `tests/boost_duration.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/block_duty.py
             `tests/block_duty.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card.mjs
             `tests/plan_view.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         node tests/card_drift.mjs f2d001c5ba
             `tests/card_drift.mjs` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 dev/audit/harnesses/boost_duration_mutants.py
             `dev/audit/harnesses/boost_duration_mutants.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/boost_drift_replay.py
             `tests/boost_drift_replay.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"
             `tests/closure.py` is in the tree at this head
  ok         tests/run.sh
             `tests/run.sh` is in the tree at this head

FIGURES: 12 resolved, 10 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.0140dbcd.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.0140dbcd.json
deleted file mode 100644
index a8042da6ca..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.0140dbcd.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.expire GUARD_OFF 0140dbcd",
-  "killed_by": "tests/boost_drift_replay.py",
-  "old": "                if channel == CHANNEL_SPACE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 82d1f47f20c0557f6898f843960eaa64bb20cbfd: GUARD_OFF (`if False:`) took tests/boost_drift_replay.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.2e90085b.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.2e90085b.json
deleted file mode 100644
index 6b50d9abf6..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.2e90085b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.expire GUARD_OFF 2e90085b",
-  "killed_by": "tests/features.py",
-  "old": "            if utc_elapsed_seconds(end, now) <= 0:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 90335cbd6ee6a0e4423cd1effc2c8c962e2ac0a0: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.733ed875.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.733ed875.json
deleted file mode 100644
index be6cc16b7b..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.733ed875.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.expire GUARD_OFF 733ed875",
-  "killed_by": "tests/features.py",
-  "old": "            elif utc_elapsed_seconds(end, now) > _MAX_LEAD.total_seconds():",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 90335cbd6ee6a0e4423cd1effc2c8c962e2ac0a0: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/interval_boosted.CMP_BOUND.a7932f63.json b/tests/mutation_ledger/killed_by/boost.py/interval_boosted.CMP_BOUND.a7932f63.json
deleted file mode 100644
index 6c1606beb2..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/interval_boosted.CMP_BOUND.a7932f63.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:interval_boosted CMP_BOUND a7932f63",
-  "killed_by": "tests/boost_drift_replay.py",
-  "old": "    return utc_elapsed_seconds(utc_shift(end, -_MAX_LEAD), now) < 0",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 82d1f47f20c0557f6898f843960eaa64bb20cbfd: CMP_BOUND (`return utc_elapsed_seconds(utc_shift(end, -_MAX_LEAD), now) <= 0`) took tests/boost_drift_replay.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/settle_tail.GUARD_OFF.83178048.json b/tests/mutation_ledger/killed_by/boost.py/settle_tail.GUARD_OFF.83178048.json
deleted file mode 100644
index cd148aeceb..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/settle_tail.GUARD_OFF.83178048.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:settle_tail GUARD_OFF 83178048",
-  "killed_by": "tests/features.py",
-  "old": "    if boosted is None or boosted >= _BOOST_WINDOW:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch._press.GUARD_OFF.6c64616d.json b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch._press.GUARD_OFF.6c64616d.json
deleted file mode 100644
index bceb89946d..0000000000
--- a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch._press.GUARD_OFF.6c64616d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/switch.py:TimedDutySwitch._press GUARD_OFF 6c64616d",
-  "killed_by": "tests/block_duty.py",
-  "old": "        if self._block:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.9443f0ad.json b/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.9443f0ad.json
deleted file mode 100644
index 2b75316b98..0000000000
--- a/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.9443f0ad.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:<module> CLAMP_DROP 9443f0ad",
-  "old": "_MAX_LEAD = timedelta(hours=max(BOOST_HOURS, BLOCK_HOURS))",
-  "reason": "Equivalent (CLAMP_DROP, max dropped to its first argument). BOOST_HOURS and BLOCK_HOURS are both 2, so max(BOOST_HOURS, BLOCK_HOURS) is BOOST_HOURS. The mutant `_MAX_LEAD = timedelta(hours=(BOOST_HOURS))` is the same two hours. tests/block_duty.py asserts both constants and `_MAX_LEAD` are two hours.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.fb79e093.json b/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.fb79e093.json
new file mode 100644
index 0000000000..5274dbf94f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.fb79e093.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:<module> CLAMP_DROP fb79e093",
+  "old": "_MAX_LEAD = max(BOOST_MAX, _BLOCK_LEAD)",
+  "reason": "Equivalent (CLAMP_DROP, max dropped to its first argument). BOOST_MAX is eight hours (const.BOOST_MAX_HOURS) and _BLOCK_LEAD two (BLOCK_HOURS), so max(BOOST_MAX, _BLOCK_LEAD) is BOOST_MAX and the mutant `_MAX_LEAD = (BOOST_MAX)` is the same eight hours. Re-triaged by hand for R11-OWNER-BOOST-DURATION, replacing 9443f0ad, whose equivalence held because both constants were two hours. tests/block_duty.py asserts _MAX_LEAD == BOOST_MAX == 8 h and _BLOCK_LEAD == 2 h, so a BOOST_MAX below BLOCK_HOURS fails there before this triage can mislead.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/BoostState.expire.CMP_BOUND.2e90085b.json b/tests/mutation_ledger/survivor_triage/boost.py/BoostState.expire.CMP_BOUND.2e90085b.json
deleted file mode 100644
index efd94d086f..0000000000
--- a/tests/mutation_ledger/survivor_triage/boost.py/BoostState.expire.CMP_BOUND.2e90085b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.expire CMP_BOUND 2e90085b",
-  "old": "            if utc_elapsed_seconds(end, now) <= 0:",
-  "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --drain` against 0c298f6b542e6efa4c93941700b3a23b859f3f9a: CMP_BOUND (`if utc_elapsed_seconds(end, now) < 0:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
-  "verdict": "gap"
-}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/BoostState.extend.CMP_BOUND.fff63982.json b/tests/mutation_ledger/survivor_triage/boost.py/BoostState.extend.CMP_BOUND.fff63982.json
new file mode 100644
index 0000000000..c785470e28
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/boost.py/BoostState.extend.CMP_BOUND.fff63982.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.extend CMP_BOUND fff63982",
+  "old": "        if utc_elapsed_seconds(until, cap) > 0:",
+  "reason": "Equivalent (CMP_BOUND, `> 0` to `>= 0`). R11-OWNER-BOOST-DURATION, triaged by hand. The arms differ only when the extended end and the cap are the same instant; the mutant's arm then assigns `until = cap`, the value until already holds, so the end and the length set after it are the same either way. tests/boost_duration.py's cap check (an extension past BOOST_MAX lands on start + 8 h) kills the GUARD_OFF mutant on this line.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/interval_boosted.RETURN_DEL.a7932f63.json b/tests/mutation_ledger/survivor_triage/boost.py/interval_boosted.RETURN_DEL.a7932f63.json
deleted file mode 100644
index 352707eccf..0000000000
--- a/tests/mutation_ledger/survivor_triage/boost.py/interval_boosted.RETURN_DEL.a7932f63.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:interval_boosted RETURN_DEL a7932f63",
-  "old": "    return utc_elapsed_seconds(utc_shift(end, -_MAX_LEAD), now) < 0",
-  "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 82d1f47f20c0557f6898f843960eaa64bb20cbfd: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
-  "verdict": "gap"
-}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.83178048.json b/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.83178048.json
deleted file mode 100644
index 0f46ede629..0000000000
--- a/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.83178048.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:settle_tail CMP_BOUND 83178048",
-  "old": "    if boosted is None or boosted >= _BOOST_WINDOW:",
-  "reason": "Equivalent (CMP_BOUND, `>=` to `>`). Survival measured by `mutation_table.py --pin-killed --base origin/main` at c90588dcf4. The arms differ only when boosted equals _BOOST_WINDOW. The mutant then falls through to the formula, max(_SETTLE_FLOOR, SPACE_SETTLE_TAIL + _SETTLE_TAU * log(boosted / _BOOST_WINDOW)). boosted / _BOOST_WINDOW is exactly 1.0 for equal timedeltas and math.log(1.0) is exactly 0.0, so the formula returns SPACE_SETTLE_TAIL, the value the guard returns. Measured: settle_tail's formula arm at a 2 h sum equals the 12 h tail, compared with ==.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.f5107a57.json b/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.f5107a57.json
new file mode 100644
index 0000000000..b24a6b8ff2
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.f5107a57.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:settle_tail CMP_BOUND f5107a57",
+  "old": "    if boosted is None or boosted >= BOOST_MAX:",
+  "reason": "Equivalent (CMP_BOUND, `>=` to `>`). The arms differ only when boosted equals BOOST_MAX; the mutant then falls through to max(_SETTLE_FLOOR, SPACE_SETTLE_TAIL + _SETTLE_TAU * log(BOOST_MAX / _BOOST_WINDOW)), the formula the cap _SETTLE_CAP (const.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS) is derived from. Measured for R11-OWNER-BOOST-DURATION: the formula arm at an eight-hour sum and _SETTLE_CAP are both 20:19:03.958200, compared with == (True). Replaces 83178048, the same reasoning at the two-hour window the guard capped before remedy A.",
+  "verdict": "equivalent"
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/README.md b/README.md
index fe6d779d46..3f2db35807 100644
--- a/README.md
+++ b/README.md
@@ -715,8 +715,8 @@ Heating Schedule, DHW Setpoint Advisor and Plan DHW Heating (next 24 h).
 | Optimizer Active | switch | Turns the optimizer on and off |
 | Away | switch | Turns the away setback on and off |
 | Away Expected Return | datetime | When you expect to be back; the recovery heat is bought before it |
-| DHW Boost | switch | Maximum hot water heat for two hours |
-| Boost Space Heating | switch | Maximum space heat for two hours |
+| DHW Boost | switch | Maximum hot water heat, two hours from the switch or the length chosen on the card |
+| Boost Space Heating | switch | Maximum space heat, two hours from the switch or the length chosen on the card |
 | Block DHW | switch | Holds hot water heating at zero for two hours |
 | Block Space Heating | switch | Holds space heating at zero for two hours |
 | External Heat Block Override | switch | Lets the plan heat while external heat is detected |
@@ -731,14 +731,20 @@ recovery heat in the cheapest hours before it. Both are also driven by the
 `set_away` service.
 
 **DHW Boost** and **Boost Space Heating** each apply maximum heat on that
-channel for two hours: the planner's DHW ceiling, or nameplate space heat with
-the comfort ceiling and full curve displace. They expire on their own and do
-not switch the optimizer into the global boost mode. Without hot water
+channel: the planner's DHW ceiling, or nameplate space heat with the comfort
+ceiling and full curve displace. Turned on from the switch, a boost lasts two
+hours; the dashboard card's boost row starts one of 2, 4, 6 or 8 hours, adds an
+hour to a running one or stops it, through the `set_boost` service (15 minutes
+to 8 hours, never more than 8 hours from the boost's start). While on, each
+switch publishes `started_at`, `finishes_at` and `duration`. They expire on
+their own and do not switch the optimizer into the global boost mode. A space
+boost pauses the house learners for a settling tail after it ends: 12 hours
+after a two-hour boost, less after a shorter one, and up to about 20 hours
+after one of eight hours. Without hot water
 configured, DHW Boost and Block DHW are unavailable and disabled by default,
 and apply no heat.
 
-**Block DHW** and **Block Space Heating** are the opposite, for the same two
-hours: the blocked duty is held at zero and the pump arbiter drops it. The
+**Block DHW** and **Block Space Heating** are the opposite, for two hours: the blocked duty is held at zero and the pump arbiter drops it. The
 later press wins when a block and a boost share a channel. A safety floor
 releases the block and the switch says why: an anti-legionella cycle that is
 due or a disinfection hold, the tank at its minimum inside a demand window,
@@ -794,7 +800,7 @@ that deliver them.
 
 ## Services
 
-15 services are registered under the `heatpump_optimizer` domain. Field-level
+16 services are registered under the `heatpump_optimizer` domain. Field-level
 detail for each — including all 31 fields of `set_thermal_parameters` — is in
 [docs/configuration.md](./docs/configuration.md). Worked automation examples — an
 EV charger following the Cost Power Headroom sensor, mode switching on price — are in
@@ -805,6 +811,7 @@ EV charger following the Cost Power Headroom sensor, mode switching on price —
 | `run_optimization` | Fetch prices and weather and re-solve the 24 h plan now | — |
 | `set_away` | Turn the Plan-page away override on or off, and optionally set or clear the expected return | — |
 | `set_mode` | Set the operating mode: auto, comfort, economy, boost or off | — |
+| `set_boost` | Start a hot-water or space-heating boost of a chosen length (15 minutes to 8 hours), add time to the running one, or stop it; optionally for one heat pump | — |
 | `set_thermal_parameters` | Tune the thermal model directly at runtime | — |
 | `simulate_plan` | Price a hypothetical comfort choice against the current forecast without disturbing operation. Rate-limited, so rapid repeats return the previous answer | Always |
 | `apply_schedule` | Write an edited heating and hot-water schedule into your configuration and reload the entry | Optional |
diff --git a/custom_components/heatpump_optimizer/boost.py b/custom_components/heatpump_optimizer/boost.py
index c0c6139532..59bbde0a1c 100644
--- a/custom_components/heatpump_optimizer/boost.py
+++ b/custom_components/heatpump_optimizer/boost.py
@@ -1,8 +1,10 @@
 """Timed boost and block overlays for hot water and space heating.
 
-Each channel is a two-hour maximum-heat overlay on the live action, or a
-two-hour block that zeroes that duty. Space boost matches the global boost
-mode (nameplate electrical power, the comfort ceiling, full ECL displace).
+Each channel is a maximum-heat overlay on the live action for the length
+the user chose (two hours from the switch, 15 min to eight hours from the
+``set_boost`` service), or a two-hour block that zeroes that duty. Space
+boost matches the global boost mode (nameplate electrical power, the comfort
+ceiling, full ECL displace).
 DHW boost matches the planner's own hot-water ceiling (80 % of nameplate).
 The channels are independent: one does not rewrite the other, and neither
 stomps comfort or economy the way selecting the global boost mode does. A
@@ -30,7 +32,9 @@ from homeassistant.util import dt as dt_util
 from . import away as away_mode
 from .drift import utc_elapsed_seconds, utc_shift
 from .const import (
+    BOOST_MAX_HOURS,
     BOOST_SPACE_SETTLE_TAIL_HOURS,
+    BOOST_SPACE_SETTLE_TAIL_MAX_HOURS,
     DOMAIN,
     ECONOMY_ABSOLUTE_FLOOR,
     HOUSE_LOSS_MAX_SAMPLE_HOURS,
@@ -43,11 +47,16 @@ from .entity import has_hot_water
 from .payload import CurrentAction, REASON_BOOST, REASON_LEGIONELLA
 
 BOOST_STORE_VERSION = 1
+#: The switch's boost length, and the length of a boost stored without one.
 BOOST_HOURS = 2
-#: A block is the opposite of a boost: the same two hours, the duty zeroed.
+#: The bounds of a chosen length, and of a boost extended past its start.
+BOOST_MIN = timedelta(minutes=15)
+BOOST_MAX = timedelta(hours=BOOST_MAX_HOURS)
+#: A block is the opposite of a boost: two hours, the duty zeroed.
 BLOCK_HOURS = 2
-_MAX_LEAD = timedelta(hours=max(BOOST_HOURS, BLOCK_HOURS))
 _BLOCK_LEAD = timedelta(hours=BLOCK_HOURS)
+#: The store's look-ahead: the furthest a stored expiry legitimately lies.
+_MAX_LEAD = max(BOOST_MAX, _BLOCK_LEAD)
 #: Why a safety floor released a block, published on the switch.
 RELEASE_LEGIONELLA = "anti-legionella cycle is due"
 RELEASE_DISINFECTION = "disinfection is running"
@@ -58,8 +67,8 @@ RELEASE_SYSID = "a measurement experiment is running"
 RELEASE_STALE = "the plan is stale"
 #: Installed by the pump arbiter. boost does not import that module.
 _cold_lease: Any = None
-#: #1935: how long after a full two-hour space overlay ends the interval
-#: learners stay frozen; ``settle_tail`` scales it to a shorter boost. The replay integrates from a plant state
+#: #1935: how long after a two-hour space overlay ends the interval
+#: learners stay frozen; ``settle_tail`` scales it to the boosted time. The replay integrates from a plant state
 #: propagated open-loop from the PLAN's trajectory, so the slab heat the
 #: overlay added -- real in the house, absent from the model's -- keeps every
 #: replay residual warm-side until the slab coupling re-equilibrates. The
@@ -77,6 +86,8 @@ _SETTLE_TAU = SPACE_SETTLE_TAIL / 2
 #: a frozen cycle.
 _SETTLE_FLOOR = timedelta(hours=HOUSE_LOSS_MAX_SAMPLE_HOURS)
 _BOOST_WINDOW = timedelta(hours=BOOST_HOURS)
+#: The tail of a boosted sum of ``BOOST_MAX`` or more, and of an unknown one.
+_SETTLE_CAP = timedelta(hours=BOOST_SPACE_SETTLE_TAIL_MAX_HOURS)
 
 
 def settle_tail(boosted: timedelta | None) -> timedelta:
@@ -84,16 +95,18 @@ def settle_tail(boosted: timedelta | None) -> timedelta:
 
     The divergence an overlay leaves is the heat it added, at most the
     nameplate times its length, and it decays with the slab's constant. The
-    full window's tail leaves ``e**-2`` of that window's divergence; a shorter
-    boost is held until it has decayed to the same residual, so its tail is
-    ``tail + tau * ln(boosted / window)``, never longer than the full window's
-    and never shorter than ``_SETTLE_FLOOR``. ``None``, a length nobody saw
-    begin, owes the full tail. Owner ruling 2026-11-12 (round 10): the
-    contributor's scaling, priced on the boosted sum; measured against the
-    full tail by dev/audit/harnesses/boost_press_tail_walk.py.
+    two-hour window's tail leaves ``e**-2`` of that window's divergence; any
+    other boosted sum is held until it has decayed to the same residual, so its
+    tail is ``tail + tau * ln(boosted / window)``, never longer than the tail
+    of ``BOOST_MAX`` and never shorter than ``_SETTLE_FLOOR``. ``None``, a
+    length nobody saw begin, owes the longest tail. Owner rulings 2026-11-12
+    (round 10): the contributor's scaling, priced on the boosted sum; and
+    2026-11-30 (R11-OWNER-BOOST-DURATION, remedy A): continued past the
+    window up to ``BOOST_MAX``. Measured against the two-hour press by
+    dev/audit/harnesses/boost_press_tail_walk.py.
     """
-    if boosted is None or boosted >= _BOOST_WINDOW:
-        return SPACE_SETTLE_TAIL
+    if boosted is None or boosted >= BOOST_MAX:
+        return _SETTLE_CAP
     if boosted <= timedelta(0):
         return _SETTLE_FLOOR
     return max(_SETTLE_FLOOR, SPACE_SETTLE_TAIL + _SETTLE_TAU * math.log(boosted / _BOOST_WINDOW))
@@ -130,12 +143,15 @@ class BoostState:
     """Per-channel expiry. A missing key is off."""
 
     until: dict[str, datetime] = field(default_factory=dict)
+    #: The running boost's length, so its start is ``until - length``; a
+    #: channel absent here is ``BOOST_HOURS`` long. Read only while on.
+    length: dict[str, timedelta] = field(default_factory=dict)
     #: Per-duty block expiry. Same channel names as ``until``; a block and a
     #: boost on one channel are never both set.
     blocked: dict[str, datetime] = field(default_factory=dict)
     #: #1935: when the space overlay's settling tail ends -- set when the
     #: overlay ends (expiry or cancel) and when the global boost mode is
-    #: left, ``SPACE_SETTLE_TAIL`` from that end. Persisted: the replay
+    #: left, ``settle_tail`` of the boosted sum from that end. Persisted: the replay
     #: baseline is gone after a restart, but the slab heat is not, so every
     #: replay after the first one would fold it.
     space_settle_until: datetime | None = None
@@ -179,14 +195,15 @@ class BoostState:
         """When the learners' boost freeze ends: the live overlay's end plus its tail, else the running tail.
 
         A forecast while the overlay is live: run to its end, the overlay
-        has boosted its whole window, which ``settle_tail`` prices at the full
-        tail. A cancel re-prices it on the time that ran (earlier), a second
-        press moves it later. ``None`` with no overlay and no tail. A tail
+        adds its whole window to the boosted sum, and ``settle_tail`` prices
+        that sum as ``settle`` will at the end. A cancel re-prices it on the
+        time that ran (earlier), a second press or an extension moves it later. ``None`` with no overlay and no tail. A tail
         already running from an earlier boost is kept when it outlasts the
         live overlay's.
         """
         end = self.until.get(CHANNEL_SPACE)
-        projected = None if end is None else utc_shift(end, SPACE_SETTLE_TAIL)
+        projected = None if end is None else utc_shift(
+            end, settle_tail(self._boosted_with(end, self.space_since)))
         held = self.space_settle_until
         if projected is None or (held is not None and utc_elapsed_seconds(held, projected) > 0):
             return held
@@ -222,6 +239,15 @@ class BoostState:
         end = self.blocked.get(channel)
         return end is not None and utc_elapsed_seconds(end, now) > 0
 
+    def length_of(self, channel: str) -> timedelta:
+        """The boost's length on ``channel``: what it was pressed or extended to."""
+        return self.length.get(channel, _BOOST_WINDOW)
+
+    def started(self, channel: str) -> datetime | None:
+        """When the running boost on ``channel`` began, ``None`` while off."""
+        end = self.until.get(channel)
+        return None if end is None else utc_shift(end, -self.length_of(channel))
+
     def _expire_one(
         self,
         slots: dict[str, datetime],
@@ -240,25 +266,16 @@ class BoostState:
                 # heat stopped (#1935).
                 self.settle(end, self.space_since)
         elif utc_elapsed_seconds(end, now) > lead.total_seconds():
-            # The clock stepped back since the window was set: the two-hour
-            # maximum is a duration, not an instant (D1-s3-05), so it is
-            # held to two hours from now rather than for the step as well.
+            # The clock stepped back since the window was set: its length is
+            # a duration, not an instant (D1-s3-05), so it is held to that
+            # length from now rather than for the step as well.
             slots[channel] = utc_shift(now, lead)
 
     def expire(self, now: datetime) -> None:
         for channel, end in list(self.until.items()):
-            if utc_elapsed_seconds(end, now) <= 0:
-                self.until.pop(channel, None)
-                if channel == CHANNEL_SPACE:
-                    # Anchored to the window's own end, not to when this
-                    # expiry was observed: re-equilibration starts when the
-                    # heat stopped (#1935).
-                    self.settle(end, self.space_since)
-            elif utc_elapsed_seconds(end, now) > _MAX_LEAD.total_seconds():
-                # The clock stepped back since the boost was set: the two-hour
-                # maximum is a duration, not an instant (D1-s3-05), so it is
-                # held to two hours from now rather than for the step as well.
-                self.until[channel] = utc_shift(now, _MAX_LEAD)
+            self._expire_one(
+                self.until, channel, end, now, self.length_of(channel), settle=True
+            )
         for channel, end in list(self.blocked.items()):
             self._expire_one(
                 self.blocked, channel, end, now, _BLOCK_LEAD, settle=False
@@ -282,26 +299,76 @@ class BoostState:
             self.blocked.pop(channel, None)
 
     def set(
-        self, channel: str, active: bool, now: datetime, *, block: bool = False
+        self,
+        channel: str,
+        active: bool,
+        now: datetime,
+        *,
+        block: bool = False,
+        duration: timedelta = _BOOST_WINDOW,
+        extend: timedelta | None = None,
     ) -> None:
+        """One press: a block, a boost started ``duration`` long, the running
+        one extended by ``extend``, or a cancel."""
         if channel not in CHANNELS:
             raise ValueError(channel)
         if block:
             self._set_blocked(channel, active, now)
             return
+        if active and extend is not None:
+            self.extend(channel, now, extend)
+            return
         if active:
-            # A boost press clears a block on the same channel.
+            # A boost press clears a block on the same channel, and a press
+            # on a running boost restarts it: the later press wins.
             self.blocked.pop(channel, None)
             if channel == CHANNEL_SPACE and not self.active(channel, now):
                 self._clear_spent(now)
                 self.space_since = now
-            self.until[channel] = utc_shift(now, _MAX_LEAD)
+            self.until[channel] = utc_shift(now, duration)
+            self.length[channel] = duration
         else:
             was_live = self.active(channel, now)
             self.until.pop(channel, None)
             if channel == CHANNEL_SPACE and was_live:
                 self._note_space_boost_ended(now)
 
+    def overlay_start(self, end: datetime) -> datetime:
+        """When the live space overlay ending at ``end`` began: its first
+        press, else its window's start (a restore that kept no start)."""
+        return self.space_since or utc_shift(end, -self.length_of(CHANNEL_SPACE))
+
+    def drop(self, channel: str) -> None:
+        """Forget ``channel``'s boost and block, settling no tail."""
+        self.until.pop(channel, None)
+        self.length.pop(channel, None)
+        self.blocked.pop(channel, None)
+
+    def restore_boost(self, channel: str, end: datetime, length: timedelta, now: datetime) -> None:
+        """Adopt a stored boost, held to its own ``length`` from ``now``: the
+        store admits ``_MAX_LEAD`` ahead, so a clock stepped back is held here,
+        before any cycle runs."""
+        self.until[channel] = end
+        self.length[channel] = length
+        self._expire_one(self.until, channel, end, now, length, settle=False)
+
+    def extend(self, channel: str, now: datetime, delta: timedelta) -> None:
+        """Add ``delta`` to the running boost, its start kept; off, start one of ``delta``.
+
+        Capped at ``BOOST_MAX`` from the start, so the countdown's bar and the
+        learners' boosted sum both stay continuous.
+        """
+        start = self.started(channel)
+        if start is None or not self.active(channel, now):
+            self.set(channel, True, now, duration=delta)
+            return
+        until = utc_shift(self.until[channel], delta)
+        cap = utc_shift(start, BOOST_MAX)
+        if utc_elapsed_seconds(until, cap) > 0:
+            until = cap
+        self.until[channel] = until
+        self.length[channel] = dt_util.as_utc(until) - dt_util.as_utc(start)
+
     def as_dict(self) -> dict[str, Any]:
         self.expire(dt_util.now())
         dhw = self.until.get(CHANNEL_DHW)
@@ -431,10 +498,11 @@ def interval_boosted(pending: Mapping[str, Any], coord: Any) -> bool:
     if pending.get("boost_space"):
         return True
     now = dt_util.now()
-    end = held_for(coord).until.get(CHANNEL_SPACE)
+    held = held_for(coord)
+    end = held.until.get(CHANNEL_SPACE)
     if end is None or utc_elapsed_seconds(end, now) <= 0:
         return False
-    return utc_elapsed_seconds(utc_shift(end, -_MAX_LEAD), now) < 0
+    return utc_elapsed_seconds(held.overlay_start(end), now) < 0
 
 
 def note_mode_change(coord: Any, old: str | None, new: str, now: datetime | None = None) -> None:
@@ -528,8 +596,7 @@ def apply(coord: _BoostCoord, specs: BoostOverlay) -> None:
     if not has_hot_water(coord):
         # No tank to heat: a DHW boost or block set or restored anyway is
         # dropped here, the one place it could reach the action (#1527).
-        held.until.pop(CHANNEL_DHW, None)
-        held.blocked.pop(CHANNEL_DHW, None)
+        held.drop(CHANNEL_DHW)
     snap = _floor_snap(coord)
     released = snap is not None and release_blocked(coord, snap, now)
     base = _PLAN_BASES.get(coord)
@@ -566,6 +633,11 @@ def _store_payload(held: BoostState) -> dict[str, Any]:
         channel: {"until": end.isoformat()}
         for channel, end in held.until.items()
     }
+    # A length is stored only when it is not the switch's two hours, so a
+    # two-hour boost stores what it always did.
+    for channel, record in payload.items():
+        if held.length_of(channel) != _BOOST_WINDOW:
+            record["hours"] = held.length_of(channel).total_seconds() / 3600.0
     # Absent when no block is set, so a boost-only store is unchanged.
     payload.update({
         f"block_{channel}": {"until": end.isoformat()}
@@ -612,7 +684,8 @@ async def restore(coord: Any) -> None:
         # store boundary exists to make unreachable. The comparison stays the
         # line the mutation pins name.
         if parsed is not None and dt_util.as_utc(parsed) > dt_util.as_utc(now):
-            held.until[channel] = parsed
+            length = _restored_length(channel, payload)
+            held.restore_boost(channel, parsed, length, now)
         block = raw.get(f"block_{channel}")
         if isinstance(block, Mapping):
             parsed_block = _parse_until(block.get("until"))
@@ -620,11 +693,22 @@ async def restore(coord: Any) -> None:
                 parsed_block is not None
                 and dt_util.as_utc(parsed_block) > dt_util.as_utc(now)
             ):
+                # The store admits a boost's eight hours ahead; a block is
+                # held to its own two from here, before any cycle runs.
                 held.blocked[channel] = parsed_block
+                held._expire_one(held.blocked, channel, parsed_block, now, _BLOCK_LEAD, settle=False)
     held.ignore_extheat_block = bool(raw.get("ignore_extheat_block"))
     _restore_settle(held, raw, now)
 
 
+def _restored_length(channel: str, payload: Mapping[str, Any] | None) -> timedelta:
+    """A stored boost's length; absent or outside its declaration, two hours."""
+    hours = (payload or {}).get("hours")
+    if isinstance(hours, (int, float)) and admitted("boost", {channel: {"hours": hours}}):
+        return timedelta(hours=hours)
+    return _BOOST_WINDOW
+
+
 def _restore_settle(held: BoostState, raw: Mapping[str, Any], now: datetime) -> None:
     """The persisted settling tail, while it runs, and the live overlay's start."""
     tail = raw.get("space_settle")
@@ -695,15 +779,46 @@ async def session_restored(coord: Any) -> None:
 
 
 async def set_channel(
-    coord: Any, channel: str, active: bool, *, refresh: bool = True
+    coord: Any,
+    channel: str,
+    active: bool,
+    *,
+    refresh: bool = True,
+    duration: timedelta = _BOOST_WINDOW,
+    extend: timedelta | None = None,
 ) -> None:
+    """Start (``duration`` long), extend by ``extend``, or cancel a boost."""
     await session_restored(coord)
-    held_for(coord).set(channel, active, dt_util.now())
+    held_for(coord).set(channel, active, dt_util.now(), duration=duration, extend=extend)
     await persist(coord)
     if refresh:
         await coord.async_request_refresh()
 
 
+def length_refused(length: timedelta) -> bool:
+    """Is ``length`` outside what a press or an extension may set?"""
+    return not BOOST_MIN <= length <= BOOST_MAX
+
+
+async def press(
+    coord: Any,
+    write: Coroutine[Any, Any, None],
+    *,
+    publish: Callable[[], None],
+    spawn: Callable[[Coroutine[Any, Any, None]], Any],
+) -> None:
+    """One press, from a switch or the ``set_boost`` service: ``write`` (a
+    ``set_channel`` or ``set_block`` with ``refresh=False``), then publish,
+    then actuate the plan in hand.
+
+    ``spawn`` runs the actuation as an entry background task, so the press
+    returns before any solve that actuation may ask for.
+    """
+    await write
+    publish()
+    spawn(coord.async_apply_held())
+
+
 async def set_block(
     coord: Any, channel: str, active: bool, *, refresh: bool = True
 ) -> None:
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 8b7b65233f..acde60c3c5 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1129,6 +1129,11 @@ DHW_LEGIONELLA_BOOST_MAX_HOURS: Final = 12.0
 #: (#1935): ``boost.SPACE_SETTLE_TAIL``, which ``boost.settle_tail`` scales to
 #: the boosted time, and the store's look-ahead for the persisted tail.
 BOOST_SPACE_SETTLE_TAIL_HOURS: Final = 12.0
+#: The longest boost a press or an extension sets, hours (``boost.BOOST_MAX``).
+BOOST_MAX_HOURS: Final = 8.0
+#: The tail of a boost that ran ``BOOST_MAX_HOURS``: the two-hour tail plus its
+#: decay constant (half of it) times ln(8 h / 2 h); the store's look-ahead.
+BOOST_SPACE_SETTLE_TAIL_MAX_HOURS: Final = BOOST_SPACE_SETTLE_TAIL_HOURS * (1 + math.log(BOOST_MAX_HOURS / 2) / 2)
 #: The interval learners' longest sample, hours: the coordinator's sample bound
 #: and ``boost.settle_tail``'s floor, which must hold every sample a boost overlaps.
 HOUSE_LOSS_MAX_SAMPLE_HOURS: Final = 1.5
@@ -1790,6 +1795,7 @@ SERVICE_RUN_OPTIMIZATION: Final = "run_optimization"
 SERVICE_SET_MODE: Final = "set_mode"
 SERVICE_SET_THERMAL_PARAMS: Final = "set_thermal_parameters"
 SERVICE_SET_AWAY: Final = "set_away"
+SERVICE_SET_BOOST: Final = "set_boost"
 
 # The buffer tank key is defined after the staleness table above, so its age
 # limit is registered here rather than inline.
diff --git a/custom_components/heatpump_optimizer/icons.json b/custom_components/heatpump_optimizer/icons.json
index 7966686ffa..c2b1cdad22 100644
--- a/custom_components/heatpump_optimizer/icons.json
+++ b/custom_components/heatpump_optimizer/icons.json
@@ -361,6 +361,9 @@
     "set_away": {
       "service": "mdi:home-export-outline"
     },
+    "set_boost": {
+      "service": "mdi:rocket-launch"
+    },
     "set_mode": {
       "service": "mdi:tune"
     },
diff --git a/custom_components/heatpump_optimizer/pump_arbiter.py b/custom_components/heatpump_optimizer/pump_arbiter.py
index bd7f7f9b88..4142542a20 100644
--- a/custom_components/heatpump_optimizer/pump_arbiter.py
+++ b/custom_components/heatpump_optimizer/pump_arbiter.py
@@ -1335,7 +1335,7 @@ def _planned_duty(coord: Any, inp: ArbiterInputs, now: datetime) -> str | None:
 
     A boost adds its duty to the plan's step, not the baseline (tvofi,
     2026-09-27): Heating + DHW would hand the other duty to the pump's own
-    thermostat for the boost's two hours, and when that duty runs is the
+    thermostat for the boost's window, and when that duty runs is the
     plan's. So Boost Space Heating is heating only, DHW boost hot water
     only (leased like any), and ``both`` where the step or the other boost
     wants the other duty too. The global boost mode plans no hot water, so
diff --git a/custom_components/heatpump_optimizer/services.py b/custom_components/heatpump_optimizer/services.py
index 98af8946d4..9eb0a5c030 100644
--- a/custom_components/heatpump_optimizer/services.py
+++ b/custom_components/heatpump_optimizer/services.py
@@ -1,4 +1,4 @@
-"""The domain's fifteen services: schemas, handlers and registration.
+"""The domain's sixteen services: schemas, handlers and registration.
 
 Moved verbatim from ``__init__.py`` (#222, the decomposition program's
 opener; the block used to be ``_async_register_services`` and the module
@@ -28,6 +28,7 @@ from homeassistant.helpers import config_validation as cv
 from homeassistant.util import dt as dt_util
 
 from . import away as away_mode
+from . import boost
 from . import comfort_band
 from . import debugger
 from . import mixing_valve
@@ -75,6 +76,7 @@ from .const import (
     SERVICE_RESTORE_SNAPSHOT,
     SERVICE_RUN_OPTIMIZATION,
     SERVICE_SET_AWAY,
+    SERVICE_SET_BOOST,
     SERVICE_SET_MODE,
     SERVICE_SET_THERMAL_PARAMS,
     SERVICE_SIMULATE_PLAN,
@@ -85,6 +87,7 @@ from .const import (
     topology_layout_valid,
 )
 from .config_flow import identity_update, option_range
+from .entity import has_hot_water
 from .coordinator import (
     HeatPumpOptimizerConfigEntry,
     HeatPumpOptimizerCoordinator,
@@ -192,6 +195,20 @@ SERVICE_SCHEMA_SET_AWAY = vol.All(
     _set_away_requires_a_field,
 )
 
+# The card's boost row: one channel of one entry, started for ``duration``
+# minutes, extended by ``extend`` minutes, or cancelled with ``active: false``.
+# Neither length given starts the switch's two hours; both is refused here.
+# The range is judged in the handler, so its refusal is translated.
+SERVICE_SCHEMA_SET_BOOST = vol.Schema(
+    {
+        vol.Required("channel"): vol.In(boost.CHANNELS),
+        vol.Optional("entry_id"): cv.string,
+        vol.Optional("active", default=True): cv.boolean,
+        vol.Exclusive("duration", "length"): vol.Coerce(float),
+        vol.Exclusive("extend", "length"): vol.Coerce(float),
+    }
+)
+
 # Assign one optional sensor from the card's setup diagram (item 32).
 #
 # One of two services that write to the config entry, and deliberately the
@@ -651,6 +668,50 @@ async def handle_set_away(hass: HomeAssistant, call: ServiceCall) -> None:
         await coord.async_set_away(**kwargs)
 
 
+def _boost_minutes(call: ServiceCall, key: str) -> timedelta | None:
+    """``call``'s ``key`` in minutes as a length; refused outside the boost's bounds."""
+    minutes = call.data.get(key)
+    if minutes is None:
+        return None
+    length = timedelta(minutes=minutes)
+    if boost.length_refused(length):
+        low, high = (int(b.total_seconds() // 60) for b in (boost.BOOST_MIN, boost.BOOST_MAX))
+        raise ServiceValidationError(
+            f'Invalid {key} "{minutes:g}": a boost lasts {low} to {high} minutes',
+            translation_domain=DOMAIN,
+            translation_key="boost_invalid_duration",
+            translation_placeholders={
+                "field": key, "value": f"{minutes:g}", "min": str(low), "max": str(high)},
+        )
+    return length
+
+
+async def handle_set_boost(hass: HomeAssistant, call: ServiceCall) -> None:
+    """Start, extend or cancel one boost channel of each targeted entry (``boost.press``)."""
+    channel, active = call.data["channel"], call.data["active"]
+    duration = _boost_minutes(call, "duration")
+    extend = _boost_minutes(call, "extend")
+    targets = _loaded_entries(hass, call.data.get("entry_id"))
+    tankless = [e.entry_id for e in targets if not has_hot_water(e.runtime_data)]
+    if active and channel == boost.CHANNEL_DHW and tankless:
+        entry_ids = ", ".join(tankless)
+        raise ServiceValidationError(
+            f"No hot water is configured for {entry_ids}: there is no tank to boost",
+            translation_domain=DOMAIN,
+            translation_key="boost_no_hot_water",
+            translation_placeholders={"entry_ids": entry_ids},
+        )
+    for entry in targets:
+        coord = entry.runtime_data
+        write = boost.set_channel(
+            coord, channel, active, refresh=False,
+            duration=duration or timedelta(hours=boost.BOOST_HOURS), extend=extend)
+        await boost.press(
+            coord, write, publish=coord.async_update_listeners,
+            spawn=partial(entry.async_create_background_task, hass,
+                          name="heatpump_optimizer_action_refresh"))
+
+
 async def handle_set_mode(hass: HomeAssistant, call: ServiceCall) -> None:
     """Handle the set_mode service call."""
     mode = call.data["mode"]
@@ -1389,6 +1450,12 @@ def async_register_services(hass: HomeAssistant) -> None:
         partial(handle_set_away, hass),
         schema=SERVICE_SCHEMA_SET_AWAY,
     )
+    hass.services.async_register(
+        DOMAIN,
+        SERVICE_SET_BOOST,
+        partial(handle_set_boost, hass),
+        schema=SERVICE_SCHEMA_SET_BOOST,
+    )
     hass.services.async_register(
         DOMAIN,
         SERVICE_SET_THERMAL_PARAMS,
diff --git a/custom_components/heatpump_optimizer/services.yaml b/custom_components/heatpump_optimizer/services.yaml
index e986d781b6..79ecd15d9d 100644
--- a/custom_components/heatpump_optimizer/services.yaml
+++ b/custom_components/heatpump_optimizer/services.yaml
@@ -17,6 +17,38 @@ set_away:
     return_time:
       selector:
         text: null
+set_boost:
+  fields:
+    channel:
+      required: true
+      example: dhw
+      selector:
+        select:
+          options:
+          - dhw
+          - space
+    entry_id:
+      selector:
+        text: null
+    active:
+      default: true
+      example: true
+      selector:
+        boolean: null
+    duration:
+      selector:
+        number:
+          min: 15
+          max: 480
+          step: 15
+          unit_of_measurement: min
+    extend:
+      selector:
+        number:
+          min: 15
+          max: 480
+          step: 15
+          unit_of_measurement: min
 set_mode:
   fields:
     mode:
diff --git a/custom_components/heatpump_optimizer/store.py b/custom_components/heatpump_optimizer/store.py
index 95c8c8894a..1816f7784a 100644
--- a/custom_components/heatpump_optimizer/store.py
+++ b/custom_components/heatpump_optimizer/store.py
@@ -534,8 +534,10 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
     "boost": {
         "dhw/until": _AT, "space/until": _AT, "space/since": _AT,
         "block_dhw/until": _AT, "block_space/until": _AT,
-        # #1935: the settling tail runs past the overlay's own two hours.
-        "space_settle/until": Domain("instant", ahead_h=c.BOOST_SPACE_SETTLE_TAIL_HOURS),
+        # The boost's length, written only when not the switch's two hours.
+        **{f"{ch}/hours": Domain("real", 0.25, c.BOOST_MAX_HOURS) for ch in ("dhw", "space")},
+        # #1935: the settling tail runs past the overlay's own window.
+        "space_settle/until": Domain("instant", ahead_h=c.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS),
         "space_settle/boosted_h": Domain("real", 0.0, _SPAN_MAX_H, null=True),
     },
     "notifier": {"sent/~": _TEXT, "sent/*": _TEXT},
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 0e56ff68ec..25032d19fc 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -448,6 +448,12 @@
     "away_invalid_return_time": {
       "message": "Invalid return_time \"{return_time}\": not a date and time"
     },
+    "boost_invalid_duration": {
+      "message": "Invalid {field} \"{value}\": a boost lasts {min} to {max} minutes"
+    },
+    "boost_no_hot_water": {
+      "message": "No hot water is configured for {entry_ids}: there is no tank to boost"
+    },
     "manual_plan_invalid_slots": {
       "message": "{error}"
     },
@@ -2357,6 +2363,32 @@
         }
       }
     },
+    "set_boost": {
+      "name": "Set Boost",
+      "description": "Start, extend or stop the hot-water or space-heating boost of one heat pump. Give a duration to start a boost of that length, or an extension to add time to the running one; with neither, a boost starts for two hours, as the switch does. A running boost is never longer than eight hours from its start.",
+      "fields": {
+        "channel": {
+          "name": "Channel",
+          "description": "Which boost: dhw (hot water) or space (space heating)."
+        },
+        "entry_id": {
+          "name": "Config entry",
+          "description": "Restrict the boost to one heat pump. Omit to apply to all of them."
+        },
+        "active": {
+          "name": "Active",
+          "description": "Turn the boost on (default) or off. Off stops the running boost."
+        },
+        "duration": {
+          "name": "Duration",
+          "description": "Minutes the boost runs from now, 15 to 480. A press on a running boost restarts it. Not with an extension."
+        },
+        "extend": {
+          "name": "Extend by",
+          "description": "Minutes to add to the running boost, 15 to 480, its start kept; on a stopped channel, a boost of this length. Not with a duration."
+        }
+      }
+    },
     "set_mode": {
       "name": "Set Optimizer Mode",
       "description": "Set the operating mode of the heat pump optimizer.",
diff --git a/custom_components/heatpump_optimizer/switch.py b/custom_components/heatpump_optimizer/switch.py
index 2f9e25e9c0..22048dd47b 100644
--- a/custom_components/heatpump_optimizer/switch.py
+++ b/custom_components/heatpump_optimizer/switch.py
@@ -11,10 +11,11 @@ front of the user (v6.6.12).
   the heat pump is left in its default state; when on, the optimizer actively
   controls the heat pump.
 * "Away" — the plan page's away override.
-* "DHW Boost" and "Boost Space Heating" — two-hour maximum boosts of the hot
-  water and the space heating, released when their window ends.
-* "Block DHW" and "Block Space Heating" — the opposite, for the same two
-  hours. A safety floor releases a block and the switch says why.
+* "DHW Boost" and "Boost Space Heating" — maximum boosts of the hot water
+  and the space heating, released when their window ends: two hours from the
+  switch, the length chosen on the card through ``set_boost``.
+* "Block DHW" and "Block Space Heating" — the opposite, for two hours. A
+  safety floor releases a block and the switch says why.
 * "External heat block override" — while on, a detected fire (inferred or
   from the stove entity) no longer holds the plan back; detection and the
   learning freeze are unchanged. Persisted, no timeout, inert with detection
@@ -22,6 +23,7 @@ front of the user (v6.6.12).
 """
 from __future__ import annotations
 
+from functools import partial
 from typing import Any
 
 from homeassistant.components.switch import SwitchEntity
@@ -151,7 +153,7 @@ class AwaySwitch(_KeyedSwitch):
 
 
 class TimedDutySwitch(_KeyedSwitch):
-    """A two-hour boost or block of one duty. The four switches share this.
+    """A boost or a two-hour block of one duty. The four switches share this.
 
     Subclasses set the channel, the polarity and the registry key. Hot-water
     switches also mix in ``DHWEntityMixin``. State stays in ``boost``'s weak
@@ -172,23 +174,18 @@ class TimedDutySwitch(_KeyedSwitch):
     @property
     def extra_state_attributes(self) -> dict[str, Any] | None:
         if not self._block:
-            return None
+            return _boost_window(boost.held_for(self.coordinator), self._channel)
         why = boost.block_release_reason(self.coordinator, self._channel)
         if why is None:
             return None
         return {"block_release": why}
 
     async def _press(self, active: bool) -> None:
-        if self._block:
-            await boost.set_block(
-                self.coordinator, self._channel, active, refresh=False
-            )
-        else:
-            await boost.set_channel(
-                self.coordinator, self._channel, active, refresh=False
-            )
-        self.async_write_ha_state()
-        off_the_action(self, self.coordinator.async_apply_held())
+        setter = boost.set_block if self._block else boost.set_channel
+        await boost.press(
+            self.coordinator, setter(self.coordinator, self._channel, active, refresh=False),
+            publish=self.async_write_ha_state, spawn=partial(off_the_action, self),
+        )
 
     async def async_turn_on(self, **kwargs: Any) -> None:
         await self._press(True)
@@ -197,8 +194,20 @@ class TimedDutySwitch(_KeyedSwitch):
         await self._press(False)
 
 
+def _boost_window(held: boost.BoostState, channel: str) -> dict[str, Any] | None:
+    """The running boost's window for the card's countdown; ``None`` while off."""
+    start = held.started(channel)
+    if start is None or not held.active(channel, dt_util.now()):
+        return None
+    return {
+        "started_at": dt_util.as_utc(start).isoformat(),
+        "finishes_at": dt_util.as_utc(held.until[channel]).isoformat(),
+        "duration": str(held.length_of(channel)),
+    }
+
+
 class BoostDhwSwitch(DHWEntityMixin, TimedDutySwitch):
-    """Two-hour maximum hot-water heat; gated like every hot-water entity (#1527).
+    """Maximum hot-water heat; gated like every hot-water entity (#1527).
 
     The unique id keeps the pre-#1334 key: an existing install's registry
     entry (and its history) is identified by this string, so the rename
@@ -212,7 +221,7 @@ class BoostDhwSwitch(DHWEntityMixin, TimedDutySwitch):
 
 
 class BoostSpaceSwitch(TimedDutySwitch):
-    """Two-hour maximum space heat."""
+    """Maximum space heat."""
 
     _attr_translation_key = "boost_space"
     _channel = "space"
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 67727db632..64247f8feb 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -448,6 +448,12 @@
     "away_invalid_return_time": {
       "message": "Ungültiger Wert für return_time \"{return_time}\": kein Datum mit Uhrzeit"
     },
+    "boost_invalid_duration": {
+      "message": "Ungültiger Wert für {field} \"{value}\": ein Boost dauert {min} bis {max} Minuten"
+    },
+    "boost_no_hot_water": {
+      "message": "Für {entry_ids} ist kein Warmwasser konfiguriert: es gibt keinen Speicher zum Boosten"
+    },
     "manual_plan_invalid_slots": {
       "message": "{error}"
     },
@@ -2357,6 +2363,32 @@
         }
       }
     },
+    "set_boost": {
+      "name": "Boost setzen",
+      "description": "Startet, verlängert oder beendet den Warmwasser- oder Raumheizungs-Boost einer Wärmepumpe. Mit einer Dauer startet ein Boost dieser Länge, mit einer Verlängerung wird dem laufenden Zeit hinzugefügt; ohne beides startet ein Boost für zwei Stunden, wie über den Schalter. Ein laufender Boost dauert nie länger als acht Stunden ab seinem Start.",
+      "fields": {
+        "channel": {
+          "name": "Kanal",
+          "description": "Welcher Boost: dhw (Warmwasser) oder space (Raumheizung)."
+        },
+        "entry_id": {
+          "name": "Konfigurationseintrag",
+          "description": "Beschränkt den Boost auf eine Wärmepumpe. Weglassen, um alle zu betreffen."
+        },
+        "active": {
+          "name": "Aktiv",
+          "description": "Schaltet den Boost ein (Standard) oder aus. Aus beendet den laufenden Boost."
+        },
+        "duration": {
+          "name": "Dauer",
+          "description": "Minuten, die der Boost ab jetzt läuft, 15 bis 480. Ein Druck auf einen laufenden Boost startet ihn neu. Nicht zusammen mit einer Verlängerung."
+        },
+        "extend": {
+          "name": "Verlängern um",
+          "description": "Minuten, die dem laufenden Boost hinzugefügt werden, 15 bis 480, sein Start bleibt; auf einem gestoppten Kanal ein Boost dieser Länge. Nicht zusammen mit einer Dauer."
+        }
+      }
+    },
     "set_mode": {
       "name": "Optimierer-Modus setzen",
       "description": "Legt den Betriebsmodus des Wärmepumpen-Optimierers fest.",
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 0e56ff68ec..25032d19fc 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -448,6 +448,12 @@
     "away_invalid_return_time": {
       "message": "Invalid return_time \"{return_time}\": not a date and time"
     },
+    "boost_invalid_duration": {
+      "message": "Invalid {field} \"{value}\": a boost lasts {min} to {max} minutes"
+    },
+    "boost_no_hot_water": {
+      "message": "No hot water is configured for {entry_ids}: there is no tank to boost"
+    },
     "manual_plan_invalid_slots": {
       "message": "{error}"
     },
@@ -2357,6 +2363,32 @@
         }
       }
     },
+    "set_boost": {
+      "name": "Set Boost",
+      "description": "Start, extend or stop the hot-water or space-heating boost of one heat pump. Give a duration to start a boost of that length, or an extension to add time to the running one; with neither, a boost starts for two hours, as the switch does. A running boost is never longer than eight hours from its start.",
+      "fields": {
+        "channel": {
+          "name": "Channel",
+          "description": "Which boost: dhw (hot water) or space (space heating)."
+        },
+        "entry_id": {
+          "name": "Config entry",
+          "description": "Restrict the boost to one heat pump. Omit to apply to all of them."
+        },
+        "active": {
+          "name": "Active",
+          "description": "Turn the boost on (default) or off. Off stops the running boost."
+        },
+        "duration": {
+          "name": "Duration",
+          "description": "Minutes the boost runs from now, 15 to 480. A press on a running boost restarts it. Not with an extension."
+        },
+        "extend": {
+          "name": "Extend by",
+          "description": "Minutes to add to the running boost, 15 to 480, its start kept; on a stopped channel, a boost of this length. Not with a duration."
+        }
+      }
+    },
     "set_mode": {
       "name": "Set Optimizer Mode",
       "description": "Set the operating mode of the heat pump optimizer.",
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 08f41f2fbb..9bb2b94ee4 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -448,6 +448,12 @@
     "away_invalid_return_time": {
       "message": "Ogiltig return_time \"{return_time}\": inte ett datum med tid"
     },
+    "boost_invalid_duration": {
+      "message": "Ogiltig {field} \"{value}\": en boost varar {min} till {max} minuter"
+    },
+    "boost_no_hot_water": {
+      "message": "Inget varmvatten är konfigurerat för {entry_ids}: det finns ingen tank att boosta"
+    },
     "manual_plan_invalid_slots": {
       "message": "{error}"
     },
@@ -2357,6 +2363,32 @@
         }
       }
     },
+    "set_boost": {
+      "name": "Ställ in boost",
+      "description": "Starta, förläng eller stoppa varmvatten- eller rumsvärmeboosten för en värmepump. Ange en varaktighet för att starta en boost av den längden, eller en förlängning för att lägga tid till den pågående; utan någon av dem startar en boost på två timmar, som brytaren gör. En pågående boost varar aldrig längre än åtta timmar från sin start.",
+      "fields": {
+        "channel": {
+          "name": "Kanal",
+          "description": "Vilken boost: dhw (varmvatten) eller space (rumsvärme)."
+        },
+        "entry_id": {
+          "name": "Konfigurationspost",
+          "description": "Begränsa boosten till en värmepump. Utelämna för att gälla alla."
+        },
+        "active": {
+          "name": "Aktiv",
+          "description": "Slå på boosten (standard) eller av. Av stoppar den pågående boosten."
+        },
+        "duration": {
+          "name": "Varaktighet",
+          "description": "Minuter boosten varar från nu, 15 till 480. Ett tryck på en pågående boost startar om den. Inte tillsammans med en förlängning."
+        },
+        "extend": {
+          "name": "Förläng med",
+          "description": "Minuter att lägga till den pågående boosten, 15 till 480, med starten kvar; på en stoppad kanal en boost av den längden. Inte tillsammans med en varaktighet."
+        }
+      }
+    },
     "set_mode": {
       "name": "Ställ in optimeringsläge",
       "description": "Ställ in driftläget för värmepumpsoptimeringen.",
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index ea93be1b06..c9e097a749 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -360,6 +360,20 @@ const STRINGS = {
     "away.toggle": "Away",
     "away.return": "Return",
     "away.status_presence": "Away (presence)",
+    "boost.dhw": "Hot water boost",
+    "boost.space": "Heating boost",
+    "boost.pill": "{hours} h",
+    "boost.start_dhw": "Boost hot water for {hours} hours",
+    "boost.start_space": "Boost heating for {hours} hours",
+    "boost.starting": "Starting…",
+    "boost.left": "{left} left · until {time}",
+    "boost.ending": "Ending…",
+    "boost.running": "Running",
+    "boost.extend": "+1 h",
+    "boost.stop": "Stop",
+    "boost.blocked_dhw": "Hot water is blocked; a boost lifts the block",
+    "boost.blocked_space": "Space heating is blocked; a boost lifts the block",
+    "boost.mode_on": "Boost mode is on for the whole plan",
     "setup.tanks": "Tanks",
     "setup.tank_dhw": "DHW tank",
     "setup.tank_wood": "Wood tank",
@@ -806,6 +820,8 @@ const STRINGS = {
       "heatpump-optimizer-card: series '{k}' visibility must be true or false",
     "errors.cfg_show_stats":
       "heatpump-optimizer-card: 'show_stats' must be true or false",
+    "errors.cfg_show_boost":
+      "heatpump-optimizer-card: 'show_boost' must be true or false",
 
     // headline stats row
     "headline.savings": "Projected savings",
@@ -951,6 +967,7 @@ const STRINGS = {
     "editor.hours": "Hours to show",
     "editor.what_if": "Show the schedule editor",
     "editor.show_stats": "Show the headline stats",
+    "editor.show_boost": "Show the boost controls",
     "editor.currency": "Currency",
     "editor.series": "Series shown by default",
   },
@@ -1260,6 +1277,20 @@ const STRINGS = {
     "away.toggle": "Borta",
     "away.return": "Hemkomst",
     "away.status_presence": "Borta (närvaro)",
+    "boost.dhw": "Varmvattenboost",
+    "boost.space": "Värmeboost",
+    "boost.pill": "{hours} h",
+    "boost.start_dhw": "Boosta varmvattnet i {hours} timmar",
+    "boost.start_space": "Boosta värmen i {hours} timmar",
+    "boost.starting": "Startar…",
+    "boost.left": "{left} kvar · till {time}",
+    "boost.ending": "Avslutas…",
+    "boost.running": "Pågår",
+    "boost.extend": "+1 h",
+    "boost.stop": "Stoppa",
+    "boost.blocked_dhw": "Varmvattnet är blockerat; en boost häver blockeringen",
+    "boost.blocked_space": "Rumsvärmen är blockerad; en boost häver blockeringen",
+    "boost.mode_on": "Boostläget är på för hela planen",
     "setup.tanks": "Tankar",
     "setup.tank_dhw": "Varmvattentank",
     "setup.tank_wood": "Vedtank",
@@ -1678,6 +1709,8 @@ const STRINGS = {
       "true eller false",
     "errors.cfg_show_stats":
       "heatpump-optimizer-card: 'show_stats' måste vara true eller false",
+    "errors.cfg_show_boost":
+      "heatpump-optimizer-card: 'show_boost' måste vara true eller false",
 
     "headline.savings": "Beräknad besparing",
     "headline.savings_title":
@@ -1806,6 +1839,7 @@ const STRINGS = {
     "editor.hours": "Timmar att visa",
     "editor.what_if": "Visa schemaredigeraren",
     "editor.show_stats": "Visa nyckeltalsraden",
+    "editor.show_boost": "Visa boostkontrollerna",
     "editor.currency": "Valuta",
     "editor.series": "Serier som visas som standard",
   },
@@ -2099,6 +2133,20 @@ const STRINGS = {
     "away.toggle": "Abwesend",
     "away.return": "Zurück",
     "away.status_presence": "Abwesend (Anwesenheit)",
+    "boost.dhw": "Warmwasser-Boost",
+    "boost.space": "Heiz-Boost",
+    "boost.pill": "{hours} h",
+    "boost.start_dhw": "Warmwasser {hours} Stunden boosten",
+    "boost.start_space": "Heizung {hours} Stunden boosten",
+    "boost.starting": "Startet…",
+    "boost.left": "noch {left} · bis {time}",
+    "boost.ending": "Endet…",
+    "boost.running": "Läuft",
+    "boost.extend": "+1 h",
+    "boost.stop": "Stopp",
+    "boost.blocked_dhw": "Warmwasser ist gesperrt; ein Boost hebt die Sperre auf",
+    "boost.blocked_space": "Raumheizung ist gesperrt; ein Boost hebt die Sperre auf",
+    "boost.mode_on": "Der Boost-Modus gilt für den ganzen Plan",
     "setup.tanks": "Speicher",
     "setup.tank_dhw": "Warmwasserspeicher",
     "setup.tank_wood": "Holzspeicher",
@@ -2382,6 +2430,7 @@ const STRINGS = {
     "errors.cfg_series_unknown": "heatpump-optimizer-card: unbekannte Serie '{k}' in 'series'",
     "errors.cfg_series_visibility": "heatpump-optimizer-card: Sichtbarkeit der Serie '{k}' muss true oder false sein",
     "errors.cfg_show_stats": "heatpump-optimizer-card: 'show_stats' muss true oder false sein",
+    "errors.cfg_show_boost": "heatpump-optimizer-card: 'show_boost' muss true oder false sein",
     "headline.savings": "Voraussichtliche Einsparung",
     "headline.savings_title": "Geschätzte Einsparung des aktuellen Plans gegenüber unoptimiertem Heizen.",
     "headline.savings_caveat": "ggü. unoptimiertem Heizen",
@@ -2477,6 +2526,7 @@ const STRINGS = {
     "editor.hours": "Anzuzeigende Stunden",
     "editor.what_if": "Zeitplan-Editor anzeigen",
     "editor.show_stats": "Kennzahlen im Kopfbereich anzeigen",
+    "editor.show_boost": "Boost-Steuerung anzeigen",
     "editor.currency": "Währung",
     "editor.series": "Standardmäßig angezeigte Serien",
   },
@@ -2566,6 +2616,9 @@ const DEFAULTS = {
   // tile or row with no sensor behind it is simply not rendered, so it costs
   // nothing and is on by default.
   show_stats: true,
+  // The boost row (pills, then a countdown) under the tiles, when this
+  // card's entry has a boost switch. Set `show_boost: false` to hide it.
+  show_boost: true,
 };
 
 // Series metadata. `axis` selects one of four value scales: temp / power /
@@ -9781,22 +9834,350 @@ function planAge(plan, now) {
 const INPUT_PROBLEM_SUFFIX = "_input_problem";
 const EXTERNAL_HEAT_SUFFIX = "_external_heat_source";
 
-/** A binary sensor on the plan sensors' device: its state object, or null.
+/** An entity of `domain` on the plan sensors' device: its state object, or null.
  *
  * Its id is the resolved plan sensor's with the plan suffix swapped for
  * `suffix`, so the read stays scoped to this card's config entry, as
  * `statEntity` scopes the headline sensors; a scan by suffix alone could
- * read another entry's sensor. */
-function planBinaryTwin(plan, suffix) {
+ * read another entry's entity. */
+function planTwin(plan, domain, suffix) {
   for (const [kind, planSuffixes] of Object.entries(PLAN_ID_DERIVE)) {
     const planId = plan.resolveEntity(kind) || "";
     const sfx = planSuffixes.find((s) => planId.endsWith(s));
-    const st = sfx && plan.stateOf(`binary_sensor.${planId.slice(planId.indexOf(".") + 1, -sfx.length)}${suffix}`);
+    const st = sfx && plan.stateOf(`${domain}.${planId.slice(planId.indexOf(".") + 1, -sfx.length)}${suffix}`);
     if (st) return st;
   }
   return null;
 }
 
+/** A binary sensor on the plan sensors' device (`planTwin`). */
+function planBinaryTwin(plan, suffix) {
+  return planTwin(plan, "binary_sensor", suffix);
+}
+
+/** An entity of `domain` with `translationKey` on the plan sensor's own
+ * device, from `hass.entities` (the frontend's registry display entries carry
+ * `device_id` and `translation_key`), for an entity renamed off the twin id.
+ * Never a domain-wide scan: another entry's entity is on another device. */
+function deviceTwin(plan, domain, translationKey) {
+  const ents = (plan.hass && plan.hass.entities) || {};
+  for (const kind of Object.keys(PLAN_ID_DERIVE)) {
+    const own = ents[plan.resolveEntity(kind) || ""];
+    const device = own && own.device_id;
+    if (!device) continue;
+    for (const [id, e] of Object.entries(ents)) {
+      if (id.startsWith(`${domain}.`) && e && e.device_id === device &&
+          e.translation_key === translationKey) {
+        const st = plan.stateOf(id);
+        if (st) return st;
+      }
+    }
+  }
+  return null;
+}
+
+// The card's boost strip (R11-OWNER-BOOST-DURATION): one row per boost switch
+// this card's entry has, read off the switch, written through `set_boost`.
+const BOOST_ROWS = [
+  { channel: "dhw", suffix: "_dhw_boost", key: "dhw_boost", block: "_block_dhw", blockKey: "block_dhw" },
+  { channel: "space", suffix: "_boost_space", key: "boost_space", block: "_block_space", blockKey: "block_space" },
+];
+// The pills, hours; the longest is the integration's BOOST_MAX_HOURS.
+const BOOST_PILL_HOURS = [2, 4, 6, 8];
+const BOOST_MAX_MIN = 480;
+const BOOST_EXTEND_MIN = 60;
+// How long a tap waits for its switch to read on before the row lets go.
+const BOOST_START_TIMEOUT_MS = 15000;
+// The countdown's minute resolution needs no faster tick than this.
+const BOOST_TICK_MS = 30000;
+
+/** A running boost's window from its switch's attributes, or null. */
+function boostWindow(st) {
+  const a = (st && st.attributes) || {};
+  const start = Date.parse(a.started_at);
+  const end = Date.parse(a.finishes_at);
+  if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start) return null;
+  return { start, end };
+}
+
+/** The boost row's rules, emitted with the row alone, so a card with no
+ * boost switch carries the stylesheet it carried before the row existed.
+ * The pills, +1 h and Stop take the card's target floor (`cardStyleBlock`),
+ * keyed on the same `_coarsePointer()`. */
+function boostStyleBlock(darkMode) {
+  const floor = _coarsePointer() ? TARGET_MIN_PX_COARSE : TARGET_MIN_PX;
+  return `<style>${themeFallbacks(`
+      .boost-pill, .boost-act {
+        min-height: ${floor}px; min-width: ${floor}px; box-sizing: border-box;
+      }
+      /* The boost row: a segmented group of pills while off, a countdown
+         with a depleting bar, +1 h and Stop while on. */
+      .boost-strip {
+        display: flex; flex-direction: column; gap: var(--hpo-space-2, 8px);
+        margin: var(--hpo-space-2, 8px) 0;
+      }
+      .boost-row {
+        display: flex; flex-wrap: wrap; align-items: center;
+        gap: var(--hpo-space-2, 8px); font-size: var(--hpo-text-sm, 13px);
+        color: var(--hpo-ink, #212121);
+      }
+      .boost-label { flex: 0 0 auto; min-width: 8em; font-weight: 600; }
+      .boost-pills {
+        display: inline-flex; border: 1px solid var(--hpo-accent, #026aa8);
+        border-radius: var(--hpo-radius-pill, 999px); overflow: hidden;
+      }
+      .boost-pill, .boost-act {
+        font: inherit; cursor: pointer; background: transparent;
+        color: var(--hpo-accent, #026aa8); border: none;
+        padding: 0 var(--hpo-space-3, 12px);
+      }
+      .boost-pill + .boost-pill { border-left: 1px solid var(--hpo-accent, #026aa8); }
+      .boost-pill.busy { background: var(--hpo-accent, #026aa8); color: var(--hpo-plot, #ffffff); }
+      .boost-pill[disabled], .boost-act[disabled] { cursor: default; opacity: 0.6; }
+      .boost-act {
+        border: 1px solid var(--hpo-accent, #026aa8);
+        border-radius: var(--hpo-radius-pill, 999px);
+      }
+      .boost-pill:focus-visible, .boost-act:focus-visible {
+        outline: 2px solid var(--hpo-primary, #03a9f4); outline-offset: 2px;
+      }
+      .boost-left { font-variant-numeric: tabular-nums; }
+      .boost-bar {
+        flex: 1 1 6em; height: 6px; min-width: 4em;
+        border-radius: var(--hpo-radius-pill, 999px);
+        background: var(--hpo-ok-bg, #e8f1ed); overflow: hidden;
+      }
+      .boost-fill {
+        display: block; height: 100%; background: var(--hpo-accent, #026aa8);
+        transition: width 400ms linear;
+      }
+      @media (prefers-reduced-motion: reduce) {
+        .boost-fill { transition: none; }
+      }
+      .boost-note, .boost-line { color: var(--hpo-ink-2, #727272); }
+      .boost-line { flex: 1 1 100%; }
+`, darkMode)}</style>`;
+}
+
+// ---- BoostStrip -----------------------------------------------------------
+// The boost row under the tiles and on the dialog's plan page: pills that
+// start a boost of that length, then a countdown with +1 h and Stop. Reads
+// `host.plan` and `host.renderForced()`/`host.render()`; owns its pending taps,
+// its refusal text and the countdown's interval, which `disconnect` clears.
+class BoostStrip {
+  constructor(host) {
+    this.host = host;
+    // channel -> { minutes, timer }: a tap waiting for its switch to read on.
+    this.pending = {};
+    // channel -> the refused call's text, until the next tap.
+    this.errors = {};
+    this._tick = null;
+  }
+
+  get plan() {
+    return this.host.plan;
+  }
+
+  /** The rows this card's entry has: each with its switch and its block. */
+  resolve() {
+    const plan = this.plan;
+    if (!this.host.config || this.host.config.show_boost === false) return [];
+    const rows = [];
+    // The twin id first, else the plan sensor's device (`deviceTwin`).
+    const find = (suffix, key) => planTwin(plan, "switch", suffix) || deviceTwin(plan, "switch", key);
+    for (const row of BOOST_ROWS) {
+      const sw = find(row.suffix, row.key);
+      if (!sw || sw.state === "unavailable") continue;
+      rows.push({ row, sw, block: find(row.block, row.blockKey) });
+    }
+    return rows;
+  }
+
+  /** The render signature's share: the switches' states and attributes and
+   * this strip's own pending taps and refusals, never the clock. */
+  signature() {
+    const parts = this.resolve().map(({ row, sw, block }) =>
+      [row.channel, stateSignature(sw), JSON.stringify(sw.attributes || {}), stateSignature(block)].join(":"));
+    const mode = planTwin(this.plan, "switch", "_optimizer_active");
+    parts.push(mode && mode.attributes ? String(mode.attributes.mode) : "-");
+    parts.push(JSON.stringify(Object.keys(this.pending)), JSON.stringify(this.errors));
+    return parts.join(",");
+  }
+
+  _state(channel, sw, now) {
+    const on = sw.state === "on";
+    const pending = this.pending[channel];
+    if (on && pending) this._settle(channel);
+    if (!on && pending) return "starting";
+    if (!on) return "off";
+    const win = boostWindow(sw);
+    return win && now >= win.end ? "expiring" : "running";
+  }
+
+  _settle(channel) {
+    const p = this.pending[channel];
+    if (p && p.timer) clearTimeout(p.timer);
+    delete this.pending[channel];
+  }
+
+  /** The strip, or "" with no boost switch. */
+  html(now, prefix = "") {
+    const rows = this.resolve();
+    if (!rows.length) {
+      this._stopTick();
+      return "";
+    }
+    const mode = planTwin(this.plan, "switch", "_optimizer_active");
+    const modeBoost = !!(mode && mode.attributes && mode.attributes.mode === "boost");
+    let running = false;
+    const out = rows.map(({ row, sw, block }) => {
+      const state = this._state(row.channel, sw, now);
+      running = running || state === "running";
+      return this._rowHtml(row, sw, block, state, now, modeBoost, prefix);
+    });
+    if (running) this._startTick();
+    else this._stopTick();
+    const hass = this.host.hass;
+    const dark = !!(hass && hass.themes && hass.themes.darkMode);
+    return `${boostStyleBlock(dark)}<div class="boost-strip">${out.join("")}</div>`;
+  }
+
+  _rowHtml(row, sw, block, state, now, modeBoost, prefix) {
+    const label = L(`boost.${row.channel}`);
+    const id = `${prefix}hpo-boost-${row.channel}`;
+    let body;
+    if (state === "off" || state === "starting") {
+      const busy = state === "starting" ? this.pending[row.channel].minutes : null;
+      body = `<div class="boost-pills" role="group" aria-labelledby="${id}">${BOOST_PILL_HOURS.map((h) => {
+        const pressed = busy === h * 60;
+        return `<button type="button" class="boost-pill${pressed ? " busy" : ""}" data-boost-start="${row.channel}" data-boost-minutes="${h * 60}"${
+          busy !== null ? " disabled" : ""}${pressed ? ' aria-busy="true"' : ""} aria-label="${esc(
+          L(`boost.start_${row.channel}`, { hours: h }))}">${esc(L("boost.pill", { hours: h }))}</button>`;
+      }).join("")}</div>${state === "starting" ? `<span class="boost-note">${esc(L("boost.starting"))}</span>` : ""}`;
+    } else {
+      const win = boostWindow(sw);
+      const left = state === "expiring" ? L("boost.ending") : this._leftText(win, now);
+      const frac = state === "expiring" || !win ? 0 : Math.max(0, Math.min(1, (win.end - now) / (win.end - win.start)));
+      const capped = !!win && (win.end - win.start) / 60000 > BOOST_MAX_MIN - BOOST_EXTEND_MIN;
+      body = `<span class="boost-left" role="timer" data-boost-left="${row.channel}">${esc(left)}</span>`
+        + `<span class="boost-bar" aria-hidden="true"><span class="boost-fill" data-boost-bar="${row.channel}" style="width:${(frac * 100).toFixed(1)}%"></span></span>`
+        + (state === "running" ? `<button type="button" class="boost-act" data-boost-extend="${row.channel}"${capped ? " disabled" : ""}>${esc(L("boost.extend"))}</button>` : "")
+        + `<button type="button" class="boost-act" data-boost-stop="${row.channel}">${esc(L("boost.stop"))}</button>`;
+    }
+    const lines = [];
+    if (block && block.state === "on") lines.push(L(`boost.blocked_${row.channel}`));
+    if (modeBoost && row.channel === "space") lines.push(L("boost.mode_on"));
+    if (this.errors[row.channel]) lines.push(this.errors[row.channel]);
+    return `<div class="boost-row" data-boost-row="${row.channel}" data-boost-state="${state}">`
+      + `<span class="boost-label" id="${id}">${esc(label)}</span>${body}`
+      + lines.map((t) => `<div class="boost-line">${esc(t)}</div>`).join("")
+      + "</div>";
+  }
+
+  _leftText(win, now) {
+    if (!win) return L("boost.running");
+    return L("boost.left", {
+      left: fmtMinutes(Math.ceil((win.end - now) / 60000)),
+      time: fmtExpiry(new Date(win.end)),
+    });
+  }
+
+  /** Wire the strip's buttons inside `root`. A tap never opens the dialog. */
+  bind(root) {
+    for (const strip of root.querySelectorAll(".boost-strip")) {
+      strip.addEventListener("click", (ev) => ev.stopPropagation());
+    }
+    for (const btn of [...root.querySelectorAll(".boost-pill"), ...root.querySelectorAll(".boost-act")]) {
+      btn.addEventListener("click", (ev) => {
+        ev.stopPropagation();
+        const start = btn.getAttribute("data-boost-start");
+        if (start) {
+          this.press(start, { duration: Number(btn.getAttribute("data-boost-minutes")) });
+        } else if (btn.getAttribute("data-boost-extend")) {
+          this.press(btn.getAttribute("data-boost-extend"), { extend: BOOST_EXTEND_MIN });
+        } else {
+          this.press(btn.getAttribute("data-boost-stop"), { active: false });
+        }
+      });
+    }
+  }
+
+  /** One `set_boost` call for `channel`, scoped to this card's entry. A
+   * start shows "starting" until the switch reads on, the call is refused
+   * (its text shown at once), or BOOST_START_TIMEOUT_MS passes. */
+  async press(channel, fields) {
+    const hass = this.plan.hass;
+    if (!hass || typeof hass.callService !== "function") return;
+    delete this.errors[channel];
+    if (fields.duration !== undefined) this._wait(channel, fields.duration);
+    this.host.renderForced();
+    // A registry that does not answer leaves the call unscoped, which on a
+    // one-entry install is the same act.
+    const entryId = await configEntryId(this.host);
+    const data = { channel, ...fields, ...(entryId ? { entry_id: entryId } : {}) };
+    return Promise.resolve(hass.callService("heatpump_optimizer", "set_boost", data))
+      .catch((err) => this._refused(channel, serviceFailureText(hass, err)));
+  }
+
+  /** A start tapped on `channel`: "starting" until its switch reads on or
+   * BOOST_START_TIMEOUT_MS passes. */
+  _wait(channel, minutes) {
+    this._settle(channel);
+    const timer = setTimeout(() => {
+      delete this.pending[channel];
+      this.host.renderForced();
+    }, BOOST_START_TIMEOUT_MS);
+    this.pending[channel] = { minutes, timer };
+  }
+
+  /** A refused call: "starting" dropped at once, the reason shown. */
+  _refused(channel, text) {
+    this._settle(channel);
+    this.errors[channel] = text;
+    this.host.renderForced();
+  }
+
+  /** Patch each running row's remaining time and bar, without a render; a
+   * row whose end has passed re-renders into "Ending...". */
+  tick(root, now) {
+    let crossed = false;
+    for (const { row, sw } of this.resolve()) {
+      const win = boostWindow(sw);
+      if (sw.state !== "on" || !win) continue;
+      if (now >= win.end) {
+        crossed = true;
+        continue;
+      }
+      for (const el of root.querySelectorAll(`[data-boost-left="${row.channel}"]`)) {
+        el.textContent = this._leftText(win, now);
+      }
+      for (const el of root.querySelectorAll(`[data-boost-bar="${row.channel}"]`)) {
+        el.setAttribute("style", `width:${(Math.max(0, Math.min(1, (win.end - now) / (win.end - win.start))) * 100).toFixed(1)}%`);
+      }
+    }
+    if (crossed) this.host.render();
+  }
+
+  _startTick() {
+    if (this._tick) return;
+    this._tick = setInterval(() => {
+      const root = this.host.shadowRoot;
+      if (root) this.tick(root, Date.now());
+    }, BOOST_TICK_MS);
+  }
+
+  _stopTick() {
+    if (this._tick) clearInterval(this._tick);
+    this._tick = null;
+  }
+
+  /** Nothing of the strip outlives the card: the tick and every pending timer. */
+  disconnect() {
+    this._stopTick();
+    for (const channel of Object.keys(this.pending)) this._settle(channel);
+  }
+}
+
 /** The header's status pill: `{ key, tone, text, title }`, or null.
  *
  * Precedence is the order an owner asks in: a plan they pinned by hand, no
@@ -10482,7 +10863,7 @@ function haLink(kind, entryId, entityId) {
 }
 
 /** Follow `haLink(kind, <this card's entry>, entityId)`. The entry id is not
- * in `hass` (the entities carry no device, and `hass.entities` no entry), so
+ * in `hass` (`hass.entities` carries each entity's device, not its entry), so
  * it is asked of the entity registry for the card's own plan sensor; a failed
  * lookup leaves it null and `haLink` links the whole integration. */
 async function openHaLink(host, kind, entityId) {
@@ -15281,6 +15662,9 @@ function parseConfig(config) {
   if (typeof cfg.show_stats !== "boolean") {
     throw new Error(L("errors.cfg_show_stats"));
   }
+  if (typeof cfg.show_boost !== "boolean") {
+    throw new Error(L("errors.cfg_show_boost"));
+  }
   const hours = Number(cfg.hours);
   // The bound the message states and the editor's number selector pins
   // (`min: 1` in `_schema`). R7-D5-02 (#1458): `hours <= 0` admitted 0.5,
@@ -15370,6 +15754,8 @@ class HeatpumpOptimizerCard extends HTMLElement {
     // hass/renderForced, and the host mediates between it and the view: no
     // arrow between it and view, so the graph stays a chain.
     this.histSource = new HistorySource(this);
+    // The boost row (R11-OWNER-BOOST-DURATION): reads the plan source only.
+    this.boostStrip = new BoostStrip(this);
     this._config = null;
     this._hass = null;
     this._sig = null;
@@ -15580,6 +15966,8 @@ class HeatpumpOptimizerCard extends HTMLElement {
     // A history fetch in flight belongs to this card; landing it after the
     // disconnect would render into the same detached root.
     this.histSource.disconnect();
+    // Nor the boost row's countdown tick or a tap waiting for its switch.
+    this.boostStrip.disconnect();
     // A modal dialog left open would outlive the card in the top layer.
     if (this.dialog.expanded) this.dialog.closeQuietly();
     // A pending what-if solve, or an armed save confirmation, must not
@@ -15644,6 +16032,7 @@ class HeatpumpOptimizerCard extends HTMLElement {
       JSON.stringify([this._debug || null, !!this._debugArmed]),
       JSON.stringify(this.plan.attrRaw("wood_fuel", null)),
       this.plan.awaySignature(),
+      this.boostStrip.signature(),
       // A dark-mode toggle redraws the whatif result colours (D4-s1-01)
       // without any plan data changing.
       !!(this._hass && this._hass.themes && this._hass.themes.darkMode),
@@ -15777,6 +16166,9 @@ class HeatpumpOptimizerCard extends HTMLElement {
     const stats =
       tilesHtml(this.plan, this._config, indoorState(this), Date.now()) +
       headlineHtml(this.plan, this._config, { score: this._scoreOpen, ...this._folds });
+    // The boost row sits between the tiles and the chart, and on the dialog's
+    // plan page after the away strip; "" with no boost switch.
+    const boost = this.boostStrip.html(Date.now());
 
     // The dialog is a sibling of ha-card, not a child, so a click inside it
     // never bubbles into the card's own open-on-click handler. Rendered
@@ -15798,7 +16190,7 @@ class HeatpumpOptimizerCard extends HTMLElement {
               : page === "health"
               ? healthPageHtml(this)
               : anyData
-                ? `${stats}${this.plan.awayStripHtml()}${this._chartBlock(built, true)}${this.whatIf.html()}`
+                ? `${stats}${this.plan.awayStripHtml()}${this.boostStrip.html(Date.now(), "dlg-")}${this._chartBlock(built, true)}${this.whatIf.html()}`
                 : this.plan.noPlanHtml();
       dialog = this.dialog.html({
         title: this._title(),
@@ -15830,7 +16222,7 @@ class HeatpumpOptimizerCard extends HTMLElement {
               : ""
           }
         </div>
-        ${stats}
+        ${stats}${boost}
         ${body}
       </ha-card>
       ${dialog}
@@ -15883,12 +16275,14 @@ class HeatpumpOptimizerCard extends HTMLElement {
 
     const card = this.shadowRoot.querySelector("ha-card");
     if (card && expandable) card.addEventListener("click", this._onCardClick);
+    if (card) this.boostStrip.bind(card);
 
     this.dialog.sync(this.shadowRoot, {
       // The page inside is the host's: the setup page's own wiring, and its
       // status line re-applied after the rebuild.
       attachBody: (dlg) => {
         this.plan.bindAwayStrip(dlg);
+        this.boostStrip.bind(dlg);
         this.layoutEditor.attach(dlg);
         this.setup.attach(dlg, { layoutEditing: () => this.layoutEditor.editing() });
         this.setup.applyNote(dlg);
@@ -16444,6 +16838,7 @@ class HeatpumpOptimizerCardEditor extends HTMLElement {
       },
       { name: "what_if", selector: { boolean: {} } },
       { name: "show_stats", selector: { boolean: {} } },
+      { name: "show_boost", selector: { boolean: {} } },
       {
         name: "currency",
         selector: {
@@ -16512,7 +16907,7 @@ class HeatpumpOptimizerCardEditor extends HTMLElement {
     config.type = config.type || `custom:${CARD_TAG}`;
     for (const key of [
       "title", "space_entity", "dhw_entity", "solar_entity",
-      "hours", "what_if", "show_stats", "currency",
+      "hours", "what_if", "show_stats", "show_boost", "currency",
     ]) {
       // `title` is the one key where "" is a legitimate stored value (it
       // renders no header text), so an explicitly configured empty title
diff --git a/dev/audit/harnesses/boost_duration_mutants.py b/dev/audit/harnesses/boost_duration_mutants.py
new file mode 100644
index 0000000000..cd262f0cb2
--- /dev/null
+++ b/dev/audit/harnesses/boost_duration_mutants.py
@@ -0,0 +1,117 @@
+"""R11-OWNER-BOOST-DURATION's mutation proof, reproducible.
+
+Each mutant replaces one line of a production file in place, runs
+tests/boost_duration.py (the Python sites) or tests/card.mjs (the card's),
+and restores the file. It prints each mutant's exit status and the names of
+the checks that went red. ``M0`` is the null mutant (a comment edit) and must
+fail nothing; every other mutant must fail at least one check: either exits
+non-zero.
+
+    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/boost_duration_mutants.py [--no-card]
+
+Run from the repository root on a clean checkout; the file is restored even
+when a run raises. tests/card.mjs reads the payload tests/plan_view.py writes,
+so run that first for the card mutants; ``--no-card`` skips them.
+"""
+from __future__ import annotations
+
+import os
+import pathlib
+import subprocess
+import sys
+
+PKG = "custom_components/heatpump_optimizer/"
+PY = ([sys.executable, "tests/boost_duration.py"], 300)
+CARD = (["node", "tests/card.mjs"], 1800)
+MUTANTS = {
+    "M0-null (comment edit)": (PKG + "boost.py", PY,
+        "    # A length is stored only when it is not the switch's two hours, so a\n",
+        "    # A length is stored only when it is not the switch's two hours (null mutant), so a\n"),
+    "M1-bounds-dropped (any length a boost)": (PKG + "boost.py", PY,
+        "    return not BOOST_MIN <= length <= BOOST_MAX\n",
+        "    return False\n"),
+    "M2-extension-uncapped": (PKG + "boost.py", PY,
+        "        if utc_elapsed_seconds(until, cap) > 0:\n",
+        "        if False:\n"),
+    "M3-clock-step-on-the-window (the length lookup dropped)": (PKG + "boost.py", PY,
+        "                self.until, channel, end, now, self.length_of(channel), settle=True\n",
+        "                self.until, channel, end, now, _BOOST_WINDOW, settle=True\n"),
+    "M4-interval-start-on-the-window": (PKG + "boost.py", PY,
+        "        return self.space_since or utc_shift(end, -self.length_of(CHANNEL_SPACE))\n",
+        "        return self.space_since or utc_shift(end, -_BOOST_WINDOW)\n"),
+    "M5-length-always-stored (the two-hour guard dropped)": (PKG + "boost.py", PY,
+        "        if held.length_of(channel) != _BOOST_WINDOW:\n",
+        "        if True:\n"),
+    "M6-tail-capped-at-window": (PKG + "boost.py", PY,
+        "    if boosted is None or boosted >= BOOST_MAX:\n",
+        "    if boosted is None or boosted >= _BOOST_WINDOW:\n"),
+    "M7-projection-on-two-hour-tail": (PKG + "boost.py", PY,
+        "            end, settle_tail(self._boosted_with(end, self.space_since)))\n",
+        "            end, SPACE_SETTLE_TAIL)\n"),
+    "M8-restored-block-unheld": (PKG + "boost.py", PY,
+        "                held._expire_one(held.blocked, channel, parsed_block, now, _BLOCK_LEAD, settle=False)\n",
+        "                pass\n"),
+    "M9-restored-length-dropped": (PKG + "boost.py", PY,
+        "        self.length[channel] = length\n",
+        "        pass\n"),
+    "M9b-restored-boost-unheld": (PKG + "boost.py", PY,
+        "        self._expire_one(self.until, channel, end, now, length, settle=False)\n",
+        "        pass\n"),
+    "M10-extension-restarts": (PKG + "boost.py", PY,
+        "        if start is None or not self.active(channel, now):\n",
+        "        if True:\n"),
+    "M11-switch-window-unpublished": (PKG + "switch.py", PY,
+        "            return _boost_window(boost.held_for(self.coordinator), self._channel)\n",
+        "            return None\n"),
+    "M12-tankless-not-refused": (PKG + "services.py", PY,
+        "    if active and channel == boost.CHANNEL_DHW and tankless:\n",
+        "    if False:\n"),
+    "M13-service-unscoped (entry_id ignored)": (PKG + "services.py", PY,
+        "    targets = _loaded_entries(hass, call.data.get(\"entry_id\"))\n",
+        "    targets = _loaded_entries(hass)\n"),
+    "M14-range-unchecked": (PKG + "services.py", PY,
+        "    if boost.length_refused(length):\n",
+        "    if False:\n"),
+    "C1-card-device-fallback-dropped": (PKG + "www/heatpump-optimizer-card.js", CARD,
+        "    const find = (suffix, key) => planTwin(plan, \"switch\", suffix) || deviceTwin(plan, \"switch\", key);\n",
+        "    const find = (suffix, key) => planTwin(plan, \"switch\", suffix);\n"),
+    "C2-card-call-unscoped": (PKG + "www/heatpump-optimizer-card.js", CARD,
+        "    const data = { channel, ...fields, ...(entryId ? { entry_id: entryId } : {}) };\n",
+        "    const data = { channel, ...fields };\n"),
+    "C3-card-refusal-keeps-starting": (PKG + "www/heatpump-optimizer-card.js", CARD,
+        "    this._settle(channel);\n    this.errors[channel] = text;\n",
+        "    this.errors[channel] = text;\n"),
+}
+
+
+def main() -> int:
+    card = "--no-card" not in sys.argv
+    status = 0
+    for name, (path, (cmd, timeout), a, b) in MUTANTS.items():
+        if cmd[0] == "node" and not card:
+            print(f"{name}: SKIPPED (--no-card)")
+            continue
+        target = pathlib.Path(path)
+        orig = target.read_text()
+        if orig.count(a) != 1:
+            print(f"{name}: SITE NOT FOUND")
+            status = 1
+            continue
+        target.write_text(orig.replace(a, b))
+        try:
+            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
+                               env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
+        finally:
+            target.write_text(orig)
+        fails = [ln.strip() for ln in r.stdout.splitlines() if ln.strip().startswith("FAIL")]
+        print(f"{name}: exit {r.returncode}, {len(fails)} check(s) red")
+        for f in fails:
+            print(f"    {f[:160]}")
+        if name.startswith("M0") == (r.returncode != 0):
+            status = 1
+    print("MUTANTS: " + ("as expected" if status == 0 else "UNEXPECTED"))
+    return status
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/harnesses/boost_press_tail_walk.py b/dev/audit/harnesses/boost_press_tail_walk.py
index 1aea4c3aa5..5381c9cd07 100644
--- a/dev/audit/harnesses/boost_press_tail_walk.py
+++ b/dev/audit/harnesses/boost_press_tail_walk.py
@@ -2,34 +2,61 @@
 
 R10-OUTSIDE-LEARNER-ROBUSTNESS-P2's measurement, on tests/boost_drift_replay.py's
 own replay: every arm forks from one shared pre-boost state; on each boost day a
-space press at each window start, held ``minutes`` and cancelled (the whole
-window expires instead), ``count`` presses one cycle apart. ``press`` arms drive
+space press at each window start, held ``minutes`` and cancelled (a press of
+two hours or more is pressed for its length through ``set_channel``'s
+``duration`` and expires instead), ``count`` presses one cycle apart. ``press`` arms drive
 the true house with the boost for the share of each cycle the press held it;
 ``freeze`` arms run the same presses and tails with the house on the plan, the
 freeze with no boost heat behind it.
 
 A policy replaces ``BoostState.settle`` for the arm's run, except
 ``production``, which runs the tree's own (the ``slope6h`` tail since
-R10-OUTSIDE-LEARNER-ROBUSTNESS-P3, owner ruling 2026-11-12):
+R10-OUTSIDE-LEARNER-ROBUSTNESS-P3, owner ruling 2026-11-12, continued to
+``BOOST_MAX`` by R11-OWNER-BOOST-DURATION's remedy A):
 
 - ``full``: the full tail from every boost's end, whatever its length;
 - ``none``: no tail;
+- ``basecap``: the round-10 tail, ``12 h + 6 h * ln(boosted / 2 h)``, floor
+  1.5 h, capped at 12 h from a boosted sum of the two-hour window on (the
+  base's ``settle_tail`` before remedy A);
 - ``slope6h``: ``12 h + 6 h * ln(boosted / 2 h)``, floor 1.5 h, on the boosted
-  sum (the adopted formula, commit 7a76f66c8a);
+  sum (the adopted formula, commit 7a76f66c8a), continued to its value at
+  ``BOOST_MAX`` (R11-OWNER-BOOST-DURATION, remedy A);
 - ``slope3h``: ``12 h + 3 h * ln(boosted / 2 h)``, floor 1.5 h, each press
-  priced at no less than 10 minutes (commit 36f10fd3ba).
+  priced at no less than 10 minutes (commit 36f10fd3ba), continued alike.
 
 Each arm prints ``worst`` (the largest signed excursion of a later 03:00 daily
-row from the one before the first boost day) and ``final``. Two verdicts:
-
-- ``PRODUCTION`` reads EQUAL when every production arm's summary equals its
-  twin's under the reference policy: ``slope6h`` when it is run, else
-  ``full``. Its null control is the ``none`` policy: at least one press
-  arm under ``none`` must differ from ``full``, or the comparison is blind
-  (exit 1 either way it fails).
-- ``BOUND`` per scaled press arm: ``|worst|`` no larger than
-  ``press_120x1_full``'s (the brief's absolute acceptance). Printed, not exited
-  on; the round-11 precondition a scaled formula must meet.
+row from the one before the first boost day) and ``final``. ``worst`` is
+dominated by the sample selection a freeze makes, not by boost heat: a freeze
+arm, which carries no boost heat, walks as far, and ``null_no_boost`` walks
+further than any bound on it would allow. So each press arm also prints ``C``,
+the largest-magnitude ``(press_d - freeze_d) / pre`` over the same 03:00 rows,
+against the same policy's freeze twin: the selection is held fixed and only
+the boost heat remains (design review, R11-OWNER-BOOST-DURATION round 3).
+Every comparison is within one run, never against a stored number, because
+the solve's floats differ across BLAS builds. The verdicts:
+
+- ``PRODUCTION`` (only when ``slope6h`` is run): EQUAL when every production
+  arm's summary equals its ``slope6h`` twin's, the tree's formula. A
+  ``DIFFERS`` exits 1.
+- ``NULL CONTROL`` (``none`` and ``full`` run): at least one press arm under
+  ``none`` must differ from ``full``, and ``|C(120x1, none)|`` must exceed
+  ``|C(120x1, full)|``, or the C metric cannot see boost heat (exit 1).
+- ``BOUND`` per production press arm: an arm whose summary equals its
+  ``basecap`` twin's is one remedy A does not reach and prints UNCHANGED,
+  ungated; every other ``|C(arm, production)|`` must not exceed
+  ``|C(120x1, full)|``. A FAIL exits 1: it gates R11-OWNER-BOOST-DURATION's
+  handoff and fix review.
+- ``PERTURBATION`` (``none`` and ``full`` run): ``none`` on ``240x1``, the
+  tail under test removed on an arm remedy A reaches, must FAIL the same
+  bound, or the bound would pass a four-hour boost with no tail at all
+  (exit 1; orchestrator ruling under mandate 6893738184, option (a)).
+- ``BASECAP`` (``basecap`` and ``full`` run): informational, never a gate.
+  On every arm whose boosted sum reaches two hours the round-10 cap gives the
+  full tail, so ``basecap`` equals ``full`` there, and which of two ``full``
+  arms leaks more is a property of the solve's floats, which differ across
+  BLAS builds. The line prints whether ``press_240x1_basecap`` equals its
+  ``full`` twin, and its C.
 
     PYTHONPATH=tests/hastub:tests:custom_components \\
         python3 dev/audit/harnesses/boost_press_tail_walk.py [--flat] [policy ...]
@@ -40,7 +67,7 @@ differ only by the boost heat and the freeze. A tail policy's walk measured
 against ``full`` under flat prices is the walk with no price-shaped plan
 behind the freeze's sample selection.
 
-Default policies ``production full none``. Every arm replays the cycles past
+Default policies ``production basecap full none``. Every arm replays the cycles past
 the shared prefix with a production solve each; it is a harness, not a gate
 script.
 """
@@ -55,16 +82,17 @@ import boost_drift_replay as bdr
 from heatpump_optimizer.drift import utc_elapsed_seconds, utc_shift
 
 boost_mod = bdr.boost_mod
-LENGTHS = ((10, 1), (30, 1), (60, 1), (120, 1), (10, 4))
+LENGTHS = ((10, 1), (30, 1), (60, 1), (120, 1), (10, 4), (240, 1), (480, 1))
 WINDOW = timedelta(hours=boost_mod.BOOST_HOURS)
+LONGEST = boost_mod.BOOST_MAX
 FULL = boost_mod.SPACE_SETTLE_TAIL
 FLOOR = timedelta(hours=1.5)
 
 
 def _scaled(slope: timedelta):
     def tail(boosted):
-        if boosted is None or boosted >= WINDOW:
-            return FULL
+        if boosted is None or boosted >= LONGEST:
+            return FULL + slope * math.log(LONGEST / WINDOW)
         if boosted <= timedelta(0):
             return FLOOR
         return max(FLOOR, FULL + slope * math.log(boosted / WINDOW))
@@ -85,8 +113,16 @@ def _settle_with(tail_of, press_min=timedelta(0)):
     return settle
 
 
+def _capped(boosted):
+    """The round-10 ``settle_tail``: the full tail from the two-hour window on."""
+    if boosted is None or boosted >= WINDOW:
+        return FULL
+    return _scaled(FULL / 2)(boosted)
+
+
 POLICIES = {
     "production": None,
+    "basecap": _settle_with(_capped),
     "full": _settle_with(lambda _b: FULL),
     "none": _settle_with(lambda _b: timedelta(0)),
     "slope6h": _settle_with(_scaled(FULL / 2)),
@@ -101,6 +137,15 @@ def walk(out: dict) -> tuple[float, float]:
     return max(later, key=abs, default=0.0), out["hh_final"] / pre - 1.0
 
 
+def leak(outs: dict, arm: str) -> float:
+    """C: the press arm's largest-magnitude 03:00 excursion from its freeze twin, over ``pre``."""
+    press, freeze = outs[arm]["daily"], outs["freeze_" + arm[len("press_"):]]["daily"]
+    pre = press[bdr.BOOST_DAYS[0] - 1]
+    gaps = [(v - freeze[d]) / pre for d, v in sorted(press.items())
+            if d >= bdr.BOOST_DAYS[0] and d in freeze]
+    return max(gaps, key=abs, default=0.0)
+
+
 def comparable(out: dict) -> dict:
     """The arm's summary without its name, which differs between any two arms."""
     return {k: ([s.as_dict() for s in v] if k in ("tagged", "untagged") else v)
@@ -134,32 +179,53 @@ def main() -> int:
         argv.remove("--flat")
         _flat_prices()
         print("PRICES: flat")
-    policies = argv or ["production", "full", "none"]
+    policies = argv or ["production", "basecap", "full", "none"]
     outs = bdr.replay({"null_no_boost": "none"})
     for policy in policies:
         outs.update(run(policy))
     for arm, out in outs.items():
         w = walk(out)
-        print(f"WALK {arm}: worst {w[0]:+.4f}, final {w[1]:+.4f}, daily {out['daily']}")
+        c = f", C {leak(outs, arm):+.4f}" if arm.startswith("press_") else ""
+        print(f"WALK {arm}: worst {w[0]:+.4f}, final {w[1]:+.4f}{c}, daily {out['daily']}")
     status = 0
-    ref = "slope6h" if "slope6h" in policies else "full"
-    if "production" in policies and ref in policies:
-        pairs = [(a, a[: -len("production")] + ref) for a in outs if a.endswith("_production")]
+    if "production" in policies and "slope6h" in policies:
+        pairs = [(a, a[: -len("production")] + "slope6h") for a in outs if a.endswith("_production")]
         same = [comparable(outs[a]) == comparable(outs[b]) for a, b in pairs]
-        print(f"PRODUCTION: {'EQUAL' if all(same) else 'DIFFERS'} to {ref} on "
+        print(f"PRODUCTION: {'EQUAL' if all(same) else 'DIFFERS'} to slope6h on "
               f"{sum(same)} of {len(pairs)} arms")
         status |= 0 if all(same) else 1
-    if "none" in policies and "full" in policies:
+    if "full" not in policies:
+        print("BOUND: not measured, the bound is press_120x1_full's C")
+        return status
+    bound = abs(leak(outs, "press_120x1_full"))
+    if "none" in policies:
         moved = [a for a in outs if a.startswith("press_") and a.endswith("_none")
                  and comparable(outs[a]) != comparable(outs[a[: -len("none")] + "full"])]
-        print(f"NULL CONTROL: none differs from full on {len(moved)} press arm(s): "
-              f"{'SEES' if moved else 'BLIND'}")
-        status |= 0 if moved else 1
-    whole = walk(outs["press_120x1_full"])[0] if "press_120x1_full" in outs else math.nan
-    for arm in (a for a in outs if a.startswith("press_") and a.split("_")[-1] in ("slope6h", "slope3h")):
-        w = walk(outs[arm])[0]
-        print(f"BOUND {arm}: |{w:+.4f}| vs |{whole:+.4f}|: "
-              f"{'PASS' if abs(w) <= abs(whole) else 'FAIL'}")
+        blind_c = abs(leak(outs, "press_120x1_none"))
+        sees = bool(moved) and blind_c > bound
+        print(f"NULL CONTROL: none differs from full on {len(moved)} press arm(s); "
+              f"|C(120x1, none)| {blind_c:.4f} vs bound {bound:.4f}: {'SEES' if sees else 'BLIND'}")
+        status |= 0 if sees else 1
+    if "production" in policies and "basecap" in policies:
+        for arm in (a for a in outs if a.startswith("press_") and a.endswith("_production")):
+            twin = arm[: -len("production")] + "basecap"
+            c = leak(outs, arm)
+            if comparable(outs[arm]) == comparable(outs[twin]):
+                print(f"BOUND {arm}: C {c:+.4f}, equal to {twin}: UNCHANGED")
+                continue
+            held = abs(c) <= bound
+            print(f"BOUND {arm}: |C {c:+.4f}| vs {bound:.4f}: {'PASS' if held else 'FAIL'}")
+            status |= 0 if held else 1
+    if "none" in policies:
+        c = leak(outs, "press_240x1_none")
+        caught = abs(c) > bound
+        print(f"PERTURBATION press_240x1_none: |C {c:+.4f}| vs {bound:.4f}: "
+              f"{'FAIL (seen)' if caught else 'PASS (blind)'}")
+        status |= 0 if caught else 1
+    if "basecap" in policies:
+        same = comparable(outs["press_240x1_basecap"]) == comparable(outs["press_240x1_full"])
+        print(f"BASECAP press_240x1_basecap: C {leak(outs, 'press_240x1_basecap'):+.4f}, "
+              f"{'equal' if same else 'differs'} to press_240x1_full (informational, ungated)")
     return status
 
 
diff --git a/dev/audit/harnesses/boost_tail_mutants.py b/dev/audit/harnesses/boost_tail_mutants.py
index d3857120a6..ebc2938d42 100644
--- a/dev/audit/harnesses/boost_tail_mutants.py
+++ b/dev/audit/harnesses/boost_tail_mutants.py
@@ -26,11 +26,17 @@ START = "# #1935 follow-up (R10-OUTSIDE-LEARNER-ROBUSTNESS-P2)"
 END = "# A hot-water charge inside a counter span (the dwell saw it)"
 MUTANTS = {
     "M0-null (comment edit)": (
-        "        # Unreadable boosted time reads as a start nobody saw: unknown.\n",
-        "        # Unreadable boosted time reads as a start nobody saw: unknown (null mutant).\n"),
+        "        # A restored boost mode's unknown sum stays unknown, whichever restore ran first.\n",
+        "        # A restored boost mode's unknown sum stays unknown, whichever restore ran first (null mutant).\n"),
     "M1-full-tail (every sum owes the full tail, the scaling dropped; P3)": (
         "        until = utc_shift(end, settle_tail(self.space_boosted))\n",
         "        until = utc_shift(end, SPACE_SETTLE_TAIL)\n"),
+    # R11-OWNER-BOOST-DURATION (remedy A): the tail continued past the window. Its
+    # projection's mutant is boost_duration_mutants.py's M7: no check of this
+    # block projects a live boost past two hours.
+    "D1-tail-capped-at-window (sums past two hours owe only the two-hour tail)": (
+        "    if boosted is None or boosted >= BOOST_MAX:\n",
+        "    if boosted is None or boosted >= _BOOST_WINDOW:\n"),
     "M2-sum-dropped (each boost counted alone)": (
         "        return self.space_boosted + timedelta(seconds=max(0.0, utc_elapsed_seconds(end, since)))\n",
         "        return timedelta(seconds=max(0.0, utc_elapsed_seconds(end, since)))\n"),
@@ -63,8 +69,8 @@ MUTANTS = {
         "        if held is None or utc_elapsed_seconds(until, held) > 0:\n",
         "        if True:\n"),
     "X11-negative-sum-restored": (
-        "not isinstance(hours, bool) and 0.0 <= hours < math.inf else None)",
-        "not isinstance(hours, bool) and hours < math.inf else None)"),
+        "                              and admitted(\"boost\", {\"space_settle\": {\"boosted_h\": hours}})\n",
+        "                              and True\n"),
     "X13-mode-entry-keeps-spent-sum": (
         "        if live:\n            self._clear_spent(now)\n",
         "        if live:\n            pass\n"),
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index 99a8e46516..fc0161d5c7 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -128,18 +128,18 @@
  {
   "id": "C15",
   "source": "README.md:## Services",
-  "claim": "15 services are registered under the heatpump_optimizer domain",
+  "claim": "16 services are registered under the heatpump_optimizer domain",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=15 measured=15",
+  "result": "documented=16 measured=16",
   "verdict": "true",
   "truth": ""
  },
  {
   "id": "C16",
   "source": "docs/configuration.md:## Services",
-  "claim": "15 services are registered",
+  "claim": "16 services are registered",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=15 measured=15",
+  "result": "documented=16 measured=16",
   "verdict": "true",
   "truth": ""
  },
@@ -148,7 +148,7 @@
   "source": "README.md:## Services",
   "claim": "the Services table names exactly services.yaml's keys",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_mode', 'set_thermal_parameters', 'simulate_plan'] measured=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_mode', 'set_thermal_parameters', 'simulate_plan']",
+  "result": "documented=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan'] measured=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan']",
   "verdict": "true",
   "truth": ""
  },
@@ -173,9 +173,9 @@
  {
   "id": "C20",
   "source": "docs/configuration.md",
-  "claim": "ten services accept an optional entry_id",
+  "claim": "eleven services accept an optional entry_id",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=10 measured=10",
+  "result": "documented=11 measured=11",
   "verdict": "true",
   "truth": ""
  },
@@ -193,7 +193,7 @@
   "source": "services.yaml",
   "claim": "every services.yaml `example` payload passes its own service schema",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "services with examples=9, failures=[]",
+  "result": "services with examples=10, failures=[]",
   "verdict": "true",
   "truth": ""
  },
@@ -202,7 +202,7 @@
   "source": "README.md:## Services",
   "claim": "the Returns column is each service's registered SupportsResponse (\u2014 = none, Always = ONLY, Optional = OPTIONAL)",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented={'run_optimization': '\u2014', 'set_away': '\u2014', 'set_mode': '\u2014', 'set_thermal_parameters': '\u2014', 'simulate_plan': 'Always', 'apply_schedule': 'Optional', 'apply_manual_plan': 'Optional', 'clear_manual_plan': 'Optional', 'restore_learned_snapshot': 'Optional', 'reset_heat_loss_learners': 'Optional', 'factory_reset': 'Optional', 'diagnose_interval': 'Optional', 'debug_collect': 'Optional', 'assign_entity': 'Optional', 'apply_topology': 'Optional'}, registered={'run_optimization': 'none', 'set_mode': 'none', 'set_away': 'none', 'set_thermal_parameters': 'none', 'simulate_plan': 'only', 'apply_schedule': 'optional', 'assign_entity': 'optional', 'apply_topology': 'optional', 'apply_manual_plan': 'optional', 'clear_manual_plan': 'optional', 'restore_learned_snapshot': 'optional', 'reset_heat_loss_learners': 'optional', 'factory_reset': 'optional', 'diagnose_interval': 'optional', 'debug_collect': 'optional'}, mismatches=[]",
+  "result": "documented={'run_optimization': '\u2014', 'set_away': '\u2014', 'set_mode': '\u2014', 'set_boost': '\u2014', 'set_thermal_parameters': '\u2014', 'simulate_plan': 'Always', 'apply_schedule': 'Optional', 'apply_manual_plan': 'Optional', 'clear_manual_plan': 'Optional', 'restore_learned_snapshot': 'Optional', 'reset_heat_loss_learners': 'Optional', 'factory_reset': 'Optional', 'diagnose_interval': 'Optional', 'debug_collect': 'Optional', 'assign_entity': 'Optional', 'apply_topology': 'Optional'}, registered={'run_optimization': 'none', 'set_mode': 'none', 'set_away': 'none', 'set_boost': 'none', 'set_thermal_parameters': 'none', 'simulate_plan': 'only', 'apply_schedule': 'optional', 'assign_entity': 'optional', 'apply_topology': 'optional', 'apply_manual_plan': 'optional', 'clear_manual_plan': 'optional', 'restore_learned_snapshot': 'optional', 'reset_heat_loss_learners': 'optional', 'factory_reset': 'optional', 'diagnose_interval': 'optional', 'debug_collect': 'optional'}, mismatches=[]",
   "verdict": "true",
   "truth": ""
  },
@@ -326,18 +326,18 @@
  {
   "id": "C37",
   "source": "docs/architecture.md:module map",
-  "claim": "__init__.py -- the 15 services",
+  "claim": "__init__.py -- the 16 services",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=15 measured=15",
+  "result": "documented=16 measured=16",
   "verdict": "true",
   "truth": ""
  },
  {
   "id": "C38",
   "source": "docs/architecture.md:module map",
-  "claim": "services.yaml -- The 15 service definitions",
+  "claim": "services.yaml -- The 16 service definitions",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=15 measured=15",
+  "result": "documented=16 measured=16",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 21097cfbca..af37735fdc 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -18,15 +18,15 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C12 | `README.md:### Binary Sensors` | the binary-sensor table names exactly the binary sensors the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] measured=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
 | C13 | `README.md:### Buttons` | the button table names exactly the buttons the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Learning Finalize Debug Collection', 'Learning Reset Comfort Weight', 'Learning Reset Heat Loss', 'Learning Run System Identification', 'Optimize Now', 'Prediction Accuracy Diagnose Last Interval'] measured=['Learning Finalize Debug Collection', 'Learning Reset Comfort Weight', 'Learning Reset Heat Loss', 'Learning Run System Identification', 'Optimize Now', 'Prediction Accuracy Diagnose Last Interval'] | **true** |  |
 | C14 | `README.md:Switches` | Optimizer Active, Away, Block DHW, Block Space Heating, DHW Boost, Boost Space Heating and External Heat Block Override are the switches | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] measured=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
-| C15 | `README.md:## Services` | 15 services are registered under the heatpump_optimizer domain | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=15 measured=15 | **true** |  |
-| C16 | `docs/configuration.md:## Services` | 15 services are registered | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=15 measured=15 | **true** |  |
-| C17 | `README.md:## Services` | the Services table names exactly services.yaml's keys | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_mode', 'set_thermal_parameters', 'simulate_plan'] measured=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_mode', 'set_thermal_parameters', 'simulate_plan'] | **true** |  |
+| C15 | `README.md:## Services` | 16 services are registered under the heatpump_optimizer domain | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=16 measured=16 | **true** |  |
+| C16 | `docs/configuration.md:## Services` | 16 services are registered | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=16 measured=16 | **true** |  |
+| C17 | `README.md:## Services` | the Services table names exactly services.yaml's keys | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan'] measured=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan'] | **true** |  |
 | C18 | `README.md + docs/configuration.md` | set_thermal_parameters takes 31 fields | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=31 measured=31 | **true** |  |
 | C19 | `docs/configuration.md` | simulate_plan takes 19 optional fields | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=19 measured=19 | **true** |  |
-| C20 | `docs/configuration.md` | ten services accept an optional entry_id | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=10 measured=10 | **true** |  |
+| C20 | `docs/configuration.md` | eleven services accept an optional entry_id | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=11 measured=11 | **true** |  |
 | C21 | `services.yaml` | services.yaml documents exactly the fields each voluptuous schema accepts | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | symmetric differences={}, catalogue gap=[] | **true** |  |
-| C22 | `services.yaml` | every services.yaml `example` payload passes its own service schema | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | services with examples=9, failures=[] | **true** |  |
-| C23 | `README.md:## Services` | the Returns column is each service's registered SupportsResponse (— = none, Always = ONLY, Optional = OPTIONAL) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented={'run_optimization': '—', 'set_away': '—', 'set_mode': '—', 'set_thermal_parameters': '—', 'simulate_plan': 'Always', 'apply_schedule': 'Optional', 'apply_manual_plan': 'Optional', 'clear_manual_plan': 'Optional', 'restore_learned_snapshot': 'Optional', 'reset_heat_loss_learners': 'Optional', 'factory_reset': 'Optional', 'diagnose_interval': 'Optional', 'debug_collect': 'Optional', 'assign_entity': 'Optional', 'apply_topology': 'Optional'}, registered={'run_optimization': 'none', 'set_mode': 'none', 'set_away': 'none', 'set_thermal_parameters': 'none', 'simulate_plan': 'only', 'apply_schedule': 'optional', 'assign_entity': 'optional', 'apply_topology': 'optional', 'apply_manual_plan': 'optional', 'clear_manual_plan': 'optional', 'restore_learned_snapshot': 'optional', 'reset_heat_loss_learners': 'optional', 'factory_reset': 'optional', 'diagnose_interval': 'optional', 'debug_collect': 'optional'}, mismatches=[] | **true** |  |
+| C22 | `services.yaml` | every services.yaml `example` payload passes its own service schema | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | services with examples=10, failures=[] | **true** |  |
+| C23 | `README.md:## Services` | the Returns column is each service's registered SupportsResponse (— = none, Always = ONLY, Optional = OPTIONAL) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented={'run_optimization': '—', 'set_away': '—', 'set_mode': '—', 'set_boost': '—', 'set_thermal_parameters': '—', 'simulate_plan': 'Always', 'apply_schedule': 'Optional', 'apply_manual_plan': 'Optional', 'clear_manual_plan': 'Optional', 'restore_learned_snapshot': 'Optional', 'reset_heat_loss_learners': 'Optional', 'factory_reset': 'Optional', 'diagnose_interval': 'Optional', 'debug_collect': 'Optional', 'assign_entity': 'Optional', 'apply_topology': 'Optional'}, registered={'run_optimization': 'none', 'set_mode': 'none', 'set_away': 'none', 'set_boost': 'none', 'set_thermal_parameters': 'none', 'simulate_plan': 'only', 'apply_schedule': 'optional', 'assign_entity': 'optional', 'apply_topology': 'optional', 'apply_manual_plan': 'optional', 'clear_manual_plan': 'optional', 'restore_learned_snapshot': 'optional', 'reset_heat_loss_learners': 'optional', 'factory_reset': 'optional', 'diagnose_interval': 'optional', 'debug_collect': 'optional'}, mismatches=[] | **true** |  |
 | C24 | `docs/configuration.md` | assign_entity's `key` is one of 21 assignable configuration keys, listed | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['buffer_tank_temp_entity', 'dhw_temp_entity', 'external_heat_entity', 'floor_return_temp_entity', 'heat_pump_defrost_entity', 'heat_pump_energy_entity', 'heat_pump_fault_entity', 'heat_pump_mode_entity', 'heat_pump_online_entity', 'heat_pump_power_entity', 'heat_pump_switch_entity', 'house_power_entity', 'indoor_temp_entity', 'lower_floor_temp_entity', 'mixing_valve_target_entity', 'outdoor_temp_entity', 'pv_production_entity', 'solar_radiation_entity', 'valve_outlet_temp_entity', 'wood_tank_bottom_entity', 'wood_tank_top_entity'] measured=['buffer_tank_temp_entity', 'dhw_temp_entity', 'external_heat_entity', 'floor_return_temp_entity', 'heat_pump_defrost_entity', 'heat_pump_energy_entity', 'heat_pump_fault_entity', 'heat_pump_mode_entity', 'heat_pump_online_entity', 'heat_pump_power_entity', 'heat_pump_switch_entity', 'house_power_entity', 'indoor_temp_entity', 'lower_floor_temp_entity', 'mixing_valve_target_entity', 'outdoor_temp_entity', 'pv_production_entity', 'solar_radiation_entity', 'valve_outlet_temp_entity', 'wood_tank_bottom_entity', 'wood_tank_top_entity'] | **true** |  |
 | C25 | `docs/configuration.md` | the count in that sentence is 21 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=21 measured=21 | **true** |  |
 | C26 | `README.md` | a menu of 25 pages | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=25 measured=25 | **true** |  |
@@ -40,8 +40,8 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C34 | `docs/architecture.md:The Home Assistant boundary` | the boundary sentence names each module once, and only modules on disk | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | named twice=[], not on disk=[] | **true** |  |
 | C35 | `docs/architecture.md:The Home Assistant boundary` | the named modules are the complete set of module-level importers | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | named=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'fault_log.py', 'frontend.py', 'frost_hold.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], measured=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'fault_log.py', 'frontend.py', 'frost_hold.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], unnamed=[] | **true** | unnamed module-level importers:  |
 | C36 | `docs/architecture.md:The Home Assistant boundary` | everything outside the named set is free of homeassistant, so each module can be driven with no Home Assistant running | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 0 modules outside the named set import homeassistant at module level | **true** | modules outside the named set import homeassistant at module level and cannot be imported without it:  |
-| C37 | `docs/architecture.md:module map` | __init__.py -- the 15 services | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=15 measured=15 | **true** |  |
-| C38 | `docs/architecture.md:module map` | services.yaml -- The 15 service definitions | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=15 measured=15 | **true** |  |
+| C37 | `docs/architecture.md:module map` | __init__.py -- the 16 services | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=16 measured=16 | **true** |  |
+| C38 | `docs/architecture.md:module map` | services.yaml -- The 16 service definitions | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=16 measured=16 | **true** |  |
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
diff --git a/dev/audit/rounds/round4/D6/claims.py b/dev/audit/rounds/round4/D6/claims.py
index 7e9e13eb81..dfd2038273 100644
--- a/dev/audit/rounds/round4/D6/claims.py
+++ b/dev/audit/rounds/round4/D6/claims.py
@@ -437,6 +437,7 @@ SCHEMAS = {
     "run_optimization": svc.SERVICE_SCHEMA_RUN_OPTIMIZATION,
     "set_away": svc.SERVICE_SCHEMA_SET_AWAY,
     "set_mode": svc.SERVICE_SCHEMA_SET_MODE,
+    "set_boost": svc.SERVICE_SCHEMA_SET_BOOST,
     "set_thermal_parameters": svc.SERVICE_SCHEMA_SET_THERMAL_PARAMS,
     "simulate_plan": svc.SERVICE_SCHEMA_SIMULATE_PLAN,
     "assign_entity": svc.SERVICE_SCHEMA_ASSIGN_ENTITY,
diff --git a/dev/programme/delivery/3998.md b/dev/programme/delivery/3998.md
new file mode 100644
index 0000000000..394e1555db
--- /dev/null
+++ b/dev/programme/delivery/3998.md
@@ -0,0 +1 @@
+- [#3998](https://github.com/tvofi/heatpump_optimizer/pull/3998) — **open**, R11-OWNER-BOOST-DURATION (R11-OWNER-BOOST-DURATION)
diff --git a/docs/architecture.md b/docs/architecture.md
index 31ca1e053a..8c3740cfaf 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -112,7 +112,7 @@ Read the diagram as four regions.
 
 ```text
 custom_components/heatpump_optimizer/
-├── __init__.py           # Setup and unload, the 15 services, entry migrations
+├── __init__.py           # Setup and unload, the 16 services, entry migrations
 ├── const.py              # Every config key, default and tuning constant
 ├── entry_config.py       # The entry's configuration, parsed once: one default
 │                         #   and one coercion per key
@@ -264,7 +264,7 @@ custom_components/heatpump_optimizer/
 │
 │   # People, safety and actuation
 ├── away.py               # Away state, return time and deadline-driven recovery
-├── boost.py              # Two-hour maximum-heat overlays, hot water or space
+├── boost.py              # Timed maximum-heat overlays, hot water or space
 ├── manual_plan.py        # Pinned run slots, and what safety may still release
 ├── power_guard.py        # Live peak protection inside the metering window
 ├── freq_control.py       # Inverter frequency: observe first, actuate only on opt-in
@@ -290,7 +290,7 @@ custom_components/heatpump_optimizer/
 │                         #   External Heat Block Override
 ├── datetime.py           # The away-override return instant, as one datetime entity
 ├── frontend.py           # Serves and registers the Lovelace card
-├── services.py           # The domain's 15 services: schemas, handlers and registration
+├── services.py           # The domain's 16 services: schemas, handlers and registration
 ├── debugger.py           # A week of cycle rows for one entry, kept across a
 │                         #   reload and carried by Download diagnostics
 ├── replay_doc.py         # The replay document's allowlist and sanitiser, one
@@ -302,7 +302,7 @@ custom_components/heatpump_optimizer/
 ├── www/                  # The dashboard card, one self-contained file
 ├── brand/                # Icon and logo
 ├── icon.png              # Integration icon
-├── services.yaml         # The 15 service definitions
+├── services.yaml         # The 16 service definitions
 ├── strings.json          # UI strings
 ├── translations/
 │   ├── de.json           # German
diff --git a/docs/configuration.md b/docs/configuration.md
index d3b5d85467..5f30fef59e 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -925,7 +925,8 @@ writes, at every 15-minute plan step:
   ceiling set to anything but its 55 °C default and by the controller's
   maximum set-point, its sensor or the value typed by hand, the lower where both are set. An entity whose maximum it cannot read, or one above
   70 °C (a generic number helper), keeps the planned level instead. A boost
-  lasts two hours and is not trimmed on the room temperature, so on a
+  lasts the length chosen for it (two hours from the switch, up to eight from
+  the card) and is not trimmed on the room temperature, so on a
   low-temperature floor heating set the heating flow ceiling to bound it.
 - **While Optimizer active is on, the optimizer holds what it wrote.** A
   reading of those three entities that differs from what the optimizer wrote —
@@ -1377,14 +1378,14 @@ feeding the buffer tank — its heat is folded in rather than stored separately.
 
 ## Services
 
-15 services are registered under the `heatpump_optimizer` domain. The ten
+16 services are registered under the `heatpump_optimizer` domain. The eleven
 that act on a specific config entry also accept an `entry_id`: optional on
-nine, where omitting it applies the call to every loaded entry, which is what a
-single-heat-pump install wants, and required on `factory_reset`. Of those ten,
+ten, where omitting it applies the call to every loaded entry, which is what a
+single-heat-pump install wants, and required on `factory_reset`. Of those eleven,
 `assign_entity`, `apply_topology`, `apply_schedule`, `debug_collect` and
 `factory_reset` write configuration back into the entry —
 `debug_collect`'s start turns the collection option on, which reloads the
-entry — and the other five act on the running coordinator. `run_optimization`,
+entry — and the other six act on the running coordinator. `run_optimization`,
 `set_away`, `set_mode`, `set_thermal_parameters` and `simulate_plan` always act
 on every loaded entry.
 
@@ -1410,6 +1411,7 @@ or is not loaded — fails with a validation error rather than doing nothing.
 | `factory_reset` | `entry_id`, `scope` (both required) | optional |
 | `diagnose_interval` | `entry_id` | optional |
 | `debug_collect` | `action` (required), `entry_id` | optional |
+| `set_boost` | `channel` (required), `duration` or `extend`, `active`, `entry_id` | — |
 
 **`run_optimization`** fetches prices and weather and re-solves the 24-hour plan
 immediately. The **Optimize Now** button does the same thing. A run that cannot
@@ -1429,6 +1431,15 @@ comfort temperature and ignore prices), `economy` (allow up to 1.5 °C below you
 comfort floor to ride out expensive hours, never below 15 °C), `boost` (maximum
 heating power) or `off`.
 
+**`set_boost`** starts, extends or stops one boost; the dashboard card's boost
+row calls it. `channel` (required) is `dhw` for hot water or `space` for space
+heating. `duration` starts a boost of that many minutes, `extend` adds minutes
+to the running one, and a call naming neither starts the switch's two hours;
+the two fields cannot be given together. Both lengths run from 15 minutes to
+8 hours, and an extension never takes a boost past 8 hours from its start.
+`active` set to false stops the boost. A hot-water boost that targets an entry
+with no tank is refused before anything is written.
+
 **`set_thermal_parameters`** writes model parameters at runtime. All 31 fields
 are optional and anything omitted is left alone. Unparseable `dhw_windows`
 frames are rejected — the call refuses rather than silently keeping the old
diff --git a/docs/dashboard-card.md b/docs/dashboard-card.md
index 912440f80a..34e68a7a5b 100644
--- a/docs/dashboard-card.md
+++ b/docs/dashboard-card.md
@@ -91,6 +91,24 @@ reports. The tiles sit two across at every width, so a narrow dashboard
 column never breaks a unit mid-word, and the same tiles head the enlarged
 view's Plan page.
 
+### The boost row
+
+Under the tiles, and again on the enlarged view's Plan page after the away
+strip, a row per boost switch this card's heat pump has: **Hot water boost**
+and **Heating boost**. While a boost is off the row offers four lengths,
+`2 h`, `4 h`, `6 h` and `8 h`; one tap starts a boost of that length (the
+pressed pill reads *Starting…* until the switch turns on). While it runs the
+row shows the time left and when it ends ("1 h 42 min left · until 16:30"), a
+bar that empties as it runs, **+1 h** and **Stop**. **+1 h** adds an hour to
+the running boost, its start kept, and is disabled within an hour of the
+eight-hour maximum; once the end has passed the row reads *Ending…* until the
+next cycle turns the switch off. A refused call shows its reason in the row.
+The row says so when that duty is blocked (a boost lifts the block) and, on the
+heating row, while Boost mode is selected for the whole plan. Every tap calls
+the `set_boost` service for this card's heat pump only, and never opens the
+enlarged view. With no boost switch the row is not drawn; `show_boost: false`
+hides it.
+
 ### The legend
 
 The legend is a row of compact chips, one per series; on a phone it is a
@@ -840,8 +858,9 @@ figure of its own.* The page shows, top to bottom:
   internal gains) says where it stands: waiting for weather it can learn in,
   the share of the samples it needs with about how many days are left, or
   settling on its value. It says it is paused while something holds it: after
-  a space boost, until a time it names (12 hours after a full two-hour boost
-  ends, less after a shorter one), and while Boost mode is selected, for as
+  a space boost, until a time it names (12 hours after a two-hour boost
+  ends, less after a shorter one, up to about 20 hours after an eight-hour
+  one), and while Boost mode is selected, for as
   long as it runs; held by an open window or an input it cannot use, until
   its inputs are usable again.
 - **Something looks wrong?** **Download diagnostics** saves the integration's
@@ -1068,6 +1087,7 @@ solar_entity: sensor.heat_pump_optimizer_solar_irradiance    # optional, auto-de
 hours: 24                                # optional, hours forward to plot, default 24
 what_if: true                            # optional, schedule editor in the enlarged view
 show_stats: true                         # optional, headline row under the header
+show_boost: true                         # optional, the boost row under the tiles
 currency: SEK                            # optional, overrides the resolved currency
 series:                                  # optional, initial per-series visibility
   price: true
@@ -1093,6 +1113,7 @@ series:                                  # optional, initial per-series visibili
 | `what_if`      | boolean | `true`                         | Show the slot lanes and schedule editor in the enlarged view. Editing is local to the card; only the Simulate, Save and Apply buttons reach Home Assistant. |
 | `currency`     | string  | plan sensor's, else HA's, else `SEK` | Unit shown on the price axis and cost figures. The card first uses the currency the integration publishes on the plan sensors, then Home Assistant's configured currency, then `SEK`. Only override this if your price feed disagrees with all of them. It relabels rather than converts, and it does not relabel a savings figure: the headline and the savings page keep the unit their own sensor declares. |
 | `show_stats`   | boolean | `true`                         | Show the headline row (projected savings, optimization score, plan narrative) under the card header. It hides itself, entirely, when the backend publishes none of those sensors. |
+| `show_boost`   | boolean | `true`                         | Show the boost row under the tiles and on the Plan page. It is drawn only for the boost switches of this card's heat pump. |
 | `series`       | map     | all `true`                     | Initial visibility per series key. Keys: `price`, `dhw_slots`, `space_slots`, `actioned`, `quiet_silent`, `quiet_off`, `outdoor`, `dhw_temp`, `house_temp`, `solar`. |
 
 ### Entity discovery
diff --git a/tests/block_duty.py b/tests/block_duty.py
index 95eb8a72c9..358263742b 100644
--- a/tests/block_duty.py
+++ b/tests/block_duty.py
@@ -95,8 +95,8 @@ def _snap(**kw):
 def main() -> int:
     check("BLOCK_HOURS is 2", lambda: boost_mod.BLOCK_HOURS == 2)
     check(
-        "the boost lead stays two hours while both constants are 2",
-        lambda: boost_mod._MAX_LEAD == timedelta(hours=2)
+        "the store's lead is the longest boost; a block's own lead stays two hours",
+        lambda: boost_mod._MAX_LEAD == boost_mod.BOOST_MAX == timedelta(hours=8)
         and boost_mod._BLOCK_LEAD == timedelta(hours=2),
     )
 
diff --git a/tests/boost_drift_replay.py b/tests/boost_drift_replay.py
index 51723346c6..5102474c80 100644
--- a/tests/boost_drift_replay.py
+++ b/tests/boost_drift_replay.py
@@ -91,7 +91,8 @@ FROZEN_SPAN = (boost_mod.BOOST_HOURS
 # Press surfaces, driven only by dev/audit/harnesses/boost_press_tail_walk.py
 # (not the gate): ``press:<minutes>:<count>`` presses the space overlay
 # through the channel switch at each window start, held ``minutes`` and then
-# cancelled (a press of the whole window expires instead), ``count`` presses
+# cancelled (a press of two hours or more is pressed for its length and
+# expires instead; the gate's own surfaces press two hours), ``count`` presses
 # one cycle apart; ``freeze:<minutes>:<count>`` runs the same presses with the
 # true house driven by the plan throughout, so the freeze has no boost heat
 # behind it.
@@ -325,7 +326,8 @@ def cycle(st: dict, i: int, surface: str) -> None:
     step_h = DT_MIN / 60.0
     # The share of this cycle a press held the overlay: the true house is
     # driven by the overlay for that share, by the plan for the rest.
-    press_frac = sum(max(0.0, min(b, h_now + step_h) - max(a, h_now)) for a, b in press) / step_h
+    # Overlapping presses restart one overlay, so the share is capped at the cycle.
+    press_frac = min(1.0, sum(max(0.0, min(b, h_now + step_h) - max(a, h_now)) for a, b in press) / step_h)
     if surface == "channel":
         # Enter through the real switch path at each window start; the
         # normal end is the expiry ``apply`` observes, not a cancel.
@@ -333,8 +335,10 @@ def cycle(st: dict, i: int, surface: str) -> None:
             asyncio.run(boost_mod.set_channel(
                 coord, boost_mod.CHANNEL_SPACE, True, refresh=False))
     elif press and any(a == h_now for a, _b in press):
+        held_h = max(b - a for a, b in press if a == h_now)
         asyncio.run(boost_mod.set_channel(
-            coord, boost_mod.CHANNEL_SPACE, True, refresh=False))
+            coord, boost_mod.CHANNEL_SPACE, True, refresh=False,
+            duration=timedelta(hours=max(held_h, boost_mod.BOOST_HOURS))))
     elif surface == "mode":
         want = "boost" if boosting else "auto"
         if want != ("boost" if st["mode_is_boost"] else "auto"):
diff --git a/tests/boost_duration.py b/tests/boost_duration.py
new file mode 100644
index 0000000000..583d275e18
--- /dev/null
+++ b/tests/boost_duration.py
@@ -0,0 +1,391 @@
+#!/usr/bin/env python3
+"""A boost of the length the user chose, from the card through ``set_boost``.
+
+R11-OWNER-BOOST-DURATION (design note at df6ea6e208, owner remedy A): the
+length, the extension, the bounds, the persistence, the switch's window
+attributes, the service's entry scope and its refusals, and the learners'
+tail continued past the two-hour window up to ``BOOST_MAX``. The default
+length is each section's null control: a switch press, and a call naming no
+length, set what a press set before this group, and store the same bytes.
+
+    PYTHONPATH=tests/hastub python3 tests/boost_duration.py
+"""
+from __future__ import annotations
+
+import asyncio
+import sys
+from datetime import datetime, timedelta, timezone
+
+sys.path.insert(0, "tests")
+sys.path.insert(0, "custom_components")
+
+import voluptuous as vol  # noqa: E402
+
+import homeassistant.util.dt as dt_mod  # noqa: E402
+from homeassistant.config_entries import ConfigEntryState  # noqa: E402
+from homeassistant.exceptions import ServiceValidationError  # noqa: E402
+from homeassistant.helpers import storage as storage_stub  # noqa: E402
+
+from harness import FakeEntry, FakeHass, Results  # noqa: E402
+from heatpump_optimizer import boost as boost_mod  # noqa: E402
+from heatpump_optimizer import const as const_mod  # noqa: E402
+from heatpump_optimizer import services as services_mod  # noqa: E402
+from heatpump_optimizer import store as store_mod  # noqa: E402
+from heatpump_optimizer import switch as switch_mod  # noqa: E402
+
+UTC = timezone.utc
+R = Results("boost duration")
+NOW = datetime(2026, 1, 12, 12, 0, tzinfo=UTC)
+H = timedelta(hours=1)
+M = timedelta(minutes=1)
+SPACE, DHW = boost_mod.CHANNEL_SPACE, boost_mod.CHANNEL_DHW
+
+
+def check(name: str, fn) -> None:
+    try:
+        ok = fn()
+        detail = "" if ok else "predicate false"
+    except Exception as exc:  # noqa: BLE001 - a mutant that raises is a kill
+        ok, detail = False, f"{type(exc).__name__}: {exc}"
+    R.check(name, bool(ok), detail)
+
+
+class _Coord:
+    """The coordinator surface ``boost`` and the switches read."""
+
+    def __init__(self, entry_id: str = "boost-duration", dhw: bool = True) -> None:
+        self.hass = FakeHass()
+        self.data = {"dhw_enabled": dhw}
+        self.entry = FakeEntry(entry_id=entry_id)
+        self._current_action: dict = {}
+        self.held_applies = 0
+        self.published = 0
+        self.refreshes = 0
+
+    def arbiter_inputs(self):
+        return None
+
+    def adopt_action(self, action):
+        self._current_action = action
+
+    async def async_request_refresh(self):
+        self.refreshes += 1
+
+    async def async_apply_held(self):
+        self.held_applies += 1
+
+    def async_update_listeners(self):
+        self.published += 1
+
+
+def _rounded_hours(td: timedelta | None) -> float | None:
+    return None if td is None else round(td.total_seconds() / 3600, 2)
+
+
+def _run(coro):
+    return asyncio.run(coro)
+
+
+def _length_and_extension() -> None:
+    held = boost_mod.BoostState()
+    held.set(SPACE, True, NOW, duration=4 * H)
+    check("a 240-minute press runs four hours from the press",
+          lambda: held.until[SPACE] == NOW + 4 * H and held.started(SPACE) == NOW)
+    default = boost_mod.BoostState()
+    default.set(SPACE, True, NOW)
+    check("null control: a press naming no length runs the switch's two hours",
+          lambda: default.until[SPACE] == NOW + 2 * H and default.length_of(SPACE) == 2 * H)
+
+    held.extend(SPACE, NOW + H, H)
+    check("an extension adds to the end and keeps the start",
+          lambda: held.until[SPACE] == NOW + 5 * H and held.started(SPACE) == NOW
+          and held.length_of(SPACE) == 5 * H)
+    held.extend(SPACE, NOW + 2 * H, 6 * H)
+    check("an extension is capped at BOOST_MAX from the start",
+          lambda: held.until[SPACE] == NOW + 8 * H and held.started(SPACE) == NOW
+          and held.length_of(SPACE) == boost_mod.BOOST_MAX == 8 * H)
+    edge = boost_mod.BoostState()
+    edge.set(SPACE, True, NOW, duration=boost_mod.BOOST_MAX - timedelta(milliseconds=500))
+    edge.extend(SPACE, NOW + H, timedelta(seconds=1))
+    check("an extension half a second past BOOST_MAX lands on the cap, not past it",
+          lambda: edge.until[SPACE] == NOW + boost_mod.BOOST_MAX
+          and edge.length_of(SPACE) == boost_mod.BOOST_MAX)
+    off = boost_mod.BoostState()
+    off.extend(DHW, NOW, H)
+    check("an extension of an off channel starts a boost of its own length",
+          lambda: off.until[DHW] == NOW + H and off.started(DHW) == NOW)
+    lapsed = boost_mod.BoostState()
+    lapsed.set(DHW, True, NOW, duration=H)
+    lapsed.extend(DHW, NOW + 2 * H, H)
+    check("an extension after the end starts afresh, not from the old start",
+          lambda: lapsed.until[DHW] == NOW + 3 * H and lapsed.started(DHW) == NOW + 2 * H)
+    again = boost_mod.BoostState()
+    again.set(DHW, True, NOW, duration=6 * H)
+    again.set(DHW, True, NOW + H, duration=H)
+    check("a press on a running boost restarts it: the later press wins",
+          lambda: again.until[DHW] == NOW + 2 * H and again.started(DHW) == NOW + H)
+
+    stop = boost_mod.BoostState()
+    stop.set(DHW, True, NOW, duration=4 * H)
+    stop.set(DHW, False, NOW + H, extend=H)
+    check("a cancel carrying an extension cancels", lambda: DHW not in stop.until)
+    gone = boost_mod.BoostState()
+    gone.set(DHW, True, NOW, duration=4 * H)
+    gone.blocked[DHW] = NOW + H
+    kept = boost_mod.BoostState()
+    kept.set(SPACE, True, NOW, duration=4 * H)
+    gone.drop(DHW)
+    check("drop forgets the channel's end, its length and its block",
+          lambda: DHW not in gone.until and DHW not in gone.length
+          and DHW not in gone.blocked and gone.length_of(DHW) == 2 * H)
+    check("null control: an undropped four-hour boost keeps its end and its length",
+          lambda: kept.until[SPACE] == NOW + 4 * H and kept.length_of(SPACE) == 4 * H)
+    check("the bounds: 15 and 480 minutes are a boost, 14 and 481 are not",
+          lambda: [boost_mod.length_refused(m * M) for m in (15, 480, 14, 481)]
+          == [False, False, True, True])
+
+
+def _clock_step() -> None:
+    held = boost_mod.BoostState()
+    held.set(SPACE, True, NOW, duration=4 * H)
+    held.expire(NOW - 3 * H)
+    check("a clock step back holds a four-hour boost to four hours from the stepped clock",
+          lambda: held.until[SPACE] == NOW + H)
+    kept = boost_mod.BoostState()
+    kept.set(SPACE, True, NOW, duration=4 * H)
+    kept.expire(NOW + H)
+    check("null control: an unstepped clock leaves the four-hour end where it was",
+          lambda: kept.until[SPACE] == NOW + 4 * H)
+
+
+def _interval_boosted() -> None:
+    coord = _Coord()
+    held = boost_mod.held_for(coord)
+    held.set(SPACE, True, NOW, duration=4 * H)
+    held.set(SPACE, True, NOW + H, duration=4 * H)
+    dt_mod.freeze(NOW + H + 30 * M)
+    try:
+        re_pressed = boost_mod.interval_boosted({}, coord)
+        held.space_since = None
+        held.until[SPACE] = NOW + 3 * H
+        held.length[SPACE] = 4 * H
+        dt_mod.freeze(NOW + 30 * M)
+        restored = boost_mod.interval_boosted({}, coord)
+        held.set(SPACE, False, NOW + 30 * M)
+        held.space_since = None
+        held.set(SPACE, True, NOW + 30 * M, duration=4 * H)
+        at_press = boost_mod.interval_boosted({}, coord)
+    finally:
+        dt_mod.freeze(None)
+    check("an overlay re-pressed mid-run tags the interval from its first press",
+          lambda: re_pressed is True)
+    check("an overlay with no seen start reads its start as until - length",
+          lambda: restored is True)
+    check("null control: an overlay that begins at settlement does not tag it",
+          lambda: at_press is False)
+
+
+def _persistence() -> None:
+    held = boost_mod.BoostState()
+    held.set(DHW, True, NOW)
+    two = boost_mod._store_payload(held)
+    check("null control: a two-hour boost stores no length, the bytes it always stored",
+          lambda: two == {DHW: {"until": (NOW + 2 * H).isoformat()}})
+    held.set(SPACE, True, NOW, duration=4 * H)
+    four = boost_mod._store_payload(held)
+    check("a four-hour boost stores hours: 4",
+          lambda: four[SPACE]["hours"] == 4.0 and "hours" not in four[DHW])
+    check("the store declares the length from 15 min to BOOST_MAX, a boost's lead to eight hours, "
+          "the tail's to the longest tail",
+          lambda: store_mod.admitted("boost", {SPACE: {"hours": 0.25}})
+          and store_mod.admitted("boost", {DHW: {"hours": 8.0}})
+          and not store_mod.admitted("boost", {SPACE: {"hours": 8.5}})
+          and not store_mod.admitted("boost", {SPACE: {"hours": 0.2}})
+          and boost_mod._MAX_LEAD == 8 * H
+          and getattr(store_mod._tries()["boost"]["space_settle"]["until"][""], "ahead_h", None)
+          == const_mod.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS)
+
+    def restored(payload: dict) -> boost_mod.BoostState:
+        coord = _Coord(entry_id="restore")
+        storage_stub._reset_store_disk()
+        storage_stub._DISK[f"{const_mod.DOMAIN}_restore_boost"] = __import__("json").dumps(payload)
+        dt_mod.freeze(NOW)
+        try:
+            _run(boost_mod.restore(coord))
+        finally:
+            dt_mod.freeze(None)
+        return boost_mod.held_for(coord)
+
+    four_back = restored({SPACE: {"until": (NOW + 3 * H).isoformat(), "hours": 4.0}})
+    check("a stored four-hour boost restores its length and its start",
+          lambda: four_back.length_of(SPACE) == 4 * H and four_back.started(SPACE) == NOW - H)
+    stepped = restored({DHW: {"until": (NOW + 6 * H).isoformat()},
+                        SPACE: {"until": (NOW + 6 * H).isoformat(), "hours": 8.0}})
+    check("a restored boost past its own length is held to it before any cycle; one within it is kept",
+          lambda: stepped.until[DHW] == NOW + 2 * H and stepped.until[SPACE] == NOW + 6 * H)
+    bare = restored({SPACE: {"until": (NOW + H).isoformat()}})
+    check("a stored boost with no length restores two hours",
+          lambda: bare.length_of(SPACE) == 2 * H)
+    odd = restored({SPACE: {"until": (NOW + H).isoformat(), "hours": 9.0}})
+    check("a stored length outside its declaration restores two hours",
+          lambda: odd.length_of(SPACE) == 2 * H)
+    block = restored({"block_dhw": {"until": (NOW + 6 * H).isoformat()}})
+    check("a restored block is held to two hours before any cycle, under the eight-hour lead",
+          lambda: block.blocked[DHW] == NOW + 2 * H and block.block_active(DHW, NOW + H))
+    near = restored({"block_dhw": {"until": (NOW + H).isoformat()}})
+    check("null control: a restored block inside its two hours keeps its end",
+          lambda: near.blocked[DHW] == NOW + H)
+    storage_stub._reset_store_disk()
+
+
+def _attributes() -> None:
+    coord = _Coord()
+    entry = coord.entry
+    sw = switch_mod.BoostSpaceSwitch(coord, entry)
+    off = sw.extra_state_attributes
+    boost_mod.held_for(coord).set(SPACE, True, dt_mod.now() - H, duration=4 * H)
+    on = sw.extra_state_attributes
+    start = boost_mod.held_for(coord).started(SPACE)
+    check("the boost switch publishes no window while off",
+          lambda: off is None)
+    check("the boost switch publishes started_at, finishes_at and duration while on",
+          lambda: on == {"started_at": dt_mod.as_utc(start).isoformat(),
+                         "finishes_at": dt_mod.as_utc(start + 4 * H).isoformat(),
+                         "duration": "4:00:00"})
+    block = switch_mod.BlockSpaceSwitch(coord, entry)
+    check("a block switch publishes no boost window", lambda: block.extra_state_attributes is None)
+
+
+def _set_boost_service() -> None:
+    hass = FakeHass()
+    services_mod.async_register_services(hass)
+    coords = {}
+    for entry_id, dhw in (("tank", True), ("tankless", False)):
+        coord = _Coord(entry_id=entry_id, dhw=dhw)
+        coord.hass = hass
+        coord.entry.runtime_data = coord
+        coord.entry.state = ConfigEntryState.LOADED
+        hass.config_entries.entries.append(coord.entry)
+        coords[entry_id] = coord
+
+    def call(**data):
+        return _run(hass.services.async_call(const_mod.DOMAIN, "set_boost", data))
+
+    def refused(**data) -> str | None:
+        try:
+            call(**data)
+        except ServiceValidationError as exc:
+            return getattr(exc, "translation_key", None)
+        except vol.Invalid:
+            return "schema"
+        return None
+
+    call(channel=SPACE, entry_id="tank", duration=240)
+    tank, tankless = (boost_mod.held_for(coords[k]) for k in ("tank", "tankless"))
+    check("an entry_id boosts that entry alone, for its duration",
+          lambda: tank.length_of(SPACE) == 4 * H and SPACE in tank.until
+          and SPACE not in tankless.until)
+    check("the call publishes and actuates through the entry's background task",
+          lambda: coords["tank"].published == 1
+          and coords["tank"].entry.background_tasks == ["heatpump_optimizer_action_refresh"])
+    call(channel=SPACE, entry_id="tank", extend=60)
+    check("extend: 60 adds an hour and keeps the start",
+          lambda: tank.length_of(SPACE) == 5 * H and tank.started(SPACE) is not None
+          and tank.until[SPACE] - tank.started(SPACE) == 5 * H)
+    call(channel=SPACE, entry_id="tankless")
+    check("null control: a call naming neither length starts the switch's two hours",
+          lambda: tankless.length_of(SPACE) == 2 * H and SPACE in tankless.until)
+    call(channel=SPACE, entry_id="tank", active=False)
+    check("active: false cancels", lambda: SPACE not in tank.until)
+    check("10 and 500 minutes are refused, translated, before any write",
+          lambda: refused(channel=DHW, entry_id="tank", duration=10) == "boost_invalid_duration"
+          and refused(channel=DHW, entry_id="tank", extend=500) == "boost_invalid_duration"
+          and DHW not in tank.until)
+    try:
+        call(channel=DHW, entry_id="tank", extend=500)
+        placeholders = None
+    except ServiceValidationError as exc:
+        placeholders = getattr(exc, "translation_placeholders", None)
+    check("the refusal names the field, the value and the bounds in minutes",
+          lambda: placeholders == {"field": "extend", "value": "500", "min": "15", "max": "480"})
+    check("a call giving both a duration and an extension is refused",
+          lambda: refused(channel=DHW, entry_id="tank", duration=60, extend=60) == "schema")
+    check("a hot-water boost on an entry with no tank is refused for that entry",
+          lambda: refused(channel=DHW, entry_id="tankless") == "boost_no_hot_water"
+          and refused(channel=DHW) == "boost_no_hot_water"
+          and DHW not in tankless.until and DHW not in tank.until)
+    call(channel=DHW, entry_id="tank", duration=15)
+    check("null control: the tank's own entry boosts hot water",
+          lambda: tank.length_of(DHW) == 15 * M and DHW in tank.until)
+
+
+def _one_helper() -> None:
+    seen: list[tuple] = []
+    real = boost_mod.press
+
+    async def spy(coord, write, **kw):
+        seen.append(write.cr_code.co_name)
+        await real(coord, write, **kw)
+
+    coord = _Coord()
+    coord.entry.runtime_data = coord
+    coord.entry.state = ConfigEntryState.LOADED
+    hass = coord.hass
+    hass.config_entries.entries.append(coord.entry)
+    services_mod.async_register_services(hass)
+    boost_mod.press = spy
+    try:
+        _run(switch_mod.BoostDhwSwitch(coord, coord.entry).async_turn_on())
+        _run(hass.services.async_call(const_mod.DOMAIN, "set_boost", {"channel": DHW, "duration": 60}))
+    finally:
+        boost_mod.press = real
+    check("the switch and the service both press through boost.press, each writing set_channel",
+          lambda: seen == ["set_channel", "set_channel"])
+    check("neither press waits on a refresh: each hands its actuation to a background task",
+          lambda: coord.refreshes == 0
+          and coord.entry.background_tasks == ["heatpump_optimizer_action_refresh"] * 2)
+    check("a switch press runs the two-hour default",
+          lambda: boost_mod.held_for(coord).length_of(DHW) == H)
+    direct = _Coord(entry_id="direct")
+    _run(boost_mod.set_channel(direct, SPACE, True))
+    asked = direct.refreshes
+    _run(boost_mod.set_channel(direct, SPACE, True, refresh=False))
+    check("set_channel called on its own asks for a refresh; a press's refresh=False does not",
+          lambda: asked == 1 and direct.refreshes == 1)
+
+
+def _tail() -> None:
+    tails = {m: _rounded_hours(boost_mod.settle_tail(None if m is None else m * M))
+             for m in (None, 120, 180, 240, 480, 600)}
+    check("remedy A's tail: 12 h at 2 h (unchanged), 14.43 h at 3 h, 16.16 h at 4 h, "
+          "20.32 h at 8 h, past it and for an unknown sum",
+          lambda: tails == {None: 20.32, 120: 12.0, 180: 14.43, 240: 16.16, 480: 20.32, 600: 20.32})
+    check("the store's longest tail is the tail of BOOST_MAX",
+          lambda: round(const_mod.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS, 2) == 20.32
+          and boost_mod.settle_tail(boost_mod.BOOST_MAX)
+          == timedelta(hours=const_mod.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS))
+    held = boost_mod.BoostState()
+    held.set(SPACE, True, NOW, duration=4 * H)
+    two = boost_mod.BoostState()
+    two.set(SPACE, True, NOW)
+    check("a live four-hour boost projects its freeze on its four hours",
+          lambda: _rounded_hours(held.freeze_end() - NOW) == 4 + 16.16)
+    check("null control: a live two-hour boost projects the two-hour tail",
+          lambda: two.freeze_end() == NOW + 2 * H + boost_mod.SPACE_SETTLE_TAIL)
+    held.expire(NOW + 4 * H)
+    check("the four-hour boost's expiry owes the tail its projection named",
+          lambda: held.space_settle_until == NOW + 4 * H + boost_mod.settle_tail(4 * H))
+
+
+def main() -> int:
+    for section in (_length_and_extension, _clock_step, _interval_boosted, _persistence,
+                    _attributes, _set_boost_service, _one_helper, _tail):
+        try:
+            section()
+        except Exception as exc:  # noqa: BLE001 - a section that raises is red, the rest still run
+            R.check(f"{section.__name__} runs", False, f"{type(exc).__name__}: {exc}")
+    return R.close("BOOST DURATION CHECKS")
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/tests/card.mjs b/tests/card.mjs
index 0fa9c99c48..be227464a8 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -13711,6 +13711,11 @@ check("without an indoor reading the corner now label is absent",
         s["switch.heat_pump_optimizer_away"] = { state: "on", attributes: {} };
         s["datetime.heat_pump_optimizer_away_return"] = { state: "unknown", attributes: {} };
         s["binary_sensor.heat_pump_optimizer_away_mode"] = { state: "off", attributes: { source: "none" } };
+        // The boost row: pills on one channel, +1 h and Stop on the other.
+        s["switch.heat_pump_optimizer_dhw_boost"] = { state: "off", attributes: {} };
+        s["switch.heat_pump_optimizer_boost_space"] = { state: "on", attributes: {
+          started_at: new Date(Date.now() - 3600000).toISOString(),
+          finishes_at: new Date(Date.now() + 3 * 3600000).toISOString(), duration: "4:00:00" } };
       },
       // Zoomed, so the view-reset hint renders; a wood window added, so its
       // row's controls do.
@@ -14386,5 +14391,141 @@ check("without an indoor reading the corner now label is absent",
   } finally { ctx.Date = savedDate; }
 }
 
+// --- The boost row (R11-OWNER-BOOST-DURATION) -------------------------------
+// Pills that start a boost of that length, a countdown with +1 h and Stop,
+// read off this card's own boost switches and written through `set_boost`
+// with this card's entry id. Null control throughout: the same plan with no
+// boost switch draws no row.
+{
+  const DHW_SW = "switch.heat_pump_optimizer_dhw_boost";
+  const SPACE_SW = "switch.heat_pump_optimizer_boost_space";
+  // The card's own clock: the rig's context may freeze its Date.
+  const now = vm.runInContext("Date.now()", ctx);
+  const running = (hours, startedAgoMin) => {
+    const start = now - startedAgoMin * 60000;
+    return { state: "on", attributes: { started_at: new Date(start).toISOString(),
+      finishes_at: new Date(start + hours * 3600000).toISOString(), duration: `${hours}:00:00` } };
+  };
+  const withBoost = (extra) => ({ ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), ...extra });
+  const dump = (c) => collect(c.shadowRoot).join("\n");
+  const rowsOf = (c) => [...dump(c).matchAll(/data-boost-row="(\w+)" data-boost-state="(\w+)"/g)].map((m) => `${m[1]}:${m[2]}`);
+  const flush = () => new Promise((r) => setTimeout(r, 0));
+  const wired = (states, { reject = null, config } = {}) => {
+    const c = build(states, config);
+    const calls = [];
+    c._hass.callWS = async () => ({ config_entry_id: "E1" });
+    c._hass.callService = async (domain, service, data) => {
+      calls.push({ domain, service, data });
+      if (reject) throw reject;
+    };
+    return { c, calls };
+  };
+  const click = (c, sel) => {
+    const btn = c.shadowRoot.querySelector(sel);
+    if (btn) btn.dispatchEvent({ type: "click", stopPropagation() {} });
+    return btn;
+  };
+
+  const bare = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
+  check("boost: no boost switch, no row (null control)", !/boost-strip|boost-style|data-boost/.test(dump(bare)));
+  const off = build(withBoost({ [DHW_SW]: { state: "off", attributes: {} }, [SPACE_SW]: { state: "off", attributes: {} } }));
+  check("boost: both switches off draw two rows of the four pills 2, 4, 6 and 8 h",
+    JSON.stringify(rowsOf(off)) === JSON.stringify(["dhw:off", "space:off"])
+    && [...dump(off).matchAll(/data-boost-minutes="(\d+)"/g)].map((m) => m[1]).join(",") === "120,240,360,480,120,240,360,480",
+    JSON.stringify(rowsOf(off)));
+  check("boost: the pills are one labelled group, each named for its length",
+    /role="group" aria-labelledby="hpo-boost-dhw"/.test(dump(off)) && /aria-label="Boost hot water for 4 hours"/.test(dump(off)));
+  const hidden = build(withBoost({ [DHW_SW]: { state: "off", attributes: {} } }), { show_boost: false });
+  check("boost: show_boost false hides the row", !/data-boost-row/.test(dump(hidden)));
+  const spaceOnly = build(withBoost({ [SPACE_SW]: { state: "off", attributes: {} } }));
+  check("boost: a row per switch the entry has", JSON.stringify(rowsOf(spaceOnly)) === JSON.stringify(["space:off"]));
+
+  // The device fallback: a boost switch renamed off the twin id is found on
+  // the plan sensor's own device, never on another entry's.
+  const renamed = withBoost({ "switch.tank_rush": { state: "off", attributes: {} },
+    "switch.other_house_boost_space": { state: "off", attributes: {} } });
+  const byDevice = build(renamed);
+  byDevice.hass = { states: renamed, entities: {
+    [DEFAULT_SPACE]: { entity_id: DEFAULT_SPACE, device_id: "dev-1" },
+    "switch.tank_rush": { entity_id: "switch.tank_rush", device_id: "dev-1", translation_key: "dhw_boost" },
+    "switch.other_house_boost_space": { entity_id: "switch.other_house_boost_space", device_id: "dev-2", translation_key: "boost_space" } } };
+  check("boost: a renamed switch is found on the plan sensor's device, another entry's is not",
+    JSON.stringify(rowsOf(byDevice)) === JSON.stringify(["dhw:off"]), JSON.stringify(rowsOf(byDevice)));
+
+  // A pill press: "starting" at once, then set_boost with duration and entry_id.
+  {
+    const { c, calls } = wired(withBoost({ [DHW_SW]: { state: "off", attributes: {} } }));
+    const btn = click(c, '[data-boost-minutes="240"]');
+    check("boost: the pressed pill reads starting before the switch turns on",
+      btn && JSON.stringify(rowsOf(c)) === JSON.stringify(["dhw:starting"]) && /aria-busy="true"/.test(dump(c)));
+    await flush();
+    check("boost: a pill sends set_boost with duration 240 and this card's entry_id",
+      calls.length === 1 && calls[0].service === "set_boost"
+      && JSON.stringify(calls[0].data) === JSON.stringify({ channel: "dhw", duration: 240, entry_id: "E1" }),
+      JSON.stringify(calls));
+    check("boost: a tap never opens the dialog", !c.dialog.expanded);
+    c.hass = { ...c._hass, states: withBoost({ [DHW_SW]: running(4, 0) }) };
+    check("boost: the switch reading on ends starting", JSON.stringify(rowsOf(c)) === JSON.stringify(["dhw:running"]));
+    c.boostStrip.disconnect();
+  }
+  // A refused call clears starting at once and shows the reason.
+  {
+    const refusal = Object.assign(new Error("No hot water"), { translation_domain: "heatpump_optimizer",
+      translation_key: "boost_no_hot_water", translation_placeholders: { entry_ids: "E1" } });
+    const { c } = wired(withBoost({ [DHW_SW]: { state: "off", attributes: {} } }), { reject: refusal });
+    click(c, '[data-boost-minutes="120"]');
+    await flush();
+    await flush();
+    check("boost: a refused call drops starting at once and shows its reason",
+      JSON.stringify(rowsOf(c)) === JSON.stringify(["dhw:off"]) && /class="boost-line">No hot water</.test(dump(c)),
+      JSON.stringify(rowsOf(c)));
+    check("boost: the refusal leaves no pending timer", Object.keys(c.boostStrip.pending).length === 0);
+  }
+  // Running: countdown, bar, +1 h sends extend 60, Stop sends active false.
+  {
+    const { c, calls } = wired(withBoost({ [SPACE_SW]: running(4, 60) }));
+    const d = dump(c);
+    check("boost: a running boost shows the time left and its end, as a timer",
+      /role="timer" data-boost-left="space">3 h left · until /.test(d), d.match(/data-boost-left[^<]*/)?.[0]);
+    check("boost: the bar starts at the share left", /data-boost-bar="space" style="width:75\.0%"/.test(d));
+    click(c, '[data-boost-extend="space"]');
+    await flush();
+    click(c, '[data-boost-stop="space"]');
+    await flush();
+    check("boost: +1 h sends extend 60 and Stop sends active false, both scoped to the entry",
+      JSON.stringify(calls.map((x) => x.data)) === JSON.stringify([
+        { channel: "space", extend: 60, entry_id: "E1" }, { channel: "space", active: false, entry_id: "E1" }]),
+      JSON.stringify(calls));
+    check("boost: a running boost ticks every 30 s and the tick stops at disconnect",
+      [...intervals.values()].length > 0 && (c.boostStrip.disconnect(), c.boostStrip._tick === null));
+  }
+  const capped = build(withBoost({ [SPACE_SW]: running(7.5, 10) }));
+  check("boost: +1 h is disabled within an hour of the eight-hour maximum",
+    /data-boost-extend="space" disabled/.test(dump(capped)));
+  capped.boostStrip.disconnect();
+  const ended = build(withBoost({ [DHW_SW]: { state: "on", attributes: {
+    started_at: new Date(now - 3 * 3600000).toISOString(), finishes_at: new Date(now - 60000).toISOString(), duration: "2:00:00" } } }));
+  check("boost: past its end, still on, the row reads Ending with Stop and no +1 h",
+    JSON.stringify(rowsOf(ended)) === JSON.stringify(["dhw:expiring"]) && /Ending…/.test(dump(ended))
+    && /data-boost-stop="dhw"/.test(dump(ended)) && !/data-boost-extend/.test(dump(ended)));
+  const blocked = build(withBoost({ [DHW_SW]: { state: "off", attributes: {} },
+    "switch.heat_pump_optimizer_block_dhw": { state: "on", attributes: {} },
+    [SPACE_SW]: { state: "off", attributes: {} },
+    "switch.heat_pump_optimizer_optimizer_active": { state: "on", attributes: { mode: "boost" } } }));
+  check("boost: a live block and the global boost mode each show a line on their row",
+    /Hot water is blocked; a boost lifts the block/.test(dump(blocked))
+    && /Boost mode is on for the whole plan/.test(dump(blocked)));
+  const sv = build(withBoost({ [SPACE_SW]: running(4, 60) }));
+  sv.hass = { states: withBoost({ [SPACE_SW]: running(4, 60) }), language: "sv-SE" };
+  check("boost: the row speaks the frontend's language", /Värmeboost/.test(dump(sv)) && /kvar · till/.test(dump(sv)));
+  sv.boostStrip.disconnect();
+  sv.hass = { states: withBoost({ [SPACE_SW]: running(4, 60) }), language: "en" };
+  const tables = vm.runInContext("STRINGS", ctx);
+  const boostKeys = Object.keys(tables.en).filter((k) => k.startsWith("boost.") || k === "editor.show_boost");
+  check("boost: every boost key is in en, sv and de",
+    boostKeys.length >= 14 && ["sv", "de"].every((l) => boostKeys.every((k) => typeof tables[l][k] === "string")),
+    boostKeys.join(","));
+}
+
 console.log(fails ? `\n${fails} CARD CHECK(S) FAILED` : "\nALL CARD CHECKS PASSED");
 process.exit(fails?1:0);
diff --git a/tests/card_browser.mjs b/tests/card_browser.mjs
index 402d404e50..3e1c4f5a15 100644
--- a/tests/card_browser.mjs
+++ b/tests/card_browser.mjs
@@ -188,6 +188,21 @@ function gridStates(plan) {
       attributes: { source: resolved && !sw ? "person.alice" : "none" } };
     return st;
   };
+  // The boost row (R11-OWNER-BOOST-DURATION): each switch "off" or "on" (an
+  // hour into four), the hot-water block and the global boost mode optional.
+  const boost = ({ dhw = "off", space = "off", block = false, mode = "auto" } = {}) => {
+    const st = planStates(plan);
+    const now = Date.now();
+    const sw = (m) => m === "on"
+      ? { state: "on", attributes: { started_at: new Date(now - HOUR).toISOString(),
+        finishes_at: new Date(now + 3 * HOUR).toISOString(), duration: "4:00:00" } }
+      : { state: "off", attributes: {} };
+    st["switch.heat_pump_optimizer_dhw_boost"] = sw(dhw);
+    st["switch.heat_pump_optimizer_boost_space"] = sw(space);
+    st["switch.heat_pump_optimizer_block_dhw"] = { state: block ? "on" : "off", attributes: {} };
+    st["switch.heat_pump_optimizer_optimizer_active"] = { state: "on", attributes: { mode } };
+    return st;
+  };
   const override = () => {
     const st = planStates(plan);
     const at = Date.parse(plan.dhw_plan.forecast[0].t) + 11 * HOUR;
@@ -269,6 +284,11 @@ function gridStates(plan) {
     S("history_unavailable", { states: planStates(plan), steps: [["cardClick"], ["history", 6]] }),
     S("wood_lane", { states: wood({ cheaper: false, show_whatif: true, ready: true, slots: [{ start: plan.space_plan.forecast[0].t,
       end: plan.space_plan.forecast[Math.min(4, plan.space_plan.forecast.length - 1)].t, source: "detected" }] }) }),
+    // The boost row: its pills with the block and boost-mode lines, a tapped
+    // pill's busy fill, and two countdowns with their bars and actions.
+    S("boost_off", { states: boost({ block: true, mode: "boost" }) }),
+    S("boost_starting", { states: boost(), service: "ok", steps: [["clickSel", ".boost-pill"]] }),
+    S("boost_running", { states: boost({ dhw: "on", space: "on" }) }),
     S("away_return", { states: away({ sw: true }), steps: [["cardClick"]] }),
     S("away_status", { states: away({ resolved: true }), steps: [["cardClick"]] }),
     S("setup_two_tank", { states: setupStates(qaTopologies().twoTank), steps: [["cardClick"], ["page", "setup"]] }),
diff --git a/tests/card_drift.mjs b/tests/card_drift.mjs
index 269e7d10ec..f1f6cf3266 100644
--- a/tests/card_drift.mjs
+++ b/tests/card_drift.mjs
@@ -205,6 +205,26 @@ const bigStates = () => {
   return st;
 };
 
+// The boost row (R11-OWNER-BOOST-DURATION): the two boost switches and the
+// optimizer switch on the plan sensors' device, at the twin ids. `space` and
+// `dhw` are "off", "on" (running, started an hour before the frozen clock for
+// `hours`), "ended" (on, its end passed) or absent (no switch).
+const boostPlanStates = (plan, now, { space = "off", dhw = "off", hours = 4 } = {}) => {
+  const st = planStates(plan);
+  const sw = (mode) => {
+    if (mode === "off") return { state: "off", attributes: {} };
+    const start = now - (mode === "ended" ? hours * HOUR + 60000 : HOUR);
+    return { state: "on", attributes: {
+      started_at: new Date(start).toISOString(),
+      finishes_at: new Date(start + hours * HOUR).toISOString(),
+      duration: `${hours}:00:00` } };
+  };
+  if (space) st["switch.heat_pump_optimizer_boost_space"] = sw(space);
+  if (dhw) st["switch.heat_pump_optimizer_dhw_boost"] = sw(dhw);
+  st["switch.heat_pump_optimizer_optimizer_active"] = { state: "on", attributes: { mode: "auto" } };
+  return st;
+};
+
 const STATES = [
   { name: "no_plan",
     drive: (s) => buildCard(s.Card, {}) },
@@ -565,6 +585,17 @@ const STATES = [
       c._onCardClick({});
       return c;
     } },
+  { name: "boost_off",
+    drive: (s) => buildCard(s.Card, boostPlanStates(s.plan, s.FROZEN)) },
+  { name: "boost_running",
+    drive: (s) => buildCard(s.Card, boostPlanStates(s.plan, s.FROZEN, { space: "on" })) },
+  { name: "boost_expiring",
+    drive: (s) => buildCard(s.Card, boostPlanStates(s.plan, s.FROZEN, { dhw: "ended", hours: 2 })) },
+  { name: "boost_no_dhw",
+    drive: (s) => buildCard(s.Card, boostPlanStates(s.plan, s.FROZEN, { dhw: null })) },
+  { name: "boost_running_sv",
+    drive: (s) => buildCard(s.Card, boostPlanStates(s.plan, s.FROZEN, { space: "on", dhw: "on" }),
+      {}, { language: "sv-SE" }) },
   { name: "editor_schema",
     drive: (s) => {
       const Editor = s.ctx.customElements.get(EDITOR_TAG);
diff --git a/tests/ci_budgets.json b/tests/ci_budgets.json
index 8425c49254..fef3f6431c 100644
--- a/tests/ci_budgets.json
+++ b/tests/ci_budgets.json
@@ -25,8 +25,8 @@
  "archscore.untyped_payload_keys": 0,
  "archscore.unused_boundary_imports": 0,
  "critical_path_minutes": 23.574,
- "reason": "script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
+ "reason": "script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
  "recorded_at": "96d8a05b21594b9df107588a80b46a9d245c0e17",
- "script_runs_full_case_pr": 72,
- "script_runs_per_push": 60
+ "script_runs_full_case_pr": 74,
+ "script_runs_per_push": 62
 }
diff --git a/tests/closures.json b/tests/closures.json
index ab4bcaa54e..f9753fe9be 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -639,6 +639,138 @@
    "tests/hastub/homeassistant/util/dt.py",
    "tests/profiles.py"
   ],
+  "tests/boost_duration.py": [
+   "custom_components/heatpump_optimizer/__init__.py",
+   "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
+   "custom_components/heatpump_optimizer/away.py",
+   "custom_components/heatpump_optimizer/batchmath.py",
+   "custom_components/heatpump_optimizer/battery.py",
+   "custom_components/heatpump_optimizer/boost.py",
+   "custom_components/heatpump_optimizer/circulation.py",
+   "custom_components/heatpump_optimizer/comfort_band.py",
+   "custom_components/heatpump_optimizer/comfort_floor.py",
+   "custom_components/heatpump_optimizer/comfort_learning.py",
+   "custom_components/heatpump_optimizer/config_flow.py",
+   "custom_components/heatpump_optimizer/const.py",
+   "custom_components/heatpump_optimizer/coordinator.py",
+   "custom_components/heatpump_optimizer/currency.py",
+   "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/debugger.py",
+   "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_charges.py",
+   "custom_components/heatpump_optimizer/dhw_draws.py",
+   "custom_components/heatpump_optimizer/dhw_learning.py",
+   "custom_components/heatpump_optimizer/dhw_planner.py",
+   "custom_components/heatpump_optimizer/dhw_schedule.py",
+   "custom_components/heatpump_optimizer/dhw_start.py",
+   "custom_components/heatpump_optimizer/diagnosis.py",
+   "custom_components/heatpump_optimizer/disinfection.py",
+   "custom_components/heatpump_optimizer/draw_range.py",
+   "custom_components/heatpump_optimizer/drift.py",
+   "custom_components/heatpump_optimizer/driving_grade.py",
+   "custom_components/heatpump_optimizer/duty_ledger.py",
+   "custom_components/heatpump_optimizer/duty_legs.py",
+   "custom_components/heatpump_optimizer/duty_switch.py",
+   "custom_components/heatpump_optimizer/early_cutoff.py",
+   "custom_components/heatpump_optimizer/entity.py",
+   "custom_components/heatpump_optimizer/entry_config.py",
+   "custom_components/heatpump_optimizer/external_heat.py",
+   "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/flow_anchor.py",
+   "custom_components/heatpump_optimizer/flow_lift.py",
+   "custom_components/heatpump_optimizer/flow_limit.py",
+   "custom_components/heatpump_optimizer/flow_meter.py",
+   "custom_components/heatpump_optimizer/freq_control.py",
+   "custom_components/heatpump_optimizer/frost_hold.py",
+   "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_curve.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/inputs.py",
+   "custom_components/heatpump_optimizer/issues.py",
+   "custom_components/heatpump_optimizer/learner_progress.py",
+   "custom_components/heatpump_optimizer/learning_freeze.py",
+   "custom_components/heatpump_optimizer/ledger.py",
+   "custom_components/heatpump_optimizer/legionella.py",
+   "custom_components/heatpump_optimizer/log_latch.py",
+   "custom_components/heatpump_optimizer/manual_plan.py",
+   "custom_components/heatpump_optimizer/mixing_valve.py",
+   "custom_components/heatpump_optimizer/modbus_prefill.py",
+   "custom_components/heatpump_optimizer/name_match.py",
+   "custom_components/heatpump_optimizer/narrative.py",
+   "custom_components/heatpump_optimizer/number_restore.py",
+   "custom_components/heatpump_optimizer/off_restore.py",
+   "custom_components/heatpump_optimizer/open_meteo.py",
+   "custom_components/heatpump_optimizer/optimizer.py",
+   "custom_components/heatpump_optimizer/payload.py",
+   "custom_components/heatpump_optimizer/plan_slots.py",
+   "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/power_guard.py",
+   "custom_components/heatpump_optimizer/prefill_offer.py",
+   "custom_components/heatpump_optimizer/presets.py",
+   "custom_components/heatpump_optimizer/price_model.py",
+   "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/pump_arbiter.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
+   "custom_components/heatpump_optimizer/pump_schedule.py",
+   "custom_components/heatpump_optimizer/pump_signals.py",
+   "custom_components/heatpump_optimizer/pv.py",
+   "custom_components/heatpump_optimizer/quick_setup.py",
+   "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
+   "custom_components/heatpump_optimizer/room_history.py",
+   "custom_components/heatpump_optimizer/room_record.py",
+   "custom_components/heatpump_optimizer/rooms.py",
+   "custom_components/heatpump_optimizer/running_signal.py",
+   "custom_components/heatpump_optimizer/runs.py",
+   "custom_components/heatpump_optimizer/services.py",
+   "custom_components/heatpump_optimizer/setpoint_check.py",
+   "custom_components/heatpump_optimizer/slab_seed.py",
+   "custom_components/heatpump_optimizer/slot_drivers.py",
+   "custom_components/heatpump_optimizer/snapshots.py",
+   "custom_components/heatpump_optimizer/solve_gate.py",
+   "custom_components/heatpump_optimizer/store.py",
+   "custom_components/heatpump_optimizer/supply_hold.py",
+   "custom_components/heatpump_optimizer/switch.py",
+   "custom_components/heatpump_optimizer/sysid.py",
+   "custom_components/heatpump_optimizer/tariff.py",
+   "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/wear.py",
+   "custom_components/heatpump_optimizer/whatif.py",
+   "custom_components/heatpump_optimizer/wood_fuel.py",
+   "tests/boost_duration.py",
+   "tests/harness.py",
+   "tests/hastub/homeassistant/__init__.py",
+   "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/mqtt.py",
+   "tests/hastub/homeassistant/components/recorder/__init__.py",
+   "tests/hastub/homeassistant/components/recorder/history.py",
+   "tests/hastub/homeassistant/components/switch.py",
+   "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/const.py",
+   "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/data_entry_flow.py",
+   "tests/hastub/homeassistant/exceptions.py",
+   "tests/hastub/homeassistant/helpers/__init__.py",
+   "tests/hastub/homeassistant/helpers/aiohttp_client.py",
+   "tests/hastub/homeassistant/helpers/config_validation.py",
+   "tests/hastub/homeassistant/helpers/device_registry.py",
+   "tests/hastub/homeassistant/helpers/entity.py",
+   "tests/hastub/homeassistant/helpers/entity_platform.py",
+   "tests/hastub/homeassistant/helpers/entity_registry.py",
+   "tests/hastub/homeassistant/helpers/event.py",
+   "tests/hastub/homeassistant/helpers/issue_registry.py",
+   "tests/hastub/homeassistant/helpers/selector.py",
+   "tests/hastub/homeassistant/helpers/storage.py",
+   "tests/hastub/homeassistant/helpers/translation.py",
+   "tests/hastub/homeassistant/helpers/typing.py",
+   "tests/hastub/homeassistant/helpers/update_coordinator.py",
+   "tests/hastub/homeassistant/loader.py",
+   "tests/hastub/homeassistant/util/__init__.py",
+   "tests/hastub/homeassistant/util/dt.py"
+  ],
   "tests/card.mjs": [
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
@@ -5147,6 +5279,7 @@
    "dev/audit/harnesses/agreement_two_pr.mjs",
    "dev/audit/harnesses/archscore_layering_seam_census.py",
    "dev/audit/harnesses/archscore_shape_family_coverage.py",
+   "dev/audit/harnesses/boost_duration_mutants.py",
    "dev/audit/harnesses/boost_press_tail_walk.py",
    "dev/audit/harnesses/boost_replay_fork_parity.py",
    "dev/audit/harnesses/boost_tail_mutants.py",
@@ -6814,6 +6947,10 @@
    "rc": 0,
    "seconds": 341.1
   },
+  "tests/boost_duration.py": {
+   "rc": 0,
+   "seconds": 0.9
+  },
   "tests/card.mjs": {
    "rc": 0,
    "seconds": 80.4
diff --git a/tests/entities.py b/tests/entities.py
index 41929e8bf7..2d5c43f9fe 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -16718,6 +16718,15 @@ R.check("run_optimization reaches the coordinator", "run_optimization" in _svc_l
 _svc_call(const.SERVICE_SET_AWAY, {"active": True})
 R.check("set_away reaches the coordinator", "set_away" in _svc_log)
 
+_svc_call(const.SERVICE_SET_BOOST, {"channel": "space", "duration": 240})
+R.check(
+    "set_boost holds a four-hour space boost on the coordinator",
+    _boost_mod.held_for(_svc_coord).length_of("space").total_seconds() == 4 * 3600
+    and "space" in _boost_mod.held_for(_svc_coord).until,
+    str(_boost_mod.held_for(_svc_coord)),
+)
+_svc_call(const.SERVICE_SET_BOOST, {"channel": "space", "active": False})
+
 _svc_call(const.SERVICE_SET_MODE, {"mode": "economy"})
 R.check(
     "set_mode changes the coordinator mode",
@@ -17174,6 +17183,7 @@ _svc_covered = {
     const.SERVICE_RUN_OPTIMIZATION,
     const.SERVICE_SET_MODE,
     const.SERVICE_SET_AWAY,
+    const.SERVICE_SET_BOOST,
     const.SERVICE_SET_THERMAL_PARAMS,
     const.SERVICE_SIMULATE_PLAN,
     const.SERVICE_ASSIGN_ENTITY,
diff --git a/tests/features.py b/tests/features.py
index 5e2ebc275e..5fdf031043 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -28851,7 +28851,7 @@ R.check(
 _HPO_SERVICE_MAP = {
     "run_optimization": "handle_run_optimization",
     "set_mode": "handle_set_mode",
-    "set_away": "handle_set_away",
+    "set_away": "handle_set_away", "set_boost": "handle_set_boost",
     "set_thermal_parameters": "handle_set_thermal_params",
     "simulate_plan": "handle_simulate_plan",
     "assign_entity": "handle_assign_entity",
@@ -42772,8 +42772,8 @@ _ET_KEYS = {
     "apply_schedule_comfort_band_violation": {"violations"},
     "apply_schedule_dhw_min_no_deadband": {"minimum", "setpoint", "ceiling"},
     "manual_plan_invalid_expires_at": {"expires_at"},
-    "away_invalid_return_time": {"return_time"},
-    "manual_plan_invalid_slots": {"error"},
+    "away_invalid_return_time": {"return_time"}, "boost_no_hot_water": {"entry_ids"},
+    "manual_plan_invalid_slots": {"error"}, "boost_invalid_duration": {"field", "value", "min", "max"},
     "run_optimization_no_prices": {"entry_ids"},
     # D10-s1-02: the system-identification press's two refusals.
     "system_identification_disabled": {"entry_ids"},
@@ -42878,7 +42878,7 @@ import voluptuous as _ger_vol  # noqa: E402
 
 #: The fields an action's schema requires; any other's smallest payload is {}.
 _GER_REQUIRED = {
-    "set_mode": {"mode": "auto"}, "set_away": {"active": True},
+    "set_mode": {"mode": "auto"}, "set_away": {"active": True}, "set_boost": {"channel": "space"},
     "debug_collect": {"action": "status"},
     "assign_entity": {"key": "outdoor_temp_entity", "entity_id": ""},
     "apply_topology": {"layout": "no_valve"},
@@ -89381,11 +89381,11 @@ _bt_nested.set(boost_mod.CHANNEL_SPACE, False, NOW + timedelta(hours=3, seconds=
 R.check(
     "a 38 s boost cancelled owes the floor tail from its end and sums its 38 s; a window "
     "run to its end settles 12 h from that end (null control); a click inside a long "
-    "tail adds to it, so the full tail runs again from the click's end",
+    "tail adds to it, so the 2 h 38 s sum's tail (12 h 114 s) runs from the click's end",
     _bt_click.space_settle_until == NOW + timedelta(seconds=38) + timedelta(hours=1.5)
     and _bt_click.space_boosted == timedelta(seconds=38)
     and _bt_full.space_settle_until == NOW + timedelta(hours=boost_mod.BOOST_HOURS) + boost_mod.SPACE_SETTLE_TAIL
-    and _bt_nested.space_settle_until == NOW + timedelta(hours=3, seconds=38) + boost_mod.SPACE_SETTLE_TAIL,
+    and round((_bt_nested.space_settle_until - NOW - timedelta(hours=3, seconds=38)).total_seconds()) == 43314,
     f"{_bt_click.space_settle_until} {_bt_full.space_settle_until} {_bt_nested.space_settle_until}",
 )
 _bt_restored = boost_mod.BoostState(until={boost_mod.CHANNEL_SPACE: NOW + timedelta(hours=1)})
@@ -89412,10 +89412,10 @@ R.check(
 _bt_store = _he_store._tries().get("boost", {})
 _bt_hdom = _bt_store.get("space_settle", {}).get("boosted_h", {}).get("")
 R.check(
-    "the boost store declares the settling tail's lead past the overlay's two hours, and a "
+    "the boost store declares the settling tail's lead past the longest overlay, and a "
     "boosted sum of any length from zero, or unknown; a negative one is out of its domain",
     getattr(_bt_store.get("space_settle", {}).get("until", {}).get(""), "ahead_h", None)
-    == _fb_const.BOOST_SPACE_SETTLE_TAIL_HOURS
+    == _fb_const.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS
     and [_he_store.in_domain(_bt_hdom, v) for v in (0.0, 0.5, None, -0.1)] == [True, True, True, False],
     f"{_bt_store.get('space_settle')}",
 )
@@ -89541,8 +89541,8 @@ _bt_mode_seen.note_mode(True, NOW - timedelta(minutes=30))
 _bt_mode_seen.note_mode(False, NOW)
 R.check(
     "a boost mode restored with no start leaves an unknown sum when left; one seen to "
-    "start sums its own length and owes its tail; the unknown one owes the full tail",
-    _bt_mode_restored.space_settle_until == NOW + boost_mod.SPACE_SETTLE_TAIL
+    "start sums its own length and owes its tail; the unknown one owes the longest, 20.32 h",
+    round((_bt_mode_restored.space_settle_until - NOW).total_seconds() / 3600, 2) == 20.32
     and _bt_mode_restored.space_boosted is None
     and _bt_mode_seen.space_settle_until == NOW + boost_mod.settle_tail(timedelta(minutes=30))
     and boost_mod.settle_tail(timedelta(minutes=30)) < boost_mod.SPACE_SETTLE_TAIL
@@ -89591,7 +89591,7 @@ R.check(
 # (f) A tail further ahead than its declared look-ahead (a clock stepped back)
 # is bounded by the store to that look-ahead, not trusted; one inside it loads
 # unchanged. Null control: the same stamp under the overlay's own field is held
-# to the store's two-hour lead.
+# to the store's eight-hour lead (the longest boost).
 _bt_bound = NOW + boost_mod._MAX_LEAD
 _bt_far = (NOW + timedelta(hours=30)).isoformat()
 _bt_near = (NOW + timedelta(hours=11)).isoformat()
@@ -89603,7 +89603,7 @@ _bt_kept = _he_store._bound_instants(
 R.check(
     "a persisted tail past its declared look-ahead is bounded to it; one inside loads unchanged",
     _bt_loaded["space_settle"]["until"]
-    == (_bt_bound + timedelta(hours=_fb_const.BOOST_SPACE_SETTLE_TAIL_HOURS)).isoformat()
+    == (_bt_bound + timedelta(hours=_fb_const.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS)).isoformat()
     and _bt_loaded["space"]["until"] == _bt_bound.isoformat()
     and _bt_kept["space_settle"]["until"] == _bt_near,
     f"{_bt_loaded} {_bt_kept}",
@@ -89695,10 +89695,10 @@ R.check(
 _bt_tails = {m: boost_mod.settle_tail(None if m is None else timedelta(minutes=m)).total_seconds() / 3600
              for m in (None, 0, 10, 30, 60, 90, 120, 180)}
 R.check(
-    "the scaled tail: floor 1.5 h to 10 min, 3.68 h at 30 min, 7.84 h at 60 min, "
-    "10.27 h at 90 min, 12 h from the window's 2 h on and for an unknown length",
+    "the scaled tail: floor 1.5 h to 10 min, 3.68 h at 30 min, 7.84 h at 60 min, 10.27 h at "
+    "90 min, 12 h at 2 h, 14.43 h at 3 h, and 20.32 h (BOOST_MAX's) for an unknown length",
     {m: round(v, 2) for m, v in _bt_tails.items()}
-    == {None: 12.0, 0: 1.5, 10: 1.5, 30: 3.68, 60: 7.84, 90: 10.27, 120: 12.0, 180: 12.0},
+    == {None: 20.32, 0: 1.5, 10: 1.5, 30: 3.68, 60: 7.84, 90: 10.27, 120: 12.0, 180: 14.43},
     f"{_bt_tails}",
 )
 
@@ -89745,9 +89745,9 @@ R.check(
     "boost's tail, so the live boost adds to it, over both surfaces",
     _bt_x1_mid == (_bt_x1_tail, 3 * _bt_20)
     and _bt_x1.space_boosted == 3 * _bt_20 + timedelta(minutes=110)
-    and _bt_x1.space_settle_until == _bt_x1_tail + timedelta(minutes=50) + boost_mod.SPACE_SETTLE_TAIL
+    and round((_bt_x1.space_settle_until - _bt_x1_tail).total_seconds() / 3600, 2) == 14.92  # 50 min + 14.09 h
     and _bt_x2.space_boosted == _bt_20 + timedelta(hours=14) - timedelta(minutes=21)
-    and _bt_x2.space_settle_until == NOW + timedelta(hours=14) + boost_mod.SPACE_SETTLE_TAIL,
+    and round((_bt_x2.space_settle_until - NOW).total_seconds() / 3600, 2) == 34.32,  # 14 h + 20.32 h
     f"{_bt_x1_mid} {_bt_x1} {_bt_x2}",
 )
 
@@ -89772,17 +89772,17 @@ R.check(
 
 # X7: ``settle`` never shortens a running tail (an end stamped before a clock
 # step back); a later end lengthens it, even by half a second (null control).
-# The sum starts at a full window, so both settles owe the full tail and the
-# half second is the only difference between the two ends (P3's scaled tail).
-_bt_x7 = boost_mod.BoostState(space_settle_until=NOW + boost_mod.SPACE_SETTLE_TAIL,
-                              space_boosted=timedelta(hours=2))
+# The sum starts at BOOST_MAX, so both settles owe the longest tail and the
+# half second is the only difference between the two ends (remedy A's cap).
+_bt_x7 = boost_mod.BoostState(space_settle_until=NOW + timedelta(hours=_fb_const.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS),
+                              space_boosted=timedelta(hours=8))
 _bt_x7.settle(NOW - timedelta(hours=1), NOW - timedelta(hours=2))
 _bt_x7_kept = _bt_x7.space_settle_until
 _bt_x7.settle(NOW + timedelta(milliseconds=500), NOW)
 R.check(
     "a settle ending before the running tail's end leaves it; one ending later moves it",
-    _bt_x7_kept == NOW + boost_mod.SPACE_SETTLE_TAIL
-    and _bt_x7.space_settle_until == NOW + timedelta(milliseconds=500) + boost_mod.SPACE_SETTLE_TAIL,
+    _bt_x7_kept == NOW + timedelta(hours=_fb_const.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS)
+    and _bt_x7.space_settle_until == NOW + timedelta(milliseconds=500, hours=_fb_const.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS),
     f"{_bt_x7_kept} {_bt_x7}",
 )
 
@@ -98112,11 +98112,11 @@ _p3_press = _p3_h.freeze_end()
 R.check(
     "P3 end: none with no boost; a live overlay ends its window plus the tail its whole "
     "window owes; a cancel after 10 min moves it earlier (the 1.5 h floor from the cancel); "
-    "a second press moves it later again, to the new window's end plus the summed tail",
+    "a second press moves it later, to its window's end plus the summed 2 h 10 min's tail (14.81 h on)",
     _p3_none is None
     and _p3_live == NOW + _p3_td(hours=boost_mod.BOOST_HOURS) + boost_mod.SPACE_SETTLE_TAIL
     and _p3_cancel == NOW + _p3_td(minutes=10) + _p3_td(hours=1.5) < _p3_live
-    and _p3_press == NOW + _p3_td(minutes=20, hours=boost_mod.BOOST_HOURS) + boost_mod.SPACE_SETTLE_TAIL > _p3_cancel,
+    and round((_p3_press - NOW).total_seconds() / 3600, 2) == 14.81 and _p3_press > _p3_cancel,
     f"{_p3_none} {_p3_live} {_p3_cancel} {_p3_press}",
 )
 class _P3Coord:
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index 76f7057eca..84abc1128b 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -25,6 +25,17 @@
 # next branch restates its own footprint, claims included.
 #
 
+# R11-OWNER-BOOST-DURATION: the boost row. New states, so the base card renders
+# them with no row and only the row (and its own <style>, emitted with it) is
+# the diff; every state without a boost switch is identical. editor_schema
+# gains the show_boost toggle and its default.
+boost_off  # R11-OWNER-BOOST-DURATION: two rows of 2/4/6/8 h pills where the base draws none
+boost_running  # R11-OWNER-BOOST-DURATION: a running space boost's countdown, bar, +1 h and Stop
+boost_expiring  # R11-OWNER-BOOST-DURATION: a hot-water boost past its end reads Ending… with Stop
+boost_no_dhw  # R11-OWNER-BOOST-DURATION: no hot-water boost switch, so only the heating row
+boost_running_sv  # R11-OWNER-BOOST-DURATION: both rows running, in Swedish
+editor_schema  # R11-OWNER-BOOST-DURATION: the editor gains show_boost, default true
+
 # R10-SCORES (#2258): a sub-score published as null renders as "—" and the
 # reason the coordinator names in `reasons` (here none is published, so the
 # fallback "No evidence yet"), in both the hover and the breakdown panel. Only
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.0140dbcd.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.0140dbcd.json
deleted file mode 100644
index a8042da6ca..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.0140dbcd.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.expire GUARD_OFF 0140dbcd",
-  "killed_by": "tests/boost_drift_replay.py",
-  "old": "                if channel == CHANNEL_SPACE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 82d1f47f20c0557f6898f843960eaa64bb20cbfd: GUARD_OFF (`if False:`) took tests/boost_drift_replay.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.2e90085b.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.2e90085b.json
deleted file mode 100644
index 6b50d9abf6..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.2e90085b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.expire GUARD_OFF 2e90085b",
-  "killed_by": "tests/features.py",
-  "old": "            if utc_elapsed_seconds(end, now) <= 0:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 90335cbd6ee6a0e4423cd1effc2c8c962e2ac0a0: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.733ed875.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.733ed875.json
deleted file mode 100644
index be6cc16b7b..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.733ed875.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.expire GUARD_OFF 733ed875",
-  "killed_by": "tests/features.py",
-  "old": "            elif utc_elapsed_seconds(end, now) > _MAX_LEAD.total_seconds():",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 90335cbd6ee6a0e4423cd1effc2c8c962e2ac0a0: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/interval_boosted.CMP_BOUND.a7932f63.json b/tests/mutation_ledger/killed_by/boost.py/interval_boosted.CMP_BOUND.a7932f63.json
deleted file mode 100644
index 6c1606beb2..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/interval_boosted.CMP_BOUND.a7932f63.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:interval_boosted CMP_BOUND a7932f63",
-  "killed_by": "tests/boost_drift_replay.py",
-  "old": "    return utc_elapsed_seconds(utc_shift(end, -_MAX_LEAD), now) < 0",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 82d1f47f20c0557f6898f843960eaa64bb20cbfd: CMP_BOUND (`return utc_elapsed_seconds(utc_shift(end, -_MAX_LEAD), now) <= 0`) took tests/boost_drift_replay.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/settle_tail.GUARD_OFF.83178048.json b/tests/mutation_ledger/killed_by/boost.py/settle_tail.GUARD_OFF.83178048.json
deleted file mode 100644
index cd148aeceb..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/settle_tail.GUARD_OFF.83178048.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:settle_tail GUARD_OFF 83178048",
-  "killed_by": "tests/features.py",
-  "old": "    if boosted is None or boosted >= _BOOST_WINDOW:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch._press.GUARD_OFF.6c64616d.json b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch._press.GUARD_OFF.6c64616d.json
deleted file mode 100644
index bceb89946d..0000000000
--- a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch._press.GUARD_OFF.6c64616d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/switch.py:TimedDutySwitch._press GUARD_OFF 6c64616d",
-  "killed_by": "tests/block_duty.py",
-  "old": "        if self._block:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.9443f0ad.json b/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.9443f0ad.json
deleted file mode 100644
index 2b75316b98..0000000000
--- a/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.9443f0ad.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:<module> CLAMP_DROP 9443f0ad",
-  "old": "_MAX_LEAD = timedelta(hours=max(BOOST_HOURS, BLOCK_HOURS))",
-  "reason": "Equivalent (CLAMP_DROP, max dropped to its first argument). BOOST_HOURS and BLOCK_HOURS are both 2, so max(BOOST_HOURS, BLOCK_HOURS) is BOOST_HOURS. The mutant `_MAX_LEAD = timedelta(hours=(BOOST_HOURS))` is the same two hours. tests/block_duty.py asserts both constants and `_MAX_LEAD` are two hours.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.fb79e093.json b/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.fb79e093.json
new file mode 100644
index 0000000000..5274dbf94f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.fb79e093.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:<module> CLAMP_DROP fb79e093",
+  "old": "_MAX_LEAD = max(BOOST_MAX, _BLOCK_LEAD)",
+  "reason": "Equivalent (CLAMP_DROP, max dropped to its first argument). BOOST_MAX is eight hours (const.BOOST_MAX_HOURS) and _BLOCK_LEAD two (BLOCK_HOURS), so max(BOOST_MAX, _BLOCK_LEAD) is BOOST_MAX and the mutant `_MAX_LEAD = (BOOST_MAX)` is the same eight hours. Re-triaged by hand for R11-OWNER-BOOST-DURATION, replacing 9443f0ad, whose equivalence held because both constants were two hours. tests/block_duty.py asserts _MAX_LEAD == BOOST_MAX == 8 h and _BLOCK_LEAD == 2 h, so a BOOST_MAX below BLOCK_HOURS fails there before this triage can mislead.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/BoostState.expire.CMP_BOUND.2e90085b.json b/tests/mutation_ledger/survivor_triage/boost.py/BoostState.expire.CMP_BOUND.2e90085b.json
deleted file mode 100644
index efd94d086f..0000000000
--- a/tests/mutation_ledger/survivor_triage/boost.py/BoostState.expire.CMP_BOUND.2e90085b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.expire CMP_BOUND 2e90085b",
-  "old": "            if utc_elapsed_seconds(end, now) <= 0:",
-  "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --drain` against 0c298f6b542e6efa4c93941700b3a23b859f3f9a: CMP_BOUND (`if utc_elapsed_seconds(end, now) < 0:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
-  "verdict": "gap"
-}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/BoostState.extend.CMP_BOUND.fff63982.json b/tests/mutation_ledger/survivor_triage/boost.py/BoostState.extend.CMP_BOUND.fff63982.json
new file mode 100644
index 0000000000..c785470e28
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/boost.py/BoostState.extend.CMP_BOUND.fff63982.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.extend CMP_BOUND fff63982",
+  "old": "        if utc_elapsed_seconds(until, cap) > 0:",
+  "reason": "Equivalent (CMP_BOUND, `> 0` to `>= 0`). R11-OWNER-BOOST-DURATION, triaged by hand. The arms differ only when the extended end and the cap are the same instant; the mutant's arm then assigns `until = cap`, the value until already holds, so the end and the length set after it are the same either way. tests/boost_duration.py's cap check (an extension past BOOST_MAX lands on start + 8 h) kills the GUARD_OFF mutant on this line.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/interval_boosted.RETURN_DEL.a7932f63.json b/tests/mutation_ledger/survivor_triage/boost.py/interval_boosted.RETURN_DEL.a7932f63.json
deleted file mode 100644
index 352707eccf..0000000000
--- a/tests/mutation_ledger/survivor_triage/boost.py/interval_boosted.RETURN_DEL.a7932f63.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:interval_boosted RETURN_DEL a7932f63",
-  "old": "    return utc_elapsed_seconds(utc_shift(end, -_MAX_LEAD), now) < 0",
-  "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 82d1f47f20c0557f6898f843960eaa64bb20cbfd: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
-  "verdict": "gap"
-}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.83178048.json b/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.83178048.json
deleted file mode 100644
index 0f46ede629..0000000000
--- a/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.83178048.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:settle_tail CMP_BOUND 83178048",
-  "old": "    if boosted is None or boosted >= _BOOST_WINDOW:",
-  "reason": "Equivalent (CMP_BOUND, `>=` to `>`). Survival measured by `mutation_table.py --pin-killed --base origin/main` at c90588dcf4. The arms differ only when boosted equals _BOOST_WINDOW. The mutant then falls through to the formula, max(_SETTLE_FLOOR, SPACE_SETTLE_TAIL + _SETTLE_TAU * log(boosted / _BOOST_WINDOW)). boosted / _BOOST_WINDOW is exactly 1.0 for equal timedeltas and math.log(1.0) is exactly 0.0, so the formula returns SPACE_SETTLE_TAIL, the value the guard returns. Measured: settle_tail's formula arm at a 2 h sum equals the 12 h tail, compared with ==.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.f5107a57.json b/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.f5107a57.json
new file mode 100644
index 0000000000..b24a6b8ff2
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/boost.py/settle_tail.CMP_BOUND.f5107a57.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:settle_tail CMP_BOUND f5107a57",
+  "old": "    if boosted is None or boosted >= BOOST_MAX:",
+  "reason": "Equivalent (CMP_BOUND, `>=` to `>`). The arms differ only when boosted equals BOOST_MAX; the mutant then falls through to max(_SETTLE_FLOOR, SPACE_SETTLE_TAIL + _SETTLE_TAU * log(BOOST_MAX / _BOOST_WINDOW)), the formula the cap _SETTLE_CAP (const.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS) is derived from. Measured for R11-OWNER-BOOST-DURATION: the formula arm at an eight-hour sum and _SETTLE_CAP are both 20:19:03.958200, compared with == (True). Replaces 83178048, the same reasoning at the two-hour window the guard capped before remedy A.",
+  "verdict": "equivalent"
+}
diff --git a/tests/run.sh b/tests/run.sh
index f2563ece34..f434b46216 100755
--- a/tests/run.sh
+++ b/tests/run.sh
@@ -609,6 +609,8 @@ lane_units() {
   # selectable script left out of every lane fails the gate twice: unwired
   # at the start, and never-ran at the accounting.
   run "$PYTHON" tests/block_duty.py
+  # R11-OWNER-BOOST-DURATION: a boost of the chosen length, without a solve.
+  run "$PYTHON" tests/boost_duration.py
   # #1413: derive the claim set from the reader docs and the fact set from
   # code, fail-closed on a contradiction -- the stale-prose class (D5-01/D6-01/
   # D6-03). Own script so the claim shapes are scanned, not enumerated.

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
