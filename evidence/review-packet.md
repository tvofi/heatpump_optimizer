# Review packet #4786
head: 5e02db0fa7f53ac792b8017ee181992d79453bdf
base: 488b1e37c3fed5c07f7e40ee70c843d9d2dd4406

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=156411003823 success
arch-score / arch-score id=156430200202 success
budget-raise-gate / budget-raise-gate id=156430191625 success
cancel-superseded id=156430147668 success
codeql id=156430149041 skipped
codeql / Analyze (actions) id=156410904314 success
codeql / Analyze (javascript-typescript) id=156410904346 success
codeql / Analyze (python) id=156410904345 success
gate id=156430147533 success
governance id=156430148350 skipped
governance / env-matrix id=156410904540 success
governance / instrument-self-tests id=156410904472 success
governance / policy-docs id=156410904611 success
governance / record id=156410906811 skipped
governance / wave-script id=156410904548 success
hassfest id=156430148884 skipped
hassfest / hassfest id=156410904449 success
kernel-points id=156430148625 skipped
pr-contract id=156430149294 skipped
pr-contract / pr-contract id=156428895048 success
prelude id=156430147993 success
sweep-self id=156430647140 skipped
tests id=156430148707 skipped
tests / arch-instrument id=156411408513 success
tests / briefs id=156410904564 success
tests / browser id=156411408540 success
tests / ci-ratchet id=156428403520 skipped
tests / claims-autofix id=156419380802 skipped
tests / closure-scope id=156410904514 success
tests / closures id=156411408574 success
tests / closures-autofix id=156426927027 skipped
tests / coverage id=156411408503 success
tests / coverage-ratchet id=156428401376 success
tests / fast (3.14, 1/3) id=156411408578 success
tests / fast (3.14, 2/3) id=156411408541 success
tests / fast (3.14, 3/3) id=156411408607 success
tests / graders-head-copy id=156428401478 success
tests / lane-proofs id=156428401358 success
tests / mutation id=156410904436 success
tests / mutation-autofix id=156411351283 skipped
tests / mutation-pins id=156411350267 skipped
tests / nightly-ha id=156411410826 skipped
tests / nightly-status id=156410904544 failure
tests / replay id=156411410013 skipped
tests / typing id=156411408542 success
validate id=156430149176 skipped
validate / validate-hacs id=156410904437 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4786's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item c9a3edc9: dismissed:no live roster group, carry file or issue owns the routing cadence, and a fixer seat may not file or cut one for it; recorded here for the orchestrator's dispatch
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/mutation_table.py --routing --today 2026-12-20 --live-groups <live.json>
             `tests/mutation_table.py` is in the tree at this head
  unverified git diff 93a8170c...HEAD -- tests/mutation_survivors.json | grep '^[-+] ' | grep -cv '"owner": "debt:D3-s[123]",\?$'
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=93a8170c ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 4 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4786.md b/dev/programme/delivery/4786.md
new file mode 100644
index 0000000000..e2bb06ba61
--- /dev/null
+++ b/dev/programme/delivery/4786.md
@@ -0,0 +1 @@
+- [#4786](https://github.com/tvofi/heatpump_optimizer/pull/4786) — **open**, mutation survivors: route the ones mutation-ledger-push refuses (R11-MUTATION-SURVIVOR-ROUTING)
diff --git a/tests/mutation_survivors.json b/tests/mutation_survivors.json
index f9bb8e3c67..0ba68485dd 100644
--- a/tests/mutation_survivors.json
+++ b/tests/mutation_survivors.json
@@ -8,6 +8,7 @@
   "custom_components/heatpump_optimizer/__init__.py:_take_fresh_handover GUARD_OFF 4adf9e60": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "    if payload is None or stamped_at is None:",
+    "owner": "debt:D3-s2",
     "run": "48909542871",
     "since": "2026-12-12"
   },
@@ -38,6 +39,7 @@
   "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.power_ratio CMP_BOUND 98302b98": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "        usable = pred > 0.05",
+    "owner": "debt:D3-s2",
     "run": "49686986745",
     "since": "2026-12-16"
   },
@@ -50,30 +52,35 @@
   "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.score_lead_predictions GUARD_OFF 69506636": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "            if not np.isfinite(predicted):",
+    "owner": "debt:D3-s2",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.score_lead_predictions GUARD_OFF 8e9c2585": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        if not np.isfinite(actual_temp):",
+    "owner": "debt:D3-s2",
     "run": "49188968197",
     "since": "2026-12-14"
   },
   "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.sigma CMP_BOUND 19359fcf": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "                or distance < best[0] - 1e-12",
+    "owner": "debt:D3-s2",
     "run": "49048856515",
     "since": "2026-12-13"
   },
   "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.sigma CMP_BOUND bf74f254": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "                or (abs(distance - best[0]) <= 1e-12 and lead > best[2])",
+    "owner": "debt:D3-s2",
     "run": "50470003755",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.summary CMP_BOUND bda88ffb": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "                if self.lead_counts.get(lead, 0) > 0",
+    "owner": "debt:D3-s2",
     "run": "50561151761",
     "since": "2026-12-20"
   },
@@ -86,18 +93,21 @@
   "custom_components/heatpump_optimizer/away.py:<module> CONST 7356eb30": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "RECOVERY_MARGIN_HOURS = 1.0",
+    "owner": "debt:D3-s3",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/away.py:<module> CONST b7423065": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "MAX_RECOVERY_HOURS = 24.0",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/away.py:<module> GUARD_OFF e1433e05": {
     "head": "160bfb8ce23adde1a0d0dfc4456c3d3eb7c952ae",
     "old": "if TYPE_CHECKING:",
+    "owner": "debt:D3-s3",
     "run": "50458946796",
     "since": "2026-12-19"
   },
@@ -116,6 +126,7 @@
   "custom_components/heatpump_optimizer/away.py:_apply_return GUARD_OFF 11cbb614": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if return_time.tzinfo is None and now.tzinfo is not None:",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
@@ -128,12 +139,14 @@
   "custom_components/heatpump_optimizer/away.py:_holiday_span CMP_BOUND db3d0dd6": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "    if end.time() == datetime.min.time() and end > start:",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/away.py:_migrate_helpers BOOLOP 0d336c3f": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "    if mig[\"drop_presence\"] and CONF_AWAY_PRESENCE_ENTITY in options:",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
@@ -146,24 +159,28 @@
   "custom_components/heatpump_optimizer/away.py:estimate_recovery_hours CLAMP_DROP ec18fd28": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "    steps = max(1, int(round(MAX_RECOVERY_HOURS / max(step_hours, 1e-3))))",
+    "owner": "debt:D3-s3",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/away.py:estimate_recovery_hours CMP_BOUND 0f2ad31a": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "    if target_temp - float(thermal_state.room_temperature) <= 0.05:",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/away.py:estimate_recovery_hours CMP_BOUND 2a14280f": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "        if sim.room_temperature >= target_temp:",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/away.py:estimate_recovery_hours GUARD_OFF 2a14280f": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        if sim.room_temperature >= target_temp:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
@@ -176,12 +193,14 @@
   "custom_components/heatpump_optimizer/away.py:holiday_dates GUARD_OFF bb12be10": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "    if not entity_id or hass is None:",
+    "owner": "debt:D3-s3",
     "run": "49048856515",
     "since": "2026-12-13"
   },
   "custom_components/heatpump_optimizer/away.py:holiday_dates GUARD_OFF d21d8d20": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if states is None:",
