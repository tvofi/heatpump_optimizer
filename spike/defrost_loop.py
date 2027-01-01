"""One seed of the finder's frost loop: the scale after 600 cycles (true 1.0), by who refuses a defrost interval.
Arms: as delivered; --interval-defrost refuses any interval that held one; --never folds them all. Args: plan seed."""
import sys; sys.path.insert(0,'dev/audit/rounds/round13/D7/s2')
import m3_learner_freeze as M
M.watch()
if '--interval-defrost' in sys.argv: M.interval_defrost()
if '--never' in sys.argv:
    real=M.C._freeze_facts
    M.C._freeze_facts=lambda co,since=None: M.replace(real(co,since),defrosting=False)
plan=None if sys.argv[1]=='none' else sys.argv[1]; s=int(sys.argv[2]); g=M.loop(600,plan,seed=s); print('LOOP',' '.join(sys.argv[1:]),round(g[0],4),g[1],g[2])
