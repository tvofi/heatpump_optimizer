#!/usr/bin/env python3
"""D5 C1 harness (A09, tests/features.py lines 52604-80391): comments whose stated facts the code they sit on contradicts.

Run from the repo root:  PYTHONPATH=tests/hastub python3 <this> --root .
Count key: for each pinned comment, the fact is re-derived by EXECUTING the code
(evaluating the fixture expression / importing the production constant / walking the
production function's AST) and compared with the value the comment text states, which
is parsed from the comment itself at the line found by its anchor text. A comment
whose text or whose code changes so that the two agree stops counting.
Prints RESULT false_units=<n> plus one RESULT line per pinned comment (1 = contradicted).
"""
import argparse, ast, os, re, sys

ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root)
sys.path[:0] = [os.path.join(root, "tests", "hastub"), os.path.join(root, "custom_components")]
os.environ.setdefault("OMP_NUM_THREADS", "1")
src = open(os.path.join(root, "tests/features.py")).read().split("\n")

def comment_at(anchor):
    for i, s in enumerate(src):
        if anchor in s and s.lstrip().startswith("#"):
            j = i
            while j + 1 < len(src) and src[j + 1].lstrip().startswith("#"):
                j += 1
            return i + 1, " ".join(x.strip().lstrip("#").strip() for x in src[i:j + 1]), j + 1
    return None, "", None

res = {}
# 1. _T2_PEAKY: "a 3x peak N times a day" and "a flat one at the same mean"
ln, txt, end = comment_at("A price curve with real structure")
if ln:
    code = {}
    for s in src[end:end + 3]:
        if s.startswith(("_T2_PEAKY", "_T2_FLAT")):
            exec(s, code)
    peaky, flat = code["_T2_PEAKY"], code["_T2_FLAT"]
    words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "twelve": 12}
    m = re.search(r"(\d+)x peak (\w+) times a day", txt)
    ratio, times = float(m.group(1)), words.get(m.group(2), -1)
    peaks = sum(1 for p in peaky if p == max(peaky))
    bad_count = int(peaks != times or abs(max(peaky) / min(peaky) - ratio) > 1e-9)
    bad_mean = int("same mean" in txt and abs(sum(peaky) / 24 - sum(flat) / 24) > 1e-9)
    res[f"peaky_L{ln}"] = int(bad_count or bad_mean)
    print(f"# L{ln}: comment says {m.group(1)}x peak {m.group(2)} times/day; code: {peaks} peaks, ratio {max(peaky)/min(peaky)}; means {sum(peaky)/24:.4f} vs {sum(flat)/24:.4f}")
# 2. FREQ_MAX_KW_PER_HZ stated value
ln, txt, _ = comment_at("a ratio above FREQ_MAX_KW_PER_HZ")
if ln:
    from heatpump_optimizer import freq_control
    m = re.search(r"FREQ_MAX_KW_PER_HZ \(([\d.]+)\s*kW/Hz", txt)
    stated = float(m.group(1))
    res[f"freqmax_L{ln}"] = int(abs(stated - freq_control.FREQ_MAX_KW_PER_HZ) > 1e-12)
    print(f"# L{ln}: comment states FREQ_MAX_KW_PER_HZ = {stated}; production = {freq_control.FREQ_MAX_KW_PER_HZ}")
# 3/4. guards the comments describe as present in a named production function
def fn_src(path, name):
    tree = ast.parse(open(os.path.join(root, path)).read())
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            return n
fbc = fn_src("custom_components/heatpump_optimizer/fabric_learning.py", "fold_buffer_cooling")
ln, txt, _ = comment_at("SUBSUMED, like the warming guard")
if ln:
    has = any(isinstance(c, ast.Compare) and isinstance(c.left, ast.Name) and c.left.id == "start_delta"
              for c in ast.walk(fbc))
    res[f"startguard_L{ln}"] = int(not has)
    print(f"# L{ln}: comment describes a `start_delta < 4` guard; fold_buffer_cooling compares start_delta: {has}")
lps = fn_src("custom_components/heatpump_optimizer/coordinator.py", "_async_learn_price_shape")
ln, txt, _ = comment_at("`except ValueError: continue` arms around `datetime.fromisoformat`")
if ln:
    arms = sum(1 for h in ast.walk(lps) if isinstance(h, ast.ExceptHandler)
               and getattr(h.type, "id", "") == "ValueError")
    res[f"isoarms_L{ln}"] = int(arms != 2)
    print(f"# L{ln}: comment names two except-ValueError arms in _async_learn_price_shape; found {arms}")
for k, v in res.items():
    print(f"RESULT {k}={v}")
print(f"RESULT false_units={sum(res.values())}")
# null control: the alpha-asymmetry comment (same tranche) states 0.02 and 0.25, which production holds
ln, txt, _ = comment_at("so it is absorbed at 0.02; a tighter-looking one")
if ln:
    from heatpump_optimizer import fabric_learning as fl
    ok = "0.02" in txt and "0.25" in txt and fl.BUFFER_COOLING_ALPHA_UP == 0.02 and fl.BUFFER_COOLING_ALPHA_DOWN == 0.25
    print(f"RESULT null_alpha_L{ln}_contradicted={int(not ok)}")
