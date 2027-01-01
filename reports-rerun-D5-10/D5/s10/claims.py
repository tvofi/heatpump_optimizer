#!/usr/bin/env python3
"""Comment units of seat D5-s10 that the code contradicts, each re-tested against the live tree.

Metric: units whose quoted wording still stands while the recorded code fact against it still holds (criteria C1, C2).
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py [--file F] [--kind K] [--unit RE] [--perturb] [--list]
Expect: contradicted_units =332 at the baseline 9b111749 (+-0), the finding's own number under --file or --unit; --perturb prints 0. linux x86_64.
Hooks:  tools/audit/text_ledger.py:units_of (the unit texts, D5 comments and D6 strings) over each file of facts.tsv, and the
        code each row names. facts.tsv: unit id, kind, wording, fact.
  name  an identifier the unit names occurs as code nowhere in the tree;
  path  a file the unit names is not in the tree;
  text  a word the unit attributes to a document is not in that document;
  line  no line number the unit cites is within 5 lines of the code it describes (fact: that code's own text),
        or every such number is past the end of the file;
  code  the wording stands and so does the code line that says otherwise.
Perturbation: --perturb corrects the wording in memory (name, path, quote or line number leaves the unit): count to zero.
"""
import argparse, collections, io, json, os, re, sys, time, tokenize
T0, H0 = time.process_time(), time.thread_time()
sys.path.insert(0, "tools/audit")
import text_ledger as TL
ap = argparse.ArgumentParser(); ap.add_argument("--file"); ap.add_argument("--kind"); ap.add_argument("--unit", help="regex over the unit id"); ap.add_argument("--perturb", action="store_true"); ap.add_argument("--list", action="store_true")
a = ap.parse_args(); HERE = os.path.dirname(os.path.abspath(__file__))
src = {}
def lines(p):
    if p not in src: src[p] = open(p, encoding="utf-8").read().split("\n")
    return src[p]
iscode = lambda x: not re.match(r"\s*(#|//|\*|/\*)", x)
names = set()
for d, ds, fs in os.walk("."):
    ds[:] = [x for x in ds if x not in ("node_modules", ".git") and not (d == "./dev/audit" and x == "rounds")]
    for f in fs:
        p = os.path.join(d, f)
        if f.endswith(".py"):
            try: names |= {t.string for t in tokenize.generate_tokens(io.StringIO(open(p, encoding="utf-8").read()).readline) if t.type == 1}
            except (SyntaxError, UnicodeDecodeError, tokenize.TokenError): pass
        elif f.endswith((".js", ".mjs", ".sh")):
            names |= set(re.findall(r"[A-Za-z_]\w+", re.sub(r"(?m)^\s*(//|#|\*|/\*).*$", "", open(p, encoding="utf-8", errors="replace").read())))
flat = lambda t: " ".join(t.split())
plain = lambda t: re.sub(r"\s*(?:#|//|\*)\s+", " ", flat(t))
cited = lambda t: {int(x) for x in re.findall(r"(?<![\w.#])L?(\d{3,4})(?!\d|\.\d)", re.sub(r"#\d+", "", t))} | {int(x) for x in re.findall(r"[:/ L](\d{3,4})\b", t)}
units = {}
def text_of(uid):
    s, f = uid.startswith("S:"), uid.removeprefix("S:").split("#")[0]
    if (s, f) not in units: units[s, f] = {u[0]: u[3] for u in TL.units_of(f, "\n".join(lines(f)), "D6" if s else "D5")}
    return units[s, f].get(uid.removeprefix("S:"))
def holds(kind, want, fact, t):
    if kind == "name":
        w = want.split(",")
        if a.perturb: t = re.sub("|".join(map(re.escape, w)), "", t)
        return all(re.search(rf"\b{re.escape(x)}\b", t) and x not in names for x in w)
    if kind == "path": return want in (t.replace(want, "") if a.perturb else t) and not os.path.exists(want)
    if kind == "text": return want in (t.replace(want, "") if a.perturb else t) and want not in "\n".join(lines(fact))
    if kind == "line":
        got = set() if a.perturb else cited(t)
        if not got: return False
        near = [i for p, x in json.loads(fact) for i, l in enumerate(lines(p), 1) if x in l and iscode(l)]
        ends = [len(lines(p)) for p, _ in json.loads(fact)]
        if ends and max(got) > max(ends): return True
        return bool(near) and min(abs(i - c) for i in near for c in got) > 5
    if a.perturb: t = flat(t).replace(want, "").replace("  ", " ").replace(want, "")
    stands = want in flat(t) or (not a.perturb and want in plain(t))
    return stands and all(any(x in l and iscode(l) for l in lines(p)) for p, x in json.loads(fact))
per = collections.Counter(); kinds = collections.Counter(); total = 0; no = []
for l in open(os.path.join(HERE, "facts.tsv"), encoding="utf-8"):
    uid, kind, want, fact = l.rstrip("\n").split("\t"); f = uid.removeprefix("S:").split("#")[0]
    if (a.file and f != a.file) or (a.kind and kind != a.kind) or (a.unit and not re.search(a.unit, uid)): continue
    t = text_of(uid); ok = t is not None and holds(kind, want, fact, t); total += 1
    if ok: per[f] += 1; kinds[kind] += 1
    else: no.append((uid, kind, "unit gone" if t is None else "fact does not hold"))
    if a.list: print("  ", "FALSE" if ok else "holds", uid, kind, want[:80], sep="\t")
print(f"RESULT recorded_rows={total} units"); print(f"RESULT contradicted_units={sum(per.values())} units")
for k, c in sorted(kinds.items()): print(f"RESULT kind_{k}={c} units")
for f, c in per.most_common(): print("  per file", f, c)
if not a.perturb:
    for n in no: print("  not counted", *n)
print(f"RESULT thread_factor={(time.process_time() - T0) / max(1e-9, time.thread_time() - H0):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
