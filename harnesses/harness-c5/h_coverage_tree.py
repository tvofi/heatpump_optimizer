"""D5-k3-c5 coverage_tree.sh: (a) 1 while the 'Decided BEFORE COVERAGE_PROCESS_START is exported' comment sits
AFTER the script's `export COVERAGE_PROCESS_START=` line; (b) + each script tests/run.sh dispatches via
`run_always "$PYTHON" tests/` that the header's dropped-set sentence does not name. Prints one integer.
usage (from the worktree root): python3 <this> [path-to-coverage_tree.sh]"""
import re, sys
p = sys.argv[1] if len(sys.argv) > 1 else "tools/coverage/coverage_tree.sh"
L = open(p).read().splitlines()
exp = next(i for i, l in enumerate(L) if l.startswith("export COVERAGE_PROCESS_START="))
dec = next((i for i, l in enumerate(L) if "Decided BEFORE COVERAGE_PROCESS_START is exported" in l), None)
a = int(dec is not None and exp < dec)
head = "\n".join(L[:86])
m = re.search(r"which returns (.*?)\n# Harmless", head, re.S)
named = set(re.findall(r"[a-z_]+", m.group(1))) if m else set()
dropped = set(re.findall(r'run_always "\$PYTHON" tests/([a-z_]+)\.py', open("tests/run.sh").read()))
print(a + len(dropped - named))
