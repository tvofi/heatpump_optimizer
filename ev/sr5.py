"""Reviewer-built, round 5: programs where Python's own semantics put a hub in a package parameter, each EXECUTED
with a sentinel, then read on the fixture. argv: <tool tree> <fixture tree>. MISS = received at runtime, read 0."""
import sys
from pathlib import Path
exec((Path(__file__).parent/'delta_probe_r3.py').read_text().split('P={')[0])
DEF='''

def _app(f, cfg):
    f(cfg)


def _giv(f):
    return f


class _T(threading.Thread):
    pass


class _TI(threading.Thread):
    def __init__(self, f, c):
        super().__init__(target=f, args=(c,))


class _L(list):
    pass


class _B2:
    def apply(self, cfg):
        cfg.x = 1


class _H2:
    def __init__(self, cfg):
        self.cfg = cfg


def _yh(h):
    yield h
'''
EX+=DEF
IMP='import json,io,urllib.parse,functools,itertools,heapq,bisect,threading,asyncio,operator,types,copy,contextvars,weakref,re\nfrom concurrent.futures import ThreadPoolExecutor\n'
P={
'control':'list(map(_bump, [{H}]))',
'key: callable is the item':'sorted([_bump], key=lambda f: f({H}))',
'key: callable is an argument, max':'max(_bump, _bump, key=lambda f: f({H}))',
'key: object is the item':'sorted([_B2()], key=lambda b: b.apply({H}))',
'key: object is the item, min':'min([_B2()], key=lambda b: b.apply({H}))',
'default=: callable before':'json.dumps(_bump, default=lambda f: f({H}))',
'default=: object before':'json.dumps(_B2(), default=lambda b: b.apply({H}))',
'default=: holder before':'json.dumps(_H2({H}), default=lambda h: _bump(h.cfg))',
'default=: pair callable+hub before':'json.dumps({"f": _bump, "h": {H}}, default=lambda o: 0 if o is None else (_app(_bump, o) or 0))',
'key: holder item':'sorted([_H2({H})], key=lambda h: _bump(h.cfg) or 0)',
'key: pair item':'sorted([(_bump, {H})], key=lambda p: p[0](p[1]) or 0)',
'map: pair item':'list(map(lambda p: p[0](p[1]), [(_bump, {H})]))',
'starmap: pair':'list(itertools.starmap(lambda f, c: f(c), [(_bump, {H})]))',
'starmap: _app':'list(itertools.starmap(_app, [(_bump, {H})]))',
'map: callables zipped':'list(map(lambda f, c: f(c), [_bump], [{H}]))',
'operator.call item map':'list(map(operator.call, [_bump], [{H}]))',
'callable returned by callable':'list(map(operator.call, map(lambda _: _bump, [1]), [{H}]))',
'callable returned by package fn':'list(map(operator.call, map(_giv, [_bump]), [{H}]))',
'partial of outside, called':'functools.partial(json.dumps, default=_bump)({H})',
'partial of outside, handed':'t = threading.Thread(target=functools.partial(json.dumps, {H}, default=_bump))\nt.start()\nt.join()',
'package subclass of outside class':'t = _T(target=_bump, args=({H},))\nt.start()\nt.join()',
'package subclass, super().__init__':'t = _TI(_bump, {H})\nt.start()\nt.join()',
'package subclass inherits method, sort':'_L([{H}]).sort(key=_bump)',
'nested container held':'jobs = [[(_bump, 1)]]\nlist(itertools.starmap(lambda f, n: f({H}), jobs[0]))',
'hub two deep in a held container':'d = {"a": [{H}]}\njson.dumps(d, default=_bump)',
'hub three deep in a held container':'d = {"a": [[{H}]]}\njson.dumps(d, default=_bump)',
'hub yielded by a package generator':'list(map(_bump, _yh({H})))',
'hub yielded by generator, chained':'list(map(_bump, itertools.chain(_yh({H}), [])))',
'held generator':'g = _yh({H})\nlist(map(_bump, g))',
'fold with callable initial':'functools.reduce(lambda f, c: (f(c), f)[1], [{H}], _bump)',
'partial kw then map':'list(map(functools.partial(_app, _bump), [{H}]))',
'partial f= kw':'list(map(functools.partial(_app, cfg={H}), [_bump]))',
'filter callables':'list(filter(lambda f: f({H}), [_bump]))',
'groupby callables':'list(itertools.groupby([_bump], lambda f: f({H})))',
'groupby callables key=':'list(itertools.groupby([_bump], key=lambda f: f({H})))',
're.sub callable':'re.sub("a", lambda m: _bump({H}) or "", "a")',
'heapq.merge callables':'list(heapq.merge([_bump], [], key=lambda f: f({H}) or 0))',
'nlargest callables':'heapq.nlargest(1, [_bump], key=lambda f: f({H}) or 0)',
'sort method callables':'c = [_bump]\nc.sort(key=lambda f: f({H}) or 0)',
'nlargest pairs':'heapq.nlargest(1, [("a", _B2())], key=lambda p: p[1].apply({H}) or 0)',
}
g={}
def rec(*a,**k):
    for x in (*a,*k.values()):
        if x is s: got.append(1)
    return None
class S:
    x=0
for n,p in P.items():
    got=[]; s=S(); g={}
    exec(IMP+DEF,g); g.update(_bump=rec,s=s); g['_B2'].apply=lambda self,cfg: rec(cfg)
    try: exec(p.replace('{H}','s'),g); err=''
    except Exception as e: err=type(e).__name__
    r=hub('import json\n'+p.replace('{H}',H)); z=hub('import json\n'+p.replace('{H}','object()'))
    print(f"{'MISS ' if got and not r else 'ok   '} runtime={int(bool(got))} reads={r} plain={z} | {n} | {err}",flush=True)
