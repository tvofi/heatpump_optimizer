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

import contextlib
import io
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
        (("Content", "CodeContent", "content"), "content"),
        (("Replacement", "ReplacementContent", "new_string"), "new_string"),
        (("NewSource", "new_source"), "new_source"),
    ):
        for sk in src_keys:
            if isinstance(args.get(sk), str):
                ti[dst_key] = args[sk]
                break
    for edits_key in ("Edits", "ReplacementChunks", "edits"):
        raw_edits = args.get(edits_key)
        if isinstance(raw_edits, list):
            mapped = []
            for item in raw_edits:
                if isinstance(item, dict):
                    rep: str | None = None
                    for rk in ("Replacement", "ReplacementContent", "new_string"):
                        val = item.get(rk)
                        if isinstance(val, str):
                            rep = val
                            break
                    mapped.append({"new_string": rep} if rep is not None else {})
                else:
                    mapped.append(item)
            ti["edits"] = mapped
            break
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
    elif event == "stop":
        active = bool(payload.get("continuationActive") or payload.get("stop_hook_active"))
        rc, out, err = _run_claude_hook(root, "stop-selfcheck.sh", {"stop_hook_active": active})
        if rc == 2:
            reason = (err or out).strip() or "stop-selfcheck flagged an issue"
            return {"decision": "continue", "reason": reason}

    return {}


