"""topology.py quotes a learner gate as code; count the production .py lines that hold the quoted statement."""
import sys, os, re, glob; sys.path.insert(0, os.path.dirname(__file__)); from _common import setup
a, root = setup()
src = open(os.path.join(root, "custom_components/heatpump_optimizer/topology.py"), encoding="utf-8").read()
m = re.search(r"# Hard gate: ``(.*?)``", src, re.S)
quote = re.sub(r"\s*#\s*", " ", m.group(1)).strip()
stmt = re.split(r":\s*return$", quote)[0].rstrip(":").strip() if m else ""
hits = 0
for f in glob.glob(os.path.join(root, "custom_components/heatpump_optimizer/*.py")):
    for ln in open(f, encoding="utf-8"):
        s = ln.strip()
        if not s.startswith("#") and stmt and stmt in s:
            hits += 1
print(f"quoted: {stmt!r}")
print(f"RESULT quoted_statement_hits={hits}")
