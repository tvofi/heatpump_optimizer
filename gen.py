#!/usr/bin/env python3
"""Generate the round 13 roster queue. Usage: gen.py INPUTDIR OUTDIR REPO
INPUTDIR holds live.json, draft.json, plan.json, routes.tsv, table.tsv."""
import collections, csv, json, os, re, shlex, subprocess, sys
from pathlib import Path

inp, out, repo = map(Path, sys.argv[1:4])
load = lambda n: json.loads((inp / n).read_text())
L, D, P = load("live.json"), load("draft.json"), load("plan.json")
lg = {g["group"]: g for g in L["groups"]}
dg = {g["group"]: g for g in D["groups"]}
new = [g for g in dg if g not in lg]
both = [g for g in dg if g in lg]
only = [g for g in lg if g not in dg]
rows = list(csv.reader(open(inp / "routes.tsv"), delimiter="\t"))[1:]
routes = {r[1]: r for r in rows if r[0] == "carry"}
table = list(csv.DictReader(open(inp / "table.tsv"), delimiter="\t"))
MARK = re.compile(r"\[(implemented|moved|dismissed): [^\]]*\]\s*$")
pending = lambda g: [(i, c) for i, c in enumerate(g.get("carry") or []) if not MARK.search(c)]
(out / "files").mkdir(parents=True, exist_ok=True)
q, notes = [], collections.defaultdict(list)


def line(*a):
    q.append(" ".join(shlex.quote(str(x)) for x in a))


def afile(name, text):
    (out / "files" / name).write_text(text)
    return f"@files/{name}"


def live_pointer(c):
    """A draft carry that only points at a live carry (GROUP#i: reason)."""
    m = re.match(r"([\w.-]+)#(\d+): ", c)
    return bool(m and m.group(1) in lg and int(m.group(2)) < len(lg[m.group(1)].get("carry") or []))


# ---- destinations of the open carries of the live-only groups
holder = collections.defaultdict(list)
for g, v in dg.items():
    for f in v.get("findings") or []:
        holder[f].append(g)
plan_into = {r["id"]: r["into"] for r in P["open_groups"]}
moves, dismiss, unrouted = [], [], []
for g in only:
    for i, text in pending(lg[g]):
        r = routes.get(f"{g}#{i}")
        if r is None:
            unrouted.append((g, i)); continue
        state, into, reason = r[3], r[4], r[5]
        if state == "live" and into:
            moves.append((g, i, text, into, "routed"))
        elif state == "joins":
            m = re.match(r"(D\d+-[\w]+-\d+)", reason)
            h = holder.get(m.group(1), []) if m else []
            if h:
                moves.append((g, i, text, h[0], "joins " + m.group(1)))
            else:
                unrouted.append((g, i))
        elif state == "obsolete":
            dismiss.append((g, i, text, reason))
        else:
            unrouted.append((g, i))

# ---- stages: destinations must receive carries and hosts must take folds
CLOSED_DEST = ("done", "rca-done", "absorbed", "refused", "deferred", "carries-open", "refuted")
hosts = {plan_into.get(g) for g in only} - {None}
dests = {m[3] for m in moves} | hosts
stage = lambda g: (lg[g].get("resume") or {}).get("stage")
reopen = [g for g in both if stage(g) == "carries-open" and dg[g]["resume"]["stage"] == "not-started"]
temporary = [g for g in dests if g in lg and g not in reopen and stage(g) in CLOSED_DEST]
for g in reopen + sorted(temporary):
    line("set-stage", g, "not-started")

# ---- new groups, dependencies first
done, order = set(lg), []


def visit(g, seen=()):
    if g in done:
        return
    assert g not in seen, ("cycle", seen, g)
    for a in dg[g].get("after") or []:
        visit(a, seen + (g,))
    done.add(g); order.append(g)


for g in new:
    visit(g)
for g in order:
    e = dict(dg[g])
    ptr = [c for c in e.get("carry") or [] if live_pointer(c)]
    e["carry"] = [c for c in e.get("carry") or [] if not live_pointer(c)]
    notes["pointers_dropped"] += [(g, c) for c in ptr]
    notes["new_text_carries"] += [(g, c) for c in e["carry"]]
    line("append-group", g, afile(f"group-{g}.json", json.dumps(e, indent=1)),
         "--reason", "round 13 approved plan (plan/r13 e4dd4e526)")

# ---- the 30 shared groups
tree = set(subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", "origin/main"],
                          capture_output=True, text=True, check=True).stdout.split("\n"))
dirs = {"/".join(p.split("/")[:i]) for p in tree for i in range(1, p.count("/") + 1)}
NO_OP = ("findings", "adr", "architect_note", "classes", "design", "seam", "wave", "lane", "model",
         "merged", "severity", "owner_gate", "prework", "fitness", "rca", "fixes", "effort", "fixture",
         "fixerModel", "reviewerModel")
