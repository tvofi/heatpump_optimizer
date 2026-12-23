# usage: h_cli.py <tree>  -- temp git copy: usage lines, --list class counts, licence arm reading --commits-file.
import os, re, shutil, subprocess, sys, tempfile
root = os.path.abspath(sys.argv[1]); tmp = tempfile.mkdtemp(); w = os.path.join(tmp, "w")
os.environ["HPO_PLANDATA"] = os.path.join(tmp, "pd")
shutil.copytree(root, w, symlinks=True, ignore=shutil.ignore_patterns("rounds", "__pycache__", "node_modules", ".git"))
g = ["git", "-c", "user.name=x", "-c", "user.email=x@x", "-c", "gc.auto=0", "-C", w]
subprocess.run(["git", "init", "-q", "-b", "main", w], check=True)
for a in (["add", "-A", "-f"], ["commit", "-qm", "x"], ["update-ref", "refs/remotes/origin/main", "HEAD"]): subprocess.run(g + a, check=True)
def run(*a): return subprocess.run(["node", *a], cwd=w, capture_output=True, text=True, timeout=90)
src = open(os.path.join(w, "tools/policy/policy_lint.mjs")).read(); head = src[:src.index("\nimport ")]
uses = [l for l in head.splitlines() if re.match(r"//\s+(\.\.\. (\| )?)?.*node \S+policy_lint\.mjs", l)]
dead = 0
for l in uses:
    p = re.search(r"node (\S+policy_lint\.mjs)", l)[1]
    dead += "MODULE_NOT_FOUND" in run(p, "--list").stderr
print("usage lines with node", len(uses), "dead", dead)
names = re.findall(r"^  (\S+) ", run("tools/policy/policy_lint.mjs", "--list").stdout, re.M)
print("--list classes", len(names), " ".join(names))
body = os.path.join(tmp, "b.md")
open(body, "w").write("## Contribution licence\n\n- [x] I certify under the licence\n\nThird-party: none\n")
h = subprocess.run(g + ["rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
for who in ("Bankaifan", "tvofi"):
    c = os.path.join(tmp, "c.tsv"); open(c, "w").write("%s\t%s\t%s\ttrue\n" % ("a" * 40, who, who))
    out = run("tools/policy/policy_lint.mjs", "--pr-body", body, "--head", h, "--base", h, "--author", "app/hpo-author", "--commits-file", c).stdout
    print("commits author", who, "-> outside-contributor refusal:", "outside contributor" in out)
shutil.rmtree(tmp, ignore_errors=True)
