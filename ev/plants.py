"""Reviewer's P11 plants: each appended to a copy of the REAL package's freq_control.py; want +1 over the tree count
(guarded ones want +0)."""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = "/root/w/head"
EN = ROOT + "/tools/audit/classes/p11_write_record.py"
W = 'await hass.services.async_call("switch", "turn_on", {"entity_id": eid})'
P = {
 "none": (0, ""),
 "r1-lambda": (1, '''
class _RvA:
    async def go(self, hass, now, target):
        await self._wd.command(target, lambda hz: hass.services.async_call("number", "set_value", {"value": hz}))
        self.last = now
'''),
 "r1-held-object": (1, f'''
class _RvSw:
    async def _rvsend(self, hass, eid):
        {W}
class _RvG:
    async def go(self, hass, eid):
        await self.switch._rvsend(hass, eid)
        self.memo = True
'''),
 "direct": (1, f'''
async def _rv(self, hass, eid):
    {W}
    self.memo = True
'''),
 "text-after": (1, f'''
async def _rv(self, hass, eid):
    {W}
    self.memo = True
    _LOGGER.debug("entity unavailable")
'''),
 "loop-write": (1, f'''
async def _rv(self, hass, eids):
    for eid in eids:
        {W}
        self.memo[eid] = True
'''),
 "try-write": (1, f'''
async def _rv(self, hass, eid):
    try:
        {W}
    except Exception:
        return
    self.memo = True
'''),
 "guard-in-except-only": (1, f'''
async def _rv(self, hass, state, eid):
    try:
        x = 1
    except Exception:
        if state.state == "unavailable":
            return
    {W}
    self.memo = True
'''),
 "gather": (1, '''
async def _rv(self, hass, eids):
    await asyncio.gather(*(hass.services.async_call("switch", "turn_on", {"entity_id": e}) for e in eids))
    self.memo = True
'''),
 "nested-def-callback": (1, f'''
async def _rv(self, hass, eid, run):
    async def _do():
        {W}
    await run(_do)
    self.memo = True
'''),
 "and-guard-partial": (1, f'''
async def _rv(self, hass, state, eid):
    if state.state == "unavailable" and self.strict:
        return
    {W}
    self.memo = True
'''),
 "guarded-return": (0, f'''
async def _rv(self, hass, state, eid):
    if state.state == "unavailable":
        return
    {W}
    self.memo = True
'''),
 "guarded-or": (0, f'''
async def _rv(self, hass, state, eid):
    if state is None or state.state in ("unavailable", "unknown"):
        return
    {W}
    self.memo = True
'''),
 "record-in-later-loop-iteration": (1, f'''
async def _rv(self, hass, eids):
    for eid in eids:
        self.memo[eid] = True
        {W}
'''),
 "setattr-record": (1, f'''
async def _rv(self, hass, eid):
    {W}
    setattr(self, "memo", True)
'''),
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
