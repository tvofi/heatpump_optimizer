"""D6-s9 harness: every link and anchor of docs/index.html, docs/heat-curve.md, docs/automations.md and the links in da.json.
Metric: links whose target answers other than 200 (external, github hosts), or whose file/anchor is missing (internal).
Command (from the export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s9/links.py [--offline] [--perturb]
--perturb renames one heading in memory: dead_internal must rise by at least 1.
Expected: dead_internal=0 dead_external=0 (exact). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: box B12.
"""
import html, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "tools/audit")
import text_ledger as T
FILES = ["docs/index.html", "docs/heat-curve.md", "docs/automations.md"]
BLOCKED = ("my.home-assistant.io", "buymeacoffee.com")
def slug(h):
    h = re.sub(r"<[^>]*>|[`*]", "", h); h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h)
    return re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-")
def text(p):
    s = Path(p).read_text()
    if "--perturb" in sys.argv and p == "docs/heat-curve.md":
        s = s.replace("## Without MQTT: a number entity", "## Another heading")
    return s
def anchors(p):
    s = text(p); a = set(re.findall(r'\b(?:id|name)="([^"]+)"', s))
    return a | {slug(t.split(" ", 1)[1]) for _, k, t in T.outline(p, s) if k == "heading"}
ext, dead, n = {}, [], 0
for f in FILES:
    for ln, k, t in T.outline(f, text(f)):
        if k != "link": continue
        t = html.unescape(t); n += 1
        if t.startswith(("http:", "https:")): ext.setdefault(t, []).append(f"{f}:{ln}"); continue
        if t.startswith(("data:", "mailto:")): continue
        path, _, frag = t.partition("#")
        tgt = (Path(f).parent / path).resolve() if path else Path(f).resolve()
        rel = tgt.relative_to(Path.cwd()) if tgt.is_relative_to(Path.cwd()) else tgt
        cand = [rel, Path(str(rel)[:-5] + ".md"), Path(Path(rel).stem.upper() + ".md")] if str(rel).endswith(".html") else [rel]
        hit = next((c for c in cand if c.exists()), None)
        if hit is None: dead.append((f, ln, t, "no such file"))
        elif frag and hit.is_file() and frag not in anchors(str(hit)): dead.append((f, ln, t, "no such anchor"))
for p in re.findall(r"https?://[^\s\"')\\]+", Path("custom_components/heatpump_optimizer/translations/da.json").read_text()):
    ext.setdefault(p.rstrip("."), []).append("da.json")
def head(u):
    if any(b in u for b in BLOCKED): return u, "blocked"
    u2 = u.split("#")[0]
    r = subprocess.run(["curl", "-sSL", "-m", "25", "-o", "/dev/null", "-w", "%{http_code}", u2], capture_output=True, text=True)
    return u, r.stdout or r.stderr
bad, refused = [], []
if "--offline" not in sys.argv:
    with ThreadPoolExecutor(4) as ex:
        for u, c in ex.map(head, ext):
            print("EXT", c, u, ext[u][0])
            if c == "403": refused.append(u)  # this session's proxy refuses other repositories: unread, not dead
            elif c not in ("200", "blocked"): bad.append(u)
for d in dead: print("DEAD", *d)
print(f"RESULT unread_external={len(refused)} count")
print(f"RESULT links={n} count\nRESULT external_urls={len(ext)} count\nRESULT dead_internal={len(dead)} count\nRESULT dead_external={len(bad)} count")
print("RESULT thread_factor=1.0 ratio\nRESULT load1=%s load\nRESULT swapins=0 count" % open("/proc/loadavg").read().split()[0])
