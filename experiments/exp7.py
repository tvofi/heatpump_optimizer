import sys, pathlib
p = pathlib.Path(sys.argv[1]) / "tools/audit/archscore/metrics/common.py"
s = p.read_text()
def sub(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
sub('''def is_coord_annotation(''', '''def shape(roles) -> frozenset:
    """``roles`` with each object named by its class alone: what tells two calls apart."""
    def one(r):
        return ("elem", one(r[1])) if r[0] == "elem" else ("inst", r[1]) if r[0] == "inst" else r
    return frozenset(map(one, roles))


def is_coord_annotation(''')
sub('''        key = (q, selfroles, frozenset(dict(bound).items()))
''', '''        key = (q, None if selfroles is None else shape(selfroles),
               frozenset((p, shape(r)) for p, r in dict(bound).items()))
        acc = self._acc.setdefault(key, {})
        for p, r in [*dict(bound).items(), *([(None, selfroles)] if selfroles else [])]:
            if not r <= acc.get(p, EMPTY):
                acc[p] = joined(acc.get(p, EMPTY) | r)
                self._returns_memo.pop(key, None)
        selfroles = acc.get(None)
        bound = {p: r for p, r in acc.items() if p is not None}
''')
sub('''        key = (did, frozenset(seen.items()), frozenset(bound.items()))
''', '''        key = (did, frozenset((k, shape(v)) for k, v in seen.items()), frozenset((k, shape(v)) for k, v in bound.items()))
        acc = self._acc.setdefault(key, ({}, {}))
        for store, new in zip(acc, (seen, bound)):
            for k, v in new.items():
                if not v <= store.get(k, EMPTY):
                    store[k] = joined(store.get(k, EMPTY) | v)
                    self._returns_memo.pop(key, None)
        seen, bound = dict(acc[0]), dict(acc[1])
''')
sub('''        self._ext: dict[str, dict[str, str]] = {}''', '''        self._ext: dict[str, dict[str, str]] = {}
        self._acc: dict = {}''')
sub('''        self._env_memo.clear()
        self._returns_memo.clear()''', '''        self._env_memo.clear()
        self._returns_memo.clear()
        self._acc.clear()''')
p.write_text(s)
