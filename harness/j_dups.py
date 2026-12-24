#!/usr/bin/env python3
"""Judge's duplicate check for the text findings: is the finder's harness keyed on the very sentence an earlier record holds?

Metric: keyed = 1 when the harness prints GONE for the finding once THAT sentence is changed, 0 otherwise.
Method: in memory only; the reader the harness uses for its files returns the text with the one sentence altered.
RUN (export root, finder's catchup-m2/ laid over it):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/judge-catchup-m2/j_dups.py
Null: the same reader with no sentence altered leaves every finding live (gone_null=0). Baseline d8af6f33."""
import sys, contextlib, io, pathlib, re
from unittest.mock import patch
sys.path[:0] = ["dev/audit/rounds/round12/D6/catchup-m2"]
import findings as f1
first = dict(f1.FINDINGS)
import findings2 as f2
allf = {**first, **f1.FINDINGS}
CASES = {  # finding: (record that holds the sentence, words of that sentence)
    "currency_label": ("D6-s11-14, D6-s6-13", "The money fields in the options dialog are labelled"),
    "lower_floor_page_missing": ("D6-s11-14", None), "factory_reset_survivors": ("D6-s10-01", None),
    "supply_on_without_plan": ("D6-s4-01", None), "dhw_setpoint_covers": ("D6-s4-01", "Cheapest setpoint that still covers"),
    "comfort_band_never": ("D6-s6-13, D6-s9-01", "permanent slight violation"), "feedback_off_lift": ("D6-s10-01, D6-s11-14", "Off writes the inlet plus the lift"),
    "dhw_gate_low": ("D6-s8-01, D6-s9-01", "the hot water one to 30"), "wood_price_currency": ("#4531, D6-s10-01", "What-if firewood price in SEK"),
    "grade_without_heat_reading": ("#4527, D6-s4-01", "metered heat reading there is no grade"), "card_partload_note": ("#4527, D6-s4-01", None),
    "off_mode_displace": ("#4522", "off your minimum"), "finish_menu_answers": ("#4367", "three answers"),
}
def run(n):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return "live %s" % allf[n][1]()[0]()
    except f1.Gone:
        return "GONE"


read = pathlib.Path.read_text
real = f1.say
for n, (rec, _) in CASES.items():
    first_quote = []

    def spy(file, *quotes):
        first_quote.append((file, quotes[0]))
        return real(file, *quotes)
    for m in (f1, f2):
        m.say = spy
    null = run(n)
    for m in (f1, f2):
        m.say = real
    file, quote = first_quote[0]
    words = quote.split()
    pat = re.compile(r"\s+".join(re.escape(w) for w in words))

    def altered(self, *a, **k):
        t = read(self, *a, **k)
        return pat.sub("ALTERED", t) if str(self).endswith(file) else t
    with patch.object(pathlib.Path, "read_text", altered):
        got = run(n)
    print(f"RESULT keyed_{n}={int(got == 'GONE' and null != 'GONE')} (unaltered: {null}) record {rec}; {file}: {quote[:100]!r}")
