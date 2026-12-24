"""Reviewer's mutants of the delta 561637d9..ca6960e5, each in its own copy of the head,
driven by tests/features_inputs.py. Run from a clean checkout of the head: python3 delta_mutants.py
"""
import concurrent.futures as cf, os, shutil, subprocess, sys, tempfile
P = "custom_components/heatpump_optimizer/"
EC, INIT = P + "entry_config.py", P + "__init__.py"
M = {
 "head (null control)": (EC, "", ""),
 "setup call deleted": (INIT, "    warn_refused_zone_groups(config)\n", ""),
 "setup call doubled": (INIT, "    warn_refused_zone_groups(config)\n", "    warn_refused_zone_groups(config)\n" * 2),
 "warning back in the parse": (EC, "    return _read_zone_groups(value)[0]\n", "    warn_refused_zone_groups({const.CONF_ZONE_GROUPS: value})\n    return _read_zone_groups(value)[0]\n"),
 "reason guard off": (EC, "    if reason:\n        _LOGGER.warning(\"The stored zone", "    if True:\n        _LOGGER.warning(\"The stored zone"),
 "reason lost": (EC, "        return (), str(err)\n", "        return (), \"\"\n"),
 "absent guard off": (EC, "    if value in (None, [], ()):\n        return (), \"\"\n", ""),
 "parse returns nothing": (EC, "    return _read_zone_groups(value)[0]\n", "    return ()\n"),
}
def run(item):
    name, (f, a, b) = item
    d = tempfile.mkdtemp(); t = os.path.join(d, "t")
    shutil.copytree(".", t, ignore=shutil.ignore_patterns(".git", "node_modules"))
    s = open(os.path.join(t, f)).read()
    if a:
        assert s.count(a) == 1, (name, s.count(a))
        open(os.path.join(t, f), "w").write(s.replace(a, b))
    r = subprocess.run([sys.executable, "tests/features_inputs.py"], cwd=t, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "tests/hastub"})
    fails = [l.strip()[:150] for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l]
    shutil.rmtree(d)
    return f"RESULT mutant {name}: rc={r.returncode} {fails[:3]}"
with cf.ThreadPoolExecutor(2) as ex:
    for line in ex.map(run, M.items()):
        print(line, flush=True)
