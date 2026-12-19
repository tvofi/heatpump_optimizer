"""Harness: archscore gate.main on a head vector with one metric unmeasured (None). RESULT rc=..."""
import io, contextlib, sys, tempfile
from pathlib import Path
sys.path.insert(0, "tools/audit")
from archscore import gate, score
base = {m: 5 for m in (*score.SCORE_METRICS, *score.GATE_ONLY)}
head = dict(base); m0 = list(score.SCORE_METRICS)[0]; head[m0] = None
calls = iter([base, head]); gate.vector_at = lambda ref: next(calls)
gate.subprocess.run = lambda *a, **k: type("R", (), {"stdout": "HEAD\n"})()
gate.score.report = lambda b, h: ""
body = Path(tempfile.mkdtemp()) / "b.md"; body.write_text("")
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    rc = gate.main(["gate.py", "--base", "X", "--head", "Y", "--body", str(body)])
print(buf.getvalue().strip().splitlines()[-1]); print(f"RESULT rc={rc} unmeasured={m0}")
