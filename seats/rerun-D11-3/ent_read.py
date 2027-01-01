import glob, os, re
D = os.environ["HOME"] + "/rerun-D11-3"
print(open(D + "/ENT.tsv").read()[:400])
for f in sorted(glob.glob(D + "/ent_*.out"), key=os.path.getmtime):
    s = open(f, errors="replace").read()
    print("==", os.path.basename(f), len(s.splitlines()), "lines")
    print([l.strip()[:220] for l in s.splitlines() if re.search(r"FAILED|^\s*FAIL\b|checks", l)][-12:])
