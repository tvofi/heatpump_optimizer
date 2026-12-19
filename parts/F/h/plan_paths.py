"""D6 harness: repository paths cited in dev/programme/plan-2026-09-open-issues.md that do not exist at the tree.
Run from the worktree root:  python3 <this> [--list]
Metric: number of distinct backticked repository paths (rooted at docs/, tools/, tests/, dev/, .claude/,
.github/, .cursor/, custom_components/, blueprints/; a file with an extension or a directory ending '/')
cited in the plan that name no file or directory in the working tree. Hypothetical example paths the
plan itself presents as invented (EXAMPLES) are excluded.
Key: os.path.exists on the cited path (the tree), never the plan's own wording.
Null control: cited paths that exist (e.g. tests/structure_budgets.json) are counted as present, not missing."""
import re, os, sys, collections
DOC = 'dev/programme/plan-2026-09-open-issues.md'
ROOTS = ('docs/', 'tools/', 'tests/', 'dev/', '.claude/', '.github/', '.cursor/', 'custom_components/', 'blueprints/')
EXAMPLES = {'tools/audit/round2/anything.py', 'docs/COMMON.md', 'docs/fixer.md', 'docs/gate-scoping.md', 'docs/Zednotes.md'}
miss = collections.defaultdict(list); present = set()
for n, line in enumerate(open(DOC, encoding='utf-8'), 1):
    for tok in re.findall(r'`([^`\n]+)`', line):
        t = tok.strip().split()[0] if tok.strip() else ''
        t = re.split(r':(?=\d)', t)[0]
        if not t.startswith(ROOTS) or any(c in t for c in '{}*$'): continue
        if '<' in t: t = t.split('<')[0]  # a templated path (`docs/delivery/<N>.md`): its fixed directory
        if not (re.search(r'\.\w+$', t) or t.endswith('/')): continue
        if t in EXAMPLES: continue
        (present.add(t) if os.path.exists(t.rstrip('/')) else miss[t].append(n))
if '--list' in sys.argv:
    for t, ls in sorted(miss.items()): print(f'MISSING {t} lines={ls}')
PRESENT = {8, 10, 11, 151, 157, 177, 327, 354, 375, 385, 421, 472, 493, 860, 1323, 1329, 1336, 1365, 1382, 1683,
           1851, 2038, 2054, 2147, 2213, 2214, 2215, 2225, 2226}
pm = sorted((n, t) for t, ls in miss.items() for n in set(ls) if n in PRESENT)
if '--list' in sys.argv:
    for n, t in pm: print(f'PRESENT-TENSE L{n} {t}')
print(f'RESULT present_tense_missing_citations={len(pm)}')
print('null control: tests/structure_budgets.json present =', 'tests/structure_budgets.json' in present, '| .claude/workflows/wave-3l-groups.json (L2224, same sentence kind) present =', '.claude/workflows/wave-3l-groups.json' in present)
print(f'RESULT present={len(present)} missing={len(miss)} missing_citations={sum(map(len, miss.values()))}')
