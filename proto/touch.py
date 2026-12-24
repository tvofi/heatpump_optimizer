"""Which functions of coordinator.py a head changes, against its merge base with fb6a588c: touch.py <repo> <label:sha> ..."""
import ast,re,subprocess,sys
R=sys.argv[1]; F='custom_components/heatpump_optimizer/coordinator.py'
def g(*a): return subprocess.run(['git','-C',R,*a],capture_output=True,text=True).stdout
PART={**dict.fromkeys(['_dhw_confidence_band','_build_plan_views','_apply_result_payload','_apply_unsolved_payload','_plain_types','_build_data_dict'],'P1'),
 **dict.fromkeys(['SolveRecord','_solve_hubs','_solve_record','_floor_widening','_tariff_fields','_band_fields','_solve_band','_capacity_caps','_whatif_solve','_capture_whatif'],'P2'),
 **dict.fromkeys(['CoordinatorContext','_publish_params','_hub','_ctx_of','_thermal_param_changes','_with_quiet_keys','publish','publish_config'],'P3'),
 **dict.fromkeys(['async_run_optimization','_cut_action','_overlay_boost','_actuate_plan','_apply_action','_async_step_tail','_cycle_on','_write_supply','_note_solve_failure','_warm_seeded','_record_manual_release','adopt_action','async_apply_held','_plan_age_minutes','_plan_is_stale','_async_update_data','_command_frequency','_command_valve_target','async_publish_ecl110_command','async_publish_current_action','_async_drive_pumps','_run_system_identification'],'P4')}
for a in sys.argv[2:]:
    l,s=a.split(':'); mb=g('merge-base',s,'fb6a588c').strip(); t=ast.parse(g('show',f'{s}:{F}')); hit=set()
    if mb==g('rev-parse',s).strip(): print(l,'contained in fb6a588c'); continue
    spans=[(n.lineno,n.end_lineno,n.name) for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
    for m in re.finditer(r'^@@ -\S+ \+(\d+)(?:,(\d+))?',g('diff','-U0',mb,s,'--',F),re.M):
        x=int(m[1]); y=x+max(int(m[2] or 1),1)-1
        for ln in range(x,y+1):
            c=[q for q in spans if q[0]<=ln<=q[1]]
            if c: hit.add(min(c,key=lambda q:q[1]-q[0])[2])
    print(l,s[:8],'base',mb[:8],len(hit),'| moved:',sorted((PART[h],h) for h in hit if h in PART),'| other:',sorted(h for h in hit if h not in PART)[:40])
