"""Reviewer's harness (built by the reviewer, not the finder's).

Runs <tree>/tests/entities.py whole, records every jinja2 render it makes, then
renders the same real templates once more with a planted `a < b` in the event data.
usage: PYTHONPATH=<jinja2 3.1.6> render_probe.py <tree> <out.json>
"""
import json, os, runpy, sys
import jinja2

tree, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
calls = []
orig = jinja2.Template.render


def render(self, *a, **k):
    rec = {"autoescape": self.environment.autoescape}
    calls.append((self, k, rec))
    try:
        rec["text"] = orig(self, *a, **k)
    except Exception as err:
        rec["error"] = repr(err)
        raise
    return rec["text"]


jinja2.Template.render = render
os.chdir(tree)
sys.path.insert(0, os.path.join(tree, "tests"))
sys.argv = ["tests/entities.py"]
code = 0
try:
    runpy.run_path("tests/entities.py", run_name="__main__")
except SystemExit as e:
    code = e.code
jinja2.Template.render = orig
planted = []
for tpl, k, _ in calls:
    data = {key: ("a < b" if isinstance(v, str) else v) for key, v in k["data"].items()}
    try:
        planted.append(orig(tpl, data=data))
    except Exception as err:
        planted.append(repr(err))
env = calls[0][0].environment if calls else None
special = sorted({c for _, k, _ in calls for v in k["data"].values() for c in str(v) if isinstance(v, str) and c in "&<>'\""})
json.dump({"jinja2": jinja2.__version__, "exit": code, "renders": [r for *_, r in calls], "planted": planted,
           "plant_bare": env and env.from_string("{{ v }}").render(v="a < b"),
           "special_chars_in_string_values": special,
           "special_chars_in_texts": sorted({c for *_, r in calls for c in r.get("text", "") if c in "&<>'\""})},
          open(out, "w"), indent=1, ensure_ascii=False)
