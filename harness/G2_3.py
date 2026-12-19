"""Run from tree root: python3 -I <this>
Metric: number of policy-corpus files (policy_lint.mjs policyFiles(), the set
CLAUDE.md calls policy and says needs the owner's approving review "which
main-protect-checks's code-owner rule requires") for which .github/CODEOWNERS,
read last-match-wins as GitHub does, names no owner.
Key: the owner list of the last matching CODEOWNERS pattern."""
import fnmatch, json, subprocess, sys
files = json.loads(subprocess.run(['node', '-e',
  "import('./tools/policy/policy_lint.mjs').then(m=>console.log(JSON.stringify(m.policyFiles())))"],
  capture_output=True, text=True).stdout.strip().splitlines()[-1])
rules = []
for line in open('.github/CODEOWNERS'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    pat, *owners = line.split()
    rules.append((pat, owners))
def match(pat, f):
    p = pat.lstrip('/')
    if p.endswith('/'): return f.startswith(p)
    return fnmatch.fnmatch(f, p) or f == p
import os
files = [subprocess.run(['node','-e',"import('./tools/policy/counts.mjs').then(m=>console.log(m.at(process.argv[1])))",f],capture_output=True,text=True).stdout.strip().splitlines()[-1] for f in files]
files += [f for f in subprocess.run(['git','ls-files','dev/governance'],capture_output=True,text=True).stdout.split() if f.endswith('.md')]
files = sorted(set(os.path.relpath(f) for f in files if os.path.exists(f)))
unowned = []
for f in files:
    owners = None
    for pat, o in rules:
        if match(pat, f): owners = o
    if not owners: unowned.append(f)
print('policy files:', len(files))
for f in unowned: print('  unowned:', f)
print(f'RESULT unowned_policy_files={len(unowned)}')
