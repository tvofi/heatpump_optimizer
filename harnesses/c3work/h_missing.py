# distinct file names a file's D5 units name that exist nowhere in the tree (git ls-files basename/suffix)
import sys, re, subprocess, os
sys.path.insert(0, "tools/audit"); import text_ledger as tl
p, rel = sys.argv[1], sys.argv[2]
pat = re.compile(sys.argv[3]) if len(sys.argv) > 3 else re.compile(r"(?<![\w/.-])([\w./-]+\.(?:py|tsv|md|json|sh))\b")
files = subprocess.check_output(["git", "ls-files"], text=True).split()
base = {os.path.basename(f) for f in files}
miss = set()
for _id, _l, _k, t in tl.units_of(rel, open(p).read(), "D5"):
    for x in pat.findall(t):
        x = x.strip("./") if not x.startswith(".") else x
        if x not in files and os.path.basename(x) not in base and not any(f.endswith("/" + x) for f in files):
            miss.add(x)
print(len(miss)); print(" ".join(sorted(miss)), file=sys.stderr)
