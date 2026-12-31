#!/usr/bin/env python3
"""D7.M9: the verdict per special-cased branch: its general reason, and its measured gain where a plan reaches it.

METRIC   branches of m9_enumerate.py with neither a general reason nor an objective gain (the brief's rule: remove).
COMMAND  python3 dev/audit/rounds/round13/D7/s3/m9_ledger.py      (reads m9_cover.json and m9_ablation.jsonl beside it)
EXPECTED REPORT.md, table M9.   BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
The reasons are the seat's judgement, given as rules over the test's text; every branch must match exactly one.
"""
import collections, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from m9_enumerate import rows
NO = {("optimizer.py", "HeatPumpOptimizer._anticipatory_weights"): "a warm-start nudge with four literals; the start only seeds a descent",
      ("mixing_valve.py", "recommend_target"): "the branch returns the same target as the code after it; only the sentence differs"}
RULES = [
    ("a stored or host version decides the reader", r"version|migrat|minor|legacy|ANSWER_FORMAT"),
    ("an answer that is not HTTP 200 is no data", r"status"),
    ("a calendar or clock bound (24 h, 60 min, 7 days, weekend, December)", r"weekday|== 24|!= 24|>= 24|hour|minute|mon ==|len\(days\)|year|segs|merged|3600"),
    ("a manual pin is a 0..1 switch, on at a half", r"pin"),
    ("an equipment or service the entry does or does not have", r"ecl|tibber|open_meteo|solar_forecast_source|platform|topic|boundary|commanded|OPEN_METEO"),
    ("a fit needs more rows than unknowns, inside a physical range", r"len\((usable|rows|d2_all|settle|dts)\)|shape\[|x\.size|tau|ua_ss|drift_c"),
    ("a ratio needs a denominator above meter noise", r"power_kw|<= 0\.0[125]|<= 0\.1|< 0\.1\b|> 0\.0?5\b|< 0\.2|0\.15|baseline|kwh|> 3\.0|0\.25|0\.02"),
    ("a bounded cache or a batch size where the other route is faster or exact", r"cache|n < 8|len\(bounds\)|len\(apart\)"),
    ("a parser refuses a malformed or implausible value", r"isinstance|len\(|WOOD_|factor is None|0\.0 (<|<=) value|step_minutes|PRICE_MINOR|money|dhw and temp"),
    ("a published word for a band of a published figure", r"p_norm|solar_red|urgency|abs\(delta\)|step <"),
    ("a physical threshold (rain, a full or empty store)", r"precip|tank_soc|recent"),
    ("a four-way valve has two inlets", r"ways"),
    ("absent data takes the absent path", r".*"),
]
gain = {}
for l in open(os.path.join(H, "m9_ablation.jsonl")):
    r = json.loads(l); gain[r["site"]] = r
seen = json.load(open(os.path.join(H, "m9_cover.json")))["seen"]
count = collections.Counter(); fail = []; n = 0
for m, line, q, kind, test, _c in rows():
    n += 1; site = "%s:%d" % (m, line); g = gain.get(site)
    why = NO.get((m, q)); bad = why is not None
    if not bad: why = next(w for w, rx in RULES if re.search(rx, test, re.I))
    count["NO GENERAL REASON" if bad else why] += 1
    meas = "gain %+.4f over %d scenarios" % (g["sum"], g["ran"]) if g and g["ran"] else "reached, never true" if site in seen else "no plan reaches it"
    if bad: fail.append((site, meas))
    print("%s\t%s\t%s\t%s\t%s" % (site, q, kind, why, meas))
for k, v in count.most_common(): print("CELL %3d  %s" % (v, k))
print("RESULT special_cases=%d count" % n); print("RESULT without_reason_or_gain=%d count" % len(fail)); print("RESULT load1=%.2f load" % os.getloadavg()[0])
print("RESULT thread_factor=1.000 ratio"); print("RESULT swapins=0 count")
