"""R13-NUMBER-DOOR: does a name this change moved or removed go missing once another branch is merged with it?

    python3 merge_names.py REPO HEAD REF ...

Each REF is merged with HEAD in git's own objects (nothing on disk). In the merged package every
``from .module import name``, every ``module.name`` of a sibling module and every bare name is looked up;
what is missing there but not in either parent is printed, with the files that conflict.
"""
import ast
import builtins
import subprocess
import sys

repo, head, refs = sys.argv[1], sys.argv[2], sys.argv[3:]
PKG = "custom_components/heatpump_optimizer"


def git(*args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)


parsed = {}


def module(blob):
    """(names defined at the top, names imported from siblings, attribute uses of sibling modules, bare names never bound)."""
    if blob in parsed:
        return parsed[blob]
    text = git("cat-file", "blob", blob).stdout
    try:
        tree = ast.parse(text)
    except SyntaxError:
        parsed[blob] = None
        return None
    top, asked, mods = set(), set(), {}
    for st in ast.walk(tree):
        if isinstance(st, ast.ImportFrom) and st.level:
            for a in st.names:
                if st.module is None:
                    mods[a.asname or a.name] = a.name
                else:
                    asked.add((st.module, a.name))
    def bind(body):
        for st in body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                top.add(st.name)
            elif isinstance(st, (ast.Import, ast.ImportFrom)):
                top.update((a.asname or a.name).split(".")[0] for a in st.names)
            elif isinstance(st, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.For, ast.With)):
                top.update(n.id for n in ast.walk(st) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store))
            for part in ("body", "orelse", "finalbody"):
                if isinstance(st, (ast.If, ast.Try, ast.For, ast.With)):
                    bind(getattr(st, part, []) or [])
            for h in getattr(st, "handlers", []):
                bind(h.body)
    bind(tree.body)
    bound = set(top) | set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__package__"}
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            bound.add(n.id)
        elif isinstance(n, ast.arg):
            bound.add(n.arg)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(n.name)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            bound.update((a.asname or a.name).split(".")[0] for a in n.names)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            bound.add(n.name)
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            bound.add(n.name)
        elif type(n).__name__ in ("TypeVar", "ParamSpec"):
            bound.add(n.name)
    loose = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)} - bound
    uses = {(mods[n.value.id], n.attr) for n in ast.walk(tree)
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in mods}
    parsed[blob] = (top, asked, uses, loose)
    return parsed[blob]


def missing(tree):
    files = {}
    for line in git("ls-tree", tree, f"{PKG}/").stdout.splitlines():
        meta, path = line.split("\t", 1)
        if path.endswith(".py"):
            files[path.rsplit("/", 1)[1][:-3]] = meta.split()[2]
    out = set()
    for name, blob in files.items():
        got = module(blob)
        if got is None:
            out.add((name, "does not parse (conflict marks)"))
            continue
        out |= {(name, f"name {x}") for x in got[3]}
        for mod, want in got[1] | got[2]:
            if mod in files and (there := module(files[mod])) is not None and want not in there[0] and want not in files and not want.startswith("__"):
                out.add((name, f"{mod}.{want}"))
    return out


ours = missing(head)
print("missing in the head itself:", sorted(ours))
for ref in refs:
    run = git("merge-tree", "--write-tree", "--name-only", "--no-messages", head, ref)
    lines = run.stdout.split("\n")
    tree, conflicts = lines[0], [l for l in lines[1:] if l]
    extra = missing(tree) - ours - missing(ref)
    short = [c.rsplit("/", 1)[-1] for c in conflicts]
    print(f"{ref.rsplit('/', 1)[1]} {git('rev-parse', '--short=10', ref).stdout.strip()} conflicts={short} missing={sorted(e for e in extra if 'does not parse' not in e[1])}")
