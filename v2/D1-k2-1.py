"""V2 (lens 2) for D1-k2-1. Drives the real admission + consumers with the
coordinator's own admit lambdas (coordinator.py:8110/8121), not a full setup.
Metric A: of the single-key deletions/retypes of one healthy tile day row and one
receipt line, how many are ADMITTED by the loader and then RAISE in the consumer
(price_tiles.published / ledger.stored_reports->billed_total).
Metric B: of 5 repeated published() calls (one per refresh), how many raise."""
import copy, sys
from datetime import date, timedelta
sys.path.insert(0, "custom_components")
from heatpump_optimizer import price_tiles
from heatpump_optimizer.ledger import stored_reports, BILLED_LINES
from heatpump_optimizer.store import admitted

today = date(2026, 1, 15)
name = sorted(price_tiles.TILE_NAMES)[0]
def tile():
    return {"overrides": {}, "computed_at": "2026-01-15T10:00:00+01:00", "min_room_temperature": 20.5,
            "days": [{"day": (today - timedelta(days=k)).isoformat(), "sum": 10.0 + k, "count": 2} for k in range(3)]}
adm_t = lambda n, part: admitted("ledger", {"price_tiles": {n: part}})
# healthy control
book = {}; price_tiles.restore(book, {name: tile()}, adm_t)
ctl = price_tiles.published(book, today); print("control tile published:", name in ctl, "days kept", len(book[name]["days"]))
admitted_raise = 0; admitted_dropped = 0; cases = 0; raisers = []
for key in ("day", "sum", "count"):
    for mut in ("del", "list"):
        t = tile(); row = t["days"][1]
        if mut == "del": del row[key]
        else: row[key] = [1]
        cases += 1
        book = {}; price_tiles.restore(book, {name: t}, adm_t)
        kept = name in book and len(book[name]["days"]) == 3
        try:
            fails = 0
            for _ in range(5):
                try: price_tiles.published(book, today)
                except Exception as e: fails += 1; err = type(e).__name__
            if kept and fails: admitted_raise += 1; raisers.append((key, mut, fails, err))
            elif not kept: admitted_dropped += 1
        except Exception as e: print("restore raised", e)
print("tile cases", cases, "admitted_then_raise", admitted_raise, "dropped", admitted_dropped, raisers)
# receipts
lines = {l: {"sek": 12.5, "kwh": 3.0} for l in BILLED_LINES}
def report():
    return {"month": "2025-12", "lines": copy.deepcopy(lines), "reasons": {}, "total_kwh": 9.0, "reasons_reconcile": True}
adm_r = lambda key, part: admitted("ledger", {"month_reports": {key: part}})
print("control receipts:", list(stored_reports({"2025-12": report()}, adm_r)))
rc = 0; rr = []
line0 = BILLED_LINES[0]
for mut in ("del_sek", "line_list", "lines_list"):
    r = report()
    if mut == "del_sek": del r["lines"][line0]["sek"]
    elif mut == "line_list": r["lines"][line0] = []
    else: r["lines"] = []
    a = adm_r("2025-12", {k: r[k] for k in ("month", "lines", "reasons", "total_kwh", "reasons_reconcile")})
    try: out = stored_reports({"2025-12": r}, adm_r); res = "ok kept=%s" % bool(out)
    except Exception as e: res = "RAISE %s" % type(e).__name__; rc += a
    rr.append((mut, "admitted=%s" % a, res))
print("receipt cases", rr)
print(f"RESULT v2_tile_admitted_then_raise={admitted_raise} of {cases}")
print(f"RESULT v2_receipt_admitted_then_raise={rc} of 3")
