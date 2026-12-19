import json, collections
S='/tmp/claude-0/-home-user-heatpump-optimizer/7b7341bd-1348-5ed1-9bd0-694b8d49db42/scratchpad'
B='20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674'
res={}
for l in open(S+'/out/results.jsonl'):
    r=json.loads(l); res[f"{r['file'].split('/')[-1]}:{r['line']} {r['kind']}"]=r
ver=collections.defaultdict(list)
for vf in ('verify.jsonl','verify2.jsonl'):
    try:
        for l in open(S+'/out/'+vf):
            r=json.loads(l); ver[r['key']].append(r)
    except FileNotFoundError: pass
env={}
for l in open(S+'/out/env_queue.log'):
    if l.startswith('ENVDRIFT'):
        a=l.split(); env[f"{a[1]}:{a[2]} {a[3]}"]=l.split('::')[1].strip().split('NO UNCLAIMED')[-1][:80] and ('rc=0, NO UNCLAIMED DRIFT: 57 scenario(s)' if 'rc=0' in l else l[:120])
PROBE='PYTHONPATH=tests/hastub python3 h/probe.py {pid}  (h/ = this ref\'s harness/ dir; run from a checkout at '+B[:10]+')'
F=[
 dict(key='dhw_learning.py:510 GUARD_OFF', pid='dhwl510', sev='medium', seam='custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.apply_payload',
  claim='A learner-snapshot rollback (#42) can stop restoring the pooled 24-hour DHW draw profile -- `if isinstance(hourly, list) and len(hourly) == 24:` -> `if False:` -- and no gate script fails; the existing apply_payload checks assert only the day-type profiles, counts and cooling rate.',
  fix='Extend the apply_payload restore check in tests/features.py to assert hourly_profile equals normalize_profile(snapshot["hourly_profile"]).'),
 dict(key='away.py:293 GUARD_OFF', pid='away293', sev='high', seam='custom_components/heatpump_optimizer/away.py:estimate_recovery_hours',
  claim='estimate_recovery_hours can stop noticing that the simulated room reached target -- `if sim.room_temperature >= target_temp:` -> `if False:` -- so every recovery estimate becomes MAX_RECOVERY_HOURS (24 h instead of 1 h in the probe), i.e. away pre-heat starts as early as allowed; no gate script fails.',
  fix='Add a check driving estimate_recovery_hours with a model that reaches target in a known number of steps and asserting that step count times step_hours.'),
 dict(key='away.py:550 GUARD_OFF', pid='away550', sev='medium', seam='custom_components/heatpump_optimizer/away.py:_apply_return',
  claim='_apply_return can drop the localisation of a naive return time -- `if return_time.tzinfo is None and now.tzinfo is not None:` -> `if False:` -- so a naive helper value is read as UTC and hours_until_return is off by the zone offset (2.0 h -> 4.0 h at UTC+2); no gate script fails.',
  fix='Add a check calling _apply_return with a naive return_time and an aware non-UTC now, asserting hours_until_return equals the wall-clock difference.'),
 dict(key='freq_control.py:165 GUARD_OFF', pid='freq165', sev='low', seam='custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe',
  claim='FrequencyMap.observe can skip the plain-mean warm-up for a young decile bucket -- `if count < FREQ_MIN_SAMPLES:` -> `if False:` -- so the first readings are EWMA-folded (0.042 instead of 0.05 kW/Hz after two readings 0.04 and 0.06); no gate script fails.',
  fix='Add a check folding two distinct young readings into one decile and asserting their arithmetic mean.'),
 dict(key='scenario_offer.py:369 GUARD_OFF', pid='scen369', sev='high', seam='custom_components/heatpump_optimizer/scenario_offer.py:_scale_stat_value',
  claim='The Wh->kWh scaling of a recorder statistic can be switched off -- `if src_unit == "Wh":` -> `if False:` in _scale_stat_value -- so a Wh statistic is taken as kWh (12345.0 instead of 12.345), a 1000x error in the scenario offer\'s energy, and no gate script fails.',
  fix='Add a check that _scale_stat_value converts Wh and MWh to kWh (and W to kW, F to C), one row per unit, with the unconverted unit as the null row.'),
 dict(key='pv.py:67 GUARD_OFF', pid='pv67', sev='low', seam='tests/features.py (check "a disabled array produces nothing") / custom_components/heatpump_optimizer/pv.py:forecast_production_kw',
  claim='forecast_production_kw can ignore a disabled PV array -- `if not config.enabled or config.peak_kw <= 0:` -> `if False:` -- and return a production forecast (0/2.4/4.8 kW at 0/500/1000 W/m2 for a 6 kWp array with enabled=False) instead of zeros; no gate script fails. tests/features.py:4587-4590 ("a disabled array produces nothing") drives PVConfig() whose peak_kw is 0.0, so it reads zero under the mutant too and cannot fail on the enabled half of the guard. In production coordinator.py:9548 repeats the guard, so the defect is a check that cannot fail rather than a live wrong plan.',
  fix='Give the "a disabled array produces nothing" check in tests/features.py a non-zero peak_kw (enabled=False, peak_kw=6.0) so it can fail; keep peak_kw=0 as a second row and for peak_kw<=0, beside an enabled row that is non-zero.'),
 dict(key='presets.py:264 GUARD_OFF', pid='presets264', sev='medium', seam='custom_components/heatpump_optimizer/presets.py:derive',
  claim='derive() can drop the emitter slab mass from a two-zone preset with floor heating upstairs -- `if preset.upper_emitter == EMITTER_FLOOR:` -> `if False:` -- so upper_floor_thermal_mass falls from 4.55 to 1.4 for the probe house, and no gate script fails.',
  fix='Add a check that a two-zone preset with upper_emitter=floor derives a larger upper_floor_thermal_mass than the same house with radiators upstairs.'),
]
pm={l.split()[1]:l.strip() for l in open(S+'/out/probe_mut.txt')}
pn={l.split()[1]:l.strip() for l in open(S+'/out/probe_null.txt')}
out=[]
for i,f in enumerate(F,1):
    r=res[f['key']]; v=ver.get(f['key'],[])
    ran=[x[0] for x in r['ran']]+[x['driver'] for x in v if not x['killed']]
    killed=[x['driver'] for x in v if x['killed']]
    notrun=[s for s in r['costly_not_run'] if s not in [x['driver'] for x in v]]
    fn,rest=f['key'].split(':'); ln,kind=rest.split()
    out.append(dict(id=f'D3-k3-{i}', dimension='D3', claim=f['claim'],
      evidence=f'custom_components/heatpump_optimizer/{fn}:{ln} at {B[:10]}; mutant `{r["new"].strip()}` (tests/mutation_table.py {kind}); drivers run green on the mutant: {sorted(set(ran))}; reach-skipped (traced baseline never executes the line): {[s for s,_ in r["skipped"]]}; env_drift.py --all {B[:10]}: {env.get(f["key"],"not run")}'
        +(f'; KILLED by {killed}' if killed else '')+(f'; not run: {notrun}' if notrun else ''),
      harness=PROBE.format(pid=f['pid'])+' ; suite side: PYTHONPATH=tests/hastub python3 h/prescreen.py verify OUT verify.jsonl "'+f['key']+'" (or apply the mutant and run each listed driver)',
      metric=f'probe.py: repr of the production call\'s return on the baseline module vs the mutated module (differs=1 when they disagree); suite side: count of closure drivers that go red on the mutant (mutation_table.killed against each driver\'s own green baseline).',
      perturbation=f'Apply the one-line mutant `{r["new"].strip()}` at {fn}:{ln}. Baseline reading vs mutated reading, both run: '+pm[f['pid']],
      null_control='Comment-only rewrite of the same line (probe.py --null): '+pn[f['pid']]+'. Every driver\'s unmutated baseline is green (rc=0 failed=0, out/baselines).',
      severity=f['sev'], owning_seam=f['seam'], fix=f['fix'],
      suite_drivers_red_on_mutant=len(killed)))
json.dump(out,open(S+'/findings_draft.json','w'),indent=1)
print(len(out))
