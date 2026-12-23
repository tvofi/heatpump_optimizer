"""Second-round reviewer's plants (the reviewer's own instrument): each appended to the null fixture; want = extra unowned sites."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, "tools/audit/classes")
import n_untracked_task as N
H = "class O:\n    def bad(self, work, rec=None, key=None):\n        "
T = "self.hass.async_create_task(work())\n"
U = "\n    async def async_shutdown(self):\n        "
P = {
 "svc-kwargs-splat": (1, "async def bad(hass, kw):\n    await hass.services.async_call('a', 'b', **kw)\n"),
 "svc-args-splat": (1, "async def bad(hass, a):\n    await hass.services.async_call(*a)\n"),
 "svc-args-splat-true-4th": (1, "async def bad(hass, a):\n    await hass.services.async_call('a', *a, {}, True)\n"),
 "svc-blocking-but-timed-out": (0, "async def ok(hass):\n    async with asyncio.timeout(5):\n        await hass.services.async_call('a', 'b', blocking=True)\n"),
 "svc-registry-alias": (1, "async def bad(hass):\n    s = hass.services\n    await s.async_call('a', 'b')\n"),
 "svc-registry-alias-sync": (1, "def bad(hass):\n    s = hass.services\n    s.call('a', 'b')\n"),
 "svc-partial-blocking": (0, "async def ok(hass):\n    f = partial(hass.services.async_call, blocking=True)\n    await f('a', 'b')\n"),
 "svc-partial-not": (1, "async def bad(hass):\n    f = partial(hass.services.async_call, 'a')\n    await f('b')\n"),
 "svc-lambda": (1, "def bad(hass, watch):\n    watch(lambda: hass.services.async_call('a', 'b'))\n"),
 "svc-handed-rebound": (1, "class Sw:\n    def __init__(self, s):\n        self._s = s\n        self._s('a','b')\n\ndef bad(hass):\n    Sw(hass.services.async_call)\n"),
 "svc-handed-subclass-use": (1, "class Sw:\n    def __init__(self, s):\n        self._s = s\n    async def w(self):\n        await self._s('a','b',blocking=True)\n\nclass Sub(Sw):\n    async def z(self):\n        await self._s('a','b')\n\ndef bad(hass):\n    Sub(hass.services.async_call)\n"),
 "svc-handed-outside-attr": (1, "class Sw:\n    def __init__(self, s):\n        self.s = s\n    async def w(self):\n        await self.s('a','b',blocking=True)\n\ndef bad(hass):\n    x = Sw(hass.services.async_call)\n    return x.s('a','b')\n"),
 "blocking-awaited-by-spawn": (1, "def bad(hass):\n    hass.async_create_task(hass.services.async_call('a','b',blocking=True))\n"),
 "drain-only-in-callback": (1, H + "self._t = " + T + U + "self.on(lambda: self._t.cancel())\n"),
 "drain-other-class-same-attr": (1, H + "self._uu = " + T + "\nclass O2:\n    async def async_shutdown(self):\n        self._uu.cancel()\n"),
 "drain-done-callback": (1, H + "self._t = " + T + U + "self._t.add_done_callback(print)\n"),
 "drain-remove-only": (1, H + "self._q.add(self.hass.async_create_task(work()))\n" + U + "self._q.clear()\n"),
 "drain-for-discard": (1, H + "self._q.add(self.hass.async_create_task(work()))\n" + U + "for t in list(self._q):\n            self._q.discard(t)\n"),
 "drain-items-key-cancel": (1, H + "self._q[key] = " + T + U + "for k, t in self._q.items():\n            k.cancel()\n"),
 "await-wait-timeout0-cancel": (0, H + "self._t = " + T + U + "await asyncio.wait({self._t}, timeout=0)\n"),
 "await-wait-mixed-name": (1, H + "self._t = " + T + U + "await asyncio.wait([self._x], timeout=1)\n"),
 "suppress-await": (0, H + "self._t = " + T + U + "await self._t\n"),
 "walrus": (0, H + "self._t = " + T + U + "if (t := self._t) is not None:\n            t.cancel()\n"),
 "getattr-self": (1, H + "self._t = " + T + U + "t = getattr(self, '_t')\n        t.cancel()\n"),
 "rebound-local-then-cancel": (1, H + "self._t = " + T + U + "t = self._t\n        t = self._timer\n        t.cancel()\n"),
 "rebound-local-in-spawner": (1, "def bad(hass, entry, work, other):\n    task = hass.async_create_task(work())\n    task = other\n    entry.async_on_unload(task.cancel)\n"),
 "entry-hass-kw": (0, "def ok(entry, hass, work):\n    entry.async_create_task(target=work(), hass=hass)\n"),
 "entry-other-domain": (1, "def bad(hass, work, x):\n    entry = x.other\n    entry.async_create_task(hass, work())\n"),
 "entry-ctor-attr": (0, "def ok(self, hass, work):\n    self._entry.async_create_task(hass, work())\n"),
 "taskgroup-typed": (0, "def ok(t: asyncio.Task[None]) -> asyncio.Task[None]:\n    return t\n"),
 "service-named-call-obj": (0, "def ok(x):\n    x.call('a')\n"),
 "manager-on-namesake": (1, "def bad(other):\n    other.async_start_reauth(work)\n"),
 "async-create-flow": (1, "def bad(hass):\n    discovery_flow.async_create_flow(hass, 'd', {}, {})\n"),
 "asyncio-attr-module-alias": (1, "import asyncio as aio\n\ndef bad(work):\n    aio.Task(work())\n"),
 "partial-kwonly-svc": (1, "def bad(hass):\n    return partial(hass.services.async_call, 'a', 'b')\n"),
}
bad = 0
for k, (w, c) in P.items():
    d = Path(tempfile.mkdtemp()); (d/"m.py").write_text(N.CLEAN + "\n\n" + c); (d/"store.py").write_text(N.STORE)
    try: s, _ = N.scan(d); n = len(s)
    except Exception as e: n = f"EXC {e!r}"
    bad += n != w; print(f"PLANT {k}: seams={n} want={w}{'' if n == w else '  <-- ' + ('MISSED' if isinstance(n,int) and n < w else 'OVER')}")
print(f"RESULT plants={len(P)} mismatched={bad}")
