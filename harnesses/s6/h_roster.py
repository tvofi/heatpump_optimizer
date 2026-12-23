#!/usr/bin/env python3
"""Executed checks for D5-s6-07. usage: python3 out/h_roster.py TREE_ROOT"""
import sys, io, re, ast, inspect, contextlib, json
from pathlib import Path
root = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True
sys.path[:0] = [str(root/"tools/audit/seat"), str(root/"tools/audit"), str(root/"tools/plan"), str(root/"tests")]
import roster_lib as R
src = (root/"tools/audit/seat/roster_lib.py").read_text()
norm = lambda s: " ".join(re.sub(r"(?m)^\s*#:?\s?", "", s).replace("`","").split())
def show(k, q, o): print(f"{k} present={norm(q) in norm(src)} :: {o}")
def call(f):
    try: return f()
    except BaseException as e: return f"{type(e).__name__}: {str(e)[:120]}"
G = lambda n, st=None, **kw: dict(group=n, resume={"stage": st} if st else {}, **kw)
closed = [s for s in ("absorbed","refused","deferred") if not R.is_open(G("x", s))]
show("d0dc", "a group is OPEN while resume.stage not in DONE_STAGES", f"not in DONE_STAGES yet not open: {closed}")
show("1318", "A stage the orchestrator records that is not here keeps the group open (and its after-edges constraining)", f"not in DONE_STAGES, not open: {closed}; gates(absorbed)={R.gates(G('x','absorbed'))} gates(deferred)={R.gates(G('x','deferred'))}")
show("c41d", "is_open, the after-edge closure and the carry destination check read this one set", "gates: " + " ".join(inspect.getsource(R.gates).split())[-120:])
users = {}
for p in sorted((root/"tools").rglob("*.py")):
    if p.name == "roster_lib.py": continue
    for m in re.finditer(r"^.*default_roster_ref\(.*$", p.read_text(), re.M):
        l = m.group(0).strip()
        if re.search(r"\)\[0\]|, _\b\s*=|^_?ref, _ =", l): users[str(p.relative_to(root))] = l[:80]
show("0fac", "The caller prints it; a reader never silently reads a stale roster", f"callers dropping the note: {users}")
rf = getattr(R, "gate_kind")
show("8a7f", "`covered` for one the mandate in force covers", f"gate_kind('waits on the vendor')={call(lambda: rf('waits on the vendor'))}")
show("f6e8", "A gate is `covered` when it names a mandate id or begins with a prefix the mandate in force covers", f"gate_kind('zzz')={call(lambda: rf('zzz'))}")
ro = {"groups": [G("A"), G("B", after=["A"]), G("C", "done", after=["B"])]}
show("7756-open", "over the open groups only", f"depth_of -> {call(lambda: R.depth_of(ro))}")
show("7756-gen", "gen.py refuses it at generation time", f"gen_table_rev3.py/gen.py in tree: {[str(p.relative_to(root)) for n in ('gen_table_rev3.py','gen.py') for p in root.rglob(n)]}")
ro = {"groups": [G("T", files=["f"]), G("SHARE", files=["f"]), G("AFTER", after=["T"]), G("REF", "refused", after=["T"])]}
show("dbd6", "the reverse after-edges, then the groups sharing a file", f"carry consumers={call(lambda: R.carry_consumers(ro,'T'))}; CARRY_CLOSED={R.CARRY_CLOSED}")
others = []
for p in sorted((root/"tools").rglob("*.py")):
    if p.name == "roster_lib.py": continue
    for i, l in enumerate(p.read_text().splitlines(), 1):
        if re.search(r"""\bg\w*(\.get\(|\[)["'](model|fixerModel|reviewerModel)["']""", l): others.append(f"{p.name}:{i}")
show("3729", "The one reader of a group's model field", f"other readers: {others}")
show("c04b", "trailing dots and dashes stripped", "code: " + str(re.findall(r"t\.\w*strip\([^)]*\)", src)))
crit = {R.norm_group("R9-ZZ")}
show("6c06", "a group the roster does not hold is RANK_OTHER", f"dispatch_rank(unheld, critical)={call(lambda: R.dispatch_rank({'groups':[]}, 'R9-ZZ', crit))} RANK_TOP={R.RANK_TOP} RANK_OTHER={R.RANK_OTHER}; sig={call(lambda: inspect.signature(R.dispatch_rank))}")
show("6c06-tiers", "replan.py's tiers without the production split", f"dispatch_rank(R9-MAIN-FIX)={call(lambda: R.dispatch_rank({'groups':[G('R9-MAIN-FIX')]}, 'R9-MAIN-FIX', set()))}; replan MAIN tier lines: " + str([l.strip()[:80] for l in (root/'tools/plan/replan.py').read_text().splitlines() if re.search(r'TIER_|MAIN.?FIX', l)][:6]))
sync = (root/"tools/audit/seat/roster_sync.py").read_text()
show("927b", "`kind` says what may MOVE the word", f"'carries-open' in DISPOSITION={'carries-open' in R.DISPOSITION}; closing_stage(merged, pending carry) refs in roster_sync={[l.strip()[:90] for l in sync.splitlines() if 'closing_stage' in l][:3]}")
show("b20c", "Human dispositions: nothing derives, clears or overwrites one.", "closing_stage src: " + " ".join(inspect.getsource(R.closing_stage).split())[-200:])
writes = sorted(set(re.findall(r"[\"']fixing[\"']", sync)))
show("e411", "plus the two repository-owned working states the reconciler records", f"LIVE_STAGES={R.LIVE_STAGES if hasattr(R,'LIVE_STAGES') else R.LIVE_CLAIM}; 'fixing' literal in roster_sync: {writes}")
import replan
show("3afe", "breaks it at size_hours[...] with a KeyError no gate reads", "replan size_hours raise: " + str([l.strip()[:90] for l in (root/'tools/plan/replan.py').read_text().splitlines() if 'PlanError' in l and 'size' in l.lower()][:3]))
show("3afe-inert", "(tools/plan/ is INERT at tests/closure.py)", f"closures mention replan.py: {sum('tools/plan/replan.py' in v for v in json.loads((root/'tests/closures.json').read_text())['closures'].values())}")
re_ = [l.strip()[:100] for l in (root/"tools/audit/seat/roster_edit.py").read_text().splitlines() if re.search(r"source.*[\"']user[\"']", l)]
show("14b7", "One value is read: OUTSIDE", f"roster_edit source=='user' reads: {re_[:3]}")
show("86c0", "The three views are drawn from the one tuple", "module views over STAGE_KIND: " + str(re.findall(r"^(\w+) = tuple\(w for w, \w+ in STAGE_KIND", src, re.M)))
