#!/usr/bin/env python3
"""web-fix-wave.js's STAGE_ALIASES comment, executed: which check refuses a registered stage word gone missing.

Metric: registered words (roster_lib.STAGE_KIND) whose removal from KNOWN_STAGES tools/policy/check-wave-script.mjs passes.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/stages.py [--perturb]
Expected at baseline 3b7bae2f984d, exact: see stages.out. Machine: 4-core Linux x86_64, node 22.
Key: each program's exit status on a temp copy with one word dropped; the null is the unedited copy (both pass).
Hooks .claude/workflows/web-fix-wave.js:KNOWN_STAGES. Perturbation (--perturb, temp copy): check-wave-script.mjs gains
the registry comparison the comment describes; wave_passes goes to 0.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
t0, h0 = time.process_time(), time.thread_time()
tmp = Path(tempfile.mkdtemp()); os.environ["HPO_PLANDATA"] = str(tmp / "pd")
W, C = ".claude/workflows/web-fix-wave.js", "tools/policy/check-wave-script.mjs"
sys.path.insert(0, "tools/audit/seat")
import roster_lib
words = sorted(roster_lib.STAGES)


def git_init(d):
    g = ["git", "-c", "user.name=x", "-c", "user.email=x@x", "-C", str(d)]
    subprocess.run(["git", "init", "-q", "-b", "main", str(d)], check=True)
    subprocess.run([*g, "add", "-A", "-f"], check=True); subprocess.run([*g, "commit", "-qm", "x"], check=True)


def put(p, text):
    p.unlink(); p.write_text(text)


def one(word):
    d = tmp / f"w-{word}"
    subprocess.run(["cp", "-al", str(tmp / "base"), str(d)], check=True)  # hard links: a file is unlinked before it is written
    s = (d / W).read_text(); m = re.search(r"const KNOWN_STAGES = \[([^\]]*)\]", s); n = None
    if word:
        body, n = re.subn(rf"'{re.escape(word)}',?\s*", "", m[1]); put(d / W, s[:m.start(1)] + body + s[m.end(1):])
    if "--perturb" in sys.argv:
        lst = "[" + ",".join(f"'{w}'" for w in words) + "]"
        put(d / C, (d / C).read_text().replace("\nconst here = ", f"\nif ({lst}.some((w) => !fs.readFileSync('{W}', 'utf8').match(/const KNOWN_STAGES = \\[([^\\]]*)\\]/)[1].includes(`'${{w}}'`))) process.exit(1)\nconst here = ", 1))
    a = subprocess.run(["node", C], cwd=d, capture_output=True, text=True, timeout=100)
    b = subprocess.run([sys.executable, "-I", "tools/audit/seat/roster_lib.py", "--self-test"], cwd=d, capture_output=True, text=True, timeout=100)
    shutil.rmtree(d); return word, n, a.returncode, b.returncode


try:
    shutil.copytree(".", tmp / "base", symlinks=True, ignore=shutil.ignore_patterns("rounds", "__pycache__", "node_modules", ".git"))
    git_init(tmp / "base")
    with ThreadPoolExecutor(3) as ex: got = list(ex.map(one, ["", *words]))
finally:
    shutil.rmtree(tmp)
null, rows = got[0], [r for r in got[1:] if r[1]]
for r in got: print("  row", *r)
print(f"RESULT registered={len(words)} words\nRESULT dropped={len(rows)} words")
print(f"RESULT null_wave_rc={null[2]} rc\nRESULT null_roster_rc={null[3]} rc")
print(f"RESULT wave_passes={sum(r[2] == 0 for r in rows)} words\nRESULT roster_refuses={sum(r[3] != 0 for r in rows)} words")
p, h = time.process_time() - t0, time.thread_time() - h0
print(f"RESULT pool_cpu={p - h:.2f} s\nRESULT thread_factor=1.000\nRESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((x.split()[1] for x in open("/proc/vmstat") if x.startswith("pswpin ")), "0"))
