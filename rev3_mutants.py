"""Round 3 mutants. argv: <tree> <out dir>. Writes <tree>/tests/rev_fork.py: features_model.py itself up to the first emitter check, then one forked child per
mutant, which replaces the function in the loaded modules and runs the emitter checks to their end. The unmutated child is the control. Run it with PYTHONPATH=tests/hastub."""
import ast, sys
tree, out = sys.argv[1:3]
src = open(tree + "/tests/features_model.py").read(); L = src.splitlines(keepends=True)
oy = [n for n in ast.parse(src).body if "_oy_" in "".join(L[n.lineno - 1:n.end_lineno]) and n.lineno > 12650]
lo, hi = oy[0].lineno - 1, oy[-1].end_lineno
K = "        kept = (max(count, 1) - 1 + first) / max(count, 1)"
LAWL = "    return np.array([steepening(excess_k, LAWS[s.first_values[0][0]].bend) for s in specs], dtype=float)"
O, N, T = "_old_law", "excess_k or NOMINAL_EXCESS_K", "_trusted_record"
M = [("control", "", "", ""),
 ("no excess, no law (as round 2's head)", O, "if not groups:", "if not groups or excess_k <= 0.0:"),
 ("nominal 30 K", O, N, "excess_k or 30.0"),
 ("nominal 20 K", O, N, "excess_k or 20.0"),
 ("nominal 5 K", O, N, "excess_k or 5.0"),
 ("nominal 7 K", O, N, "excess_k or 7.0"),
 ("nominal always", O, N, "NOMINAL_EXCESS_K"),
 ("nominal as a floor", O, N, "max(excess_k, NOMINAL_EXCESS_K)"),
 ("law for houses without groups too", O, "if not groups:", "if False:"),
 ("slab by the radiators' bend", O, "LAWS[s.first_values[0][0]].bend", "0.3"),
 ("a seed forgotten at the load", "_load_learner", "prior if seed_flag else None", "None"),
 ("a seed halved at the load", "_load_learner", "prior if seed_flag else None", "0.5 * prior if seed_flag else None"),
 ("duty nobody named trusted", T, 'and ("seed_position" in raw or not duty_unseen)', ""),
 ("duty: the other way", T, "or not duty_unseen", "or duty_unseen"),
 ("day counts left out of the count", "_load_learner", " + max(z_counts)", ""),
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
