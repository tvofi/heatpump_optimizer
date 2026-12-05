"""Probe: a cursor paused by the pre-window mirror (no "window" key) resumed under --full, and under the default."""
import importlib.util, json, sys, tempfile
from pathlib import Path
spec = importlib.util.spec_from_file_location("cm", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for window in ("full", m.DEFAULT_WINDOW):
    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / "r"
        s = m.Stub(n_issues=250)
        s.limit_at = {2: m.Stub.inc(403, [("Retry-After", "600")], '{"message": "You have exceeded a secondary rate limit."}', "gh: (HTTP 403)\n")}
        said = []
        def mk(w):
            return m.Mirror(root, run=s.run, run_bytes=s.run_bytes, git=s.git, http=s.http, new_bare=s.new_bare, sleep=s.sleep,
                            now=lambda: s.clock, repo="o/r", site="https://example.invalid/", say=said.append, window=w)
        mm = mk("full"); mm.scan(["S3"], "x", {})
        cur = json.loads((root / "corpus" / "cursor.json").read_text()) if (root / "corpus" / "cursor.json").exists() else None
        path = next(root.rglob("cursor.json"))
        cur = json.loads(path.read_text()); state = cur["state"]; path.write_text(json.dumps(cur))
        try:
            m2 = mk(window); rc = m2.scan(["S3"], "x", {}); print(f"RESULT window={window} paused_state={state} null: cursor with its window key resume -> rc={rc} state={m2.cur['state']}")
        except Exception as e:
            print(f"RESULT window={window} paused_state={state} null: cursor with its window key resume -> {type(e).__name__}: {e}")
