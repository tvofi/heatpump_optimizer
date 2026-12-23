"""Reviewer's probe: drive budget_raise_gate's mandate reader and review gate in <tree>.
usage: mandate_probe.py <tree> <dir with m<id>.json and thread.json>"""
import copy, datetime, importlib.util, inspect, json, sys
from pathlib import Path
tree, data = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(tree/"tests")); spec = importlib.util.spec_from_file_location("brg", tree / "tools/policy/budget_raise_gate.py")
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
thread = [c for p in json.loads((data / "thread.json").read_text()) for c in p]
live = {i: json.loads((data / f"m{i}.json").read_text()) for i in (7761231887, 7995383668, 6893738184)}
W = lambda s: datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
def ask(name, cid, c, th, at):
    ok, why = g.mandate_state(cid, c, th, W(at), at)
    print(f"{name}={'IN-FORCE' if ok else 'REFUSED'} | {why}")
NOW = "2026-12-23T18:00:00Z"
print("-- live comments")
ask("null_current", 7995383668, live[7995383668], thread, NOW)
ask("superseded_7761231887", 7761231887, live[7761231887], thread, NOW)
ask("ended_6893738184", 6893738184, live[6893738184], thread, NOW)
print("-- synthetic, canonical one-line bodies")
def mk(cid, scope="all", start="2026-12-16T06:14Z", until="2027-01-15T06:14Z", created="2026-12-16T06:14:04Z", **kw):
    c = copy.deepcopy(live[7995383668])
    c.update(id=cid, created_at=created, updated_at=created,
             body=f"MANDATE: agents may approve as tvofi, scope {scope}, from {start} until {until}")
    c.update(kw); return c
a, b = mk(9000000001), live[7995383668]
ask("null_plain", a["id"], a, [a], NOW)
ask("canonical_then_later_grant", a["id"], a, [a, b], NOW)
rev = mk(9000000002, body="Mandate 9000000001 is revoked.", created="2026-12-23T14:00:00Z")
ask("revoked", a["id"], a, [a, rev], NOW)
ask("revoked_by_other_account", a["id"], a, [a, {**rev, "user": {"login": "x", "id": 1, "type": "User"}}], NOW)
e = mk(9000000003, until="2026-12-20T00:00Z")
ask("expired", e["id"], e, [e], NOW)
ask("expiry_instant", e["id"], e, [e], "2026-12-20T00:00:00Z")
ask("null_second_before_expiry", e["id"], e, [e], "2026-12-19T23:59:59Z")
ask("before_created", a["id"], a, [a], "2026-12-16T06:14:03Z")
for s in ("budget-raise", "policy", "policy-merge", "nonsense"):
    c = mk(9000000004, scope=s); ask(f"raise_reader_scope_{s}", c["id"], c, [c], NOW)
ed = mk(9000000005, updated_at="2026-12-17T00:00:00Z"); ask("edited", ed["id"], ed, [ed], NOW)
im = mk(9000000006, user={"login": "tvofi", "id": 5, "type": "User"}); ask("impostor", im["id"], im, [im], NOW)
print("constants:", {k: getattr(g, k) for k in dir(g) if k.startswith("MANDATE_COVERS")}, g.AGENT_DECLARED.pattern)
