"""V2 (own), D11-s7-03, attribution. Run from $HOME/audit-r13-D11-s7:  python3 v2_jobs_each.py
Metric: required jobs whose CHECK step alone is removed (its `run` becomes `true`; an action step becomes `run: true`; checkout, setup and the
light-decision steps and the step's own `if:` stay) with every detector of the list at the null tree's exit status. One clone per (job, detector); JOBS at a time.
"""
import os, pathlib, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
SRC = pathlib.Path.cwd(); B = pathlib.Path(tempfile.mkdtemp(prefix="v2je-")); W = ".github/workflows/"
ENV = dict(os.environ, PYTHONPATH="tests/hastub", GITHUB_TOKEN="", GH_TOKEN="", OMP_NUM_THREADS="1")
CHK = {"arch-score": ("arch-score.yml", ["Score the change, and refuse an unexplained rise"]), "hassfest": ("hassfest.yml", ["Run Hassfest"]), "browser": ("tests.yml", ["Run the layout lane"]),
 "briefs": ("tests.yml", ["Lint every wave roster's citations"]), "typing": ("tests.yml", ["Run the ruler and ratchet its three numbers"]), "validate-hacs": ("validate.yml", ["HACS validation"]), "null": (None, [])}
DET = [["python3", "-I", "tools/ci/prelude.py", "--self-test"], ["python3", "-I", "tools/ci/sweep.py", "--self-test"]]
DET += [d.split() for d in sys.argv[1:]]
def cut(t, job):
    wf, names = CHK[job]
    for n in names:
        f = t/W/wf; ls = f.read_text().split("\n"); a = next(i for i, l in enumerate(ls) if l.strip() == f"- name: {n}")
        b = next((i for i in range(a+1, len(ls)) if re.match(r"      - |  [\w-]+:|      #", ls[i])), len(ls)); f.write_text("\n".join(ls[:a+1] + [l for l in ls[a+1:b] if l.startswith("        if: ")] + ["        run: 'true'", ""] + ls[b:]))
def one(x):
    job, i = x; t = B/f"{job}{i}"; subprocess.run(["git", "clone", "-q", "--shared", str(SRC), str(t)], check=True, stderr=subprocess.DEVNULL); cut(t, job)
    p = subprocess.run(DET[i], cwd=t, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True); shutil.rmtree(t)
    return p.returncode, [l.strip()[:200] for l in (p.stdout + p.stderr).splitlines() if re.match(r"\s*(FAIL|not ok|ERROR|AssertionError)", l)][:3]
K = [(j, i) for j in CHK for i in range(len(DET))]
with ThreadPoolExecutor(int(os.environ.get("JOBS", 2))) as ex: R = dict(zip(K, ex.map(one, K)))
free = 0
for j in CHK:
    d = [(" ".join(DET[i])[-34:], R[j, i]) for i in range(len(DET)) if R[j, i][0] != R["null", i][0]]; free += j != "null" and not d; print(j, [R[j, i][0] for i in range(len(DET))], "noticed by", d or "none")
shutil.rmtree(B); print(f"RESULT required_jobs_unnoticed={free} of 6 count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}")
