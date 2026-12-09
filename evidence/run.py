import sys, subprocess, tempfile, shutil
from pathlib import Path
wt = Path(sys.argv[1]); src = wt/"tools/audit/seat/corpus_mirror.py"
M = {

 "prune-not-now": ('"gc", "-q", "--prune=now"], {})[0]', '"gc", "-q"], {})[0]'),
 "stale-files-keep-listed-check-inverted": ('            if stale.name not in assets:\n', '            if False:\n'),
 "wiki-prune-on-fail-branch": ('                self.missed("S4", "the wiki: the repository row reports one and it has no git repository")\n            else:\n                self.prune("S4", wiki)\n', '                self.missed("S4", "the wiki: the repository row reports one and it has no git repository")\n            self.prune("S4", wiki)\n'),
}
for name,(old,new) in M.items():
    code = src.read_text()
    assert code.count(old)>=1, name
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(src.with_name("gh_read.py"), Path(td)/"gh_read.py")
        shutil.copy(wt/"tests/throwaway_git.py", Path(td)/"throwaway_git.py")
        mp = Path(td)/src.name; mp.write_text(code.replace(old,new,1))
        p = subprocess.run([sys.executable,"-I",str(mp),"--self-test","--no-mutants"],capture_output=True,text=True,timeout=600)
        fails=[l for l in p.stdout.splitlines() if "FAIL" in l]
        print(name, "KILLED" if p.returncode else "SURVIVED", "rc", p.returncode, fails[:3], flush=True)
