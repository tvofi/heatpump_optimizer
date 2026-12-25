# D2 probe: the same vacuous check planted in a tools/ file outside tools/replay, and in tools/replay
import pathlib,shutil,subprocess,sys,tempfile
src=sys.argv[1]
snip='def probe(doc):\n    bad = [x for x in (doc.get("checks") or []) if x]\n    return "PASS" if not bad else "FAIL"\n'
for where in (None,'tools/plan/zz_probe.py','tools/audit/seat/zz_probe.py','tools/replay/zz_probe.py'):
    with tempfile.TemporaryDirectory() as d:
        for p in('custom_components','tools','tests'): shutil.copytree(f'{src}/{p}',f'{d}/{p}')
        if where: pathlib.Path(d,where).write_text(snip)
        r=subprocess.run([sys.executable,'tools/audit/classes/n_silent_zero.py'],cwd=d,capture_output=True,text=True)
        o=r.stdout+r.stderr; print(where,'rc',r.returncode,'probe named',o.count('zz_probe'),'|',o.strip().split('\n')[-1][:160])
