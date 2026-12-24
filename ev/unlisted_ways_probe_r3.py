# reviewer-built, round 3, second list: ways the reach table does not print. Same driver as delta_probe_r3.py.
import sys
src=open(__file__.replace('unlisted_ways_probe_r3','delta_probe_r3')).read().split('P={')[0]; exec(src)
EX+='''

class _Proto:
    def __getitem__(self, cfg):
        cfg.x = 1

    def __contains__(self, cfg):
        cfg.x = 1

    def __call__(self, cfg):
        cfg.x = 1


class _Sub:
    def __init_subclass__(cls, cfg=None):
        cfg.x = 1
'''
P={'control':'_bump({H})','bool or None':'_bools({H})',
'pool.apply kwds=':'pool.apply(_bump, kwds={"cfg": {H}})','pool.apply_async args,kwds=':'pool.apply_async(_two, (1,), kwds={"cfg": {H}})','pool.apply_async () kwds pos':'pool.apply_async(_bump, (), {"cfg": {H}})',
'f.__call__':'_bump.__call__({H})','bound m.__call__':'_Bumper().apply.__call__({H})','obj.__call__':'_Proto().__call__({H})','type(o).m':'type(_Bumper()).apply(_Bumper(), {H})','m.__func__':'_Bumper().apply.__func__(None, {H})',
'vars()[name]':'globals()["_bump"]({H})','partial kw':'functools.partial(_two, cfg={H})(1)','operator.call':'operator.call(_bump, {H})','HassJob':'self.hass.async_run_hass_job(HassJob(_bump), {H})','hass.add_job':'self.hass.add_job(_bump, {H})',
'dispatcher':'async_dispatcher_connect(self.hass, "s", _bump)\nasync_dispatcher_send(self.hass, "s", {H})','gen send':'g = _gen()\nnext(g)\ng.send({H})',
'obj[HUB]':'_Proto()[{H}]','HUB in obj':'{H} in _Proto()','init_subclass':'class _Q(_Sub, cfg={H}):\n    pass',
'pool.map func=':'pool.map(func=_bump, iterable=[{H}])','starmap func= iterable=':'pool.starmap(func=_two, iterable=[(1, {H})])','reduce func kw':'functools.reduce(function=_two, sequence=[{H}], initial=None)',
'map strict':'list(map(_two, [1], [{H}], strict=True))','submit fn kw':'pool.submit(_two, 1, cfg={H})','to_thread kw':'asyncio.to_thread(_two, 1, cfg={H})',
'ternary callable':'(_bump if self else _two)({H})','dict get callable':'{"a": _bump}.get("a")({H})'}
for n,p in P.items(): print(n,'|',hub(p.replace('{H}',H)),flush=True)
