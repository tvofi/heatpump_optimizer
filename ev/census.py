"""Reviewer-built: would this head's rule have refused main's own past moves of recorded_at?
usage: census.py <clone at the head> [<main sha>]"""
import sys, pathlib, subprocess
R = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(R / "tests")); import structure as s
rel = "tests/structure_budgets.json"
c = s._git_out("rev-list", "--first-parent", "-300", (sys.argv[2:] or ["HEAD"])[0], "--", rel).split()
moved = refused = 0
for sha in c:
    par = (s._git_out("rev-parse", "--verify", "--quiet", sha + "^1") or "").strip()
    new, old = s.budget_table_at(sha)[0], (s.budget_table_at(par)[0] if par else None)
    if not new or not old or new.get("recorded_at") == old.get("recorded_at"): continue
    moved += 1; a, b = new["recorded_at"], old["recorded_at"]
    why = [s.recorded_at_moved(a, b)]
    ns, ne = s.settled_rows(a, par); os_, _ = s.settled_rows(b, par)
    if ns is None: why.append(ne)
    elif os_ is not None:
        lost = sorted((set(new) & os_) - ns - {"recorded_at"})
        if lost: why.append(f"would unsettle {lost}")
    why = [w for w in why if w]
    if why: refused += 1; print("RESULT refused", sha[:12], why)
print(f"RESULT {len(c)} commits, {moved} move recorded_at, {refused} refused")
