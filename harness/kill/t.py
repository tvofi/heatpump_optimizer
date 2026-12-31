import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prod
class Res:
    def __init__(s): s.failures = 0; s.checks = 0
    def section(s, t): print(f"== {t} ==")
    def check(s, n, c, d=""):
        s.checks += 1; s.failures += not c
        print(f"  {'ok  ' if c else 'FAIL'} {n}" + (f"  [{d}]" if d and not c else ""))
R = Res()
R.section("one")
P = Res()                                        # a planted control: its FAIL line is wanted
P.check(f"a load over the cap of {prod.LIMIT * 100} W is refused", False, "planted")
R.check("the planted fault is seen", P.failures == 1)
R.section("two")
R.check("cap is applied", prod.cap(2) == 2)
P2 = Res(); P2.check("cap holds", False, "planted")
R.section("three")
R.check("cap holds", prod.cap(-1) <= 0, "real")
print(f"\n{R.failures} of {R.checks} CHECKS FAILED" if R.failures else f"\nALL {R.checks} CHECKS PASSED")
sys.exit(1 if R.failures else 2 if prod.NOTE == 99 else 0)  # like structure.py: a refusal is no failing check
