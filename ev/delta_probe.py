# reviewer-built: the head's own fixture package, read by the tools of the tree named in argv[1]; run at the reviewed head and at the repair
import ast,sys,tempfile
from pathlib import Path
root=Path(sys.argv[1]); fx=ast.parse((Path(sys.argv[2])/'tests/arch_score.py').read_text())
sys.path[:0]=[str(root/'tools/audit'),str(root/'tests/hastub')]
from archscore import counters
from archscore.metrics import common, hub_solve_writes as H, untyped_payload_keys as U, layering, family_splits as F
K={s.targets[0].id:s.value.value for s in fx.body if isinstance(s,ast.Assign) and isinstance(s.value,ast.Constant) and isinstance(s.targets[0],ast.Name)}
def tree(files,fn):
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'custom_components/heatpump_optimizer'; p.mkdir(parents=True)
        for k,v in files.items(): (p/k).write_text(v)
        common.reset_caches(); common.load.cache_clear()
        try: return fn(Path(t))
        except Exception as e: return f'EXC {type(e).__name__}: {e}'
def hub(cycle='pass',event='pass',init='pass',extra=''):
    s=K['_HUB_R12_PKG']
    for k,v in (('{CYCLE}',cycle),('{EVENT}',event),('{INIT}',init)): s=s.replace(k,v.replace('\n','\n        '))
    return tree({'coordinator.py':s+K['_HUB_R12_MORE']+extra},lambda r:H.measure(r)['value'])
c='self._opt_config'
P=[('null plain',dict(cycle='cfg = object()\ncfg.x = 1'),0),('control direct',dict(cycle=f'_bump({c})'),1),
('param annotated float, direct',dict(cycle=f'_n({c})',extra='\n\ndef _n(cfg: float):\n    cfg.x = 1\n'),1),
('param annotated float, setattr',dict(cycle=f'_n({c})',extra='\n\ndef _n(cfg: float):\n    setattr(cfg, "x", 1)\n'),1),
('param annotated "float | None"',dict(cycle=f'_n({c})',extra='\n\ndef _n(cfg: "float | None"):\n    cfg.x = 1\n'),1),
('dataclass field annotated int',dict(cycle=f'_D2({c}).cfg.x = 1',extra='\n\n@dataclasses.dataclass\nclass _D2:\n    cfg: int\n'),1),
('param annotated Any',dict(cycle=f'_n({c})',extra='\n\ndef _n(cfg: Any):\n    cfg.x = 1\n'),1),
('deque',dict(cycle=f'import collections\nd = collections.deque([{c}])\nd[0].x = 1'),1),
('copy.copy of container',dict(cycle=f'import copy\ncopy.copy([{c}])[0].x = 1'),1),
('class-body closure',dict(cycle=f'cfg = {c}\nclass _Q:\n    def go(self):\n        cfg.x = 1\n_Q().go()'),1),
('reduce',dict(cycle=f'functools.reduce(lambda a, cfg: setattr(cfg, "x", 1), [{c}], None)'),1),
('chain six defs deep',dict(cycle=f'_c1({c}).x = 1',extra='\n'+''.join(f'\n\ndef _c{i}(cfg):\n    return _c{i+1}(cfg)' for i in range(1,6))+'\n\n\ndef _c6(cfg):\n    return cfg\n'),1),
('reversed chain of 6 locals',dict(cycle='f = e = d = b = a = None\nfor _ in (1, 2):\n    if f:\n        f.x = 1\n    f = e\n    e = d\n    d = b\n    b = a\n    a = '+c),1),
('starred middle',dict(cycle=f'a, *m, z = 1, {c}, 2\nm[0].x = 1'),1),
('async for',dict(cycle='async for cfg in self._agen():\n    cfg.x = 1'),0),
('annassign setdefault result',dict(cycle='d = {}\n'+f'd.setdefault("c", {c}).x = 1'),1),
('getattr default',dict(cycle=f'getattr(None, "q", {c}).x = 1'),1),
('operator.attrgetter',dict(cycle='operator.attrgetter("_opt_config")(self).x = 1'),1),
('event: scalar-annotated wrapper',dict(init='async_track_state_change_event(self.hass, [], _Wrap(self._on_ev))',event='self._current_state.x = 1'),1),
('event: list of callbacks loop',dict(init='for cb in (self._on_ev,):\n    async_track_state_change_event(self.hass, [], cb)',event='self._current_state.x = 1'),1)]
for n,k,w in P:
    g=hub(**k); print('ok  ' if g==w else 'DIFF','hub',n,'got',g,'want',w)
VH='import collections, contextlib, copy\nclass HeatPumpOptimizerCoordinator:\n    async def _async_update_data(self):\n        d = {"p": 1}\n        '
for n,b in {'return d (control)':'return d','loop over dict display values':'for e in {"a": d}.values():\n            pass\n        return {**e}','starred pair':'e, *r = d, 0\n        return {**e}','comprehension key':'return dict([(k, 1) for k in ("p",)])','update zip':'data = {}\n        data.update(zip(("p",), (1,)))\n        return data','nested store':'data = {}\n        data["p"] = data["q"] = 1\n        return data','try/finally':'try:\n            return {}\n        finally:\n            return d'}.items():
    r=tree({'coordinator.py':VH+b+'\n'},lambda r:(lambda x:(x['value'],len(x['details']['dynamic_key_sites'])))(U.measure(r))); print('ok  ' if any(r) else 'DIFF','payload',n,r)
def cnt(s): return counters.unread_private_globals({'m':ast.parse(s)})
L='(lambda o: o._x)'
for n,s,w in [('read in function',f'_K = {L}\ndef f(): return _K\n',0),('called',f'_K = {L}\n_K(1)\n',0),('self rebind with real read',f'_K = 1\n_K = g(_K)\n',1),('state machine: rebound via global, tested',f'_K = None\ndef f():\n    global _K\n    if _K is None: _K = 1\n',0),('logger',f'_L = getLogger()\n_L.info("x")\n',0),('pop used',f'_K = []\nx = _K.pop()\n',0),('expr statement call arg',f'_K = {L}\nprint(_K)\n',0),('await',f'_K = q()\nasync def f():\n    await _K\n',0),('unrelated attr same name',f'_K = 1\nclass C:\n    def f(self): self._K = self._K + 1\n',1)]:
    g=cnt(s); print('ok  ' if g==w else 'DIFF','C7',n,g,'want',w)