+    "owner": "debt:D3-s3",
     "run": "50417214843",
     "since": "2026-12-19"
   },
@@ -206,6 +225,7 @@
   "custom_components/heatpump_optimizer/away.py:interpret_presence RETURN_DEL 440ee7e3": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "            return None",
+    "owner": "debt:D3-s3",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -236,36 +256,42 @@
   "custom_components/heatpump_optimizer/comfort_learning.py:<module> CONST 29b10829": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "FLAT_PROFILE_BAND_FRACTION = 0.25",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:<module> CONST 47706434": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "COMFORT_WEIGHT_MAX = 40.0",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:<module> CONST 7ed2c90b": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "MIN_OVERRIDE_DELTA = 0.3",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner._decay CMP_BOUND b34403f8": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "        if days <= 0:",
+    "owner": "debt:D3-s3",
     "run": "49048856515",
     "since": "2026-12-13"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner._maybe_adjust CLAMP_DROP 29f41d96": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "        step = LEARNING_RATE * min(abs(self.evidence), 6.0)",
+    "owner": "debt:D3-s3",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.effective_weight CLAMP_DROP 19b2a86b": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "            np.clip(self.learned_weight, COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX)",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
@@ -284,6 +310,7 @@
   "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.record_quiet_period CMP_BOUND 941112a9": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "        if temperature_span > comfort_band * FLAT_PROFILE_BAND_FRACTION:",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
@@ -302,6 +329,7 @@
   "custom_components/heatpump_optimizer/comfort_learning.py:OverrideEvent.evidence CLAMP_DROP e969ebf6": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "        weight = float(np.clip(self.relative_price, 0.5, 2.5))",
+    "owner": "debt:D3-s3",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -314,6 +342,7 @@
   "custom_components/heatpump_optimizer/const.py:buffer_cooling_rate_bounds CMP_BOUND b75bc590": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "    if area <= 0.0 or capacity <= 0.0:",
+    "owner": "debt:D3-s2",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -326,6 +355,7 @@
   "custom_components/heatpump_optimizer/const.py:default_buffer_cooling_rate CMP_BOUND b75bc590": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "    if area <= 0.0 or capacity <= 0.0:",
+    "owner": "debt:D3-s2",
     "run": "50195428148",
     "since": "2026-12-18"
   },
@@ -386,6 +416,7 @@
   "custom_components/heatpump_optimizer/defrost.py:DefrostWindow.peek GUARD_OFF 2e316dc7": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "        if self._opened is None:",
+    "owner": "debt:D3-s1",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -404,24 +435,28 @@
   "custom_components/heatpump_optimizer/defrost.py:derate_from_duty CLAMP_DROP f390db79": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "    duty = min(max(float(duty), 0.0), DEFROST_DUTY_MAX)",
+    "owner": "debt:D3-s1",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/dhw_draws.py:DrawStats.from_dict CMP_BOUND ca86e393": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "                        if isinstance(e, (int, float)) and np.isfinite(np.float64(e)) and e >= 0",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/dhw_draws.py:window_label CMP_BOUND ba0b8fdb": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "        if end > start:",
+    "owner": "debt:D3-s3",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:<module> CONST 55e21b4f": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "DHW_COOLING_MIN_DELTA = 5.0",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -434,12 +469,14 @@
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_dynamics CMP_BOUND 34516705": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "        if dt_h <= 0.02 or dt_h > DHW_COOLING_MAX_SAMPLE_HOURS:",
+    "owner": "debt:D3-s3",
     "run": "49433820994",
     "since": "2026-12-15"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_usage CMP_BOUND ee04a852": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "        if draw_intensity <= 0.05:",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
@@ -458,72 +495,84 @@
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.normalize_profile CMP_BOUND 2049cabe": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "                low, high = (mid, high) if np.mean(np.clip(raw * mid, lo, hi)) < 1.0 else (low, mid)",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.normalize_profile CMP_BOUND 9bd7154c": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "        out = raw if abs(avg - 1.0) <= 1e-12 else np.clip(raw / avg, lo, hi)",
+    "owner": "debt:D3-s3",
     "run": "50470003755",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.pattern_for CMP_BOUND 991453fe": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "        w = n / (n + DHW_DAYTYPE_BLEND_K) if n > 0 else 0.0",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.pattern_for CMP_BOUND 9d847e0f": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        if w <= 0.0:",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.async_learn CMP_BOUND 08ecedb1": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        if start_delta < DHW_COOLING_MIN_DELTA or end_delta < DHW_COOLING_MIN_DELTA:",
+    "owner": "debt:D3-s3",
     "run": "50417214843",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.async_learn CMP_BOUND 551bc968": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        if dt_h < DHW_COOLING_MIN_SAMPLE_HOURS:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.async_learn CMP_BOUND 7e6605bd": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "        if dhw_temp > previous_temp:",
+    "owner": "debt:D3-s3",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.async_learn CMP_BOUND af3d7215": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "        if observed < DHW_COOLING_RATE_MIN or observed > DHW_COOLING_RATE_MAX:",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.async_learn GUARD_OFF 7e6605bd": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "        if dhw_temp > previous_temp:",
+    "owner": "debt:D3-s3",
     "run": "49048856515",
     "since": "2026-12-13"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.async_learn GUARD_OFF af3d7215": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "        if observed < DHW_COOLING_RATE_MIN or observed > DHW_COOLING_RATE_MAX:",
+    "owner": "debt:D3-s3",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.async_learn GUARD_OFF ca0830c1": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        if not np.isfinite(observed):",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.load GUARD_OFF 8cdfedb0": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "        if rate is None:",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
@@ -542,6 +591,7 @@
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run CMP_BOUND 0d9190a8": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "        if bool(np.all(joint_temps <= joint_limit + 1e-9)):",
+    "owner": "debt:D3-s1",
     "run": "50470003755",
     "since": "2026-12-19"
   },
@@ -554,6 +604,7 @@
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run GUARD_OFF 0d9190a8": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        if bool(np.all(joint_temps <= joint_limit + 1e-9)):",
+    "owner": "debt:D3-s1",
     "run": "50365628459",
     "since": "2026-12-18"
   },
@@ -572,6 +623,7 @@
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._clamp_dhw_to_capacity GUARD_OFF 0fbced3d": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "        if plan.size == 0:",
+    "owner": "debt:D3-s1",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -590,6 +642,7 @@
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CMP_BOUND 73e5e910": {
     "head": "160bfb8ce23adde1a0d0dfc4456c3d3eb7c952ae",
     "old": "                if need > everyday:",
