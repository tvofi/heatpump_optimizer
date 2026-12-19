"""themes.py <friction_dump output>...: tally `## Friction` entries keyed on fixer by sub-cause theme
(first matching regex wins); prints PRs and entries per theme and the unthemed remainder count."""
import re
import sys
from collections import Counter, defaultdict
THEMES = [("pin-killed", r"pin-killed|mutation_table"),
          ("identity", r"user\.name|identity|hpo-fixer"),
          ("frugal-guard", r"frugal|inline.read|reads? past five|fifth"),
          ("prepr-skip-closures", r"PREPR_SKIP|derive_closures|closures"),
          ("mutant-probe", r"mutant_run|--probe|LINE_REVERT|VACUOUS|copy-tree"),
          ("host-limits", r"background|30.minute|timeout|stopped by|outran"),
          ("environment", r"venv|python3 is|toolchain|GraphQL|cpython|uv "),
          ("brief-text", r"brief|dispatch|PROMPT|standing terms|resume")]
prs, n, rest = defaultdict(set), Counter(), 0
allprs, alln = set(), 0
for f in sys.argv[1:]:
    cur = None
    for line in open(f):
        if line.startswith("=== #"):
            cur = f + line.split()[1]
            continue
        if "fixer" not in line.split(":")[0].lower():
            continue
        allprs.add(cur)
        alln += 1
        for name, rx in THEMES:
            if re.search(rx, line, re.I):
                prs[name].add(cur)
                n[name] += 1
                break
        else:
            rest += 1
print(f"fixer-keyed: {len(allprs)} PRs, {alln} entries")
for name, _ in THEMES:
    print(f"{name}\t{len(prs[name])} PRs\t{n[name]} entries")
print(f"unthemed\t{rest} entries")
