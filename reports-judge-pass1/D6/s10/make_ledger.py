#!/usr/bin/env python3
"""Build LEDGER.tsv: one row per text unit of seat D6-s10, each verdict traced to what decided it.

Inputs: UNITS.tsv (text_ledger.py units), PROBES.tsv (run_probes.py --tsv), CLASS.tsv (unit, noclaim|external|partial, reason), TRACES.tsv (path, verdict, fact, anchor, code),
EXTRA.tsv (unit, command, result, verdict, truth; part 2); a
trace (a code line read, not run) decides only a log or document string, never a sentence of fi.json.
A probe decides the one sentence of its text whose English it shares most words with; a sentence no probe or trace
matches is claim/unverifiable, never true. Run from the repository root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/make_ledger.py
"""
import collections, json, re, sys
from pathlib import Path
sys.path.insert(0, "tools/audit")
import text_ledger as tl
H = Path(__file__).resolve().parent
L = "custom_components/heatpump_optimizer/translations/"
RUN = "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/run_probes.py"
STOP = set("the a an of to is and or in on it its for with that this at by as be are not no from when than while only so if until".split())


def words(s):
    return {w[:6] for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP}


def leaves(d, p=()):
    for k, v in d.items():
        if isinstance(v, dict): yield from leaves(v, p + (k,))
        elif isinstance(v, str): yield "/".join(p + (k,)), v


def short(p):
    p = p.replace("data_description", "dd").replace("sections", "§").replace("options/step", "O").replace("config/step", "C").replace("/fields", "")
    return re.sub(r"/description$", "/D", p)


def best(fact, sents):
    f = words(fact); sc = [len(f & words(s)) / (1 + len(words(s)) ** .5) for s in sents]
    return max(range(len(sents)), key=sc.__getitem__) if sents else None


fi, en = (dict(leaves(json.load(open(L + n + ".json", encoding="utf-8")))) for n in ("fi", "en"))
probes, traces = collections.defaultdict(list), collections.defaultdict(list)
for r in (l.rstrip("\n").split("\t") for l in open(H / "PROBES.tsv", encoding="utf-8")):
    probes[r[1]].append(r)
for r in (l.rstrip("\n").split("\t") for l in open(H / "TRACES.tsv", encoding="utf-8")):
    if len(r) >= 5: traces[r[0]].append(r)
ALIAS = {}
for p, v in fi.items():
    ALIAS.setdefault((v, en[p]), []).append(short(p))


def decide(paths, i, n, sents):
    """(kind, command, result, verdict, truth) of sentence i of a text that stands at ``paths``."""
    pr = [r for q in paths for r in probes.get(q, []) if n == 1 or best(r[2], sents) == i]
    bad = [r for r in pr if r[4] == "CONTRADICTS"]; good = [r for r in pr if r[4] == "HOLDS"]
    if bad:
        return "claim", f"{RUN} dev/audit/rounds/round13/D6/s10/probes/{bad[0][0]}.py", f"CONTRADICTS: {bad[0][2]}", "false", TRUTH.get(bad[0][1], bad[0][2])
    if good:
        return "claim", f"{RUN} dev/audit/rounds/round13/D6/s10/probes/{good[0][0]}.py", "HOLDS: " + "; ".join(r[2] for r in good[:4]), "true", ""
    tr = [r for q in paths for r in traces.get(q, []) if n == 1 or best(r[2], sents) == i]
    held = [r for r in tr if r[1] == "holds" and not r[0].startswith(("O/", "C/", "issues/", "exceptions/", "services/", "options/", "config/", "entity/", "selector/")) and re.match(r"[\w./]+\.py:\d+", r[3])]
    if held:
        r = held[0]; f, ln = re.match(r"([\w./]+\.py):(\d+)", r[3]).groups(); f = f if "/" in f else "custom_components/heatpump_optimizer/" + f
        return "claim", f"sed -n {ln}p {f}", f"read, not run: {r[2]} <- {r[4]}"[:300], "true", ""
    if any(r[1] == "external" for r in tr):
        return "claim", "none decides it offline", "no deciding code", "unverifiable", "physics, law, product fact or advice: no code in the tree decides it"
    return None