+    "owner": "debt:D3-s1",
     "run": "50458946796",
     "since": "2026-12-19"
   },
@@ -602,24 +655,28 @@
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CMP_BOUND b8ab8111": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "                if temp <= everyday:",
+    "owner": "debt:D3-s1",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CLAMP_DROP 29c2028d": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "                    limit = max(first + 1, min(deadline_step + 1, n_steps))",
+    "owner": "debt:D3-s1",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CLAMP_DROP a586f6d3": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "                    first = min(max(reach_step, 0), n_steps - 1)",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CLAMP_DROP b0bbb6d9": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "                known_mask[: min(reach_step, n_steps)] = False",
+    "owner": "debt:D3-s1",
     "run": "50420452129",
     "since": "2026-12-19"
   },
@@ -638,12 +695,14 @@
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_raise_fits CMP_BOUND 33694961": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "        while pos < size:",
+    "owner": "debt:D3-s1",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_window_floors CLAMP_DROP 152250ba": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "            window_hours = max((end_idx - start_idx) * dt, dt)",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
@@ -656,12 +715,14 @@
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._effective_dhw_windows GUARD_OFF d2584b72": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "            if hour == prev + 1:",
+    "owner": "debt:D3-s1",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first CMP_BOUND 1c5dbe8e": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "            if added <= 1e-9:",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
@@ -692,6 +753,7 @@
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost GUARD_OFF 97b4d8d0": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "            if not np.any(premium > 1e-9):",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
@@ -710,6 +772,7 @@
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CMP_BOUND aacbbc1b": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "                if new_level < min_run_power - 1e-9:",
+    "owner": "debt:D3-s1",
     "run": "50365628459",
     "since": "2026-12-18"
   },
@@ -740,6 +803,7 @@
   "custom_components/heatpump_optimizer/dhw_schedule.py:_parse_day_selector GUARD_OFF e216847f": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "    if not m:",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -776,6 +840,7 @@
   "custom_components/heatpump_optimizer/dhw_schedule.py:_segments GUARD_OFF 16ba2d46": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "        if not chunk:",
+    "owner": "debt:D3-s3",
     "run": "50470003755",
     "since": "2026-12-19"
   },
@@ -794,18 +859,21 @@
   "custom_components/heatpump_optimizer/dhw_schedule.py:_split_wrapping CMP_BOUND 5b3b19fa": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    return [(s, e) for s, e in flat if e > s]",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:day_spec_problem RETURN_DEL da9e8e97": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "    return None",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:format_resolved_day_spec CMP_BOUND 34ae5413": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "        override = day_overrides[d] if d < len(day_overrides) else None",
+    "owner": "debt:D3-s3",
     "run": "49048856515",
     "since": "2026-12-13"
   },
@@ -818,6 +886,7 @@
   "custom_components/heatpump_optimizer/dhw_schedule.py:hour_in_windows CMP_BOUND 72505790": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        if end >= 24.0 and h >= start:",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
@@ -830,12 +899,14 @@
   "custom_components/heatpump_optimizer/dhw_schedule.py:hour_in_windows GUARD_OFF 72505790": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "        if end >= 24.0 and h >= start:",
+    "owner": "debt:D3-s3",
     "run": "49048856515",
     "since": "2026-12-13"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:overlap_fraction CLAMP_DROP 9848aed4": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    remaining = min(length, 24.0)",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
@@ -854,6 +925,7 @@
   "custom_components/heatpump_optimizer/dhw_schedule.py:parse_weekly_windows GUARD_OFF 76104079": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "    if not raw:",
+    "owner": "debt:D3-s3",
     "run": "49048856515",
     "since": "2026-12-13"
   },
@@ -872,6 +944,7 @@
   "custom_components/heatpump_optimizer/dhw_schedule.py:window_minutes CMP_BOUND a53122db": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "    hours = end - start if end > start else end + 24.0 - start",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -884,6 +957,7 @@
   "custom_components/heatpump_optimizer/disinfection.py:DisinfectionSwitch.release BOOLOP d1b43c40": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "            if owned == self.entity_id and problem != \"missing_entity\":",
+    "owner": "debt:D3-s3",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -902,6 +976,7 @@
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._collect_evidence CMP_BOUND 1dd1faa6": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "            if ceiling is not None and ceiling > 0:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
@@ -932,12 +1007,14 @@
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._pump_idle GUARD_OFF 18317e77": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "        if obs.measured_power_kw is not None:",
+    "owner": "debt:D3-s3",
     "run": "49433820994",
     "since": "2026-12-15"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._rate CMP_BOUND eadff52f": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "        if dt_h < cfg.min_sample_hours or dt_h > cfg.max_sample_hours:",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
@@ -950,12 +1027,14 @@
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_displacement CMP_BOUND 66b67c4f": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "        if state.wood_energy_kwh is not None and state.wood_energy_kwh <= 0.0:",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_displacement CMP_BOUND 82516875": {
     "head": "ac252be60bbf5ae0a342182c40417cc9d6b6d3dd",
     "old": "        if denom < WOOD_TANK_MIN_MARGIN:",
+    "owner": "debt:D3-s3",
     "run": "50393416337",
     "since": "2026-12-19"
   },
@@ -992,18 +1071,21 @@
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector.forecast_free_heat CMP_BOUND cd6b280e": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        if rate <= 0.0 or n_steps <= 0 or dt_hours <= 0.0:",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector.forecast_free_heat GUARD_OFF 0f2b21e6": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "            if budget <= 0.0:",
+    "owner": "debt:D3-s3",
     "run": "50417214843",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector.forecast_free_heat GUARD_OFF cd6b280e": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "        if rate <= 0.0 or n_steps <= 0 or dt_hours <= 0.0:",
+    "owner": "debt:D3-s3",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -1022,18 +1104,21 @@
   "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.from_dict CMP_BOUND c4ec1c50": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        if not np.isfinite(bias) or samples < 0:",
+    "owner": "debt:D3-s1",
     "run": "50417214843",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.observe GUARD_OFF 336a6ca0": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "        if not np.isfinite(measured_supply) or not np.isfinite(curve_supply):",
+    "owner": "debt:D3-s1",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/freq_control.py:<module> CONST 5157d913": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "FREQ_MIN_SAMPLES = 5",
+    "owner": "debt:D3-s3",
     "run": "50417214843",
     "since": "2026-12-19"
   },
@@ -1046,6 +1131,7 @@
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap._evidenced CMP_BOUND 5214c1b1": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        if span <= 0:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
@@ -1058,6 +1144,7 @@
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap._evidenced GUARD_OFF 5214c1b1": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        if span <= 0:",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -1070,6 +1157,7 @@
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.evidence_exhausted CMP_BOUND b3686b85": {
     "head": "160bfb8ce23adde1a0d0dfc4456c3d3eb7c952ae",
     "old": "            predicted < target_kw for _, predicted in candidates",
+    "owner": "debt:D3-s3",
     "run": "50458946796",
     "since": "2026-12-19"
   },
