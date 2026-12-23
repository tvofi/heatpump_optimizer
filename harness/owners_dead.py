#!/usr/bin/env python3
"""Verifier D11-late, s2-07. Dead CODEOWNERS patterns by git's own matcher (`git ls-files -i -c --exclude=<pattern>`), and decision records
whose front-matter status and body `Status:` word differ. Null: a planted pattern /README.md must match, /no/such must not.
Run: python3 owners_dead.py --repo R --ref SHA (uses a throwaway index)"""
import argparse, os, re, subprocess, tempfile
p = argparse.ArgumentParser(); [p.add_argument(x, required=True) for x in ("--repo", "--ref")]; a = p.parse_args()
e = dict(os.environ, GIT_INDEX_FILE=os.path.join(tempfile.mkdtemp(), "i")); g = lambda *x: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True, env=e).stdout
g("read-tree", a.ref); m = lambda q: bool(g("ls-files", "-i", "-c", f"--exclude={q}").strip())
P = [l.split()[0] for l in g("show", f"{a.ref}:.github/CODEOWNERS").split("\n") if l.strip() and not l.startswith("#")]
d = [q for q in P if not m(q)]; print(f"RESULT patterns={len(P)} dead={len(d)} null_live={m('/README.md')} null_dead={m('/no/such')}", d)
bad = []
for f in g("ls-files", "dev/governance/decisions/0*.md").split():
    t = g("show", f"{a.ref}:{f}"); fm = re.match(r"---\n(.*?)\n---", t, re.S); fm = fm.group(1) if fm else ""
    s = re.search(r"^status:\s*(\S+)", fm, re.M); b = re.search(r"^Status:\s*(\w+)", t, re.M); sb = re.search(r"^superseded-by:\s*(\S.*)$", fm.replace("superseded-by: []", ""), re.M)
    print("INFO", f.split("/")[-1][:4], "front", s and s.group(1), "| superseded-by", sb and sb.group(1)[:40], "| body", b and b.group(1))
    if (s and b and s.group(1) != b.group(1)) or (s and s.group(1) == "accepted" and sb): bad.append(f.split("/")[-1][:4])
print(f"RESULT status_disagrees={len(bad)}", bad)
