# reviewer-built probe: drives the PR's own test fixtures (synthetic package) with seams of the issues' stated sets
import sys, ast, json, tempfile
from pathlib import Path
root=Path(sys.argv[1]); sys.path[:0]=[str(root/'tools/audit'),str(root/'tests/hastub'),str(root/'tests')]
from archscore import counters
from archscore.metrics import common, hub_solve_writes as H, untyped_payload_keys as U, layering, card, family_splits as F
src=(Path(sys.argv[2])/'tests/arch_score.py').read_text()
i=src.index('_HUB_R12_PKG = """'); PKG=src[i+len('_HUB_R12_PKG = """'):src.index('"""\n\n\ndef hub_r12',i)]
PKG=PKG.replace('def _bump(cfg):','class _Wrap:\n    def __init__(self, cb):\n        self.cb = cb\n    def __call__(self, e):\n        self.cb(e)\n\n\ndef _bump(cfg):')
def tree(files,fn):
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'custom_components/heatpump_optimizer'; p.mkdir(parents=True)
        for k,v in files.items(): (p/k).write_text(v)
        common.reset_caches(); common.load.cache_clear()
        try: return fn(Path(t))
        except Exception as e: return f'EXC {type(e).__name__}: {e}'
def hub(cycle='pass',event='pass',init='pass'):
    return tree({'coordinator.py':PKG.replace('{CYCLE}',cycle).replace('{EVENT}',event).replace('{INIT}',init)},lambda r:H.measure(r)['value'])
def J(*l): return '\n        '.join(l)
c='self._opt_config'; ev='self._current_state.x = 1'; T='async_track_state_change_event(self.hass, [], %s)'
HUB=[('13 kw partial',dict(cycle=f'functools.partial(_bump, cfg={c})()'),1),
('13 to_thread',dict(cycle=f'await asyncio.to_thread(_bump, {c})'),1),
('13 nested def via executor',dict(cycle=J('def _i(cfg):','    cfg.x = 1',f'await self.hass.async_add_executor_job(_i, {c})')),1),
('13 nested closure via executor',dict(cycle=J(f'cfg = {c}','def _i():','    cfg.x = 1','await self.hass.async_add_executor_job(_i)')),1),
('13 nested calls helper w/ param',dict(cycle=J('def _i(cfg):','    _bump(cfg)',f'_i({c})')),1),
('13 executor(partial(f,cfg))',dict(cycle=f'await self.hass.async_add_executor_job(functools.partial(_bump, {c}))'),1),
('13 func alias',dict(cycle=J('f = _bump',f'f({c})')),1),
('13 lambda calling helper',dict(cycle=f'(lambda cfg: _bump(cfg))({c})'),1),
('13 executor lambda',dict(cycle=f'await self.hass.async_add_executor_job(lambda: _bump({c}))'),1),
('14 holder via executor',dict(cycle=f'await self.hass.async_add_executor_job(_Holder({c}).apply)'),1),
('14 dict loop .values()',dict(cycle=J('d = {"c": %s}'%c,'for cfg in d.values():','    cfg.x = 1')),1),
('14 dict loop .items()',dict(cycle=J('d = {"c": %s}'%c,'for k, cfg in d.items():','    cfg.x = 1')),1),
('14 enumerate(list)',dict(cycle=J(f'hubs = [{c}]','for i, cfg in enumerate(hubs):','    cfg.x = 1')),1),
('14 list.append(hub)',dict(cycle=J('hubs = []',f'hubs.append({c})','for cfg in hubs:','    cfg.x = 1')),1),
('14 d[k]=hub',dict(cycle=J('d = {}',f'd["c"] = {c}','d["c"].x = 1')),1),
('14 dict(c=hub)',dict(cycle=J(f'd = dict(c={c})','d["c"].x = 1')),1),
('14 list((hub,))',dict(cycle=J(f'd = list(({c},))','d[0].x = 1')),1),
('14 unpack var',dict(cycle=J(f't = ({c}, 1)','cfg, n = t','cfg.x = 1')),1),
('14 d.pop',dict(cycle=J('d = {"c": %s}'%c,'d.pop("c").x = 1')),1),
('14 container passed to helper',dict(cycle=J('def _i(hs):','    for h in hs:','        h.x = 1',f'_i([{c}])')),1),
('15 plain generator loop',dict(cycle=J('for cfg in self._sub_gen():','    cfg.x = 1')),1),
('15 next(gen)',dict(cycle=J('cfg = next(self._sub_gen())','cfg.x = 1')),1),
('16 bound wrapper object',dict(init=T%'_Wrap(self._on_ev)',event=ev),1),
('16 partial',dict(init=T%'functools.partial(self._on_ev)',event=ev),1),
('16 walrus/kw',dict(init='async_track_state_change_event(self.hass, [], action=lambda e: self._on_ev(e))',event=ev),1),
('16 null uncalled nested',dict(init=J('def _cb(e):','    pass',T%'_cb'),event=ev),0),
('null rebinding param',dict(cycle=J('def _i(cfg):','    cfg.x = 1',f'z = {c}','_i(object())')),0),
('null returned element not shared',dict(cycle=J(f'hubs = [{c}]','hubs[0] = 1')),0)]
for n,k,w in HUB:
    g=hub(**k); print('ok  ' if g==w else 'MISS','hub',n,'got',g,'want',w)
