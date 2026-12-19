#!/usr/bin/env python3
# Purpose: recurrence over the D11 window. Runs policy_lint.mjs's own
#   statsHistogram (the function --stats prints) over the window's merged pull
#   requests, once over the whole week and once per release window
#   (<tag>..<next tag>, the window governance.yml's `record` job hands --stats
#   and friction_issues.mjs on a stamp push), and checks each id at or over
#   FRICTION_THRESHOLD (read from policy_lint.mjs; 3 PRs) over the week for a root-cause record:
#   a dev/audit/rca/**/*.md file, or a bugclasses.json entry, naming the key.
# Metric: RESULT keys_without_rca = ids (verdict class other than the passing
#   `merge`, rework, friction rule id) with >=3 PRs over the week and no
#   dev/audit/rca/**/*.md file or dev/audit/config/bugclasses.json line
#   containing the key literally. RESULT keys_reaching_threshold_in_some_release =
#   those ids that reach >=3 PRs inside at least one single release window.
# Command: python3 dev/audit/rounds/round12/D11/s2/recurrence_rca.py [--cache FILE]
#   (HPO_PLANDATA set to a private temp dir; without --cache it makes 3 REST
#   GETs per merged PR into a private temp file)
# Count key: the PR sets statsHistogram returns per key; RCA match is a literal
#   substring of the key in the record file.
# Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; window = first-parent
#   merges since 2026-12-12T14:15:42Z (116). Linux sandbox.
# Expected at baseline: keys_over_threshold=14, keys_reaching_threshold_in_some_release=1,
#   keys_without_rca=4 (seat-identity, fixer-identity, frugal-routing, prepr-closures).
# Perturbations: (a) add dev/audit/rca/<x>.md naming `seat-identity` ->
#   keys_without_rca 4 -> 3; (b) FRICTION_THRESHOLD = 2 in policy_lint.mjs (the
#   per-release window's reach) -> keys_reaching_threshold_in_some_release rises.
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

SINCE_TIME = '2026-12-12T14:15:42Z'
REF = '20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674'
SLUG = 'repos/tvofi/heatpump_optimizer'


def git(*a):
    return subprocess.run(['git', *a], check=True, capture_output=True, text=True).stdout


def gh(path):
    r = subprocess.run(['gh', 'api', path], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=None)
    a = ap.parse_args()
    merges = git('log', '--first-parent', '--merges', f'--since={SINCE_TIME}', '--format=%H%x09%s', REF).splitlines()
    prs = []
    for line in merges:
        sha, subj = line.split('\t', 1)
        m = re.match(r'Merge pull request #(\d+)', subj)
        prs.append({'pr': m[1] if m else None, 'sha': sha, 'subject': subj})
    missing = [p for p in prs if not p['pr']]
    # release window per merge: the first v* tag on first-parent that follows it
    fp = git('log', '--first-parent', '--reverse', '--format=%H', f'dc0facbae733e874449a7733d8f349964c8c68a0..{REF}').split()
    tag_at = {}
    for t in git('tag', '--list', 'v*').split():
        tag_at.setdefault(git('rev-list', '-n1', t).strip(), t)
    release, cur = {}, []
    for c in fp:
        cur.append(c)
        if c in tag_at:
            for x in cur:
                release[x] = tag_at[c]
            cur = []
    for x in cur:
        release[x] = 'untagged'
    for p in prs:
        p['release'] = release.get(p['sha'], '?')
    cache_path = a.cache or os.path.join(tempfile.mkdtemp(), 'reads.json')
    reads = json.load(open(cache_path)) if os.path.exists(cache_path) else {}
    for p in prs:
        n = p['pr']
        if not n or n in reads:
            continue
        body = gh(f'{SLUG}/pulls/{n}')
        reads[n] = {'body': body.get('body') or '', 'title': body.get('title') or '',
                    'comments': gh(f'{SLUG}/issues/{n}/comments?per_page=100'),
                    'reviews': gh(f'{SLUG}/pulls/{n}/reviews?per_page=100')}
    json.dump(reads, open(cache_path, 'w'))
    js = r"""
import {statsHistogram} from './tools/policy/policy_lint.mjs';
import fs from 'node:fs';
const [prsF, readsF] = process.argv.slice(1);
const prs = JSON.parse(fs.readFileSync(prsF, 'utf8'));
const reads = JSON.parse(fs.readFileSync(readsF, 'utf8'));
const fetched = new Map(Object.entries(reads));
const classes = ['blocked', 'merge'];
const dump = (h) => { const o = {}; for (const kind of ['verdicts','rework','friction']) { for (const [k, c] of h[kind]) o[kind + '\t' + k] = c.prs.size; } return o; };
const out = { week: dump(statsHistogram(prs, fetched, classes)), releases: {} };
for (const r of [...new Set(prs.map(p => p.release))]) out.releases[r] = dump(statsHistogram(prs.filter(p => p.release === r), fetched, classes));
console.log(JSON.stringify(out));
"""
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        json.dump([p for p in prs if p['pr']], f)
        prs_file = f.name
    res = subprocess.run(['node', '--input-type=module', '-e', js, prs_file, cache_path],
                         capture_output=True, text=True, check=True)
    data = json.loads(res.stdout.strip().splitlines()[-1])
    src = open('tools/policy/policy_lint.mjs', encoding='utf-8').read()
    th = int(re.search(r'^const FRICTION_THRESHOLD = (\d+)', src, re.M)[1])
    over = {k: v for k, v in data['week'].items() if v >= th and k != 'verdicts\tmerge'}
    rca_files = [p for p in glob.glob('dev/audit/rca/**/*.md', recursive=True)]
    rca_text = {p: open(p, encoding='utf-8', errors='replace').read() for p in rca_files}
    bug = open('dev/audit/config/bugclasses.json', encoding='utf-8').read()
    without, in_release = [], []
    for k, n in sorted(over.items(), key=lambda kv: -kv[1]):
        key = k.split('\t', 1)[1]
        hits = [p for p, t in rca_text.items() if key in t]
        maxrel = max((rel.get(k, 0) for rel in data['releases'].values()), default=0)
        if maxrel >= th:
            in_release.append(key)
        if not hits and key not in bug:
            without.append(key)
        print(f'KEY {k} week_prs={n} max_in_one_release={maxrel} rca_records={len(hits)}')
    print('WITHOUT_RCA', ' | '.join(without))
    print(f'RESULT friction_threshold={th} prs')
    print(f'RESULT merged_prs={len(prs)} count')
    print(f'RESULT prs_without_number={len(missing)} count')
    print(f'RESULT release_windows={len(data["releases"])} count')
    print(f'RESULT keys_over_threshold={len(over)} count')
    print(f'RESULT keys_reaching_threshold_in_some_release={len(in_release)} count')
    print(f'RESULT keys_without_rca={len(without)} count')
    print(f'CACHE {cache_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
