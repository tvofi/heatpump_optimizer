import subprocess,sys,re,os
P="custom_components/heatpump_optimizer/"
M=[("off window does not reset the clock","cold_watch.py","or not heat_allowed:","or False:"),
("a silence does not break the spell","cold_watch.py","was.since is not None and measured(was, now) and","was.since is not None and"),
("the alarm clears only at the hold line","cold_watch.py","room_c < floor - CLEAR_K, gained)","room_c < floor - BELOW_K, gained)"),
("a future stamp counts","cold_watch.py","if timedelta(0) <= now - s[0] <= span","if now - s[0] <= span"),
("a stored floor is not in force until now","cold_watch.py","*((now, c) for _, c in floors[-1:])","*floors[-1:]"),
("room list held to the first zone's floor","pump_schedule.py","own.get(room.entity_id, first) for room","first for room"),
("unheated rooms count","pump_schedule.py","if room.entity_id not in unheated_rooms(params.zone_groups)]","]"),
("house_cold silences nothing below","messages.py","and k not in explained and","and"),
("log rows are sent","messages.py",'row_of(k).urgency != "log" and k not in explained',"k not in explained"),
("an ignored notice is told","issues.py","found.active and found.dismissed_version is None and","found.active and"),
("act_now is a warning in Repairs","issues.py",'ir.IssueSeverity.ERROR if row.urgency == "act_now" else ir.IssueSeverity.WARNING',"ir.IssueSeverity.WARNING"),
("a reader is not remembered","notifier.py","self._read[reader] = until","pass"),
("an event ends before its detector spoke","notifier.py",'messages.row_of(oid).kind == "notice" or prefix in answered',"True"),
("the cold repeats without a measurement","notifier.py","(ISSUE_HOUSE_COLD,) if cold_watch.measured(self._cold, now) else ()","(ISSUE_HOUSE_COLD,)"),
("an update announces what stood","notifier.py","(*known, ISSUE_COLD_UNWATCHED)","(ISSUE_COLD_UNWATCHED,)"),
("a stored alarm is not shown before a reading","notifier.py","if self._cold.standing:  # before","if False:  # before"),
("act_now is given to a morning reader too","notifier.py",'messages.urgency_of(oid, told.times) != "act_now" and',""),
("mode off keeps the alarm","coordinator.py","return None if self._mode == MODE_OFF else pump_schedule.measured","return pump_schedule.measured"),
("a held value counts as a reading","coordinator.py","ctx._current_state.room_temperature if self._reading_ok(CONF_INDOOR_TEMP_ENTITY) else None","ctx._current_state.room_temperature"),
]
def run():
    e={**os.environ,"HASTUB_TZ":"Europe/Stockholm","PYTHONPATH":"tests/hastub"}
    r=subprocess.run([sys.executable,"tests/_slice_mp.py"],capture_output=True,text=True,env=e,timeout=60)
    f=[l.strip()[5:120] for l in r.stdout.splitlines() if l.startswith("  FAIL")]
    return f,(r.stderr.strip().splitlines() or [""])[-1] if "Traceback" in r.stderr else ""
base,_=run(); print("base fails",len(base))
k,n=map(int,(sys.argv[1] if len(sys.argv)>1 else "0/1").split("/"))
for name,f,a,b in M[k::n]:
    s=open(P+f).read(); c=s.count(a)
    if c!=1: print("SITE?",c,name); continue
    open(P+f,"w").write(s.replace(a,b))
    try: fails,err=run()
    except subprocess.TimeoutExpired: fails,err=["timeout"],""
    finally: open(P+f,"w").write(s)
    new=[x for x in fails if x not in base]
    print("KILLED " if new or err else "SURVIVES",name,"|",(new or [err])[0][:110],flush=True)
