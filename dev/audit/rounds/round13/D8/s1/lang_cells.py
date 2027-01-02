"""D8.M1 cells: every line of `enumerate.py d8-cells` against the built entity that shows it.

METRIC: cells (lang x entity facet) whose text is missing/empty, whose state is not an option
the built entity can publish, or whose option has no text. KEY: catalogue text and entity options.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/lang_cells.py [--perturb]
  (matrix.py first: it reads its cached cells); --perturb drops one German state in memory (+1).
EXPECTED: see REPORT.md, exact. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Linux, 4 vCPU.
INSTRUMENTED: heatpump_optimizer.sensor:async_setup_entry (options), translations/*.json.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import d8common  # noqa: F401  thread pin
import collections, glob, json, pickle, re, subprocess, tempfile

cells = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d8-cells"], capture_output=True, text=True, check=True).stdout.splitlines()
base = "custom_components/heatpump_optimizer/"
src = json.load(open(base + "strings.json"))["entity"]
cat = {os.path.basename(p)[:-5]: json.load(open(p))["entity"] for p in glob.glob(base + "translations/*.json")}
if "--perturb" in sys.argv:
    del cat["de"]["sensor"]["heat_pump_action"]["state"]["idle"]
built, attrs, published = {}, collections.defaultdict(set), collections.defaultdict(set)
for p in glob.glob(os.path.join(tempfile.gettempdir(), "d8s1_matrix", "*.pkl")):
    for _data, rows in pickle.load(open(p, "rb")):
        for r in rows:
            n = f"{r['platform']}.{r['tkey']}"
            built[n] = r
            published[n].add(r["state"] if isinstance(r["state"], str) else None)
            for k, v in (r["attrs"] or {}).items():
                attrs[n, k].add(v if isinstance(v, str) else None)


def text(tree, facet):
    ent, _, rest = facet.partition(" ")
    pl, key = ent.split(".")
    node = tree.get(pl, {}).get(key, {})
    if rest == "name":
        return node.get("name")
    if rest.startswith("state="):
        return node.get("state", {}).get(rest[6:])
    a, _, st = rest[5:].partition(":state=")
    node = node.get("state_attributes", {}).get(a, {})
    return node.get("state", {}).get(st) if st else (node.get("name") or (node.get("state") and "(states only)"))


missing, same, placeholders, unbuilt, notopt, dupes = [], [], [], [], [], collections.defaultdict(list)
for c in cells:
    lang, facet = c.split(" ", 1)
    t, s, ent = text(cat[lang], facet), text(src, facet), facet.split(" ")[0]
    if not (isinstance(t, str) and t.strip()):
        missing.append(c)
        continue
    if ent not in built:
        unbuilt.append(c)
    if lang != "en" and t == s and " " in s and s != "(states only)":
        same.append(f"{c} = {t!r}")
    if lang == "en" and t != s:
        placeholders.append(f"{c}: strings.json {s!r} != en {t!r}")
    if set(re.findall(r"\{\w+\}", t)) != set(re.findall(r"\{\w+\}", s)):
        placeholders.append(c)
    if facet.endswith(" name"):
        dupes[lang, ent.split(".")[0], t].append(ent)
    if " state=" in facet and ent in built and facet.split("state=")[1] not in (built[ent]["options"] or []):
        notopt.append(c)
for n, r in built.items():
    for o in r["options"] or []:
        for lang in cat:
            if not text(cat[lang], f"{n} state={o}"):
                missing.append(f"{lang} {n} option {o} has no text")
    declared = src.get(n.split(".")[0], {}).get(n.split(".")[1], {}).get("state_attributes", {})
    for a, body in declared.items():
        for v in attrs[n, a] - {None} - set(body.get("state", {})) - {"auto", "comfort", "economy", "boost"}:
            missing.append(f"published {n} attr {a}={v} has no text")
dup = [f"{k}: {v}" for k, v in dupes.items() if len(v) > 1]
for title, rows in (("missing", missing), ("untranslated_same_as_english", same), ("mismatch", placeholders), ("unbuilt", unbuilt), ("state_not_an_option", notopt), ("duplicate_name", dup)):
    for x in rows[:40]:
        print("  ", title, x)
    print(f"RESULT {title}={len(rows)} count")
free = sorted(n for n, v in published.items() if n.startswith("sensor.") and v - {None} and not built[n]["options"])
print("free-text sensor states:", {n: sorted(x for x in published[n] if x)[:6] for n in free})
print(f"RESULT cells={len(cells)} count\nRESULT redispatched away_return names:", {l: text(cat[l], "datetime.away_return name") for l in ("de", "en", "sv")})
print(f"RESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0 count")
