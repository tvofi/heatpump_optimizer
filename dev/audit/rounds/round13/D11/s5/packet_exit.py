#!/usr/bin/env python3
"""D11-s5 M4: a head the review packet refuses, read by bus.sh's own dispatch branch, with the exit status neutered.

Metric: heads (of 2: packet written, packet not written) that bus.sh's branch after the render lets through to a dispatch
        although review_packet.main printed a REFUSE line for them, when main's last line returns 0.
Hooks: tools/audit/seat/review_packet.py:main (gather and build planted) and bus.sh's own text from
       `if [ "$prc" = 0 ] && ! python3` to the `fi` before `local mint_ev`.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/packet_exit.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected 2, tolerance 0.
Null control: the unedited main -> 0 of 2 let through. Perturbation: pins.py packet, the missing assertion, kills the edit.
"""
import contextlib, io, os, subprocess, sys, tempfile
from pathlib import Path
S = "tools/audit/seat/"; sys.path.insert(0, S); T = Path(tempfile.mkdtemp()); H = "a" * 40
bus = Path(S + "bus.sh").read_text(); a = bus.index('  if [ "$prc" = 0 ] && ! python3 -I "$ROOT/tools/audit/seat/review_packet.py" check')
branch = bus[a:bus.index("  local mint_ev=MINTED", a)]
src = Path(S + "review_packet.py").read_text(); OLD = "    return 1 if refusals else 0\n\n\nif __name__"; assert src.count(OLD) == 1
def let_through(text, keep):
    ns = {"__name__": "packet", "__file__": str(Path(S + "review_packet.py").resolve())}
    exec(compile(text, "review_packet.py", "exec"), ns)
    ns["gather"] = lambda a: {}; ns["build"] = lambda f: (["gate-red: planted"], [], f"review packet for {H}\n"); ns["writes_packet"] = lambda r: keep
    pk, err = T / f"{keep}.md", io.StringIO(); pk.unlink(missing_ok=True)
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        rc = ns["main"](["render", "--pr", "1", "--head", H, "--out", str(pk)])
    sh = 'die() { echo "DIE $*"; exit 9; }; home_rel() { echo "$1"; }; f() {\n' + branch + '\n echo "GOES-ON $pkline"; }; f'
    p = subprocess.run(["bash", "-c", sh], capture_output=True, text=True, env={**os.environ, "prc": str(rc), "pmsg": err.getvalue().strip(),
                       "ROOT": os.getcwd(), "pk": str(pk), "h": H, "pr": "1", "S": str(T)})
    return rc, "GOES-ON" in p.stdout, (p.stdout.strip().splitlines() or [p.stderr.strip()[-90:]])[-1][:130]
for name, text in (("unedited", src), ("neutered", src.replace(OLD, OLD.replace("1 if refusals else 0", "0")))):
    r = [let_through(text, k) for k in (True, False)]
    for k, x in zip(("written", "not_written"), r): print(f"RESULT packet_{k}_{name}_rc={x[0]} exit  # {x[2]}")
    print(f"RESULT refused_heads_dispatched_{name}={sum(x[1] for x in r)} of 2")
print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT thread_factor=1.0"); print("RESULT swapins=0")
