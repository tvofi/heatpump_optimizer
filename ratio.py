import sys,os,statistics as st
root=sys.argv[1]
for p in ('custom_components','tests/hastub','tests'): sys.path.insert(0,os.path.join(root,p))
os.chdir(root); import stress
stress.reference_solve(); out={}
combos={c['label']:c for c in stress.sweep_combinations()}
for L in ('winter/tariff+cycle','winter/tariff+pv+cycle'):
    c=dict(combos[L]); c.pop('label'); v=[]
    for _ in range(3):
        a=[stress.reference_solve()[1] for _ in range(3)]; w=stress.build_case(**c); a+=[stress.reference_solve()[1] for _ in range(2)]
        v.append(w['solve_cpu_ms']/st.median(a)); share=w['solve_thread_ms']/w['solve_cpu_ms']
    print(os.path.basename(root),L,'ratio',[round(x,1) for x in v],'median %.1f'%st.median(v),'evals',w['solver_evals'],'this thread %.2f'%share)
