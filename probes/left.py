"""The mutants the group's section let through at 50cd7ce74c, against the newest head's pins and the group's section.

usage: left.py <tree to change in place> [name;name]
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
tree = sys.argv[1]
names = sys.argv[2].split(";") if len(sys.argv) > 2 else [
    "ends dropped where peaks tie", "as many days as peaks count as a tie", "reference day without the hour", "what-if's reference without the hour"]
text = open(os.path.join(HERE, "mutants.py")).read().split("\ndef run(")[0]
sys.argv = ["mutants.py", tree]
space = {"__file__": os.path.join(HERE, "mutants.py")}
exec(compile(text, "mutants", "exec"), space)


def run(*command):
    done = subprocess.run([sys.executable, *command], capture_output=True, text=True, timeout=240)
    said = done.stdout + done.stderr
    line = next((x for x in said.splitlines() if x.startswith(("SECTION", "PINS"))), "raised " + (said.strip().splitlines() or [""])[-1][:140])
    return line[:150], [x.strip()[:150] for x in said.splitlines() if x.strip().startswith("FAIL")]


TESTS = (("pins", os.path.join(HERE, "pins.py"), tree), ("section", os.path.join(HERE, "section.py"), tree, "features_plan", "R13-SEAM-SOLVE-RECORD"))
for name in ["as is", *names]:
    if name != "as is":
        path, old, new, times, _ = space["MUTANTS"][name]
        full = os.path.join(tree, path)
        kept = open(full).read()
        out, n = old.subn(new, kept) if isinstance(old, re.Pattern) else (kept.replace(old, new), kept.count(old))
        if n != times:
            print(name, "| not applied", n, flush=True)
            continue
        open(full, "w").write(out)
    try:
        for label, *command in TESTS:
            line, bad = run(*command)
            print(name, "|", label, "|", line, bad, flush=True)
    finally:
        if name != "as is":
            open(full, "w").write(kept)
print("done", flush=True)
