"""C5 with an own splitter. argv[1]: tree root. Metric: comment units (text_ledger's unit list, which D5-criteria names)
holding a sentence over 40 words. A word is a token holding a letter or digit. A paragraph ends at a blank comment line,
a list marker, or a line indented 3+ spaces beyond the unit's prose (usage blocks); a sentence ends at . ! ? before a space."""
import ast, re, sys, json
from pathlib import Path
sys.dont_write_bytecode = True
root = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / "tools/audit"))
import text_ledger
names = "n_dropped_refresh n_finally_return n_leaf_imports_solver n_mode_coupled_write n_silent_zero n_solve_recompute n_stale_step_actuation n_staleness n_step_grid n_swallowed_failure n_uncleared_issue p11_write_record p1_nonfinite_input p2_fact_twice ratchet".split()
files = [f"tools/audit/classes/{n}.py" for n in names] + [f"tools/audit/seat/{n}" for n in ("bus.sh", "mutant_run.py", "nightly_ha_local.sh")]
units = text_ledger.enumerate_units(root, files, "D5")
def paras(t):
    cur, out = [], []
    lines = t.splitlines()
    inds = [len(x) - len(x.lstrip()) for x in (re.sub(r"^\s*#[!:]? ?", "", r) for r in lines[1:]) if x.strip()]
    base = min(inds) if inds else 0
    for i, raw in enumerate(lines):
        s = re.sub(r"^\s*#[!:]? ?", "", raw).rstrip()
        s2 = s.strip().strip('"')
        ind = len(s) - len(s.lstrip())
        brk = not s2 or re.match(r"([-*•]|\d+[.)]|\([a-z0-9]\))\s", s2)
        code = i and s2 and ind >= base + 3
        table = len(re.findall(r"\S {2,}\S", s2)) >= 1 and not re.search(r"[.!?]  \S", s2)
        code = code or table
        if brk or code:
            out.append(cur); cur = []
        if s2 and not code: cur.append(s2)
    out.append(cur)
    return [" ".join(p) for p in out if p]
hit = []
for uid, line, kind, t in units:
    best = (0, "")
    for p in paras(t):
        for s in re.split(r"(?<=[.!?])[\"')`]*\s+", p):
            n = sum(1 for w in s.split() if re.search(r"[A-Za-z0-9]", w))
            if n > best[0]: best = (n, s)
    if best[0] > 40: hit.append((uid, line, best[0], best[1]))
print("units", len(units), "long", len(hit))
json.dump(hit, open(sys.argv[2], "w"))
