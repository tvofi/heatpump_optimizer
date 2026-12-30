"""Patch A's test side, run once in its tree: the new check for one eased end, and the two certificate claims of 8d240c4ff5c."""
import subprocess

p = "tests/features_plan.py"
s = open(p).read()
a = s.index('R.check("a multi-start eases its lowest start before')
b = s.index("_nz_lit3 = {zone: _nz_warmed(")
s = s[:a] + '''R.check("a multi-start eases its lowest end alone, once every start has descended, and a better valley found from there ships; "
        "null: a mover that adds nothing costs no descent and ships that end",
        [(len(ends), ran) for ends, ran in _nz_handed] == [(1, 3)] and np.allclose(_nz_handed[0][0][0], 1.0, atol=1e-2)
        and len(_nz_ran) == 4 and np.allclose(_nz_best.x, 3.0, atol=1e-2) and len(_nz_ran_plain) == 3
        and np.allclose(_nz_plain.x, 1.0, atol=1e-2), repr((_nz_handed, _nz_ran, _nz_best.x, _nz_plain.x)))
''' + s[b:]
open(p, "w").write(s)

old = subprocess.run(["git", "show", "8d240c4ff5c:tests/optimality.py"], capture_output=True, text=True, check=True).stdout
p = "tests/optimality.py"
s = open(p).read()
for key, after in (('    "dhw|two|winter_extreme|winter_cold":\n', '    "one|shoulder|winter_cold":\n'), ('    "dhw|two|winter_moderate|winter_cold":\n', "}\n")):
    i = old.index(key)
    j = s.index(after, s.index("_CERT_CLAIMS = {"))
    s = s[:j] + old[i:old.index(after, i)] + s[j:]
open(p, "w").write(s)
