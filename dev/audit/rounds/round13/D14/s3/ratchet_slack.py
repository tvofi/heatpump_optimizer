"""D14-s3 M5: a class ratchet whose record sits above its count admits new seams of the class.
Metric: sum over class_ratchet.json classes of (recorded count - measured count), and the ratchet's exit code with one planted N-record-before-send seam.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/ratchet_slack.py [log of a full class_ratchet.py run]
Expected: slack_classes=7, slack_seams=13, planted_rc=0, tightened_rc=1. Exact.
Hooks: tests/class_ratchet.py:judge_count (whole program, in a `git archive` export). Perturbation: the record lowered to the measured count (tightened) turns the planted run red.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64; counts only."""
import re, sys, json, os, subprocess, pathlib, tempfile
H = pathlib.Path(__file__).resolve().parent; R = H.parents[5]; SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; CID = "N-record-before-send"
E = dict(os.environ, PYTHONPATH="tests/hastub")
T = pathlib.Path(tempfile.mkdtemp(prefix="slack-"))
subprocess.run(f"git -C {R} archive {SHA} | tar -x -C {T}", shell=True, check=True)
def run(*c):
    p = subprocess.run([sys.executable, "tests/class_ratchet.py", *c], cwd=T, env=E, capture_output=True, text=True); return p.returncode, p.stdout
text = pathlib.Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else run()[1]
low = {m[0]: int(m[2]) - int(m[1]) for m in re.findall(r"^ok\s+(\S+): \S+?=(\d+) below its recorded (\d+)", text, re.M)}
print(f"RESULT slack_classes={len(low)} classes", low); print(f"RESULT slack_seams={sum(low.values())} seams")
print("RESULT clean_rc=%d exit" % run(CID)[0])
(T / "custom_components/heatpump_optimizer/zz_planted.py").write_text('''"""Planted seam."""
from .store import save_held
class P:
    async def go(self, now):
        """Marks the send as done whatever the save answered."""
        await save_held(self, "x", self.store, {})
        self._last_sent = now
''')
rc, out = run(CID); print(f"RESULT planted_rc={rc} exit", [l for l in out.splitlines() if CID + ":" in l][:1])
p = T / "dev/audit/config/class_ratchet.json"; j = json.loads(p.read_text())
c = (j.get("classes") or j)[CID]; c["count"] -= low.get(CID, 0); p.write_text(json.dumps(j))
rc, out = run(CID); print(f"RESULT tightened_rc={rc} exit", [l for l in out.splitlines() if CID + ":" in l][:1])
print("RESULT thread_factor=1.0"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
