#!/usr/bin/env python3
"""V2 D1-k3-4: thresholds at which hostile JSON escapes the assistant/debugger parsers.

Metric (V2): instead of fixed hostile payloads, bisect the smallest hostile size that makes
the real parser RAISE rather than return its refusal value:
  depth_setup  = min nesting depth d of '['*d+']'*d at which assistant.parse_setup_answer raises
  depth_debug  = same for debugger._parsed
  digits_setup = min digit count n of an integer value in a well-formed hpo-suggest/1 number item
                 at which parse_setup_answer raises
plus structured_typeerror = answer_from_structured({format, items:[{key, value: datetime}]}) raises (0/1).
Null: depth 50, a 300-digit integer, a str value -> must return, not raise.
"""
import os, sys, logging, datetime
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
logging.disable(logging.CRITICAL)
from heatpump_optimizer import assistant as a, debugger as d

def raises(fn):
    try: fn(); return None
    except Exception as e: return type(e).__name__

num_key = next(k for k, v in a._SETUP_CATALOG.items() if v.kind == "number")
def item(v): return '{"format":"%s","items":[{"key":"%s","value":%s,"reason":"r"}]}' % (a.ANSWER_FORMAT_VERSION, num_key, v)
def nest(n): return "[" * n + "]" * n

def bisect(pred, lo, hi):
    if not pred(hi): return None
    while lo + 1 < hi:
        m = (lo + hi) // 2
        lo, hi = (lo, m) if pred(m) else (m, hi)
    return hi
errs = {}
def p_setup_depth(n):
    e = raises(lambda: a.parse_setup_answer(nest(n))); errs["setup_depth"] = e or errs.get("setup_depth"); return e is not None
def p_debug_depth(n):
    e = raises(lambda: d._parsed(nest(n))); errs["debug_depth"] = e or errs.get("debug_depth"); return e is not None
def p_digits(n):
    e = raises(lambda: a.parse_setup_answer(item("1" + "0" * (n - 1)))); errs["digits"] = e or errs.get("digits"); return e is not None
ds = bisect(p_setup_depth, 1, 400000); dd = bisect(p_debug_depth, 1, 400000); nd = bisect(p_digits, 1, 4000)
st = raises(lambda: a.parse_setup_answer(a.answer_from_structured({"format": a.ANSWER_FORMAT_VERSION, "items": [{"key": num_key, "value": datetime.date(2026, 1, 1), "reason": "r"}]})))
print(f"RESULT v2_depth_setup_min={ds} ({errs.get('setup_depth')})")
print(f"RESULT v2_depth_debug_min={dd} ({errs.get('debug_depth')})")
print(f"RESULT v2_digits_setup_min={nd} ({errs.get('digits')})")
print(f"RESULT v2_structured_typeerror={1 if st else 0} ({st})")
nulls = [raises(lambda: a.parse_setup_answer(nest(50))), raises(lambda: d._parsed(nest(50))),
         raises(lambda: a.parse_setup_answer(item("1" + "0" * 299))),
         raises(lambda: a.parse_setup_answer(a.answer_from_structured({"format": a.ANSWER_FORMAT_VERSION, "items": [{"key": num_key, "value": "x", "reason": "r"}]})))]
print(f"RESULT v2_null_raises={sum(x is not None for x in nulls)} of 4 {nulls}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
