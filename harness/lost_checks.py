"""Check names any commit of a PR's range held in tests/ that main holds nowhere, and ledger pins naming a check main lacks.

argv: <main> <base>:<head> ...; reads git only.
"""
import json
import re
import subprocess
import sys

NAME = re.compile(r'R\.(?:check|eq|close)\w*\(\s*f?"((?:[^"\\]|\\.){12,})"', re.S)


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, errors="replace").stdout


main = sys.argv[1]
py = [p for p in git("ls-tree", "-r", "--name-only", main, "tests/").split() if p.endswith(".py")]
hay = "\n".join(git("show", f"{main}:{p}") for p in py)
for span in sys.argv[2:]:
    base, head = span.split(":")
    basen, seen = set(), {}
    files = [p for p in git("diff", "--name-only", f"{base}...{head}", "--", "tests/*.py").split()]
    for p in files:
        basen |= set(NAME.findall(git("show", f"{base}:{p}")))
    for c in git("rev-list", "--first-parent", "--reverse", f"{base}..{head}").split():
        for p in files:
            for n in NAME.findall(git("show", f"{c}:{p}")):
                if n not in basen:
                    seen.setdefault(n, []).append((c[:10], p))
    gone = {n: w for n, w in seen.items() if n[:70] not in hay}
    print(f"{span}: {len(seen)} check names in the range not at its base, {len(gone)} absent on main")
    for n, w in gone.items():
        print("   last at", w[-1], repr(n[:200]))
bad, total = [], 0
for p in git("ls-tree", "-r", "--name-only", main, "tests/mutation_ledger/killed_by/").splitlines():
    total += 1
shapes = git("grep", "-h", "", main, "--", "tests/mutation_ledger/killed_by/valve_store.py/_step_series_lift*", "tests/mutation_ledger/killed_by/valve_store.py/_cap_store*")
print("ledger files", total, "\n", shapes)
