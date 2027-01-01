"""D3-s1 round 13: puts one mutant in force in every interpreter a check starts (the solve worker).

D3S1_MUT=JSON [{file, line, old, new}, ...]: the package module at `file` is compiled from the mutants' text.
D3S1_TRACE=PATH: each package line executed is appended to PATH once per interpreter.
With neither set it does nothing. Loaded through PYTHONPATH, which coordinator.py:_worker_env hands on.
"""
import json, os, sys
_m, _t = os.environ.get("D3S1_MUT"), os.environ.get("D3S1_TRACE")
if _m:
    import importlib._bootstrap_external as _be
    _d = json.loads(_m); _d = [_d] if isinstance(_d, dict) else _d; _fs = {os.path.realpath(x["file"]) for x in _d}; _o = _be.SourceLoader.get_code
    def _get(self, name):
        p = self.get_filename(name)
        if (f := os.path.realpath(p)) not in _fs:
            return _o(self, name)
        ls = open(f).read().split("\n")
        for x in _d:
            if os.path.realpath(x["file"]) == f:
                assert ls[x["line"] - 1] == x["old"]
                ls[x["line"] - 1] = x["new"]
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
