import shutil, subprocess, sys, pathlib
H = pathlib.Path.home()
src = (H/"m0/dev/audit/harnesses/features_freeze.py").read_text()
M = {
 "M1": ("if seam_sources:\n        plants_tree", "if False:\n        plants_tree"),
 "M2": ("any(ast.dump(n) in texts.get(b, ()) for b in _binds(n))", "any(b in texts for b in _binds(n))"),
 "M3": ("del same[key]\n                changed = True", "pass"),
 "M4": ("return id(binding) in same", "return True"),
 "M5": (" or (origin == (plants_module, 0, name) and name in plants_names)", ""),
 "M6": ("origin in origins.get(name, ()) or ", ""),
 "M7": ('plants_source=plants.read_text() if plants.exists() else ""', 'plants_source=""'),
 "M8": ("reference = [frozen_tree, plants_tree]", "reference = [plants_tree]"),
 "R9": ("_global_reads(node) - _binds(node)", "_global_reads(node)"),
 "R10": ("            local.add(n.arg)", "            pass"),
 "R11": (" and name in plants_names)", ")"),
 "R12": ("return (a.name if a.asname else a.name.split(\".\")[0],)", "return (a.name,)"),
 "R13": ("        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):\n            local.add(n.id)", "        elif False:\n            pass"),
 "R14": ("while changed:", "while False:"),
}
for k,(a,b) in M.items():
    assert src.count(a)==1, (k, src.count(a))
    p = H/"m0/dev/audit/harnesses/features_freeze.py"
    p.write_text(src.replace(a,b))
    r = subprocess.run([sys.executable, "tests/ffz_driver.py"], cwd=H/"m0", capture_output=True, text=True)
    fails = [l[5:60] for l in r.stdout.splitlines() if l.startswith("FAIL")]
    print(k, "exit", r.returncode, "KILLED" if r.returncode else "SURVIVED", fails, r.stderr.strip().splitlines()[-1:] if r.returncode and not fails else "")
    p.write_text(src)
