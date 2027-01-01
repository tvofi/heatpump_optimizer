"""D3-s1 round 13: puts one mutant in force in every interpreter a check starts (the solve worker).

D3S1_MUT=JSON {file, line, old, new}: the package module at `file` is compiled from the mutant's text.
D3S1_TRACE=PATH: each package line executed is appended to PATH once per interpreter.
With neither set it does nothing. Loaded through PYTHONPATH, which coordinator.py:_worker_env hands on.
"""
import json, os, sys
_m, _t = os.environ.get("D3S1_MUT"), os.environ.get("D3S1_TRACE")
if _m:
    import importlib._bootstrap_external as _be
    _d = json.loads(_m); _f = os.path.realpath(_d["file"]); _o = _be.SourceLoader.get_code
    def _get(self, name):
        p = self.get_filename(name)
        if os.path.realpath(p) != _f:
            return _o(self, name)
        ls = open(_f).read().split("\n")
        assert ls[_d["line"] - 1] == _d["old"]
        ls[_d["line"] - 1] = _d["new"]
        return compile("\n".join(ls), p, "exec", dont_inherit=True)
    _be.SourceLoader.get_code = _get
if _t:
    _fd = os.open(_t, os.O_WRONLY | os.O_CREAT | os.O_APPEND); _P = "/custom_components/heatpump_optimizer/"
    _mon = sys.monitoring; _mon.use_tool_id(2, "d3s1-worker")
    def _line(code, line):
        f = code.co_filename
        if _P in f:
            os.write(_fd, f"{f.rsplit('/', 1)[1]}:{line}\n".encode())
        return _mon.DISABLE
    _mon.register_callback(2, _mon.events.LINE, _line); _mon.set_events(2, _mon.events.LINE)
