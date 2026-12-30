"""notice.py <tree>: what an ended cycle is told as, when the store maximum rather than the pump stopped it; next to the same shortfall from an entered pump outlet limit"""
import sys,os
os.chdir(sys.argv[1]); sys.path[:0]=['tests/hastub','tests','custom_components']
from heatpump_optimizer import running_cycle as rc
for label,peak,outlet,cause in(('store max 55, tank stands still',55.,None,'stopped'),('store max 55, demand ends',55.,None,'moved'),('pump outlet 55 (entered)',55.,55.,'stopped')):
    v=rc.judge(peak=peak,target=60.,why=None,cause=cause,unhonoured=False,probe=True,pending=False,attempt_peak=None,margin_k=.5,outlet_limit_c=outlet)
    print(label,'-> notice',v.notice,'waits a whole interval',v.stalled)
