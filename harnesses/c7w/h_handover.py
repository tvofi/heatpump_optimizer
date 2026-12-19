#!/usr/bin/env python3
"""D6 c7: claims in dev/programme/HANDOVER.md against the tree. Run from a checkout root."""
import json, re, subprocess, sys
def sh(*a): return subprocess.run(a, capture_output=True, text=True).stdout
doc = open('dev/programme/HANDOVER.md').read()
d = re.sub(r'\s+', ' ', doc)
mis = []
if '--null' in sys.argv:
    # true sibling claims: #3599 raises REFERENCE_BASIS 2 -> 3; v10.0.0 tag at 13cbe48de4
    a = sh('git','show','57fa260451^1:custom_components/heatpump_optimizer/ledger.py'); b = sh('git','show','57fa260451:custom_components/heatpump_optimizer/ledger.py')
    ok1 = '`#3599` raises `REFERENCE_BASIS` from 2 to 3' in d and re.search(r'^REFERENCE_BASIS = 2$', a, re.M) and re.search(r'^REFERENCE_BASIS = 3$', b, re.M)
    ok2 = 'v10.0.0 was stamped at `13cbe48de4`' in d and sh('git','rev-list','-n1','v10.0.0').startswith('13cbe48de4')
    print(f'MISMATCH={int(not ok1)+int(not ok2)}'); sys.exit(0)
# 1 RELEASE_NOTES.md's ## v10.0.0 cited; section gone from file
if "RELEASE_NOTES.md`'s `## v10.0.0`" in d and not re.search(r'^## v10\.0\.0$', open('RELEASE_NOTES.md').read(), re.M):
    mis.append('release-notes-v10.0.0-section-absent')
# 2 "no after-edges among the R11-PRE groups"
r = json.load(open('dev/programme/rosters/wave-r10-groups.json'))
pre = {g['group']: g for g in r['groups'] if g['group'].startswith('R11-PRE')}
edges = [(a, b) for a, g in pre.items() for b in (g.get('after') or []) if b in pre]
if 'The roster has no after-edges among the R11-PRE groups' in d and edges:
    mis.append(f'r11-pre-after-edges={len(edges)}')
# 3 "Every R11-PRE group is `after R10-CATALOG-PR` except R11-PRE-PARALLEL-PIPELINE"
lack = [a for a, g in pre.items() if a != 'R11-PRE-PARALLEL-PIPELINE' and 'R10-CATALOG-PR' not in (g.get('after') or [])]
if 'Every R11-PRE group is `after R10-CATALOG-PR` except R11-PRE-PARALLEL-PIPELINE' in d and lack:
    mis.append(f'r11-pre-not-after-catalog={len(lack)}')
# 4 closeout default --orch-root trap; the tree now refuses without one
co = open('tools/audit/seat/closeout.py').read()
if 'with its default `--orch-root` deletes' in d and '--orch-root is required' in co:
    mis.append('closeout-orch-root-default-gone')
# 5 tests.yml "matrixes both declared interpreters"
m = re.search(r'python-version:\s*\[([^\]]*)\]', open('.github/workflows/tests.yml').read())
if '`tests.yml` matrixes both declared interpreters' in d and m and len([x for x in m.group(1).split(',') if x.strip()]) < 2:
    mis.append('tests-yml-one-interpreter')
# 6 the pre-bash comment PR enumerator prints nothing
if '--grep=prebash v7.1.17..v10.0.0' in d and not sh('git', 'log', '--first-parent', '--oneline', '--grep=prebash', 'v7.1.17..v10.0.0').strip():
    mis.append('prebash-enumerator-empty')
# 7 CADENCE carry owed in audit-find.js; CADENCE is gone
if '`CADENCE` D5:1, D6:1' in d and 'CADENCE' not in open('.claude/workflows/audit-find.js').read():
    mis.append('cadence-gone')
# 8 RCA "only on the ref"; the file is in the tree
import os
if 'R10-RCA-SETPOINT-LATCH-DEADLOCK.md`, which is only on the ref' in d and os.path.exists('dev/audit/rca/R10-RCA-SETPOINT-LATCH-DEADLOCK.md'):
    mis.append('rca-in-tree')
# 9 "still open ... #3566" while main's first-parent history holds its merge
if 'still open and non-gating are `#3602`, `#3598`, `#3551` and `#3566`' in d:
    merged = [n for n in ('3602', '3598', '3551', '3566') if sh('git', 'log', '--first-parent', '--oneline', f'--grep=Merge pull request #{n} ', 'HEAD').strip()]
    if merged: mis.append(f'merged-prs={len(merged)}')
# 10 "none ... README still lists [transfer] as open"
if "which that file still lists as open" in d and 'organization transfer is ruled out' in open('dev/audit/README.md').read():
    mis.append('readme-transfer-already-ruled-out')
for x in mis: print('  ', x)
print(f'MISMATCH={len(mis)}')
