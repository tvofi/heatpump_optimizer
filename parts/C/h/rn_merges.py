"""D6-s1 harness: RELEASE_NOTES.md 'N merge(s) since vX' and the PRs each section
lists vs git's first-parent PR merges between the two tags.
Run: python3 <this> <git_repo_with_tags> <release_notes_path>
Key: PR numbers from first-parent 'Merge pull request #N' subjects in vX..vY.
"""
import re, subprocess, sys
repo, path = sys.argv[1], sys.argv[2]
text = open(path, encoding="utf-8").read()
secs = re.split(r"^## (v[\d.]+)\s*$", text, flags=re.M)
bad = checked = 0
for i in range(1, len(secs), 2):
    tag, body = secs[i], secs[i + 1]
    m = re.search(r"(\d+|One|one) merges? since (v[\d.]+)", body)
    if not m:
        continue
    n = 1 if m.group(1).lower() == "one" else int(m.group(1))
    prev = m.group(2)
    try:
        log = subprocess.run(["git", "-C", repo, "log", "--first-parent", "--format=%s", f"{prev}..{tag}"],
                             capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError:
        print("NO TAG", tag, prev); continue
    git_prs = set(re.findall(r"^Merge pull request #(\d+)", log, re.M))
    listed = set(re.findall(r"#(\d+)", body))
    checked += 1
    issues = []
    if n != len(git_prs): issues.append(f"stated={n} git={len(git_prs)}")
    bullets = set()
    for line in re.findall(r"^- ((?:#\d+,? (?:and )?)+)", body, re.M):
        bullets |= set(re.findall(r"#(\d+)", line))
    if bullets - git_prs: issues.append(f"bullet-not-in-range={sorted(bullets-git_prs)}")
    if git_prs - listed: issues.append(f"git-not-named={sorted(git_prs-listed)}")
    if issues:
        bad += 1; print("MISMATCH", tag, "since", prev, "; ".join(issues))
print(f"RESULT sections_checked={checked} mismatched={bad}")
