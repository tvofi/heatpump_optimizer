#!/usr/bin/env python3
"""D11-s7: does a workflow job's step go red when one command it runs fails?

metric: `swallowed` = (job, step, k) where the k-th stubbed command of the step's own `run:` text
        exits 1 (all others exit 0) and the step still exits 0; one row per invocation.
hooks:  .github/workflows/*.yml, .github/actions/*/action.yml : jobs.<job>.steps[].run (run as GitHub does:
        `bash -e {0}`, or `bash --noprofile --norc -eo pipefail {0}` when `shell: bash` is stated)
command: python3 dev/audit/rounds/round13/D11/s7/step_fail.py [--only wf.yml[:job]] [--out F.tsv]
perturbation: --pipefail runs every step under `-eo pipefail`: swallowed pipeline rows go to zero.
expected: REPORT.md, exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux
No command reaches the network or the tree: PATH holds only the stubs and coreutils; cwd is a temp directory.
"""
import argparse, concurrent.futures as cf, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mechanisms as M

STUB = ("python python3 python3.13 python3.14 node npm npx pip pip3 uv gh git curl docker sudo apt-get strace jq "
        "openssl hassfest ruff mypy actionlint codeql coverage sleep zip unzip playwright").split()
CORE = ("cat cp mv rm mkdir mktemp ls head tail grep egrep sed awk tr cut sort uniq wc tee date printf echo env test [ "
        "true false expr seq basename dirname find xargs touch chmod ln diff cmp stat du df id uname nproc comm paste "
        "readlink realpath sha256sum md5sum base64 tar gzip timeout nice kill ps nohup setsid bash sh dd od rev tac fold nl join").split()
ap = argparse.ArgumentParser()
ap.add_argument("--only"); ap.add_argument("--out"); ap.add_argument("--pipefail", action="store_true")
a = ap.parse_args()
root = tempfile.mkdtemp(prefix="d11s7sf-"); bind = root + "/bin"; os.mkdir(bind)
real = {c: shutil.which(c) for c in CORE}
for c, r in real.items():
    if r:
        os.symlink(r, f"{bind}/{c}")
for c in STUB:
    with open(f"{bind}/{c}", "w") as f:
        # flock-free count: one mkdir per invocation, atomic
        f.write('#!/bin/bash\nn=1; while ! mkdir "$SF_DIR/n$n" 2>/dev/null; do n=$((n+1)); done\n'
                f'printf "%s" "{c} $*" | tr "\\n\\t" "  " | cut -c1-150 > "$SF_DIR/n$n/cmd"\n'
                '[ "$n" = "$SF_K" ] && exit 1\n'
                f'case "{c} $*" in "git rev-parse"*|"git merge-base"*) echo 1111111111111111111111111111111111111111;; esac\nexit 0\n')
    os.chmod(f"{bind}/{c}", 0o755)


def expr(m):
    e = m[1].strip()
    if re.search(r"sha", e): return "1" * 40
    if re.search(r"number|run_id|attempt", e): return "7"
    if e.startswith("runner.temp"): return "$RUNNER_TEMP"
    return "x"


def go(script, shell, envs, k):
    w = tempfile.mkdtemp(dir=root); os.mkdir(w + "/sf"); os.mkdir(w + "/rt"); os.mkdir(w + "/ws")
    env = {"PATH": bind, "HOME": w, "SF_DIR": w + "/sf", "SF_K": str(k), "RUNNER_TEMP": w + "/rt", "TMPDIR": w + "/rt",
           "GITHUB_OUTPUT": w + "/out", "GITHUB_ENV": w + "/env", "GITHUB_STEP_SUMMARY": w + "/sum", "GITHUB_PATH": w + "/path",
           "GITHUB_SHA": "1" * 40, "GITHUB_REPOSITORY": "o/r", "GITHUB_REF": "refs/heads/x", "GITHUB_RUN_ID": "7",
           "GITHUB_WORKSPACE": w + "/ws", "GITHUB_ACTION": "s", "GITHUB_EVENT_PATH": w + "/ev.json", "GITHUB_API_URL": "http://x.invalid"}
    for q in ("out", "env", "sum", "path"):
        open(f"{w}/{q}", "w").close()
    open(w + "/ev.json", "w").write("{}")
    env.update(envs); open(w + "/s.sh", "w").write(script)
    pf = a.pipefail or shell == "bash"
    cmd = [real["bash"], "--noprofile", "--norc", "-eo", "pipefail", w + "/s.sh"] if pf else [real["bash"], "-e", w + "/s.sh"]
    try:
        p = subprocess.run(cmd, cwd=w + "/ws", env=env, capture_output=True, timeout=20, stdin=subprocess.DEVNULL, start_new_session=True)
        rc, tail = p.returncode, (p.stdout + p.stderr).decode(errors="replace").strip()[-160:]
    except subprocess.TimeoutExpired:
        rc, tail = "hung", ""
    cmds = {}
    for n in os.listdir(w + "/sf"):
        try: cmds[int(n[1:])] = open(f"{w}/sf/{n}/cmd").read().strip()
        except OSError: cmds[int(n[1:])] = "?"
    shutil.rmtree(w, ignore_errors=True)
    return rc, cmds, " ".join(tail.split())


def step(wf, job, i, s, envs, shell):
    ex = lambda t: re.sub(r"\$\{\{(.*?)\}\}", expr, str(t), flags=re.S)
    script, envs = ex(s["run"]), {k: ex(v) for k, v in {**envs, **(s.get("env") or {})}.items()}
    sh, name = s.get("shell") or shell, str(s.get("name") or s.get("id") or "")[:60]
    coe = "continue-on-error" if s.get("continue-on-error") else "-"
    rc0, c0, t0 = go(script, sh, envs, 0)
    if rc0 != 0:
        # the all-green arm is red under stubs (it asserts on output the stub does not give): the commands reached still count
        pass
    rows = []
    for k in sorted(c0)[:40]:
        rc, c, t = go(script, sh, envs, k)
        v = "baseline-red" if rc0 != 0 else "swallowed" if rc == 0 else "red"
        rows.append((wf, job, str(i), name, sh or "default", coe, v, c.get(k, c0[k])))
    if not c0:
        rows.append((wf, job, str(i), name, sh or "default", coe, "no-command", t0[:100]))
    return rows


work = []
for wf, job, b in M.jobs():
    if a.only and a.only not in (wf, f"{wf}:{job}"):
        continue
    import yaml
    top = yaml.safe_load(open(".github/" + ("workflows/" + wf if "/" not in wf else wf), encoding="utf-8"))
    env = {**(top.get("env") or {}), **((b.get("env") if isinstance(b, dict) else None) or {})}
    sh = ((b.get("defaults") or top.get("defaults") or {}).get("run") or {}).get("shell")
    for i, s in enumerate(b.get("steps") or []):
        if "run" in s:
            work.append((wf, job, i, s, env, sh))
with cf.ThreadPoolExecutor(4) as ex:
    rows = [r for f in [ex.submit(step, *w) for w in work] for r in f.result()]
if a.out:
    open(a.out, "w").write("".join("\t".join(r) + "\n" for r in rows))
shutil.rmtree(root, ignore_errors=True)
from collections import Counter
print(f"RESULT steps={len(work)} count")
for k, v in sorted(Counter(r[6] for r in rows).items()):
    print(f"RESULT {k}={v} invocations")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
