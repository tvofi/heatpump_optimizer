"""TEST ADAPTER, never production: the old spellings of BoostState over the one record, so today's tests run unmodified."""
from datetime import timedelta
from . import boost, wishes
from .drift import utc_shift
from homeassistant.util import dt as dt_util

B, TWO = boost.BoostState, boost._BOOST_WINDOW

class Ends(dict):
    def __init__(self, held, kind):
        super().__init__(); self._w, self._k = held, kind
    def _now(self): return {t: w.until for (k, t), w in self._w.held.items() if k == self._k}
    def __getitem__(self, c): return self._now()[c]
    def __contains__(self, c): return c in self._now()
    def __iter__(self): return iter(self._now())
    def __len__(self): return len(self._now())
    def __eq__(self, o): return self._now() == o
    __hash__ = None
    def __repr__(self): return repr(self._now())
    def get(self, c, d=None): return self._now().get(c, d)
    def items(self): return self._now().items()
    def keys(self): return self._now().keys()
    def values(self): return self._now().values()
    def __setitem__(self, c, end):
        old = self._w.get(self._k, c)
        length = TWO if old is None else dt_util.as_utc(old.until) - dt_util.as_utc(old.start)
        self._w.put(wishes.Wish(self._k, c, utc_shift(end, -length), end))
    def update(self, o):
        for c, e in o.items(): self[c] = e
    def pop(self, c, *d):
        w = self._w.take(self._k, c)
        return w.until if w else (d[0] if d else None)
    def __delitem__(self, c): self.pop(c)
    def clear(self):
        for c in list(self._now()): self._w.take(self._k, c)

class Lengths(Ends):
    def _now(self): return {t: dt_util.as_utc(w.until) - dt_util.as_utc(w.start) for (k, t), w in self._w.held.items() if k == self._k}
    def __setitem__(self, c, length):
        if (w := self._w.get(self._k, c)) is not None: self._w.put(wishes.Wish(self._k, c, utc_shift(w.until, -length), w.until))
    def pop(self, c, *d): return d[0] if d else None
    def clear(self): return None

B.until = property(lambda s: Ends(s.book, "boost")); B.length = property(lambda s: Lengths(s.book, "boost"))
B.blocked = property(lambda s: Ends(s.book, "block")); B.block_length = property(lambda s: Lengths(s.book, "block"))
B.length_of = lambda s, c, block=False: (s.block_length if block else s.length).get(c, TWO)
B.started = lambda s, c, block=False: getattr(s.wish(c, block=block), "start", None)
B.held_to_length = property(lambda s: s.book.shortened)
B.overlay_start = lambda s, end: s.space_since or utc_shift(end, -s.length_of("space"))
B.as_dict = lambda s: (s.expire(dt_util.now()), {k: v for c in ("dhw", "space") for k, v in ((f"boost_{c}_active", c in s.until), (f"boost_{c}_until", s.until[c].isoformat() if c in s.until else None))})[1]
_init = B.__init__
def init(s, until=None, length=None, blocked=None, block_length=None, **k):
    _init(s, **k)
    for name, v in (("until", until), ("length", length), ("blocked", blocked), ("block_length", block_length)): getattr(s, name).update(v or {})
B.__init__ = init
_overlay = boost.overlay
def overlay(action, held, specs=None, **k): return _overlay(action, held, specs or boost.BoostOverlay(**k))
boost.overlay = overlay
