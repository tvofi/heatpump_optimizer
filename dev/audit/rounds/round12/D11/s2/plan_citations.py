#!/usr/bin/env python3
# Purpose: staleness of what dev/programme/plan-*.md cites, where policy_lint.mjs's
#   `citations` class does not reach (the plan is corpus-excluded). Universe: every
#   backticked token in the plan that is (a) a repo path, (b) `path:symbol` /
#   `path::symbol`, (c) `<script> --flag ...`, or (d) a step reference
#   `` `<file>.md` step|section N `` (a numbered item / numbered heading N in that file). Each is resolved at the tree:
#   path via git ls-files, tests/layout.json's move map, or a unique live basename;
#   symbol by `def|class|function|const|let|var <symbol>` or `<symbol> =` in the
#   resolved file; flag by its literal presence in the resolved script.
#   Cited items are attributed to their `## ` section; sections from
#   `## Round template, from round 11` to the end are the live instruction
#   sections (they state what a seat does now), the rest is dated record.
# Metric: RESULT dead_live = unresolved items in the live sections;
#   RESULT dead_record = unresolved items in the dated-record sections.
#   A line citing a tag/sha (`at <sha>`, `v<N>.<N>.<N>`, or a next line opening
#   with a sha) or `/tmp/`, `$HPO_`, `~/` is skipped.
# Command: python3 dev/audit/rounds/round12/D11/s2/plan_citations.py [--list]
#   (--list prints the universe, one item per line: <line>\t<kind>\t<token>)
# Count key: tokens read from the plan; existence from git ls-files / file text.
# Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
# Expected at baseline: dead_live=2, dead_record=13 (the four archived wave
#   rosters cited at their pre-2026-10-06 .claude/workflows/ paths account for 8).
# Perturbation: record the roster archive in tests/layout.json `retired`
#   (.claude/workflows/wave-{4,5,ux,d11}-groups.json -> dev/archive/rosters/...)
#   -> dead_live 2 -> 0 and dead_record 13 -> 6.
import glob
import json
import os
import re
import subprocess
import sys

T = {t for t in subprocess.run(['git', 'ls-files'], capture_output=True, text=True, check=True).stdout.split() if os.path.exists(t)}
D = set()
for t in T:
    p = t
    while '/' in p:
        p = p.rsplit('/', 1)[0]
        D.add(p)
BASE = {}
for t in T:
    if t.startswith(('dev/audit/rounds/', 'dev/archive/')) or '/fixtures/' in t:
        continue
    BASE.setdefault(os.path.basename(t), []).append(t)
L = json.load(open('tests/layout.json'))
MOVES = [(r['old'], r['new']) for r in L['retired'] + L['lifted'] if r.get('new')]
EXT = r'\.(md|py|mjs|js|sh|json|yml|yaml|txt|tsv|cjs|ts)'
SKIP = re.compile(r'\bat `?[0-9a-f]{7,}|\bv\d+\.\d+\.\d+\b|/tmp/|\$HPO_|~/|\bon branch\b')
LIVE_FROM = '## Round template, from round 11'


def mapped(tok):
    t = tok
    for _ in range(3):
        best = None
        for o, n in MOVES:
            if t == o.rstrip('/') or t == o or (o.endswith('/') and t.startswith(o)):
                if best is None or len(o) > len(best[0]):
                    best = (o, n)
        if not best:
            break
        o, n = best
        t = n.rstrip('/') if t in (o, o.rstrip('/')) else n + t[len(o):]
    return t


def resolve(tok):
    t = tok.rstrip('/')
    for c in (t, mapped(tok).rstrip('/')):
        if c in T or c in D:
            return c
    if '/' not in t and len(BASE.get(t, [])) >= 1:
        return BASE[t][0]
    # a relative tail (e.g. seat/postmerge.py) that ends exactly one tracked path
    if '/' not in t and any(x.lower() == t.lower() for x in T if '/' not in x):
        return t  # a case variant of a root file named as a filename (HACS's candidate list), not a citation
    tails = [x for x in T if x.endswith('/' + t)]
    if tails:
        return tails[0]
    return None


