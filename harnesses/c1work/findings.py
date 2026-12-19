import json, collections
SP='/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad'
PK='custom_components/heatpump_optimizer/'
H='PYTHONPATH=tests/hastub python3 '+SP+'/c1work/'
fails=json.load(open(SP+'/c1work/fails.json'))
c5=collections.defaultdict(list)
for l in open(SP+'/c1work/c5.tsv'):
    u,line,n,s=l.rstrip('\n').split('\t',3)
    c5[u.split('#')[0]].append((u.split('#')[1],int(line)))
runs={l.split()[0]:(l.split()[1],l.split()[2]) for l in open(SP+'/c1work/c5_runs.txt')}
def c5part(f):
    us=sorted(set(c5[PK+f+'.py']),key=lambda x:x[1])
    return us
C1={
 'debugger':dict(units=[('509fdf195e',687)],crit='C1',
   claim="C1 (true of the code): debugger._attempts's docstring says it yields 'Every download in the drop order, each cut deeper than the one before'; the generator restores cuts it made earlier (the window loop re-adds the full payload_snapshots after the thinned variant, and _trace_cuts restarts the trace from all blocks once the replay half is dropped), so a later attempt is not deeper than the one before it.",
   evidence=[PK+'debugger.py:687',PK+'debugger.py:678-685',PK+'debugger.py:704-722'],
   harness=H+'h_debugger.py',metric="consecutive attempt pairs in _attempts(bundle with 3 snapshots and 2 trace blocks, 2 replay windows) where the later attempt's dropped-section set is not a superset of the earlier's",
   pert="in a copy ($SP/tmp-c1/debugger.py) iterate only the thinned variant after the first window (`for base, notes in (variants if ran == windows[0][1] else variants[-1:]):`); before: 2, after: 1 (harness run with the copy path as argv[1])",
   null="NULL=1 (2 snapshots, one window, no trace): 0",fix="reword _attempts' docstring (and fit_download's order sentence) to say each window retries the full snapshots and the replay-less stage retries the full trace, or make the cut order monotone",sev='low',cls='bug'),
 'device_prefill':dict(units=[('8c1fc4c184',278)],crit='C1',
   claim="C1: _table_sources's docstring says it returns 'role -> the platform whose table resolved it' and that a device spanning two tabled integrations 'is resolved deterministically'. The code credits every present platform whose table merely names the role, the last in sorted order winning, including a platform whose signature failed and resolved nothing; Resolution.source and disclaimer()'s matched_sources then name the wrong source.",
   evidence=[PK+'device_prefill.py:278',PK+'device_prefill.py:285-291',PK+'device_prefill.py:267-271'],
   harness=H+'h_device_prefill.py',metric="roles whose Resolution.source label differs from the platform whose table resolved them, for a tuya_heat_pump device (signature met) plus one tuya_local record (signature not met)",
   pert="in a copy, restrict `present` to platforms whose own records resolve (`... and resolve([x for x in records if x.platform == r.platform])`); before: 2, after: 0",
   null="NULL=1 (tuya_heat_pump records only): 0",fix="credit only platforms whose signature matched (carry the resolving platform out of resolve's loop), or reword the docstring",sev='low',cls='bug'),
 'dhw_planner':dict(units=[('5ee9f7a75e',274)],crit='C1',
   claim="C1: DhwPlan's docstring says 'The 14 keys _build_dhw_requirements already returns ... Fields are exactly the published dict's keys'; the dataclass declares 13 fields.",
   evidence=[PK+'dhw_planner.py:274',PK+'dhw_planner.py:281-293'],
   harness="PYTHONPATH=tests/hastub python3 -c \"import re,dataclasses;from custom_components.heatpump_optimizer.dhw_planner import DhwPlan as D;print(abs(int(re.search(r'The (\\d+) keys',D.__doc__).group(1))-len(dataclasses.fields(D))))\"",
   metric="|count stated in DhwPlan's docstring - len(dataclasses.fields(DhwPlan))|",
   pert="in a copy ($SP/tmp-c1/dhw_planner.py, docstring '14' -> '13') loaded as the module (c1work/load.py) and run through the same expression; before: 1, after: 0",
   null="the same check on _DHW_MIN_RUN_CHUNK's 'two hours at the 15-minute step': 8*15/60 == 2 -> 0",fix="say 13 keys, or drop the count",sev='low',cls='bug'),
 'dhw_schedule':dict(units=[('ef01a07f5f',151)],crit='C1',
   claim="C1: format_day_selector's docstring says it renders a weekday set 'or \"\" for all seven'; for all seven days it returns 'daily' (format_weekly_windows depends on that return).",
   evidence=[PK+'dhw_schedule.py:151',PK+'dhw_schedule.py:152-153',PK+'dhw_schedule.py:396-397'],
   harness=H+'h_dhw_schedule.py',metric="1 when the value the docstring names for all seven days differs from format_day_selector(range(7)), else 0",
   pert="in a copy, docstring '\"\"' -> '\"daily\"'; before: 1, after: 0",null="NULL=1 (Monday-Friday -> 'weekdays'): 0",
   fix="docstring: 'or \"daily\" for all seven'",sev='low',cls='bug',
   extra_c3=[('5cb5026f6d','is_valid_spec: "Return True when the specification parses successfully." restates the name and its try/parse body'),('207604dd4a','hour_in_windows: restates the function name')]),
 'disinfection':dict(units=[('7fb24629cc',108)],crit='C1',
   claim="C1: the `failed` attribute comment says 'True while the most recent write attempt raised'; _write also sets failed=True when the service call returned normally but the switch did not read back the commanded state (no raise).",
   evidence=[PK+'disinfection.py:108-110',PK+'disinfection.py:254-257'],
   harness=H+'h_disinfection.py',metric="1 when DisinfectionSwitch.failed is True after a _write whose service call did not raise (switch reads back unchanged), else 0",
   pert="in a copy, the read-back branch sets `self.failed = False`; before: 1, after: 0 (the fix is the comment: 'raised or did not read back')",
   null="NULL=1 (switch reads back the commanded state): 0",fix="comment: 'True while the most recent write raised or did not read back, and to which switch'",sev='low',cls='bug'),
 'entity':dict(units=[('9924bfabcb',1)],crit='C1',
   claim="C1: entity.py's module docstring says 'Nothing here imports from the package, so the core never imports the surface layer'; the module imports .const, .payload and .thermal_model at run time (and .coordinator under TYPE_CHECKING).",
   evidence=[PK+'entity.py:14-15',PK+'entity.py:28-30'],
   harness='python3 '+SP+'/c1work/h_entity.py',metric="module-level relative imports in entity.py while its docstring says nothing here imports from the package (0 when the sentence is gone)",
   pert="in a copy, the sentence reads 'Nothing here imports a platform module, ...'; before: 3, after: 0",null="NULL=1 (button.py, no such claim): 0",
   fix="reword to what is true (no platform module is imported; the coordinator only under TYPE_CHECKING)",sev='low',cls='bug',
   extra_c3=[('a830251007','device_info: "Return device info." restates the property')]),
 'external_heat':dict(units=[('44e62db1a2',1)],crit='C1',
   claim="C1: the module docstring says 'activation needs several consecutive confirmations, while release is quicker'; ExternalHeatConfig defaults confirm_samples=2 and release_samples=2 and the coordinator's config overrides neither, so release takes as many observations as activation.",
   evidence=[PK+'external_heat.py:17-22',PK+'external_heat.py:117-120','custom_components/heatpump_optimizer/coordinator.py:5114-5122'],
   harness=H+'h_external_heat.py',metric="1 when release (flat tank) takes at least as many observations as activation (tank rising 5 K/h, pump idle) on the default config, else 0",
   pert="in a copy, release_samples default 2 -> 1; before: 1, after: 0",null="NULL=1 (activation needs at least two observations, 'several'): 0",
   fix="reword ('release needs as many, and a decay window fades it') or lower release_samples",sev='low',cls='bug'),
 'freq_control':dict(units=[('17adc5c44a',193)],crit='C1',
   claim="C1: FrequencyMap.recommend's docstring says 'Above every evidenced bucket's reach the answer is the highest evidenced frequency (run flat out)'; the code returns round(hz_max), the entity's own maximum, and its inline comment says 'not the highest evidenced mid'.",
   evidence=[PK+'freq_control.py:195-199',PK+'freq_control.py:210-217'],
   harness=H+'h_freq_control.py',metric="1 when the docstring names the highest evidenced frequency and recommend() above reach returns something else, else 0",
   pert="in a copy, docstring 'the highest evidenced frequency' -> 'the entity's own maximum'; before: 1, after: 0",
   null="NULL=1 (target inside reach: lowest evidenced mid, as documented): 0",fix="docstring: 'the entity's own maximum (run flat out)'",sev='low',cls='bug'),
}
out=[]; n=0
files=['debugger','defrost','device_prefill','dhw_draws','dhw_learning','dhw_planner','dhw_schedule','dhw_start','diagnostics','disinfection','draw_range','drift','duty_switch','early_cutoff','entity','external_heat','fabric_learning','flow_lift','flow_meter','freq_control']
for f in files:
    n+=1
    l5=c5part(f)
    c5txt=("; C5 (no sentence over 40 words) also fails in units "+', '.join(f"{u} (line {l})" for u,l in l5)+f" ({len([1 for _ in open(SP+'/c1work/c5.tsv') if _.startswith(PK+f+'.py#')])} sentences)") if l5 else ''
    if f in C1:
        d=C1[f]
        c3txt=''.join(f"; C3 (restatement) unit {u}: {why}" for u,why in d.get('extra_c3',[]))
        units=', '.join(f"{u} (line {l})" for u,l in d['units'])
        rec=dict(id=f"D5-k3-c1-{n}",dimension='D5',
          claim=f"[{PK}{f}.py] units {units}: "+d['claim']+c3txt+c5txt,
          evidence=d['evidence']+[f"{PK}{f}.py:{l}" for _,l in l5],
          harness=d['harness'],metric=d['metric'],perturbation=d['pert'],null_control=d['null'],
          severity=d['sev'],owning_seam=PK+f+'.py',fix=d['fix']+('; split the listed over-long sentences' if l5 else ''),
          criterion='C1',**{'class':d['cls']})
    else:
        b,a=runs[f]
        c3=''
        if f=='diagnostics':
            c3="; C3 (restatement) unit 7f791f19df (line 459): 'Return diagnostics for a config entry.' restates async_get_config_entry_diagnostics"
        rec=dict(id=f"D5-k3-c1-{n}",dimension='D5',
          claim=f"[{PK}{f}.py] C5 ('No sentence over 40 words') fails: "+c5txt.split('also fails in ',1)[1]+c3,
          evidence=[f"{PK}{f}.py:{l}" for _,l in l5],
          harness='python3 '+SP+'/c1work/h_c5.py '+PK+f+'.py',
          metric="sentences over 40 words in the file's D5 comment units (text_ledger units, paragraphs and bullet items split, then text_ledger.sentences)",
          perturbation=f"split the file's shortest over-long sentence at its middle word in a copy (python3 {SP}/c1work/perturb_c5.py {PK}{f}.py {SP}/tmp-c1/c5_{f}.py, then the harness on the copy); before: {b}, after: {a}",
          null_control="the same harness on custom_components/heatpump_optimizer/cop_law.py (31 units, no sentence over 40 words): 0",
          severity='low',owning_seam=PK+f+'.py',fix="split each listed sentence at its clause boundaries",
          criterion='C5',**{'class':'hygiene'})
    out.append(rec)
with open(SP+'/out/c1_findings.jsonl','w') as fh:
    for r in out: fh.write(json.dumps(r)+'\n')
print(len(out))
