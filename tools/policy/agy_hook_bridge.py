#!/usr/bin/env python3
"""Antigravity <-> Claude Code hook bridge for heatpump_optimizer.

Translates Antigravity hook stdin/stdout protojson to `.claude/hooks/*.sh`
invocations and back, preserving Antigravity's fail-open contract.

Usage:
  python3 -I tools/policy/agy_hook_bridge.py session-start
  python3 -I tools/policy/agy_hook_bridge.py pre-edit
  python3 -I tools/policy/agy_hook_bridge.py pre-bash
  python3 -I tools/policy/agy_hook_bridge.py stop
  python3 -I tools/policy/agy_hook_bridge.py --self-test
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def _repo_root(cwd_hint: str | None = None, fallback: Path | None = None) -> Path:
    if cwd_hint:
        p = Path(cwd_hint).expanduser().resolve()
        for cand in (p, *p.parents):
            if (cand / ".claude" / "hooks").is_dir():
                return cand
    return fallback if fallback is not None else Path(__file__).resolve().parents[2]


def _parse_payload(raw_stdin: str) -> dict | None:
    if not raw_stdin.strip():
        return {}
    try:
        data = json.loads(raw_stdin)
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def _tool_args(payload: dict) -> dict:
    tc = payload.get("toolCall")
    if isinstance(tc, dict) and isinstance(tc.get("args"), dict):
        return tc["args"]
    ti = payload.get("tool_input")
    return ti if isinstance(ti, dict) else {}


def _pre_bash_input(args: dict, cwd: str) -> dict | None:
    cmd = args.get("CommandLine")
    if not isinstance(cmd, str):
        cmd = args.get("command")
    if not isinstance(cmd, str) or not cmd:
        return None
    return {"tool_name": "Bash", "cwd": cwd, "tool_input": {"command": cmd}}


def _pre_edit_input(args: dict, cwd: str) -> dict | None:
    path_val = ""
    for key in ("Path", "TargetFile", "file_path", "notebook_path", "path"):
        val = args.get(key)
        if isinstance(val, str) and val:
            path_val = val
            break
    if not path_val:
        return None
    ti: dict[str, object] = {"file_path": path_val}
    for src_keys, dst_key in (
        (("Content", "content"), "content"),
        (("Replacement", "new_string"), "new_string"),
        (("NewSource", "new_source"), "new_source"),
    ):
        for sk in src_keys:
            if isinstance(args.get(sk), str):
                ti[dst_key] = args[sk]
                break
    raw_edits = args.get("Edits") if "Edits" in args else args.get("edits")
    if isinstance(raw_edits, list):
        mapped = []
        for item in raw_edits:
            if isinstance(item, dict):
                rep = item.get("Replacement")
                if not isinstance(rep, str):
                    rep = item.get("new_string")
                mapped.append({"new_string": rep} if isinstance(rep, str) else {})
            else:
                mapped.append(item)
        ti["edits"] = mapped
    return {"tool_name": "Edit", "cwd": cwd, "tool_input": ti}


def _run_claude_hook(root: Path, script_name: str, stdin_obj: dict) -> tuple[int, str, str]:
    hook = root / ".claude" / "hooks" / script_name
    if not hook.is_file():
        return 0, "", ""
    env = os.environ.copy()
    env["CLAUDE_PROJECT_DIR"] = str(root)
    try:
        r = subprocess.run(
            ["bash", str(hook)],
            input=json.dumps(stdin_obj),
            capture_output=True,
            text=True,
            cwd=str(root),
            env=env,
            timeout=15,
        )
        return r.returncode, r.stdout or "", r.stderr or ""
    except Exception:
        return 0, "", ""


def _pre_tool_decision(rc: int, stdout: str, stderr: str) -> dict:
    try:
        parsed = json.loads(stdout) if stdout.strip() else None
    except Exception:
        parsed = None
    if isinstance(parsed, dict):
        hook_out = parsed.get("hookSpecificOutput") if isinstance(parsed.get("hookSpecificOutput"), dict) else parsed
        if hook_out.get("permissionDecision") == "deny":
            reason = str(hook_out.get("permissionDecisionReason") or stderr or "denied by hook").strip()
            return {"decision": "deny", "reason": reason}
    if rc == 2:
        reason = (stderr or stdout).strip() or "denied by repository hook"
        return {"decision": "deny", "reason": reason}
    return {"decision": "allow"}


def handle_event(event: str, raw_stdin: str, *, default_root: Path | None = None) -> dict:
    is_pre = event in ("pre-edit", "pre-bash")
    payload = _parse_payload(raw_stdin)
    if payload is None:
        return {"decision": "allow"} if is_pre else {}

    cwd_val = payload.get("cwd") if isinstance(payload.get("cwd"), str) else ""
    root = _repo_root(cwd_val or None, fallback=default_root)
    cwd = cwd_val or str(root)

    if event == "pre-bash":
        stdin_obj = _pre_bash_input(_tool_args(payload), cwd)
        if stdin_obj is None:
            return {"decision": "allow"}
        rc, out, err = _run_claude_hook(root, "pre-bash.sh", stdin_obj)
        return _pre_tool_decision(rc, out, err)

    if event == "pre-edit":
        stdin_obj = _pre_edit_input(_tool_args(payload), cwd)
        if stdin_obj is None:
            return {"decision": "allow"}
        rc, out, err = _run_claude_hook(root, "pre-edit.sh", stdin_obj)
        return _pre_tool_decision(rc, out, err)

    if event == "session-start":
        rc, out, _ = _run_claude_hook(root, "session-start.sh", payload)
        msg = out.strip()
        if rc == 0 and msg:
            return {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}
        return {}

    if event == "stop":
        active = bool(payload.get("continuationActive") or payload.get("stop_hook_active"))
        rc, out, err = _run_claude_hook(root, "stop-selfcheck.sh", {"stop_hook_active": active})
        msg = (err or out).strip()
        if msg or rc == 2:
            return {"injectSteps": [{"systemMessage": {"systemMessage": msg or "stop-selfcheck flagged an issue"}}]}
        return {}

    return {}


def _self_test() -> int:
    passed = 0
    failed = 0

    def check(cond: bool, label: str) -> None:
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  ok   {label}")
        else:
            failed += 1
            print(f"  FAIL {label}")

    repo = _repo_root()
    sys.path.insert(0, str(repo / "tests"))
    from throwaway_git import throwaway_git_init  # noqa: PLC0415

    # 1. pre-bash: pkill deny vs kill 1234 allow + malformed JSON fail-open
    deny_bash = handle_event(
        "pre-bash",
        json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": "pkill -f x"}}, "cwd": str(repo)}),
        default_root=repo,
    )
    check(deny_bash.get("decision") == "deny" and bool(deny_bash.get("reason")), "pre-bash denies pkill")

    allow_bash = handle_event(
        "pre-bash",
        json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": "kill 1234"}}, "cwd": str(repo)}),
        default_root=repo,
    )
    check(allow_bash == {"decision": "allow"}, "pre-bash allows kill 1234 (null control)")

    bad_bash = handle_event("pre-bash", "{not valid json", default_root=repo)
    check(bad_bash == {"decision": "allow"}, "pre-bash fails open on malformed JSON")

    # 2. pre-edit: VERSION off main, .cursor/rules/*, .agents/skills/*, .agents/hooks.json deny vs README.md allow
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        throwaway_git_init(t, "-q", "-b", "feature/test")
        hooks_dir = t / ".claude" / "hooks"
        hooks_dir.mkdir(parents=True, exist_ok=True)
        src_pre_edit = (repo / ".claude" / "hooks" / "pre-edit.sh").read_text(encoding="utf-8")
        dst_pre_edit = hooks_dir / "pre-edit.sh"
        dst_pre_edit.write_text(src_pre_edit, encoding="utf-8")
        dst_pre_edit.chmod(0o755)

        for rel, label in (
            ("VERSION", "pre-edit denies VERSION off main"),
            (".cursor/rules/gate-scoping.mdc", "pre-edit denies generated .cursor/rules/*"),
            (".agents/skills/steward/SKILL.md", "pre-edit denies generated .agents/skills/*"),
            (".agents/hooks.json", "pre-edit denies generated .agents/hooks.json"),
        ):
            out = handle_event(
                "pre-edit",
                json.dumps({"toolCall": {"name": "edit_file", "args": {"TargetFile": str(t / rel)}}, "cwd": str(t)}),
                default_root=t,
            )
            check(out.get("decision") == "deny" and bool(out.get("reason")), label)

        allow_edit = handle_event(
            "pre-edit",
            json.dumps({"toolCall": {"name": "write_file", "args": {"Path": str(t / "README.md"), "Content": "ok"}}, "cwd": str(t)}),
            default_root=t,
        )
        check(allow_edit == {"decision": "allow"}, "pre-edit allows README.md (null control)")

        multi_heading = handle_event(
            "pre-edit",
            json.dumps({
                "toolCall": {
                    "name": "edit_file",
                    "args": {"TargetFile": str(t / "RELEASE_NOTES.md"), "Edits": [{"Replacement": "## v9.9.9\n"}]},
                },
                "cwd": str(t),
            }),
            default_root=t,
        )
        check(multi_heading.get("decision") == "deny", "pre-edit denies RELEASE_NOTES heading inside Edits")

        bad_edit = handle_event("pre-edit", "not-json", default_root=t)
        check(bad_edit == {"decision": "allow"}, "pre-edit fails open on malformed JSON")

    # 3. session-start & stop valid protojson + malformed stdin fail-open
    ss = handle_event("session-start", json.dumps({"cwd": str(repo)}), default_root=repo)
    ss_steps = ss.get("injectSteps")
    check(
        isinstance(ss_steps, list)
        and len(ss_steps) == 1
        and isinstance(ss_steps[0].get("systemMessage", {}).get("systemMessage"), str)
        and "branch:" in ss_steps[0]["systemMessage"]["systemMessage"],
        "session-start emits injectSteps systemMessage",
    )
    check(handle_event("session-start", "bad json", default_root=repo) == {}, "session-start fails open on malformed JSON")

    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        hooks_dir = t / ".claude" / "hooks"
        hooks_dir.mkdir(parents=True, exist_ok=True)
        stop_stub = hooks_dir / "stop-selfcheck.sh"
        stop_stub.write_text("#!/bin/sh\necho 'stop warning' >&2\nexit 2\n", encoding="utf-8")
        stop_stub.chmod(0o755)
        st_warn = handle_event("stop", json.dumps({"cwd": str(t), "continuationActive": False}), default_root=t)
        st_steps = st_warn.get("injectSteps")
        check(
            isinstance(st_steps, list)
            and len(st_steps) == 1
            and "stop warning" in st_steps[0].get("systemMessage", {}).get("systemMessage", ""),
            "stop emits injectSteps when stop-selfcheck reports a warning",
        )
        stop_stub.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        check(
            handle_event("stop", json.dumps({"cwd": str(t)}), default_root=t) == {},
            "stop emits {} when clean (null control)",
        )
    check(handle_event("stop", "bad json", default_root=repo) == {}, "stop fails open on malformed JSON")

    # 4. End-to-end CLI invocation, omitted cwd fallback, & JSON permissionDecision translation
    no_cwd = handle_event(
        "pre-bash",
        json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": "pkill x"}}}),
    )
    check(no_cwd.get("decision") == "deny", "resolves repo root via script parents when cwd is omitted")
    check(
        _pre_tool_decision(0, json.dumps({"permissionDecision": "deny", "permissionDecisionReason": "hook json deny"}), "")
        == {"decision": "deny", "reason": "hook json deny"},
        "translates permissionDecision==deny JSON to Antigravity deny",
    )
    cli_deny = subprocess.run(
        [sys.executable, "-I", __file__, "pre-bash"],
        input=json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": "pkill x"}}}),
        capture_output=True,
        text=True,
        check=True,
    )
    check(json.loads(cli_deny.stdout).get("decision") == "deny", "CLI exits 0 and emits deny JSON on stdout")

    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


def main() -> int:
    if len(sys.argv) < 2:
        print("{}", flush=True)
        return 0
    cmd = sys.argv[1]
    if cmd == "--self-test":
        return _self_test()
    try:
        raw = sys.stdin.read()
        out = handle_event(cmd, raw)
    except Exception:
        out = {"decision": "allow"} if cmd in ("pre-edit", "pre-bash") else {}
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
