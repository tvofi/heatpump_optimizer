"""gen.py: small scripts in the shape of tests/*.py. Each case: header, section one (writer), section two (reader), section three (unrelated, long).
A 'bad' production value makes the whole run red. A lane plan that loses the link prints ok. Cases B* are edits of a recorded script."""
import os, pathlib
H = '''import os, sys
from time import sleep
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prod, reg
from res import R
%s
'''
S3 = '''
R.section("three")
sleep(0.1)
R.check("three", True)
R.section("four")
sleep(0.1)
R.check("four", True)
if R.failures: sys.exit(1)
sys.exit(0)
'''
one = lambda b: 'R.section("one")\n' + b + '\nsleep(0.1)\nR.check("one ran", True)\n'
two = lambda e: 'R.section("two")\nsleep(0.1)\nR.check("two: no value is negative", %s)\n' % e
def w(name, head, a, b, edited=None):
    d = pathlib.Path(name); d.mkdir(exist_ok=True)
    (d/"res.py").write_text('class Res:\n    failures = 0; checks = 0\n    def section(s, t): print(f"== {t} ==")\n    def check(s, n, c):\n        s.checks += 1\n        s.failures += not c\n        print(f"  {\'ok  \' if c else \'FAIL\'} {n}")\nR = Res()\n')
    (d/"prod.py").write_text('import os\nVALUE = int(os.environ.get("BAD", "0")) and -1 or 1\ndef limit(): return 1\ndef patched(): return VALUE\nclass Opt:\n    limit = 1\nOPT = Opt()\nTABLE = {"k": 1}\n')
    (d/"reg.py").write_text('REG = {}\ndef register(k, v): REG[k] = v\n')
    (d/"plug.py").write_text('import prod, reg\nreg.register("x", prod.VALUE)\n')
    (d/"t.py").write_text(H % head + one(a) + two(b) + S3)
    if edited is not None: (d/"t_edited.py").write_text(H % edited[0] + one(edited[1]) + two(edited[2]) + S3)
# 1: three ways to lose a link in a recorded script (several forms each)
w("a1-alias-closure", 'def reader(v):\n    return lambda: list(v)\nvals = []\nread = reader(vals)', 'vals.append(prod.VALUE)', 'all(x >= 0 for x in read())')
w("a2-alias-slots", 'class S:\n    __slots__ = ("v",)\ngrab = []\ns = S()\ns.v = grab', 'grab.append(prod.VALUE)', 'all(x >= 0 for x in s.v)')
w("a3-registry-import", '', 'import plug', 'all(v >= 0 for v in reg.REG.values())')
w("a4-registry-call", '', 'reg.register("y", prod.VALUE)', 'all(v >= 0 for v in reg.REG.values())')
w("a5-patched-attr", '', 'prod.limit = prod.patched', 'prod.limit() >= 0')
w("a6-patched-instance", '', 'prod.OPT.limit = prod.VALUE', 'prod.OPT.limit >= 0')
w("a7-patched-table", '', 'prod.TABLE["k"] = prod.VALUE', 'all(v >= 0 for v in prod.TABLE.values())')
w("a8-patched-stdlib", 'import math', 'math.floor = lambda x: prod.VALUE', 'math.floor(1.5) >= 0')
w("a9-control-list", 'vals = []', 'vals.append(prod.VALUE)', 'all(x >= 0 for x in vals)')
# 2: five edits (and a control) that change what a later, unedited block needs
w("b1-edit-adds-table-write", '', 'pass', 'all(v >= 0 for v in prod.TABLE.values())', ('', 'prod.TABLE["k"] = prod.VALUE', 'all(v >= 0 for v in prod.TABLE.values())'))
w("b2-edit-drops-restore", '', 'keep = prod.limit\nprod.limit = prod.patched\nprod.limit = keep', 'prod.limit() >= 0', ('', 'keep = prod.limit\nprod.limit = prod.patched', 'prod.limit() >= 0'))
w("b3-edit-sets-env", '', 'pass', 'int(os.environ.get("HPO_X", "1")) >= 0', ('', 'os.environ["HPO_X"] = str(prod.VALUE)', 'int(os.environ.get("HPO_X", "1")) >= 0'))
w("b4-edit-adds-register", '', 'pass', 'all(v >= 0 for v in reg.REG.values())', ('', 'reg.register("z", prod.VALUE)', 'all(v >= 0 for v in reg.REG.values())'))
w("b5-edit-fills-alias", 'def reader(v):\n    return lambda: list(v)\nvals = []\nread = reader(vals)', 'pass', 'all(x >= 0 for x in read())', ('def reader(v):\n    return lambda: list(v)\nvals = []\nread = reader(vals)', 'vals.append(prod.VALUE)', 'all(x >= 0 for x in read())'))
w("b6-control-edit-list", 'vals = []', 'pass', 'all(x >= 0 for x in vals)', ('vals = []', 'vals.append(prod.VALUE)', 'all(x >= 0 for x in vals)'))
