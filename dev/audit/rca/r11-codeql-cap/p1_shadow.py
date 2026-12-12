#!/usr/bin/env python3
"""P1 shadow: which merged pull requests would have run their python CodeQL
leg on main's path set.

Usage: python3 -I p1_shadow.py BASE HEAD
Walks the first-parent merges of BASE..HEAD in the current repository and,
per merge, the files its second parent brought (git diff M^1...M^2). P1
fires when that set touches .github/workflows/codeql.yml, the file that
holds the python leg's cap and paths-ignore lists. Prints one line per
merge it fires on, then the count over all merges in the range, so the
quiet side (the null control) is the difference.
"""
import subprocess
import sys

TRIGGER = ".github/workflows/codeql.yml"


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True,
                          text=True).stdout


def main(base, head):
    merges = git("rev-list", "--first-parent", "--merges",
                 f"{base}..{head}").split()
    fired = 0
    for m in merges:
        files = git("diff", "--name-only", f"{m}^1...{m}^2").split()
        if TRIGGER in files:
            fired += 1
            print("FIRE", git("log", "-1", "--format=%h %cI %s", m).strip())
    print(f"P1 fires on {fired} of {len(merges)} merges in {base}..{head}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
