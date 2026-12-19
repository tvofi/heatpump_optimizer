"""For every identifier-like backticked token in D5 units, count tracked lines naming it that are not comment lines.
Prints uid, token, noncomment_hits."""
import json, re, subprocess, sys
d = json.load(open(sys.argv[1]))
toks = {}
for uid, u in d.items():
    if 'vendor/' in uid: continue
    for m in re.finditer(r"`([^`\n]{2,80})`", u['text']):
        for w in re.findall(r"[A-Za-z_][\w.-]*[A-Za-z0-9_]", m.group(1)):
            if len(w) < 5 or not re.search(r"[_.A-Z]|[a-z][A-Z]", w): continue
            toks.setdefault(w, set()).add(uid)
COM = re.compile(r"^\s*(//|#|\*|/\*)")
for w in [x for x in sorted(toks) if x > (sys.argv[2] if len(sys.argv) > 2 else "")]:
    r = subprocess.run(['git', 'grep', '-nF', '-e', w], capture_output=True, text=True)
    n = 0
    for l in r.stdout.splitlines():
        parts = l.split(':', 2)
        if len(parts) < 3: continue
        if COM.match(parts[2]): continue
        n += 1
    for uid in sorted(toks[w]):
        print(f"{uid}\t{w}\t{n}")
