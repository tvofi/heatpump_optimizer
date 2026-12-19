"""Relative links and anchors in the slice's pages resolve (GitHub slug rules)."""
import os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
pages = ["docs/setup.md", "docs/heat-curve.md", "RELEASE_NOTES.md"]
def slugs(path):
    out, seen = set(), {}
    infence = False
    for line in open(path, encoding="utf-8"):
        if line.startswith("```"): infence = not infence; continue
        m = None if infence else re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if not m: continue
        t = re.sub(r"`", "", m.group(2)).strip().lower()
        t = re.sub(r"[^\w\- ]", "", t).replace(" ", "-")
        n = seen.get(t, 0); seen[t] = n + 1
        out.add(t if n == 0 else f"{t}-{n}")
    for a in re.findall(r'<a (?:name|id)="([^"]+)"', open(path, encoding="utf-8").read()):
        out.add(a)
    return out
bad = ok = 0
for p in pages:
    text = open(os.path.join(root, p), encoding="utf-8").read()
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"[a-z]+:", target): continue
        f, _, anc = target.partition("#")
        fp = os.path.normpath(os.path.join(root, os.path.dirname(p), f)) if f else os.path.join(root, p)
        if not os.path.exists(fp):
            bad += 1; print("MISSING FILE", p, target); continue
        if anc and fp.endswith(".md") and anc not in slugs(fp):
            bad += 1; print("MISSING ANCHOR", p, target); continue
        ok += 1
print(f"RESULT links_ok={ok} broken={bad}")
