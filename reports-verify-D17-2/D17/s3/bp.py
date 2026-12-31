"""A small Home Assistant automation engine for the five shipped blueprints (seat D17-s3).

Not a harness by itself. The YAML is read from blueprints/automation/ unchanged:
inputs, variables, triggers (state+attribute, numeric_state, event, time),
conditions, choose and service actions, rendered by Jinja2 with the handful of
Home Assistant template functions the blueprints use. Jinja2 is taken from the
interpreter, else pip-installed once into a private directory under $TMPDIR.
"""
import ast, os, re, sys  # noqa: E401
from datetime import datetime
import yaml
try:
    import jinja2
except ModuleNotFoundError:
    import subprocess, tempfile  # noqa: E401
    _t = os.path.join(tempfile.gettempdir(), f"d17s3-jinja-{os.getuid()}")
    if not os.path.isdir(os.path.join(_t, "jinja2")):
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--target", _t, "jinja2==3.1.6"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sys.path.append(_t)
    import jinja2
from jinja2.sandbox import SandboxedEnvironment

DIR = "blueprints/automation"


class Input(str):
    pass


class _L(yaml.SafeLoader):
    pass


_L.add_constructor("!input", lambda l, n: Input(l.construct_scalar(n)))


class NS(dict):
    """A dict read by attribute too, as Home Assistant's trigger data is in a template."""
    __getattr__ = lambda s, k: s[k] if k in s else jinja2.Undefined(name=k)  # noqa: E731


class Snap:
    """A state object: unavailable entities publish no extra attributes, as Entity.async_write_ha_state does."""

    def __init__(self, state, attributes):
        self.state, self.attributes = state, attributes


def snap(ent, kind="sensor"):
    if ent is None or not ent.available:
        return Snap("unavailable", {})
    v = ent.native_value if kind == "sensor" else ("on" if ent.is_on else "off")
    return Snap("unknown" if v is None else str(v), dict(getattr(ent, "extra_state_attributes", None) or {}))


class Automation:
    def __init__(self, name, now, **inputs):
        self.doc = yaml.load(open(os.path.join(DIR, name)), _L)
        self.now, self.states, self.calls = now, {}, []
        self.inputs = {k: v.get("default") for k, v in self.doc["blueprint"]["input"].items()}
        self.inputs.update(inputs)
        self.doc = self._in(self.doc)
        e = self.env = SandboxedEnvironment()
        ts = lambda x: (x if isinstance(x, datetime) else datetime.fromisoformat(str(x))).timestamp()  # noqa: E731
        e.globals.update(now=lambda: self.now(), as_timestamp=ts, state_attr=lambda i, a: (self.states[i].attributes.get(a) if i in self.states else None),
                         states=lambda i: self.states[i].state if i in self.states else "unknown", device_attr=lambda d, a: "Pixel 9 Pro",
                         today_at=lambda s: self.now().replace(hour=int(s[:2]), minute=int(s[3:5]), second=0, microsecond=0))
        e.filters.update(slugify=lambda s: re.sub(r"[^a-z0-9]+", "_", str(s).lower()).strip("_"),
                         timestamp_custom=lambda t, f: datetime.fromtimestamp(t, self.now().tzinfo).strftime(f),
                         round=lambda v, n=0, default=None: default if not isinstance(v, (int, float)) and default is not None else (round(float(v)) if n == 0 else round(float(v), n)))

    def _in(self, o):
        if isinstance(o, Input):
            return self.inputs[str(o)]
        if isinstance(o, dict):
            return {k: self._in(v) if k != "blueprint" else v for k, v in o.items()}
        return [self._in(v) for v in o] if isinstance(o, list) else o

    def render(self, t, v):
        if not isinstance(t, str) or "{" not in t:
            return t
        out = self.env.from_string(t).render(**v).strip()
        if t.strip() == "{{ trigger.event.data }}":
            return v["trigger"].event.data
        try:
            return ast.literal_eval(out)
        except (ValueError, SyntaxError):
            return out

    def cond(self, c, v):
        if isinstance(c, str):
            return self.render(c, v) in (True, "true", "True", 1)
        if c["condition"] == "or":
            return any(self.cond(x, v) for x in c["conditions"])
        if c["condition"] == "and":
            return all(self.cond(x, v) for x in c["conditions"])
        if c["condition"] == "trigger":
            return v["trigger"].get("id") == c["id"]
        if c["condition"] == "numeric_state":
            return self._num(self.states.get(c["entity_id"]), c)
        raise NotImplementedError(c)

    @staticmethod
    def _num(s, c):
        try:
            x = float(s.state)
        except (AttributeError, ValueError):
            return False
        return ("above" not in c or x > float(c["above"])) and ("below" not in c or x < float(c["below"]))

    def fire(self, trig):
        v = {"trigger": NS(trig)}
        for k, t in (self.doc.get("variables") or {}).items():
            v[k] = self._windows(k, t, v)
        if all(self.cond(c, v) for c in self.doc.get("condition") or []):
            self._run(self.doc["action"], v)

    def _windows(self, k, t, v):
        if isinstance(t, str) and "cheaper_windows" in t:
            return [NS(w) for w in (self.env.globals["state_attr"](v["wood_sensor"], "cheaper_windows") or [])]
        return self.render(t, v)

    def _run(self, seq, v):
        for a in seq:
            if "variables" in a:
                v = {**v, **{k: self.render(t, v) for k, t in a["variables"].items()}}
            elif "choose" in a:
                for o in a["choose"]:
                    if all(self.cond(c, v) for c in o["conditions"]):
                        self._run(o["sequence"], v)
                        break
                else:
                    self._run(a.get("default") or [], v)
            else:
                self.calls.append((self.render(a.get("service") or a.get("action"), v),
                                   {k: self.render(x, v) for k, x in {**(a.get("data") or {}), **(a.get("target") or {})}.items()}))

    # -- triggers
    def state(self, eid, new):
        old = self.states.get(eid)
        self.states[eid] = new
        for t in self.doc["trigger"]:
            if t.get("entity_id") != eid:
                continue
            if t["platform"] == "state":
                a = t["attribute"]
                if (old.attributes.get(a) if old else None) == new.attributes.get(a):
                    continue
                self.fire({"id": t.get("id"), "from_state": old, "to_state": new})
            elif t["platform"] == "numeric_state" and self._num(new, t) and not self._num(old, t) and old is not None:
                self.fire({"id": t.get("id"), "from_state": old, "to_state": new})

    def event(self, etype, data):
        if any(t.get("event_type") == etype for t in self.doc["trigger"]):
            self.fire({"event": NS(event_type=etype, data=NS(data))})

    def at(self, tid):
        self.fire({"id": tid})

    def take(self):
        out, self.calls = self.calls, []
        return out
