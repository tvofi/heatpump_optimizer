import pathlib, re, sys
root = pathlib.Path(sys.argv[1])
bad = []
for p in sorted(root.glob("docs/**/*.svg")):
    t = p.read_text(encoding="utf-8")
    css = " ".join(re.findall(r"<style[^>]*>(.*?)</style>", t, re.S))
    used = {c for v in re.findall(r'\bclass="([^"]+)"', t) for c in v.split()}
    bad += [f"{p.relative_to(root)}: .{c}" for c in sorted(used) if c.startswith("setup-") and not re.search(r"\." + re.escape(c) + r"(?![\w-])", css)]
print(len(bad), "classes without a rule:", "; ".join(bad))
sys.exit(bool(bad))
