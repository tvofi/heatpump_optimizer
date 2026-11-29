import subprocess,sys,pathlib
wt=pathlib.Path(sys.argv[1]); F="custom_components/heatpump_optimizer/"
M=[("null-comment","fault_log.py","def _iso(seconds: int) -> str:","# null control\ndef _iso(seconds: int) -> str:"),
("M1 ended-no-ending","fault_log.py","            rec.ending = hass.async_create_task(_save(rec))","            hass.async_create_task(_save(rec))"),
("M2 no-await-old-ending","fault_log.py","        await old.ending  # the previous","        pass  # the previous"),
("M3 late-dropped","fault_log.py","        log.episodes.append([start_s, end_s, was, late])","        log.episodes.append([start_s, end_s, was, False])"),
("M4 release-not-closed","fault_log.py","    rec.closed = True\n","    pass\n"),
("M5 ring-unbounded","fault_log.py","            del log.episodes[0]\n","            pass\n"),
("M6 save-window-off","fault_log.py","    if wait <= 0:","    if True:"),
("M7 ended-not-registered","fault_log.py","    entry.async_on_unload(_ended)","    pass"),
]
for name,f,old,new in M:
    p=wt/F/f; t=p.read_text(); assert t.count(old)==1,(name,t.count(old))
    p.write_text(t.replace(old,new))
    try:
        r=subprocess.run([sys.executable,"tests/features_surface.py"],cwd=wt,env={"PYTHONPATH":"tests/hastub","PATH":"/opt/hpo/venv-ci/bin:/usr/bin:/bin"},capture_output=True,text=True,timeout=200)
        out=(r.stdout+r.stderr).strip().splitlines()
        fails=[l for l in out if l.lstrip().startswith("FAIL")]
        print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} | {out[-1] if out else ''} | first FAIL: {fails[0][:160] if fails else '-'}")
    finally:
        p.write_text(t)
