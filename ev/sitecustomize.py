import os, sys
_t, _o = os.environ.get("HITS_TARGETS"), os.environ.get("HITS_OUT")
if _t and _o:
    _want = {}
    for _l in open(_t):
        _f, _n, _i = _l.split()
        _want.setdefault((_f, int(_n)), []).append(_i)
    _m = sys.monitoring
    def _line(code, line, _w=_want, _o=_o, _m=_m):
        k = code.co_filename.find("custom_components/heatpump_optimizer/")
        if k >= 0:
            for i in _w.get((code.co_filename[k:], line), ()):
                with open(_o, "a") as f:
                    f.write(i + "\n")
        return _m.DISABLE
    _m.use_tool_id(3, "d3hits")
    _m.register_callback(3, _m.events.LINE, _line)
    _m.set_events(3, _m.events.LINE)
