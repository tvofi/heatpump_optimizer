#!/usr/bin/env python3
"""RELEASE_NOTES.md sentences that a release renames or removes no setting, keeps option keys and page ids, and how many merges it holds.

Metric: per such sentence, option keys (CONF_* string values in const.py and config_flow.py) and options page ids present in the previous release and gone in this one;
and per "N merges since vX", the first-parent commits naming a pull request in that range.
Key: the two release tags' trees, never the notes.
Run: python3 dev/audit/rounds/round13/D6/s1/release_keys.py REPO RELEASE_NOTES.md [--perturb]
--perturb drops one key from every later release in memory; the contradicted count rises to every key sentence.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import re, subprocess, sys
repo, notes = sys.argv[1:3]
PKG = "custom_components/heatpump_optimizer/"


def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout


def keys(tag):
    out = {}
    for f in ("const.py", "config_flow.py"):
        t = git("show", f"{tag}:{PKG}{f}")
        out.update({m[2]: m[1] for m in re.finditer(r'^(CONF_\w+)\s*(?::\s*Final)?\s*=\s*"([^"]+)"', t, re.M)})
    import json
    s = json.loads(git("show", f"{tag}:{PKG}strings.json") or "{}")
    steps = set(s.get("options", {}).get("step", {}))
    return set(out), steps, s


L = open(notes).read().splitlines()
vers = [(i, m[1]) for i, l in enumerate(L) if (m := re.match(r"## (v\d+\.\d+\.\d+)", l))]
bad = n = badc = nc = 0
cache = {}
for k, (i, v) in enumerate(vers[:-1]):
    end, prev = vers[k + 1]
    for j in range(i, end):
        if re.search(r"No setting is renamed or removed|Option keys and setup page ids are unchanged|No setting is renamed and", L[j]):
            n += 1
            a, b = (cache.setdefault(t, keys(t)) for t in (prev, v))
            b0 = set(sorted(b[0])[1:]) if "--perturb" in sys.argv else b[0]
            gone, pages = sorted(a[0] - b0), sorted(a[1] - b[1])
            fields = lambda s: {(st, f) for st, d in s.get("options", {}).get("step", {}).items() for f in d.get("data", {})}
            lost = sorted({f for _, f in fields(a[2])} - {f for _, f in fields(b[2])})
            bad += bool(gone or pages)
            print("KEYS", j + 1, prev, v, f"gone={gone}", f"pages_gone={pages}", f"form_fields_gone={lost}", sep="\t")
        if m := re.search(r"(\d+) merges since (v\d+\.\d+\.\d+)", L[j]):
            nc += 1
            s = git("log", "--first-parent", "--format=%s", f"{m[2]}..{v}").splitlines()
            have, merges = sum("#" in x for x in s), sum(x.startswith("Merge pull") for x in s)
            bullets = len({p for l in L[i:end] if (q := re.match(r"\s*- ((?:`?#\d+`?(?:, and |, | and )?)+)", l)) for p in re.findall(r"#(\d+)", q[1])})
            badc += int(m[1]) != have
            print("COUNT", j + 1, v, f"said={m[1]}", f"commits_naming_a_pr={have}", f"merge_commits={merges}", f"bullets={bullets}", sep="\t")
print(f"RESULT key_sentences={n} contradicted={bad} count_sentences={nc} count_differs={badc}")
