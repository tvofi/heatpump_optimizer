"""Copy <file> to <out> with the first over-40-word sentence split in two (". So" inserted mid-sentence)."""
import sys, re, subprocess, os
src, out = sys.argv[1], sys.argv[2]
lst = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "c5count.py"), src, "--list"], capture_output=True, text=True).stdout.splitlines()[:-1]
raw = open(src).read()
uid, line, n, head = sorted((l.split("\t") for l in lst), key=lambda r: int(r[2]))[0]
# re-derive the full sentence by searching the raw file from the unit's line for its words
words = head.split()
for k in range(len(words) - 3, 2, -1):
    pat = r"\s+".join(re.escape(w) for w in words[k-3:k])
    ms = [m for m in re.finditer(pat, raw) if "\n" not in m.group(0)]
    if len(ms) == 1:
        m = ms[0]; raw = raw[:m.end()] + ". So" + raw[m.end():]
        open(out, "w").write(raw); print("split after:", m.group(0)); break
else:
    sys.exit("no unique window")
