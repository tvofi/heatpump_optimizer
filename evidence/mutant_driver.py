import sys, subprocess, shutil, os, pathlib
from concurrent.futures import ThreadPoolExecutor
src = pathlib.Path(sys.argv[1]); tag = sys.argv[2]; base_tests = sys.argv[3] if len(sys.argv) > 3 else None
F = "custom_components/heatpump_optimizer/comfort_band.py"
M = [  # (name, line, old, new)
 ("NULL", 72, None, None),
 ("139_CMP", 139, "pair_night > pair_day", "pair_night >= pair_day"),
 ("148_CMP", 148, "pair_start >= pair_end", "pair_start > pair_end"),
 ("157_CMP_lo", 157, "pair_day < minimum", "pair_day <= minimum"),
 ("157_CMP_hi", 157, "pair_day > maximum", "pair_day >= maximum"),
 ("167_CMP_lo", 167, "pair_night < minimum", "pair_night <= minimum"),
 ("167_CMP_top", 167, "minimum <= COMFORT", "minimum < COMFORT"),
 ("169_CMP", 169, "pair_night > maximum", "pair_night >= maximum"),
 ("169_GUARD", 169, "if pair_night_low or pair_night > maximum:", "if False:"),
 ("215_GUARD", 215, "if night > day:", "if False:"),
 ("246_CMP_lo", 246, "day < minimum", "day <= minimum"),
 ("246_CMP_hi", 246, "day > maximum", "day >= maximum"),
 ("255_CMP_lo", 255, "night < minimum", "night <= minimum"),
 ("255_CMP_top", 255, "minimum <= COMFORT", "minimum < COMFORT"),
 ("X256_CMP", 256, "night > maximum", "night >= maximum"),
 ("X226_CMP", 226, "start >= end", "start > end"),
 ("X215_CMP", 215, "night > day", "night >= day"),
]
def one(m):
    name, ln, old, new = m
    d = pathlib.Path(f"/root/mut/{tag}_{name}")
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(src, d, ignore=shutil.ignore_patterns(".git", "dev", "docs"))
    if base_tests: shutil.copy(base_tests, d / "tests/config_flow_steps.py")
    p = d / F; lines = p.read_text().split("\n")
    if old is None:
        lines[ln-1] = lines[ln-1] + "  # null"
    else:
        assert old in lines[ln-1], (name, lines[ln-1]); lines[ln-1] = lines[ln-1].replace(old, new, 1)
    p.write_text("\n".join(lines))
    env = dict(os.environ, PYTHONPATH="tests/hastub")
    r = subprocess.run([sys.executable, "tests/config_flow_steps.py"], cwd=d, env=env, capture_output=True, text=True)
    fails = [l for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l][:4]
    shutil.rmtree(d)
    return f"{tag} {name}: {'KILLED' if r.returncode else 'SURVIVED'} rc={r.returncode} {fails}"
with ThreadPoolExecutor(6) as ex:
    for line in ex.map(one, M): print(line, flush=True)
