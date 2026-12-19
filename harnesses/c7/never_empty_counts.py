"""D5 C1: `# never-empty:` justifications that state a count the code contradicts.
Usage: python3 -I never_empty_counts.py ROOT   -> RESULT never_empty_count_mismatch=<n>
Rules (each comment occurrence judged against the code, executed or parsed):
 (a) tools/audit/seat/cloud-setup.sh `never-empty: vars is the <N>-line output of variables`:
     the `variables` function is extracted and RUN with a prefix; its stdout line count must be N.
 (b) tools/audit/seat/cloud_relay.sh `never-empty: <x> is assigned <N> words on line <L>`:
     line L must assign `<x>=(`, and that array literal must hold N words.
"""
import os, re, subprocess, sys, tempfile
root = sys.argv[1]
WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten".split())}
bad = 0
# (a)
p = os.path.join(root, "tools/audit/seat/cloud-setup.sh")
src = open(p).read()
m = re.search(r"^variables\(\) \{.*?^\}", src, re.S | re.M)
core = re.search(r"^CORETYPE=.*$", src, re.M)
with tempfile.TemporaryDirectory() as d:
    script = (core.group(0) + "\n" if core else "") + "SEAT_NAME=n; SEAT_EMAIL=e\n" + m.group(0) + "\nvariables /pfx\n"
    out = subprocess.run(["bash", "-c", script], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"}).stdout
actual = len(out.splitlines())
for n, line in enumerate(src.splitlines(), 1):
    mm = re.search(r"never-empty: vars is the (\w+)-line output of variables", line)
    if mm:
        said = WORDS.get(mm.group(1), -1)
        ok = said == actual
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} cloud-setup.sh:{n} says {mm.group(1)} lines; variables prints {actual}")
# (b)
p = os.path.join(root, "tools/audit/seat/cloud_relay.sh")
lines = open(p).read().splitlines()
for n, line in enumerate(lines, 1):
    mm = re.search(r"never-empty: (\w+) is assigned (\w+) words on line (\d+)", line)
    if not mm:
        continue
    var, nw, ln = mm.group(1), WORDS.get(mm.group(2), -1), int(mm.group(3))
    target = lines[ln - 1] if 0 < ln <= len(lines) else ""
    am = re.search(r"\b" + var + r"=\(([^)]*)\)", target)
    where = [i for i, l in enumerate(lines, 1) if re.search(r"\b" + var + r"=\(", l)]
    words = len(am.group(1).split()) if am else None
    ok = am is not None and words == nw
    bad += not ok
    real = len(re.search(r"\b" + var + r"=\(([^)]*)\)", lines[where[0]-1]).group(1).split()) if where else None
    print(f"{'ok ' if ok else 'BAD'} cloud_relay.sh:{n} says {var} has {mm.group(2)} words on line {ln}; "
          f"line {ln} assigns it: {am is not None}; {var}=( is on line(s) {where} with {real} words")
print(f"RESULT never_empty_count_mismatch={bad}")
