# reviewer-built, round 3: programs on the head's own fixture package, read by the tools of tree argv[1]; the
# fixture's planted text is always the head's, so only the instrument differs between trees. argv[2] = the head tree.
import ast,sys,tempfile
from pathlib import Path
root,head=Path(sys.argv[1]),Path(sys.argv[2]); fx=ast.parse((head/'tests/arch_score.py').read_text())
sys.path[:0]=[str(root/'tools/audit'),str(root/'tests/hastub')]
from archscore.metrics import common, hub_solve_writes as Hm
K={s.targets[0].id:s.value.value for s in fx.body if isinstance(s,ast.Assign) and isinstance(s.value,ast.Constant) and isinstance(s.targets[0],ast.Name)}
H='self._opt_config'
EX=K['_REACHED']+'''

class _Base:
    def put(self, cfg):
        cfg.x = 1


class _Kid(_Base):
    def put(self, cfg):
        super().put(cfg)


class _Inh(_Base):
    pass


def _gen():
    cfg = yield
    cfg.x = 1


def _rec(n: int, cfg: float):
    if n:
        _rec(n - 1, cfg)
    cfg.x = 1


def _numlist(cfgs: float):
    for c in cfgs:
        c.x = 1


def _int_then(cfg: int):
    _bump(cfg)


def _strs(cfg: str):
    cfg.x = 1


def _bools(cfg: bool | None):
    cfg.x = 1


def _kwnum(*, cfg: float = None):
    cfg.x = 1
'''
def hub(prog):
    s=K['_HUB_R12_PKG']
    for k,v in (('{CYCLE}',prog),('{EVENT}','pass'),('{INIT}','pass')): s=s.replace(k,v.replace('\n','\n        '))
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'custom_components/heatpump_optimizer'; p.mkdir(parents=True); (p/'coordinator.py').write_text(s+K['_HUB_R12_MORE']+EX)
        common.reset_caches(); common.load.cache_clear()
        try: return Hm.measure(Path(t))['value']
        except Exception as e: return f'EXC {type(e).__name__}: {str(e)[:80]}'
P={
'num rec':'_rec(2, {H})','num via helper':'_int_then({H})','num list':'_numlist([{H}])','num dict values':'_numlist({"a": {H}}.values())',
'str':'_strs({H})','bool|None':'_bools({H})','num kwonly':'_kwnum(cfg={H})','num default arg lambda':'(lambda c: _num(c))({H})',
'num executor':'await self.hass.async_add_executor_job(_num, {H})','num partial':'functools.partial(_num, {H})()',
'num nested':'def _i(cfg: float):\n    cfg.x = 1\n_i({H})','num tuple nested':'_num_of([[{H}]])',
'num opt walrus':'_num(c := {H})','num method':'for c in [{H}]:\n    _num(c)',
'to_thread':'await asyncio.to_thread(_bump, {H})','call_soon':'self.hass.loop.call_soon(_bump, {H})','ctx.run':'ctx.run(_bump, {H})',
'pool.map':'list(pool.map(_bump, [{H}]))','pool.map kw timeout':'list(pool.map(_bump, [{H}], timeout=1))','map dict values':'list(map(_bump, {"a": {H}}.values()))',
'map generator':'list(map(_bump, (c for c in [{H}])))','map star':'list(map(_bump, *[[{H}]]))','map lambda':'list(map(lambda c: _bump(c), [{H}]))',
'filter var':'c = [{H}]\nlist(filter(_bump, c))','filter None':'for c in filter(None, [{H}]):\n    c.x = 1',
'sorted method key':'sorted([{H}], key=_Bumper().apply)','min key object':'min([{H}], key=_Runs())','sort key lambda':'c = [{H}]\nc.sort(key=lambda q: _bump(q))',
'max result':'max([{H}], key=len).x = 1','sorted result':'sorted([{H}], key=len)[0].x = 1','reduce result':'functools.reduce(_two, [{H}]).x = 1',
'groupby key kw':'list(itertools.groupby([{H}], key=_bump))','reduce 2-arg':'functools.reduce(lambda a, b: _bump(b), [{H}, {H}])','reduce kw initial':'functools.reduce(lambda a, b: _bump(a), [1], initial={H})',
'reduce partial':'functools.reduce(functools.partial(_two, 1), [{H}], None)','accumulate func kw':'list(itertools.accumulate([1, {H}], func=_two))',
'reduce values':'functools.reduce(lambda a, c: _bump(c), {"a": {H}}.values(), None)','reduce imported':'from functools import reduce\nreduce(lambda a, c: _bump(c), [{H}], None)',
'starmap zip':'list(itertools.starmap(_two, zip([1], [{H}])))','starmap listvar':'t = [(1, {H})]\nlist(itertools.starmap(_two, t))',
'Thread target kw var':'a = ({H},)\nthreading.Thread(target=_bump, args=a).start()','Thread kwargs dict()':'threading.Thread(target=_bump, kwargs=dict(cfg={H})).start()',
'Thread args+kwargs':'threading.Thread(target=_two, args=(1,), kwargs={"cfg": {H}}).start()','Timer function=':'threading.Timer(1, function=_bump, args=({H},)).start()',
'apply kwds':'pool.apply(_bump, (), {"cfg": {H}})','apply kwds=':'pool.apply(_bump, kwds={"cfg": {H}})','Timer kwargs 4th':'threading.Timer(1, _bump, [], {"cfg": {H}}).start()','apply_async args=':'pool.apply_async(_bump, args=({H},))',
'super':'_Kid().put({H})','inherited':'_Inh().put({H})','dunder call':'_bump.__call__({H})','gen send':'g = _gen()\nnext(g)\ng.send({H})',
'callable obj attr':'f = [_Runs()]\nf[0]({H})','callable obj partial':'functools.partial(_Runs(), {H})()','finalize':'weakref.finalize(self, _bump, {H})','submit':'pool.submit(_bump, {H})',
'executor lambda':'await self.hass.async_add_executor_job(lambda: _bump({H}))','executor':'await self.hass.async_add_executor_job(_bump, {H})',
'getattr default':'getattr(None, "q", {H}).x = 1','task named':'self.hass.async_create_task(_awaited({H}), name="x")','thread wrapped executor':'await self.hass.loop.run_in_executor(None, _bump, {H})',
}
N={ # must be 0
'null num of float':'_num(1.0)','null num hub attr':'_num({H}.x)','null read only':'max([{H}], key=len)','null map read':'list(map(lambda c: c.x, [{H}]))',
'null reduce read':'functools.reduce(lambda a, c: a + c.x, [{H}], 0)','null copy':'_num(copy.copy({H}))','null deepcopy':'_bump(copy.deepcopy({H}))','null replace':'_bump(dataclasses.replace({H}, x=1))',
'null sorted other':'sorted([object()], key=_bump)\n{H}.x','null key other arg':'self.hass.x({H}); sorted([object()], key=_bump)',
'null thread args':'threading.Thread(target=_bump, args=(1,), name={H}.x).start()','null executor other':'await self.hass.async_add_executor_job(_bump, copy.deepcopy({H}))',
'null reduce hub float':'functools.reduce(lambda a, n: a + n, [{H}.x], 0)','null callable obj':'_Runs()(object())'}
for grp,d in (('reach',P),('null',N)):
    for n,p in d.items(): print(grp,'|',n,'|',hub(p.replace('{H}',H)),flush=True)