@@ -1082,6 +1170,7 @@
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe CLAMP_DROP 7f627201": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "        decile = int(np.clip((hz - hz_min) / span * FREQ_DECILES, 0, FREQ_DECILES - 1))",
+    "owner": "debt:D3-s3",
     "run": "49686986745",
     "since": "2026-12-16"
   },
@@ -1094,6 +1183,7 @@
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe CMP_BOUND 092728a1": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        if span <= 0 or not np.isfinite(hz) or not np.isfinite(kw):",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
@@ -1124,6 +1214,7 @@
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyWatchdog.note_report CMP_BOUND 64373850": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "        if abs(float(reported) - self.commanded) <= FREQ_DIVERGENCE_HZ:",
+    "owner": "debt:D3-s3",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -1142,12 +1233,14 @@
   "custom_components/heatpump_optimizer/grid_fee.py:GridFeeSchedule.fee_vector GUARD_OFF 0949ca40": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "        if self.mode == MODE_NONE or n == 0:",
+    "owner": "debt:D3-s1",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/grid_fee.py:_parse_rule GUARD_OFF 38ab97ce": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "        if not token:",
+    "owner": "debt:D3-s1",
     "run": "50561151761",
     "since": "2026-12-20"
   },
@@ -1166,6 +1259,7 @@
   "custom_components/heatpump_optimizer/grid_fee.py:min_component CMP_BOUND f5134440": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "            if rule.rate < lowest:",
+    "owner": "debt:D3-s1",
     "run": "50438599146",
     "since": "2026-12-19"
   },
@@ -1184,6 +1278,7 @@
   "custom_components/heatpump_optimizer/inputs.py:InputReader.read_bool RETURN_DEL 69557675#2": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "            return reading",
+    "owner": "debt:D3-s2",
     "run": "49944562266",
     "since": "2026-12-17"
   },
@@ -1196,6 +1291,7 @@
   "custom_components/heatpump_optimizer/inputs.py:InputReader.read_state GUARD_OFF 9ebc2cb3": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "        if state is None:",
+    "owner": "debt:D3-s2",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -1220,6 +1316,7 @@
   "custom_components/heatpump_optimizer/inputs.py:normalize_power_kw GUARD_OFF b46fca00": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if unit is None:",
+    "owner": "debt:D3-s2",
     "run": "50420452129",
     "since": "2026-12-19"
   },
@@ -1232,18 +1329,21 @@
   "custom_components/heatpump_optimizer/ledger.py:freeze_month_report BOOLOP af69b2ca": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "        if not name.startswith(\"reason:\") and not name.startswith(SCENARIO_LINE_PREFIX)",
+    "owner": "debt:D3-s2",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/mixing_valve.py:recommend_target CLAMP_DROP 93db1a1e": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    band = max(comfort_max - comfort_min, 0.0)",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/mixing_valve.py:recommend_target CMP_BOUND 77e79704": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "    if band < 1.0:",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
@@ -1256,6 +1356,7 @@
   "custom_components/heatpump_optimizer/modbus_prefill.py:_plant CMP_BOUND a78e5909": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "            round(capacity / cop, 1) if capacity and capacity > 0 else None",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
@@ -1268,12 +1369,14 @@
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.latest_before CMP_BOUND 0081425f": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "            if t <= when and (best is None or t > best[0]):",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.latest_before CMP_BOUND fd5650af": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "        if when - best[0] > max_age:",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
@@ -1292,18 +1395,21 @@
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over CMP_BOUND b0012fc0": {
     "head": "ac252be60bbf5ae0a342182c40417cc9d6b6d3dd",
     "old": "            if seconds <= 0:",
+    "owner": "debt:D3-s3",
     "run": "50393416337",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over CMP_BOUND e9d28106": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "        if end <= start:",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over GUARD_OFF 9e74df4f": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        if total_weight <= 0:",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -1328,30 +1434,35 @@
   "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.async_refresh GUARD_OFF 0b1721c6": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "            if self._failures == 1:",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.async_refresh GUARD_OFF 2d9fc36f": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "        if forecast:",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.async_refresh GUARD_OFF f892c577": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "        if observed:",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.matches CMP_BOUND 18544b1d": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "            abs(self.latitude - float(latitude)) < 1e-6",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.matches CMP_BOUND c48e60af": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "            and abs(self.longitude - float(longitude)) < 1e-6",
+    "owner": "debt:D3-s3",
     "run": "49686986745",
     "since": "2026-12-16"
   },
@@ -1364,30 +1475,35 @@
   "custom_components/heatpump_optimizer/open_meteo.py:_parse_block GUARD_OFF 1a3dc2b0": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "    if len(times) < 2:",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:_parse_block GUARD_OFF 1c0c3c7b": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "        if raw_v is None:",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/optimizer.py:_legionella_block CMP_BOUND 02e9b648": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if step is None or not 0 <= step < len(powered) or not powered[step]:",
+    "owner": "debt:D3-s1",
     "run": "50417214843",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/plan_slots.py:plan_slots.close CMP_BOUND 2f58e31c": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "            if shared > 1e-9:",
+    "owner": "debt:D3-s3",
     "run": "50470003755",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/plan_slots.py:plan_slots.close CMP_BOUND fa4c72ca": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "            \"avg_price\": (round(cost / energy, 4) if energy > 1e-9 else 0.0),",
+    "owner": "debt:D3-s3",
     "run": "49686986745",
     "since": "2026-12-16"
   },
@@ -1400,6 +1516,7 @@
   "custom_components/heatpump_optimizer/power_guard.py:GuardState.throttled CMP_BOUND 3e9cf388": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "        return utc_elapsed_seconds(now, self._last_event) < MIN_EVENT_SPACING_S",
+    "owner": "debt:D3-s3",
     "run": "49048856515",
     "since": "2026-12-13"
   },
@@ -1418,6 +1535,7 @@
   "custom_components/heatpump_optimizer/presets.py:<module> CONST edc9d212": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "_EMITTER_RADIATOR_LOOP_MASS_PER_M2 = 0.002  # kWh/\u00b0C per m\u00b2 served",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
@@ -1436,6 +1554,7 @@
   "custom_components/heatpump_optimizer/presets.py:_radiator_fraction GUARD_OFF 05e9fdd4": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "    if preset.lower_emitter == EMITTER_RADIATORS:",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -1448,6 +1567,7 @@
   "custom_components/heatpump_optimizer/presets.py:derive GUARD_OFF b54c8a1f": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        if preset.upper_emitter == EMITTER_FLOOR:",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
@@ -1466,6 +1586,7 @@
   "custom_components/heatpump_optimizer/price_model.py:PriceShapeModel.observe_day CLAMP_DROP 820482c7": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        updated = updated / max(float(np.mean(updated)), 1e-6)",
+    "owner": "debt:D3-s1",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -1478,30 +1599,35 @@
   "custom_components/heatpump_optimizer/price_model.py:PriceShapeModel.quarter_factor CMP_BOUND 2c4b19d6": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        if trust <= 0.0:",
