"""Reviewer's plants (the reviewer's own instrument, not the finder's): each defect appended to the null fixture.
want = extra sites unload does not end. Run from the export root."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, "tools/audit/classes")
import n_untracked_task as N
P = {
 # name: (want, code)
 "asyncio-Task": (1, "def bad(work):\n    asyncio.Task(work())\n"),
 "asyncio-as-alias": (1, "import asyncio as aio\ndef bad(work):\n    aio.create_task(work())\n"),
 "taskgroup": (1, "async def bad(work):\n    async with asyncio.TaskGroup() as tg:\n        tg.create_task(work())\n"),
 "tuple-alias": (1, "def bad(hass, work):\n    spawn, x = hass.async_create_task, 1\n    spawn(work())\n"),
 "tuple-alias-twice": (2, "def bad(hass, work):\n    spawn, x = hass.async_create_task, 1\n    spawn(work())\n    spawn(work())\n"),
 "conditional-alias-twice": (2, "def bad(hass, work, c):\n    spawn = hass.async_create_task if c else hass.async_create_background_task\n    spawn(work())\n    spawn(work())\n"),
 "default-arg": (1, "def bad(work, spawn=asyncio.create_task):\n    spawn(work())\n"),
 "dict-value": (1, "def bad(hass, work):\n    d = {'s': hass.async_create_task}\n    d['s'](work())\n"),
 "wrapper-called-twice": (1, "def _go(hass, c):\n    hass.async_create_task(c)\ndef bad(hass, work):\n    _go(hass, work())\n    _go(hass, work())\n"),
 "decorator": (1, "def bad(hass, work):\n    @hass.async_create_task\n    async def x(): pass\n"),
 "return-task": (1, "def bad(hass, work):\n    return hass.async_create_task(work())\n"),
 "await-task": (1, "async def bad(hass, work):\n    await hass.async_create_task(work())\n"),
 "class-body-alias": (1, "class A:\n    go = staticmethod(asyncio.create_task)\n    def bad(self, w):\n        self.go(w())\n"),
 "same-attr-other-class": (1, "class Z:\n    def bad(self, work):\n        self._background.add(self.hass.async_create_task(work()))\n"),
 "same-attr-in-func": (1, "def bad(rec, hass, work):\n    rec._background = hass.async_create_task(work())\n"),
 "other-object-same-class": (1, "class Coord2(Coord):\n    def bad(self, work):\n        self._t = self.hass.async_create_task(work())\n    async def async_shutdown(self):\n        self._t = None\n"),
 "foreign-receiver-in-class": (1, "class C3:\n    def bad(self, rec, work):\n        rec._t = self.hass.async_create_task(work())\n    async def async_shutdown(self):\n        self._t.cancel()\n"),
 "cancel-the-timer-not-task": (1, "class C4:\n    def bad(self, work):\n        self._r.task = self.hass.async_create_task(work())\n    async def async_shutdown(self):\n        self._r.timer.cancel()\n"),
 "drained-by-name-container": (1, "_Q = {}\nclass C5:\n    def bad(self, work):\n        self._q['task'] = self.hass.async_create_task(work())\n    async def async_shutdown(self):\n        self._q['timer'].cancel()\n"),
 "await-unrelated": (1, "class C6:\n    def bad(self, work):\n        self._t = self.hass.async_create_task(work())\n    async def async_shutdown(self):\n        await asyncio.wait_for(self.flush(bool(self._t)), 5)\n"),
 "drain-in-dead-nested": (1, "class C7:\n    def bad(self, work):\n        self._t = self.hass.async_create_task(work())\n    async def async_shutdown(self):\n        def never():\n            self._t.cancel()\n"),
 "overwritten-slot": (1, "class C8:\n    def bad(self, work):\n        self._t = self.hass.async_create_task(work())\n        self._t = None\n    async def async_shutdown(self):\n        if self._t: self._t.cancel()\n"),
 "entry-named-other": (1, "def bad(hass, work):\n    entry = Registry()\n    entry.async_create_task(hass, work())\n"),
 "entry-param-of-loop": (0, "def ok(hass, work, es):\n    for entry in es:\n        entry.async_create_task(hass, work())\n"),
 "entry-alias": (0, "def ok(hass, entry, work):\n    go = entry.async_create_task\n    go(hass, work())\n"),
 "registered-elsewhere-cancel": (1, "def bad(hass, entry, work, other):\n    task = hass.async_create_task(work())\n    other.async_on_unload(print)\n"),
 "unload-inner-name": (1, "class C9:\n    def bad(self, work):\n        self._t = self.hass.async_create_task(work())\n    async def aclose(self):\n        self._t.cancel()\n"),
 "lambda-ref-getattr-kw": (1, "def bad(hass, work, n):\n    getattr(hass, 'async_' + 'create_task')(work())\n"),
 "gather-ensure": (1, "async def bad(work):\n    asyncio.ensure_future(asyncio.gather(work()))\n"),
}
def run(code):
    d = Path(tempfile.mkdtemp()); (d/"m.py").write_text(N.CLEAN + "\n\n" + code); (d/"store.py").write_text(N.STORE)
    s, o = N.scan(d); return len(s), [x for x in s]
bad = 0
for k, (w, c) in P.items():
    try: n, s = run(c)
    except Exception as e: n, s = f"EXC {e!r}", []
    f = "" if n == w else "  <-- MISMATCH"; bad += n != w
    print(f"PLANT {k}: seams={n} want={w}{f}")
print(f"RESULT plants={len(P)} mismatched={bad}")
