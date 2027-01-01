"""Import a package straight from git objects: no tree on disk.

mount_pkg(name, sha, path) makes ``name`` importable from ``sha:path``.
REPO comes from the environment (NUMBER_DOOR_REPO) or the working directory.
"""
import importlib.abc
import importlib.util
import os
import subprocess
import sys

REPO = os.environ.get("NUMBER_DOOR_REPO", ".")


class _Blobs:
    def __init__(self, sha, root):
        self.sha, self.root = sha, root
        out = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--full-tree", sha, root + "/"],
                             capture_output=True, text=True, check=True).stdout
        self.files = {}
        for line in out.splitlines():
            meta, path = line.split("\t", 1)
            self.files[path[len(root) + 1:]] = meta.split()[2]
        self.proc = subprocess.Popen(["git", "-C", REPO, "cat-file", "--batch"],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def read(self, rel):
        self.proc.stdin.write((self.files[rel] + "\n").encode())
        self.proc.stdin.flush()
        size = int(self.proc.stdout.readline().split()[2])
        data = self.proc.stdout.read(size)
        self.proc.stdout.read(1)
        return data


class Finder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def __init__(self):
        self.mounts = {}

    def _rel(self, fullname):
        for name, (blobs, sub) in self.mounts.items():
            if fullname == name or fullname.startswith(name + "."):
                tail = fullname[len(name):].lstrip(".").replace(".", "/")
                base = "/".join(p for p in (sub, tail) if p)
                cands = ((base + "/__init__.py" if base else "__init__.py", True), (base + ".py", False))
                for cand, pkg in cands:
                    if cand in blobs.files:
                        return blobs, cand, pkg
                if not base or any(f.startswith(base + "/") for f in blobs.files):
                    return blobs, None, True
        return None

    def find_spec(self, fullname, path=None, target=None):
        hit = self._rel(fullname)
        if hit is None:
            return None
        blobs, rel, pkg = hit
        origin = "/gitpkg/%s/%s/%s" % (blobs.sha[:12], blobs.root, rel or "")
        spec = importlib.util.spec_from_loader(fullname, self, is_package=pkg, origin=origin)
        spec.has_location = True
        if pkg:
            spec.submodule_search_locations = [os.path.dirname(origin)]
        return spec

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        blobs, rel, _pkg = self._rel(module.__name__)
        if rel is None:
            return
        code = compile(blobs.read(rel), module.__spec__.origin, "exec")
        exec(code, module.__dict__)


FINDER = Finder()
sys.meta_path.insert(0, FINDER)
sys.dont_write_bytecode = True


def mount_pkg(name, sha, path="custom_components/heatpump_optimizer"):
    FINDER.mounts[name] = (_Blobs(sha, path), "")


def mount_dir(sha, path):
    """Mount every top-level module and package of a directory under its own name."""
    blobs = _Blobs(sha, path)
    for top in sorted({f.split("/", 1)[0] for f in blobs.files}):
        if top.endswith(".py"):
            FINDER.mounts[top[:-3]] = (blobs, top[:-3])
        elif any(f.startswith(top + "/") and f.endswith(".py") for f in blobs.files):
            FINDER.mounts[top] = (blobs, top)
