import subprocess,sys,os
P="custom_components/heatpump_optimizer/"
M=[("held value feeds the alarm","coordinator.py","ctx._current_state.room_temperature if self._reading_ok(CONF_INDOOR_TEMP_ENTITY) else None","ctx._current_state.room_temperature"),
("mode Off keeps the alarm","coordinator.py","return None if self._mode == MODE_OFF else pump_schedule.measured","return pump_schedule.measured"),
("house minimum for the floor in force","coordinator.py","            self.comfort_floors_c(now), rooms.readings_of(self))\n\n    async def _async_peak","            (ctx._opt_config.min_temp,), rooms.readings_of(self))\n\n    async def _async_peak"),
("future stamp counts","cold_watch.py","if timedelta(0) <= now - s[0] <= span","if now - s[0] <= span"),
("warning by the payload floor","notifier.py","held = _held_floor(data, floors_at, when, floor)","held = floor"),
("Economy ignored","notifier.py",'if data.get("mode") == MODE_ECONOMY else held',"if False else held"),
("get_messages open to all","services.py","    async_register_admin_service(\n        hass, DOMAIN, SERVICE_GET_MESSAGES, partial","    hass.services.async_register(\n        DOMAIN, SERVICE_GET_MESSAGES, partial"),
("the last group's floor","notifier.py","floors_at(dt_util.as_local(when))[0]","floors_at(dt_util.as_local(when))[-1]"),
("floors not wired","notifier.py","notifier.take_payload(coordinator.data, coordinator.comfort_floors_c)","notifier.take_payload(coordinator.data)"),
]
def run():
    r=subprocess.run([sys.executable,"tests/_slice_mp.py"],capture_output=True,text=True,env={**os.environ,"PYTHONPATH":"tests/hastub"},timeout=100)
    return [l.strip()[5:110] for l in r.stdout.splitlines() if l.startswith("  FAIL")],(r.stderr.strip().splitlines() or [""])[-1] if "Traceback" in r.stderr else "",r.stdout.count("  ok ")
b=run(); print("base",b,flush=True)
k,n=map(int,sys.argv[1].split("/"))
for name,f,x,y in M[k::n]:
    s=open(P+f).read()
    if s.count(x)!=1: print("SITE?",s.count(x),name); continue
    open(P+f,"w").write(s.replace(x,y))
    try: fails,err,_=run()
    finally: open(P+f,"w").write(s)
    new=[q for q in fails if q not in b[0]]
    print("KILLED  " if new or err and err!=b[1] else "SURVIVES",name,"|",(new or [err])[0],flush=True)
