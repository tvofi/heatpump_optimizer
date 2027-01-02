import subprocess,sys,os,re,shutil
T='~/w/mut'; O='custom_components/heatpump_optimizer/optimizer.py'; A='custom_components/heatpump_optimizer/tariff.py'; W='custom_components/heatpump_optimizer/whatif.py'; S='custom_components/heatpump_optimizer/slot_drivers.py'; Y='custom_components/heatpump_optimizer/sensor.py'; E='custom_components/heatpump_optimizer/emitter_learning.py'
M=[("F8 ends dropped where peaks tie",O,"opt.config.start_price > 0 or _peaks_can_tie(opt) else res.x","opt.config.start_price > 0 else res.x",1),
("F8 what-if reference without hour",W,"h.comfort_targets, step_hours=h.step_hours)","h.comfort_targets)",1),
("F8 reference_day second pass without hour",O,"comfort, start=settled, step_hours=hours)","comfort, start=settled)",1),
("failed solve scores -inf",O,"objective_value=math.inf, avail=avail)","objective_value=-math.inf, avail=avail)",1),
("solve drops its stop share",O,"objective_value=float(shipped[1](power, dhw_plan)), avail=shipped[3])","objective_value=float(shipped[1](power, dhw_plan)), avail=None)",1),
("requirement lost on result",O,"_dhw_requirement=plan.requirement,","_dhw_requirement=None,",1),
("arms ranked without breach",O,"_ranked_dhw_breach_cost=plan.dhw_breach_cost,","_ranked_dhw_breach_cost=0.0,",1),
("served space descends on the true pair",O,"_lbfgsb_run(*_descent_pair(opt, *scope[1:3]), served","_lbfgsb_run(scope[1], scope[2], served",1),
("batch walk forgets the hour",O,"dt_hours=dt, valve_targets=h.valve_targets, step_hours=h.step_hours, **how)","dt_hours=dt, valve_targets=h.valve_targets, **how)",1),
("batch walk forgets valve targets",O,"dt_hours=dt, valve_targets=h.valve_targets, step_hours=h.step_hours, **how)","dt_hours=dt, step_hours=h.step_hours, **how)",1),
("tie gap to the third window",A,"_tie_blend(s[:, -1] - s[:, -2])","_tie_blend(s[:, -1] - s[:, -3])",1),
("day peak is the mean",A,"[np.max(run) for run in","[np.mean(run) for run in",1),
("zones in the wrong order",O,'["upper", "lower"] if p.two_floors','["lower", "upper"] if p.two_floors',1),
("zone rests one step late",S,"np.concatenate([owed[:, :1], owed], axis=1)","np.concatenate([owed, owed[:, -1:]], axis=1)",1),
("sensor: dhw priced without dhw",Y,"* 30.0 if dhw_enabled_from_config(config) else 0.0,","* 30.0,",1),
("sample: loss lost",E,"tank_loss_kw=float(buffer_loss_kw(params, tank_c)) if tank_c is not None else 0.0,","tank_loss_kw=0.0,",1),
("zone walk of the shipped levels",O,"ref.walk_of(shipped.heat, optimal_dhw)","ref.walk_of(shipped.space, optimal_dhw)",1)]
def run(c):
    try: d=subprocess.run([sys.executable]+c,capture_output=True,text=True,timeout=230)
    except subprocess.TimeoutExpired: return "TIMEOUT"
    o=d.stdout+d.stderr; l=[x for x in o.splitlines() if x.startswith(("PINS","SECTION"))]
    return (l[0][-60:] if l else "raised "+o.strip().splitlines()[-1][:120])+" "+str([x.strip()[:90] for x in o.splitlines() if re.match(r"\s*FAIL",x)][:3])
k,of=int(sys.argv[1]),int(sys.argv[2])
if of>1:
    T=f'~/w/mut{k}'
for name,f,a,b,n in [("as is",O,"","",0)]*(k==0)+M[k::of]:
    p=f'{T}/{f}'; s=open(p).read()
    if name!="as is":
        if s.count(a)!=n: print("NOT APPLIED",name,s.count(a),flush=True); continue
        open(p,'w').write(s.replace(a,b))
    try: print(name,"| pins |",run(['~/p/prev/pins.py',T]),"| section |",run(['~/p/prev/section.py',T,'features_plan','R13-SEAM-SOLVE-RECORD']),flush=True)
    finally: open(p,'w').write(s)
