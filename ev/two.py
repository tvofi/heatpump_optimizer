import sys,os
p=sys.argv[1]+"/custom_components/heatpump_optimizer/sensor.py"; s=open(p).read()
A=('(_as_str(self.coordinator.data.get("mode")) or None)','(_as_str(self.coordinator.data.get("mode")) or "unknown")')
B=('.get("current_action", {})).get("mode")) or None)','.get("current_action", {})).get("mode")) or "unknown")')
for k,(a,b) in {"mode":A,"action":B}.items():
    if k in sys.argv[2:]: assert s.count(a)==1,k; s=s.replace(a,b)
open(p,"w").write(s)