+    "owner": "debt:D3-s1",
     "run": "49188968197",
     "since": "2026-12-14"
   },
   "custom_components/heatpump_optimizer/price_model.py:PriceShapeModel.quarter_factor GUARD_OFF 2c4b19d6": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "        if trust <= 0.0:",
+    "owner": "debt:D3-s1",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/price_model.py:PriceShapeModel.sigma CMP_BOUND 718a13c2": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "        if var <= 0.0:",
+    "owner": "debt:D3-s1",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/price_model.py:PriceShapeModel.sigma GUARD_OFF 718a13c2": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "        if var <= 0.0:",
+    "owner": "debt:D3-s1",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/price_model.py:_entries_by_day GUARD_OFF 2967de67": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        if not np.isfinite(value):",
+    "owner": "debt:D3-s1",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -1514,12 +1640,14 @@
   "custom_components/heatpump_optimizer/price_model.py:extend_price_series CMP_BOUND 4b53a999": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        if shape_mean > 1e-6:",
+    "owner": "debt:D3-s1",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/price_model.py:extend_price_series CMP_BOUND 4bf4af9b": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "            if i < len(step_start_times)",
+    "owner": "debt:D3-s1",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -1538,6 +1666,7 @@
   "custom_components/heatpump_optimizer/price_model.py:prices_from_entity_state GUARD_OFF 4cd28db0": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "    if state is None:",
+    "owner": "debt:D3-s1",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -1550,24 +1679,28 @@
   "custom_components/heatpump_optimizer/pump_schedule.py:space_pump_should_run CMP_BOUND 4b98e8f8": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "    if float(outdoor_temp) < 0.0:",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/pump_schedule.py:vvc_should_run CMP_BOUND f628dab1": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "    if lead_h > 0.0 and until is not None and 0.0 < until <= lead_h:",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/pump_signals.py:PumpSignals.dhw RETURN_DEL 1f899669": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "        return self.mode.dhw",
+    "owner": "debt:D3-s3",
     "run": "49048856515",
     "since": "2026-12-13"
   },
   "custom_components/heatpump_optimizer/pump_signals.py:read GUARD_OFF 8ec63b0c": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "    if freeze is not None:",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -1580,6 +1713,7 @@
   "custom_components/heatpump_optimizer/pv.py:blended_block_prices CLAMP_DROP f9c2c53d": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "        1.0, np.asarray(surplus, dtype=float) / max(float(block_kw), 1e-6)",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
@@ -1592,6 +1726,7 @@
   "custom_components/heatpump_optimizer/pv.py:forecast_production_kw CMP_BOUND 6e3ed97d": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "    if not config.enabled or config.peak_kw <= 0:",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
@@ -1604,516 +1739,602 @@
   "custom_components/heatpump_optimizer/repairs.py:ScenarioExternalOfferRepairFlow.async_step_confirm RETURN_DEL 658fb997": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "                return self.async_create_entry(data={})",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/room_source.py:<module> CONST c5b8ba94": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "COEFF_WINDOW_SAMPLES = 96",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/room_source.py:fold_coefficient BOOLOP 020120a9": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "        if n + 1.0 >= COEFF_MIN_SAMPLES and var >= COEFF_MIN_EXCESS_SPREAD_K ** 2:",
+    "owner": "debt:D3-s3",
     "run": "50470003755",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/room_source.py:fold_coefficient CMP_BOUND 1dea9e32": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "    if dt_h <= 0.0 or capacity_kwh_per_k <= 0.0 or not math.isfinite(residual_k):",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/room_source.py:learned_spec GUARD_OFF 601300c6": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "    if st is None:",
+    "owner": "debt:D3-s3",
     "run": "50470003755",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_build_hourly_maps BOOLOP dc3cd434": {
     "head": "ac252be60bbf5ae0a342182c40417cc9d6b6d3dd",
     "old": "    if raw_pid and raw_pid in stats:",
+    "owner": "debt:D3-s3",
     "run": "50393416337",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_build_hourly_maps BOOLOP dcdae324": {
     "head": "ac252be60bbf5ae0a342182c40417cc9d6b6d3dd",
     "old": "        fee_h = (fee_schedule.fixed + fee_map[ts]) if (fee_schedule.mode == \"entity\" and ts in fee_map) else fee_schedule.current_fee(h_local)",
+    "owner": "debt:D3-s3",
     "run": "50393416337",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_collect_stat_targets BOOLOP 345250ef": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        scen_ent_id and cfg.scenario_source == c.SCENARIO_SOURCE_EXTERNAL",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_er_entity_by_suffix GUARD_OFF 38e1c978": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        if str(getattr(item, \"unique_id\", \"\")).endswith(suffix):",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_er_entity_by_suffix RETURN_DEL da9e8e97": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    return None",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_external_installed RETURN_DEL 59189a73": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "        return integration is not None",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_external_stat_id BOOLOP e869f489": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    suffix = uid.removeprefix(prefix) if prefix and uid.startswith(prefix) else uid",
+    "owner": "debt:D3-s3",
     "run": "50417214843",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_extract_scenario_series BOOLOP 2c6f043f": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "        if cur_cand and scen_cur is None:",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_extract_scenario_series GUARD_OFF 2c6f043f": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        if cur_cand and scen_cur is None:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_extract_with_fallbacks GUARD_OFF c54ccfb9": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        if not sid:",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_is_excluded_er RETURN_DEL 23612123": {
     "head": "160bfb8ce23adde1a0d0dfc4456c3d3eb7c952ae",
     "old": "    return attrs is not None and attrs.get(\"hypothetical\") is False",
+    "owner": "debt:D3-s3",
     "run": "50458946796",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_meta_unit BOOLOP fb07cc93": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    return pair[1].get(\"unit_of_measurement\") if pair and isinstance(pair[1], Mapping) else None",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_meta_unit RETURN_DEL fb07cc93": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    return pair[1].get(\"unit_of_measurement\") if pair and isinstance(pair[1], Mapping) else None",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_scale_stat_value GUARD_OFF c0c37659": {
     "head": "160bfb8ce23adde1a0d0dfc4456c3d3eb7c952ae",
     "old": "        if src_unit == \"Wh\":",
