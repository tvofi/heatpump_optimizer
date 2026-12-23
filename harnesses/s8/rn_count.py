"""D6 verifier, finding D6-s8-02: merge counts from stamp commits in a (possibly shallow) clone.

Metric: pull requests on the first-parent range <stamp of prev>..<stamp of tag>, counted by
merge commits (two parents) and by the '(#N)' / 'Merge pull request #N' subjects. A release whose
two stamp commits are not both present, or whose previous stamp is not on the first-parent chain, is not_checked.
Run from a tree root (for RELEASE_NOTES.md): REPO=<clone> python3 <this file>
"""
import os, re, subprocess
from pathlib import Path

REPO = os.environ["REPO"]


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True).stdout


shallow = git("rev-parse", "--is-shallow-repository").strip()
stamps = {}
for line in git("log", "--all", "--format=%H\t%s").splitlines():
    sha, subject = line.split("\t", 1)
    m = re.match(r"(v\d+\.\d+\.\d+): stamp", subject)
    if m:
        stamps.setdefault(m[1], sha)

text = Path("RELEASE_NOTES.md").read_text(encoding="utf-8")
sections = re.split(r"(?m)^## (v[\d.]+)\s*$", text)[1:]
checked = wrong = skipped = 0
for tag, body in zip(sections[::2], sections[1::2]):
    m = re.search(r"(\d+) merges? since (v\d+\.\d+\.\d+)", body)
    if not m:
        continue
    stated, prev = int(m[1]), m[2]
    if tag not in stamps or prev not in stamps:
        skipped += 1
        continue
    rng = f"{stamps[prev]}..{stamps[tag]}"
    chain = git("log", "--first-parent", "--format=%H", stamps[tag]).split()
    if stamps[prev] not in chain:
        print(f"{tag}: {prev} stamp not on the first-parent chain present, not_checked")
        skipped += 1
        continue
    rows = [r.split("\t") for r in git("log", "--first-parent", "--format=%P\t%s", rng).splitlines()]
    merges = sum(len(p.split()) == 2 for p, _ in rows)
    prs = {int(x) for _, s in rows for x in re.findall(r"^Merge pull request #(\d+)|\(#(\d+)\)\s*$", s) for x in x if x}
    own = re.search(r"`(git log [^`]+)`", body)
    checked += 1
    bad = stated != len(prs)
    wrong += bad
    delivery = [l for l in body.splitlines() if l.startswith("- Delivery record")]
    print(f"{tag}: stated {stated} since {prev}; merge commits {merges}; PR numbers {len(prs)}; "
          f"{'WRONG' if bad else 'ok'}; own command in section: {bool(own)}; delivery bullet: {delivery[:1]}")
print(f"RESULT checked={checked} wrong={wrong} not_checked={skipped} shallow={shallow}")
