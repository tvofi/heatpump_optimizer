import subprocess,sys,os,concurrent.futures as cf,shutil
H=os.path.expanduser("~"); P="custom_components/heatpump_optimizer/"
M=[("asked ignored",P+"optimizer.py","result.sure = not inputs.asked or self._sure","result.sure = self._sure"),
("still share 3 %",P+"plan_in_hand.py","STILL_SHARE, STILL_K = 0.02, 0.1","STILL_SHARE, STILL_K = 0.03, 0.1"),
("still room 0.15",P+"plan_in_hand.py","STILL_SHARE, STILL_K = 0.02, 0.1","STILL_SHARE, STILL_K = 0.02, 0.15"),
("apart 5 %",P+"plan_in_hand.py","NEAR_SCORE, APART_SHARE = 0.03, 0.025","NEAR_SCORE, APART_SHARE = 0.03, 0.05"),
("near 2 %",P+"plan_in_hand.py","NEAR_SCORE, APART_SHARE = 0.03, 0.025","NEAR_SCORE, APART_SHARE = 0.02, 0.025"),
("met 0.2",P+"plan_in_hand.py","MET_K = 0.1","MET_K = 0.2"),
("end filled from one day only",P+"plan_in_hand.py","day * -(-past // day)","day * np.minimum(past, 1)"),
("half covered is enough",P+"plan_in_hand.py","2 * covered <= n_steps","2 * covered < n_steps"),
("source allowed",P+"optimizer.py","return source is None and not (","return not ("),
("dropped allowed",P+"optimizer.py","_failed(result.status) or meter.dropped)","_failed(result.status))"),
("quick tries the hold",P+"optimizer.py","if quick is None and space_pins is None and dhw_pins is None:","if space_pins is None and dhw_pins is None:"),
("quick runs both arms",P+"optimizer.py","both_arm=_BOTH if quick is None else _OPERAND","both_arm=_BOTH"),
("quick paces",P+"solve_gate.py","if result.sure is None:","if True:"),
("repair from every start",P+"optimizer.py","power_caps),), few=True)","power_caps),), few=False)"),
("repair start uncut",P+"optimizer.py","again = solve((np.minimum(np.asarray(result.power_schedule, dtype=float), power_caps),)","again = solve((np.asarray(result.power_schedule, dtype=float),)"),
("share one half",P+"work.py","QUICK_SHARE = 0.4","QUICK_SHARE = 0.5"),
("a tile solves",P+"coordinator.py","if base is not None and not steady:","if part.paced and not steady:"),
("with hot water every start",P+"optimizer.py","bounds, lambda rows: objective_batch(rows, dhw_plan), h.few_starts)","bounds, lambda rows: objective_batch(rows, dhw_plan), False)"),
("space only every start",P+"optimizer.py","starts_of(h.extra_starts, starts, bounds, objective_batch, h.few_starts)","starts_of(h.extra_starts, starts, bounds, objective_batch, False)"),
("quick branches",P+"optimizer.py","branch=branch and not quick","branch=branch"),
("plan not cut",P+"optimizer.py","in_hand = inputs.plan and inputs.plan.at(start_time, n_steps, dt)","in_hand = inputs.plan"),
("searches of first only",P+"optimizer.py","work.current().searches.append(","work.current().searches or work.current().searches.append("),
("whatif hands no plan",P+"coordinator.py","replace(inputs, plan=PlanInHand.of(result, params))","inputs"),
]
def one(i):
    name,f,a,b=M[i]; w=f"{H}/mut{i%4}"; 
    s=open(f"{w}/{f}").read(); assert s.count(a)==1,(name,s.count(a))
    open(f"{w}/{f}","w").write(s.replace(a,b))
    r=subprocess.run([sys.executable,f"{H}/h/sec.py",w,"o"],capture_output=True,text=True).stdout
    open(f"{w}/{f}","w").write(s); l=r.strip().split("\n")
    return f"{'KILLED  ' if 'red 0' not in l[0] else 'SURVIVES'} {name} :: {l[1][:120] if len(l)>1 else l[0]}"
def lane(k): return [one(i) for i in range(len(M)) if i%4==k]
with cf.ThreadPoolExecutor(4) as p:
    for x in p.map(lane,range(4)): print("\n".join(x),flush=True)
