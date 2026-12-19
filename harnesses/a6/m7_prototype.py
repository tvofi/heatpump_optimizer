"""M7 prototype harness: apply one prototype patch to a temp COPY of the tree and print the clone metrics
before and after, as tools/audit/archscore/vector.py measures them (every counter on).

    PYTHONPATH=tests/hastub python3 harnesses/m7_prototype.py harnesses/m7_p1_live_reader.patch

Run from the repository root. The working tree is never edited: the package (and the tests/ files a patch
touches) is copied to a temp dir, the patch applied there with ``patch -p1``. Prints one RESULT line:
``RESULT <patch> duplication_copies B->A literal_clone_copies B->A shape_copies B->A coord_footprint B->A``.
``--null`` measures the unpatched copy twice (the null control: it must read B->B everywhere).
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path.cwd()
sys.path.insert(0, str(REPO / "tools" / "audit"))
from archscore import vector as V  # noqa: E402

METRICS = ("duplication_copies", "literal_clone_copies", "shape_copies", "coord_footprint")
JOBS = {"structure", "literal_clone_copies", "shape_copies", "footprint"}


def copy_tree(dst: Path) -> None:
    shutil.copytree(REPO / "custom_components", dst / "custom_components",
                    ignore=shutil.ignore_patterns("__pycache__"))
    (dst / "tests").mkdir()
    for f in ("seam_map.json", "features_model.py"):
        shutil.copy(REPO / "tests" / f, dst / "tests" / f)


def measure(root: Path) -> dict:
    v = V.measure(root, only=JOBS)
    return {m: v.get(m) for m in METRICS}


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    null = "--null" in sys.argv
    patch = Path(args[0]).resolve()
    with tempfile.TemporaryDirectory(prefix="m7proto-") as tmp:
        root = Path(tmp)
        copy_tree(root)
        before = measure(root)
        if not null:
            r = subprocess.run(["patch", "-p1", "-s", "--forward", "-d", str(root), "-i", str(patch)],
                               capture_output=True, text=True)
            if r.returncode:
                print("patch failed:", r.stdout, r.stderr)
                return 2
        after = measure(root)
    print(f"RESULT {patch.name}{' (null)' if null else ''} "
          + " ".join(f"{m} {before[m]}->{after[m]}" for m in METRICS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
