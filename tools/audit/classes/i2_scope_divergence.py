#!/usr/bin/env python3
"""Enumerator for class I2 (#3761): scope/keep-set divergence in audit instruments.

Checks the two instrument seams swept in round 11 (sweep-I2.md):
  A  strip-keep: every existing earlier-round file cited by
     ``dev/audit/config/bundles.json`` (``evidence``) or by non-docstring AST
     string constants in ``tools/**/*.py`` (outside ``tools/audit/round*``) must
     appear in ``tools/audit/prepare_baseline.sh --print-keep``'s output.
  C  plant scope: ``tools/audit/text_ledger.py`` ``run_check(..., do_plant=True)``
     on a D5 file list whose first entry is ``README.md`` followed by a JS file
     must plant into the yielding file and return ``plant_refused=1``.

Family B (``tests/closure.py select`` file-level over-scoping) is the accepted
over-scope direction (RCA-BULK-2) guarded by the strace recorder, so it is not
counted as an open seam here.

Usage:
  python3 tools/audit/classes/i2_scope_divergence.py [--tree DIR] [--null | --perturb | --broken | --controls]
"""
from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUND_LIT = re.compile(r"(?:dev/audit/rounds/|tools/audit/)round[A-Za-z0-9_.-]*(?:/[A-Za-z0-9_.-]+)*")


def _required_round_files(root: Path) -> dict[str, list[str]]:
    """Earlier-round files required by bundles.json evidence or tools/**/*.py non-docstring strings."""
    req: dict[str, list[str]] = {}
    bundles = root / "dev/audit/config/bundles.json"
    if bundles.is_file():
        for b in json.loads(bundles.read_text(encoding="utf-8")).get("bundles", []):
            ev = b.get("evidence")
            if isinstance(ev, str):
                for m in ROUND_LIT.findall(ev):
                    rel = m.rstrip("/.")
                    if (root / rel).is_file():
                        req.setdefault(rel, []).append("bundles.json")
    tools = root / "tools"
    if tools.is_dir():
        for p in sorted(tools.rglob("*.py")):
            rel_t = p.relative_to(root).as_posix()
            if rel_t.startswith("tools/audit/round"):
                continue
            tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"), rel_t)
            doc_ids = set()
            for node in ast.walk(tree):
                if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str):
                        doc_ids.add(id(node.body[0].value))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in doc_ids:
                    for m in ROUND_LIT.findall(node.value):
                        rel = m.rstrip("/.")
                        if (root / rel).is_file():
                            req.setdefault(rel, []).append(rel_t)
    return req


def _keep_set(root: Path, script: Path, cur_round: str = "12") -> set[str]:
    out = subprocess.check_output(
        ["bash", str(script), "--print-keep", str(root), cur_round],
        text=True,
    )
    return {line.strip() for line in out.splitlines() if line.strip()}


def scan(root: Path, script: Path, *, check_plant: bool = True) -> list[str]:
    seams: list[str] = []
    keep = _keep_set(root, script)
    for rel, callers in sorted(_required_round_files(root).items()):
        if rel not in keep:
            seams.append(f"strip-keep {rel} (read by {','.join(sorted(set(callers)))})")
    if check_plant:
        sys.path.insert(0, str(root / "tools" / "audit"))
        import importlib
        tl = importlib.import_module("text_ledger")
        js_rel = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
        if (root / "README.md").is_file() and (root / js_rel).is_file():
            files = ["README.md", js_rel]
            units = tl.enumerate_units(root, files, "D5")
            ledger = "\n".join(
                ["\t".join(tl.HEADER)] + [f"{u[0]}\t{u[1]}\tno-claim\t-\t-\t-\t-" for u in units]
            )
            lines: list[str] = []
            rc = tl.run_check(root, files, "D5", ledger, True, lines.append)
            if rc != 0 or not any("RESULT plant_refused=1" in ln for ln in lines):
                seams.append(f"plant-scope D5 files={files} rc={rc}")
    return seams


def _fixture(perturb: bool) -> tuple[Path, Path]:
    d = Path(tempfile.mkdtemp(prefix="i2-enum-"))
    (d / "tests").mkdir(parents=True)
    (d / "tests/closures.json").write_text('{"closures":{}}\n', encoding="utf-8")
    (d / "dev/audit/config").mkdir(parents=True)
    (d / "dev/audit/rounds/round10/D15/s1").mkdir(parents=True)
    (d / "dev/audit/rounds/round10/D15/s1/intake.py").write_text("# intake\n", encoding="utf-8")
    (d / "dev/audit/config/bundles.json").write_text(
        json.dumps({"bundles": [{"evidence": "dev/audit/rounds/round10/D15/s1/intake.py"}]}),
        encoding="utf-8",
    )
    script = HERE.parent / "prepare_baseline.sh"
    if perturb:
        # Simulate the pre-fix strip dropping bundles.json evidence.
        stub = d / "prepare_baseline_stub.sh"
        stub.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
        stub.chmod(0o755)
        script = stub
    return d, script


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(HERE))
        import ratchet
        return ratchet.main(["--controls", "I2"])
    if "--broken" in argv:  # a tool the scan cannot parse: it must exit non-zero, naming the file
        root, script = _fixture(False)
        (root / "tools").mkdir()
        (root / "tools/broken.py").write_text("def (:\n", encoding="utf-8")
        scan(root, script, check_plant=False)
        return 0
    if "--null" in argv or "--perturb" in argv:
        root, script = _fixture("--perturb" in argv)
        seams = scan(root, script, check_plant=False)
    else:
        root = Path(argv[argv.index("--tree") + 1] if "--tree" in argv else ".").resolve()
        seams = scan(root, root / "tools/audit/prepare_baseline.sh", check_plant=True)
    for s in seams:
        print(f"SEAM {s}")
    print(f"RESULT seams={len(seams)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
