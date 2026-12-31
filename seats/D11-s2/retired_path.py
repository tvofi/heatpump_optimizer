#!/usr/bin/env python3
"""The ruleset-toggle merge tool after the cutover that retires it, and dead paths in decisions still in force.

Metrics: toggle_live = 1 when tools/audit/seat/agy_cloud_admin_merge.py is in the tree, VERSION >= 12.0.0 (the cutover
         dev/governance/roles/standing-merge.md names) and the tool holds no read of VERSION or of a cutover; else 0.
         dead_paths = distinct (decision, path) pairs: a backticked repository path with a directory and an extension, in a
         decision whose status is not superseded or revoked, that no tracked file matches; resolvable_by_name = those whose
         file name is tracked elsewhere (a move the citation did not follow).
Hooks:   agy_cloud_admin_merge.py (its own --self-test is run: the merge path must still answer), dev/governance/decisions/.
Run:     python3 dev/audit/rounds/round13/D11/s2/retired_path.py [--perturb]
--perturb: in memory, VERSION reads 11.3.5 -> toggle_live 0, and one planted dead path -> dead_paths + 1.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact.
"""
import glob, os, re, subprocess, sys

T = "tools/audit/seat/agy_cloud_admin_merge.py"


def main():
    pert = "--perturb" in sys.argv
    v = "11.3.5" if pert else open("VERSION").read().strip()
    src = open(T).read() if os.path.exists(T) else ""
    guard = re.findall(r"cutover|[\"']VERSION[\"']|v?12\.0\.0", src)
    st = subprocess.run([sys.executable, T, "--self-test"], capture_output=True, text=True) if src else None
    print("self-test rc", st and st.returncode, (st.stdout.strip().splitlines() or [""])[-1][:200] if st else "")
    print("guard tokens in the tool:", guard)
    print("callers:", subprocess.run(["git", "grep", "-l", "agy_cloud_admin_merge", "--", "tools", "dev/governance", ".github",
                                      "dev/programme/HANDOVER.md"], capture_output=True, text=True).stdout.split())
    live = bool(src) and tuple(map(int, v.split("."))) >= (12, 0, 0) and not guard
    tracked = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split("\n")
    names = {os.path.basename(f) for f in tracked}
    tset = set(tracked)
    dead, byname = [], 0
    for f in sorted(glob.glob("dev/governance/decisions/*.md")):
        t = open(f).read()
        if re.search(r"^status:\s*(superseded|revoked)", t[:900], re.I | re.M):
            continue
        if pert and "0013" in f:
            t += "\n`tools/planted/nowhere.py`\n"
        for p in sorted(set(re.findall(r"`((?:tools|tests|docs|dev|\.github|\.claude|custom_components)/[\w./-]+\.\w+)`", t))):
            if p not in tset:
                dead.append((os.path.basename(f)[:4], p))
                byname += os.path.basename(p) in names
    for d in dead:
        print("dead", *d)
    print(f"RESULT toggle_live={int(live)} count")
    print(f"RESULT dead_paths={len(dead)} count")
    print(f"RESULT resolvable_by_name={byname} count")


if __name__ == "__main__":
    main()
