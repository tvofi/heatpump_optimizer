"""H5 at full strength: the whole archscore vector (vector.py, every counter on, clone census included)
and score.py's verdict for the baseline against H5's two plants (CoordinatorBody mixin in coordinator.py
= 05b's spelling, and the same mixin in coordinator_body.py)."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import a2_flatten_cross_module_base as H  # noqa: E402

L = H.L
VEC = L.REPO / "tools/audit/archscore/vector.py"
SCORE = L.REPO / "tools/audit/archscore/score.py"


def vector(root: Path, out: Path) -> dict:
    v = subprocess.run([sys.executable, str(VEC), str(root)], capture_output=True, text=True, check=True).stdout
    out.write_text(v)
    return json.loads(v)


def main() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="a2full-"))
    base = L.copy_tree()
    vb = vector(base, tmp / "base.json")
    shutil.rmtree(base)
    for label, out in (("control_mixin_in_coordinator_py", False), ("hole_mixin_in_coordinator_body_py", True)):
        root = L.copy_tree()
        H.split(root, out)
        vh = vector(root, tmp / f"{label}.json")
        shutil.rmtree(root)
        moved = {k: (vb[k], vh[k]) for k in sorted(vb) if not k.startswith("_") and vb[k] != vh[k]}
        verdict = subprocess.run([sys.executable, str(SCORE), "--delta", str(tmp / "base.json"), str(tmp / f"{label}.json")],
                                 capture_output=True, text=True).stdout.strip().splitlines()
        print(f"RESULT {label}: _inlined_bases={vh['_inlined_bases']} moved={moved}")
        print("   score: " + " / ".join(ln.strip() for ln in verdict[:3]))
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
