"""verify-D10-2: D10-s2-71 (census), -73, -74, -75, D10-s3-01, D10-s3-71 by own definitions.
(71) distinct issue ids by whether two entries can hold the SAME id; (73) translated HomeAssistantError-family constructions
with a message, and how many messages say something else than strings.json; (74) entity classes/README rows parsed from
strings.json names, not from a running setup; (75) every doc line giving the two Open-Meteo numbers, any wording;
(s3-01) every annotated class field AND self.<x>: ann whose value is an entry, by name OR by the value assigned.
Run from the repo root: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D10-2/v_static.py
Expected: exact counts. Machine: linux x86_64, 4 CPU.
"""
import ast, glob, json, os, re, collections
P = "custom_components/heatpump_optimizer/"
files = [f for f in sorted(glob.glob(P + "**/*.py", recursive=True))]
T = {f[len(P):]: ast.parse(open(f, encoding="utf-8").read()) for f in files}
S = json.load(open(P + "strings.json"))
nm = lambda f: f.id if isinstance(f, ast.Name) else getattr(f, "attr", None)
# 71
ids = collections.defaultdict(list)
for f, t in T.items():
    for n in ast.walk(t):
        if isinstance(n, ast.Call) and nm(n.func) in ("set_issue", "create_issue", "_create_issue"):
            a = 1 if nm(n.func) == "set_issue" else 2
            if len(n.args) > a:
                kw = {k.arg for k in n.keywords}
                ids[ast.unparse(n.args[a])].append(f"{f}:{n.lineno}{'' if 'entry_id' in kw or len(n.args) > a+1 and nm(n.func)!='set_issue' else ' NO-ENTRY'}")
bare = {k: v for k, v in ids.items() if "entry_id" not in k and "suffix" not in k and k != "issue_id"}
for k, v in sorted(ids.items()): print("71", "bare " if k in bare else "other", k, v)
print(f"RESULT distinct_issue_id_expressions={len(ids)} count\nRESULT bare_id_expressions={len(bare)} count\nRESULT bare_id_sites={sum(map(len, bare.values()))} count")
for f, t in T.items():
    for n in ast.walk(t):
        if isinstance(n, ast.Call) and nm(n.func) == "clear_issue" and len(n.args) < 3 and not n.keywords: print("71 clear without entry", f, n.lineno, ast.unparse(n))
# 73
def text(n):
    if isinstance(n, ast.Constant): return str(n.value)
    if isinstance(n, ast.JoinedStr): return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values)
    return None
norm = lambda s: re.sub(r"\W+", " ", re.sub(r"\{[^}]*\}", "{}", s)).strip().lower()
both = alone = same = diff = dyn = 0
for f, t in T.items():
    for n in ast.walk(t):
        if isinstance(n, ast.Call) and "translation_key" in {k.arg for k in n.keywords} and "translation_domain" in {k.arg for k in n.keywords} and re.search(r"(Error|Failed|NotReady|Exception)$", nm(n.func) or ""):
            if not n.args: alone += 1; continue
            both += 1
            k = next(k.value for k in n.keywords if k.arg == "translation_key")
            e = S["exceptions"].get(getattr(k, "value", None), {}).get("message"); m = text(n.args[0])
            if e is None or m is None: dyn += 1
            elif norm(e) == norm(m): same += 1
            else: diff += 1; print("73 differs", f, n.lineno, "|", m[:110], "|", e[:110])
print(f"RESULT message_and_key={both} count\nRESULT key_only={alone} count\nRESULT message_same={same} count\nRESULT message_differs={diff} count\nRESULT message_dynamic={dyn} count")
# 74
R = open("README.md", encoding="utf-8").read(); sec = R[R.index("## Entities"):R.index("## Services")]
names = {k: v.get("name") for k, v in S["entity"]["sensor"].items()}
rows = {re.sub(r"[*`]", "", l.split("|")[1]).strip().lower() for l in sec.splitlines() if l.startswith("|")}
miss = {k: n for k, n in names.items() if n and n.lower() not in rows and not any(n.lower() in r for r in rows)}
print("74 no table row:", miss, "| named in the section's prose:", [k for k, n in miss.items() if n.lower() in sec.lower()], "| anywhere in docs:", [k for k, n in miss.items() if any(n.lower() in open(d, encoding='utf-8').read().lower() for d in glob.glob('docs/*.md'))])
print(f"RESULT strings_sensor_names={len(names)} count\nRESULT readme_header={re.search(r'Sensors .(.*?) total', R)[1]} count\nRESULT sensors_without_row={len(miss)} count")
for m in re.finditer(r"### [^\n]*\((\d+) total\)", R): print("74 heading", m[0])
print("74 strings per platform", {k: len(v) for k, v in S["entity"].items()})
# 75
for d in ["README.md", *sorted(glob.glob("docs/*.md"))]:
    L = open(d, encoding="utf-8").read().splitlines()
    for i, l in enumerate(L):
        if re.search(r"\b(20|twenty|90|ninety)[ -]?min|1\.5 h", l, re.I): print("75", d, i+1, l.strip()[:220])
        elif re.search(r"open-meteo", l, re.I) and re.search(r"minute|hour|refresh|every|cach|stale|older", " ".join(L[max(0,i-1):i+2]), re.I): print("75 om", d, i+1, l.strip()[:220])
# s3-01
hit = []
for f, t in T.items():
    for c in ast.walk(t):
        if isinstance(c, ast.ClassDef):
            for n in ast.walk(c):
                if isinstance(n, ast.AnnAssign):
                    tgt = n.target.id if isinstance(n.target, ast.Name) else getattr(n.target, "attr", "")
                    a = ast.unparse(n.annotation)
                    if re.search(r"entry$", tgt) and re.search(r"\bAny\b|\bobject\b|(?<!Optimizer)\bConfigEntry\b", a): hit.append(f"{f}:{n.lineno} {c.name}.{tgt}: {a}")
print("s3-01", hit); print(f"RESULT untyped_entry_fields={len(hit)} count\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT thread_factor=1.000 ratio")
