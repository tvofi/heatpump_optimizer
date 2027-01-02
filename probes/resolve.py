import re,sys
d=sys.argv[1]; C=d+"/custom_components/heatpump_optimizer/"
pat=re.compile(r"^<<<<<<< [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n",re.S|re.M)
def go(p,f):
    s=open(p).read(); n=len(pat.findall(s)); open(p,"w").write(pat.sub(lambda m:f(m[1],m[2]),s)); print(p.split("/")[-1],n)
go(C+"accuracy.py",lambda a,b:b.replace("import is_sunlit_interval, probe_install","import InstallCapability, is_sunlit_interval, probe_install"))
go(C+"thermal_learning.py",lambda a,b:a.replace("    MeasuredCop, utc_elapsed_seconds,\n","    MeasuredCop,\n"))
go(d+"/tests/features_model.py",lambda a,b:a+b)
go(C+"coordinator.py",lambda a,b:b.split("        # The replay multiplies")[0]+a.split("            return None\n",1)[1])
