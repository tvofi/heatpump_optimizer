"""Reviewer-built, round 4: ground truth. Each program is EXECUTED with a sentinel to see whether the callable really
receives it, then read by hub_solve_writes on the fixture. argv: <tool tree> <fixture tree>."""
import sys,types
from pathlib import Path
exec((Path(__file__).parent/'delta_probe_r3.py').read_text().split('P={')[0])
IMP='import json,io,inspect,shutil,urllib.parse,functools,itertools,heapq,bisect,atexit,contextvars,weakref,threading,asyncio,operator,types,dataclasses,sched,time,copy\nfrom concurrent.futures import ThreadPoolExecutor\n'
P={
'control Thread kwargs':'t = threading.Thread(target=_bump, kwargs={"cfg": {H}})\nt.start()\nt.join()',
'json.dumps default=':'json.dumps({H}, default=_bump)',
'json.dumps default= in a dict':'json.dumps({"a": {H}}, default=_bump)',
'json.dump default=':'json.dump({H}, io.StringIO(), default=_bump)',
'inspect.unwrap stop=':'inspect.unwrap({H}, stop=_bump)',
'urlencode quote_via= (4 arguments)':'urllib.parse.urlencode({"a": 1}, safe={H}, quote_via=_four)',
'shutil.move copy_function (2 arguments)':'shutil.copytree(".", {H}, copy_function=_two)',
'types.new_class exec_body':'types.new_class("A", (), {}, _bump)',
'context run':'contextvars.copy_context().run(_bump, {H})',
'to_thread':'asyncio.run(asyncio.to_thread(_bump, {H}))',
'finalize':'weakref.finalize(_bump, _bump, {H})()',
'heapq.merge key=':'list(heapq.merge([{H}], [], key=_bump))',
'bisect key=, searched value':'bisect.insort([], {H}, key=_bump)',
'bisect key=, item':'bisect.bisect_left([{H}], 0, key=_bump)',
'nlargest key=':'heapq.nlargest(1, [{H}], key=_bump)',
'min key= over one iterable':'min([{H}], key=_bump)',
'filterfalse':'list(itertools.filterfalse(_bump, [{H}]))',
'submit':'ThreadPoolExecutor(1).submit(_bump, {H}).result()',
'executor map':'list(ThreadPoolExecutor(1).map(_bump, [{H}]))',
'map over dict values':'list(map(_bump, {"a": {H}}.values()))',
'map over a generator':'list(map(_bump, (h for h in [{H}])))',
'map over a map':'list(map(_bump, map(lambda _: {H}, [1])))',
'map over chain':'list(map(_bump, itertools.chain([{H}])))',
'map over repeat':'list(map(_bump, itertools.repeat({H}, 1)))',
'operator.call':'operator.call(_bump, {H})',
'match capture of the callable':'match _bump:\n    case f:\n        f({H})',
'for over callables':'for f in (_bump,):\n    f({H})',
'comprehension over callables':'[f({H}) for f in (_bump,)]',
'match capture of the hub':'match {H}:\n    case cfg:\n        _bump(cfg)',
'asdict dict_factory null-ish':'dataclasses.asdict(_dc({H}), dict_factory=_bump)',
}
MORE='''

def _four(a, cfg, c, d):
    cfg.x = 1


'''
EX+=MORE
class S:
    pass
for n,p in P.items():
    got=[];
    def rec(*a,**k):
        for x in (*a,*k.values()):
            if x is s or (isinstance(x,(list,tuple)) and s in x): got.append(1)
        return 0
    s=S(); g={}
    exec(IMP,g); g.update(_bump=rec,_two=rec,_four=rec,s=s,_dc=lambda h:h)
    try: exec(p.replace('{H}','s'),g); err=''
    except Exception as e: err=type(e).__name__
    r=hub(p.replace('{H}',H).replace('{"a": 1}, safe','{"a": 1}, safe'))
    print(f"{'MISS ' if got and not r else 'ok   '} runtime-received={bool(got)} reads={r} | {n} | {err}",flush=True)
