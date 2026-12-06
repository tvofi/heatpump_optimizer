#!/usr/bin/env python3
r"""V2 (verifier RV-D14) for D14-s2-04 -- independent of the finder's harness.

Metric: over every `X=$(sed -n '/^# --- A\./,/^# --- B\./p' "$PREPR_PATH" ...)` line-range
extraction in tools/pr/prepr.sh's --self-test, the number whose extracted text fails
`bash -n` (count); plus, for blk1a3, the stray /tmp/prepr-recpy.<pid> files created by
eval'ing it under the self-test's own stubs (count).
Command: PYTHONPATH=tests/hastub python3 $HOME/rv-D14/seat/v2_s2_04_blockparse.py [--prepr <path>]
Expected at c6e70c0b: unparsable_blocks=1 (blk1a3), stray_cache_files=1; tolerance exact.
SHA: c6e70c0b9ca71d907797db0bc0810bc0f5a48e22 (main) and 92d38ecb (baseline).
Machine: cloud probe container, linux.
Key: the count keys on bash's own parse verdict of the text the self-test extracts.
Perturbation: --anchor-fix ends blk1a3 at '^# One interpreter' -> unparsable_blocks 0.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, re, subprocess, sys, tempfile, time, threading

t0p, t0t = time.process_time(), time.thread_time()
prepr = "tools/pr/prepr.sh"
if "--prepr" in sys.argv:
    prepr = sys.argv[sys.argv.index("--prepr") + 1]
fix = "--anchor-fix" in sys.argv
src = open(prepr).read().splitlines()
tmp = tempfile.mkdtemp(prefix="rv-d14-s204-")

pat = re.compile(r"""^\s*(\w+)=\$\(sed -n '/\^(.+?)/,/\^(.+?)/p' "\$PREPR_PATH"(.*)\)\s*$""")
bad = 0
n = 0
blk1a3_text = None
for ln in src:
    m = pat.match(ln)
    if not m:
        continue
    name, a, b, tail = m.groups()
    if fix and name == "blk1a3":
        b = r"# One interpreter"
    cmd = f"sed -n '/^{a}/,/^{b}/p' {prepr!r}{tail}"
    text = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True).stdout
    r = subprocess.run(["bash", "-n"], input=text, capture_output=True, text=True)
    n += 1
    ok = r.returncode == 0 and "syntax error" not in r.stderr
    bad += 0 if ok else 1
    print(f"BLOCK {name} lines={len(text.splitlines())} bash_n_rc={r.returncode} {'ok' if ok else 'FAIL: ' + r.stderr.strip()[:120]}")
    if name == "blk1a3":
        blk1a3_text = text

before = set(glob.glob("/tmp/prepr-recpy.*"))
stray = -1
if blk1a3_text is not None:
    body = os.path.join(tmp, "body.md")
    open(body, "w").write("x\n")
    drive = (
        'STUBRC=0; rc=0; BASE=x\n'
        'head_arm() { echo stub; return "$STUBRC"; }\n'
        'step() { :; }; summary_end() { :; }\n'
        f'set -- {body!r}\n'
        'eval "$BLK"; echo "EVAL_RC=$?"\n')
    r = subprocess.run(["bash", "-c", drive], env=dict(os.environ, BLK=blk1a3_text),
                       capture_output=True, text=True)
    print("DRIVE", r.stdout.strip().replace("\n", " | "), "| stderr:", r.stderr.strip()[:120])
    after = set(glob.glob("/tmp/prepr-recpy.*"))
    new = sorted(after - before)
    stray = len(new)
    for f in new:
        os.remove(f)
print(f"RESULT extracted_blocks={n} count")
print(f"RESULT unparsable_blocks={bad} count")
print(f"RESULT stray_cache_files={stray} count")
tf = (time.process_time() - t0p) / max(time.thread_time() - t0t, 1e-9)
print(f"RESULT thread_factor={tf:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
except Exception:
    sw = "na"
print(f"RESULT swapins={sw}")
