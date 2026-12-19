import json, collections
SP='/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad'
WT=SP+'/wt'; PK='custom_components/heatpump_optimizer/'
ids=[l.split('\t') for l in open(f'{SP}/chunks/c1_units.tsv')]
c5=collections.defaultdict(list)
for l in open(f'{SP}/c1work/c5.tsv'):
    u,line,n,s=l.rstrip('\n').split('\t',3); c5[u].append(int(n))
C1={
 PK+'debugger.py#509fdf195e':'_attempts docstring "each cut deeper than the one before": the order restores thinned snapshots for the next window and the trace for the replay-less stage',
 PK+'device_prefill.py#8c1fc4c184':'_table_sources "role -> the platform whose table resolved it": credits any present tabled platform whose table names the role, last in sorted order, even one whose signature failed',
 PK+'dhw_planner.py#5ee9f7a75e':'DhwPlan "The 14 keys": the dataclass has 13 fields',
 PK+'dhw_schedule.py#ef01a07f5f':'format_day_selector "or \\"\\" for all seven": returns "daily"',
 PK+'disinfection.py#7fb24629cc':'`failed` "True while the most recent write attempt raised": also set on a write that returned but did not read back',
 PK+'entity.py#9924bfabcb':'"Nothing here imports from the package": imports .const, .payload, .thermal_model at run time',
 PK+'external_heat.py#44e62db1a2':'"release is quicker" than activation: confirm_samples and release_samples are both 2',
 PK+'freq_control.py#17adc5c44a':'recommend "the answer is the highest evidenced frequency": returns the entity maximum hz_max (inline comment says so)',
}
C3={
 PK+'entity.py#a830251007':'"Return device info." restates device_info',
 PK+'diagnostics.py#7f791f19df':'"Return diagnostics for a config entry." restates async_get_config_entry_diagnostics',
 PK+'dhw_schedule.py#5cb5026f6d':'restates is_valid_spec and its try/parse body',
 PK+'dhw_schedule.py#207604dd4a':'restates hour_in_windows',
}
with open(f'{SP}/out/c1_ledger.tsv','w') as f:
    for u,line,kind,text in ids:
        v=[];note=[]
        if u in C1: v.append('C1'); note.append(C1[u])
        if u in C3: v.append('C3'); note.append(C3[u])
        if u in c5: v.append('C5'); note.append('sentence(s) of '+','.join(map(str,c5[u]))+' words (>40)')
        verdict='fail:'+'+'.join(v) if v else 'ok'
        f.write(f"{u}\t{verdict}\t{'; '.join(note) if note else 'checked against code; C2 names resolve'}\n")
json.dump({'C1':C1,'C3':C3,'c5':{k:v for k,v in c5.items()}},open(f'{SP}/c1work/fails.json','w'))
print(len(ids))
