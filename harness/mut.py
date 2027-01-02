import subprocess,os,re,shutil
F='custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js'
src=open(F).read()
M=[
("own > to >=","Number(row[field]) > CHANNEL_ACTIVE_KW","Number(row[field]) >= CHANNEL_ACTIVE_KW",0),
("own limit 0.1","Number(row[field]) > CHANNEL_ACTIVE_KW","Number(row[field]) > RUNNING_KW",0),
("sum dropped","\n  && (Number(row.space_power) || 0) + (Number(row.dhw_power) || 0) > RUNNING_KW","",0),
("sum >=","(Number(row.dhw_power) || 0) > RUNNING_KW","(Number(row.dhw_power) || 0) >= RUNNING_KW",0),
("sum without hot water"," + (Number(row.dhw_power) || 0) > RUNNING_KW"," > RUNNING_KW",0),
("draft reads own only","this.host.plan.stepsOf(spec.channel), spec.field, PLAN_STEP_MS","this.host.plan.forecastOf(spec.channel), spec.field, PLAN_STEP_MS",0),
("cost reads own only","const forecast = this.host.plan.stepsOf(spec.channel)","const forecast = this.host.plan.forecastOf(spec.channel)",0),
("tooltip space own only",'space: plan.stepsOf("space")','space: plan.forecastOf("space")',0),
("tooltip dhw own only",'dhw: plan.stepsOf("dhw")','dhw: plan.forecastOf("dhw")',0),
("typical power over all steps","      .filter((p) => channelHeats(p, field))\n","",0),
("band limit 0.1","if (p.v > CHANNEL_ACTIVE_KW && sv !== undefined && sv > CHANNEL_ACTIVE_KW)","if (p.v > RUNNING_KW && sv !== undefined && sv > RUNNING_KW)",0),
("shared tooltip limit 0.1, space","!(spaceRow.value > CHANNEL_ACTIVE_KW)","!(spaceRow.value > RUNNING_KW)",0),
("shared tooltip limit 0.1, dhw","!(dhwRow.value > CHANNEL_ACTIVE_KW)","!(dhwRow.value > RUNNING_KW)",0),
("why: step always idle","if (i < 0 || channelHeats(fc[i], row.field)) continue;","if (i < 0) continue;",0),
("why: runs by own draw 0.1","const running = (k) => channelHeats(fc[k], `${ch}_power`)","const running = (k) => Number(fc[k][`${ch}_power`]) > RUNNING_KW",0),
("shared kW by other rule","fmtReading(spaceRow.value + dhwRow.value)","fmtNum(spaceRow.value + dhwRow.value, 2)",0),
]
for name,a,b,_ in M:
    assert src.count(a)==1,(name,src.count(a))
    open(F,'w').write(src.replace(a,b))
    r=subprocess.run(['node','tests/zz_probe.mjs'],capture_output=True,text=True)
    bad=[l[:110] for l in (r.stdout+r.stderr).split('\n') if 'FAIL' in l and ' P' not in l[:12]]
    print('KILLED  ' if bad else 'SURVIVED',name,'|',len(bad),bad[:1],'' if 'fails' in r.stdout else r.stderr[-200:])
open(F,'w').write(src)
