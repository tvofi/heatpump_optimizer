#!/usr/bin/env python3
"""Verifier D11-late, s3-02 consequence. In a throwaway tree make remerge_main.sh exit 0 on a refused push (line `mut:remergepush`), then run
every tools/ file that names remerge_main.sh and has a --self-test, plus remerge_main_selftest.py. No network. Null: a trailing comment.
Run the two arms at once, one tree each: python3 remerge_push_blind.py <tree A> null; python3 remerge_push_blind.py <tree B> edit"""
import concurrent.futures as cf, os, pathlib, re, subprocess, sys
R = pathlib.Path(sys.argv[1]).resolve(); F = R / "tools/audit/seat/remerge_main.sh"; src = F.read_text()
T = [f for f in subprocess.run(["git", "grep", "-lE", "remerge_main", "--", "tools"], cwd=R, capture_output=True, text=True).stdout.split() if f.endswith((".py", ".sh", ".mjs")) and "--self-test" in (R / f).read_text() and f != "tools/audit/seat/remerge_main.sh"]
C = [["python3", "-I", "tools/audit/seat/remerge_main_selftest.py"]] + [[{"py": "python3", "sh": "bash", "mjs": "node"}[f.rsplit(".", 1)[1]], f, "--self-test"] for f in T]
env = {k: v for k, v in os.environ.items() if "TOKEN" not in k}
def go(c):
    return c[-2 if c[-1] == "--self-test" else -1].split("/")[-1], subprocess.run(["unshare", "-n", "timeout", "100", *c], cwd=R, env=env, stdin=subprocess.DEVNULL, capture_output=True).returncode
new = re.sub(r'(at push"; exit )1(; fi\s+# mut:remergepush)', r"\g<1>0\2", src); assert new != src
F.write_text(new if sys.argv[2] == "edit" else src + "\n# null\n")
try:
    with cf.ThreadPoolExecutor(2) as ex:
        for k, rc in ex.map(go, C): print("ROW", sys.argv[2], k, rc, flush=True)
finally: F.write_text(src)
