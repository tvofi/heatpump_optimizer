"""Only the slow-device checks of tests/features_plan.py, sliced from the tree at run time.

Run from a tree's root: PYTHONPATH=tests/hastub python3 <path>/slow_checks.py
Runs the file's import header, its `_uf_*` block, shortened_solves and pace_kept.
Exit 0 all passed, 1 some failed, 2 no check ran.
"""
import os
import sys


def main():
    root = os.getcwd()
    tests = os.path.join(root, "tests")
    sys.path.insert(0, tests)
    path = os.path.join(tests, "features_plan.py")
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().split("\n")

    def find(marker, after=0):
        for i in range(after, len(lines)):
            if lines[i].startswith(marker):
                return i
        raise SystemExit(f"marker not found in features_plan.py: {marker!r}")

    header_end = find("R = Results(")
    start = find('R.section("D14-s3-02')
    end = find("_uf_wd.pace_kept(", start)
    ns = {"__name__": "features_plan_slice", "__file__": path}

    def run(first, last):
        # Padded with blank lines so a traceback names the real line numbers.
        chunk = [l for l in lines[first:last + 1] if not l.startswith("_uf_wd.unload_mid_solve(")]
        exec(compile("\n" * first + "\n".join(chunk), path, "exec"), ns)

    run(0, header_end)
    run(start, end)
    results = ns["R"]
    print(f"RESULT checks={results.checks} failed={results.failures}", flush=True)
    if not results.checks:
        return 2
    return 1 if results.failures else 0


if __name__ == "__main__":
    sys.exit(main())
