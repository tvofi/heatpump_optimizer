"""The 20 cells of D5-s4 in round 12's scope, and the ledger module that enumerates their units."""
import sys
sys.path[:0] = [p for p in ("tools/audit",) if p not in sys.path]
import text_ledger as TL
_P = "custom_components/heatpump_optimizer/"
FILES = [_P + n + ".py" for n in ("log_latch mixing_valve narrative off_restore optimizer payload process_plant pump_signals "
         "quiet_windows room_history room_record scenario_offer services setup_slots store sysid thermal_model topology "
         "valve_store").split()] + [_P + "www/heatpump-optimizer-card.js"]

def items(step):
    """M1 and M2: the outline rows of the cells; M3: the D6 units of the cells that are documents; M4: every comment unit."""
    if step == "M4":
        return [f"{u}\t{l}\t{k}" for u, l, k, _ in TL.enumerate_units(".", FILES, "D5")]
    rows = [(f, *r) for f in FILES for r in TL.outline(f, open(f, encoding="utf-8").read())]
    if step == "M1":
        return ["\t".join(map(str, r)) for r in rows if "document" in r]
    if step == "M2":
        return ["\t".join(map(str, r)) for r in rows if "heading" in r or "link" in r]
    docs = sorted({r[0] for r in rows})
    return [f"{u}\t{l}\t{k}" for u, l, k, _ in TL.enumerate_units(".", docs, "D6")] if docs else []

if __name__ == "__main__":      # python3 cells.py M1|M2|M3|M4: the step's universe, one item per line
    print("\n".join(items(sys.argv[1])) + ("\n" if items(sys.argv[1]) else ""), end="")