unsettable = {}
sys.path.insert(0, str(repo / "tools/audit/seat"))
from roster_lib import KINDS
for g in both:
    a, b = lg[g], dg[g]
    u = {k: b[k] for k in NO_OP if k in b and a.get(k) != b.get(k)}
    if u:
        unsettable[g] = u
    if a.get("after") != b.get("after"):
        line("set-after", g, ",".join(b["after"]) or "-")
    if a.get("brief") != b.get("brief"):
        line("edit-brief", g, afile(f"brief-{g}.txt", b["brief"]))
    if a.get("files") != b.get("files") or a.get("hot_files") != b.get("hot_files"):
        args = ["set-files", g]
        if a.get("files") != b.get("files"):
            have = [f for f in b.get("files") or [] if f in (a.get("files") or []) or f in tree or (f.endswith("/") and f[:-1] in dirs)]
            notes["files_not_on_main"] += [(g, f) for f in b.get("files") or [] if f not in have]
            args += ["", "--set-files", ",".join(have) or "-"]
        else:
            args += [""]
        if a.get("hot_files") != b.get("hot_files"):
            args += ["--set-hot", ",".join(os.path.basename(f) for f in b.get("hot_files") or []) or "-"]
        line(*args)
    if a.get("size") != b.get("size"):
        line("set-size", g, b["size"])
    for k in ("source", "class", "kind"):
        if a.get(k) != b.get(k):
            if k == "kind" and b[k] not in KINDS:
                unsettable.setdefault(g, {})[k] = b[k]
                continue
            line("set-field", g, k, b[k])
    for n in sorted(set(a.get("issues") or []) - set(b.get("issues") or [])):
        line("unwire-issue", g, n)
        notes["unwired"].append((g, n))
    for k, v in (b.get("resume") or {}).items():
        # fill only what the live resume leaves empty; stage is handled above
        if k == "next_step" and v and not (a.get("resume") or {}).get(k):
            line("set-resume", g, v, "--field", k)
    for c in b.get("carry") or []:
        if c in (a.get("carry") or []):
            continue
        if live_pointer(c):
            notes["pointers_dropped"].append((g, c))
        else:
            notes["new_text_carries"].append((g, c))
            line("append-carry", g, afile(f"carry-new-{len(notes['new_text_carries'])}.txt", c))

# ---- move, then mark
seen_text = collections.defaultdict(set)
for g in list(dg) :
    seen_text[g] |= set((lg.get(g) or {}).get("carry") or [])
for g, c in notes["new_text_carries"]:
    seen_text[g].add(c)


def match_of(g, i):
    """A one-line substring selecting carry i of group g alone."""
    cs = lg[g]["carry"]; t = cs[i]
    for part in sorted(re.split(r"[\n\r'\"\\`]", t), key=len, reverse=True):
        part = part.strip()
        for start in range(0, max(1, len(part) - 40), 40):
            for n in (60, 120, 300, len(part)):
                x = part[start:start + n].strip()
                if len(x) > 8 and not x.startswith("-") and sum(x in c for c in cs) == 1:
                    return x
    raise SystemExit(f"no unique match for {g}#{i}")


carried = []
for g, i, text, into, why in moves:
    t = text.strip()
    if t in seen_text[into]:
        t = f"{t} (also carried by {g}, carry {i})"
        notes["suffixed"].append((g, i, into))
    seen_text[into].add(t)
    line("append-carry", into, afile(f"carry-{g}-{i}.txt", t))
    carried.append({"from": g, "index": i, "into": into, "why": why, "text": t})
for g, i, text, into, why in moves:
    line("mark-carry", g, "moved", into, "--match", match_of(g, i))
for g, i, text, reason in dismiss:
    line("mark-carry", g, "dismissed", "round 13 plan: " + reason.replace("]", ")").replace("[", "("),
         "--match", match_of(g, i))

# ---- wire-issue per finding
have = {g: set(dg[g].get("issues") or []) for g in new}
for g in both:
    have[g] = set(lg[g].get("issues") or []) & set(dg[g].get("issues") or [])
tally = collections.Counter()
for r in table:
    n = r["issue"].strip()
    if not n.isdigit():
        tally["no issue"] += 1; notes["no_issue"].append(r["id"]); continue
    for g in holder[r["id"]]:
        if int(n) in have[g]:
            tally["already in the group"] += 1
        else:
            line("wire-issue", g, n); have[g].add(int(n)); tally["wired"] += 1
for g in both:
    for n in sorted(set(dg[g].get("issues") or []) - have[g]):
        line("wire-issue", g, n); have[g].add(n); tally["wired, draft issue with no finding"] += 1

# ---- settle the 32
for g in only:
    into = plan_into.get(g)
    why = (f"round 13 plan (plan/r13): absorbed into {into}" if into
           else "round 13 plan (plan/r13): done, the planning this group held is delivered")
    old = (lg[g].get("resume") or {}).get("note")
    line("set-resume", g, afile(f"note-{g}.txt", f"{old} | {why}" if old else why), "--field", "note")
    if into:
        line("set-stage", g, "absorbed", "--into", into)
    else:
        line("set-stage", g, "done")
for g in sorted(temporary):
    line("set-stage", g, stage(g))

def phase(ln):
    w = shlex.split(ln)
    if w[0] == "set-stage":
        if w[2] == "not-started":
            return 1
        return 4 if w[2] == "carries-open" else 3
    if w[0] in ("append-carry", "mark-carry", "set-resume") and not (w[0] == "set-resume" and w[-1] == "next_step"):
        return 2
    return 1


for n in (1, 2, 3, 4):
    (out / f"QUEUE-{n}").write_text("\n".join(x for x in q if phase(x) == n) + "\n")
meta = {"new": len(new), "shared": len(both), "live_only": len(only), "lines": len(q),
        "ops": collections.Counter(x.split()[0] for x in q), "moves": len(moves), "dismiss": len(dismiss),
        "unrouted": unrouted, "reopen": reopen, "temporary": sorted(temporary), "wire": tally,
        **{k: v for k, v in notes.items()}}
(out / "META.json").write_text(json.dumps(meta, indent=1))
(out / "CARRY-MOVES.json").write_text(json.dumps(carried, indent=1))
(out / "NOT-SETTABLE.json").write_text(json.dumps(unsettable, indent=1))
print({k: (v if not isinstance(v, list) else len(v)) for k, v in meta.items()}, unrouted[:10])
