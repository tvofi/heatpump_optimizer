"""Reviewer's probe: does the surviving mutant :447 (rel[:-3] -> rel[:-4]) move a count? Run from the checkout root."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, "tools/audit/classes")
src = Path("tools/audit/classes/n_untracked_task.py").read_text()


def seams(text):
    ns = {"__name__": "x"}
    exec(compile(text, "x", "exec"), ns)
    d = Path(tempfile.mkdtemp())
    (d / "sub").mkdir()
    for f in ("ab", "ac"):
        (d / "sub" / f"{f}.py").write_text("def bad(hass, work):\n    hass.async_create_task(work())\n")
    return len(ns["scan"](d)[0])


assert src.count("rel[:-3]") == 1
print("two subpackage modules sub/ab.py and sub/ac.py, one spawn each: head", seams(src),
      "mutant", seams(src.replace("rel[:-3]", "rel[:-4]")))
