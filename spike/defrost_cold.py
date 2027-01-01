"""As defrost_loop.py at -12 C, below the frosting band: args seed arm(as|refuse|never)."""
import sys; sys.path.insert(0,'dev/audit/rounds/round13/D7/s2')
import m3_learner_freeze as M
k,arm=int(sys.argv[1]),sys.argv[2]
if arm=='refuse': M.interval_defrost()
if arm=='never':
    real=M.C._freeze_facts; M.C._freeze_facts=lambda co,since=None: M.replace(real(co,since),defrosting=False)
M.watch(); g=M.loop(600,'any',share=.3,seed=k,out=-12.0); print('COLD',arm,k,round(g[0],4),g[1],g[2])
