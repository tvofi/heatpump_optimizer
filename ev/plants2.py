"""Reviewer's P11 plants: each appended to a copy of the REAL package's freq_control.py; want +1 over the tree count
(guarded ones want +0)."""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = "/root/w/head"
EN = ROOT + "/tools/audit/classes/p11_write_record.py"
W = 'await hass.services.async_call("switch", "turn_on", {"entity_id": eid})'
P = {
 "none": (0, ""),
 "enclosing-if-inverted": (1, f"""
async def _rv(self, hass, state, eid):
    if state.state == "unavailable":
        {W}
        self.memo = True
"""),
 "else-of-available": (1, f"""
async def _rv(self, hass, state, eid):
    if delivers_to(state):
        pass
    else:
        {W}
        self.memo = True
"""),
 "enclosing-if-right": (0, f"""
async def _rv(self, hass, state, eid):
    if state.state != "unavailable":
        {W}
        self.memo = True
"""),
 "and-inverted": (1, f"""
async def _rv(self, hass, state, eid):
    not delivers_to(state) and {W}
    self.memo = True
"""),
}
def one(kv):
    n, (want, src) = kv
    d = tempfile.mkdtemp(dir="/root/w"); pk = d + "/p"
    shutil.copytree(ROOT + "/custom_components/heatpump_optimizer", pk)
    with open(pk + "/freq_control.py", "a") as fh: fh.write("\n" + src)
    r = subprocess.run([sys.executable, EN, "--pkg", pk], text=True, capture_output=True)
    shutil.rmtree(d)
    got = [l for l in r.stdout.splitlines() if l.startswith("RESULT flagged=")]
    v = int(got[0].split("=")[1]) if got else None
    return f"{n:34} rc={r.returncode} flagged={v} want={19 + want} {'ok' if v == 19 + want else 'DIFFERS'} {r.stderr[-200:]}"
print("head 6ca319baea0f518493b35bff689ccec5170bcead; record-before / setattr plants are probes outside the stated SEAM")
with ThreadPoolExecutor(2) as ex:
    for o in ex.map(one, P.items()): print(o, flush=True)
