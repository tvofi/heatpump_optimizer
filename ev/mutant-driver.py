import subprocess, sys, pathlib
root = pathlib.Path(sys.argv[1])
M = [
 ("guard_login_only", "tools/audit/seat/selftest_absorb.py", '    if (user.get("login"), user.get("type"), user.get("id")) != (AUTHOR, "Bot", AUTHOR_ID):', '    if user.get("login") != AUTHOR:'),
 ("guard_no_head_repo", "tools/audit/seat/selftest_absorb.py", '(head.get("repo") or {}).get("full_name"),\n', 'repo,\n'),
 ("guard_base_any", "tools/audit/seat/selftest_absorb.py", '!= (STANDING, "main", repo, repo):', '!= (STANDING, base.get("ref"), repo, repo):'),
 ("review_no_commit_pin", "tools/audit/seat/selftest_absorb.py", '            "commit_id": head, "event": "APPROVE",', '            "event": "APPROVE",'),
 ("verify_grows_rc_ignored", "tools/audit/seat/selftest_absorb.py", '    if rc != 0:\n        return 1, [f"SELFTEST-ABSORB VERIFY-REFUSED the head\'s table drops', '    if False:\n        return 1, [f"SELFTEST-ABSORB VERIFY-REFUSED the head\'s table drops'),
 ("verify_regen_rc_any", "tools/audit/seat/selftest_absorb.py", '    if rc != 1:\n        return 1, [f"SELFTEST-ABSORB VERIFY-REFUSED regeneration', '    if rc not in (0, 1, 2, 4):\n        return 1, [f"SELFTEST-ABSORB VERIFY-REFUSED regeneration'),
 ("land_open_refusal_ok", "tools/audit/seat/selftest_absorb.py", '    if not 200 <= code < 300:\n        return 1, lines + [f"SELFTEST-ABSORB LAND open-refused', '    if False:\n        return 1, lines + [f"SELFTEST-ABSORB LAND open-refused'),
 ("land_reopens_on_update", "tools/audit/seat/selftest_absorb.py", '    if num:\n        code, _ = write(p, author, "PATCH"', '    if False:\n        code, _ = write(p, author, "PATCH"'),
 ("dismiss_as_approver", "tools/audit/seat/selftest_absorb.py", '                write(p, author, "PUT", f"pulls/{num}/reviews/{r[\'id\']}/dismissals"', '                write(p, approver, "PUT", f"pulls/{num}/reviews/{r[\'id\']}/dismissals"'),
 ("codeowners_line_removed", ".github/CODEOWNERS", "\n/tools/ci/selftest_closures.json\n", "\n"),
 ("wf_secret_extra", ".github/workflows/selftest-absorb.yml", "          GH_TOKEN: ${{ github.token }}\n", "          GH_TOKEN: ${{ github.token }}\n          X: ${{ secrets.OTHER }}\n"),
 ("wf_cancel_in_progress", ".github/workflows/selftest-absorb.yml", "cancel-in-progress: false", "cancel-in-progress: true"),
 ("wf_branch_any", ".github/workflows/selftest-absorb.yml", "    branches: [main, handoff/selftest-absorb]\n", ""),
 ("mint_id_ignored", "tools/pr/app_mint.sh", 'id="${MINT_ID:-hpo-author}"', 'id="hpo-author"'),
 ("beat_row_pushes", "tools/audit/seat/beat_jobs.py", '"--work", str(ctx.digest / "state" / "selftest-absorb"))', '"--work", str(ctx.digest / "state" / "selftest-absorb"), "--push")'),
]
for name, path, a, b in M:
    f = root / path; src = f.read_text()
    if src.count(a) != 1:
        print(f"MUTANT {name}: ANCHOR count={src.count(a)}"); continue
    f.write_text(src.replace(a, b))
    try:
        tests = ["tools/audit/seat/selftest_absorb.py"] + (["tools/audit/seat/beat_jobs.py"] if "beat" in path else [])
        out = []
        for t in tests:
            r = subprocess.run([sys.executable, t, "--self-test"], cwd=root, capture_output=True, text=True, timeout=600)
            out.append((r.returncode, (r.stdout+r.stderr).strip().splitlines()[-1:]))
        killed = any(rc != 0 for rc, _ in out)
        fails = []
        for t in tests:
            pass
        print(f"MUTANT {name}: {'KILLED' if killed else 'SURVIVED'} {out}")
    finally:
        f.write_text(src)
subprocess.run(["git", "status", "--short"], cwd=root)
