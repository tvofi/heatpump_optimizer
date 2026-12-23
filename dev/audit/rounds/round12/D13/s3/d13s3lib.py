"""Shared readers for D13-s3's harnesses (not a harness): the window fetch_window.py cached."""
import importlib.util, json, lzma, os, resource, sys, time
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "tests/layout.py").is_file())
BASE = "3b7bae2f984dbdc4b29666e326816db30af4c2ce"

def load(rel, name):
    p = ROOT / rel
    sys.path.insert(0, str(p.parent))
    s = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m); return m

PACKED = Path(__file__).resolve().with_name("window.json.xz")
F = ("id", "name", "conclusion", "started_at", "completed_at", "suite")

def pack(w, to=PACKED):
    """Write the part of a cache directory the harnesses read as one file."""
    keep = {"shas.json"} | {f"{k}-{s}.json" for s in w.shas for k in ("cr", "pl")}
    for n, p in w.prs.items():
        keep |= {f"cr-{p['head']}.json", f"ld-{p['head']}.json", f"pc-{n}.json"}
        m = {f"cr-{x['sha']}.json" for x in w.j(f"pc-{n}.json")}
        if all(w.has(k) for k in m): keep |= m
    out = {}
    for k in sorted(k for k in keep if w.has(k)):
        v = w.j(k)
        out[k] = [[r[x] for x in F] for r in v] if k[:3] == "cr-" else [r["id"] for r in v] if k[:3] == "ld-" else \
            [x["sha"] for x in v] if k[:3] == "pc-" else v
    to.write_bytes(lzma.compress(json.dumps(out, separators=(",", ":")).encode(), preset=6))

def unpack(d):
    for k, v in d.items():
        if k[:3] == "cr-": d[k] = [dict(zip(F, r)) for r in v]
        elif k[:3] == "ld-": d[k] = [{"id": i} for i in v]
        elif k[:3] == "pc-": d[k] = [{"sha": s} for s in v]
    return d

class Window:
    """First-parent commits oldest first; `prs` = {number: pull} for commits a merged PR to main made."""
    def __init__(self, cache):
        self.c = Path(cache); self.d = None
        if self.c.is_file():
            self.d = unpack(json.loads(lzma.decompress(self.c.read_bytes())))
        d = self.j("shas.json", {}) if self.d else json.loads((self.c / "shas.json").read_text())
        self.since, self.until = d["since"], d["until"]; self.shas = d["shas"][::-1]
        self.prs = {}
        for s in self.shas:
            v = self.j(f"pl-{s}.json")
            for p in v or []:
                if p["merged_at"] and p["merge_commit_sha"] == s and p["base"] == "main":
                    self.prs[p["number"]] = p
    missing = ()
    def has(self, name):
        return name in self.d if self.d is not None else (self.c / name).exists()
    def j(self, name, default=None):
        if self.d is not None:
            if name in self.d: return self.d[name]
            self.missing = (*self.missing, name); return default
        p = self.c / name
        if not p.exists():
            self.missing = (*self.missing, name); return default
        return json.loads(p.read_text())
    def runs(self, sha):
        return self.j(f"cr-{sha}.json")

def R(n, v, u=""):
    print(f"RESULT {n}={json.dumps(v, separators=(',', ':')) if isinstance(v, (dict, list)) else v} {u}".rstrip())

def blocks(w, cells=7):
    """{cell: [numbers]}: the window cut into equal spans by merge-commit order, for leave-one-out."""
    ns = [n for s in w.shas for n, p in w.prs.items() if p["merge_commit_sha"] == s]
    k = -(-len(ns) // cells); return [ns[i:i + k] for i in range(0, len(ns), k)]

def loo(name, cells, favour=max):
    """cells: [(numerator, denominator)]. The range across cells and the pooled ratio without the most favourable."""
    v = [a / b for a, b in cells if b]; i = max(range(len(cells)), key=lambda i: (cells[i][0] / cells[i][1]) * (1 if favour is max else -1))
    rest = [c for j, c in enumerate(cells) if j != i]
    R(f"{name}_loo", {"cells": len(v), "min": round(min(v), 3), "max": round(max(v), 3),
                      "drop_most_favourable": round(sum(a for a, _ in rest) / sum(b for _, b in rest), 3)})

def footer(w=None):
    if w: R("cache_missing", len(set(w.missing)), "count")
    R("thread_factor", 1.0); R("load1", round(os.getloadavg()[0], 2))
    R("swapins", resource.getrusage(resource.RUSAGE_SELF).ru_nswap); R("baseline_sha", BASE)
