import subprocess, sys, shutil, os, pathlib
H = pathlib.Path(os.environ["HOME"]) / "s/head"
MUT = [
 ("A group_model legacy-before-table", "tools/audit/seat/roster_lib.py",
  '    for field, val in ((f"model.{role}", model.get(role) if isinstance(model, dict) else None),\n                       ("model", model if role == "fixer" and isinstance(model, str) else None),\n                       (f"{role}Model", group.get(f"{role}Model"))):',
  '    for field, val in ((f"{role}Model", group.get(f"{role}Model")), (f"model.{role}", model.get(role) if isinstance(model, dict) else None),\n                       ("model", model if role == "fixer" and isinstance(model, str) else None)):', ["roster_lib","cloud_dispatch","plan_table","review_strength"]),
 ("B string model for every role", "tools/audit/seat/roster_lib.py",
  'model if role == "fixer" and isinstance(model, str)', 'model if isinstance(model, str)', ["roster_lib","cloud_dispatch"]),
 ("C fire_stamp no except", "tools/audit/seat/owed_watch.py",
  "    except ValueError:\n        return None\n", "    except KeyError:\n        return None\n", ["owed_watch","sweep_gantt","verdict_audit"]),
 ("D FIRED_STAMP drop FIRED lead", "tools/audit/seat/owed_watch.py",
  r'(?:FIRED )?(\d{4}', r'(\d{4}', ["owed_watch","sweep_gantt","verdict_audit"]),
 ("E row_group exact only", "tools/audit/seat/review_strength.py",
  "range(len(parts), 1, -1)", "range(len(parts), len(parts) - 1, -1)", ["review_strength"]),
 ("F row_group shortest prefix first", "tools/audit/seat/review_strength.py",
  "range(len(parts), 1, -1)", "range(2, len(parts) + 1)", ["review_strength"]),
 ("G row_group first match only", "tools/audit/seat/review_strength.py",
  "                return groups[\"-\".join(parts[:k])]\n    return None", "                return groups[\"-\".join(parts[:k])]\n        return None\n    return None", ["review_strength"]),
 ("H recent_fired > not >=", "tools/audit/seat/sweep_gantt.py", "and w >= cut]", "and w > cut]", ["sweep_gantt"]),
 ("I model_refusal never refuses", "tools/audit/seat/cloud_dispatch.py",
  "    if not ruled or _family(model) == _family(ruled):", "    if True or not ruled or _family(model) == _family(ruled):", ["cloud_dispatch"]),
 ("J plan_table roles swapped", "tools/audit/seat/plan_table.py", 'for r in ("fixer", "reviewer")', 'for r in ("reviewer", "fixer")', ["plan_table"]),
 ("K verdict_audit >= to >", "tools/audit/seat/verdict_audit.py", "w.timestamp() >= cut]", "w.timestamp() > cut]", ["verdict_audit"]),
]
for name, f, old, new, tests in MUT:
    p = H / f; src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new))
    res = []
    try:
        for t in tests:
            r = subprocess.run([sys.executable, "-I", f"tools/audit/seat/{t}.py", "--self-test"], cwd=H, capture_output=True, text=True, timeout=230)
            tail = (r.stdout + r.stderr).strip().splitlines()[-1:] 
            res.append(f"{t}:rc{r.returncode}:{tail[0][:110] if tail else ''}")
    finally:
        p.write_text(src)
    killed = any(":rc0:" not in x or " 0 failed" not in x for x in res)
    print(("KILLED  " if killed else "SURVIVED"), name, "|", " ; ".join(res), flush=True)
