"""Put the corrected sentences of sentences.json into a checkout.

python3 apply.py --tree . [--state now|reread|skip|all] [--id PART] [--write]
Reports per sentence: FREE (the old one stands once), DONE (the new one stands),
GONE (neither stands: somebody changed it, read it), TWICE. --write puts the
FREE ones in and re-wraps from the sentence to the end of its paragraph.
"""
import argparse, json, os, re, textwrap

def rx(t):
    return re.compile(r"(?:\s+(?:>\s*)?)".join(re.escape(w) for w in t.split()))

def put(src, m, new):
    a, b = m.span()
    ls = src.rfind("\n", 0, a) + 1
    le = src.find("\n", b); le = len(src) if le < 0 else le
    line = src[ls:le]
    if "\u2502" in src[b:le] and "\n" not in src[a:b]:      # a box drawing keeps its width
        rest = src[b:]; d = len(new) - (b - a)
        if d > 0 and not rest[:d].strip(): rest = rest[d:]
        if d < 0: rest = " " * -d + rest
        return src[:a] + new + rest
    if not new:
        while a > ls and src[a - 1].isspace(): a -= 1
    if line.lstrip().startswith("|"): return src[:a] + new + src[b:]
    end = b
    while True:
        nl = src.find("\n", end)
        if nl < 0: end = len(src); break
        e2 = src.find("\n", nl + 1); nxt = src[nl + 1:len(src) if e2 < 0 else e2]
        if not nxt.strip() or re.match(r"\s*([-*+]\s|\d+[.)]\s|\||#|```|>|<|!\[)", nxt): end = nl; break
        end = nl + 1
    old = src[ls:end]
    if max(len(x) for x in old.split("\n")) > 110: return src[:a] + new + src[b:]
    body = src[ls:a] + new + src[b:end]
    k = re.match(r"(\s*(?:>\s*)?)((?:[-*+]|\d+[.)])\s+)?", body)
    ind = k.group(1) + " " * len(k.group(2) or "")
    txt = re.sub(r"\n\s*>\s*", "\n", body[len(k.group(0)):])
    out = textwrap.fill(" ".join(txt.split()), 79, initial_indent=k.group(0), subsequent_indent=ind, break_long_words=False, break_on_hyphens=False)
    for x in out.split("\n")[1:]:
        if re.match(r"\s*([-*+]|\d+[.)]|#+)\s", x): print("  LOOK, a wrapped line starts like a list or heading:", x[:60])
    return src[:ls] + out + src[end:]

p = argparse.ArgumentParser(); p.add_argument("--tree", default="."); p.add_argument("--state", default="now")
p.add_argument("--id", default=""); p.add_argument("--write", action="store_true"); p.add_argument("--data", default="sentences.json")
o = p.parse_args(); n = {}
for s in json.load(open(o.data, encoding="utf-8")):
    if o.state not in ("all",) and not s["state"].startswith(o.state): continue
    if o.id not in s["id"]: continue
    f = os.path.join(o.tree, s["file"]); src = open(f, encoding="utf-8").read()
    hits = list(rx(s["old"]).finditer(src)); k = min(len(hits), 2); r = ("GONE", "FREE", "TWICE")[k]
    if not hits and s["new"] and rx(s["new"]).search(src): r = "DONE"
    n[r] = n.get(r, 0) + 1
    if o.write and k in (1,) and not s["state"].startswith("skip"):
        open(f, "w", encoding="utf-8").write(put(src, hits[0], s["new"]))
    else: print(r, s["finding"], s["id"], s["state"])
print(n)
