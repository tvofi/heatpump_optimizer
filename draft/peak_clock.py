"""The month's billed peak through wrong clocks, restarts and every order of the calls. Runs unchanged on the base and the prototype.

Run: PYTHONPATH=tests/hastub python3 peak_clock.py
"""
import sys, itertools
sys.path[:0] = ["custom_components", "tests/hastub"]
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from heatpump_optimizer import ledger as L
from heatpump_optimizer.tariff import CapacityTariff, PeakTracker
Z = ZoneInfo("Europe/Stockholm")


def t(y, m, d, h=10, mi=0):
    return datetime(y, m, d, h, mi, tzinfo=Z)


def december(tar):
    pt = PeakTracker()
    for m, kws in ((11, (5., 5.5, 6.)), (12, (8., 7., 6.))):
        for d, kw in zip((13, 14, 15), kws):
            pt.observe(t(2026, m, d), kw, tar); pt.observe(t(2026, m, d, 11), 0., tar)
    return pt


def book(led, pt, tar, when):
    if hasattr(pt, "close_ended"):
        pt.close_ended(tar, when)
    for month, kw in pt.billing_statements(tar):
        led.book_capacity(month, kw, 1.0)


def clock(name, wrong, restart=False):
    tar = CapacityTariff(enabled=True, price_per_kw=1.0); pt, led = december(tar), L.MonthlyLedger()
    book(led, pt, tar, t(2026, 12, 15, 12)); nov, dec = led.line("2026-11", "capacity")["sek"], led.line("2026-12", "capacity")["sek"]
    for w in wrong:
        book(led, pt, tar, w); pt.observe(w, 2., tar)
        if restart:
            pt = PeakTracker.from_dict(pt.as_dict())
    for h in (10, 11, 12):
        w = t(2026, 12, 16, h); book(led, pt, tar, w); pt.observe(w, 1., tar)
    for h in (0, 1):
        w = t(2027, 1, 1, h); book(led, pt, tar, w); pt.observe(w, 1., tar)
    book(led, pt, tar, t(2027, 1, 1, 2))
    print(f"{name:34s} November {nov:.2f} -> {led.line('2026-11', 'capacity')['sek']:.2f}   December {dec:.2f} -> {led.line('2026-12', 'capacity')['sek']:.2f}")


def orders(window):
    """One month end: settle S, cycle sample C, live meter M, in every order; the receipt is what December holds at the freeze."""
    got = {}
    for order in itertools.permutations("SCM"):
        tar = CapacityTariff(enabled=True, price_per_kw=1.0, peaks_averaged=1, window_minutes=window); pt, led = PeakTracker(), L.MonthlyLedger()
        pt.observe(t(2026, 12, 31, 20), 2., tar); book(led, pt, tar, t(2026, 12, 31, 22))
        for mi in (46, 50, 55):
            pt.observe(t(2026, 12, 31, 23, mi), 10., tar)
        for act in order:
            if act == "S":
                book(led, pt, tar, t(2027, 1, 1)); got["".join(order)] = led.line("2026-12", "capacity")["sek"]
            else:
                pt.observe(t(2027, 1, 1, 0, 15), 1., tar)
    print(f"month end, {window:3d} min window: receipt by call order {got}")


NOV = t(2026, 11, 30, 23, 55)
clock("null: right clock", [])
clock("one cycle in November", [NOV])
clock("twenty cycles in November", [NOV + timedelta(minutes=0 * i) for i in range(20)])
clock("three days in November", [t(2026, 11, d, h) for d in (20, 21, 22) for h in range(0, 24)])
clock("November, restart each cycle", [NOV, NOV], True)
clock("October (two months back)", [t(2026, 10, 30), t(2026, 10, 30, 11)])
clock("1970", [t(1970, 1, 1), t(1970, 1, 1, 1)])
clock("400 days ahead", [t(2028, 1, 20), t(2028, 1, 20, 1)])
clock("six hours back, same month", [t(2026, 12, 15, 6)])
for w in (15, 60, 120):
    orders(w)
tar = CapacityTariff(enabled=True, price_per_kw=1.0, peaks_averaged=1)
pt = PeakTracker(); a = t(2026, 10, 25, 2, 40); b = a.replace(fold=1)
pt.observe(a, 8., tar); book(L.MonthlyLedger(), pt, tar, b); pt.observe(b, 1., tar); book(L.MonthlyLedger(), pt, tar, t(2026, 10, 25, 3))
print("the repeated hour in October: two windows", sorted(pt.peaks), "billed", pt.billed_peak_kw(tar))
pt = PeakTracker(); pt.observe(a, 8., tar); book(L.MonthlyLedger(), pt, tar, a + timedelta(minutes=5)); print("null: an open window stays open", pt.peaks)