VC='import copy, collections\nfrom types import MappingProxyType\n%s\nclass HeatPumpOptimizerCoordinator:\n    async def _async_update_data(self):\n        data = {}\n        %s\n        return data\n'
def pay(v,m='data = {**data, **_view()}'):
    return tree({'coordinator.py':VC%(v,m)},lambda r:(lambda d:(d['value'],d['details']['dynamic_key_sites']))(U.measure(r)))
D="def _view():\n    d = {'p': 1}\n    return %s\n"
for n,v,m in [('and',D%'d and d',None),('OrderedDict',D%'collections.OrderedDict(d)',None),('ChainMap',D%'collections.ChainMap(d)',None),('dictcomp',D%'{k: v for k, v in d.items()}',None),
 ('dict(gen)',D%'dict((k, v) for k, v in d.items())',None),('dict(zip)',D%"dict(zip(['p'],[1]))",None),('d.__or__',D%'d.__or__({})',None),('match/subscript',D%'[d][0]',None),
 ('dict(pairs var)',"def _view():\n    ps = [('p', 1)]\n    return dict(ps)\n",None),('setdefault',D%'d','data.setdefault("p", 1)'),('update kw',D%'d','data.update(p=1)'),('update pairs',D%'d','data.update([("p", 1)])'),('operator.setitem',D%'d','operator.setitem(data, "p", 1)'),
 ('for-bound','','for extra in ({"p": 1},):\n            data = {**data, **extra}'),('with-bound','','with x() as extra:\n            data.update(extra)')]:
    r=pay(v,m or 'data = {**data, **_view()}'); print('ok  ' if r[0] or r[1] else 'MISS','payload',n,r)
ovs={'aug |=':"ENTITY_FAMILY_OVERRIDES = {}\nENTITY_FAMILY_OVERRIDES |= {'a':'m7'}\n",'if-nested':"if True:\n    ENTITY_FAMILY_OVERRIDES = {'a':'m7'}\n",'tuple target':"ENTITY_FAMILY_OVERRIDES, X = {'a':'m7'}, 1\n",'alias mutation':"_O = {}\nENTITY_FAMILY_OVERRIDES = _O\n_O['a']='m7'\n",'src mutated before':"_O = {}\n_O['a']='m7'\nENTITY_FAMILY_OVERRIDES = _O\n",'imported':"from .other import ENTITY_FAMILY_OVERRIDES\n",'dict comp':"ENTITY_FAMILY_OVERRIDES = {k:'m7' for k in ('a',)}\n",'operator.setitem':"import operator\nENTITY_FAMILY_OVERRIDES = {}\noperator.setitem(ENTITY_FAMILY_OVERRIDES,'a','m7')\n",'walrus':"(ENTITY_FAMILY_OVERRIDES := {'a':'m7'})\n"}
for n,s in ovs.items():
    r=tree({'const.py':s},lambda r:F.overrides(r)); print('ok  ' if str(r).startswith('EXC') or r=={'a':'m7'} else 'MISS','override',n,r)
