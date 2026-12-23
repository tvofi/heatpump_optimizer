import subprocess,shutil,os,re,sys
from concurrent.futures import ThreadPoolExecutor
H=os.path.expanduser('~'); W=H+'/wt'; C='coordinator.py'; F='whatif.py'
M={
'control':(C,None,None),
'4454-run':(C,"            if not horizon.has_min_prices():\n                _LOGGER","            if len(prices) < 4:\n                _LOGGER"),
'4454-sim':(C,"            if not horizon.has_min_prices():\n                return {","            if len(horizon.prices) < 4:\n                return {"),
'4479-nosnap':(C,"held_start, snapshot=snap)","held_start)"),
'4479-key':(C,"snap.steady_key(solve_at, state, banded, params)","(solve_at, state, banded)"),
'4479-key-mold':(F,"            _array_key(self.mold_floors),\n",""),
'4548':(C,"            self._refresh_task = None\n            if solve_gate.take","            if solve_gate.take"),
'4565-replay':(C,"_replay_step, copy.deepcopy(coord._thermal_model)","_replay_step, coord._thermal_model"),
'4565-hybrid':(C,"_hybrid_replay, copy.deepcopy(coord._thermal_model)","_hybrid_replay, coord._thermal_model"),
'4565-recov':(C,"copy.deepcopy(model)\n","model\n"),
'4565-sysid':(C,"step_detached, copy.deepcopy(experiment)","step_detached, experiment"),
'4688':(C,"    async def _update_current_state(self)","        self._background_tasks.clear()\n\n    async def _update_current_state(self)"),
'4696-note':(C,"        _ctx_of(self).publish(self, state)\n        await self.slab_keep.async_note_cycle(state.slab_temperature, dt_util.now())\n","        await self.slab_keep.async_note_cycle(state.slab_temperature, dt_util.now())\n        _ctx_of(self).publish(self, state)\n"),
'key-0-optimizer_active':(F,'            self.optimizer_active,\n',''),
'key-1-space_blocked':(F,'            self.space_blocked,\n',''),
'key-2-dhw_blocked':(F,'            self.dhw_blocked,\n',''),
'key-3-solved_running':(F,'            self.solved_running,\n',''),
'key-4-lift':(F,'            self.lift,\n',''),
'key-5-array_key':(F,'            _array_key(self.margins),\n',''),
'key-6-source_key':(F,'            _source_key(self.source),\n',''),
'key-7-approach_key':(F,'            _approach_key(solve_approach(self.draw, params, solve_at.timestamp())),\n',''),
'key-8-quiet_key':(F,'            self.quiet_key,\n',''),
'key-9-quiet_config':(F,'            self.quiet_config,\n',''),
'cand':(C,'snap.steady_key(solve_at, state, banded, params)','(snap.steady_key(solve_at, state, banded, params), __import__("pickle").dumps((tuple(horizon), config, params)))'),
'4696-seed':(C,"            first_seed = await self.slab","            _old = _ctx_of(self)\n            first_seed = await self.slab"),
}
def run(k):
    f,a,b=M[k]; d=f'{H}/mt/{k}'; os.makedirs(d,exist_ok=True)
    for p in ('custom_components','tests'): 
        if not os.path.exists(f'{d}/{p}'): shutil.copytree(f'{W}/{p}',f'{d}/{p}',symlinks=True)
    p=f'{d}/custom_components/heatpump_optimizer/{f}'; s=open(p).read()
    if a:
        if s.count(a)!=1: return f'{k}: ANCHOR {s.count(a)}'
        s=s.replace(a,b)
        if k=='4548': s=s.replace("            if not self._entry_released:  # a cycle that raised","            self._refresh_task = None\n            if not self._entry_released:  # a cycle that raised")
        if k=='4696-seed': s=s.replace("_ctx_of(self).publish(self, slab_temperature=first_seed)","_old.publish(self, slab_temperature=first_seed)")
        open(p,'w').write(s)
    r=subprocess.run([sys.executable,'tests/_rv_slice.py'],cwd=d,env={**os.environ,'PYTHONPATH':'tests/hastub','OPENBLAS_NUM_THREADS':'1'},capture_output=True,text=True,timeout=150)
    o=r.stdout+r.stderr
    return f"{k}: rc={r.returncode} "+' | '.join(x.strip()[:260] for x in o.splitlines() if 'FAIL' in x or x.startswith('NameError'))
ks=sys.argv[1:] or list(M)
with ThreadPoolExecutor(4) as e:
    for r in e.map(run,ks): print(r,flush=True)
