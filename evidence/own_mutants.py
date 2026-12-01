import sys,subprocess,os,tempfile
H="a50853997451d11cb45a0a7c6f556b1c683a5cc4"
M={
"m1_dedup_reads_send":("heat_curve.py",'float(displace_int) == reported == command.get("displace")','float(displace_int) == reported'),
"m2_publish_true_on_hold":("heat_curve.py","        return False\n    await off_restore","        return True\n    await off_restore"),
"m3_record_unconditional":("coordinator.py","        ):\n            self._ecl110_last_payload = legacy_payload","        ) or True:\n            self._ecl110_last_payload = legacy_payload"),
"m4_pump_on_dropped":("heat_curve.py",' and command.get("heat_pump_on") == bool(heat_pump_on)',''),
"m5_never_dedup":("heat_curve.py",'    command = last.get("command", {})\n    return ','    command = last.get("command", {})\n    return False and '),
"m0_baseline":None,
}
name=sys.argv[1]; d=tempfile.mkdtemp(dir=sys.argv[2])
subprocess.run(f"git archive {H} | tar -x -C {d}",shell=True,check=True)
if M[name]:
    f,a,b=M[name]; p=os.path.join(d,"custom_components/heatpump_optimizer",f); t=open(p).read()
    assert t.count(a)==1,(name,t.count(a)); open(p,"w").write(t.replace(a,b))
r=subprocess.run([sys.executable,os.environ.get("DRV","tests/features_plan.py")],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True)
fails=[l for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
print(name,"exit",r.returncode,"KILLED" if r.returncode else "SURVIVED"); print("\n".join(fails[:5])); print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:])
