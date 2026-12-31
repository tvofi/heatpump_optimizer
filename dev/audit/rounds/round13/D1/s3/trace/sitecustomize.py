"""Handler tracer (D1-s3): with HANDLER_TRACE=<file>, append one line the first
time a process enters each except-handler body of the integration:
<file>:<except line>\t<exception type>\t<script>. Uses sys.monitoring; edits nothing."""
import os, sys
_out = os.environ.get("HANDLER_TRACE")
if _out and hasattr(sys, "monitoring"):
    import ast
    M = sys.monitoring; TID = 4; _maps = {}
    def _map(fn):
        m = _maps.get(fn)
        if m is None:
            m = _maps[fn] = {}
            try:
                tree = ast.parse(open(fn, encoding="utf-8").read())
            except Exception:
                return m
            for n in ast.walk(tree):
                if isinstance(n, ast.ExceptHandler):
                    m[n.body[0].lineno] = n.lineno
        return m
    def _line(code, line):
        fn = code.co_filename
        if "custom_components/heatpump_optimizer" not in fn:
            return M.DISABLE
        h = _map(fn).get(line)
        if h is None:
            return M.DISABLE
        e = sys.exception()
        if e is not None:
            with open(_out, "a") as f:
                f.write(f"{os.path.basename(fn)}:{h}\t{type(e).__name__}\t{os.path.basename((getattr(sys,'argv',None) or ['?'])[0])}\n")
            return M.DISABLE
    try:
        M.use_tool_id(TID, "handlers"); M.register_callback(TID, M.events.LINE, _line); M.set_events(TID, M.events.LINE)
    except ValueError:
        pass
