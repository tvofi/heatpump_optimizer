"""The universes of D7.M2, D7.M3 and D7.M4 for seat D7-s2, one item per line.

COMMAND (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/enumerate_s2.py M2|M3|M4
M2: every building preset derive() can answer (structure x era x foundation x emitters x zoning).
M3: every learner group that folds a clean cycle x freeze signal x timing, and every freeze-ask site x freeze fact.
M4: every golden solve x second-call/reorder arm, and every coordinator scenario x runtime parameter key.
"""
import subprocess, sys, os
H = os.path.dirname(os.path.abspath(__file__))
for cmd in {"M2": (("m2_sysid_presets.py", "list"),), "M3": (("m3_learner_freeze.py", "list"), ("m3_ask_sites.py", "list")),
            "M4": (("m4_second_call.py", "list"), ("m4_context_holders.py", "list"))}[sys.argv[1]]:
    out = subprocess.run([sys.executable, os.path.join(H, cmd[0]), *cmd[1:]], check=True, capture_output=True, text=True).stdout
    sys.stdout.write("".join(l + "\n" for l in out.splitlines() if l and not l.startswith("RESULT")))