def items(path):
    lines = open(path, encoding='utf-8').read().splitlines()
    live = False
    out = []
    for i, line in enumerate(lines, 1):
        if line.startswith(LIVE_FROM):
            live = True
        nxt = lines[i] if i < len(lines) else ''
        if SKIP.search(line) or re.match(r'^`?[0-9a-f]{7,}`?\s', nxt.strip()):
            continue
        for f, kind, n in re.findall(r"`([A-Za-z0-9_.\-]+\.md)`'?s? (step|section) ([0-9]+[a-z]?)", line):
            out.append((i, live, 'step', f'{f} {kind} {n}'))
        for tok in re.findall(r'`([^`\n]+)`', line):
            tok = tok.strip()
            m = re.match(r'(?:python3\s+(?:-I\s+)?|node\s+|bash\s+|sh\s+)?([A-Za-z0-9_.\-/]+' + EXT + r')\s+(.*)$', tok)
            if m:
                out.append((i, live, 'path', m[1]))
                for fl in re.findall(r'(?<![\w-])(--[a-z][a-z0-9-]+)', m[3]):
                    out.append((i, live, 'flag', f'{m[1]} {fl}'))
                continue
            m = re.fullmatch(r'([A-Za-z0-9_.\-/]+' + EXT + r')(?::|::)([A-Za-z_][A-Za-z0-9_.]*)', tok)
            if m:
                out.append((i, live, 'path', m[1]))
                out.append((i, live, 'symbol', f'{m[1]}:{m[3]}'))
                continue
            if re.fullmatch(r'[A-Za-z0-9_.\-/]+' + EXT, tok) or (re.fullmatch(r'[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-/]*/', tok)):
                out.append((i, live, 'path', tok))
    return out


def check(kind, tok):
    if kind == 'path':
        return resolve(tok) is not None
    if kind == 'flag':
        s, fl = tok.split(' ', 1)
        r = resolve(s)
        if not r or os.path.isdir(r):
            return True  # the path item reports the script itself
        return fl in open(r, encoding='utf-8', errors='replace').read()
    if kind == 'step':
        f, k, n = tok.split(' ')
        r = resolve(f)
        if not r or os.path.isdir(r):
            return False
        src = open(r, encoding='utf-8', errors='replace').read()
        if k == 'step':
            return bool(re.search(rf'^\s*{re.escape(n)}\. ', src, re.M))
        return bool(re.search(rf'^#+\s*{re.escape(n)}\.? |^\s*{re.escape(n)}\. ', src, re.M))
    if kind == 'symbol':
        f, sym = tok.split(':', 1)
        r = resolve(f)
        if not r or os.path.isdir(r):
            return True
        leaf = sym.split('.')[-1]
        src = open(r, encoding='utf-8', errors='replace').read()
        return bool(re.search(rf'(def|class|function|const|let|var|async function)\s+{re.escape(leaf)}\b|^\s*{re.escape(leaf)}\s*[:=]', src, re.M))
    return True


def main():
    plans = sorted(glob.glob('dev/programme/plan-*.md'))
    allit = []
    for p in plans:
        for it in items(p):
            allit.append((p,) + it)
    if '--list' in sys.argv:
        for p, i, live, kind, tok in allit:
            print(f'{p}:{i}\t{kind}\t{tok}')
        return 0
    dead_live, dead_rec = [], []
    for p, i, live, kind, tok in allit:
        if not check(kind, tok):
            (dead_live if live else dead_rec).append(f'{p}:{i} {kind} {tok}')
    for d in dead_live:
        print('DEAD_LIVE', d)
    for d in dead_rec:
        print('DEAD_RECORD', d)
    print(f'RESULT plan_files={len(plans)} count')
    print(f'RESULT items={len(allit)} count')
    print(f'RESULT items_live={sum(1 for x in allit if x[2])} count')
    print(f'RESULT dead_live={len(dead_live)} count')
    print(f'RESULT dead_record={len(dead_rec)} count')
    return 0


if __name__ == '__main__':
    sys.exit(main())
