#!/usr/bin/env python3
"""D14-s1 detector for N-stamp-claim-conflict (C12, C34, C54).

Metric: count of claim-carrying pre-stamp branches refused by
tests/env_drift.py:merge_claim_file when a release stamp empties claims and
bumps claims-for (using the shipped `# claims-for:` comment format).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_stamp_claim_conflict.py
Expected: refusals=0 on baseline (stamp empties claims); increases to 2 under --perturb (main holds a claim on new stamp).
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import shutil
import subprocess
import tempfile

import tests.env_drift as env_drift  # noqa: E402


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=check,
        capture_output=True,
        text=True,
    )


def _run_case(
    *,
    base_txt: str,
    main_txt: str,
    branch_txt: str,
    driver_cmd: str,
    claim_path: str,
) -> tuple[bool, str]:
    tmp = Path(tempfile.mkdtemp(prefix="d14_stamp_claim_"))
    try:
        _git(tmp, "init", "-b", "main")
        _git(tmp, "config", "user.name", "hpo-fixer")
        _git(tmp, "config", "user.email", "70032254+tvofi@users.noreply.github.com")
        _git(tmp, "config", "merge.claimnotes.name", "claims")
        _git(tmp, "config", "merge.claimnotes.driver", driver_cmd)
        (tmp / ".gitattributes").write_text(f"{claim_path} merge=claimnotes\n", encoding="utf-8")
        cf = tmp / claim_path
        cf.parent.mkdir(parents=True, exist_ok=True)
        cf.write_text(base_txt, encoding="utf-8")
        _git(tmp, "add", ".gitattributes", claim_path)
        _git(tmp, "commit", "-m", "base")
        _git(tmp, "checkout", "-b", "feat")
        cf.write_text(branch_txt, encoding="utf-8")
        _git(tmp, "commit", "-am", "branch adds claim")
        _git(tmp, "checkout", "main")
        cf.write_text(main_txt, encoding="utf-8")
        _git(tmp, "commit", "-am", "main stamp commit")
        _git(tmp, "checkout", "feat")
        res = _git(tmp, "merge", "--no-commit", "--no-ff", "main", check=False)
        out = (res.stdout + "\n" + res.stderr).strip()
        refused = res.returncode != 0 or "MERGE-CLAIM: refused" in out
        return refused, out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clean", action="store_true", help="Same claims-for stamp with disjoint added claims")
    ap.add_argument("--perturb", action="store_true", help="Add a claim on main's new stamp so different-stamps guard fires")
    args = ap.parse_args()

    meter = _common.Meter()
    repo_root = Path.cwd().resolve()
    env_drift_py = repo_root / "tests" / "env_drift.py"
    driver_cmd = f"{sys.executable} {env_drift_py} --merge-claim-file %O %A %B %L %P"

    base_txt = (
        "# claims-for: 10.0.0\n"
        "# base note\n"
        "# may-drift: m1 -- reason\n"
        "coord_minimal # old1\n"
        "coord_dhw # old2\n"
    )
    branch_txt = (
        "# claims-for: 10.0.0\n"
        "# base note\n"
        "# branch note\n"
        "# may-drift: m1 -- reason\n"
        "coord_minimal # old1\n"
        "coord_dhw # old2\n"
        "coord_grid_fee # added\n"
    )
    if args.clean:
        main_txt = (
            "# claims-for: 10.0.0\n"
            "# base note\n"
            "# other note\n"
            "# may-drift: m1 -- reason\n"
            "coord_minimal # old1\n"
            "coord_dhw # old2\n"
            "coord_two_zone # other\n"
        )
    elif args.perturb:
        main_txt = (
            "# claims-for: 10.0.1\n"
            "# stamp plus new claim\n"
            "# may-drift: m1 -- reason\n"
            "coord_two_zone # post-stamp\n"
        )
    else:
        main_txt = (
            "# claims-for: 10.0.1\n"
            "# stamp cleared claims\n"
            "# may-drift: m1 -- reason\n"
        )

    inproc_res = env_drift.merge_claim_file(base_txt, branch_txt, main_txt)
    inproc_refused = 1 if inproc_res is None else 0

    git_refused, git_out = _run_case(
        base_txt=base_txt,
        main_txt=main_txt,
        branch_txt=branch_txt,
        driver_cmd=driver_cmd,
        claim_path="tests/golden/claimed_drift.txt",
    )
    card_base = "# claims-for: 10.0.0\n# card\ncard_a # r1\n"
    card_branch = "# claims-for: 10.0.0\n# card\n# b\ncard_a # r1\ncard_b # r2\n"
    if args.clean:
        card_main = "# claims-for: 10.0.0\n# card\n# m\ncard_a # r1\ncard_c # r3\n"
    elif args.perturb:
        card_main = "# claims-for: 10.0.1\n# stamp\ncard_c # post-stamp\n"
    else:
        card_main = "# claims-for: 10.0.1\n# stamp\n"
    card_refused, card_out = _run_case(
        base_txt=card_base,
        main_txt=card_main,
        branch_txt=card_branch,
        driver_cmd=driver_cmd,
        claim_path="tests/golden/card_claimed_drift.txt",
    )
    print(f"DETAIL golden_driver={'MERGE-CLAIM_refused' if 'MERGE-CLAIM: refused' in git_out else ('refused' if git_refused else 'merged_ok')}")
    print(f"DETAIL card_driver={'MERGE-CLAIM_refused' if 'MERGE-CLAIM: refused' in card_out else ('refused' if card_refused else 'merged_ok')}")

    m = meter.finish()
    _common.emit_results([
        ("inproc_merge_refused", inproc_refused, "count"),
        ("git_driver_refusals", int(git_refused) + int(card_refused), "count"),
        ("claim_files_tested", 2, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