+    "owner": "debt:D3-s3",
     "run": "50458946796",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:_scale_stat_value RETURN_DEL 1b2d5202": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "        return val",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:after_user_step GUARD_OFF 27e7dd60": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    if getattr(flow, \"_reconfigure_entry\", None) is not None:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:async_backfill_entry GUARD_OFF f91fb590": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        if not pending:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:async_backfill_entry RETURN_DEL 390e07c2#2": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "            return \"ok\"",
+    "owner": "debt:D3-s3",
     "run": "50470003755",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:async_backfill_entry RETURN_DEL c08a50d6": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "        return status",
+    "owner": "debt:D3-s3",
     "run": "50470003755",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:async_maybe_offer_external_integration GUARD_OFF 0fe66a6c": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    if not await _external_installed(hass):",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:entry_live_scenario_state BOOLOP caf95341": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        ent_id and (cfg.scenario_source == c.SCENARIO_SOURCE_EXTERNAL or cfg.scenario_template == c.SCENARIO_TEMPLATE_ENTITY)",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:entry_live_scenario_state GUARD_OFF 73a571f7": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if cfg.scenario_source == c.SCENARIO_SOURCE_EXTERNAL and st is not None and ent_id in set(excluded_external_entities(hass)):",
+    "owner": "debt:D3-s3",
     "run": "50417214843",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:run_options_scenario_step BOOLOP 75458de1": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "    if user_input is not None and res.get(\"type\") != \"form\":",
+    "owner": "debt:D3-s3",
     "run": "50470003755",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:validate_entity_selection CMP_BOUND 822b7bb3": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        if ent_cur is not None and ent_cur != feed_currency and abs(currency_factor - 1.0) < 1e-12:",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_offer.py:validate_scenario_input BOOLOP d1a1b3eb": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "    if source == c.SCENARIO_SOURCE_TEMPLATE and template == c.SCENARIO_TEMPLATE_SCALED:",
+    "owner": "debt:D3-s3",
     "run": "50470003755",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_analytical_formula CMP_BOUND 67a26a4e": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    if abs(alpha - 1.0) < 1e-12:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_apply_analytical_month CMP_BOUND 3d20675a": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        if src[\"kwh\"] > 0 or src_name != SAVINGS_COMFORT_LINE:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_apply_analytical_month GUARD_OFF 19306b6d": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "    if not isinstance(mdata, dict) or \"savings_baseline\" not in (mdata.get(\"lines\") or {}):",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_apply_analytical_month RETURN_DEL 80a0007e": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    return True",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_apply_backfilled_totals BOOLOP 1ee50093": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    c_coeff = (c_pre / cov_hours / w_mean) * scale_t if (c_pre > 0 and w_mean > 0) else 0.0",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_apply_backfilled_totals CLAMP_DROP 68665a5c": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "        e_h = max(0.0, e_raw) * a_coeff",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_apply_backfilled_totals CLAMP_DROP 8af99f39": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "    e_mean = sum(max(0.0, item[1]) for item in covered) / n_cov",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_apply_backfilled_totals CMP_BOUND 5f458ab6": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    b_coeff = (b_pre / cov_hours / w_mean) * scale_t if (b_pre > 0 and w_mean > 0) else 0.0",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_apply_backfilled_totals CMP_BOUND 8ad95b7c": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "    a_coeff = (a_pre / cov_hours / e_mean) * scale_t if (a_pre > 0 and e_mean > 0) else 0.0",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_backfill_single_month BOOLOP 8d2043c9": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "    live_ts = cutoff_utc.timestamp() if (month == open_m and ledger.meta_mean(month, SCENARIO_LIVE_START_META) is None) else None",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_backfill_single_month CLAMP_DROP 8da85b94": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "    cutoff_utc = min(m_end_utc, cutoff_limit)",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_backfill_single_month CMP_BOUND 0776fdde": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if month != open_m and prior_basis is not None and prior_basis != basis and cov_ratio < MIN_SCENARIO_COVERAGE:",
+    "owner": "debt:D3-s3",
     "run": "50417214843",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_backfill_single_month CMP_BOUND c3f1acac": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if month == open_m and settled_pre > 0:",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_backfill_single_month CMP_BOUND faf38947": {
     "head": "ac252be60bbf5ae0a342182c40417cc9d6b6d3dd",
     "old": "    if covered and cov_hours > 0:",
+    "owner": "debt:D3-s3",
     "run": "50393416337",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_backfill_single_month GUARD_OFF c3f1acac": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "    if month == open_m and settled_pre > 0:",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_collect_covered_hours BOOLOP ec2eb6b1": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "        if not (math.isfinite(e_val) and math.isfinite(t_out)):",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_collect_covered_hours GUARD_OFF ec2eb6b1": {
     "head": "ac252be60bbf5ae0a342182c40417cc9d6b6d3dd",
     "old": "        if not (math.isfinite(e_val) and math.isfinite(t_out)):",
+    "owner": "debt:D3-s3",
     "run": "50393416337",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_entity_price_check CMP_BOUND 8f664987": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if ent_cur is not None and ent_cur != feed_currency and abs(factor - 1.0) < 1e-12:",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_entity_price_check GUARD_OFF cc87e130": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if not isinstance(attrs, dict) or not attrs:",
+    "owner": "debt:D3-s3",
     "run": "50417214843",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_hourly_entity_status CMP_BOUND 61e1f1a2": {
     "head": "160bfb8ce23adde1a0d0dfc4456c3d3eb7c952ae",
     "old": "    if scen_cur is not None and scen_cur != feed_currency and abs(factor - 1.0) < 1e-12:",
+    "owner": "debt:D3-s3",
     "run": "50458946796",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_hourly_fee RETURN_DEL 7cc0be19": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    return schedule.fixed + float(raw_fee)",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_hourly_total_rate GUARD_OFF 9e94e633": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "    if needs_entity:",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_merge_one_row CMP_BOUND e592ad1b": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "        line_factor_scale=(1.0 / cov) if cov < 1.0 else 1.0,",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_month_coverage BOOLOP bfc2d4a1": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    denom = eligible_h if eligible_h > 0 and key == open_m else settled_h",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_month_coverage CMP_BOUND 40c89432": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "    cov = 0.0 if (other_basis or denom <= 0) else min(1.0, scen_h / denom)",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_month_coverage CMP_BOUND bfc2d4a1": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    denom = eligible_h if eligible_h > 0 and key == open_m else settled_h",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_pre_cutoff_context CLAMP_DROP 09208149": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "    return settled_total, live_h, max(0.0, settled_total - max(live_h, live_elig)), pre_totals",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_pre_cutoff_context CLAMP_DROP a596b03f": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "        max(0.0, ledger.line(month, \"savings_actual\")[\"kwh\"] - a_live),",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_pre_cutoff_context CMP_BOUND 36ebd911": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    b_live = ledger.line(month, SCENARIO_BASELINE_LINE)[\"kwh\"] if live_h > 0 else 0.0",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_pre_cutoff_context CMP_BOUND e50e82a7": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    a_live = ledger.line(month, SCENARIO_ACTUAL_LINE)[\"kwh\"] if live_h > 0 else 0.0",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_prepare_booking_month GUARD_OFF b44156b3": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    if old_basis is None:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_prepare_booking_month GUARD_OFF df608441": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if old_basis is not None and old_basis != basis:",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_prepare_booking_month RETURN_DEL 355fcbc3": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        return True",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_resolve_entity_price GUARD_OFF 04dbda7e": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    if not pairs:",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_resolve_entity_price GUARD_OFF 6719dcd4": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "    if raw_state in (\"unknown\", \"unavailable\", \"\") and not (isinstance(attrs, dict) and attrs):",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_resolve_entity_price GUARD_OFF a58dbcf6": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "    if entity_state is None:",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_resolve_template_price BOOLOP 9651f341": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "        return (val, \"ok\") if math.isfinite(val) and val >= 0.0 else (None, \"ok\")",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_resolve_template_price CMP_BOUND 9651f341": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        return (val, \"ok\") if math.isfinite(val) and val >= 0.0 else (None, \"ok\")",
+    "owner": "debt:D3-s3",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_stamp_month_basis GUARD_OFF 0e8b0cac": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    if live_start is not None:",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_thermostat_dhw_weights CLAMP_DROP 3b2d0d04": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "    dhw_kwh = max(0.0, ledger.line(month, \"dhw\")[\"kwh\"])",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_thermostat_dhw_weights CLAMP_DROP 51e798f7": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "    space_kwh = max(0.0, ledger.line(month, \"space\")[\"kwh\"])",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_thermostat_weight CLAMP_DROP 35192fd4": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    return min(p.max_electrical_power, max(0.0, demand_th / cop_h))",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_thermostat_weight CLAMP_DROP 4c6d2aa1": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    cop_h = max(float(thermal_model.compute_cop(t_out)), 1e-3)",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:_thermostat_weight CLAMP_DROP 7db2e368": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    demand_th = max(0.0, u_calm * (t_target - t_out) - p.internal_gains)",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:backfill_analytical GUARD_OFF 6344c2e1": {
     "head": "ac252be60bbf5ae0a342182c40417cc9d6b6d3dd",
     "old": "    if not cfg.scenario_savings_enabled:",
+    "owner": "debt:D3-s3",
     "run": "50393416337",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:backfill_from_hourly GUARD_OFF 189e441c": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "    if not ctx.cfg.scenario_savings_enabled:",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:backfill_from_hourly GUARD_OFF 5e59a8d2": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "        if _meta_int(ledger, month, SCENARIO_BACKFILL_BASIS_META) == basis:",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:backfill_from_hourly GUARD_OFF c790dc5b": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "        if not isinstance(mdata, dict) or \"savings_baseline\" not in (mdata.get(\"lines\") or {}):",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:book_interval GUARD_OFF 01179e2d": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    if dt <= 0 or not math.isfinite(dt) or not math.isfinite(actual_kwh):",
+    "owner": "debt:D3-s3",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:book_interval GUARD_OFF a12a709e": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    if not cfg.scenario_savings_enabled or not primary_settled or baseline_kw is None:",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:book_interval GUARD_OFF c920c796": {
     "head": "ac252be60bbf5ae0a342182c40417cc9d6b6d3dd",
     "old": "    if comfort_kw is not None and comfort_kw > 0:",
+    "owner": "debt:D3-s3",
     "run": "50393416337",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:prepare_open_month BOOLOP a0dec44f": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    if old_start is not None and old_basis == basis:",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:prepare_open_month GUARD_OFF df608441": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "    if old_basis is not None and old_basis != basis:",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:scenario_label RETURN_DEL 8568b2d4": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "    return f\"{cfg.scenario_flat_price:g} {currency}/kWh\"",
+    "owner": "debt:D3-s3",
     "run": "50195428148",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/scenario_savings.py:uniform_month_fee GUARD_OFF d8427e40": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "    if schedule.mode in (MODE_NONE, MODE_ENTITY):",
+    "owner": "debt:D3-s3",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/tariff.py:PeakTracker.threshold_kw CMP_BOUND ea09d31b": {
     "head": "322be4598abd43baeaf6696ffa1e404165b09233",
     "old": "        if len(self.peaks) < n:",
+    "owner": "debt:D3-s1",
     "run": "50195428148",
     "since": "2026-12-18"
   },
@@ -2126,24 +2347,28 @@
   "custom_components/heatpump_optimizer/tariff.py:_peak_excess GUARD_OFF eb0a46c5": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "    if house.size == 0:",
+    "owner": "debt:D3-s1",
     "run": "49048856515",
     "since": "2026-12-13"
   },
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum CLAMP_DROP 7a6e15a0": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "    z = np.clip((x - mid) / scale, -60.0, 60.0)",
+    "owner": "debt:D3-s1",
     "run": "49433820994",
     "since": "2026-12-15"
   },
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum CLAMP_DROP cdbfe159": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "        z = np.clip((x - mid) / scale, -60.0, 60.0)",
+    "owner": "debt:D3-s1",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum CMP_BOUND 061a975f": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "        if count > k:",
+    "owner": "debt:D3-s1",
     "run": "49048856515",
     "since": "2026-12-13"
   },
@@ -2156,6 +2381,7 @@
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum CMP_BOUND 882f6ce6": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "        if abs(count - k) < 1e-6:",
+    "owner": "debt:D3-s1",
     "run": "50561151761",
     "since": "2026-12-20"
   },
@@ -2168,18 +2394,21 @@
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum_batch CLAMP_DROP c3f49ed0": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "    z = np.clip((x - mid[:, None]) / scale[:, None], -60.0, 60.0)",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum_batch CMP_BOUND 0dfd48b8": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "    if m == 0 or k <= 0:",
+    "owner": "debt:D3-s1",
     "run": "50417214843",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum_batch CMP_BOUND b17b660c": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "        close = np.abs(count - k) < 1e-6",
+    "owner": "debt:D3-s1",
     "run": "50412205667",
     "since": "2026-12-19"
   },
@@ -2198,12 +2427,14 @@
   "custom_components/heatpump_optimizer/tariff.py:metering_windows CMP_BOUND c58ef9ab": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "    if per_window <= 1:",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/tariff.py:metering_windows GUARD_OFF 7dc71536": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "    if not pieces:",
+    "owner": "debt:D3-s1",
     "run": "49048856515",
     "since": "2026-12-13"
   },
@@ -2216,18 +2447,21 @@
   "custom_components/heatpump_optimizer/tariff.py:peak_cost_batch CMP_BOUND ff7eb12b": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "    above = np.flatnonzero(np.any(excess > 0, axis=1))",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/tariff.py:window_factors CMP_BOUND fcbb72fb": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "    if start_time is None or n_windows <= 0 or not mask_active(tariff):",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel._simulate_step_two_zone CMP_BOUND 30a9fd3e": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "            if dT_buf > dT_cap:",
+    "owner": "debt:D3-s1",
     "run": "50417214843",
     "since": "2026-12-19"
   },
@@ -2240,42 +2474,49 @@
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.dhw_coast_hours CMP_BOUND fd0497c0": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "        if to_temp >= from_temp:",
+    "owner": "debt:D3-s1",
     "run": "49048856515",
     "since": "2026-12-13"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.dhw_coast_hours GUARD_OFF fd0497c0": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "        if to_temp >= from_temp:",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.flow_lift_factor CMP_BOUND efbff1f2": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "        if not flow_temp > ref:",
+    "owner": "debt:D3-s1",
     "run": "50438599146",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_step GUARD_OFF b84c2568": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "            if n_sub == 1:",
+    "owner": "debt:D3-s1",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP afe9dcd9": {
     "head": "734967f4b4c46e93318711bd9c53f6f3cd439a50",
     "old": "        if p.two_zone_enabled and throttled:",
+    "owner": "debt:D3-s1",
     "run": "50420452129",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CMP_BOUND 81b4199d": {
     "head": "dc6e86855da7441868a1509344131b5d1781d8ea",
     "old": "                        over = dT_buf > dT_cap",
+    "owner": "debt:D3-s1",
     "run": "50412205667",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.clamp CMP_BOUND 04d3d99a": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "            if not np.isfinite(value) or value < POSITIVE_PARAM_FLOOR:",
+    "owner": "debt:D3-s1",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -2306,12 +2547,14 @@
   "custom_components/heatpump_optimizer/thermal_model.py:_holiday_dhw_windows GUARD_OFF 4893b0a8": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "    if not spec:",
+    "owner": "debt:D3-s1",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_delivery CMP_BOUND 01f70545": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "        if drawn > delivered > 0.0:",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
@@ -2336,6 +2579,7 @@
   "custom_components/heatpump_optimizer/thermal_model.py:_wood_share_vec CLAMP_DROP f37ca9ce": {
     "head": "39bab0c3f9a25772f310891ca7981566f1a5bd2c",
     "old": "    m = max(margin, 1e-6)",
+    "owner": "debt:D3-s1",
     "run": "49433820994",
     "since": "2026-12-15"
   },
@@ -2348,6 +2592,7 @@
   "custom_components/heatpump_optimizer/thermal_model.py:dew_point_for_pressure CLAMP_DROP 1aaf97b9": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "    ln = math.log(max(vapor_pressure_hpa, 1e-9) / 6.112)",
+    "owner": "debt:D3-s1",
     "run": "49048856515",
     "since": "2026-12-13"
   },
