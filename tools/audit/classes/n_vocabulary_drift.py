#!/usr/bin/env python3
"""Enumerator for class N-vocabulary-drift (#3766).

Checks the three writer/reader vocabulary seams swept in round 11
(sweep-N-vocabulary-drift.md):
  1. Every word in ``tools/audit/seat/roster_lib.py`` ``STAGE_KIND`` is present
     in ``.claude/workflows/web-fix-wave.js`` ``KNOWN_STAGES``.
  2. Every word in ``tools/audit/seat/bus.sh`` ``MECHANICAL_CLASSES`` is present
     in ``.claude/workflows/web-fix-wave.js`` ``VERDICT_CLASSES``.
  3. ``tools/policy/policy_lint.mjs`` ``checkPrBody`` checks ``frictionResolves(e.id)``
     so an unresolvable ``## Friction`` id is refused.

Usage:
  python3 tools/audit/classes/n_vocabulary_drift.py [--root DIR] [--null | --perturb | --controls]
"""
from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def scan(root: Path) -> list[str]:
    seams: list[str] = []
    rl = (root / "tools/audit/seat/roster_lib.py").read_text(encoding="utf-8")
    wave = (root / ".claude/workflows/web-fix-wave.js").read_text(encoding="utf-8")
    bus = (root / "tools/audit/seat/bus.sh").read_text(encoding="utf-8")
    pl = (root / "tools/policy/policy_lint.mjs").read_text(encoding="utf-8")

    sk = re.search(r"STAGE_KIND\s*=\s*\((.*?)\n\)", rl, re.S)
    stages = re.findall(r'\(\s*"([a-z0-9-]+)"\s*,', sk.group(1)) if sk else []
    ks = re.search(r"const KNOWN_STAGES = \[([^\]]*)\]", wave)
    known = set(re.findall(r"'([a-z0-9-]+)'", ks.group(1))) if ks else set()
    for w in stages:
        if w not in known:
            seams.append(f"stage {w} missing from web-fix-wave.js KNOWN_STAGES")

    mc = re.search(r'^MECHANICAL_CLASSES="([^"]*)"', bus, re.M)
    mech = mc.group(1).split() if mc else []
    vc = re.search(r"const VERDICT_CLASSES = \[(.*?)\n\]", wave, re.S)
    vc_body = "\n".join(ln for ln in (vc.group(1) if vc else "").splitlines() if not ln.lstrip().startswith("//"))
    verdicts = set(re.findall(r"'([a-z0-9-]+)'", vc_body))
    for w in mech:
        if w not in verdicts:
            seams.append(f"verdict {w} missing from web-fix-wave.js VERDICT_CLASSES")

    if not re.search(r"frictionResolves\s*\(", pl):
        seams.append("policy_lint.mjs checkPrBody missing frictionResolves() check")
    return seams


def _fixture(perturb: bool) -> Path:
    d = Path(tempfile.mkdtemp(prefix="vocab-drift-"))
    for rel, body in (
        ("tools/audit/seat/roster_lib.py", 'STAGE_KIND = (\n    ("queued", "derivable"),\n)\n'),
        (
            ".claude/workflows/web-fix-wave.js",
            "const VERDICT_CLASSES = [\n  'body',\n]\nconst KNOWN_STAGES = [" + ("" if perturb else "'queued'") + "]\n",
        ),
        ("tools/audit/seat/bus.sh", 'MECHANICAL_CLASSES=" body "\n'),
        ("tools/policy/policy_lint.mjs", "if (!frictionResolves(e.id)) throw 1\n"),
    ):
        p = d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    return d


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(HERE))
        import ratchet
        return ratchet.main(["--controls", "N-vocabulary-drift"])
    if "--null" in argv or "--perturb" in argv:
        root = _fixture("--perturb" in argv)
    else:
        root = Path(argv[argv.index("--root") + 1] if "--root" in argv else ".").resolve()
    seams = scan(root)
    for s in seams:
        print(f"SEAM {s}")
    print(f"RESULT seams={len(seams)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
