#!/usr/bin/env python3
# Purpose: staleness of the traps in dev/programme/HANDOVER.md (`## Traps that
#   cost a session`, top-level `- ` bullets up to the next `## `), where
#   policy_lint.mjs's `citations` class does not reach (HANDOVER.md is
#   corpus-excluded). Per trap: every backticked repo path is resolved against
#   `git ls-files` (directly or via tests/layout.json's move map), and every
#   `<script> --flag` pair whose script resolves is checked for the flag's
#   literal presence in that script's source.
# Metric: RESULT traps_with_dead_citation = traps carrying >=1 path that does not
#   resolve, or >=1 `--flag` its named script does not contain.
# Command: python3 dev/audit/rounds/round12/D11/s2/handover_traps.py [--list]
#   (--list prints the universe: one trap per line, its first 100 chars)
# Count key: tokens read from the trap text; existence from git ls-files / file text.
# Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
# Perturbation: delete a script a trap cites (e.g. tools/audit/seat/closeout.py)
#   -> traps_with_dead_citation rises.
import json
import os
import re
import subprocess
import sys

T = {t for t in subprocess.run(['git', 'ls-files'], capture_output=True, text=True, check=True).stdout.split() if os.path.exists(t)}
BASE = {}
for t in T:
    BASE.setdefault(os.path.basename(t), []).append(t)
D = set()
for t in T:
    p = t
    while '/' in p:
        p = p.rsplit('/', 1)[0]
        D.add(p)
L = json.load(open('tests/layout.json'))
MOVES = [(r['old'], r['new']) for r in L['retired'] + L['lifted'] if r.get('new')]
EXT = r'\.(md|py|mjs|js|sh|json|yml|yaml|txt|tsv)$'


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
    if '/' not in t and t in BASE:
        live = [c for c in BASE[t] if not c.startswith(('dev/audit/rounds/', 'dev/archive/')) and '/fixtures/' not in c]
        return (live or BASE[t])[0]
    return None


def traps():
    lines = open('dev/programme/HANDOVER.md', encoding='utf-8').read().splitlines()
    s = next(i for i, l in enumerate(lines) if l.startswith('## Traps that cost a session'))
    e = next(i for i in range(s + 1, len(lines)) if lines[i].startswith('## '))
    out, cur = [], None
    for i in range(s + 1, e):
        l = lines[i]
        if l.startswith('- '):
            if cur:
                out.append(cur)
            cur = [i + 1, l]
        elif cur and (l.startswith('  ') or not l.strip()):
            cur[1] += '\n' + l
        elif cur and not l.startswith('  '):
            out.append(cur)
            cur = None
    if cur:
        out.append(cur)
    return out


def main():
    ts = traps()
    if '--list' in sys.argv:
        for ln, t in ts:
            print(f'{ln}\t' + re.sub(r'\s+', ' ', t)[:100])
        return 0
    dead = []
    npaths = nflags = 0
    for ln, t in ts:
        bad = []
        flat = re.sub(r'\s+', ' ', t)
        for tok in re.findall(r'`([^`]+)`', flat):
            first = tok.split()[0] if tok.split() else ''
            for cand in [tok] + ([first] if first != tok else []):
                c = cand.strip()
                if re.fullmatch(r'[a-z\-]+/', c) or c == '/':
                    break  # a ref namespace (tests/layout.json ref_namespaces, closeout's list), not a path
                if re.fullmatch(r'[A-Za-z0-9_.\-/]+', c) and ('/' in c or re.search(EXT, c)) and re.search(EXT + '|/$', c):
                    npaths += 1
                    if not resolve(c):
                        bad.append(f'path {c}')
                    break
            m = re.match(r'(?:python3\s+(?:-I\s+)?|node\s+|bash\s+)?([A-Za-z0-9_.\-/]+' + EXT[:-1] + r')\s+(.*)', tok)
            if m:
                src = resolve(m[1])
                if src:
                    body = open(src, encoding='utf-8', errors='replace').read()
                    for fl in re.findall(r'(?<![\w-])(--[a-z][a-z0-9-]+)', m[3]):
                        nflags += 1
                        if fl not in body:
                            bad.append(f'flag {m[1]} {fl}')
        if bad:
            dead.append((ln, bad))
    for ln, bad in dead:
        print(f'DEAD HANDOVER.md:{ln} ' + '; '.join(sorted(set(bad))))
    print(f'RESULT traps={len(ts)} count')
    print(f'RESULT paths_checked={npaths} count')
    print(f'RESULT flags_checked={nflags} count')
    print(f'RESULT traps_with_dead_citation={len(dead)} count')
    return 0


if __name__ == '__main__':
    sys.exit(main())