@@ -2372,24 +2617,28 @@
   "custom_components/heatpump_optimizer/thermal_model.py:dhw_coil_draw_reduction GUARD_OFF 356d41c6": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "    if draw_kw <= 0.0:",
+    "owner": "debt:D3-s1",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:learner_newton_step CMP_BOUND e46c5e3e": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "    if base_u <= 1e-6 or capacity <= 1e-6:",
+    "owner": "debt:D3-s1",
     "run": "49048856515",
     "since": "2026-12-13"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:learner_newton_step GUARD_OFF b2765a37": {
     "head": "11757d90eaa38d18827f3e1f5600f07c8e7fa150",
     "old": "    if not np.isfinite(target):",
+    "owner": "debt:D3-s1",
     "run": "49686986745",
     "since": "2026-12-16"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:mold_safe_room_floor CLAMP_DROP 0a63a064": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "    rh = min(max(indoor_rh_percent, 0.0), 100.0) / 100.0",
+    "owner": "debt:D3-s1",
     "run": "48909542871",
     "since": "2026-12-12"
   },
@@ -2408,6 +2657,7 @@
   "custom_components/heatpump_optimizer/thermal_model.py:mold_safe_room_floor CMP_BOUND e547f6b8": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "    if e <= 1e-9:",
+    "owner": "debt:D3-s1",
     "run": "49048856515",
     "since": "2026-12-13"
   },
