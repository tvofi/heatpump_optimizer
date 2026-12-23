#!/usr/bin/env python3
"""Enumerator for class N-vocabulary-drift (#3766).

Checks the three writer/reader vocabulary seams swept in round 11
(sweep-N-vocabulary-drift.md):
  1. Every word in ``tools/audit/seat/roster_lib.py`` ``STAGE_KIND`` is present
     in ``.claude/workflows/web-fix-wave.js`` ``KNOWN_STAGES``.
  2. Every word in ``tools/audit/seat/bus.sh`` ``MECHANICAL_CLASSES`` is present
     in ``.claude/workflows/web-fix-wave.js`` ``VERDICT_CLASSES``.
  3. ``checkPrBody`` in ``tools/policy/policy_lint.mjs`` refuses, as an error, a
     ``## Friction`` id ``frictionResolves`` does not accept.
A vocabulary or function it cannot find is refused (exit 1): an empty word list
is an unread source, not a clean one.

Usage:
  python3 tools/audit/classes/n_vocabulary_drift.py [--root DIR]
      [--null | --perturb [PLANT] | --broken NAME | --controls]
"""
from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROSTER, WAVE = "tools/audit/seat/roster_lib.py", ".claude/workflows/web-fix-wave.js"
BUS, LINT = "tools/audit/seat/bus.sh", "tools/policy/policy_lint.mjs"


def _block(text: str, pattern: str, rel: str, name: str) -> str:
    """The text `pattern` captures: the named vocabulary's or function's body."""
    m = re.search(pattern, text, re.M | re.S)
    if m is None:
        raise SystemExit(f"REFUSE {rel}: {name} not found")
    return "\n".join(ln for ln in m.group(1).splitlines() if not ln.lstrip().startswith("//"))


def _words(block: str, word: str, rel: str, name: str) -> list[str]:
    found = re.findall(word, block)
    if not found:
        raise SystemExit(f"REFUSE {rel}: {name} holds no word this reads")
    return found


def scan(root: Path) -> list[str]:
    text = {rel: (root / rel).read_text(encoding="utf-8") for rel in (ROSTER, WAVE, BUS, LINT)}

    def words(rel: str, name: str, pattern: str, word: str) -> list[str]:
        return _words(_block(text[rel], pattern, rel, name), word, rel, name)

    quoted = r"'([a-z0-9-]+)'"
    stages = words(ROSTER, "STAGE_KIND", r"^STAGE_KIND\s*=\s*\((.*?)\n\)", r'\(\s*"([a-z0-9-]+)"\s*,')
    known = words(WAVE, "KNOWN_STAGES", r"^const KNOWN_STAGES = \[([^\]]*)\]", quoted)
    mechanical = words(BUS, "MECHANICAL_CLASSES", r'^MECHANICAL_CLASSES="([^"]*)"', r"\S+")
    verdicts = words(WAVE, "VERDICT_CLASSES", r"^const VERDICT_CLASSES = \[(.*?)\n\]", quoted)
    seams = [f"stage {w} missing from web-fix-wave.js KNOWN_STAGES" for w in stages if w not in known]
    seams += [f"verdict {w} missing from web-fix-wave.js VERDICT_CLASSES" for w in mechanical if w not in verdicts]
    check = _block(text[LINT], r"^function checkPrBody\((.*?)\n\}", LINT, "checkPrBody")
    if not re.search(r"if \((?:e\.id && )?!frictionResolves\(e\.id\)\) \{\s*out\.push\(\{ severity: 'error'", check):
        seams.append("policy_lint.mjs checkPrBody does not refuse an id frictionResolves rejects")
    return seams


CLEAN = {
    ROSTER: 'STAGE_KIND = (\n    ("queued", "derivable"),\n)\n',
    WAVE: "const VERDICT_CLASSES = [\n  'body',\n  'contract',\n]\nconst KNOWN_STAGES = ['queued', 'merged']\n",
    BUS: 'MECHANICAL_CLASSES=" body "\n',
    LINT: ("function frictionResolves(id) {\n  return true\n}\n"
           "function checkPrBody(bodyPath) {\n    if (e.id && !frictionResolves(e.id)) {\n"
           "      out.push({ severity: 'error', check: 'pr-body' })\n    }\n}\n"),
}
# One plant per seam, each the pre-fix state of one of #3766's instances.
PLANTS = {
    "stage": (WAVE, "'queued', ", ""),
    "verdict": (WAVE, "  'body',\n", ""),
    "friction": (LINT, "if (e.id && !frictionResolves(e.id)) {", "if (false) {"),
}
VOCABULARIES = {"STAGE_KIND": ROSTER, "KNOWN_STAGES": WAVE, "MECHANICAL_CLASSES": BUS,
                "VERDICT_CLASSES": WAVE, "checkPrBody": LINT}


def _fixture(edit: tuple[str, str, str] | None = None) -> Path:
    files = dict(CLEAN)
    if edit:
        rel, old, new = edit
        if files[rel].count(old) != 1:
            raise SystemExit(f"REFUSE fixture: {old!r} occurs {files[rel].count(old)} times in {rel}, want 1")
        files[rel] = files[rel].replace(old, new)
    d = Path(tempfile.mkdtemp(prefix="vocab-drift-"))
    for rel, body in files.items():
        p = d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    return d


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(HERE))
        import ratchet
        return ratchet.main(["--controls", "N-vocabulary-drift"])
    if "--null" in argv:
        root = _fixture()
    elif "--perturb" in argv:
        named = argv[argv.index("--perturb") + 1:]
        root = _fixture(PLANTS[named[0] if named else "stage"])
    elif "--broken" in argv:
        name = argv[argv.index("--broken") + 1]
        root = _fixture((VOCABULARIES[name], name, "RENAMED"))
    else:
        root = Path(argv[argv.index("--root") + 1] if "--root" in argv else ".").resolve()
    seams = scan(root)
    for s in seams:
        print(f"SEAM {s}")
    print(f"RESULT seams={len(seams)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
