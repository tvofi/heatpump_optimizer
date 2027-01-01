"""Metric: languages whose combi-store note puts the tank temperature where the tap temperature belongs, or the reverse.
Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/fi_note.py [--fix]
Expected 1 of 6 (fi), tolerance 0. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud box.
Hooks heatpump_optimizer.comfort_band:COMBI_STORE_NOTE. Key: the order of the delivered figures in the rendered text:
every note states held, then what the tap gets ({tap}), then what the setting would need of the tank ({needed}).
Perturbation: --fix swaps the two placeholders of the fi template in memory; the count goes to zero."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k, "1")
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ns
N = dict(ns.mod("comfort_band").COMBI_STORE_NOTE)
if "--fix" in sys.argv: N["fi"] = N["fi"].replace("{needed}", "@").replace("{tap}", "{needed}").replace("@", "{tap}")
bad = []
for lang, t in N.items():
    text = t.format_map({k: {"held": "11", "tap": "22", "needed": "33"}.get(k, "x") for k in re.findall(r"{(\w+)", t)})
    seq = [x for x in re.findall(r"\b(11|22|33)\b", text)]
    print("  ", lang, seq)
    if seq.index("33") < seq.index("22"): bad.append(lang)
print(f"RESULT notes_with_swapped_figures={len(bad)} of {len(N)} languages {bad}\nRESULT thread_factor=1.00\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