FENCE = {19: 83, 114: 385, 431: 447}
TRUTH = json.load(open(H / "TRUTH.json", encoding="utf-8"))
LABEL = re.compile(r"/(title|name|label)$|/data/|/menu_options/|^selector/|^entity/|/options/")
units = [l.rstrip("\n").split("\t") for l in open(H / "UNITS.tsv", encoding="utf-8")]
fu = [u for u in units if "/fi.json#" in u[0]]; rows = []; k = 0
for p, v in fi.items():
    fs, es = tl.sentences(v), tl.sentences(en[p]); n = len(fs)
    sents = es if len(es) == n else fs
    for i, s in enumerate(fs):
        u = fu[k]; k += 1
        assert " ".join(u[3].split())[:40] == " ".join(s.split())[:40], (u, s)
        d = decide(ALIAS[(v, en[p])], i, n, sents)
        if d is None:
            if LABEL.search(p) and not re.search(r"\d", s): d = ("no-claim", "-", "label: names a field, page, option or entity", "-", "")
            elif re.fullmatch(r"\W*(\{\w+\}\W*)+", s): d = ("no-claim", "-", "placeholder only", "-", "")
            else: d = ("claim", "none run for this sentence", "no probe or trace of this seat decides it", "unverifiable", "not decided by this seat; text " + short(p))
        rows.append((u[0], u[1], *d))
assert k == len(fu)
ASIDE = dict(l.rstrip("\n").split("\t") for l in open(H / "ASIDE.tsv", encoding="utf-8"))
CLASSES = {c[0]: c for c in (l.rstrip("\n").split("\t") for l in open(H / "CLASS.tsv", encoding="utf-8")) if len(c) >= 3}


def by_unit(r):
    """A row decided by the sentence-level pass: its probes carry the unit's own id, its class line the rest."""
    uid = r[0].replace("custom_components/heatpump_optimizer/", ""); pr = probes.get(uid) or probes.get(r[0]) or []
    if r[5] in ("false",) or (r[5] == "true" and not pr): return r
    if uid in ASIDE: return (*r[:2], "claim", "none run", "set aside", "unverifiable", "open to interpretation: " + ASIDE[uid])
    bad = [x for x in pr if x[4] == "CONTRADICTS"]
    if pr:
        x = (bad or pr)[0]; res = ("CONTRADICTS: " if bad else "HOLDS: ") + "; ".join(y[2] for y in (bad or pr)[:4])
        return (*r[:2], "claim", f"{RUN} dev/audit/rounds/round13/D6/s10/probes/{x[0]}.py", res, "false" if bad else "true", TRUTH.get(uid, bad[0][2]) if bad else "")
    c = CLASSES.get(uid) or CLASSES.get(r[0])
    if c is None: return r
    if c[1] == "noclaim": return (*r[:2], "no-claim", "-", c[2], "-", "")
    return (*r[:2], "claim", "none decides it offline" if c[1] == "external" else "none run", c[1], "unverifiable", c[2])


rows = [by_unit(r) for r in rows]
leaf, done = {}, {}; k = 0
for p, v in fi.items():
    for s in tl.sentences(v):
        leaf[fu[k][0]] = (p.rsplit("/", 1)[-1] if "data_description" in p else re.sub(r"(pump_mode_unreadable)_\w+", r"\1", short(p)), " ".join(s.split()), short(p)); k += 1
for r in rows:
    if r[5] in ("true", "false"): done[leaf[r[0]][:2]] = r
    elif leaf[r[0]][0] and "not decided by this seat" not in r[6] and r[4] != "label: names a field, page, option or entity": done.setdefault(leaf[r[0]][:2], r)   # a twin's class
