"""Mutants of the Home Assistant rules group against its own section of tests/doc_claims.py.

python rules_mutants.py <scratch tree>: each fault goes in, the section runs in a process of its own, the fault comes out.
Needs the packages of tests/requirements-ci.txt. The tree is written to, so give it a scratch one."""
import pathlib, re, subprocess, sys
T=pathlib.Path(sys.argv[1]).resolve(); P=T/"custom_components/heatpump_optimizer"
RUN="import sys; sys.path[:0]=['tests/hastub','tests','custom_components','.']; sys.argv=['tests/doc_claims.py']; import doc_claims as d; d.check_quality_rules(); print('END', d.R.failed if hasattr(d.R,'failed') else '')"
def section():
    o=subprocess.run([sys.executable,"-c",RUN],cwd=T,capture_output=True,text=True,timeout=300); t=o.stdout+o.stderr
    return [x.strip()[:110] for x in t.splitlines() if x.strip().startswith("FAIL")] or [x for x in t.splitlines()[-1:]]
def sub(f,a,b,n=1):
    t=f.read_text(); assert t.count(a)>=1,(f.name,a); f.write_text(t.replace(a,b,n))
def rx(f,a,b):
    t=f.read_text(); t2,n=re.subn(a,b,t,count=1,flags=re.S|re.M); assert n==1,(f.name,a); f.write_text(t2)
M={
 "nothing":lambda: None,
 "services not a callback":lambda: rx(P/"services.py",r"@callback\n(def async_setup_services)",r"\1"),
 "last_reported probed again (debugger)":lambda: rx(P/"debugger.py",r"state\.last_reported",'getattr(state, "last_reported", None)'),
 "last_reported probed again (inputs)":lambda: rx(P/"inputs.py",r"state\.last_reported",'getattr(state, "last_reported", None)'),
 "start_reauth probed again":lambda: rx(P/"coordinator.py",r"if entry is None:(?=[^\n]*\n[^\n]*\n?[^\n]*async_start_reauth|\n\s+return)",'if entry is None or not hasattr(entry, "async_start_reauth"):'),
 "config-flow said done":lambda: rx(P/"quality_scale.yaml",r"(config-flow:)\n\s+status: exempt",r"\1\n    status: done"),
 "polling said done":lambda: rx(P/"quality_scale.yaml",r"(appropriate-polling:)\n\s+status: exempt",r"\1\n    status: done"),
 "unique id said done":lambda: rx(P/"quality_scale.yaml",r"(entity-unique-id:)\n\s+status: exempt",r"\1\n    status: done"),
 "the interval question gone from the form":lambda: sub(P/"config_flow.py","CONF_OPTIMIZATION_INTERVAL","CONF_SOMETHING_ELSE",99),
 "a new range in the manifest":lambda: rx(P/"manifest.json",r'"requirements": \[','"requirements": ["somelib>=1.0", '),
 "a shim of frontend.py's kind, new name":lambda: (P/"frontend.py").write_text((P/"frontend.py").read_text()+'\n\ndef _x(hass):\n    return hasattr(hass.http, "register_static_path")\n'),
}
for name,f in M.items():
    subprocess.run(["git","checkout","-q","--","custom_components"],cwd=T)
    try: f(); print(f"{name:45s}",section()[:3])
    except AssertionError as e: print(f"{name:45s} does not apply {e}")
subprocess.run(["git","checkout","-q","--","custom_components"],cwd=T)