def _write_exec(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    path.chmod(0o755)


_NESTED_ENV = "HPO_AGY_BRIDGE_NESTED_SELFTEST"


def _self_test() -> int:
    repo = _repo_root()
    sys.path.insert(0, str(repo / "tests"))
    from throwaway_git import throwaway_git_init  # noqa: PLC0415

    cases: list[tuple[bool, str]] = []

    # 1. Helper parsing & decision unit boundaries
    cases.extend([
        (_parse_payload("   \n\t") == {}, "_parse_payload returns {} on whitespace-only stdin"),
        (_parse_payload("[]") is None, "_parse_payload returns None on non-dict JSON"),
        (_parse_payload("{bad") is None, "_parse_payload returns None on invalid JSON"),
        (_tool_args({"toolCall": {"args": {"a": 1}}, "tool_input": {"a": 2}}) == {"a": 1}, "_tool_args prefers toolCall.args"),
        (_tool_args({"tool_input": {"a": 2}}) == {"a": 2}, "_tool_args falls back to tool_input dict"),
        (_tool_args({"tool_input": "bad"}) == {}, "_tool_args returns {} for non-dict tool_input"),
        (_pre_bash_input({"CommandLine": "echo 1"}, "/r") == {"tool_name": "Bash", "cwd": "/r", "tool_input": {"command": "echo 1"}}, "_pre_bash_input maps CommandLine"),
        (_pre_bash_input({"command": "echo 2"}, "/r") == {"tool_name": "Bash", "cwd": "/r", "tool_input": {"command": "echo 2"}}, "_pre_bash_input falls back to command"),
        (_pre_bash_input({}, "/r") is None, "_pre_bash_input returns None on missing command"),
        (_pre_bash_input({"CommandLine": ""}, "/r") is None, "_pre_bash_input returns None on empty command"),
        (_pre_edit_input({}, "/r") is None, "_pre_edit_input returns None when path is missing"),
        (_pre_edit_input({"TargetFile": ""}, "/r") is None, "_pre_edit_input returns None on empty TargetFile"),
        (
            _pre_edit_input({"TargetFile": "/r/RELEASE_NOTES.md", "CodeContent": "## v9.9.9\n"}, "/r")
            == {"tool_name": "Edit", "cwd": "/r", "tool_input": {"file_path": "/r/RELEASE_NOTES.md", "content": "## v9.9.9\n"}},
            "_pre_edit_input extracts CodeContent for write_to_file",
        ),
        (
            _pre_edit_input({"TargetFile": "/r/RELEASE_NOTES.md", "ReplacementContent": "## v9.9.9\n"}, "/r")
            == {"tool_name": "Edit", "cwd": "/r", "tool_input": {"file_path": "/r/RELEASE_NOTES.md", "new_string": "## v9.9.9\n"}},
            "_pre_edit_input extracts ReplacementContent for replace_file_content",
        ),
        (
            _pre_edit_input({"file_path": "/r/nb.ipynb", "NewSource": "x = 1", "Content": 123}, "/r")
            == {"tool_name": "Edit", "cwd": "/r", "tool_input": {"file_path": "/r/nb.ipynb", "new_source": "x = 1"}},
            "_pre_edit_input maps NewSource and skips non-string fields",
        ),
        (
            _pre_edit_input(
                {
                    "TargetFile": "/r/RELEASE_NOTES.md",
                    "ReplacementChunks": [7, {"other": 1}, {"ReplacementContent": "## v1.0.0"}, {"new_string": "body"}],
                },
                "/r",
            )
            == {
                "tool_name": "Edit",
                "cwd": "/r",
                "tool_input": {
                    "file_path": "/r/RELEASE_NOTES.md",
                    "edits": [7, {}, {"new_string": "## v1.0.0"}, {"new_string": "body"}],
                },
            },
            "_pre_edit_input maps ReplacementChunks, non-dict entries, empty dicts, and new_string fallback",
        ),
        (_pre_tool_decision(0, "{not-json", "") == {"decision": "allow"}, "_pre_tool_decision handles malformed JSON on stdout"),
        (
            _pre_tool_decision(0, json.dumps({"permissionDecision": "deny", "permissionDecisionReason": "hook json deny"}), "")
            == {"decision": "deny", "reason": "hook json deny"},
            "translates permissionDecision==deny JSON to Antigravity deny",
        ),
        (
            _pre_tool_decision(0, json.dumps({"hookSpecificOutput": {"permissionDecision": "deny"}}), "fallback err")
            == {"decision": "deny", "reason": "fallback err"},
            "_pre_tool_decision unpacks hookSpecificOutput wrapper and falls back to stderr",
        ),
        (_pre_tool_decision(2, "", "") == {"decision": "deny", "reason": "denied by repository hook"}, "_pre_tool_decision uses default deny reason on rc=2"),
        (_pre_tool_decision(1, "", "nonfatal") == {"decision": "allow"}, "_pre_tool_decision allows rc=1 (only rc==2 denies)"),
    ])

    # 2. _repo_root lookup, _run_claude_hook missing/env/timeout fail-open, and empty-args guard
    with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2, tempfile.TemporaryDirectory() as tmp3:
        t1, t2, t3 = Path(tmp1), Path(tmp2), Path(tmp3)
        nested = t1 / "sub" / "deep"
        nested.mkdir(parents=True)
        (t1 / ".claude" / "hooks").mkdir(parents=True)
        (t2 / ".claude" / "hooks").mkdir(parents=True)
        plain = t3 / "plain"
        plain.mkdir()
        cases.extend([
            (_repo_root(str(nested), fallback=t2) == t1.resolve(), "_repo_root resolves cwd_hint ancestor over fallback"),
            (_repo_root(str(plain), fallback=t2) == t2, "_repo_root falls back when cwd_hint has no .claude/hooks"),
            (_repo_root(None, fallback=t2) == t2, "_repo_root uses fallback when cwd_hint is None"),
            (_repo_root() == Path(__file__).resolve().parents[2], "_repo_root defaults to repository root"),
            (_run_claude_hook(t1, "missing.sh", {}) == (0, "", ""), "_run_claude_hook returns (0, '', '') when script is missing"),
        ])

        env_echo = t1 / ".claude" / "hooks" / "env-echo.sh"
        _write_exec(env_echo, "#!/bin/sh\nprintf '%s' \"$CLAUDE_PROJECT_DIR\"\n")
        old_proj = os.environ.get("CLAUDE_PROJECT_DIR")
        os.environ["CLAUDE_PROJECT_DIR"] = str(t2)
        try:
            env_rc, env_out, _ = _run_claude_hook(t1, "env-echo.sh", {})
        finally:
            if old_proj is None:
                os.environ.pop("CLAUDE_PROJECT_DIR", None)
            else:
                os.environ["CLAUDE_PROJECT_DIR"] = old_proj
        cases.append((env_rc == 0 and env_out == str(t1), "_run_claude_hook overrides CLAUDE_PROJECT_DIR to root"))

        seen_timeouts: list[object] = []
        real_run = subprocess.run

        def _spy_ok(*a, **kw):
            seen_timeouts.append(kw.get("timeout"))
            return subprocess.CompletedProcess(a[0], 0, stdout="ok", stderr="")

        def _spy_timeout(*a, **kw):
            seen_timeouts.append(kw.get("timeout"))
            raise subprocess.TimeoutExpired(a[0], kw.get("timeout") or 15)

        try:
            subprocess.run = _spy_ok
            spy_res = _run_claude_hook(t1, "env-echo.sh", {})
            subprocess.run = _spy_timeout
            to_res = _run_claude_hook(t1, "env-echo.sh", {})
        finally:
            subprocess.run = real_run
        cases.extend([
            (spy_res == (0, "ok", "") and seen_timeouts == [15, 15], "_run_claude_hook passes timeout=15 to subprocess.run"),
            (to_res == (0, "", ""), "_run_claude_hook fails open with (0, '', '') on timeout/exception"),
        ])

        # Stub pre-bash / pre-edit that deny if invoked: empty args must short-circuit allow before invoking them
        _write_exec(t1 / ".claude" / "hooks" / "pre-bash.sh", "#!/bin/sh\necho invoked >&2\nexit 2\n")
        _write_exec(t1 / ".claude" / "hooks" / "pre-edit.sh", "#!/bin/sh\necho invoked >&2\nexit 2\n")
        cases.extend([
            (handle_event("pre-bash", json.dumps({"toolCall": {"name": "run_command", "args": {}}, "cwd": str(t1)}), default_root=t1) == {"decision": "allow"}, "pre-bash with missing command skips hook and allows"),
            (handle_event("pre-edit", json.dumps({"toolCall": {"name": "edit_file", "args": {}}, "cwd": str(t1)}), default_root=t1) == {"decision": "allow"}, "pre-edit with missing path skips hook and allows"),
        ])

    # 3. pre-bash: pkill deny vs kill 1234 allow, tool_input fallback, malformed JSON fail-open
    deny_bash = handle_event(
        "pre-bash",
        json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": "pkill -f x"}}, "cwd": str(repo)}),
        default_root=repo,
    )
    deny_tool_input = handle_event(
        "pre-bash",
        json.dumps({"tool_input": {"command": "pkill -f x"}, "cwd": str(repo)}),
        default_root=repo,
    )
    allow_bash = handle_event(
        "pre-bash",
        json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": "kill 1234"}}, "cwd": str(repo)}),
        default_root=repo,
    )
    cases.extend([
        (deny_bash.get("decision") == "deny" and bool(deny_bash.get("reason")), "pre-bash denies pkill"),
        (deny_tool_input.get("decision") == "deny", "pre-bash reads tool_input.command fallback"),
        (allow_bash == {"decision": "allow"}, "pre-bash allows kill 1234 (null control)"),
        (handle_event("pre-bash", "{not valid json", default_root=repo) == {"decision": "allow"}, "pre-bash fails open on malformed JSON"),
    ])

    # 4. pre-edit: generated/stamped targets across Antigravity tools vs README.md allow
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        throwaway_git_init(t, "-q", "-b", "feature/test")
        src_pre_edit = (repo / ".claude" / "hooks" / "pre-edit.sh").read_text(encoding="utf-8")
        _write_exec(t / ".claude" / "hooks" / "pre-edit.sh", src_pre_edit)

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
            cases.append((out.get("decision") == "deny" and bool(out.get("reason")), label))

        for tool_name, extra_args, label in (
            ("write_to_file", {"CodeContent": "## v9.9.9\n"}, "write_to_file CodeContent"),
            ("replace_file_content", {"ReplacementContent": "## v9.9.9\n"}, "replace_file_content ReplacementContent"),
            ("multi_replace_file_content", {"ReplacementChunks": [{"ReplacementContent": "## v9.9.9\n"}]}, "multi_replace_file_content ReplacementChunks"),
            ("edit_file", {"Edits": [{"Replacement": "## v9.9.9\n"}]}, "edit_file Edits"),
        ):
            res = handle_event(
                "pre-edit",
                json.dumps({"toolCall": {"name": tool_name, "args": {"TargetFile": str(t / "RELEASE_NOTES.md"), **extra_args}}, "cwd": str(t)}),
                default_root=t,
            )
            cases.append((res.get("decision") == "deny", f"pre-edit denies RELEASE_NOTES heading via {label}"))

        allow_edit = handle_event(
            "pre-edit",
            json.dumps({"toolCall": {"name": "write_file", "args": {"Path": str(t / "README.md"), "Content": "ok"}}, "cwd": str(t)}),
            default_root=t,
        )
        cases.extend([
            (allow_edit == {"decision": "allow"}, "pre-edit allows README.md (null control)"),
            (handle_event("pre-edit", "not-json", default_root=t) == {"decision": "allow"}, "pre-edit fails open on malformed JSON"),
        ])

    # 5. session-start, stop (StopHookResult contract), unknown event, and CLI invocation
    ss = handle_event("session-start", json.dumps({"cwd": str(repo)}), default_root=repo)
    ss_steps = ss.get("injectSteps")
    cases.extend([
        (
            isinstance(ss_steps, list)
            and len(ss_steps) == 1
            and isinstance(ss_steps[0].get("systemMessage", {}).get("systemMessage"), str)
            and "branch:" in ss_steps[0]["systemMessage"]["systemMessage"],
            "session-start emits injectSteps systemMessage",
        ),
        (handle_event("session-start", "bad json", default_root=repo) == {}, "session-start fails open on malformed JSON"),
    ])

    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        ss_stub = t / ".claude" / "hooks" / "session-start.sh"
        _write_exec(ss_stub, "#!/bin/sh\nexit 1\n")
        cases.append((handle_event("session-start", "{}", default_root=t) == {}, "session-start emits {} on non-zero exit"))

        stop_stub = t / ".claude" / "hooks" / "stop-selfcheck.sh"
        _write_exec(
            stop_stub,
            "#!/bin/sh\ncat >/dev/null || true\necho 'stop warning' >&2\nexit 2\n",
        )
        st_block = handle_event("stop", json.dumps({"cwd": str(t), "continuationActive": False}), default_root=t)
        cases.append((
            st_block == {"decision": "continue", "reason": "stop warning"} and "injectSteps" not in st_block,
            "stop rc=2 emits StopHookResult continue decision without injectSteps",
        ))

        _write_exec(stop_stub, "#!/bin/sh\ncat >/dev/null || true\nexit 2\n")
        st_empty_reason = handle_event("stop", json.dumps({"cwd": str(t)}), default_root=t)
        cases.append((
            st_empty_reason == {"decision": "continue", "reason": "stop-selfcheck flagged an issue"},
            "stop rc=2 with empty stderr/stdout uses default continue reason",
        ))

        _write_exec(stop_stub, "#!/bin/sh\ncat >/dev/null || true\necho 'uncommitted prod warning' >&2\nexit 0\n")
        cases.append((
            handle_event("stop", json.dumps({"cwd": str(t)}), default_root=t) == {},
            "stop rc=0 with stderr warning still emits {} (never blocks)",
        ))

        for bad_rc in (1, 3):
            _write_exec(stop_stub, f"#!/bin/sh\ncat >/dev/null || true\necho 'rc {bad_rc} msg' >&2\nexit {bad_rc}\n")
            cases.append((
                handle_event("stop", json.dumps({"cwd": str(t)}), default_root=t) == {},
                f"stop rc={bad_rc} emits {{}} (only rc==2 blocks)",
            ))

        _write_exec(
            stop_stub,
            "#!/bin/sh\nif grep -q '\"stop_hook_active\": true'; then echo 'active=True' >&2; else echo 'active=False' >&2; fi\nexit 2\n",
        )
        cases.extend([
            (
                handle_event("stop", json.dumps({"cwd": str(t), "continuationActive": True}), default_root=t)
                == {"decision": "continue", "reason": "active=True"},
                "stop forwards continuationActive=True as stop_hook_active",
            ),
            (
                handle_event("stop", json.dumps({"cwd": str(t), "continuationActive": False}), default_root=t)
                == {"decision": "continue", "reason": "active=False"},
                "stop forwards continuationActive=False as stop_hook_active",
            ),
        ])

    cases.extend([
        (handle_event("stop", "bad json", default_root=repo) == {}, "stop fails open on malformed JSON"),
        (handle_event("unknown-event", "{}", default_root=repo) == {}, "unknown event returns {}"),
    ])

    no_cwd = handle_event("pre-bash", json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": "pkill x"}}}))
    cli_deny = subprocess.run(
        [sys.executable, "-I", __file__, "pre-bash"],
        input=json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": "pkill x"}}}),
        capture_output=True,
        text=True,
        check=True,
    )
    cli_no_args = subprocess.run([sys.executable, "-I", __file__], capture_output=True, text=True, check=True)
    with tempfile.TemporaryDirectory() as tmp:
        t_utf = Path(tmp)
        _write_exec(t_utf / ".claude" / "hooks" / "pre-bash.sh", "#!/bin/sh\necho 'neka åäö' >&2\nexit 2\n")
        cli_utf = subprocess.run(
            [sys.executable, "-I", __file__, "pre-bash"],
            input=json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": "x"}}, "cwd": str(t_utf)}).encode("utf-8"),
            capture_output=True,
            check=True,
        )
        cases.append((
            "neka åäö".encode("utf-8") in cli_utf.stdout,
            "CLI emits unescaped UTF-8 JSON (ensure_ascii=False)",
        ))

    cases.extend([
        (no_cwd.get("decision") == "deny", "resolves repo root via script parents when cwd is omitted"),
        (json.loads(cli_deny.stdout).get("decision") == "deny", "CLI exits 0 and emits deny JSON on stdout"),
        (cli_no_args.stdout == "{}\n", "CLI with no event arg emits {}"),
    ])

    # 6. main(): fail-open when handle_event raises, --self-test dispatch, unknown-flag refusal
    def _main_io(argv: list[str], stdin_text: str) -> tuple[object, str, str]:
        old_in = sys.stdin
        out_buf, err_buf = io.StringIO(), io.StringIO()
        sys.stdin = io.StringIO(stdin_text)
        try:
            with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
                rc = main(argv)
        finally:
            sys.stdin = old_in
        return rc, out_buf.getvalue(), err_buf.getvalue()

    # expanduser raises RuntimeError on an unknown ~user; resolve raises ValueError on NUL
    for bad_cwd in ("~nonexistent_hpo_user_999", "a\x00b"):
        payload = json.dumps({"cwd": bad_cwd, "toolCall": {"args": {"CommandLine": "x", "TargetFile": "x"}}})
        for ev, want in (("pre-bash", {"decision": "allow"}), ("pre-edit", {"decision": "allow"}), ("stop", {}), ("session-start", {})):
            res = _main_io([ev], payload)
            cases.append((res == (0, json.dumps(want) + "\n", ""), f"main {ev} fails open to {want} when handle_event raises (cwd={bad_cwd!r})"))
    cases.extend([
        (_main_io([], "") == (0, "{}\n", ""), "main with no event arg returns 0 and emits {}"),
        (_main_io(["--bogus"], "")[0:2] == (2, "") and "--bogus" in _main_io(["--bogus"], "")[2], "main refuses an unknown --flag with exit 2, no stdout, and names it on stderr"),
        (_main_io(["--self-test", "x"], "")[0:2] == (2, ""), "main refuses --self-test with trailing args with exit 2"),
    ])
    for ev, want in (("pre-bash", b'{"decision": "allow"}\n'), ("stop", b"{}\n")):
        cli_bad_utf8 = subprocess.run([sys.executable, "-I", __file__, ev], input=b"\xff\xfe", capture_output=True)
        cases.append((
            cli_bad_utf8.returncode == 0 and cli_bad_utf8.stdout == want,
            f"CLI {ev} fails open on invalid UTF-8 stdin",
        ))
    cli_bogus = subprocess.run([sys.executable, "-I", __file__, "--bogus"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    cases.append((cli_bogus.returncode == 2 and cli_bogus.stdout == "", "CLI exits 2 on an unknown --flag"))
    if os.environ.get(_NESTED_ENV) == "1":
        cases.append((False, "forced failure (nested run only: proves a failed case exits 1)"))
    else:
        cli_st = subprocess.run(
            [sys.executable, "-I", __file__, "--self-test"],
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            env={**os.environ, _NESTED_ENV: "1"},
        )
        last = cli_st.stdout.strip().splitlines()[-1:] or [""]
        ran = last[0].split(" passed, ")[0]
        cases.append((
            cli_st.returncode == 1 and ran.isdigit() and int(ran) == len(cases) and last[0].endswith(" passed, 1 failed"),
            "CLI --self-test runs the suite and exits 1 on a failed case (nested run with one forced failure)",
        ))

    passed = 0
    failed = 0
    for cond, label in cases:
        if cond:
            passed += 1
            print(f"  ok   {label}")
        else:
            failed += 1
            print(f"  FAIL {label}")

    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


def main(argv: list[str]) -> int:
    if argv == ["--self-test"]:
        return _self_test()
    if argv and argv[0].startswith("--"):
        sys.stderr.write(f"agy_hook_bridge: unknown option {' '.join(argv)!r}\n{__doc__}")
        return 2
    cmd = argv[0] if argv else ""
    try:
        out = handle_event(cmd, sys.stdin.read()) if cmd else {}
    except Exception:
        out = {"decision": "allow"} if cmd in ("pre-edit", "pre-bash") else {}
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
