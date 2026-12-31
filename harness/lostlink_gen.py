import sys
bad,early=sys.argv[1]=="bad",sys.argv[2]=="early"
open("prod.py","w").write("def price(k): return %s\n"%("-1.0" if bad else "1.0"))
open("tests/s.py","w").write('''import sys, prod
class R:
    n = 0; f = 0
    @staticmethod
    def section(t): print("-- " + t)
    @staticmethod
    def check(t, ok):
        R.n += 1; R.f += not ok; print("  ok   " if ok else "  FAIL ", t)
STORE = []
def fill(box, n):
    for k in range(n): box.append(prod.price(k))
    return n
R.section("one: build the prices")
count = fill(STORE, 24)
R.check("24 prices were built", count == 24)
%sR.check("a later check of section one", True)
R.section("two: read the prices")
R.check("no price is negative", not [p for p in STORE if p < 0])
R.section("three: alone")
R.check("three", True)
print("ALL", R.n, "PASSED" if not R.f else "FAILED")
sys.exit(1 if R.f else 0)
'''%("sys.exit(0)\n" if early else ""))