@@ -2426,12 +2676,14 @@
   "custom_components/heatpump_optimizer/thermal_model.py:wood_share CMP_BOUND 5dfd3ad3": {
     "head": "c98544d0236123eb73d1920b19c518d5f5190dc8",
     "old": "    if hp_temp > flow_set:",
+    "owner": "debt:D3-s1",
     "run": "50365628459",
     "since": "2026-12-18"
   },
   "custom_components/heatpump_optimizer/wear.py:StartCounter.from_dict CMP_BOUND f420d422": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "                    if (starts := int(value)) >= 1:  # a month is written at its first start",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
@@ -2450,24 +2702,28 @@
   "custom_components/heatpump_optimizer/wood_fuel.py:_as_dt BOOLOP d40984cc": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "    if ts.tzinfo is None and ref.tzinfo is not None:",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:_as_dt GUARD_OFF 4a0cbc3b": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "    if isinstance(raw, datetime):",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:_as_dt GUARD_OFF f7c55656": {
     "head": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
     "old": "    if raw is None:",
+    "owner": "debt:D3-s3",
     "run": "49048856515",
     "since": "2026-12-13"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:_scan_wood_night BOOLOP e8dc0e61": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "        if when.date() > now.date() and margin < -0.05:",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
@@ -2480,18 +2736,21 @@
   "custom_components/heatpump_optimizer/wood_fuel.py:_scan_wood_night CMP_BOUND 6ecb5ca7": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        if when < now or when >= horizon_end:",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:_scan_wood_night CMP_BOUND e8dc0e61": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "        if when.date() > now.date() and margin < -0.05:",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:_wood_override_fuel CMP_BOUND 18e3100d": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        or not (10.0 <= eff <= 95.0)",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
@@ -2510,12 +2769,14 @@
   "custom_components/heatpump_optimizer/wood_fuel.py:build_wood_fuel_view CMP_BOUND 26c4d2aa": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "        and 10.0 <= eff <= 95.0",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:build_wood_fuel_view CMP_BOUND e5f58218": {
     "head": "b792ae17528b0d5ab2951b888a1d89d43b34a293",
     "old": "        and price > 0.0",
+    "owner": "debt:D3-s3",
     "run": "50561151761",
     "since": "2026-12-20"
   },
@@ -2534,6 +2795,7 @@
   "custom_components/heatpump_optimizer/wood_fuel.py:night_advice CMP_BOUND 57fadad6": {
     "head": "f68df35fe70128e73dc88fa28f593d08fcc17a5c",
     "old": "    if tank_soc < 0.4 and best_i is not None:",
+    "owner": "debt:D3-s3",
     "run": "50438599146",
     "since": "2026-12-19"
   },
@@ -2570,24 +2832,28 @@
   "custom_components/heatpump_optimizer/wood_fuel.py:wood_slots_to_kw CMP_BOUND 1fb25a2b": {
     "head": "f7c25200b361996a1ef9845244048871cbf72ce8",
     "old": "        if liters <= 0.0 or start is None or end is None or end <= start:",
+    "owner": "debt:D3-s3",
     "run": "50470003755",
     "since": "2026-12-19"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:wood_slots_to_kw CMP_BOUND 44f7fe10": {
     "head": "5d70fc9773fd0db5c7846595ab011c00f88266eb",
     "old": "        if hours <= 0.0:",
+    "owner": "debt:D3-s3",
     "run": "49944562266",
     "since": "2026-12-17"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:wood_slots_to_kw GUARD_OFF 44f7fe10": {
     "head": "94b29e25578a916950e934e108498efac0b157bb",
     "old": "        if hours <= 0.0:",
+    "owner": "debt:D3-s3",
     "run": "49188968197",
     "since": "2026-12-14"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:wood_tank_soc_from_probes CMP_BOUND f62b66eb": {
     "head": "86376ab448247b5e178948834d01d488c32c617a",
     "old": "    if span <= 1e-9:",
+    "owner": "debt:D3-s3",
     "run": "48909542871",
     "since": "2026-12-12"
   }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
