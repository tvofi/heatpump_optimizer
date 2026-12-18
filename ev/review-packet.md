# Review packet #4343
head: 28efef15b8fd225df4040403250534761c21a28f
base: 322be4598abd43baeaf6696ffa1e404165b09233

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=154848684254 success
arch-score / arch-score id=154909303348 success
budget-raise-gate / budget-raise-gate id=154909303519 failure
cancel-superseded id=154908770995 success
codeql id=154909305801 skipped
codeql / Analyze (actions) id=154848162953 success
codeql / Analyze (javascript-typescript) id=154848162946 success
codeql / Analyze (python) id=154848162983 success
gate id=154910003331 failure
governance id=154909305523 skipped
governance / env-matrix id=154848163154 success
governance / instrument-self-tests id=154848163108 success
governance / policy-docs id=154848163186 success
governance / record id=154848165426 skipped
governance / wave-script id=154848163361 success
hassfest id=154909305388 skipped
hassfest / hassfest id=154848162989 success
kernel-points id=154909305505 skipped
pr-contract id=154910005395 skipped
prelude id=154908770633 success
sweep-self id=154910574966 skipped
tests id=154909305916 skipped
tests / arch-instrument id=154848769661 success
tests / briefs id=154848162968 success
tests / browser id=154848769725 success
tests / ci-ratchet id=154888992339 skipped
tests / claims-autofix id=154863170827 skipped
tests / closure-scope id=154848163054 success
tests / closures id=154848769723 success
tests / closures-autofix id=154888991413 skipped
tests / coverage id=154848769838 success
tests / coverage-ratchet id=154873778179 success
tests / fast (3.14, 1/4) id=154848769783 success
tests / fast (3.14, 2/4) id=154848769779 success
tests / fast (3.14, 3/4) id=154848769786 success
tests / fast (3.14, 4/4) id=154848769762 success
tests / graders-head-copy id=154873778137 success
tests / lane-proofs id=154873778182 success
tests / mutation id=154848163129 failure
tests / mutation-pins (1) id=154849027542 in_progress
tests / mutation-pins (2) id=154849027401 success
tests / mutation-pins (3) id=154849027463 success
tests / mutation-pins (4) id=154849027565 success
tests / mutation-pins (5) id=154849027397 success
tests / mutation-pins (6) id=154849027473 success
tests / nightly-ha id=154848772623 skipped
tests / nightly-status id=154848163070 failure
tests / replay id=154848769754 success
tests / typing id=154848769740 success
validate id=154909304871 skipped
validate / validate-hacs id=154848163034 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4343's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
head-note: ## Head does not name the dispatched head 28efef15b8fd225df4040403250534761c21a28f -- repair: the body's ## Head must name 28efef15b8fd225df4040403250534761c21a28f; `tools/audit/seat/update_pr.sh fix/r11-owner-legionella-never-completes-1217 - <body-file>` (PR branch fix/r11-owner-legionella-never-completes-1217)
required-red: required context `gate` concluded failure at 28efef15b8fd225df4040403250534761c21a28f (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4343's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified - solve limits (`coordinator.py` `_solve_record` and `_whatif_solve`; `optimizer.py` limits, `blocked=h.dhw_blocked`);
             no segment of this names a program this check knows
  unverified - the mode-block log and `check_mode_block`;
             no segment of this names a program this check knows
  unverified - the fuse advisor's evidence skip;
             no segment of this names a program this check knows
  unverified - `supply_hold.py`'s both-channels OFF skip;
             no segment of this names a program this check knows
  unverified - `sysid.py`'s experiment refusal;
             no segment of this names a program this check knows
  unverified - `pump_signals.as_dict` diagnostics.
             no segment of this names a program this check knows
  ok         PYTHONPATH=tests/hastub python3 tests/features_dhw.py
             `tests/features_dhw.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 99d5cea938fce3eb7836ee9f6c272274def7d642
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified git grep -n "\.dhw_blocked\b\|\.space_blocked\b\|makes_no_dhw" -- custom_components
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         tests/manual_plan.py
             `tests/manual_plan.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub GOLDEN_MODE=drift python3 tests/golden.py
             `tests/golden.py` is in the tree at this head

FIGURES: 7 resolved, 7 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.RETURN_DEL.7d8da489~3.json b/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.RETURN_DEL.7d8da489~3.json
deleted file mode 100644
index 77bb9a0b00..0000000000
--- a/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.RETURN_DEL.7d8da489~3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/disinfection.py:DisinfectionSwitch.turn_on RETURN_DEL 7d8da489#3",
-  "killed_by": "tests/features.py",
-  "old": "            return False",
-  "reason": "Recorded by `mutation_table.py --drain` against e8c67e1d3df151a8f273443a5ac5f736fb543782: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.dc140971.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.dc140971.json
deleted file mode 100644
index 55322fd5f9..0000000000
--- a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.dc140971.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track_cycle CMP_BOUND dc140971",
-  "killed_by": "tests/guard_pins.py",
-  "old": "            and utc_elapsed_seconds(self.last_cycle, started) >= 0",
-  "reason": "Pinned by R11-MUTPIN-legionella (mutant_run.py --spec, NULL surviving): CMP_BOUND (`and utc_elapsed_seconds(self.last_cycle, started) > 0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1, failing only `R11-MUTPIN-legionella dc140971 a credit at the boost's start instant is success`."
-}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.4a1f7bac.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.4a1f7bac.json
deleted file mode 100644
index c0e5d561b0..0000000000
--- a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.4a1f7bac.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track_cycle GUARD_OFF 4a1f7bac",
-  "killed_by": "tests/features.py",
-  "old": "        if credited:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.7bdea1c6.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.7bdea1c6.json
deleted file mode 100644
index b398781971..0000000000
--- a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.7bdea1c6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track_cycle GUARD_OFF 7bdea1c6",
-  "killed_by": "tests/features.py",
-  "old": "        if commanded:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=46."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.BOOLOP.1ad39ff0.json b/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.BOOLOP.1ad39ff0.json
deleted file mode 100644
index efb4a2d201..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.BOOLOP.1ad39ff0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:classify_dhw_steps BOOLOP 1ad39ff0",
-  "killed_by": "tests/manual_plan.py",
-  "old": "        if legionella_step is not None and i == legionella_step:",
-  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if legionella_step is not None or i == legionella_step:`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.GUARD_OFF.1ad39ff0.json b/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.GUARD_OFF.1ad39ff0.json
deleted file mode 100644
index 22bc15c1b6..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.GUARD_OFF.1ad39ff0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:classify_dhw_steps GUARD_OFF 1ad39ff0",
-  "killed_by": "tests/manual_plan.py",
-  "old": "        if legionella_step is not None and i == legionella_step:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_legionella_block.CMP_BOUND.f0f20376.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_legionella_block.CMP_BOUND.f0f20376.json
new file mode 100644
index 0000000000..a2e39a0d68
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_legionella_block.CMP_BOUND.f0f20376.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_legionella_block CMP_BOUND f0f20376",
+  "old": "    return range(int(off[off < step].max(initial=-1)) + 1, int(off[off > step].min(initial=len(powered))))",
+  "reason": "`off < step` -> `off <= step` cannot change the result: the guard above returns early unless `powered[step]` is True, so `step` is never an index of `~powered` (`off`), and `off <= step` selects the same elements as `off < step`.",
+  "verdict": "equivalent"
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/README.md b/README.md
index ba33f87577..7311278d5e 100644
--- a/README.md
+++ b/README.md
@@ -1118,6 +1118,7 @@ Each clears itself once the cause is gone.
 - **Heat pump operating mode entity is not reporting** — the plan stops being held to the last mode it read. Check the entity, or clear the slot.
 - **The pump's disinfection switch may still be on** — a disinfection switch the optimizer turned on cannot be read any more. Check the pump and turn the switch off by hand.
 - **The pump's disinfection switch could not be set** — Home Assistant refused the write. It is retried on every update; check the entity, or set the switch mode back to observe.
+- **Heat pump refuses the disinfection switch** — the optimizer turned the switch on for an anti-legionella cycle and the pump switched it back off or refused it, twice in that cycle. Many pumps accept their disinfection program only while their operating mode makes hot water; check the mode during the cycle. The next cycle tries again.
 - **Hot water disinfection is overdue: the heat pump's mode blocks it** — the pump reports a mode that makes no hot water, so the cycle cannot be scheduled. Change the pump's mode.
 - **Hot water has not been disinfected for N days** — no cycle has been confirmed at temperature within the interval. An immersion heater for the last few degrees, or a disinfection temperature the system can hold, is the usual answer.
 - **Hot water is not reaching the disinfection temperature** — the cycle ran and the tank fell short. Same remedies as above; the cycle is retried about a day later.
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 42cd3918f3..d40ea284a2 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -3887,7 +3887,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             ctx._config,
             action=lambda: {} if self._mode == MODE_OFF else planned(),  # off writes nothing
             disinfect=_disinfection_switch(hass, ctx._config),
-            dhw_blocked=lambda: self._pump_signals.dhw_blocked,
+            dhw_blocked=lambda: self._pump_signals.makes_no_dhw,
         )
 
     def _init_thermal_learning(self, hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
diff --git a/custom_components/heatpump_optimizer/disinfection.py b/custom_components/heatpump_optimizer/disinfection.py
index 64767ef65f..50bef8189f 100644
--- a/custom_components/heatpump_optimizer/disinfection.py
+++ b/custom_components/heatpump_optimizer/disinfection.py
@@ -76,6 +76,10 @@ ReadState = Callable[[str], "str | None"]
 #: stalling the update cycle that awaits it.
 WRITE_TIMEOUT_S: float = 10.0
 
+#: ON writes per boost. One retry absorbs a transient fault; a third write to
+#: a device that refused twice is the flip storm.
+ON_ATTEMPTS_PER_BOOST: int = 2
+
 
 async def _no_persist() -> None:
     """The default persistence hook: nothing to save to."""
@@ -97,6 +101,10 @@ class DisinfectionSwitch:
         #: True once this boost's ON is satisfied (written, or found already
         #: on), so it is not re-sent every cycle.
         self.memo: bool | None = None
+        #: ON writes issued during the current boost.
+        self.on_attempts: int = 0
+        #: The device read OFF a switch this boost turned on.
+        self.reverted: bool = False
         #: True while the most recent write attempt raised, and to which switch.
         self.failed: bool = False
         self.failed_entity: str | None = None
@@ -151,6 +159,9 @@ class DisinfectionSwitch:
             # did not start is not claimed, so it is never switched off here.
             self.memo = True
             return True
+        if self.on_attempts >= ON_ATTEMPTS_PER_BOOST:
+            return False
+        self.on_attempts += 1
         claimed = entity_id not in self.owned
         if claimed:
             # The intent is on disk before the write, so a crash between the
@@ -165,6 +176,17 @@ class DisinfectionSwitch:
         self.memo = True
         return True
 
+    def end_boost(self) -> None:
+        """The boost is over: the next one starts with a clean attempt count."""
+        self.memo = None
+        self.on_attempts = 0
+        self.reverted = False
+
+    @property
+    def unhonoured(self) -> bool:
+        """Whether this boost's ON does not hold after a revert or the bound's last write."""
+        return self.memo is not True and (self.reverted or self.on_attempts >= ON_ATTEMPTS_PER_BOOST)
+
     async def release(self, now: datetime, *, keep: str | None = None) -> None:
         """Resolve every owned switch except ``keep`` against its reading.
 
@@ -259,6 +281,18 @@ class DisinfectionSwitch:
                 reading.problem,
             )
         self.observed = self._readings.get(self.entity_id or "", (None, None))[0]
+        if self.memo is True and self.entity_id in self.owned and self.observed is False:
+            # The device switched it back off (its sent-value cache expired):
+            # drop the memo so the ON is re-tried, within the bound.
+            if not self.reverted:
+                _LOGGER.warning(
+                    "The disinfection switch %s was switched back off by the "
+                    "device after the optimizer turned it on; the heat pump may "
+                    "only accept it in a hot-water mode",
+                    self.entity_id,
+                )
+            self.reverted = True
+            self.memo = None
 
     def view(self) -> DisinfectionView:
         """The published attributes: nothing at all when no switch is involved."""
@@ -272,5 +306,6 @@ class DisinfectionSwitch:
                 "state": self._readings.get(target, (None, None))[0],
                 "turned_on_by_optimizer": target in self.owned,
                 "write_failed": self.failed,
+                "reverted": self.reverted,
             }
         }
diff --git a/custom_components/heatpump_optimizer/legionella.py b/custom_components/heatpump_optimizer/legionella.py
index 0f10764e05..dd12cb0ac6 100644
--- a/custom_components/heatpump_optimizer/legionella.py
+++ b/custom_components/heatpump_optimizer/legionella.py
@@ -188,12 +188,14 @@ class LegionellaGuard:
         #: edges in control mode and only read in observe mode.
         self.disinfect = disinfect
         disinfect.persist = self.async_save
-        #: Whether the pump's mode blocks hot water, read live on THIS cycle.
-        #: The last solve's reading (``check_mode_block``) lags a mode change
-        #: until the next solve, and the ON edge must not.
+        #: Whether the pump's live mode makes no hot water, owned or not, read
+        #: on THIS cycle. The last solve's reading (``check_mode_block``) lags
+        #: a mode change until the next solve, and the ON edge must not.
         self._dhw_blocked = dhw_blocked
         #: Whether the switch's write-failure repair is currently raised.
         self.write_failed_notice: bool = False
+        #: Whether the refused-switch repair is currently raised.
+        self.reverted_notice: bool = False
         #: Set when the bound closed a boost the plan still commands; the
         #: switch is not turned back on until the plan stops commanding it.
         self.switch_latched: bool = False
@@ -210,11 +212,8 @@ class LegionellaGuard:
         # #24: minutes the tank has HELD the disinfection temperature.
         self.hold_minutes: float = 0.0
         self.hold_last: datetime | None = None
-        # v5.1.10: the cycle the PLAN commanded, followed independently of
-        # whether the tank was ever seen at temperature. Without this the
-        # only way the timer could ever reset was an observation at
-        # ``legionella_temp - 1``, so a pump that cannot get there -- or a
-        # tank with no probe at all -- left the countdown running for ever.
+        # The cycle the PLAN commanded, followed whether or not the tank is
+        # ever seen hot, so a pump that cannot get there still moves the timer.
         self.boost_active: bool = False
         self.boost_peak: float | None = None
         self.boost_started: datetime | None = None
@@ -385,7 +384,7 @@ class LegionellaGuard:
             str(self._action().get("dhw_reason") or "") == REASON_LEGIONELLA
         )
         self.switch_latched = self.switch_latched and commanded
-        if commanded:
+        if commanded or self._program_held():
             if not self.boost_active:
                 self.boost_active = True
                 self.boost_started = now
@@ -405,11 +404,8 @@ class LegionellaGuard:
             if not expired:
                 await self._drive_switch(True)
                 return
-            # Still commanded after half a day. A cycle the tank cannot
-            # finish is re-commanded on every solve, so waiting for the boost
-            # to end is waiting for something that never happens: the window
-            # is closed here instead and judged on what it managed, which is
-            # what lets the retry be spaced and the user be told.
+            # Still commanded after the bound: a cycle the tank cannot finish
+            # never ends by itself, so it is closed and judged here.
             _LOGGER.warning(
                 "DHW anti-legionella boost has been commanded for %.0f h "
                 "without completing; recording what it achieved",
@@ -423,7 +419,10 @@ class LegionellaGuard:
             return
 
         # The boost window closed — either the plan moved on, or it outlasted
-        # the bound above. Decide what it achieved.
+        # the bound above. Decide what it achieved. A controlled switch whose
+        # ON does not hold at the close (refused, reverted, or the mode made no
+        # hot water) is read BEFORE the close resets it: no hardware shortfall.
+        unhonoured = self.disinfect.controlling and self.disinfect.memo is not True
         await self._drive_switch(False)
         started = self.boost_started
         self.boost_active = False
@@ -432,17 +431,9 @@ class LegionellaGuard:
         self.boost_peak = None
         target = float(params.dhw_legionella_temp)
 
-        # Did the observer credit a completed cycle while this boost ran? That
-        # is the only evidence of success there is, and it is the same test on
-        # both sides of the free-disinfection flag. The peak against
-        # CREDIT_INSTANT_MARGIN_K disagreed with the hold rule: a cycle peaking
-        # in [59.0, 59.5) went uncredited, unrecorded and re-commanded per solve.
-        credited = (
-            self.last_cycle is not None
-            and started is not None
-            and utc_elapsed_seconds(self.last_cycle, started) >= 0
-        )
-        if credited:
+        # The observer's credit during the boost is the only evidence of
+        # success, the same test on both sides of the free-disinfection flag.
+        if self._credited(started):
             return
         pending = self._pending_attempt()
         if pending is not None and (
@@ -455,14 +446,9 @@ class LegionellaGuard:
             return
 
         if not self._has_probe():
-            # No way to verify, ever. What is recorded is an ATTEMPT, not a
-            # completion: nothing observed the tank, and this integration
-            # publishes a plan — the actuation may be an external automation
-            # that never ran. An attempt already drives `hours_since` from
-            # 192 h to 0 exactly as a completion would, because
-            # `hours_since` counts attempts too, so claiming
-            # success bought no scheduling benefit at all and cost the ability
-            # to say the cycle is unverified. It is said instead.
+            # No way to verify, ever: an ATTEMPT, never a completion. It
+            # spaces ``hours_since`` exactly as a completion would, so claiming
+            # success would buy nothing and hide that the cycle is unverified.
             self.hold_minutes = 0.0
             self.attempt = now
             self.attempt_peak = None
@@ -477,9 +463,7 @@ class LegionellaGuard:
             return
 
         if peak is None:
-            # A probe exists but said nothing for the whole boost. Nothing was
-            # observed, so nothing is claimed — but the retry is still spaced
-            # by ``DHW_LEGIONELLA_RETRY_HOURS``, not repeated on every solve.
+            # A silent probe: nothing claimed, the retry still spaced.
             self.attempt = now
             self.attempt_peak = None
             _LOGGER.warning(
@@ -492,16 +476,19 @@ class LegionellaGuard:
         self.attempt = now
         self.attempt_peak = float(peak)
         if peak >= target - 1.0:
-            # It got to temperature but the completion was never credited —
-            # under the free-disinfection flag that means the hold was not
-            # observed for long enough. The retry is spaced by ``hours_since``,
-            # and no "cannot reach temperature" notice is raised, because the
-            # tank plainly can.
+            # At temperature but never credited (under free disinfection, a
+            # hold too short): retried, and no unreachable notice.
             _LOGGER.warning(
                 "DHW anti-legionella cycle reached %.1f °C but the completion "
                 "could not be confirmed; it will be retried within a day",
                 peak,
             )
+        elif unhonoured:
+            _LOGGER.warning(
+                "DHW anti-legionella cycle reached only %.1f °C with its "
+                "disinfection switch not on; retried within a day",
+                peak,
+            )
         else:
             # Commanded, run, and the tank topped out below the disinfection
             # temperature. This is the achievable maximum for this pump and
@@ -537,7 +524,7 @@ class LegionellaGuard:
             await switch.turn_on(dhw_blocked=self._dhw_blocked())
             await switch.release(now, keep=switch.entity_id)
         else:
-            switch.memo = None
+            switch.end_boost()
             await switch.release(now)
         if (tuple(switch.owned), self.switch_latched) != self._switch_saved:
             await self.async_save()
@@ -555,6 +542,17 @@ class LegionellaGuard:
                 translation_key="dhw_disinfection_switch_lost",
                 translation_placeholders={"entity_id": entity_id},
             )
+        # Raised once the device reverted the ON or refused the bound's last
+        # write; cleared when an ON holds or control stops.
+        refused = switch.controlling and switch.unhonoured
+        if refused != self.reverted_notice and (refused or switch.memo is True or not switch.controlling):
+            self.reverted_notice = refused
+            set_issue(
+                self.hass,
+                "dhw_disinfection_reverted",
+                refused,
+                placeholders={"entity_id": str(switch.entity_id)},
+            )
         if switch.failed == self.write_failed_notice:
             return
         self.write_failed_notice = switch.failed
@@ -589,6 +587,17 @@ class LegionellaGuard:
         self.check_overdue()
         return self.hours_since()
 
+    def _program_held(self) -> bool:
+        """Whether a boost whose switch holds ON waits, with a probe, for the
+        observer's credit: the plan's model may heat the tank in one step."""
+        switch = self.disinfect
+        return self.boost_active and switch.controlling and switch.memo is True and (
+            self._has_probe() and not self._credited(self.boost_started))
+
+    def _credited(self, started: datetime | None) -> bool:
+        """Whether the observer credited a cycle since ``started``."""
+        return self.last_cycle is not None and started is not None and utc_elapsed_seconds(self.last_cycle, started) >= 0
+
     def _has_probe(self) -> bool:
         """Whether a tank sensor is configured to verify a cycle at all."""
         return bool(EntryConfig.from_mapping(self._config).dhw_temp_entity)
@@ -608,14 +617,8 @@ class LegionellaGuard:
         params = self._params()
         legionella = float(params.dhw_legionella_temp)
         setpoint = float(params.dhw_setpoint)
-        # The stock pair says nothing. `dhw_enabled=True` alone gives 55/60,
-        # both straight from DEFAULT_*, so raising a WARNING-severity,
-        # non-fixable Repairs card on it put a permanent card on every fresh
-        # install — one whose own text reads "That is allowed and nothing is
-        # wrong", which is not what a Repairs card is for. Nothing about the
-        # stock pair is a surprise the user needs telling; a pair they edited
-        # to differ still is. The config flow logs the same fact at save time
-        # for anyone who does set it up that way.
+        # The stock pair (both DEFAULT_*) says nothing: a card on it sat on
+        # every fresh install. A pair the user edited to differ still does.
         stock = (
             legionella == float(DEFAULT_DHW_LEGIONELLA_TEMP)
             and setpoint == float(DEFAULT_DHW_SETPOINT)
@@ -675,12 +678,8 @@ class LegionellaGuard:
     def raise_unverified_issue(self, target: float) -> None:
         """Say that the cycle was commanded but nothing confirmed it ran.
 
-        This integration publishes a plan; whether the pump obeyed it is
-        something only a tank temperature can answer. Without one, a
-        commanded cycle is a request, not a disinfection — and telling the
-        user their water is being disinfected weekly when nothing checked is
-        the one failure mode worth a notice all by itself. Persistent,
-        because the fact survives a restart.
+        Only a tank temperature says whether the pump obeyed the plan.
+        Persistent, because the fact survives a restart.
         """
         set_issue(
             self.hass,
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index 4c2b5eb7aa..860358de28 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -2487,13 +2487,9 @@ def classify_space_steps(
 ) -> list[str]:
     """Why each space-heating step is where it is.
 
-    The plan sensors published *which* slots were chosen but never *why*. A
-    slot could be cheapest-price, comfort-floor, weather pre-heat, terminal
-    value, solar self-consumption or simply scheduled, and nothing
-    distinguished them — so an unexpected slot was indistinguishable from a
-    bug. That makes the optimizer
-    hard to trust and hard to support, and it makes bug reports much weaker
-    than they could be.
+    A slot may be cheapest-price, comfort-floor, weather pre-heat, terminal
+    value, solar self-consumption or simply scheduled; the reason tells an
+    unexpected slot from a bug.
 
     The classification is a post-hoc reading of the solved plan rather than
     something the solver emits, because the objective is a single scalar and
@@ -2549,6 +2545,14 @@ class IdleContext:
     caps: np.ndarray | None = None
 
 
+def _legionella_block(powered: np.ndarray, step: int | None) -> range:
+    """The powered run holding ``step``: the run-up and hold are the cycle, so all carry its reason."""
+    if step is None or not 0 <= step < len(powered) or not powered[step]:
+        return range(0)
+    off = np.flatnonzero(~np.asarray(powered, dtype=bool))
+    return range(int(off[off < step].max(initial=-1)) + 1, int(off[off > step].min(initial=len(powered))))
+
+
 def classify_dhw_steps(
     power: np.ndarray,
     in_window: np.ndarray,
@@ -2558,12 +2562,7 @@ def classify_dhw_steps(
     threshold: float = CHANNEL_ACTIVE_KW,
     idle: IdleContext | None = None,
 ) -> list[str]:
-    """Why each hot-water step is where it is.
-
-    Idle steps take the same sub-codes as space heating. A caller that passes
-    no ``idle`` context gets ``idle``, which is what a hot-water path with
-    none of those arrays in hand used to publish as an empty explanation.
-    """
+    """Why each hot-water step is where it is; idle steps take space heating's sub-codes."""
     ctx = idle or IdleContext()
     reasons: list[str] = []
     power, other = _heating_draws(power, ctx.other)
@@ -2571,11 +2570,12 @@ def classify_dhw_steps(
         n_steps, power, ctx.prices, ctx.level, ctx.floor, ctx.surplus,
         other, ctx.caps, threshold,
     )
+    legionella_block = _legionella_block(power[:n_steps] > threshold, legionella_step)
     for i in range(n_steps):
         if power[i] <= threshold:
             reasons.append(codes[i])
             continue
-        if legionella_step is not None and i == legionella_step:
+        if i in legionella_block:
             reasons.append(REASON_LEGIONELLA)
             continue
         if i < len(ready_temps) and ready_temps[i] > 0:
@@ -2671,10 +2671,8 @@ def _dhw_reason_list(
 ) -> list[str]:
     """Hot-water reasons for a result, including when the caller has no windows.
 
-    The shared builder used to store an empty list and let only the DHW path
-    fill it, so any result that carried hot-water power without that second
-    assignment published no reason at all. Idle steps still get the sub-codes
-    when the caller has no demand windows to pass.
+    Any result carrying hot-water power publishes a reason; idle steps get the
+    sub-codes even with no demand windows to pass.
     """
     if dhw_power is None:
         return []
diff --git a/custom_components/heatpump_optimizer/payload.py b/custom_components/heatpump_optimizer/payload.py
index d8a55c7e80..ca135499e8 100644
--- a/custom_components/heatpump_optimizer/payload.py
+++ b/custom_components/heatpump_optimizer/payload.py
@@ -217,6 +217,7 @@ class DisinfectionSwitch(TypedDict, total=False):
     state: bool | None
     turned_on_by_optimizer: bool
     write_failed: bool
+    reverted: bool
 
 
 class InputProblem(TypedDict, total=False):
diff --git a/custom_components/heatpump_optimizer/pump_signals.py b/custom_components/heatpump_optimizer/pump_signals.py
index eac4773879..f3b7dcfc41 100644
--- a/custom_components/heatpump_optimizer/pump_signals.py
+++ b/custom_components/heatpump_optimizer/pump_signals.py
@@ -349,6 +349,14 @@ class PumpSignals:
         """Whether the plan must not promise hot water."""
         return self.mode_observed and not self.mode_owned and not self.mode.dhw
 
+    @property
+    def makes_no_dhw(self) -> bool:
+        """Whether the pump's live mode makes no hot water, whoever wrote it.
+
+        ``dhw_blocked`` stays the planner's limit, which an owned mode is not.
+        """
+        return self.mode_observed and not self.mode.dhw
+
     def as_dict(self) -> HeatPumpSignals:
         """The diagnostics view."""
         return {
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index cf586788bd..71f8ccc85e 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -2377,6 +2377,10 @@
       "title": "The pump's disinfection switch could not be set",
       "description": "The anti-legionella cycle tried to set {entity_id}, and Home Assistant refused the call, so the pump's own disinfection program may not be running when the plan expects it to. The write is retried on every update, and this notice clears itself as soon as one goes through. Check that the entity exists and is available, or set the disinfection switch mode back to observe."
     },
+    "dhw_disinfection_reverted": {
+      "title": "Heat pump refuses the disinfection switch",
+      "description": "The optimizer turned on {entity_id} for an anti-legionella cycle, and the heat pump switched it back off or did not accept it, twice in this cycle. Many pumps only accept their disinfection program while their operating mode makes hot water. Check the pump's operating mode during the cycle; the optimizer will try again at the next cycle."
+    },
     "dhw_legionella_mode_blocked": {
       "title": "Hot water disinfection is overdue: the heat pump's mode blocks it",
       "description": "The anti-legionella cycle was due {overdue_days} day(s) ago, but the heat pump reports an operating mode that makes no hot water at all, so the plan has nowhere to put the cycle and is not scheduling it. Nothing is being changed on your behalf: hot water is never planned into a mode the pump cannot serve, because that would promise water the hardware refuses to heat. The tank is simply not being disinfected while the pump stays in this mode. Switch the pump to a mode that includes hot water, or turn the disinfection cycle off if that is deliberate. It normally runs every {interval_days} days, and this notice clears as soon as a cycle can be planned again."
diff --git a/custom_components/heatpump_optimizer/translations/da.json b/custom_components/heatpump_optimizer/translations/da.json
index 5100b468da..373f69e7b6 100644
--- a/custom_components/heatpump_optimizer/translations/da.json
+++ b/custom_components/heatpump_optimizer/translations/da.json
@@ -2377,6 +2377,10 @@
       "title": "Pumpens desinfektionskontakt kunne ikke indstilles",
       "description": "Anti-legionella-cyklussen forsøgte at indstille {entity_id}, og Home Assistant afviste kaldet, så pumpens eget desinfektionsprogram kører muligvis ikke, når planen forventer det. Skrivningen forsøges igen ved hver opdatering, og denne meddelelse forsvinder af sig selv, så snart en går igennem. Kontrollér, at entiteten findes og er tilgængelig, eller sæt tilstanden for desinfektionskontakten tilbage til observer."
     },
+    "dhw_disinfection_reverted": {
+      "title": "Varmepumpen afviser desinfektionskontakten",
+      "description": "Optimeringen tændte {entity_id} til en anti-legionella-cyklus, og varmepumpen slukkede den igen eller accepterede den ikke, to gange i denne cyklus. Mange pumper accepterer kun deres desinfektionsprogram, mens deres driftstilstand producerer varmt vand. Kontrollér pumpens driftstilstand under cyklussen; optimeringen prøver igen i næste cyklus."
+    },
     "dhw_legionella_mode_blocked": {
       "title": "Desinfektion af varmt vand er forsinket: varmepumpens tilstand blokerer den",
       "description": "Anti-legionella-cyklussen skulle have kørt for {overdue_days} dag(e) siden, men varmepumpen rapporterer en driftstilstand, der slet ikke laver varmt vand, så planen har ingen steder at lægge cyklussen og planlægger den ikke. Intet ændres på dine vegne: varmt vand planlægges aldrig i en tilstand, pumpen ikke kan levere, fordi det ville love vand, som hardwaren nægter at opvarme. Tanken desinficeres simpelthen ikke, mens pumpen forbliver i denne tilstand. Skift pumpen til en tilstand, der inkluderer varmt vand, eller slå desinfektionscyklussen fra, hvis det er bevidst. Den kører normalt hver {interval_days}. dag, og denne meddelelse forsvinder, så snart en cyklus igen kan planlægges."
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 0c8d87c595..061cf46551 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -2377,6 +2377,10 @@
       "title": "Der Desinfektionsschalter der Pumpe konnte nicht gesetzt werden",
       "description": "Der Legionellenzyklus wollte {entity_id} setzen, und Home Assistant hat den Aufruf abgelehnt, sodass das Desinfektionsprogramm der Pumpe möglicherweise nicht läuft, wenn der Plan es erwartet. Der Schreibvorgang wird bei jeder Aktualisierung wiederholt, und dieser Hinweis verschwindet von selbst, sobald einer durchgeht. Prüfe, ob die Entität existiert und verfügbar ist, oder stelle den Modus des Desinfektionsschalters wieder auf Beobachten."
     },
+    "dhw_disinfection_reverted": {
+      "title": "Wärmepumpe lehnt den Desinfektionsschalter ab",
+      "description": "Der Optimierer hat {entity_id} für einen Legionellen-Zyklus eingeschaltet, und die Wärmepumpe hat ihn wieder ausgeschaltet oder nicht angenommen, zweimal in diesem Zyklus. Viele Pumpen akzeptieren ihr Desinfektionsprogramm nur, solange ihre Betriebsart Warmwasser bereitet. Prüfen Sie die Betriebsart der Pumpe während des Zyklus; der Optimierer versucht es im nächsten Zyklus erneut."
+    },
     "dhw_legionella_mode_blocked": {
       "title": "Die Warmwasserdesinfektion ist überfällig: Der Modus der Wärmepumpe blockiert sie",
       "description": "Der Legionellenzyklus war vor {overdue_days} Tag(en) fällig, doch die Wärmepumpe meldet einen Betriebsmodus, der überhaupt kein Warmwasser erzeugt. Der Plan hat daher keine Stelle für den Zyklus und plant ihn nicht ein. In deinem Namen wird nichts geändert: Warmwasser wird nie in einen Modus geplant, den die Pumpe nicht bedienen kann, denn das würde Wasser versprechen, das die Hardware nicht erwärmt. Der Speicher wird einfach nicht desinfiziert, solange die Pumpe in diesem Modus bleibt. Schalte die Pumpe in einen Modus mit Warmwasser oder schalte den Desinfektionszyklus ab, falls das beabsichtigt ist. Er läuft normalerweise alle {interval_days} Tage, und dieser Hinweis verschwindet, sobald ein Zyklus wieder eingeplant werden kann."
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index cf586788bd..71f8ccc85e 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -2377,6 +2377,10 @@
       "title": "The pump's disinfection switch could not be set",
       "description": "The anti-legionella cycle tried to set {entity_id}, and Home Assistant refused the call, so the pump's own disinfection program may not be running when the plan expects it to. The write is retried on every update, and this notice clears itself as soon as one goes through. Check that the entity exists and is available, or set the disinfection switch mode back to observe."
     },
+    "dhw_disinfection_reverted": {
+      "title": "Heat pump refuses the disinfection switch",
+      "description": "The optimizer turned on {entity_id} for an anti-legionella cycle, and the heat pump switched it back off or did not accept it, twice in this cycle. Many pumps only accept their disinfection program while their operating mode makes hot water. Check the pump's operating mode during the cycle; the optimizer will try again at the next cycle."
+    },
     "dhw_legionella_mode_blocked": {
       "title": "Hot water disinfection is overdue: the heat pump's mode blocks it",
       "description": "The anti-legionella cycle was due {overdue_days} day(s) ago, but the heat pump reports an operating mode that makes no hot water at all, so the plan has nowhere to put the cycle and is not scheduling it. Nothing is being changed on your behalf: hot water is never planned into a mode the pump cannot serve, because that would promise water the hardware refuses to heat. The tank is simply not being disinfected while the pump stays in this mode. Switch the pump to a mode that includes hot water, or turn the disinfection cycle off if that is deliberate. It normally runs every {interval_days} days, and this notice clears as soon as a cycle can be planned again."
diff --git a/custom_components/heatpump_optimizer/translations/fi.json b/custom_components/heatpump_optimizer/translations/fi.json
index ea0aebd815..4bc7948cc0 100644
--- a/custom_components/heatpump_optimizer/translations/fi.json
+++ b/custom_components/heatpump_optimizer/translations/fi.json
@@ -2377,6 +2377,10 @@
       "title": "Pumpun desinfiointikytkintä ei voitu asettaa",
       "description": "Legionellakierto yritti asettaa {entity_id}:n, ja Home Assistant kieltäytyi kutsusta, joten pumpun oma desinfiointiohjelma ei välttämättä käy, kun suunnitelma sitä odottaa. Kirjoitusta yritetään uudelleen jokaisella päivityksellä, ja tämä ilmoitus poistuu itsestään heti, kun yksi onnistuu. Tarkista, että entiteetti on olemassa ja saatavilla, tai aseta desinfiointikytkimen tila takaisin arvoon Tarkkaile."
     },
+    "dhw_disinfection_reverted": {
+      "title": "Lämpöpumppu hylkää desinfiointikytkimen",
+      "description": "Optimoija kytki päälle kohteen {entity_id} legionellasyklia varten, ja lämpöpumppu kytki sen takaisin pois tai ei hyväksynyt sitä, kahdesti tässä syklissä. Monet pumput hyväksyvät desinfiointiohjelmansa vain, kun niiden käyttötila tuottaa lämmintä käyttövettä. Tarkista pumpun käyttötila syklin aikana; optimoija yrittää uudelleen seuraavassa syklissä."
+    },
     "dhw_legionella_mode_blocked": {
       "title": "Lämpimän veden desinfiointi on myöhässä: lämpöpumpun tila estää sen",
       "description": "Legionellakierron olisi pitänyt ajaa {overdue_days} päivä(ä) sitten, mutta lämpöpumppu ilmoittaa toimintatilan, joka ei tee lämmintä vettä lainkaan, joten suunnitelmalla ei ole paikkaa kierrolle eikä sitä ajoiteta. Mitään ei muuteta puolestasi: lämmintä vettä ei koskaan suunnitella tilaan, jota pumppu ei voi palvella, koska se lupaisi vettä, jota laitteisto kieltäytyy lämmittämästä. Varaajaa ei yksinkertaisesti desinfioida, kun pumppu pysyy tässä tilassa. Vaihda pumppu tilaan, joka sisältää lämpimän veden, tai kytke desinfiointikierto pois, jos se on tarkoituksellista. Se ajetaan normaalisti {interval_days} päivän välein, ja tämä ilmoitus poistuu heti, kun kierto voidaan taas suunnitella."
diff --git a/custom_components/heatpump_optimizer/translations/nb.json b/custom_components/heatpump_optimizer/translations/nb.json
index 961a0c0058..379388f6c0 100644
--- a/custom_components/heatpump_optimizer/translations/nb.json
+++ b/custom_components/heatpump_optimizer/translations/nb.json
@@ -2377,6 +2377,10 @@
       "title": "Pumpens desinfeksjonsbryter kunne ikke settes",
       "description": "Antilegionella-syklusen prøvde å sette {entity_id}, og Home Assistant avviste kallet, så pumpens eget desinfeksjonsprogram kjører kanskje ikke når planen forventer det. Skrivingen prøves på nytt ved hver oppdatering, og dette varselet fjernes av seg selv så snart en går gjennom. Sjekk at entiteten finnes og er tilgjengelig, eller sett modusen for desinfeksjonsbryteren tilbake til observer."
     },
+    "dhw_disinfection_reverted": {
+      "title": "Varmepumpen avviser desinfeksjonsbryteren",
+      "description": "Optimaliseringen slo på {entity_id} for en anti-legionella-syklus, og varmepumpen slo den av igjen eller godtok den ikke, to ganger i denne syklusen. Mange pumper godtar bare desinfeksjonsprogrammet sitt mens driftsmodusen lager varmtvann. Sjekk pumpens driftsmodus under syklusen; optimaliseringen prøver igjen i neste syklus."
+    },
     "dhw_legionella_mode_blocked": {
       "title": "Varmtvannsdesinfeksjon er forsinket: varmepumpens modus blokkerer den",
       "description": "Antilegionella-syklusen skulle vært kjørt for {overdue_days} dag(er) siden, men varmepumpen melder en driftsmodus som ikke lager varmtvann i det hele tatt, så planen har ingen plass å legge syklusen og planlegger den ikke. Ingenting endres på dine vegne: varmtvann planlegges aldri inn i en modus pumpen ikke kan betjene, fordi det ville love vann maskinvaren nekter å varme. Tanken desinfiseres rett og slett ikke så lenge pumpen blir i denne modusen. Bytt pumpen til en modus som inkluderer varmtvann, eller slå av desinfeksjonssyklusen hvis det er med vilje. Den kjører normalt hver {interval_days}. dag, og dette varselet fjernes så snart en syklus kan planlegges igjen."
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index b948eb199f..544747a1c4 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -2377,6 +2377,10 @@
       "title": "Pumpens desinfektionsbrytare kunde inte ställas",
       "description": "Legionellacykeln försökte ställa {entity_id}, men Home Assistant avvisade anropet, så pumpens eget desinfektionsprogram kanske inte körs när planen räknar med det. Skrivningen görs om vid varje uppdatering, och meddelandet försvinner av sig självt så snart en går igenom. Kontrollera att entiteten finns och är tillgänglig, eller ställ tillbaka desinfektionsbrytarens läge på observera."
     },
+    "dhw_disinfection_reverted": {
+      "title": "Värmepumpen avvisar desinfektionsbrytaren",
+      "description": "Optimeraren slog på {entity_id} för en anti-legionella-cykel, och värmepumpen slog av den igen eller godtog den inte, två gånger i denna cykel. Många pumpar godtar bara sitt desinfektionsprogram medan driftläget producerar varmvatten. Kontrollera pumpens driftläge under cykeln; optimeraren försöker igen i nästa cykel."
+    },
     "dhw_legionella_mode_blocked": {
       "title": "Desinfektionen av varmvattnet är försenad: värmepumpens driftläge blockerar den",
       "description": "Legionellacykeln skulle ha körts för {overdue_days} dygn sedan, men värmepumpen rapporterar ett driftläge som inte kan göra varmvatten alls, så planen har ingenstans att lägga cykeln och schemalägger den inte. Ingenting ändras åt dig: varmvatten planeras aldrig in i ett läge pumpen inte kan leverera, eftersom det skulle lova vatten som hårdvaran vägrar värma. Tanken desinficeras helt enkelt inte så länge pumpen står kvar i det här läget. Byt till ett driftläge som omfattar varmvatten, eller stäng av desinfektionscykeln om det är avsiktligt. Den körs normalt var {interval_days} dygn, och meddelandet försvinner så snart en cykel kan planeras igen."
diff --git a/dev/programme/delivery/4343.md b/dev/programme/delivery/4343.md
new file mode 100644
index 0000000000..b0c75e1479
--- /dev/null
+++ b/dev/programme/delivery/4343.md
@@ -0,0 +1 @@
+- [#4343](https://github.com/tvofi/heatpump_optimizer/pull/4343) — **open**, fix: the legionella cycle completes and is recorded (R11-OWNER-LEGIONELLA-NEVER-COMPLETES)
diff --git a/tests/case_select.py b/tests/case_select.py
index c7a01118e1..a71d4145d3 100644
--- a/tests/case_select.py
+++ b/tests/case_select.py
@@ -66,7 +66,8 @@ VERSION = 1
 SCRIPTS = ("tests/features.py", "tests/entities.py", "tests/features_plan.py",
            "tests/features_surface.py", "tests/features_inputs.py",
            "tests/features_model.py",
-           "tests/features_actuation.py", "tests/features_cycle.py")
+           "tests/features_actuation.py", "tests/features_cycle.py",
+           "tests/features_dhw.py")
 _TOOL_ID = 4  # a sys.monitoring tool slot no debugger, profiler or coverage tool claims
 
 # In-place methods that change their receiver (design 25fa1f76, section 3).
diff --git a/tests/ci_budgets.json b/tests/ci_budgets.json
index 2d5617016f..d24913fb3a 100644
--- a/tests/ci_budgets.json
+++ b/tests/ci_budgets.json
@@ -25,8 +25,8 @@
  "archscore.untyped_payload_keys": 0,
  "archscore.unused_boundary_imports": 0,
  "critical_path_minutes": 23.574,
- "reason": "script_runs_per_push 70 -> 72 and script_runs_full_case_pr 82 -> 84 (R11-AI-SETUP-ASSISTANT-P2, under the owner's scope-all mandate 6893738184): tests/assistant.py, the AI setup assistant pure-core and Design C flow test script, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (42+28 -> 43+29), and once more each on a full-case pull-request run; no other row re-recorded. Previous reason: script_runs_per_push 68 -> 70 and script_runs_full_case_pr 80 -> 82 (R11-REINTAKE-test-barriers, D1-s1-02, under the owner's scope-all mandate 6893738184): tests/features_cycle.py, the cycle seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names cycle for the harness on_unload-order span, which the freeze refuses in features.py by its line cap), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; no other row re-recorded. Previous reason: script_runs_per_push 66 -> 68 and script_runs_full_case_pr 78 -> 80 (R11-SEAM-combi-split, merge of origin/main 37086c73d8 under the owner's scope-all mandate 6893738184): main recorded 64 -> 66 and 76 -> 78 for tests/features_model.py (R11-OUTSIDE-COP-SOURCE); the branch recorded the same +2 for tests/features_inputs.py, the inputs seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 (R11-OUTSIDE-COP-SOURCE, #4002 by Markus8510, merge of origin/main 7c9ffb609d after R11-OWNER-COOLING-AUTORETURN): main recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py; the branch adds tests/features_model.py, the model seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 62 -> 64 and script_runs_full_case_pr 74 -> 76 (R11-OWNER-COOLING-AUTORETURN, merged over origin/main 6aee1e5b92, which recorded 60 -> 62 and 72 -> 74 for tests/boost_duration.py): tests/features_actuation.py, the actuation seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names actuation for the cooling-return span, which the freeze refuses in features.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
+ "reason": "script_runs_per_push 72 -> 74 and script_runs_full_case_pr 84 -> 86 (R11 legionella retry and hold tests): tests/features_dhw.py, the dhw seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, and once more each on a full-case pull-request run; no other row re-recorded. Previous reason: script_runs_per_push 70 -> 72 and script_runs_full_case_pr 82 -> 84 (R11-AI-SETUP-ASSISTANT-P2, under the owner's scope-all mandate 6893738184): tests/assistant.py, the AI setup assistant pure-core and Design C flow test script, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (42+28 -> 43+29), and once more each on a full-case pull-request run; no other row re-recorded. Previous reason: script_runs_per_push 68 -> 70 and script_runs_full_case_pr 80 -> 82 (R11-REINTAKE-test-barriers, D1-s1-02, under the owner's scope-all mandate 6893738184): tests/features_cycle.py, the cycle seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names cycle for the harness on_unload-order span, which the freeze refuses in features.py by its line cap), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; no other row re-recorded. Previous reason: script_runs_per_push 66 -> 68 and script_runs_full_case_pr 78 -> 80 (R11-SEAM-combi-split, merge of origin/main 37086c73d8 under the owner's scope-all mandate 6893738184): main recorded 64 -> 66 and 76 -> 78 for tests/features_model.py (R11-OUTSIDE-COP-SOURCE); the branch recorded the same +2 for tests/features_inputs.py, the inputs seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 (R11-OUTSIDE-COP-SOURCE, #4002 by Markus8510, merge of origin/main 7c9ffb609d after R11-OWNER-COOLING-AUTORETURN): main recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py; the branch adds tests/features_model.py, the model seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 62 -> 64 and script_runs_full_case_pr 74 -> 76 (R11-OWNER-COOLING-AUTORETURN, merged over origin/main 6aee1e5b92, which recorded 60 -> 62 and 72 -> 74 for tests/boost_duration.py): tests/features_actuation.py, the actuation seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names actuation for the cooling-return span, which the freeze refuses in features.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
  "recorded_at": "42d4b33cf33334bf79fdf5f6e1486221d948430e",
- "script_runs_full_case_pr": 84,
- "script_runs_per_push": 72
+ "script_runs_full_case_pr": 86,
+ "script_runs_per_push": 74
 }
diff --git a/tests/closures.json b/tests/closures.json
index fa020c012b..b33cfb8d28 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -2188,6 +2188,7 @@
    "tests/features.py",
    "tests/features_actuation.py",
    "tests/features_cycle.py",
+   "tests/features_dhw.py",
    "tests/features_inputs.py",
    "tests/features_model.py",
    "tests/features_plan.py",
@@ -2666,6 +2667,7 @@
    "tests/features.py",
    "tests/features_actuation.py",
    "tests/features_cycle.py",
+   "tests/features_dhw.py",
    "tests/features_frozen_budgets.json",
    "tests/features_inputs.py",
    "tests/features_model.py",
@@ -3760,6 +3762,137 @@
    "tests/plants.py",
    "tests/profiles.py"
   ],
+  "tests/features_dhw.py": [
+   "custom_components/heatpump_optimizer/__init__.py",
+   "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
+   "custom_components/heatpump_optimizer/away.py",
+   "custom_components/heatpump_optimizer/batchmath.py",
+   "custom_components/heatpump_optimizer/battery.py",
+   "custom_components/heatpump_optimizer/boost.py",
+   "custom_components/heatpump_optimizer/circulation.py",
+   "custom_components/heatpump_optimizer/comfort_band.py",
+   "custom_components/heatpump_optimizer/comfort_floor.py",
+   "custom_components/heatpump_optimizer/comfort_learning.py",
+   "custom_components/heatpump_optimizer/const.py",
+   "custom_components/heatpump_optimizer/coordinator.py",
+   "custom_components/heatpump_optimizer/cop_law.py",
+   "custom_components/heatpump_optimizer/currency.py",
+   "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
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
+   "custom_components/heatpump_optimizer/fault_hold.py",
+   "custom_components/heatpump_optimizer/flow_anchor.py",
+   "custom_components/heatpump_optimizer/flow_lift.py",
+   "custom_components/heatpump_optimizer/flow_limit.py",
+   "custom_components/heatpump_optimizer/flow_meter.py",
+   "custom_components/heatpump_optimizer/freq_control.py",
+   "custom_components/heatpump_optimizer/frost_hold.py",
+   "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_curve.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
+   "custom_components/heatpump_optimizer/hybrid_source.py",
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
+   "custom_components/heatpump_optimizer/narrative.py",
+   "custom_components/heatpump_optimizer/number_restore.py",
+   "custom_components/heatpump_optimizer/off_restore.py",
+   "custom_components/heatpump_optimizer/open_meteo.py",
+   "custom_components/heatpump_optimizer/optimizer.py",
+   "custom_components/heatpump_optimizer/payload.py",
+   "custom_components/heatpump_optimizer/plan_slots.py",
+   "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/power_guard.py",
+   "custom_components/heatpump_optimizer/presets.py",
+   "custom_components/heatpump_optimizer/price_model.py",
+   "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/process_plant.py",
+   "custom_components/heatpump_optimizer/pump_arbiter.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
+   "custom_components/heatpump_optimizer/pump_schedule.py",
+   "custom_components/heatpump_optimizer/pump_signals.py",
+   "custom_components/heatpump_optimizer/pv.py",
+   "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
+   "custom_components/heatpump_optimizer/room_history.py",
+   "custom_components/heatpump_optimizer/room_record.py",
+   "custom_components/heatpump_optimizer/rooms.py",
+   "custom_components/heatpump_optimizer/running_signal.py",
+   "custom_components/heatpump_optimizer/runs.py",
+   "custom_components/heatpump_optimizer/scenario_offer.py",
+   "custom_components/heatpump_optimizer/scenario_savings.py",
+   "custom_components/heatpump_optimizer/setpoint_check.py",
+   "custom_components/heatpump_optimizer/slab_keep.py",
+   "custom_components/heatpump_optimizer/slab_seed.py",
+   "custom_components/heatpump_optimizer/slot_drivers.py",
+   "custom_components/heatpump_optimizer/snapshots.py",
+   "custom_components/heatpump_optimizer/solve_gate.py",
+   "custom_components/heatpump_optimizer/store.py",
+   "custom_components/heatpump_optimizer/supply_hold.py",
+   "custom_components/heatpump_optimizer/sysid.py",
+   "custom_components/heatpump_optimizer/tariff.py",
+   "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
+   "custom_components/heatpump_optimizer/wear.py",
+   "custom_components/heatpump_optimizer/whatif.py",
+   "custom_components/heatpump_optimizer/wood_fuel.py",
+   "tests/features_dhw.py",
+   "tests/harness.py",
+   "tests/hastub/homeassistant/__init__.py",
+   "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/mqtt.py",
+   "tests/hastub/homeassistant/components/recorder/__init__.py",
+   "tests/hastub/homeassistant/components/recorder/statistics.py",
+   "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/const.py",
+   "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
+   "tests/hastub/homeassistant/helpers/__init__.py",
+   "tests/hastub/homeassistant/helpers/aiohttp_client.py",
+   "tests/hastub/homeassistant/helpers/config_validation.py",
+   "tests/hastub/homeassistant/helpers/device_registry.py",
+   "tests/hastub/homeassistant/helpers/dispatcher.py",
+   "tests/hastub/homeassistant/helpers/entity.py",
+   "tests/hastub/homeassistant/helpers/entity_registry.py",
+   "tests/hastub/homeassistant/helpers/event.py",
+   "tests/hastub/homeassistant/helpers/issue_registry.py",
+   "tests/hastub/homeassistant/helpers/selector.py",
+   "tests/hastub/homeassistant/helpers/storage.py",
+   "tests/hastub/homeassistant/helpers/update_coordinator.py",
+   "tests/hastub/homeassistant/loader.py",
+   "tests/hastub/homeassistant/util/__init__.py",
+   "tests/hastub/homeassistant/util/dt.py"
+  ],
   "tests/features_inputs.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
@@ -8396,7 +8529,7 @@
   },
   "tests/backtest.py": {
    "rc": 0,
-   "seconds": 201.8
+   "seconds": 78.9
   },
   "tests/block_duty.py": {
    "rc": 0,
@@ -8416,7 +8549,7 @@
   },
   "tests/card_drift.mjs": {
    "rc": 0,
-   "seconds": 12.8
+   "seconds": 5.2
   },
   "tests/config_flow_steps.py": {
    "rc": 0,
@@ -8447,7 +8580,7 @@
    "seconds": 67.5
   },
   "tests/entities.py": {
-   "rc": 1,
+   "rc": 0,
    "seconds": 3936.8
   },
   "tests/env_drift.py": {
@@ -8460,19 +8593,23 @@
   },
   "tests/features_actuation.py": {
    "rc": 0,
-   "seconds": 27.0
+   "seconds": 5.1
   },
   "tests/features_cycle.py": {
    "rc": 0,
    "seconds": 1.0
   },
+  "tests/features_dhw.py": {
+   "rc": 0,
+   "seconds": 1.1
+  },
   "tests/features_inputs.py": {
    "rc": 0,
-   "seconds": 197.3
+   "seconds": 45.3
   },
   "tests/features_model.py": {
    "rc": 0,
-   "seconds": 99.7
+   "seconds": 22.5
   },
   "tests/features_plan.py": {
    "rc": 0,
@@ -8480,11 +8617,11 @@
   },
   "tests/features_surface.py": {
    "rc": 0,
-   "seconds": 112.6
+   "seconds": 46.8
   },
   "tests/finite_boundary.py": {
    "rc": 0,
-   "seconds": 322.3
+   "seconds": 142.9
   },
   "tests/frontend.py": {
    "rc": 0,
@@ -8496,7 +8633,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 109.0
+   "seconds": 21.4
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -8512,7 +8649,7 @@
   },
   "tests/manual_plan.py": {
    "rc": 0,
-   "seconds": 33.3
+   "seconds": 10.0
   },
   "tests/md_tables.mjs": {
    "rc": 0,
@@ -8528,7 +8665,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 3.4
+   "seconds": 1.2
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -8544,7 +8681,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 46.6
+   "seconds": 0.6
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/entities.py b/tests/entities.py
index a0fdfbd261..45ed50634c 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -47119,7 +47119,7 @@ _R10_LOG_ALLOWED_BY_REASON = {
         ("coordinator.py", "_detect_outage"): 1, ("coordinator.py", "_note_worker_fallback"): 1,
         ("tariff.py", "peak_tariff_months"): 1, ("tariff.py", "peak_tariff_hours"): 1,
         ("open_meteo.py", "async_refresh"): 1, ("legionella.py", "check_mode_block"): 1,
-        ("legionella.py", "async_track_cycle"): 5, ("pump_arbiter.py", "_not_held"): 1,
+        ("legionella.py", "async_track_cycle"): 6, ("disinfection.py", "observe"): 1, ("pump_arbiter.py", "_not_held"): 1,
         ("curve_learning.py", "record_miss"): 1,
     },
     "once per event by the function's own state (a refit, an issue raised, a "
diff --git a/tests/features.py b/tests/features.py
index a1bff4f592..acd149edde 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -63166,8 +63166,10 @@ def _g5_restart(old, **over):
     return coord
 
 
-def _g5_tick(coord, reason):
+def _g5_tick(coord, reason, credit=False):
     """One observation cycle through the coordinator's own update path."""
+    if credit:  # the observer credits the cycle first: the boost close is the credited one
+        coord._legionella.last_cycle = dt_util.now()
     coord._current_action = {"dhw_reason": reason}
     async def _cycle():
         await coord._update_current_state()
@@ -63220,7 +63222,7 @@ R.check(
     _g5_restart(_g5_c)._legionella.disinfect.owned == [_G5_SWITCH],
 )
 for _ in range(3):
-    _g5_tick(_g5_c, "idle")
+    _g5_tick(_g5_c, "idle", credit=True)
 R.check(
     "…and the boost close turns it OFF exactly once, and ownership ends when it reads off",
     _g5_writes(_g5_c) == [_ON, _OFF]
@@ -63252,9 +63254,7 @@ R.check(
     _g5_writes(_g5_c) == [_ON, _OFF] and _g5_c._legionella.boost_active is False,
     f"writes={_g5_writes(_g5_c)} active={_g5_c._legionella.boost_active}",
 )
-# The bound's close holds: the same stale command re-opens the boost window on
-# the next cycle, and the switch must stay off until the plan moves on. Once it
-# has, a new commanded boost turns the switch on again (the latch's null).
+# The bound's close holds: the stale command re-opens the window, the switch stays off until the plan moves on.
 _g5_tick(_g5_c, _LG_REASON)
 _g5_after_reopen = _g5_writes(_g5_c)
 _g5_tick(_g5_c, "idle")
@@ -63438,7 +63438,7 @@ R.check(
 _g5_c = _g5_control()
 _g5_tick(_g5_c, _LG_REASON)
 _g5_c.hass.services.async_register("homeassistant", "turn_off", _g5_refuse)
-_g5_tick(_g5_c, "idle")
+_g5_tick(_g5_c, "idle", credit=True)
 _g5_off_raised = _g5_issue(_g5_c)
 _g5_hardware(_g5_c.hass)
 for _ in range(3):
@@ -63465,7 +63465,7 @@ async def _g5_ignore(call):
 
 
 _g5_c.hass.services.async_register("homeassistant", "turn_off", _g5_ignore)
-_g5_tick(_g5_c, "idle")
+_g5_tick(_g5_c, "idle", credit=True)
 _g5_tick(_g5_c, "idle")
 _g5_dropped = _g5_writes(_g5_c)
 _g5_hardware(_g5_c.hass)
@@ -63483,7 +63483,7 @@ R.check(
 _g5_c = _g5_control()
 _g5_tick(_g5_c, _LG_REASON)
 _g5_c.hass.states.set(_G5_SWITCH, FakeState("unavailable"))
-_g5_tick(_g5_c, "idle")
+_g5_tick(_g5_c, "idle", credit=True)
 _g5_tick(_g5_c, "idle")
 _g5_unavail = (_g5_writes(_g5_c), list(_g5_c._legionella.disinfect.owned))
 _g5_c.hass.states.set(_G5_SWITCH, FakeState("on"))
@@ -63609,7 +63609,7 @@ _g5_r.hass.states._states.pop(_G5_SWITCH)
 _g5_r.hass.states.set(_G5_OTHER, FakeState("off"))
 _g5_tick(_g5_r, "idle")
 _g5_tick(_g5_r, _LG_REASON)
-_g5_tick(_g5_r, "idle")
+_g5_tick(_g5_r, "idle", credit=True)
 _g5_tick(_g5_r, "idle")
 R.check(
     "deleted switch, new one configured: a boost drives the new switch on and off "
@@ -63747,8 +63747,7 @@ R.check(
     f"disk={_g5_storage._DISK.get(_g5_c._legionella.store._key)}",
 )
 
-# The bound's latch survives a restart: the stale plan still commands the
-# cycle after it, and the switch stays off until the plan moves on.
+# The bound's latch survives a restart: the stale plan's command leaves the switch off until it moves on.
 _g5_c = _g5_control()
 _g5_tick(_g5_c, _LG_REASON)
 _g5_c._legionella.boost_started = dt_util.now() - timedelta(hours=_G5_MAX_H + 0.1)
@@ -63852,6 +63851,7 @@ R.check(
         "state": True,
         "turned_on_by_optimizer": False,
         "write_failed": False,
+        "reverted": False,
     },
     f"view={_g5_view!r}",
 )
diff --git a/tests/features_dhw.py b/tests/features_dhw.py
new file mode 100644
index 0000000000..0d16561a67
--- /dev/null
+++ b/tests/features_dhw.py
@@ -0,0 +1,454 @@
+"""Feature checks of the dhw seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).
+
+    PYTHONPATH=tests/hastub python tests/features_dhw.py
+
+This is the `dhw` seam's script. The frozen feature script takes no new span
+and no new line (dev/audit/harnesses/features_freeze.py); the legionella
+cycle's R11 checks run here instead, in their own process, over fixtures built
+below: a switch that reverts or refuses, a coordinator on a fake bus, and the
+planner's block of a cycle.
+"""
+from __future__ import annotations
+
+import asyncio as _asyncio
+import logging as _dh_logging
+import sys
+from datetime import timedelta
+from types import SimpleNamespace
+
+import numpy as np
+from homeassistant.util import dt as _dh_dt
+
+from harness import FakeEntry, FakeHass, FakeState, Results, UTC, with_config
+
+from heatpump_optimizer import disinfection as _dh_dis
+from heatpump_optimizer import legionella as _dh_leg_mod
+from heatpump_optimizer import pump_mode as _dh_pm
+from heatpump_optimizer.const import (
+    CONF_DHW_DISINFECTION_MODE as _DH_MODE,
+    CONF_DHW_DISINFECTION_SWITCH_ENTITY as _DH_ENTITY,
+    DHW_LEGIONELLA_BOOST_MAX_HOURS,
+)
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _DhCoord
+from heatpump_optimizer.freq_control import FREQ_MODE_CONTROL as _DH_CONTROL
+from heatpump_optimizer.optimizer import (
+    REASON_LEGIONELLA as _DH_LEG,
+    _legionella_block as _dh_block,
+    classify_dhw_steps as _dh_classify,
+)
+from heatpump_optimizer.pump_signals import PumpSignals
+
+R = Results("Feature modules: the dhw seam")
+
+_DH_SWITCH = "switch.pump_disinfection"
+_DH_CFG = {_DH_ENTITY: _DH_SWITCH, _DH_MODE: _DH_CONTROL}
+_DH_BASE = {
+    "tibber_token": "x",
+    "weather_entity": "weather.home",
+    "dhw_temp_entity": "sensor.tank",
+    "dhw_tank_volume": 300.0,
+    "dhw_setpoint": 52.0,
+    "dhw_legionella_temperature": 60.0,
+}
+_DH_ON = ("turn_on", _DH_SWITCH)
+_dh_ids = iter(range(1000))
+
+
+# The pump signals the gate checks read: owned Heating, owned Heating + DHW, an unobserved mode.
+_dh_heat = _dh_pm.ModeCapability(key="heating", label="Heating", space_heat=True, dhw=False)
+_dh_both = _dh_pm.ModeCapability(key="both", label="Heating + DHW", space_heat=True, dhw=True)
+_dh_a = PumpSignals(mode=_dh_heat, mode_observed=True, mode_owned=True)
+_dh_b = PumpSignals(mode=_dh_both, mode_observed=True, mode_owned=True)
+_dh_c = PumpSignals(mode=_dh_heat, mode_observed=False, mode_owned=False)
+
+
+class _DhService:
+    """A switch service shaped like ``hass.services.async_call``: a landed write
+    sets the state; ``revert`` turns it off again unless ``keep``; ``fail`` makes
+    every ON raise after it is recorded."""
+
+    def __init__(self, keep=False, fail=False):
+        self.calls = []
+        self.keep = keep
+        self.fail = fail
+        self.states = {_DH_SWITCH: "off"}
+
+    def read_state(self, entity_id):
+        return self.states.get(entity_id)
+
+    async def __call__(self, domain, service, data, blocking=False):
+        self.calls.append((domain, service, dict(data)))
+        if self.fail and service == "turn_on":
+            raise RuntimeError("device refuses")
+        self.states[data["entity_id"]] = "on" if service == "turn_on" else "off"
+
+    def revert(self):
+        if not self.keep:
+            self.states[_DH_SWITCH] = "off"
+
+    def on_calls(self):
+        return [c for c in self.calls if c[1] == "turn_on"]
+
+
+class _DhReader:
+    """The slice of the input reader ``observe`` uses, over the service's states."""
+
+    def __init__(self, service):
+        self.service = service
+
+    def read_bool(self, _key, max_age_minutes=None, entity_id=None):
+        return SimpleNamespace(flag=self.service.states.get(entity_id) == "on", ok=True, problem=None)
+
+
+def _dh_drive(service, cfg=_DH_CFG, cycles=10):
+    switch = _dh_dis.DisinfectionSwitch(dict(cfg), service, service.read_state)
+    for _ in range(cycles):
+        switch.observe(_DhReader(service))
+        _asyncio.run(switch.turn_on(dhw_blocked=False))
+        service.revert()
+    switch.observe(_DhReader(service))
+    return switch
+
+
+def _dh_coord(**over):
+    """A coordinator on a plain fake bus, its last cycle eight days old."""
+    coord = _DhCoord(FakeHass(), FakeEntry(data={**_DH_BASE, **over}))
+    coord._legionella.last_cycle = _dh_dt.now() - timedelta(days=8)
+    return coord
+
+
+def _dh_control():
+    """A control-mode coordinator whose bus has a working switch, off."""
+    coord = _dh_coord(**_DH_CFG)
+    hass = coord.hass
+    hass.states.set(_DH_SWITCH, FakeState("off"))
+
+    async def flip(call):
+        hass.states.set(call.data["entity_id"], FakeState("on" if call.service == "turn_on" else "off"))
+
+    for service in ("turn_on", "turn_off"):
+        hass.services.async_register("homeassistant", service, flip)
+    return coord
+
+
+def _dh_writes(coord):
+    return [(s, (d or {}).get("entity_id")) for dom, s, d in coord.hass.services.calls if dom == "homeassistant"]
+
+
+def _dh_without_probe(coord):
+    with_config(coord, {"dhw_temp_entity": None})
+    coord._legionella._config = coord._config
+
+
+R.section("R11-DHW-DISINFECTION-RETRY: a refused or reverted disinfection ON, the planned cycle block and the held boost")
+
+# R11: a refused or reverted ON is retried a bounded number of times per boost.
+_dh_rv = _DhService()
+_dh_rv_sw = _dh_drive(_dh_rv)
+R.check(
+    "R11: a switch the device reverts is written ON at most ON_ATTEMPTS_PER_BOOST times a boost",
+    len(_dh_rv.on_calls()) == _dh_dis.ON_ATTEMPTS_PER_BOOST == 2
+    and _dh_rv_sw.reverted
+    and _dh_rv_sw.unhonoured,
+    f"calls={len(_dh_rv.on_calls())} reverted={_dh_rv_sw.reverted} unhonoured={_dh_rv_sw.unhonoured}",
+)
+_dh_view = _dh_rv_sw.view()["dhw_disinfection_switch"]
+R.check(
+    "R11: the published view carries the reverted flag",
+    _dh_view["reverted"] is True,
+    f"{_dh_view}",
+)
+_dh_n = len(_dh_rv.on_calls())
+R.check(
+    "R11: past ON_ATTEMPTS_PER_BOOST turn_on reports False and writes nothing",
+    _asyncio.run(_dh_rv_sw.turn_on(dhw_blocked=False)) is False and len(_dh_rv.on_calls()) == _dh_n,
+    f"calls={len(_dh_rv.on_calls())}",
+)
+_dh_eb = _dh_dis.DisinfectionSwitch(dict(_DH_CFG), _DhService(), lambda _e: None)
+_dh_eb.memo, _dh_eb.on_attempts, _dh_eb.reverted = True, 2, True
+_dh_eb.end_boost()
+R.check(
+    "R11: end_boost clears the memo, the attempt count and the reverted flag",
+    _dh_eb.memo is None and _dh_eb.on_attempts == 0 and _dh_eb.reverted is False,
+    f"{_dh_eb.memo=} {_dh_eb.on_attempts=} {_dh_eb.reverted=}",
+)
+_dh_rv_sw.end_boost()
+_dh_rv_sw.observe(_DhReader(_dh_rv))
+_asyncio.run(_dh_rv_sw.turn_on(dhw_blocked=False))
+R.check(
+    "…and the next boost, after end_boost, may write again",
+    len(_dh_rv.on_calls()) == 3 and not _dh_rv_sw.reverted and _dh_rv_sw.on_attempts == 1,
+    f"calls={len(_dh_rv.on_calls())}",
+)
+class _DhCapture(_dh_logging.Handler):
+    def __init__(self):
+        super().__init__(_dh_logging.WARNING)
+        self.records = []
+
+    def emit(self, record):
+        self.records.append(record)
+
+
+_dh_cap = _DhCapture()
+_dh_dis._LOGGER.addHandler(_dh_cap)
+try:
+    _dh_drive(_DhService())
+finally:
+    _dh_dis._LOGGER.removeHandler(_dh_cap)
+R.check(
+    "R11: the revert warning is logged once over ten revert cycles",
+    len(_dh_cap.records) == 1,
+    f"warnings={len(_dh_cap.records)}",
+)
+_dh_ok = _DhService(keep=True)
+_dh_ok_sw = _dh_drive(_dh_ok)
+R.check(
+    "R11 null control: a device that keeps the switch on is written once and is not unhonoured",
+    len(_dh_ok.on_calls()) == 1 and not _dh_ok_sw.reverted and not _dh_ok_sw.unhonoured,
+    f"calls={len(_dh_ok.on_calls())}",
+)
+_dh_ob = _DhService()
+_dh_drive(_dh_ob, cfg={_DH_ENTITY: _DH_SWITCH})
+R.check(
+    "R11 null control: observe mode writes nothing",
+    _dh_ob.calls == [],
+)
+_dh_fl = _DhService(fail=True)
+_dh_fl_sw = _dh_drive(_dh_fl)
+R.check(
+    "R11: a device that raises on every ON is written ON_ATTEMPTS_PER_BOOST times, not every cycle",
+    len(_dh_fl.on_calls()) == 2 and _dh_fl_sw.unhonoured,
+    f"calls={len(_dh_fl.on_calls())}",
+)
+
+# R11: an owned "Heating" mode makes no hot water, whoever wrote it.
+R.check(
+    "R11: an owned Heating mode is not the planner's block but does make no hot water",
+    not _dh_a.dhw_blocked and _dh_a.makes_no_dhw,
+    f"{_dh_a.dhw_blocked=} {_dh_a.makes_no_dhw=}",
+)
+R.check(
+    "R11 null controls: an owned DHW-capable mode, and an unobserved mode, make no block",
+    not (_dh_b.dhw_blocked or _dh_b.makes_no_dhw or _dh_c.dhw_blocked or _dh_c.makes_no_dhw),
+)
+
+
+def _dh_gate_writes(signals):
+    coord = _dh_control()
+    coord._pump_signals = signals
+    coord._current_action = {"dhw_reason": _DH_LEG}
+    for _ in range(3):
+        _asyncio.run(coord._legionella.async_track_cycle(50.0))
+        _asyncio.run(coord._legionella.follower.async_follow())
+    return _dh_writes(coord)
+
+
+R.check(
+    "R11: through the coordinator, an owned Heating mode (makes no hot water) blocks the commanded boost's ON",
+    _dh_gate_writes(_dh_a) == [],
+    f"writes={_dh_gate_writes(_dh_a)}",
+)
+R.check(
+    "R11 null control: through the coordinator, an owned Heating + DHW mode lets the commanded boost turn ON",
+    _dh_gate_writes(_dh_b) == [_DH_ON],
+    f"writes={_dh_gate_writes(_dh_b)}",
+)
+
+# R11: the planned cycle is one contiguous block.
+R.check(
+    "R11: _legionella_block is the powered run holding the step; empty for an unpowered or absent step",
+    _dh_block([False, True, True, True, False, True], 2) == range(1, 4)
+    and len(_dh_block([False, True, True, True, False, True], 4)) == 0
+    and len(_dh_block([False, True, True, True, False, True], None)) == 0,
+)
+R.check(
+    "R11: _legionella_block of a run that starts at step 0 is exactly that run",
+    _dh_block([True, True, True], 0) == range(0, 3) and _dh_block([True, True, True], 1) == range(0, 3)
+    and _dh_block([True, False, True], 0) == range(0, 1),
+)
+_dh_thr = _dh_classify(
+    np.array([2.0, 1.0, 2.0, 2.0, 2.0, 2.0]), np.zeros(6, dtype=bool), np.zeros(6), 0, 6, threshold=1.0,
+)
+R.check(
+    "R11: a step drawing exactly the threshold (above the default channel floor) is not powered, so it ends the legionella run",
+    _dh_thr[0] == _DH_LEG and _dh_thr[2] != _DH_LEG,
+    f"{_dh_thr}",
+)
+_dh_why = _dh_classify(
+    np.array([0.0, 2.0, 2.0, 2.0, 0.0, 2.0]), np.zeros(6, dtype=bool), np.zeros(6), 2, 6,
+)
+R.check(
+    "R11: classify_dhw_steps labels the whole powered run, and only it, as the legionella cycle",
+    [r == _DH_LEG for r in _dh_why] == [False, True, True, True, False, False],
+    f"{_dh_why}",
+)
+
+
+# R11: the judge does not call a refused switch a hardware shortfall.
+def _dh_judge(unhonoured, held=False) -> tuple[_dh_leg_mod.LegionellaGuard, list]:
+    coord = _dh_coord(**(_DH_CFG if unhonoured else {}))
+    guard = coord._legionella
+    for temp in (50.0, 52.0, 54.0):
+        coord._current_action = {"dhw_reason": _DH_LEG}
+        _asyncio.run(guard.async_track_cycle(temp))
+        if unhonoured:
+            guard.disinfect.on_attempts = _dh_dis.ON_ATTEMPTS_PER_BOOST
+            guard.disinfect.reverted = True
+        if held:
+            guard.disinfect.memo = True
+    if held:
+        real_now = _dh_dt.now
+        t0 = real_now()
+        _dh_dt.now = lambda: t0 + timedelta(hours=DHW_LEGIONELLA_BOOST_MAX_HOURS + 0.1)
+    coord._current_action = {"dhw_reason": "idle"}
+    try:
+        _asyncio.run(guard.async_track_cycle(54.0))
+    finally:
+        if held:
+            _dh_dt.now = real_now
+    issues = [i[1] for i in getattr(coord.hass, "issues", [])]
+    return guard, issues
+
+
+_dh_g, _dh_iss = _dh_judge(True)
+R.check(
+    "R11: a refused switch raises the refusal notice and no 'cannot reach temperature' notice, "
+    "and the attempt is still recorded",
+    "dhw_legionella_unreachable" not in _dh_iss
+    and "dhw_disinfection_reverted" in _dh_iss
+    and _dh_g.attempt is not None
+    and _dh_g.attempt_peak == 54.0,
+    f"issues={_dh_iss}",
+)
+_dh_g, _dh_iss = _dh_judge(False)
+R.check(
+    "R11 null control: the same shortfall with the switch honoured still raises 'cannot reach temperature'",
+    "dhw_legionella_unreachable" in _dh_iss and "dhw_disinfection_reverted" not in _dh_iss,
+    f"issues={_dh_iss}",
+)
+_dh_g, _dh_iss = _dh_judge(True, held=True)
+R.check(
+    "R11 null control: a refusal that held the switch ON still raises 'cannot reach temperature', not the refusal notice",
+    "dhw_legionella_unreachable" in _dh_iss and "dhw_disinfection_reverted" not in _dh_iss,
+    f"issues={_dh_iss}",
+)
+
+
+# R11: a started boost is held open, with a probe, until the observer credits
+# it or the bound closes it, though the plan has stopped commanding it.
+def _dh_run(probe, steps, control=False, memo=True):
+    """steps: (hours from t0, plan reason or 'credit', tank temp)."""
+    coord = _dh_coord(**(_DH_CFG if control else {}))
+    if not probe:
+        _dh_without_probe(coord)
+    guard = coord._legionella
+    real_now = _dh_dt.now
+    t0 = real_now()
+    seen = []
+    try:
+        for hours, reason, temp in steps:
+            _dh_dt.now = lambda h=hours: t0 + timedelta(hours=h)
+            if reason == "credit":
+                _asyncio.run(guard.async_track(temp))
+                continue
+            coord._current_action = {"dhw_reason": reason}
+            _asyncio.run(guard.async_track_cycle(temp))
+            if control and memo:
+                guard.disinfect.memo = True
+            seen.append((guard.boost_active, guard.attempt, guard.boost_peak))
+    finally:
+        _dh_dt.now = real_now
+    issues = [i[1] for i in getattr(coord.hass, "issues", [])]
+    return guard, seen, issues
+
+
+_dh_first = [(0.0, _DH_LEG, 47.0)]
+_dh_moved = [(0.25 * (i + 1), "idle", 48.0 + i) for i in range(4)]
+_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + _dh_moved, control=True)
+R.check(
+    "R11: with a probe and a held switch, a started boost stays open while the plan has moved on, and tracks the peak",
+    _dh_g.boost_active and _dh_g.attempt is None and _dh_g.boost_peak == 51.0
+    and all(s[0] and s[1] is None for s in _dh_seen),
+    f"seen={_dh_seen}",
+)
+_dh_g, _dh_seen, _dh_iss = _dh_run(
+    True, _dh_first + _dh_moved + [(2.0, "credit", 65.0), (2.25, "idle", 55.0)],
+    control=True,
+)
+R.check(
+    "R11: the observer's credit closes the held boost with no attempt and no 'cannot reach temperature' notice",
+    not _dh_g.boost_active and _dh_g.attempt is None
+    and "dhw_legionella_unreachable" not in _dh_iss,
+    f"seen={_dh_seen[-1]} issues={_dh_iss}",
+)
+_dh_g, _dh_seen, _ = _dh_run(False, _dh_first + _dh_moved)
+R.check(
+    "R11 null control: with no probe the boost closes at the first follow the plan moved on, and records an attempt",
+    _dh_seen[1][0] is False and _dh_seen[1][1] is not None
+    and not _dh_g.boost_active and _dh_g.attempt is not None,
+    f"seen={_dh_seen}",
+)
+_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + [
+    (1.0, "idle", 50.0), (2.0, "idle", 53.0),
+    (DHW_LEGIONELLA_BOOST_MAX_HOURS + 0.1, "idle", 54.0),
+], control=True)
+R.check(
+    "R11: a held boost is closed by DHW_LEGIONELLA_BOOST_MAX_HOURS and records an attempt with the peak",
+    _dh_seen[2][0] is True and _dh_seen[2][1] is None
+    and not _dh_g.boost_active and _dh_g.attempt is not None and _dh_g.attempt_peak == 54.0,
+    f"seen={_dh_seen} peak={_dh_g.attempt_peak!r}",
+)
+_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + _dh_moved, control=True, memo=False)
+R.check(
+    "R11 null control: probe and control but the switch did not hold closes at the first idle follow, with an attempt",
+    _dh_seen[1][0] is False and _dh_seen[1][1] is not None
+    and not _dh_g.boost_active and _dh_g.attempt is not None,
+    f"seen={_dh_seen}",
+)
+_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + _dh_moved)
+R.check(
+    "R11 null control: probe in observe mode closes at the first idle follow, with an attempt",
+    _dh_seen[1][0] is False and _dh_seen[1][1] is not None
+    and not _dh_g.boost_active and _dh_g.attempt is not None,
+    f"seen={_dh_seen}",
+)
+
+
+# R11: the held switch is driven by the guard per boost; the refusal repair follows it.
+def _dh_boost_guard():
+    coord = _dh_control()
+    coord._current_action = {"dhw_reason": _DH_LEG}
+    return coord, coord._legionella
+
+
+_dh_co, _dh_gd = _dh_boost_guard()
+_dh_gd.disinfect.observe(_DhReader(SimpleNamespace(states={_DH_SWITCH: "off"})))
+_asyncio.run(_dh_gd._drive_switch(True))
+_asyncio.run(_dh_gd._drive_switch(False))
+_asyncio.run(_dh_gd._drive_switch(True))
+R.check(
+    "R11: a boost closed by the idle plan starts the next one clean, so its ON is written again",
+    _dh_writes(_dh_co).count(_DH_ON) == 2,
+    f"writes={_dh_writes(_dh_co)}",
+)
+_dh_co, _dh_gd = _dh_boost_guard()
+_dh_gd.disinfect.on_attempts = _dh_dis.ON_ATTEMPTS_PER_BOOST
+_dh_gd.disinfect.reverted = True
+_asyncio.run(_dh_gd._drive_switch(True))
+_dh_set = _dh_gd.reverted_notice
+_dh_gd.disinfect.memo = True
+_dh_gd.disinfect.reverted = False
+_asyncio.run(_dh_gd._drive_switch(True))
+R.check(
+    "R11: the refusal repair is recorded when raised and cleared once an ON holds",
+    _dh_set is True and _dh_gd.reverted_notice is False,
+    f"raised={_dh_set} after={_dh_gd.reverted_notice}",
+)
+_dh_t0 = _dh_dt.now()
+_dh_gd.last_cycle = _dh_t0
+R.check(
+    "R11: a credit at the boost-start instant counts; one before it does not",
+    _dh_gd._credited(_dh_t0) is True and _dh_gd._credited(_dh_t0 + timedelta(seconds=1)) is False,
+)
+
+sys.exit(R.close("FEATURE CHECKS (DHW SEAM)"))
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 0571f31360..f6794514f6 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -77,6 +77,8 @@ coord_grid_fee  # setup_topology.plant added
 coord_minimal  # setup_topology.plant added
 coord_pv_forecast_sensor  # setup_topology.plant added
 coord_two_zone  # setup_topology.plant added
+legionella_due  # R11 legionella block: dhw_reasons[0] dhw_preheat -> legionella, the cycle's run-up carries its reason
+legionella_due_low_setpoint  # R11 legionella block: dhw_reasons[0] dhw_preheat -> legionella, the cycle's run-up carries its reason
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
diff --git a/tests/manual_plan.py b/tests/manual_plan.py
index d1f89893f9..538c1ec330 100644
--- a/tests/manual_plan.py
+++ b/tests/manual_plan.py
@@ -582,6 +582,11 @@ def _legionella_steps(plan) -> list[int]:
     return [i for i, reason in enumerate(plan.dhw_reasons) if reason == REASON_LEGIONELLA]
 
 
+def _contiguous(steps: list[int]) -> bool:
+    """The labelled run is one unbroken block of steps."""
+    return bool(steps) and steps == list(range(steps[0], steps[-1] + 1))
+
+
 def test_legionella_outside_off_window(R: Results) -> None:
     """An Off window must not delete an anti-legionella cycle placed in it (#1910).
 
@@ -605,7 +610,8 @@ def test_legionella_outside_off_window(R: Results) -> None:
         params.dhw_legionella_temp == 60.0
         and params.dhw_legionella_interval_days == 7.0
         and winter[1].dhw_temperature == 50.0
-        and bare_steps == [1]
+        and _contiguous(bare_steps)
+        and bare_steps[-1] == 1
         and bare_max == 60.0,
         f"steps {bare_steps} max {bare_max} "
         f"target {params.dhw_legionella_temp} interval {params.dhw_legionella_interval_days}",
@@ -619,7 +625,7 @@ def test_legionella_outside_off_window(R: Results) -> None:
     covered_in = float(np.max(np.asarray(covered.dhw_power_schedule)[cover]))
     R.check(
         "an Off window covering the placed step plans the cycle outside it",
-        bool(covered_steps)
+        _contiguous(covered_steps)
         and all(not cover[i] for i in covered_steps)
         and covered_in == 0.0
         and covered_max == params.dhw_legionella_temp,
@@ -634,7 +640,9 @@ def test_legionella_outside_off_window(R: Results) -> None:
     left_in = float(np.max(np.asarray(left.dhw_power_schedule)[elsewhere]))
     R.check(
         "an Off window elsewhere leaves the cycle at step 1 and buys no hot water inside it",
-        left_steps == [1] and left_max == 60.0 and left_in == 0.0,
+        _contiguous(left_steps)
+        and left_steps[-1] == 1
+        and left_max == 60.0 and left_in == 0.0,
         f"steps {left_steps} in-window DHW {left_in} max {left_max}",
     )
 
@@ -661,8 +669,12 @@ def test_legionella_outside_off_window(R: Results) -> None:
         moved_in = float(np.max(np.asarray(moved.dhw_power_schedule)[mask]))
         R.check(
             name,
-            bare_at == [index]
-            and moved_at == [1]
+            _contiguous(bare_at)
+            and _contiguous(moved_at)
+            and bare_at[-1] == index
+            and moved_at[-1] == 1
+            and moved_at != bare_at
+            and not mask[moved_at].any()
             and moved_in == 0.0
             and float(np.max(moved.dhw_temp_trajectory)) == 60.0,
             f"bare {bare_at} moved {moved_at} in-window DHW {moved_in} "
diff --git a/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.RETURN_DEL.7d8da489~3.json b/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.RETURN_DEL.7d8da489~3.json
deleted file mode 100644
index 77bb9a0b00..0000000000
--- a/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.RETURN_DEL.7d8da489~3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/disinfection.py:DisinfectionSwitch.turn_on RETURN_DEL 7d8da489#3",
-  "killed_by": "tests/features.py",
-  "old": "            return False",
-  "reason": "Recorded by `mutation_table.py --drain` against e8c67e1d3df151a8f273443a5ac5f736fb543782: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.dc140971.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.dc140971.json
deleted file mode 100644
index 55322fd5f9..0000000000
--- a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.dc140971.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track_cycle CMP_BOUND dc140971",
-  "killed_by": "tests/guard_pins.py",
-  "old": "            and utc_elapsed_seconds(self.last_cycle, started) >= 0",
-  "reason": "Pinned by R11-MUTPIN-legionella (mutant_run.py --spec, NULL surviving): CMP_BOUND (`and utc_elapsed_seconds(self.last_cycle, started) > 0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1, failing only `R11-MUTPIN-legionella dc140971 a credit at the boost's start instant is success`."
-}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.4a1f7bac.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.4a1f7bac.json
deleted file mode 100644
index c0e5d561b0..0000000000
--- a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.4a1f7bac.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track_cycle GUARD_OFF 4a1f7bac",
-  "killed_by": "tests/features.py",
-  "old": "        if credited:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.7bdea1c6.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.7bdea1c6.json
deleted file mode 100644
index b398781971..0000000000
--- a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.7bdea1c6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track_cycle GUARD_OFF 7bdea1c6",
-  "killed_by": "tests/features.py",
-  "old": "        if commanded:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=46."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.BOOLOP.1ad39ff0.json b/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.BOOLOP.1ad39ff0.json
deleted file mode 100644
index efb4a2d201..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.BOOLOP.1ad39ff0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:classify_dhw_steps BOOLOP 1ad39ff0",
-  "killed_by": "tests/manual_plan.py",
-  "old": "        if legionella_step is not None and i == legionella_step:",
-  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if legionella_step is not None or i == legionella_step:`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.GUARD_OFF.1ad39ff0.json b/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.GUARD_OFF.1ad39ff0.json
deleted file mode 100644
index 22bc15c1b6..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.GUARD_OFF.1ad39ff0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:classify_dhw_steps GUARD_OFF 1ad39ff0",
-  "killed_by": "tests/manual_plan.py",
-  "old": "        if legionella_step is not None and i == legionella_step:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_legionella_block.CMP_BOUND.f0f20376.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_legionella_block.CMP_BOUND.f0f20376.json
new file mode 100644
index 0000000000..a2e39a0d68
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_legionella_block.CMP_BOUND.f0f20376.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_legionella_block CMP_BOUND f0f20376",
+  "old": "    return range(int(off[off < step].max(initial=-1)) + 1, int(off[off > step].min(initial=len(powered))))",
+  "reason": "`off < step` -> `off <= step` cannot change the result: the guard above returns early unless `powered[step]` is True, so `step` is never an index of `~powered` (`off`), and `off <= step` selects the same elements as `off < step`.",
+  "verdict": "equivalent"
+}
diff --git a/tests/run.sh b/tests/run.sh
index ce6606d269..f21be8e6fa 100755
--- a/tests/run.sh
+++ b/tests/run.sh
@@ -618,6 +618,10 @@ lane_units() {
   # dev/audit/harnesses/features_freeze.py names for a span naming no
   # production module but const, coordinator and the package.
   run "$PYTHON" tests/features_cycle.py
+  # The dhw seam script (R11-OWNER-FEATURES-SPLIT), the seam
+  # dev/audit/harnesses/features_freeze.py names for a span over the
+  # legionella cycle, the disinfection switch and the planner's block.
+  run "$PYTHON" tests/features_dhw.py
   run "$PYTHON" tests/entities.py
   # The block-switch mutants, without features.py's solves (R9-SW-5). A
   # selectable script left out of every lane fails the gate twice: unwired
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 9a429c28f0..5d7e8a5f88 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16547,
+ "class_excess_loc": 16546,
  "const_modules_over_50": 4,
  "coordinator_attrs": 132,
  "coordinator_multiassigned_attrs": 99,
@@ -14,11 +14,11 @@
  "max_cc": 44,
  "max_class_loc": 7468,
  "max_method_loc": 361,
- "methods_over_150": 14,
+ "methods_over_150": 13,
  "methods_over_200": 6,
- "module_excess_loc": 21600,
+ "module_excess_loc": 21598,
  "name_kept_members": 37,
- "recorded_at": "2d8a4d093dd1c80de57d256f61254b739e57fd56",
+ "recorded_at": "99d5cea938fce3eb7836ee9f6c272274def7d642",
  "seam_cut_total": 416,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
