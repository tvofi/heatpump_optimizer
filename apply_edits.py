#!/usr/bin/env python3
"""Put the sentences of edits_*.py into a tree: apply_edits.py TREE [--check] [FILE-SUBSTRING].

Each edit is (finding, file, old words, new words, note). The old words are matched with any run of
blanks between them, so a moved line or another wrapping does not matter. An edit whose old words are
gone is listed as MISSING: another group changed that sentence; read it and decide by hand.
"""
import glob, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
def load():
    out = []
    for f in sorted(glob.glob(os.path.join(here, "edits_*.py"))):
        ns = {}
        exec(compile(open(f, encoding="utf-8").read(), f, "exec"), ns)
        out += ns["E"]
    return out
def put(text, old, new, width=80):
    pat = re.compile(r"\s+".join(re.escape(w) for w in old.split()))
    ms = list(pat.finditer(text))
    for m in reversed(ms):
        seg = m.group(0)
        if "\n" in seg and "\n" not in new:
            indent = re.search(r"\n([ ]*)", seg).group(1)
            col = m.start() - (text.rfind("\n", 0, m.start()) + 1)
            lines, cur = [], ""
            for w in new.split():
                room = width - (col if not lines else len(indent))
                if cur and len(cur) + 1 + len(w) > room:
                    lines.append(cur); cur = w
                else:
                    cur = (cur + " " + w) if cur else w
            lines.append(cur)
            new_seg = ("\n" + indent).join(lines)
        else:
            new_seg = new
        text = text[:m.start()] + new_seg + text[m.end():]
    return text, len(ms)
def main():
    root = sys.argv[1]; check = "--check" in sys.argv
    only = [a for a in sys.argv[2:] if not a.startswith("-")]
    ok = miss = 0
    for fid, path, old, new, note in load():
        if only and not any(o in path for o in only): continue
        p = os.path.join(root, path)
        text = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        out, n = put(text, old, new)
        if n:
            ok += 1
            if not check: open(p, "w", encoding="utf-8").write(out)
        else:
            miss += 1; print("MISSING", fid, path, "|", " ".join(old.split())[:90])
    print("applied" if not check else "would apply", ok, "missing", miss)
main()
