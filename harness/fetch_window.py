#!/usr/bin/env python3
"""D13 k1 (M1+M2) window fetcher. Run from the baseline worktree root:
  GH_TOKEN=... python3 fetch_window.py --since <sha> --head <sha> --out window.json
Population: first-parent merges in since..head, PR number from /commits/<sha>/pulls
(the API mode of policy_lint.mjs enumerateMerges; a commit whose pulls list has no
PR whose merge_commit_sha equals it is skipped as non-PR, e.g. a stamp).
Per PR: /pulls/<n>, every page of /issues/<n>/comments and /pulls/<n>/reviews.
Prints api_failures beside the count. Thread-pinned to 8 HTTP workers."""
import argparse, json, os, subprocess, sys, urllib.request, concurrent.futures as cf
SLUG = 'tvofi/heatpump_optimizer'
TOK = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
fails = []
def get(path):
    out = []
    url = f'https://api.github.com{path}'
    while url:
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={'Authorization': f'Bearer {TOK}', 'Accept': 'application/vnd.github+json'})
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = json.load(r); link = r.headers.get('Link', '')
                break
            except Exception as e:
                err = e
        else:
            fails.append(f'{path}: {err}'); return None
        if isinstance(data, dict):
            return data
        out.extend(data)
        url = None
        for part in link.split(','):
            if 'rel="next"' in part:
                url = part[part.index('<') + 1:part.index('>')]
    return out
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--since'); ap.add_argument('--head'); ap.add_argument('--out')
    a = ap.parse_args()
    shas = subprocess.run(['git', 'log', '--first-parent', '--format=%H%x09%s', f'{a.since}..{a.head}'], capture_output=True, text=True, check=True).stdout.splitlines()
    commits = [l.split('\t', 1) for l in shas]
    with cf.ThreadPoolExecutor(8) as ex:
        pulls = list(ex.map(lambda c: get(f'/repos/{SLUG}/commits/{c[0]}/pulls?per_page=100'), commits))
    merges = []
    for (sha, subj), rows in zip(commits, pulls):
        if rows is None: continue
        hit = [r for r in rows if r.get('merge_commit_sha') == sha]
        if hit: merges.append({'sha': sha, 'subject': subj, 'pr': hit[0]['number']})
    def per(m):
        n = m['pr']
        p = get(f'/repos/{SLUG}/pulls/{n}')
        c = get(f'/repos/{SLUG}/issues/{n}/comments?per_page=100')
        r = get(f'/repos/{SLUG}/pulls/{n}/reviews?per_page=100')
        slim = lambda xs, at: [{'body': x.get('body') or '', 'at': x.get(at), 'user': (x.get('user') or {}).get('login'), 'state': x.get('state')} for x in (xs or [])]
        return {**m, 'title': (p or {}).get('title'), 'author': ((p or {}).get('user') or {}).get('login'),
                'body': (p or {}).get('body') or '', 'comments': slim(c, 'created_at'), 'reviews': slim(r, 'submitted_at'),
                'n_comments': len(c or []), 'n_reviews': len(r or []), 'fetch_ok': None not in (p, c, r)}
    with cf.ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(per, merges))
    json.dump({'since': a.since, 'head': a.head, 'first_parent': len(commits), 'merges': rows, 'api_failures': fails}, open(a.out, 'w'))
    print(f'RESULT first_parent={len(commits)} merges={len(rows)} api_failures={len(fails)}')
main()
