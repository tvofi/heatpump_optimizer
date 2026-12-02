import sys; from pathlib import Path
sys.path.insert(0, "tools/pr"); import ci_predict as c
root=Path("."); 
for f in sys.argv[1:]:
    t=Path(f).read_text()
    try: r=c.pinned_runs(t, root); print(f, "ok", len(r))
    except Exception as e: print(f, "RAISE", type(e).__name__, e)
