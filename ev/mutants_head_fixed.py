"""R11-SEAM-docs mutation proof: each mutant replaces one line of tests/doc_claims.py's new arms in place, runs
those arms (check_mechanism_defaults, check_one_home, check_product_page) and restores the file. M0 is the null
mutant (a comment edit) and must exit 0; every other must exit non-zero, printing the checks that went red.

    python3 dev/audit/harnesses/r11_seam_docs/mutants.py     (from the repository root, on a clean checkout)
"""
import os
import pathlib
import subprocess
import sys

ARMS = ("import sys; sys.argv = ['doc_claims.py']; import doc_claims as d; "
        "[getattr(d, n)() for n in ('check_mechanism_defaults', 'check_one_home', 'check_product_page')]; "
        "raise SystemExit(d.R.close('checks'))")
F = pathlib.Path("tests/doc_claims.py"); orig = F.read_text()
M = {
 "M0 null (comment edit)": ("# fenced block of five lines or more shares 60 %", "# fenced block of five lines or more (null) shares 60 %"),
 "M1 dup_paragraph count": ("for locs in seen.values() if len(locs) > 1]", "for locs in seen.values() if len(locs) > 2]"),
 "M2 dup_fence share": ("if d1 != d2 and len(a & b) / min(len(a), len(b)) >= 0.6]", "if d1 != d2 and len(a & b) / min(len(a), len(b)) >= 1.1]"),
 "M3 orphan predicate": ("if doc != \"README.md\" and doc not in MOVED_PAGES and not links]", "if doc != \"README.md\" and doc not in MOVED_PAGES and links]"),
 "M4 MOVED_PAGES exemption dropped": ("if doc != \"README.md\" and doc not in MOVED_PAGES and not links]", "if doc != \"README.md\" and not links]"),
 "M5 paragraph word floor": ("if len(_WORDS.findall(para)) >= 12:", "if len(_WORDS.findall(para)) >= 1200:"),
 "M6 mechanism compare": ("if abs(stated - have) > 1e-9:", "if abs(stated - have) > 1e9:"),
 "M7 unmatched skipped": ("            bad.append(f\"{doc} {what}: unmatched\")\n", "            pass\n"),
 "M8 setup-flow predicate": ('    return setup_flow_homes(corpus) == ["README.md"]', '    return "README.md" in setup_flow_homes(corpus)'),
 "R1 fence length floor": ("if fence and len(fence_lines) >= 5:", "if fence and len(fence_lines) >= 500:"),
 "R2 self-link counted": ("if path in inbound and path != doc:", "if path in inbound:"),
 "R3 null-control planted count": ("sum(\"max age\" in b and mark in b for b in lost) == 4", "sum(\"max age\" in b and mark in b for b in lost) >= 0"),
 "R4 age kind wrong slot": ("return float(const.INPUT_MAX_AGE_MINUTES[rest])", "return float(const.INPUT_MAX_AGE_MINUTES[rest]) * 2"),
 "M9 setup-flow selector": ("for block in re.findall(r\"```mermaid\\n(flowchart TD\\n.*?)```\", text, re.S) if \"Quick setup\" in block)", "for block in re.findall(r\"```mermaid\\n(flowchart TD\\n.*?)```\", text, re.S) if \"Quick setup\" in block[:0])"),
}
env = {**os.environ, "PYTHONPATH": "tests/hastub:tests:custom_components"}
try:
    for name, (a, b) in M.items():
        assert orig.count(a) == 1, (name, a)
        F.write_text(orig.replace(a, b))
        r = subprocess.run([sys.executable, "-c", ARMS], capture_output=True, text=True, env=env)
        fails = [l.strip()[6:90] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
        print(f"{name}: exit {r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {fails[:3]}")
finally:
    F.write_text(orig)
