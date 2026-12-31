"""Shared runner for the shipped automation blueprints: loads the YAML, fills inputs with defaults, renders with jinja2.

Not a harness: prints nothing. It reads the blueprint file itself; only Home Assistant's own template helpers
(now, as_timestamp, timestamp_custom, state_attr) and the choose/condition walk are stood in for.
"""
import datetime as dt, pathlib, zoneinfo
import yaml
try:
    from jinja2.nativetypes import NativeEnvironment
except ModuleNotFoundError:  # the audit venv has none: a private copy under the temp root, never the venv
    import atexit, shutil, subprocess, sys, tempfile
    _t = tempfile.mkdtemp(prefix="d4s2-jinja-"); atexit.register(shutil.rmtree, _t, True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", "--target", _t, "jinja2==3.1.6"], check=True)
    sys.path.append(_t)
    from jinja2.nativetypes import NativeEnvironment
TZ = zoneinfo.ZoneInfo("Europe/Stockholm")
class _In(str): pass
class _L(yaml.SafeLoader): pass
_L.add_constructor("!input", lambda l, n: _In(l.construct_scalar(n)))

def load(name, **inputs):
    doc = yaml.load(pathlib.Path(f"blueprints/automation/{name}.yaml").read_text(), _L)
    vals = {k: v.get("default") for k, v in doc["blueprint"]["input"].items()}
    vals.update(inputs)
    def fill(n):
        if isinstance(n, _In): return vals[str(n)]
        if isinstance(n, dict): return {k: fill(v) for k, v in n.items()}
        if isinstance(n, list): return [fill(v) for v in n]
        return n
    return {k: fill(v) for k, v in doc.items() if k != "blueprint"}

class Run:
    def __init__(self, when, states=None):
        self.when, self.states = when.astimezone(TZ), states or {}
        env = self.env = NativeEnvironment()
        env.globals.update(now=lambda: self.when, as_timestamp=lambda v: dt.datetime.fromisoformat(v).timestamp() if isinstance(v, str) else v.timestamp(),
                           state_attr=lambda e, a: (self.states.get(e) or {}).get(a))
        def _round(value, precision=0, method="common", default=None):  # Home Assistant's own round filter takes a default
            try: out = round(float(value), precision)
            except (TypeError, ValueError):
                if default is None: raise
                return default
            return int(out) if precision == 0 else out
        env.filters["round"] = _round
        env.filters["timestamp_custom"] = lambda t, f: dt.datetime.fromtimestamp(t, TZ).strftime(f)
    def r(self, text, ctx):
        if not isinstance(text, str) or ("{{" not in text and "{%" not in text): return text
        out = self.env.from_string(text).render(**ctx)
        return out.strip() if isinstance(out, str) else out
    def ok(self, conds, ctx): return all(str(self.r(c, ctx)).strip() == "True" for c in conds)
    def automation(self, auto, trigger):
        """Every notification the automation sends for one trigger."""
        ctx = {"trigger": trigger}
        for k, v in (auto.get("variables") or {}).items(): ctx[k] = self.r(v, ctx)
        if not self.ok(auto.get("condition") or [], ctx): return []
        return self._seq(auto["action"], ctx)
    def _seq(self, seq, ctx):
        sent = []
        for step in seq:
            if "variables" in step:
                for k, v in step["variables"].items(): ctx[k] = self.r(v, ctx)
            elif "choose" in step:
                for br in step["choose"]:
                    if self.ok(br["conditions"], ctx): sent += self._seq(br["sequence"], ctx); break
            else:
                sent.append({k: self.r(v, ctx) for k, v in step.get("data", {}).items()})
        return sent
