#!/usr/bin/env python3
"""#4595 companion: hand-mutant driver for codeowners_gap rules G/H and H_RESIDUE.

mutant_run.py draws no LINE_REVERT under dev/, so this script mutates
dev/audit/rounds/round6/D11/fix/codeowners_gap.py and .github/CODEOWNERS in a
detached temporary git worktree (never modifying the working tree) and runs the
killing check K:
  - --self-test exits 0;
  - --check over the head CODEOWNERS exits 0, prints no UNCOVERED, prints RESIDUE
    for exactly {tests/entities.py, tests/features.py}, and tags tests/features.py
    NO-PR-JOB, PINNED, or COVERED;
  - --check over the base CODEOWNERS prints UNCOVERED for exactly
    {dev/governance/roles/COMMON.md, tests/cycle_lane.py, tests/structure.py}.

Metrics:
  RESULT unmutated=<PASS|FAIL>
  RESULT mutants_killed=<k>/<n>

Command:
  python3 -I dev/audit/harnesses/r12_4595_codeowners_mutants.py <base-CODEOWNERS-copy>
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
REL_F = "dev/audit/rounds/round6/D11/fix/codeowners_gap.py"
REL_CO = ".github/CODEOWNERS"


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: r12_4595_codeowners_mutants.py <base-CODEOWNERS-copy>", file=sys.stderr)
        return 2
    base_co = Path(sys.argv[1]).read_text(encoding="utf-8")
    head_src = (ROOT / REL_F).read_text(encoding="utf-8")
    head_co = (ROOT / REL_CO).read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / "tree"
        subprocess.run(["git", "-C", str(ROOT), "worktree", "add", "-q", "--detach", str(work), "HEAD"], check=True)
        try:
            f_path = work / REL_F
            co_path = work / REL_CO
            f_path.write_text(head_src, encoding="utf-8")
            co_path.write_text(head_co, encoding="utf-8")

            def gap(arg: str) -> tuple[int, str]:
                p = subprocess.run([sys.executable, "-I", str(f_path), arg], cwd=str(work), capture_output=True, text=True)
                return p.returncode, p.stdout

            def tags(out: str, tag: str) -> set[str]:
                return {m.group(1) for m in re.finditer(rf"^#   {tag} (\S+)", out, re.M)}

            def kill_check(cur_co: str | None) -> str | None:
                rc, _ = gap("--self-test")
                if rc:
                    return "self-test red"
                co_path.write_text(head_co if cur_co is None else cur_co, encoding="utf-8")
                rc, out = gap("--check")
                if rc or tags(out, "UNCOVERED") or tags(out, "RESIDUE") != {"tests/entities.py", "tests/features.py"}:
                    return f"head: exit {rc} uncovered {sorted(tags(out, 'UNCOVERED'))} residue {sorted(tags(out, 'RESIDUE'))}"
                if not any("tests/features.py" in tags(out, t) for t in ("NO-PR-JOB", "PINNED", "COVERED")):
                    return "head: features.py left its other group"
                co_path.write_text(base_co, encoding="utf-8")
                rc, out = gap("--check")
                want = {"dev/governance/roles/COMMON.md", "tests/cycle_lane.py", "tests/structure.py"}
                if tags(out, "UNCOVERED") != want:
                    return f"base: uncovered {sorted(tags(out, 'UNCOVERED'))}"
                return None

            def src(old: str, new: str, count: int = 1) -> str:
                if old not in head_src:
                    raise AssertionError(f"anchor missing: {old!r}")
                return head_src.replace(old, new, count)

            mutants = [
                ("M1 CODEOWNERS: COMMON.md un-owned again", None, head_co.replace("/dev/governance/dimensions/", "/dev/governance/roles/COMMON.md\n/dev/governance/dimensions/", 1)),
                ("M2 CODEOWNERS: structure.py line dropped", None, head_co.replace("/tests/structure.py                       @tvofi\n", "")),
                ("M3 G and H dropped from the surface", src('+ s["policy"] + demanded))', '))'), None),
                ("M4 G and H pinnable", src('owner_only = set(s["policy"]) | set(demanded)', 'owner_only = set()'), None),
                ("M5 comment lines read as code", src('        if ln.lstrip().startswith(("#", "//", "*")):\n            continue\n', ''), None),
                ("M6 policy corpus not located", src('(p := locate(n)) in have', '(p := n) in have'), None),
                ("M7 commented run.sh lines counted", src('for ln in run_text.splitlines() if not ln.lstrip().startswith("#")', 'for ln in run_text.splitlines()'), None),
                ("M8 residue never stale", src('return applied, [f for f in residue if f not in applied]', 'return applied, []'), None),
                ("M9 residue entry need not be derived by H", src('applied = [f for f in residue if f in graders and not covered([f], rules)]', 'applied = [f for f in residue if not covered([f], rules)]'), None),
                ("M10 residue ignores an owner", src('applied = [f for f in residue if f in graders and not covered([f], rules)]', 'applied = [f for f in residue if f in graders]'), None),
                ("M11 residue drops the file from every group", src('files = sorted(set(s["workflows"] + s["execs"]', 'files = sorted(set(f for f in s["workflows"] + s["execs"]').replace('+ s["policy"] + demanded))', '+ s["policy"] + demanded if f not in residue))', 1), None),
                ("M12 residue emptied", src('H_RESIDUE = ("tests/entities.py", "tests/features.py")', 'H_RESIDUE = ()'), None),
                ("M13 residue widened to every grader", src('applied = [f for f in residue if f in graders and not covered([f], rules)]', 'applied = [f for f in graders if not covered([f], rules)]'), None),
            ]

            res = kill_check(None)
            print(f"RESULT unmutated={'PASS' if res is None else 'FAIL'}")
            if res is not None:
                print(f"unmutated failed: {res}", file=sys.stderr)
                return 1
            killed = 0
            for name, m_src, m_co in mutants:
                f_path.write_text(head_src if m_src is None else m_src, encoding="utf-8")
                r = kill_check(m_co)
                if r is not None:
                    killed += 1
                    print(f"KILLED {name} ({r})")
                else:
                    print(f"SURVIVED {name}")
            print(f"RESULT mutants_killed={killed}/{len(mutants)}")
            return 0 if killed == len(mutants) else 1
        finally:
            subprocess.run(["git", "-C", str(ROOT), "worktree", "remove", "--force", str(work)], check=False)


if __name__ == "__main__":
    sys.exit(main())
