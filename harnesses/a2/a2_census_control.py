"""Control for the independent census (a2_reach_census.py): it must read 0 on the baseline and must SEE
the dead code the archscore counters miss (H1's mutual pair and dead chain, H6's unpacked constants).
Runs the census in both modes on a temp copy, before and after the plant."""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import _a2lib as L  # noqa: E402

PLANT = ("\n\ndef _a2_orphan(n=0):\n    return _a2_peer(n - 1) if n > 0 else 0\n"
         "\n\ndef _a2_peer(n=0):\n    return _a2_orphan(n - 1) if n > 0 else 0\n"
         "\n\nclass _A2Window:\n    def a2_span_hours(self):\n        return 1.0\n"
         "\n\ndef _a2_hours(win):\n    return win.a2_span_hours() if isinstance(win, _A2Window) else 0.0\n"
         "\n\nA2_SPARE_ON, A2_SPARE_OFF = 3, 4\n")


def census(root: Path, *flags: str) -> str:
    out = subprocess.run([sys.executable, str(HERE / "a2_reach_census.py"), "--root", str(root), *flags],
                         capture_output=True, text=True, check=True).stdout
    return " | ".join(ln for ln in out.splitlines() if ln.startswith(("UNREACHABLE", "RESULT")))


def main() -> None:
    root = L.copy_tree()
    for flags in ((), ("--strict",)):
        print(f"RESULT baseline {flags or '(conservative)'}: {census(root, *flags)}")
    L.append(root, "drift.py", PLANT)
    for flags in ((), ("--strict",)):
        print(f"RESULT planted(7 dead) {flags or '(conservative)'}: {census(root, *flags)}")
    shutil.rmtree(root)


if __name__ == "__main__":
    main()
