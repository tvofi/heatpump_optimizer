"""Round 2 mutants. argv: <tree> <out dir>. Writes <tree>/tests/rev_fork.py: features_model.py itself up to the first emitter check, then one forked child per
mutant, which replaces the function in the loaded modules and runs the emitter checks to their end. The unmutated child is the control. Run it with PYTHONPATH=tests/hastub."""
import ast, sys
tree, out = sys.argv[1:3]
src = open(tree + "/tests/features_model.py").read(); L = src.splitlines(keepends=True)
oy = [n for n in ast.parse(src).body if "_oy_" in "".join(L[n.lineno - 1:n.end_lineno]) and n.lineno > 12650]
lo, hi = oy[0].lineno - 1, oy[-1].end_lineno
K = "        kept = (max(count, 1) - 1 + first) / max(count, 1)"
LAWL = "    return np.array([steepening(excess_k, LAWS[s.first_values[0][0]].bend) for s in specs], dtype=float)"
M = [("control", "", "", ""),
 ("law never applied", "_old_law", LAWL, "    return np.ones(len(specs))"),
 ("law at twice the excess", "_old_law", "steepening(excess_k,", "steepening(2.0 * excess_k,"),
 ("law at 0.8 of the excess", "_old_law", "steepening(excess_k,", "steepening(0.8 * excess_k,"),
 ("the radiators' bend for a slab too", "_old_law", "LAWS[s.first_values[0][0]].bend", "0.3"),
 ("law for houses without groups too", "_old_law", "if not groups or excess_k <= 0.0:", "if excess_k <= 0.0:"),
 ("no guard for a record without an excess", "_old_law", "if not groups or excess_k <= 0.0:", "if not groups:"),
 ("matrix by the law once, not twice", "_moved_start", "/ np.outer(law, law)", "/ np.sqrt(np.outer(law, law))"),
 ("matrix not converted", "_moved_start", "/ np.outer(law, law)", "/ 1.0"),
 ("vector not converted", "_moved_start", "PRIOR_REL_SD ** 2) / law", "PRIOR_REL_SD ** 2) / 1.0"),
 ("vector the wrong way", "_moved_start", "PRIOR_REL_SD ** 2) / law", "PRIOR_REL_SD ** 2) * law"),
 ("the mean excess upside down", "_load_learner", "esum / ewt if ewt > 0.0 else 0.0", "ewt / esum if esum > 0.0 else 0.0"),
 ("no mean excess", "_load_learner", "esum / ewt if ewt > 0.0 else 0.0", "0.0"),
 ("N3: every sample weighed as the first", "_moved_start", K, "        kept = first"),
 ("N3: first sample whole", "_moved_start", K, "        kept = 1.0"),
 ("N3: groups' nameplate in equal shares", "nzone_nameplate_uas", "(group.emitter_share / total)", "(1.0 / len(p.zone_groups))"),
 ("N3: groups' nameplate by the loss share", "nzone_nameplate_uas", "group.emitter_share / total", "group.ua_share / total"),
]
fork = f'''
import os as _rv_os, sys as _rv_sys, inspect as _rv_in
from heatpump_optimizer import emitter_learning as _rv_el, emitters as _rv_em
_rv_sys.stdout.flush(); _rv_live = {{}}; _rv_me = None
def _rv_reap():
    _rv_os.waitpid(next(iter(_rv_live)), 0); _rv_live.pop(next(iter(_rv_live)))
for _rv_i, (_rv_w, _rv_f, _rv_a, _rv_b) in enumerate({M!r}):
    if len(_rv_live) >= 2: _rv_reap()
    _rv_p = _rv_os.fork()
    if _rv_p == 0: _rv_me = (_rv_i, _rv_w, _rv_f, _rv_a, _rv_b); break
    _rv_live[_rv_p] = 1
if _rv_me is None:
    while _rv_live: _rv_reap()
    _rv_os._exit(0)
_rv_fd = _rv_os.open({out!r} + "/m%02d.txt" % _rv_me[0], _rv_os.O_WRONLY | _rv_os.O_CREAT | _rv_os.O_TRUNC); _rv_os.dup2(_rv_fd, 1); _rv_os.dup2(_rv_fd, 2)
print("MUTANT", _rv_me[1], flush=True)
if _rv_me[2]:
    _rv_m = _rv_em if _rv_me[2] == "nzone_nameplate_uas" else _rv_el
    _rv_s = _rv_in.getsource(getattr(_rv_m, _rv_me[2])); assert _rv_s.count(_rv_me[3]) == 1, "ANCHOR x%d" % _rv_s.count(_rv_me[3])
    exec("from __future__ import annotations\\n" + _rv_s.replace(_rv_me[3], _rv_me[4]), _rv_m.__dict__)
    if _rv_m is _rv_em: _rv_el.nzone_nameplate_uas = _rv_em.nzone_nameplate_uas
'''
open(tree + "/tests/rev_fork.py", "w").write("".join(L[:lo]) + fork + "".join(L[lo:hi]) + '\nprint("SLICE-END", flush=True)\n_rv_os._exit(0)\n')
