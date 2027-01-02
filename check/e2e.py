# closing date of the real round 13 roster after 66 h of round 13, own merges as the code counts them / counted whatever their follow-ups
import sys, json, os, copy, datetime as dt
sys.path.insert(0,'tools/plan'); sys.path.insert(0,'tools/audit/seat')
import replan as R
D=json.load(open('tools/plan/durations.json')); ROSTER=sys.argv[1]
ro=json.load(open(ROSTER))
legacy=R.roster_lib.read_legacy('.','dev/programme/rosters/wave-r13-groups.json')
real_ap, real_mw = R.read_approved, R.merged_weight
def ap(t0):
    return lambda repo,n: {**real_ap(repo,n),'start':t0}
def allm(repo,roster,w,a,z):
    r=copy.deepcopy(roster)
    for g in R.groups_of(r).values():
        if g['resume'].get('stage')=='carries-open': g['resume']['stage']='done'
    return real_mw(repo,r,w,a,z)
def go(t0,start,mw):
    R.read_approved=ap(t0); R.merged_weight=mw; s=R._utc(start)
    cap={'doc':{'measured_at':start,'windows':[],'accounts':[{'id':'A','weekly_used_pct':50,'resets_at':'2027-01-06T00:00:00Z'}]},'pauses':[]}
    terms=R.closing_inputs('.',13,ro,D,cap,s)
    def draw(d,p):
        b=lambda c=None:R.build_round_plan(ro,d,{**R.DEFAULT_CAPS},s,'12.0.3','x','x',roster_path='wave-r13-groups.json',round_n=13,legacy=legacy,capacity=c)
        h={**cap,'pauses':p}; return R.apply_capacity(b(R.capacity_run(h,s)),h,b(),None)
    p=R.closing_plan(draw,D,[],terms,s); c=p['closing']
    return c['at'],c['unread'],terms['pace'],[x['hours'] for x in c['parts']]
for t0,start in (('2026-12-31T11:00:00Z','2027-01-02T08:00:00Z'),('2026-12-31T11:00:00Z','2027-01-04T11:00:00Z'),('2026-12-31T11:00:00Z','2027-01-05T11:00:00Z')):
    for n,mw in (('as coded',real_mw),('merged counted',allm)): print(t0[:10],start,n,*go(t0,start,mw),sep=' | ')
