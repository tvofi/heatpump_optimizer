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
def overlay(action, held, specs=None, now=None, **k): return _overlay(action, held, specs or boost.BoostOverlay(**k), now or dt_util.now())
boost.overlay = overlay

# The away switch's old spellings: fields of AwayState over the wish of the coordinator it hangs on.
import weakref
from datetime import datetime
from . import away

A, _ainit = away.AwayState, away.AwayState.__init__
def ainit(s, *a, override_active=None, override_return_iso=None, **k):
    _ainit(s, *a, **k); s.__dict__["_set"] = {}
    if override_active is not None: s.override_active = override_active
    if override_return_iso is not None: s.override_return_iso = override_return_iso
A.__init__ = ainit
def _book(s):
    c = s.__dict__.get("_of"); c = c and c()
    return None if c is None else boost.held_for(c).book
def _put(s, on, iso):
    b = _book(s)
    if b is None:
        s.__dict__["_set"] = {"on": on, "iso": iso}; return
    s.__dict__["_set"] = {}; b.take("away", "house")
    if on: b.put(wishes.Wish("away", "house", None, away.parse_return_time(iso))); s.next_return_iso = None
    else: s.next_return_iso = iso
def _got(s):
    b = _book(s)
    if b is None: return s.__dict__.get("_set", {}).get("on", False), s.__dict__.get("_set", {}).get("iso", s.next_return_iso)
    w = b.get("away", "house"); return w is not None, s.return_iso(w)
A.override_active = property(lambda s: _got(s)[0], lambda s, v: _put(s, v, _got(s)[1]))
A.override_return_iso = property(lambda s: _got(s)[1], lambda s, v: _put(s, _got(s)[0], v))
def expire_override(active, return_time, now):
    return (False, None) if active and return_time is not None and now >= return_time else (active, return_time)
away.expire_override = expire_override
_asdict = A.as_dict
def as_dict(s, wish=None):
    if wish is None and _got(s)[0]: wish = wishes.Wish("away", "house", None, away.parse_return_time(_got(s)[1]))
    return _asdict(s, wish)
A.as_dict = as_dict
def link(cls):
    def getter(self):
        try: return self.__dict__["_away_state"]
        except KeyError: raise AttributeError("_away_state") from None
    def setter(self, state):
        if type(state).__name__ == "_G8Away": state = A()  # a double with the old field only
        if not isinstance(state, A):
            self.__dict__["_away_state"] = state; return
        held = state.__dict__.get("_set") or None
        state.__dict__["_of"] = weakref.ref(self); self.__dict__["_away_state"] = state
        if held: _put(state, held.get("on", False), held.get("iso"))
    cls._away_state = property(getter, setter)
    def expire(self, now):
        was = _got(self._away_state)[0]; boost.held_for(self).expire(now, cycle=True)
        if was and not _got(self._away_state)[0]: self._spawn(away.persist_override(self, self._away_state))  # the old save at a lapse
        return _got(self._away_state)[0], away.parse_return_time(_got(self._away_state)[1])
    cls._expire_away_override = expire
