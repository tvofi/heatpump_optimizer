"""bare_names.py <repo> [ref] [dir with changed files]: tracked tools that give a commit a seat's fixed name without the hash. The builder's class test.
Reads tools/, .claude/hooks and .github; a line may stay only with its reason in OK."""
import re, subprocess, sys, pathlib
repo, ref, new = (sys.argv[1:] + ["origin/main", ""][len(sys.argv) - 2:])[:3]
P = re.compile(r"""(user\.name[= ]|GIT_(?:AUTHOR|COMMITTER)_NAME["']?[=:] ?|--author=)["'{\\$]*(?:tvofi|hpo-fixer|SEAT_NAME)\b(?! ["']?\$)""")
OK = [  # file, text the line holds, why it may stay
    ("tools/audit/seat/cloud-setup.sh", "SEAT_NAME", "the box's setup, shared by later sessions; the hook writes the name over it"),
    ("tools/audit/seat/cloud_dispatch.py", "SEAT_NAME", "queue and verdict refs, and the text `git config`, which the hook's variables override"),
    ("tools/audit/seat/agy_cloud_dispatch.py", "SEAT_GIT_ARGS", "the queue ref"),
    ("tools/audit/seat/ref_privacy.py", "commit ...", "text of a refusal"),
    ("tools/audit/seat/ref_privacy.py", "git commit --author", "text of a refusal"),
    ("tools/audit/seat/update_pr.sh", "-qm base", "self-test"), ("tools/audit/seat/update_pr.sh", "handoff/t", "self-test")]
bad = 0
for f in subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", ref, "tools", ".claude/hooks", ".github"], capture_output=True, text=True).stdout.split():
    if f.endswith((".md", ".json")): continue
    q = pathlib.Path(new, f)
    s = q.read_text() if new and q.is_file() else subprocess.run(["git", "-C", repo, "show", f"{ref}:{f}"], capture_output=True).stdout.decode(errors="replace")
    for n, l in enumerate(s.splitlines(), 1):
        if P.search(l):
            why = next((w for a, b, w in OK if a == f and b in l), None)
            bad += not why; print(f"{'ok  ' if why else 'BARE'} {f}:{n}" + (f" ({why})" if why else ""))
print("without the hash and without a reason:", bad)
