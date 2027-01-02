"""Sixteen trees: main with every subset of the four members' production diffs, each with the joined head's tests."""
import itertools, os, shutil, subprocess
ROOT = os.environ["JOIN_TREE"]; OUT = os.environ["JOIN_OUT"]; T = OUT + "/t16"
MAIN = "33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65"; HEAD = "5a84ca0d97c8a9a8ca8dc6d6e253eee7f96f5965"
M = {"t": "156367a436ca8655c59cc10465909b1976879319", "s": "f18e685fe34e39622ea273a71079d103f9166a6f",
     "l": "c626824436f5d5c9c7278bab654d79bab4a16707", "b": "c4e55564b1c1e83287bf94a0c545944baed72bdc"}
IDX = OUT + "/trees.index"; ENV = dict(os.environ, GIT_INDEX_FILE=IDX)


def git(*a, inp=None, raw=False):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, env=ENV, input=inp)
    assert r.returncode == 0, (a, r.stderr.decode())
    return r.stdout if raw else r.stdout.decode().strip()


def unpack(tree, dest, *paths):
    os.makedirs(dest, exist_ok=True)
    data = git("archive", tree, *paths, raw=True)
    subprocess.run(["tar", "-x", "-C", dest], input=data, check=True)


shutil.rmtree(T, ignore_errors=True)
base = T + "/_base"; os.makedirs(base)
for p in ("tests", "dev", "docs", "tools", "README.md", "VERSION"):
    unpack(HEAD, base, p)
diffs = {m: git("diff", "--binary", "--full-index", "--no-renames", git("merge-base", MAIN, sha), sha, "--",
                "custom_components", raw=True) for m, sha in M.items()}
for n in range(5):
    for sub in itertools.combinations("tslb", n):
        name = "".join(sub) or "main"
        git("read-tree", MAIN)
        for m in sub:
            git("apply", "--cached", "--whitespace=nowarn", "-", inp=diffs[m])
        tree = git("write-tree"); d = f"{T}/{name}"
        subprocess.run(["cp", "-al", base, d], check=True)
        unpack(tree, d, "custom_components")
        print(name, git("rev-parse", f"{tree}:custom_components")[:12], flush=True)
print("joined head", git("rev-parse", f"{HEAD}:custom_components")[:12],
      "main", git("rev-parse", f"{MAIN}:custom_components")[:12])
