"""R11-CARRY-TICK-OWED-P2 harness: do the fire ledger's stamp readers and a roster group's
model-field readers agree, and how many delivery rows name a roster group?

Three arms, each driving the tree's own production symbols, so the same file reads the
defect at the merge base and its absence at the head:

  stamp     a 50-line ledger corpus (leads "", "- ", "FIRED ", "- FIRED "; a stamp at
            three times, with and without seconds and `Z`; a stampless and an impossible
            date line) at a fixed clock. It checks owed_watch.fired raising on the corpus
            first, and every arm then reads the corpus less the impossible date. That
            counts lines where sweep_gantt.recent_fired or verdict_audit.recent_lines
            keeps a line that owed_watch.fired's stamp does not put inside the caller's
            own 12 h window, or the reverse. A caller that raises prints `raised` and is
            read on the corpus less the impossible date.

  model     every group of every dev/programme/rosters/wave-r*-groups.json: groups where
            review_strength.fixer_of differs from cloud_dispatch.resolve_model("fixer")
            (a refusal read as "none"); the second count names plan_table's models column
            against cloud_dispatch's fixer model.

  rows      dev/programme/delivery/*.md resolved to a roster group: by
            review_strength.row_group where the tree has it, else the base rule (the first
            GROUP_RE match looked up whole).

Run from a worktree root (any tree):
  python3 -I dev/audit/harnesses/tick_owed_p2_readers.py
"""
import datetime as dt
import importlib.util
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd()
SEAT = ROOT / "tools/audit/seat"
sys.path.insert(0, str(SEAT))


def load(name):
    spec = importlib.util.spec_from_file_location(name, SEAT / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ow, sg, va, rs, cd, pt = (load(n) for n in ("owed_watch", "sweep_gantt", "verdict_audit",
                                            "review_strength", "cloud_dispatch", "plan_table"))
NOW = dt.datetime(2026, 11, 6, 12, 0, tzinfo=dt.timezone.utc)
HOURS = 12
corpus = [f"{lead}2026-11-{dhm}{sec}{z} FIRED #9" for lead in ("", "- ", "FIRED ", "- FIRED ")
          for dhm in ("06T10:00", "05T20:30", "06T03:00") for sec in ("", ":15") for z in ("Z", "")]
corpus += ["FIRED no stamp #9", "2026-13-06T10:00Z FIRED #9"]


def ledger(lines):
    with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False) as fh:
        fh.write("\n".join(lines) + "\n")
    try:
        return dict((l, w) for w, l in ow.fired(fh.name))
    finally:
        os.unlink(fh.name)


try:
    stamped = ledger(corpus)
    print("stamp owed_watch.fired: reads all 50 lines")
except ValueError as e:  # the base's fired() raises on an impossible date
    print(f"stamp owed_watch.fired: raised ValueError ({e}); the arms below read without the impossible date")
    corpus = [l for l in corpus if not l.startswith("2026-13")]
    stamped = ledger(corpus)
want = {l for l, w in stamped.items() if w and w >= NOW - dt.timedelta(hours=HOURS)}


def kept(fn, lines):
    try:
        return set(fn(lines)), ""
    except Exception as e:  # noqa: BLE001 -- the base's verdict_audit raises on an impossible date
        sane = [l for l in lines if not l.startswith("2026-13")]
        return set(fn(sane)), f" (raised {type(e).__name__}; read without the impossible date)"


for name, fn in (("sweep_gantt.recent_fired", lambda ls: sg.recent_fired(ls, NOW)),
                 ("verdict_audit.recent_lines", lambda ls: va.recent_lines(ls, NOW.timestamp()).splitlines())):
    got, note = kept(fn, corpus)
    print(f"stamp {name}: {len(got ^ want)} of {len(corpus)} lines disagree with owed_watch.fired{note}")

every = [g for r in sorted((ROOT / "dev/programme/rosters").glob("wave-r*-groups.json"))
         for g in json.loads(r.read_text())["groups"]]


def dispatched(g):
    try:
        return cd.resolve_model("fixer", g)[0]
    except cd.Refusal:
        return "none"


off = [g["group"] for g in every if rs.fixer_of(g) != dispatched(g)]
print(f"model review_strength.fixer_of vs cloud_dispatch.resolve_model: {len(off)} of {len(every)} groups disagree"
      + (f": {' '.join(off)}" if off else ""))
off_pt = []
for g in every:
    row = next(l for l in pt.detail({"repo": "r", "session": "s", "groups": [dict(g, after=[])]}, {}).splitlines()
               if l.startswith(f"| {g['group']} "))
    if row.split("|")[6].strip().split("/")[0] != (dispatched(g) if dispatched(g) != "none" else "-"):
        off_pt.append(g["group"])
print(f"model plan_table models column vs cloud_dispatch.resolve_model: {len(off_pt)} of {len(every)} groups disagree")

groups = {g["group"]: g for g in every}
GROUP_RE = re.compile(rf"\b({sys.modules['roster_lib'].GROUP_NAME})\b")


def base_rule(row, groups):
    m = GROUP_RE.search(row)
    return groups.get(m[1]) if m else None


rule = getattr(rs, "row_group", None) or base_rule
rows = sorted((ROOT / "dev/programme/delivery").glob("*.md"))
hit = sum(rule(f.read_text(), groups) is not None for f in rows)
moved = sum((base_rule(f.read_text(), groups) or {}).get("group") not in (None, (rule(f.read_text(), groups) or {}).get("group"))
            for f in rows)
print(f"rows {'row_group' if rule is not base_rule else 'base rule'}: {hit} of {len(rows)} delivery rows name a roster group; "
      f"{moved} a base-resolved row now reads as another group")
