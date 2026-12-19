#!/usr/bin/env python3
"""G4_3 -- one-at-a-time neutralisation of a shell tool's refusals, read against its own --self-test.
Run from the tree root:
    PYTHONPATH=tests/hastub python3 <path>/G4_3.py <script.sh> [<script.sh> ...]
Per script: every line ABOVE its self-test section (the first `"--self-test"` comparison) whose code calls
`die "` has that call turned into `true "` (the refusal no longer exits); `bash <script> --self-test` is run.
Count key: the self-test's exit status under each single-line mutant. Restored after each mutant.
RESULT <script> die_sites=<n> survivors=<k>
"""
import os, re, subprocess, sys
env = dict(os.environ, PYTHONPATH="tests/hastub")
def selftest(f):
    try:
        return subprocess.run(["bash", f, "--self-test"], capture_output=True, env=env, timeout=600).returncode
    except subprocess.TimeoutExpired:
        return "timeout"
for f in sys.argv[1:]:
    orig = open(f).read(); lines = orig.splitlines(keepends=True)
    stop = next(i for i, l in enumerate(lines) if re.search(r'"\$\{1:-\}" !?= "--self-test"', l))
    sites = [i for i in range(stop) if re.search(r'(^|[|&;{ ])die "', lines[i]) and not lines[i].lstrip().startswith("#")
             and not re.match(r'\s*die\(\)', lines[i])]
    assert selftest(f) == 0, f"{f}: baseline self-test not green"
    surv = []
    try:
        for i in sites:
            new = lines[:]; new[i] = re.sub(r'(^|[|&;{ ])die "', r'\1true "', new[i], count=1)
            open(f, "w").write("".join(new))
            rc = selftest(f)
            if rc == 0:
                surv.append(i + 1); print(f"SURVIVES {f}:{i+1}: {lines[i].strip()[:120]}")
    finally:
        open(f, "w").write(orig)
    print(f"RESULT {f} die_sites={len(sites)} survivors={len(surv)}")
