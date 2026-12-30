"""Two text checks. usage (from the repository): python3 readme_and_figures.py REV...
1. Longest sentences, in words, of README's "created on every install" paragraph (issue #4379 split those over 40 words).
2. Whether diagnostics.py or debugger.py name any of the three work figures the approved design sends there (design.md:191)."""
import re, subprocess, sys
P = "custom_components/heatpump_optimizer/"
def at(rev, path):
    return subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True, check=True).stdout
for rev in sys.argv[1:]:
    t = at(rev, "README.md")
    i = t.index("The entities in the tables below are created on every install")
    para = " ".join(t[i:t.index("\n\n", i)].split())
    words = sorted((len(s.split()) for s in re.split(r"(?<=[.])\s+(?=[A-Z])", para)), reverse=True)
    hits = {f: [n for n in ("work_budget", "work_spent", "work_dropped", "solve_pace", "gate.pace") if n in at(rev, P + f)] for f in ("diagnostics.py", "debugger.py")}
    print(f"RESULT {rev[:10]} over_40_words={sum(w > 40 for w in words)} longest={words[:3]} figures={hits}")