def bnd(s): return tree({'pure.py':s},lambda r:layering.measure(r)['unused_boundary_imports'])
for n,s in {'__import__':'__import__("homeassistant")\n','aliased':'from importlib import import_module as im\nim("homeassistant")\n','tuple discard':'import importlib\n(importlib.import_module("homeassistant"),)\n','tuple bind':'import importlib\n_a, _b = importlib.import_module("homeassistant"), 1\n','attr discard':'import importlib\nimportlib.import_module("homeassistant").const\n','if test':'import importlib\nif importlib.import_module("homeassistant"): pass\n','assert':'import importlib\nassert importlib.import_module("homeassistant")\n','find_spec':'import importlib.util\nimportlib.util.find_spec("homeassistant")\n'}.items():
    g=bnd(s); print('ok  ' if g==1 else 'MISS','boundary',n,g)
print('   boundary string via cast / TypeVar (null 0):',bnd('import homeassistant\nfrom typing import cast\nx = cast("homeassistant.X", 1)\n'),bnd('import homeassistant\nfrom typing import TypeVar\nT = TypeVar("T", bound="homeassistant.X")\n'), 'alias str', bnd('import homeassistant\nfrom typing import TypeAlias\nA: TypeAlias = "homeassistant.X"\n'))
for n,js,w in [('private getter','class C { get #p() { return 1; } } new C();\n',['#p']),('static private','class C { static #p() { return 1; } } new C();\n',['#p']),('async private arrow','class C { #p = async () => { return 1; }; } new C();\n',['#p']),('generator','class C { *g() { yield 1; } } new C();\n',['g']),('field no semi arrow then method','class C { _a = () => 1\n _b() { return 2; } } new C();\n',['_a','_b']),
 ('field arrow referencing next','class C { _a = x => x + 1\n render() { return this._b(); }\n _b() { return 2; } } new C();\n',['_a']),
 ('string key member','class C { "s"() { return 1; } } new C();\n',['s']),('field w/ wrapped fn','class C { _a = debounce(() => 1); } new C();\n',['_a']),('const wrapped recursion','const g = memo((n) => g(n - 1));\n',['g']),('null call in field init','class C { x = foo() \n } function foo() { return 1; } new C();\n',[]),('default-param shadow null','class C { _u(a = 1) { return a; } r() { return this._u(); } } new C();\n',['r']),('class expr','const K = class { _z() { return 1; } }; new K();\n',['_z']),('class self-ref','class Dead { m() { return Dead.x; } }\n',['Dead','m'])]:
    g=card.dead_definitions(card.tokenize(js)); print('ok  ' if g==w or (n=='null call in field init' and g==[]) else 'DIFF','card',n,g,'want',w)
def cnt(s): return counters.unread_private_globals({'m':ast.parse(s)})
L='lambda o: o._x'
for n,s in {'augassign':f'_K = []\n_K += [{L}]\n','setattr class attr':f'class C: pass\nC._k = staticmethod({L})\n','tuple target':f'_K, _J = ({L}), 1\n','with/for bound':f'for _K in ({L},): pass\n','walrus':f'(_K := ({L}))\n','rebind load':f'_K = []\n_K = _K + [{L}]\n','bare load':f'_K = ({L})\n_K\n','del':f'_K = ({L})\ndel _K\n','bound method alias':f'_K = []\n_a = _K.append\n_a({L})\n','name collides w/ attr':f'_k = ({L})\ndef f(o): return o._k\n','function attr':f'def f(): pass\nf._k = {L}\n','dunder':f'__k = ({L})\n','public class attr':f'class C:\n    keep = staticmethod({L})\n','heapq.heappush':f'import heapq\n_K = []\nheapq.heappush(_K, {L})\n','extend in fn':f'_K = []\ndef g(): _K.extend([{L}])\n','import decl':f'_K=[]\nassert _K is not None\n'}.items():
    g=cnt(s); print('ok  ' if g>=1 else 'MISS','C7',n,g)
