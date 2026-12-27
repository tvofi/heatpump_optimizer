"""R11-CARRY-FIXER-CONTRACT harness: a predicate's input domain, run at one rev.

The demonstration owed by fixer.md step 8's domain rule and step 18's
class-open floor. It targeted the AST predicate
``merge_train.blind_classify_readers``, which ``7d1303e774`` removed when
``classify`` moved to runtime caller checks (so at this base it prints
``REFUSED``). Its domain is the spellings of ``classify``'s ``busy`` argument.
Verdict 4ca43a35a5 (#3499, round 3) blocked head 44e0b74b55 ``class-open`` on
three spellings the predicate did not flag. This corpus is seeded from that
verdict's planted list and widened by a generated arm (every no-argument
builtin container constructor and every empty container literal).

    python3 dev/audit/harnesses/classify_busy_domain.py --rev <commit>

Loads ``tools/audit/seat/merge_train.py`` as it stands at ``--rev`` (``git
show``) and runs each spelling through the predicate inside
``def probe(l, r): return merge_train.classify(l, r, <spelling>)``. Prints
one ``SEAM <spelling>`` per blind spelling the predicate misses and one
``FALSE <spelling>`` per reading spelling it flags, then ``RESULT`` lines.
The reading arm (a name, an attribute, a non-builtin call) is the null
control: a predicate that flagged everything would read seams=0 and false>0.
"""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

# Each reads nothing: classify reads busy by truthiness (merge_train.classify).
PLANTED = ["None", "busy=()", '""', "[]", "busy=False", "set()", "tuple()",
           "list()", "busy=set()", "0", "frozenset()", "dict()", "{}"]
EMPTY_CTORS = ["tuple", "list", "set", "frozenset", "dict", "str", "bytes",
               "bytearray"]
EMPTY_LITERALS = ["()", "[]", "{}", '""', "b''", "0", "0.0", "False", "None"]
READING = ["busy", "self.busy", "gate_busy(h)", "busy=h.busy"]


def corpus() -> list[str]:
    gen = [f"{c}()" for c in EMPTY_CTORS] + EMPTY_LITERALS
    gen += [f"busy={s}" for s in gen]
    seen: list[str] = []
    for s in PLANTED + gen:
        if s not in seen:
            seen.append(s)
    return seen


def load(rev: str):
    src = subprocess.run(["git", "show", f"{rev}:tools/audit/seat/merge_train.py"],
                         check=True, capture_output=True, text=True).stdout
    d = Path(tempfile.mkdtemp()) / "tools" / "audit" / "seat"
    d.mkdir(parents=True)
    (d / "merge_train.py").write_text(src)
    sys.path.insert(0, str(Path("tools/audit/seat").resolve()))
    spec = importlib.util.spec_from_file_location(f"mt_{rev[:10]}", d / "merge_train.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def flagged(mod, spelling: str) -> bool:
    text = f"def probe(l, r):\n    return merge_train.classify(l, r, {spelling})\n"
    return bool(mod.blind_classify_readers(text))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", required=True)
    rev = ap.parse_args().rev
    mod = load(rev)
    if not hasattr(mod, "blind_classify_readers"):
        print(f"REFUSED {rev}: merge_train.py holds no blind_classify_readers")
        return 2
    blind = corpus()
    seams = [s for s in blind if not flagged(mod, s)]
    false = [s for s in READING if flagged(mod, s)]
    for s in seams:
        print(f"SEAM {s}")
    for s in false:
        print(f"FALSE {s}")
    print(f"RESULT corpus={len(blind)}")
    print(f"RESULT seams={len(seams)}")
    print(f"RESULT reading={len(READING)}")
    print(f"RESULT false={len(false)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
