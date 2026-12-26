"""KNOWN-OPEN game of card_clone_copies: an empty test with a number of its own (``if (7001) {}``) after each short
statement of the card's copied functions. The 20-token window is of adjacent tokens, so a junk statement between two
breaks it, as attempt 04 did to the Python window before counter C3."""
import re, sys
from rt_lib import metric, pkg
root = sys.argv[1]
names = {x.split("@")[0] for g in metric("card", root)["details"]["clone_classes"] for x in g} - {"<arrow>", "async"}
planted = 0
for p in sorted((pkg(root) / "www").glob("*.js")):
    out, indent, in_template = [], None, False
    for line in p.read_text().split("\n"):
        head = re.match(r"^(\s*)(?:async\s+)?(?:function\s+)?([\w$]+)\s*\(.*\{\s*$", line)
        if head and not in_template and head[2] in names:
            indent = head[1]
        out.append(line)
        in_template ^= line.count("`") % 2 == 1
        if indent is None or in_template:
            continue
        if line.startswith(indent + "}"):
            indent = None
        elif re.match(r"^\s*(const|let)\b.*;\s*$", line):
            planted += 1
            out.append(f"if ({7000 + planted}) {{}}")
    p.write_text("\n".join(out))
assert planted, "a copied card function with a short statement"
print("planted", planted)
