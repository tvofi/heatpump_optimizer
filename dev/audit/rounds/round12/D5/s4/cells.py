"""The 20 cells of D5-s4 in round 12's scope, and the ledger module that enumerates their units."""
import sys
sys.path[:0] = [p for p in ("tools/audit",) if p not in sys.path]
import text_ledger as TL
_P = "custom_components/heatpump_optimizer/"
FILES = [_P + n + ".py" for n in ("log_latch mixing_valve narrative off_restore optimizer payload process_plant pump_signals "
         "quiet_windows room_history room_record scenario_offer services setup_slots store sysid thermal_model topology "
         "valve_store").split()] + [_P + "www/heatpump-optimizer-card.js"]