for j, r in enumerate(rows):
    if r[5] == "unverifiable" and "not decided by this seat" in r[6] and (o := done.get(leaf[r[0]][:2])): rows[j] = (r[0], r[1], *o[2:])
    elif r[5] == "unverifiable" and "not decided by this seat" in r[6] and traces.get(leaf[r[0]][2]) and all(t[1] == "noclaim" for t in traces[leaf[r[0]][2]]): rows[j] = (r[0], r[1], "no-claim", "-", "wording or advice: states nothing code decides", "-", "")
bytext = {}
for u in units:
    if "/fi.json#" in u[0]: continue
    f = u[0].split("#")[0].rsplit("/", 1)[-1]; key = f"{f}:{u[1]}"
    if u[2] == "file": rows.append((u[0], u[1], "no-claim", "-", "the file holds no user-visible string", "-", "")); continue
    if f == "architecture.md":
        same = [x for x in units if x[0].split("#")[0] == u[0].split("#")[0] and x[1] == u[1]]
        sents = [x[3] for x in same]; i = [x[0] for x in same].index(u[0])
        starts = sorted({int(x[1]) for x in units if x[0].startswith("docs/architecture.md#")}); a = int(u[1]); nxt = next((z for z in starts if z > a), 9999)
        d = decide([q for q in list(probes) + list(traces) if (m := re.match(r"architecture\.md:(\d+)", q)) and a <= int(m[1]) < nxt], i, len(same), sents)
        if u[2] == "code":  # a fence is one unit: every probe of the lines it spans decides it
            a = int(u[1]); span = range(a, a + u[3].count("\\n") + 400); rs = [r for q in probes for r in probes[q] if re.fullmatch(r"architecture\.md:\d+", q) and a <= int(q.split(":")[1]) <= FENCE.get(a, a)]
            b = [r for r in rs if r[4] == "CONTRADICTS"]; g = [r for r in rs if r[4] == "HOLDS"]
            d = ("claim", f"{RUN} dev/audit/rounds/round13/D6/s10/probes/b6.py", f"{len(g)} facts hold, {len(b)} contradict: " + "; ".join(f"{r[1]} {r[2]}" for r in b), "false" if b else "true", TRUTH.get(b[0][1], b[0][2]) if b else "") if rs else None
    else:
        d = decide([f + "#smart_write can command"], 0, 1, []) if "smart_write can command" in u[3] else decide([key], 0, 1, [u[3]])
        if d is None and any(r[1] == "noclaim" for r in traces.get(key, [])): d = ("no-claim", "-", "label, prompt or log prefix stating no checkable fact", "-", "")
    if d is None: d = ("no-claim", "-", "heading", "-", "") if u[3].startswith("#") else ("claim", "none run for this sentence", "no probe or trace of this seat decides it", "unverifiable", "not decided by this seat")
    rows.append((u[0], u[1], *d))
rows = [by_unit(r) for r in rows]
EXTRA = dict((c[0], c[1:]) for c in (l.rstrip("\n").split("\t") for l in open(H / "EXTRA.tsv", encoding="utf-8")))  # part 2: git history, PyPI, git-checkout harnesses
rows = [(*r[:2], "claim", *EXTRA[k]) if (k := r[0].replace("custom_components/heatpump_optimizer/", "")) in EXTRA else r for r in rows]
order = {u[0]: i for i, u in enumerate(units)}; rows.sort(key=lambda r: order[r[0]])
clean = lambda c: " ".join(str(c).split())
(H / "LEDGER.tsv").write_text("\t".join(tl.HEADER) + "\n" + "\n".join("\t".join(map(clean, r)) for r in rows) + "\n", encoding="utf-8")
c = collections.Counter((r[2], r[5]) for r in rows); print(len(rows), dict(c)); print("decided by running", sum("run_probes" in r[3] for r in rows), "by reading", sum(r[3].startswith("sed") for r in rows))
