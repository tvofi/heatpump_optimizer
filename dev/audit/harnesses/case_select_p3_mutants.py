"""R11-CI-CASE-SELECT-P3 part A's mutation proof, reproducible (design 708c6fc7 section 7).

Each mutant replaces one fix line in place, runs the check that pins it, and
restores the file: `tests/case_select.py --self-test`, or for the INERT row
the one `tests/entities.py` span that holds it, run alone through
`case_select.py run --plan`. It prints each mutant's exit status and the
names of the checks that went red. ``M0`` is the null mutant (a comment edit)
and must fail nothing; every other mutant must fail at least one check.

    python3 dev/audit/harnesses/case_select_p3_mutants.py [--only M3]

Run from the repository root on a clean checkout; each file is restored even
when a run raises. Part B's rows (land-onto-main, the moved-blob drop,
`automerge-check`) are not here: part B is not built.
"""
from __future__ import annotations

import os
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mutant_guard  # noqa: E402 -- restores on a kill and refuses a leftover mutant

CS = "tests/case_select.py"
DC = "tests/derive_closures.sh"
CL = "tests/closure.py"
SPAN = "The per-span table is INERT (R11-CI-CASE-SELECT-P3)"

# name: (file, old text, new text, runner)
MUTANTS = {
    "M0-null (comment edit)": (
        CS, "    One recording of one text, stamped `at` HEAD: never a union with the old\n",
        "    One recording of one text, stamped `at` HEAD (null mutant): never a union with the old\n", "self"),
    "M1-derive-single-unions (line 200's --union back)": (
        DC, '    $PYTHON tests/case_select.py record "$SINGLE"\n',
        '    $PYTHON tests/case_select.py record "$SINGLE" --union\n', "self"),
    "M2-record-unions (the old entry's unmoved spans kept)": (
        CS, "    entries[rel] = build_entry(rel, spans, header_hash, rec.units, needs)\n",
        "    entries[rel] = build_entry(rel, spans, header_hash, rec.units, needs)\n"
        "    for k, v in entries[rel]['spans'].items():\n"
        "        o = _entries(current).get(rel, {}).get('spans', {}).get(k)\n"
        "        if o and o['hash'] == v['hash']:\n"
        "            v['files'] = sorted(set(v['files']) | set(o['files']))\n", "self"),
    "M3-record-writes-on-nonzero-exit": (
        CS, "    if rc != 0:\n        print(f\"case_select: {rel} exited",
        "    if False:\n        print(f\"case_select: {rel} exited", "self"),
    "M4-off-linux-allows-single": (
        DC, 'if [ "$CASES" -eq 1 ] && [ "$(uname -s)" != Linux ]; then\n',
        'if [ "$CASES" -eq 1 ] && [ -z "$SINGLE" ] && [ "$(uname -s)" != Linux ]; then\n', "self"),
    "M5-plan-skips-at-check": (
        CS, "    why = ancestry_problem(e, script)\n    if why:\n",
        "    why = ancestry_problem(e, script)\n    if False:\n", "self"),
    "M6-at-ancestry-arm-dropped": (
        CS, '    if _git(cwd, "merge-base", "--is-ancestor", at, head).returncode != 0:\n',
        '    if False:\n', "self"),
    "M7-at-blob-arm-dropped": (
        CS, '    if blob != e["blob"]:\n        return f"the script\'s blob',
        '    if False:\n        return f"the script\'s blob', "self"),
    "M8-at-missing-arm-dropped": (
        CS, '    if not re.fullmatch(r"[0-9a-f]{40}", at):\n',
        '    if not at:\n', "self"),
    "M9-stale-no-entry-arm-dropped": (
        CS, '        if e is None:\n            why = "no entry"\n',
        '        if False:\n            why = "no entry"\n', "self"),
    "M10-stale-blob-arm-dropped": (
        CS, '        elif e["blob"] != blob:\n', '        elif False:\n', "self"),
    "M11-stale-at-arm-dropped": (
        CS, '            if p:\n                why = f"entry describes no ancestor text ({p})"\n',
        '            if False:\n                why = f"entry describes no ancestor text ({p})"\n', "self"),
    "M12-underscoped-inverted": (
        CS, '            for item in sorted(set(sb["files"]) - set(sa["files"])):\n',
        '            for item in sorted(set(sa["files"]) - set(sb["files"])):\n', "self"),
    "M13-merge-keeps-at-of-mixed-entry": (
        CS, '        e["at"] = ts["at"] if os_ == bs else os_["at"] if ts == bs else ""\n',
        '        e["at"] = ts["at"] if os_ == bs else os_["at"]\n', "self"),
    "M14-plan-ignores-a-moved-table": (
        CS, "                  or f == TABLE_REL or any(", "                  or any(", "self"),
    "M15-table-back-in-GATE_FILES": (
        CL, '    "tests/case_select.py",\n)\n',
        '    "tests/case_select.py",\n    "tests/case_closures.json",\n)\n', "span"),
}


def run(runner: str) -> tuple[int, list[str]]:
    env = dict(os.environ, PYTHONPATH="tests/hastub")
    if runner == "self":
        cmd = [sys.executable, CS, "--self-test"]
    else:
        plan = tempfile.NamedTemporaryFile("w", suffix=".plan", delete=False)
        plan.write(SPAN + "\n")
        plan.close()
        cmd = [sys.executable, CS, "run", "tests/entities.py", "--plan", plan.name]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=1800)
    red = [ln.strip() for ln in r.stdout.splitlines() if ln.startswith("  FAIL ")]
    if r.returncode and not red:
        red = [(r.stderr.strip().splitlines() or ["(no output)"])[-1]]
    return r.returncode, red


def main(argv: list[str]) -> int:
    only = argv[argv.index("--only") + 1] if "--only" in argv else None
    wanted = [only] if only else argv  # an argument that is no --only names nothing, and is refused
    chosen = mutant_guard.select(MUTANTS, wanted, match=lambda name, want: name.startswith(want + "-"))
    mutant_guard.arm([CS, DC, CL], root=pathlib.Path.cwd())
    bad = 0
    for name in chosen:
        path, old, new, runner = MUTANTS[name]
        p = pathlib.Path(path)
        text = p.read_text()
        if text.count(old) != 1:
            print(f"{name}: SITE NOT FOUND ({text.count(old)} matches) in {path}")
            bad += 1
            continue
        try:
            p.write_text(text.replace(old, new))
            rc, red = run(runner)
        finally:
            p.write_text(text)
        killed = rc != 0
        want = name.startswith("M0-")
        ok = (not killed) if want else killed
        bad += not ok
        print(f"{name}: exit {rc} -> {'KILLED' if killed else 'SURVIVED'}{'' if ok else '  <-- WRONG'}")
        for ln in red[:6]:
            print(f"    {ln[:200]}")
    print(f"CASE-SELECT-P3 MUTANTS: {'ALL AS EXPECTED' if not bad else f'{bad} NOT AS EXPECTED'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
