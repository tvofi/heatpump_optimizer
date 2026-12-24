VERDICT: INCOMPLETE
head=12d93629de2db8c5a1e348295ec056c450e83476
target=12d93629de2db8c5a1e348295ec056c450e83476
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=b11f5a43887a1931bea88a8c8328d60681baa3d3

## Steps that ended, with their rc
mutation_table rc=1
stress rc=0
derive_closures rc=1
run.sh rc=0
structure rc=0
class_ratchet rc=0
features rc=0
features_actuation rc=0
features_cycle rc=0
features_dhw rc=0
features_inputs rc=0
features_model rc=0

## Stopped on the batch lead's STOP before the remaining named steps ended
The run was stopped by the orchestrator's STOP command. Steps not listed above had not ended.

## Failing steps: FAIL lines with 3 after, and log tail
### mutation_table rc=1
--- log tail
    ADDED UNPINNED custom_components/heatpump_optimizer/store.py:1222 BOOLOP: while self._reads.latest is not None and not self._reads.latest.done():
    ADDED UNPINNED custom_components/heatpump_optimizer/store.py:1294 GUARD_OFF: if asyncio.current_task() not in self._reads.tasks:
    ADDED UNPINNED custom_components/heatpump_optimizer/store.py:1297 GUARD_OFF: if self._store_key in _UNREAD:  # said already after a failed read; firs
    ADDED UNPINNED custom_components/heatpump_optimizer/store.py:1348 GUARD_OFF: if self._reads.latest is not None:
MUTATION TABLE REFUSED -- 557 unpinned site(s) against 539 at the ratchet base 29be5a78490e575a46c17cc2798f3d868a6f12c8, 18 of them added by this diff. A new guard, clamp, removable return, doubled constant or comparison bound left the tree without a recorded disposition; record it under killed_by or survivor_triage and the count falls back. `python3 tests/mutation_table.py --pin-killed --base main` records every one a driver kills.
    custom_components/heatpump_optimizer/__init__.py:155 GUARD_OFF: if payload is None or stamped_at is None:
    custom_components/heatpump_optimizer/__init__.py:164 CMP_BOUND: if age_min > interval_minutes:
    custom_components/heatpump_optimizer/accuracy.py:124 GUARD_OFF: if not raw:
    custom_components/heatpump_optimizer/accuracy.py:161 CONST: LEAD_SIGMA_ALPHA = 0.05
    custom_components/heatpump_optimizer/accuracy.py:253 GUARD_OFF: if not np.isfinite(predicted_temp):
    custom_components/heatpump_optimizer/accuracy.py:276 GUARD_OFF: if not np.isfinite(actual_temp):
    custom_components/heatpump_optimizer/accuracy.py:284 GUARD_OFF: if not np.isfinite(predicted):
    custom_components/heatpump_optimizer/accuracy.py:290 CMP_BOUND: if age_h <= window:
    custom_components/heatpump_optimizer/accuracy.py:344 CMP_BOUND: or distance < best[0] - 1e-12
    custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    custom_components/heatpump_optimizer/accuracy.py:386 CMP_BOUND: usable = pred > 0.05
    custom_components/heatpump_optimizer/accuracy.py:394 GUARD_OFF: if pred.size == 0:
    custom_components/heatpump_optimizer/accuracy.py:398 CMP_BOUND: if abs(total_act) < 1e-6:
    custom_components/heatpump_optimizer/accuracy.py:439 CMP_BOUND: if self.lead_counts.get(lead, 0) > 0
    custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    custom_components/heatpump_optimizer/away.py:40 GUARD_OFF: if TYPE_CHECKING:
    custom_components/heatpump_optimizer/away.py:61 CONST: RECOVERY_MARGIN_HOURS = 1.0
    custom_components/heatpump_optimizer/away.py:64 CONST: MAX_RECOVERY_HOURS = 24.0

### derive_closures rc=1
--- log tail
  [10:25:03] record tests/typing_ruler.py 
  [10:25:38] done   tests/typing_ruler.py (exit 0)
  [10:26:44] done   tests/entities.py (exit 0)
  [10:26:44] record tests/harness_headers.py 
  [10:30:38] done   tests/harness_headers.py (exit 0)
  [10:30:38] record tests/features_model.py 
  [10:32:37] done   tests/features_model.py (exit 0)
  [10:32:37] record tests/config_flow_steps.py 
  [10:33:20] done   tests/config_flow_steps.py (exit 0)
  [10:33:20] record tests/features_inputs.py 
  [10:34:24] done   tests/features_inputs.py (exit 0)
  [10:34:24] record tests/layout.py 
  [10:34:47] done   tests/layout.py (exit 0)
  [10:34:47] record tests/solar_alignment.py 
  [10:34:49] done   tests/solar_alignment.py (exit 0)
  [10:34:49] record tests/open_meteo.py 
  [10:34:50] done   tests/open_meteo.py (exit 0)

closure: these scripts failed while being recorded, so their
closure is only what they reached before stopping:
  tests/features.py (exit 1) -- see the run output
Fix them, or record and merge in two steps if you have checked
that the run still exercised every import and every file read:
  ./tests/derive_closures.sh --record-only --out-dir D
  python3 tests/closure.py merge --in-dir D --partial --allow-failures

