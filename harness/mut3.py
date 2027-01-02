import sys
F='custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js'
s=open(F).read()
R={'A':[("missing, READER.key, isDarkMode","missing, isDarkMode"),('{ n: fmtTemp(Number(payload.manual_setpoint)) }','{ n: String(payload.manual_setpoint) }')],
'B':[("if (p.v > CHANNEL_ACTIVE_KW && sv !== undefined && sv > CHANNEL_ACTIVE_KW)","if (p.v > RUNNING_KW && sv !== undefined && sv > RUNNING_KW)"),('dhw: plan.stepsOf("dhw")','dhw: plan.forecastOf("dhw")'),("const running = (k) => channelHeats(fc[k], `${ch}_power`)","const running = (k) => Number(fc[k][`${ch}_power`]) > RUNNING_KW")]}[sys.argv[1]]
for a,b in R:
    assert s.count(a)==1,a; s=s.replace(a,b)
open(F,'w').write(s)
