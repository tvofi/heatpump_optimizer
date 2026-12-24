import sys
F={"all":("Object.entries(now).filter(([key, value]) => value !== was[key])","Object.entries(now)"),
"end":("    if (end !== null) draft.dayEnd = end || 24;","    draft.dayEnd = end || 24;"),
"slider":("if (fracEl && ev && ev.currentTarget === fracEl)","if (fracEl)"),
"follow":("    this.follow();\n",""),
"first":("this.host.plan.attr(\"silent_mode_power_fraction\", null) === null\n","false\n"),
"target":("...(\"comfort_temp_day\" in changes && { target_temperature: changes.comfort_temp_day }),",""),
"targetsim":("if (\"comfort_temp_day\" in out) out.target_temp = out.comfort_temp_day;","out.target_temp = this.draft().comfort;")}
a,b=F[sys.argv[1]]; s=open(sys.argv[2]).read(); assert s.count(a)==1,s.count(a); open(sys.argv[2],"w").write(s.replace(a,b))
