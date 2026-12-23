# usage: h_stage.py <tree>  -- drop each registered stage word from KNOWN_STAGES in a temp git copy; which check refuses.
import os, re, shutil, subprocess, sys, tempfile
root = os.path.abspath(sys.argv[1]); tmp = tempfile.mkdtemp(); w = tmp + "/w"
os.environ["HPO_PLANDATA"] = tmp + "/pd"
shutil.copytree(root, w, symlinks=True, ignore=shutil.ignore_patterns("rounds", "__pycache__", "node_modules", ".git"))
g = ["git", "-c", "user.name=x", "-c", "user.email=x@x", "-c", "gc.auto=0", "-C", w]
subprocess.run(["git", "init", "-q", "-b", "main", w], check=True); subprocess.run(g + ["add", "-A", "-f"], check=True); subprocess.run(g + ["commit", "-qm", "x"], check=True)
sys.path.insert(0, w + "/tools/audit/seat"); import roster_lib
W = w + "/.claude/workflows/web-fix-wave.js"; src = open(W).read()
m = re.search(r"const KNOWN_STAGES = \[([^\]]*)\]", src)
known = re.findall(r"'([a-z-]+)'", m[1]); words = sorted(roster_lib.STAGES)
print("registered", len(words), "absent from KNOWN_STAGES", [x for x in words if x not in known])
res = {}
for word in [None] + words:
    body = m[1] if word is None else re.sub(rf"'{word}'\s*,?", "", m[1])
    open(W, "w").write(src[:m.start(1)] + body + src[m.end(1):])
    a = subprocess.run(["node", "tools/policy/check-wave-script.mjs"], cwd=w, capture_output=True, text=True, timeout=90).returncode
    b = subprocess.run([sys.executable, "tools/audit/seat/roster_lib.py", "--self-test"], cwd=w, capture_output=True, text=True, timeout=90).returncode
    res[word] = (a, b)
null = res.pop(None)
print("null rc (wave, roster)", null)
print("check-wave-script passes", sum(a == 0 for a, b in res.values()), "of", len(res), "| roster self-test refuses", sum(b != 0 for a, b in res.values()))
print("wave refuses:", [k for k, (a, b) in res.items() if a])
shutil.rmtree(tmp, ignore_errors=True)
