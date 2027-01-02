#!/usr/bin/env python3
"""Prepare and verify a `fires-pending/*.json` seat payload for Antigravity or Claude trigger dispatch.

Enforces the owner's 2026-12-13 "never guess, always verify" ruling: before firing any payload,
it extracts the cited `PROMPT.md` commit SHA, fetches/reads `PROMPT.md` from git (never guessing),
and prints a verified report plus either:
  --mode inspect   (default) summary + verified PROMPT.md preview (read-only)
  --mode subagent  self-contained brief ready to pass to Antigravity `invoke_subagent`
  --mode trigger   reordered Claude RemoteTrigger JSON (runs `$HPO_STATE_DIR/r11/proto/prompt-cache-order/reorder.py`)
  --self-test      offline hermetic self-test
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROMPT_SHA_RE = re.compile(r"PROMPT\.md\s+at\s+commit\s+([0-9a-f]{7,40})", re.IGNORECASE)


def resolve_repo(explicit: str | None = None) -> Path:
    raw = (explicit or os.environ.get("HPO_REPO_DIR") or os.environ.get("HPO_REPO") or "").strip()
    if raw:
        return Path(raw).resolve()
    raise SystemExit("agy_dispatch_brief: REFUSE --repo, HPO_REPO_DIR, or HPO_REPO must be set")


def resolve_state(explicit: str | None = None) -> Path:
    raw = (explicit or os.environ.get("HPO_STATE_DIR") or "").strip()
    if raw:
        return Path(raw).resolve()
    raise SystemExit("agy_dispatch_brief: REFUSE --state-dir or HPO_STATE_DIR must be set")


def extract_prompt_content(payload: dict) -> tuple[str, str]:
    name = str(payload.get("name") or "")
    try:
        content = str(payload["job_config"]["ccr"]["events"][0]["data"]["message"]["content"])
    except (KeyError, IndexError, TypeError):
        content = ""
    return name, content


def find_prompt_sha(content: str) -> str | None:
    m = PROMPT_SHA_RE.search(content)
    return m.group(1) if m else None


def read_prompt_md(repo: Path, sha: str, *, fetch: bool = False) -> str | None:
    r = subprocess.run(["git", "-C", str(repo), "show", f"{sha}:PROMPT.md"], capture_output=True, text=True, timeout=10)
    if r.returncode == 0:
        return r.stdout
    if fetch:
        subprocess.run(["git", "-C", str(repo), "fetch", "-q", "--no-tags", "origin", sha], capture_output=True, text=True, timeout=20)
        r = subprocess.run(["git", "-C", str(repo), "show", f"{sha}:PROMPT.md"], capture_output=True, text=True, timeout=10)
        if r.returncode == 0:
            return r.stdout
    return None


def build_subagent_brief(name: str, content: str, sha: str | None, prompt_md: str | None) -> str:
    header = [
        f"# Antigravity Seat Brief (ported from fires-pending `{name}`)",
        "",
        "## Execution Environment",
        "- Wrap shell commands with `env -u CLAUDE_CODE_SESSION_ID -u CLAUDE_CODE_REMOTE_SESSION_ID HPO_SEAT_ID=<id8> bash tools/audit/seat/hpo_exec.sh '<cmd>'` "
        "(sets seat Python 3.14, shims, `HPO_STATE_DIR`, `tvofi` noreply git identity with your session's hash, and bash). "
        "`<id8>` is the first 8 characters of your own conversation's id, the same in every call; never invent one: "
        "without an id leave `HPO_SEAT_ID=` out and say so in your result.",
        "- Work ONLY in a fresh detached worktree under a seat-private scratch directory (`$HPO_STATE_DIR/orch-scratch/`); "
        "NEVER edit `$HPO_REPO_DIR` main checkout or `$HPO_STATE_DIR/orch-checkout` directly.",
        "- Never touch owner-only external DX0 hosts/sandboxes. Never post directly to GitHub — push git refs only "
        "(decision 0011/0013) and return your ref + summary to the orchestrator.",
        "",
        "## Trigger Message",
        content.strip(),
    ]
    if sha:
        header += [
            "",
            f"## Verified `PROMPT.md` @ `{sha}`",
            (prompt_md.strip() if prompt_md is not None else f"[UNREADABLE: git show {sha}:PROMPT.md failed — fetch before acting]"),
        ]
    return "\n".join(header) + "\n"


def self_test() -> int:
    passed = 0
    fails: list[str] = []

    def ck(label: str, ok: bool) -> None:
        nonlocal passed
        print(("  ok   " if ok else "  FAIL ") + label)
        if ok:
            passed += 1
        else:
            fails.append(label)

    tests_dir = str(Path(__file__).resolve().parents[3] / "tests")
    sys.path.insert(0, tests_dir)
    try:
        from throwaway_git import throwaway_git_environ, throwaway_git_init
    finally:
        if tests_dir in sys.path:
            sys.path.remove(tests_dir)

    saved_env = {k: os.environ.pop(k) for k in ("HPO_REPO", "HPO_REPO_DIR", "HPO_STATE_DIR") if k in os.environ}
    try:
        ref_repo = False
        try:
            resolve_repo(None)
        except SystemExit:
            ref_repo = True
        ck("resolve_repo fails closed when HPO_REPO/HPO_REPO_DIR unset", ref_repo)

        ref_state = False
        try:
            resolve_state(None)
        except SystemExit:
            ref_state = True
        ck("resolve_state fails closed when HPO_STATE_DIR unset", ref_state)
    finally:
        os.environ.update(saved_env)

    with tempfile.TemporaryDirectory(prefix="agy-dispatch-test-") as td, throwaway_git_environ():
        root = Path(td)
        repo = root / "repo"
        repo.mkdir()
        ck("resolve_repo returns explicit path when given", resolve_repo(str(repo)) == repo.resolve())
        ck("resolve_state returns explicit path when given", resolve_state(str(root)) == root.resolve())
        env = throwaway_git_init(repo, "-q")
        (repo / "PROMPT.md").write_text("# Delta review brief\nReview diff abc..def only.\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "PROMPT.md"], check=True, env=env)
        subprocess.run(["git", "-C", str(repo), "commit", "-qm", "prompt"], check=True, env=env)
        sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True, env=env).stdout.strip()

        pay = {
            "name": "26-reviewer-rev-9999-test",
            "job_config": {
                "ccr": {
                    "events": [
                        {"data": {"message": {"content": f"CLOUD REVIEWER PR #9999.\nYour full brief is PROMPT.md at commit {sha} of tvofi/heatpump_optimizer.\n"}}}
                    ]
                }
            },
        }
        name, content = extract_prompt_content(pay)
        got_sha = find_prompt_sha(content)
        ck("extracts PROMPT.md commit sha from payload", got_sha == sha)
        pm = read_prompt_md(repo, got_sha or "")
        ck("reads verified PROMPT.md from git commit", pm is not None and "Delta review brief" in pm)
        brief = build_subagent_brief(name, content, got_sha, pm)
        bad_tok = ("/" + "Users/", "/" + "home/", "~/" + ".gemini", "~/" + ".claude")
        ck(
            "builds self-contained Antigravity subagent brief with hpo_exec wrapper and zero host paths",
            "hpo_exec.sh" in brief and "Delta review brief" in brief and "never touch" in brief.lower()
            and not any(tok in brief for tok in bad_tok),
        )
        ck("the brief gives the seat's own id to the repository's hpo_exec.sh, and names no copy of it",
           "env -u CLAUDE_CODE_SESSION_ID -u CLAUDE_CODE_REMOTE_SESSION_ID HPO_SEAT_ID=<id8> bash tools/audit/seat/hpo_exec.sh" in brief
           and "HPO_PLUGIN_ROOT" not in brief)
        ck("missing commit returns None (null control)", read_prompt_md(repo, "0" * 40) is None)
        import contextlib
        import io
        miss_pay = root / "missing.json"
        miss_pay.write_text(json.dumps({
            "name": "26-reviewer-rev-9999-missing",
            "job_config": {"ccr": {"events": [{"data": {"message": {"content": f"CLOUD REVIEWER PR #9999.\nPROMPT.md at commit {'0' * 40} of tvofi/heatpump_optimizer.\n"}}}]}}
        }), encoding="utf-8")
        out_buf, err_buf = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
            rc_miss = main(["agy_dispatch_brief.py", str(miss_pay), "--mode", "subagent", "--repo", str(repo)])
        ck(
            "main refuses unread PROMPT.md and emits no brief",
            rc_miss == 1 and "REFUSE:" in err_buf.getvalue() and out_buf.getvalue() == "",
        )

    print(f"agy_dispatch_brief self-test: {passed + len(fails)} checks, {len(fails)} failed")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    if len(argv) < 2:
        print("usage: agy_dispatch_brief.py <payload.json> [--mode inspect|subagent|trigger] [--fetch] [--repo DIR] [--state-dir DIR]", file=sys.stderr)
        return 2
    pay_path = Path(argv[1]).expanduser().resolve()
    mode = "inspect"
    repo_arg: str | None = None
    state_arg: str | None = None
    fetch = "--fetch" in argv
    if "--mode" in argv:
        mode = argv[argv.index("--mode") + 1]
    if "--repo" in argv:
        repo_arg = argv[argv.index("--repo") + 1]
    if "--state-dir" in argv:
        state_arg = argv[argv.index("--state-dir") + 1]

    repo = resolve_repo(repo_arg)
    payload = json.loads(pay_path.read_text(encoding="utf-8"))
    name, content = extract_prompt_content(payload)
    sha = find_prompt_sha(content)
    prompt_md = read_prompt_md(repo, sha, fetch=fetch) if sha else None

    if sha and prompt_md is None:
        print(f"REFUSE: PROMPT.md at commit {sha} could not be read from {repo} (rerun with --fetch; never fire unread).", file=sys.stderr)
        return 1

    if mode == "inspect":
        print(f"payload:   {pay_path}")
        print(f"name:      {name}")
        print(f"prompt_sha:{sha or 'none'}")
        if prompt_md is not None:
            print(f"prompt_md: {len(prompt_md.splitlines())} lines, {len(prompt_md.encode())} bytes")
            print("--- PROMPT.md head (25 lines) ---")
            print("\n".join(prompt_md.splitlines()[:25]))
        return 0

    if mode == "subagent":
        print(build_subagent_brief(name, content, sha, prompt_md))
        return 0

    if mode == "trigger":
        state_dir = resolve_state(state_arg)
        reorder = state_dir / "r11" / "proto" / "prompt-cache-order" / "reorder.py"
        if not reorder.is_file():
            print(f"REFUSE: reorder.py not found at {reorder}", file=sys.stderr)
            return 2
        run_at = (datetime.now(timezone.utc) + timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
        r = subprocess.run([sys.executable, "-I", str(reorder), str(pay_path), run_at], capture_output=True, text=True)
        if r.returncode != 0:
            sys.stderr.write(r.stderr)
            return r.returncode
        print(r.stdout.strip().splitlines()[-1])
        return 0

    print(f"unknown mode: {mode}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
