"""Names this branch removes at module or class level, and whether a neighbour's branch still uses one in lines it adds."""
import ast
import re
import subprocess
import sys

BASE, HEAD = "4989674191b5", "1650df0a0332"
PKG = "custom_components/heatpump_optimizer"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def names(sha, path):
    src = git("show", f"{sha}:{path}")
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return set()
    out = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(node.name)
            if isinstance(node, ast.ClassDef):
                out |= {f"{node.name}.{m.name}" for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))}
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            for t in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                if isinstance(t, ast.Name):
                    out.add(t.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            out |= {(a.asname or a.name).split(".")[0] for a in node.names}
    return out


files = [f for f in git("diff", "--name-only", f"{BASE}..{HEAD}", "--", PKG).split() if f.endswith(".py")]
gone = {}
for f in files:
    for name in names(BASE, f) - names(HEAD, f):
        gone.setdefault(name, []).append(f.split("/")[-1])
print("gone:", {k: v for k, v in sorted(gone.items())})
for ref in sys.argv[1:]:
    sha = git("rev-parse", ref).strip()
    mb = git("merge-base", "4989674191b5", sha).strip()
    print(f"\n######## {ref} {sha[:12]} merge-base {mb[:12]}")
    theirs = [f for f in git("diff", "--name-only", f"{mb}..{sha}", "--", "custom_components", "tests").split()]
    ours = [f for f in git("diff", "--name-only", f"{BASE}..{HEAD}", "--", "custom_components", "tests").split()]
    print("files in common:", [f.split("/")[-1] for f in theirs if f in ours])
    merged = subprocess.run(["git", "merge-tree", "--write-tree", "--name-only", HEAD, sha], capture_output=True, text=True)
    lines = merged.stdout.split("\n")
    print("merge:", "clean" if merged.returncode == 0 else "conflicts " + ", ".join(x for x in lines[1:] if x and not x.startswith(("Auto", "CONFLICT")))[:600])
    diff = git("diff", "-U0", f"{mb}..{sha}", "--", PKG)
    current = ""
    for line in diff.split("\n"):
        if line.startswith("+++ "):
            current = line[6:].split("/")[-1]
        elif line.startswith("+") and not line.startswith("+++"):
            for name in gone:
                short = name.split(".")[-1]
                if re.search(rf"\b{re.escape(short)}\b", line) and len(short) > 3 and short not in ("math", "Real"):
                    print(f"  uses {name} ({','.join(gone[name])}) in {current}: {line[:170]}")
                    break
