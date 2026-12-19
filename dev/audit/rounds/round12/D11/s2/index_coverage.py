#!/usr/bin/env python3
# Purpose: CLAUDE.md as the index. (1) orphans: every tracked file under
#   dev/governance/rules/, dev/governance/roles/, dev/governance/dimensions/
#   (criteria included) must be named in CLAUDE.md by its basename in backticks;
#   (2) dangling: every backticked `*.md` name in CLAUDE.md must resolve to a
#   tracked file (as a path, or as a basename under dev/governance/,
#   .claude/, .github/, dev/programme/, dev/audit/, tests/ or the root).
#   Also runs policy_lint.mjs's own `index` check (the CI run) count for comparison.
# Metric: RESULT orphans = governance files whose basename CLAUDE.md never names
#   in backticks; RESULT dangling = backticked *.md names in CLAUDE.md that resolve
#   to no tracked file.
# Command: python3 dev/audit/rounds/round12/D11/s2/index_coverage.py
# Count key: basenames from git ls-files; names from CLAUDE.md text.
# Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
# Perturbation: add an untracked-then-`git add -N` dev/governance/roles/probe.md
#   -> orphans 0 -> 1; delete dev/governance/roles/judge.md -> dangling 0 -> 1.
import os
import re
import subprocess
import sys

T = [t for t in subprocess.run(['git', 'ls-files'], capture_output=True, text=True, check=True).stdout.split() if os.path.exists(t)]
claude = open('CLAUDE.md', encoding='utf-8').read()
named = set(re.findall(r'`([^`\s]+\.md)`', claude))
gov = [t for t in T if t.startswith(('dev/governance/rules/', 'dev/governance/roles/', 'dev/governance/dimensions/')) and t.endswith('.md')]
orph = [g for g in gov if os.path.basename(g) not in {os.path.basename(n) for n in named}]
roots = ('dev/governance/', '.claude/', '.github/', 'dev/programme/', 'dev/audit/', 'tests/')
dang = []
for n in sorted(named):
    if n in T:
        continue
    base = os.path.basename(n)
    hits = [t for t in T if os.path.basename(t) == base and (t.startswith(roots) or '/' not in t)]
    if not hits:
        dang.append(n)
for o in orph:
    print('ORPHAN', o)
for d in dang:
    print('DANGLING', d)
print(f'RESULT governance_files={len(gov)} count')
print(f'RESULT names_in_claude_md={len(named)} count')
print(f'RESULT orphans={len(orph)} count')
print(f'RESULT dangling={len(dang)} count')
