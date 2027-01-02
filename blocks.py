"""Per head: which top-level functions of the coordinator's worker block differ from main's. usage: blocks.py REPO ref..."""
import ast,subprocess,sys
repo=sys.argv[1]; refs=sys.argv[2:]
P='custom_components/heatpump_optimizer/coordinator.py'
NAMES='''_worker_env _ensure_worker _shutdown_process_pool async_register_worker_shutdown _run_in_process _await_process _await_off_loop _sysid_step_off_loop _recovery_off_loop _with_sensor_advisor _note_worker_fallback _clear_worker_fallback _await_optimize _run_what_if _publish_uncycled _note_solve_failure _best_effort_cycle_step _warn_unless_stopping _raise_update_failed _raise_auth_failed _fail_update_held'''.split()
def src(ref): return subprocess.run(['git','-C',repo,'show',f'{ref}:{P}'],capture_output=True,text=True,check=True).stdout
def table(s):
    t=ast.parse(s); L=s.splitlines(); out={}
    for n in t.body:
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            a=min([n.lineno]+[d.lineno for d in n.decorator_list]); out[n.name]='\n'.join(L[a-1:n.end_lineno])
    return out
base=table(src(refs[0]))
for r in refs[1:]:
    t=table(src(r)); ch=[n for n in NAMES if t.get(n)!=base.get(n)]
    gone=sorted(set(base)-set(t)); new=sorted(set(t)-set(base))
    print(r.split('/')[-1],'worker-block changed:',ch or '-',' | module-level gone:',len(gone),' new:',len(new))
    if gone: print('    gone:',' '.join(gone)[:700])
    if new: print('    new:',' '.join(new)[:500])
