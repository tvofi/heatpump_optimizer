#!/usr/bin/env python3
"""Antigravity Cloud Seat Dispatcher via ConversationService + Git-Ref Bus.

Coordinates remote Antigravity Cloud sessions (`CreateConversation` with an explicit
cloud `projectId` and `environmentId`) over `tvofi/heatpump_optimizer`'s git-ref
message bus (`handoff/*`, `probe/rev-*`, `design/*`, `design-verdict/*`).

Usage:
  agy_cloud_dispatch.py discover [--save] [--project-id ID] [--environment-id ID]
  agy_cloud_dispatch.py fire --role fixer|reviewer|designer|design-reviewer \
      --topic <topic> --model <haiku|sonnet|opus|fable|flash_lite|flash|pro> \
      [--pr N] [--head SHA] (--prompt-file FILE | --payload FILE) [--dry-run]
  agy_cloud_dispatch.py status
  agy_cloud_dispatch.py archive <conversationId>
  agy_cloud_dispatch.py [--repo-dir DIR] init-queue
  agy_cloud_dispatch.py [--repo-dir DIR] enqueue --id <job_id> \
      --role fixer|reviewer|designer|design-reviewer|ci-runner \
      --topic <topic> --model <haiku|sonnet|opus|fable|flash_lite|flash|pro|inherit> \
      [--pr N] [--head SHA] (--prompt-file FILE | --payload FILE) [--dry-run]
  agy_cloud_dispatch.py [--repo-dir DIR] queue-status
  agy_cloud_dispatch.py --self-test
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable

DEFAULT_REPO = os.environ.get("HPO_CLOUD_REPO", "tvofi/heatpump_optimizer")
QUEUE_REF = "dispatch/agy-cloud-queue"
SEAT_GIT_ARGS = ("-c", "user.name=hpo-fixer", "-c", "user.email=70032254+tvofi@users.noreply.github.com")
HOST_PATH_RE = re.compile(
    r"(?:/" + r"Users/|/" + r"home/|/private/var/|/root/\.(?:gemini|claude)|~/"
    + r"\.(?:gemini|claude))[A-Za-z0-9._/-]*"
)
SEAT_MARKER = "--- SEAT ---"

_ROLE_PREAMBLE_COMMON = (
    "You are an autonomous seat on tvofi/heatpump_optimizer. "
    "Follow the repository policy corpus and your role contract strictly.\n"
    "- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.\n"
    "- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.\n"
    "- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).\n"
    "- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.\n"
    "- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.\n"
)

_ROLE_INSTRUCTIONS = {
    "fixer": (
        "## HPO Cloud Seat Dispatch: FIXER\n"
        + _ROLE_PREAMBLE_COMMON
        + "- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).\n"
        "- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.\n"
    ),
    "reviewer": (
        "## HPO Cloud Seat Dispatch: FIX-REVIEWER\n"
        + _ROLE_PREAMBLE_COMMON
        + "- Contract: `dev/governance/roles/fix-review.md` (review adversarially from a detached worktree at the pinned head SHA; verify code, tests, mutations, and harnesses independently).\n"
        "- Never run `bus.sh` (local orchestrator only). Push your orphan verdict commit (`verdict.md` + `ev/`) to BOTH `refs/heads/probe/rev-<pr>-<nonce8>` AND `refs/heads/review/<pr>` (when fast-forward/permitted; probe ref is mandatory).\n"
    ),
    "designer": (
        "## HPO Cloud Seat Dispatch: DESIGNER\n"
        + _ROLE_PREAMBLE_COMMON
        + "- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).\n"
    ),
    "design-reviewer": (
        "## HPO Cloud Seat Dispatch: DESIGN-REVIEWER\n"
        + _ROLE_PREAMBLE_COMMON
        + "- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push verdict to `refs/heads/design-verdict/<group>`).\n"
    ),
    "ci-runner": (
        "## HPO Cloud Seat Dispatch: CI-RUNNER\n"
        + _ROLE_PREAMBLE_COMMON
        + "- Run the requested verification suite/legs cleanly at the pinned head SHA and push `CI-RECEIPT.md` + `logs/` to `refs/heads/probe/ci-<pr>-<head8>`.\n"
    ),
}

MODEL_MAP = {
    "haiku": "flash_lite",
    "flash_lite": "flash_lite",
    "sonnet": "flash",
    "flash": "flash",
    "opus": "pro",
    "fable": "pro",
    "pro": "pro",
    "inherit": "inherit",
}

ROLES = ("fixer", "reviewer", "designer", "design-reviewer", "ci-runner")

QUEUE_README = """# Antigravity Cloud Seat Queue (`refs/heads/dispatch/agy-cloud-queue`)

Git-bus coordination queue between the local HPO orchestrator and the Antigravity Cloud session.

- `queue/<job_id>.json`: job manifest (`id`, `role`, `model`, `topic`, `pr`, `head`, `repo`, `prompt_file`, `return_refs`, `created_at`).
  - `role`: `fixer`, `reviewer`, `designer`, `design-reviewer`, or `ci-runner`.
  - For `ci-runner`, expected return ref is `refs/heads/probe/ci-<pr>-<head8>` holding `CI-RECEIPT.md` (`PR: #<pr>`, `Head: <head40>`, `Main: <main40>`, `Gate-Status: PASS|FAIL`, `Gate-Checks: <comma-separated checks>`, optional `Selftest-Status: PASS|FAIL|SKIPPED`, `Selftest-Checks: <comma-separated>`, `Mutation-Check: mutation_table.py --base <sha> PASS|FAIL|SKIPPED`, `Golden-Ref: <main40>`, `Failed-Checks: <comma-separated>`, verbatim pass/fail counts), commit trailer `bus-signature:` over `hpo-bus ciproxy <pr> <tree>`, and `logs/` (no raw build caches).
- `prompts/<job_id>.md`: full rendered seat prompt to execute via uncapped cloud `invoke_subagent`.
- `status/<job_id>.json`: written by the Cloud worker session (`state`: `claimed` | `done` | `failed`, `worker_conv`, `pushed_refs`, `updated_at`, `note`).
"""


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def default_config_path() -> Path | None:
    explicit = os.environ.get("HPO_AGY_CONFIG", "").strip()
    if explicit:
        return Path(explicit).resolve()
    plugin_root = (os.environ.get("HPO_PLUGIN_ROOT") or os.environ.get("PLUGIN_ROOT") or "").strip()
    if plugin_root:
        return Path(plugin_root).resolve() / "cloud_config.json"
    return None


def default_state_dir() -> Path | None:
    raw = os.environ.get("HPO_STATE_DIR", "").strip()
    return Path(raw).resolve() if raw else None


def require_config_path(cfg: Path | None) -> Path:
    if cfg is not None:
        return cfg.resolve()
    p = default_config_path()
    if p is not None:
        return p
    raise SystemExit("agy_cloud_dispatch: REFUSE --config, HPO_AGY_CONFIG, or HPO_PLUGIN_ROOT/PLUGIN_ROOT must be set")


def require_state_dir(state_dir: Path | None) -> Path:
    if state_dir is not None:
        return state_dir.resolve()
    sd = default_state_dir()
    if sd is not None:
        return sd
    raise SystemExit("agy_cloud_dispatch: REFUSE --state-dir or HPO_STATE_DIR must be set")


def resolve_model(raw: str) -> str:
    key = raw.strip().lower()
    if key not in MODEL_MAP:
        raise SystemExit(f"agy_cloud_dispatch: REFUSE unknown model tier {raw!r}; expected one of {sorted(MODEL_MAP)}")
    return MODEL_MAP[key]


def expected_return_refs(role: str, topic: str, pr: int | None, nonce: str = "", head: str | None = None) -> list[str]:
    if role == "fixer":
        return [f"refs/heads/handoff/{topic}", f"refs/heads/handoff-body/{topic}"]
    if role == "reviewer":
        if pr is None:
            raise SystemExit("agy_cloud_dispatch: REFUSE reviewer requires --pr")
        prefix = nonce[:8] if nonce else "*"
        return [f"refs/heads/probe/rev-{pr}-{prefix}"]
    if role == "designer":
        return [f"refs/heads/design/{topic}"]
    if role == "design-reviewer":
        return [f"refs/heads/design-verdict/{topic}"]
    if role == "ci-runner":
        if pr is None or not head or len(head) != 40:
            raise SystemExit("agy_cloud_dispatch: REFUSE ci-runner requires --pr and 40-hex --head")
        return [f"refs/heads/probe/ci-{pr}-{head[:8]}"]
    raise SystemExit(f"agy_cloud_dispatch: REFUSE unknown role {role!r}")


def load_config(path: Path | None) -> dict:
    if path is None or not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"agy_cloud_dispatch: REFUSE malformed config {path}: {exc}") from exc


def require_cloud_config(path: Path | None) -> tuple[str, str, str]:
    """Fail-closed guard: refuse unless projectId AND cloud environmentId are explicitly set."""
    resolved = require_config_path(path)
    cfg = load_config(resolved)
    proj = (cfg.get("projectId") or "").strip()
    env_id = (cfg.get("environmentId") or "").strip()
    repo = (cfg.get("repo") or DEFAULT_REPO).strip()
    if not proj or not env_id:
        raise SystemExit(
            f"agy_cloud_dispatch: REFUSE cloud_config at {resolved} lacks explicit projectId/environmentId "
            "(never falls back to local execution). Run `agy_cloud_dispatch.py discover --save` after "
            "creating a cloud session or specify --project-id/--environment-id."
        )
    return proj, env_id, repo


def build_service_request(method: str, body: dict, ls_addr: str | None = None, csrf: str | None = None) -> urllib.request.Request:
    addr = ls_addr or os.environ.get("ANTIGRAVITY_LS_ADDRESS", "")
    token = csrf or os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "")
    if not addr or not token:
        raise SystemExit(
            "agy_cloud_dispatch: REFUSE ANTIGRAVITY_LS_ADDRESS or ANTIGRAVITY_CSRF_TOKEN is unset"
        )
    url = f"http://{addr}/product.v1.ConversationService/{method}"
    return urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": token,
        },
    )


def call_service(
    method: str,
    body: dict,
    ls_addr: str | None = None,
    csrf: str | None = None,
    *,
    opener: Callable | None = None,
) -> dict:
    req = build_service_request(method, body, ls_addr=ls_addr, csrf=csrf)
    open_fn = opener or (lambda r: urllib.request.urlopen(r, timeout=20))
    try:
        with open_fn(req) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"agy_cloud_dispatch: ConversationService/{method} HTTP {exc.code}: {detail}") from exc
    except Exception as exc:
        raise SystemExit(f"agy_cloud_dispatch: ConversationService/{method} failed: {exc}") from exc


def role_block(role: str) -> str:
    """Return a byte-identical static prefix for `role` (maximises prompt caching before SEAT_MARKER)."""
    body = _ROLE_INSTRUCTIONS.get(role) or (f"## HPO Cloud Seat Dispatch: {role.upper()}\n" + _ROLE_PREAMBLE_COMMON)
    return body.rstrip("\n") + f"\n\n{SEAT_MARKER}\n"


def build_cloud_prompt(
    base_prompt: str,
    role: str,
    topic: str,
    pr: int | None,
    head: str | None,
    repo: str,
    ret_refs: list[str],
    model: str = "pro",
) -> str:
    head_line = f"- Target base/head SHA: `{head}`\n" if head else ""
    pr_line = f"- Pull request: `#{pr}`\n" if pr is not None else ""
    seat_header = (
        f"HPO_SEAT_KEY: role={role} group={topic} model={model}\n"
        f"- Role/Topic: `{role}` / `{topic}`\n"
        f"- Repository: `{repo}`\n"
        f"{pr_line}{head_line}"
        f"- Expected return ref(s): {', '.join(f'`{r}`' for r in ret_refs)}\n\n"
        "---\n\n"
    )
    return role_block(role) + seat_header + base_prompt


def _event_content(ev: object) -> str:
    if not isinstance(ev, dict):
        return ""
    raw = ev.get("content")
    if isinstance(raw, str) and raw:
        return raw
    data = ev.get("data")
    if isinstance(data, dict):
        msg = data.get("message")
        if isinstance(msg, dict):
            nested = msg.get("content")
            if isinstance(nested, str) and nested:
                return nested
    return ""


def load_prompt_or_payload(prompt_file: Path | None, payload_file: Path | None) -> tuple[str, str]:
    """Return (prompt_text, nonce_if_any) from --prompt-file or a cloud_dispatch payload JSON."""
    if prompt_file:
        return prompt_file.read_text(encoding="utf-8"), ""
    assert payload_file is not None
    data = json.loads(payload_file.read_text(encoding="utf-8"))
    job_cfg = data.get("job_config") if isinstance(data, dict) else None
    ccr = job_cfg.get("ccr") if isinstance(job_cfg, dict) else data
    events = ccr.get("events", []) if isinstance(ccr, dict) else []
    text = "\n\n".join(c for c in (_event_content(e) for e in events) if c) if isinstance(events, list) else ""
    if not text and isinstance(ccr, dict):
        msgs = ccr.get("messages", [])
        if isinstance(msgs, list):
            text = "\n\n".join(m.get("text", "") for m in msgs if isinstance(m, dict) and m.get("text"))
    if not text:
        raise SystemExit(f"agy_cloud_dispatch: REFUSE no prompt text found in payload {payload_file}")
    nonce = ""
    m_inline = re.search(r"\bBus nonce:\s*([0-9a-f]+)(?=\.|\s|$)", text)
    if m_inline:
        nonce = m_inline.group(1)
    else:
        for line in text.splitlines():
            if line.startswith("bus-nonce: "):
                nonce = line.split(":", 1)[1].strip()
                break
    return text, nonce


def cmd_discover(args: argparse.Namespace, rpc_fn: Callable = call_service) -> int:
    res = rpc_fn("ListConversations", {"pageSize": 50, "includeArchived": True})
    convs = res.get("conversations", [])
    found_cloud: list[tuple[str, str, str]] = []
    for c in convs:
        cid = c.get("id", "")
        meta = c.get("metadata", {})
        proj = meta.get("projectId") or ""
        env_id = meta.get("environmentId") or ""
        state = (c.get("state") or {}).get("runState", "?")
        title = (c.get("annotations") or {}).get("title") or ""
        print(f"{cid[:8]}  proj={proj or '-'}  env={env_id or '-'}  state={state}  title={title!r}")
        if proj and env_id:
            found_cloud.append((cid, proj, env_id))
    if args.save:
        cfg_path = require_config_path(args.config)
        proj = (args.project_id or "").strip()
        env_id = (args.environment_id or "").strip()
        if (not proj or not env_id) and found_cloud:
            _, p0, e0 = found_cloud[0]
            proj = proj or p0
            env_id = env_id or e0
        if not proj or not env_id:
            print(
                f"agy_cloud_dispatch: no non-empty cloud environmentId discovered; config at {cfg_path} not written. "
                "Start one Cloud session in Antigravity or pass --project-id and --environment-id.",
                file=sys.stderr,
            )
            return 1
        cfg = {"projectId": proj, "environmentId": env_id, "repo": args.repo}
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
        cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        print(f"SAVED {cfg_path}: projectId={proj} environmentId={env_id} repo={args.repo}")
    return 0


def cmd_fire(args: argparse.Namespace, rpc_fn: Callable = call_service) -> int:
    proj, env_id, repo = require_cloud_config(args.config)
    model = resolve_model(args.model)
    base_prompt, nonce = load_prompt_or_payload(args.prompt_file, args.payload)
    ret_refs = expected_return_refs(args.role, args.topic, args.pr, nonce, args.head)
    full_prompt = build_cloud_prompt(base_prompt, args.role, args.topic, args.pr, args.head, repo, ret_refs, model=model)
    req_body = {
        "projectId": proj,
        "environmentId": env_id,
        "title": f"hpo-{args.role}:{args.topic}",
        "model": model,
        "tags": ["hpo-cloud-seat", args.role, args.topic],
        "prompt": [{"text": full_prompt}],
    }
    if args.dry_run:
        print(json.dumps({"dry_run": True, "request": req_body, "return_refs": ret_refs}, indent=2))
        return 0
    state_dir = require_state_dir(args.state_dir)
    res = rpc_fn("CreateConversation", req_body)
    conv = res.get("conversation", {})
    cid = conv.get("id", "")
    if not cid:
        raise SystemExit(f"agy_cloud_dispatch: REFUSE CreateConversation returned no conversation.id: {res}")

    seats_file = state_dir / "r11" / "agy-cloud-seats.json"
    seats_file.parent.mkdir(parents=True, exist_ok=True)
    seats = json.loads(seats_file.read_text(encoding="utf-8")) if seats_file.is_file() else []
    ts = utc_now()
    seats.append({
        "conversationId": cid,
        "role": args.role,
        "topic": args.topic,
        "model": model,
        "pr": args.pr,
        "head": args.head,
        "return_refs": ret_refs,
        "fired_at": ts,
        "archived": False,
    })
    seats_file.write_text(json.dumps(seats, indent=2) + "\n", encoding="utf-8")

    ledger = state_dir / "seat-ledger.md"
    if ledger.parent.exists():
        pr_tag = f" pr=#{args.pr}" if args.pr is not None else ""
        with ledger.open("a", encoding="utf-8") as fp:
            fp.write(f"FIRED {ts} cloud-{args.role}-{args.topic} (Antigravity cloud conv={cid} model={model}{pr_tag})\n")

    print(f"FIRED conv={cid} role={args.role} topic={args.topic} model={model} return_refs={','.join(ret_refs)}")
    return 0


def cmd_status(args: argparse.Namespace, rpc_fn: Callable = call_service) -> int:
    state_dir = require_state_dir(args.state_dir)
    seats_file = state_dir / "r11" / "agy-cloud-seats.json"
    if not seats_file.is_file():
        print("No cloud seats recorded.")
        return 0
    seats = json.loads(seats_file.read_text(encoding="utf-8"))
    for s in seats:
        if s.get("archived"):
            continue
        cid = s["conversationId"]
        try:
            res = rpc_fn("GetConversation", {"conversationId": cid})
            rstate = (res.get("conversation") or {}).get("state", {}).get("runState", "?")
        except SystemExit as exc:
            rstate = f"ERR({exc})"
        ref_hits = []
        if args.repo_dir and Path(args.repo_dir).exists():
            for pat in s.get("return_refs", []):
                p = subprocess.run(["git", "-C", str(args.repo_dir), "ls-remote", "origin", pat], capture_output=True, text=True)
                if p.stdout.strip():
                    ref_hits.append(p.stdout.strip().split()[0][:10])
        print(f"{cid[:8]}  {s['role']:15s}  {s['topic']:34s}  state={rstate}  refs={ref_hits or 'pending'}")
    return 0


def cmd_archive(args: argparse.Namespace, rpc_fn: Callable = call_service) -> int:
    state_dir = require_state_dir(args.state_dir)
    rpc_fn("UpdateConversation", {"conversationId": args.conversation_id, "annotations": {"archived": True}})
    seats_file = state_dir / "r11" / "agy-cloud-seats.json"
    if seats_file.is_file():
        seats = json.loads(seats_file.read_text(encoding="utf-8"))
        for s in seats:
            if s.get("conversationId") == args.conversation_id:
                s["archived"] = True
        seats_file.write_text(json.dumps(seats, indent=2) + "\n", encoding="utf-8")
    print(f"ARCHIVED {args.conversation_id}")
    return 0


def resolve_repo_dir(repo_dir: Path | None, state_dir: Path | None) -> Path:
    if repo_dir is not None:
        return repo_dir.resolve()
    env_repo = (os.environ.get("HPO_REPO_DIR") or os.environ.get("HPO_REPO") or "").strip()
    if env_repo and Path(env_repo).exists():
        return Path(env_repo).resolve()
    sd = require_state_dir(state_dir)
    beat_tools = sd / "beatd" / "beatd.tools"
    if beat_tools.is_file():
        cand = Path(beat_tools.read_text(encoding="utf-8").strip())
        if cand.exists():
            return cand.resolve()
    raise SystemExit(f"agy_cloud_dispatch: REFUSE --repo-dir omitted and {beat_tools} missing")


def _git(repo_dir: Path, *argv: str, stdin: str | None = None, env: dict[str, str] | None = None) -> str:
    r = subprocess.run(["git", "-C", str(repo_dir), *argv], input=stdin, env=env, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"agy_cloud_dispatch: git {argv[0]} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return r.stdout


def _queue_tip(repo_dir: Path, ref: str = QUEUE_REF) -> str:
    out = _git(repo_dir, "ls-remote", "origin", f"refs/heads/{ref}").strip()
    if not out:
        return ""
    tip = out.split()[0]
    _git(repo_dir, "fetch", "-q", "--no-tags", "--depth=1", "origin", f"refs/heads/{ref}")
    return tip


def _publish_queue_files(repo_dir: Path, updates: dict[str, str], message: str, ref: str = QUEUE_REF) -> str:
    """Atomically add/update `updates` on orphan git branch `refs/heads/<ref>` using an isolated scratch repo.

    Using a clean temp repo pointing at `origin`'s URL avoids scanning the main checkout's
    thousands of local refs/packs while publishing, cutting publication time from >85s to ~14s.
    Delegates git publication to `cloud_dispatch.publish_tree_updates` (guarded by `ref_privacy`).
    """
    if HOST_PATH_RE.search(message):
        raise SystemExit("agy_cloud_dispatch: REFUSE commit message contains host path")
    for rel, content in updates.items():
        m = HOST_PATH_RE.search(content)
        if m:
            raise SystemExit(f"agy_cloud_dispatch: REFUSE {rel} contains host path {m.group(0)!r}")

    seat_dir = str(Path(__file__).resolve().parent)
    added = seat_dir not in sys.path
    if added:
        sys.path.insert(0, seat_dir)
    try:
        import cloud_dispatch
    finally:
        if added and seat_dir in sys.path:
            sys.path.remove(seat_dir)
    try:
        return cloud_dispatch.publish_tree_updates(repo_dir, ref, updates, message, git_args=SEAT_GIT_ARGS)
    except cloud_dispatch.Refusal as exc:
        raise SystemExit(f"agy_cloud_dispatch: {exc}") from exc


def cmd_init_queue(args: argparse.Namespace) -> int:
    repo_dir = resolve_repo_dir(args.repo_dir, args.state_dir)
    commit = _publish_queue_files(repo_dir, {"README.md": QUEUE_README}, "dispatch: init agy-cloud-queue")
    print(f"INIT {QUEUE_REF} @ {commit}")
    return 0


def cmd_enqueue(args: argparse.Namespace) -> int:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", args.job_id):
        raise SystemExit(f"agy_cloud_dispatch: REFUSE invalid --id {args.job_id!r}")
    model = resolve_model(args.model)
    base_prompt, nonce = load_prompt_or_payload(args.prompt_file, args.payload)
    ret_refs = expected_return_refs(args.role, args.topic, args.pr, nonce, args.head)
    cfg_path = args.config if args.config is not None else default_config_path()
    repo_name = (load_config(cfg_path).get("repo") or DEFAULT_REPO).strip()
    full_prompt = build_cloud_prompt(base_prompt, args.role, args.topic, args.pr, args.head, repo_name, ret_refs, model=model)
    ts = utc_now()
    manifest = {
        "id": args.job_id,
        "role": args.role,
        "model": model,
        "topic": args.topic,
        "pr": args.pr,
        "head": args.head,
        "repo": repo_name,
        "prompt_file": f"prompts/{args.job_id}.md",
        "return_refs": ret_refs,
        "created_at": ts,
    }
    updates = {
        f"queue/{args.job_id}.json": json.dumps(manifest, indent=2) + "\n",
        f"prompts/{args.job_id}.md": full_prompt.rstrip("\n") + "\n",
    }
    if args.dry_run:
        print(json.dumps({"dry_run": True, "ref": QUEUE_REF, "manifest": manifest}, indent=2))
        return 0
    repo_dir = resolve_repo_dir(args.repo_dir, args.state_dir)
    commit = _publish_queue_files(repo_dir, updates, f"dispatch: enqueue {args.job_id} ({args.role}/{args.topic})")

    sd = args.state_dir if args.state_dir is not None else default_state_dir()
    if sd is not None:
        ledger = sd.resolve() / "seat-ledger.md"
        if ledger.parent.exists():
            pr_tag = f" pr=#{args.pr}" if args.pr is not None else ""
            with ledger.open("a", encoding="utf-8") as fp:
                fp.write(
                    f"FIRED {ts} cloud-{args.role}-{args.topic} "
                    f"(job={args.job_id} model={model}{pr_tag} via=agy-cloud-queue @ {commit[:10]})\n"
                )
    print(f"ENQUEUED job={args.job_id} ref={QUEUE_REF} commit={commit} model={model} return_refs={','.join(ret_refs)}")
    return 0


def cmd_queue_status(args: argparse.Namespace) -> int:
    repo_dir = resolve_repo_dir(args.repo_dir, args.state_dir)
    tip = _queue_tip(repo_dir)
    if not tip:
        print(f"{QUEUE_REF}: not initialized on origin")
        return 0
    files = _git(repo_dir, "ls-tree", "-r", "--name-only", tip).splitlines()
    q_files = sorted(f for f in files if f.startswith("queue/") and f.endswith(".json"))
    s_set = {f[len("status/"):-len(".json")]: f for f in files if f.startswith("status/") and f.endswith(".json")}
    if not q_files:
        print(f"{QUEUE_REF} @ {tip[:10]}: 0 queued job(s)")
        return 0
    print(f"{QUEUE_REF} @ {tip[:10]}: {len(q_files)} job(s)")
    for qf in q_files:
        jid = qf[len("queue/"):-len(".json")]
        qdata = json.loads(_git(repo_dir, "show", f"{tip}:{qf}"))
        if jid in s_set:
            sdata = json.loads(_git(repo_dir, "show", f"{tip}:{s_set[jid]}"))
            st = sdata.get("state", "?")
            note = sdata.get("note", "")
            tail = f" note={note}" if note else ""
        else:
            st, tail = "pending", ""
        pr_s = f" pr=#{qdata['pr']}" if qdata.get("pr") is not None else ""
        print(f"  {jid:32s}  {qdata.get('role','?'):15s}  {qdata.get('model','?'):10s}  state={st}{pr_s}{tail}")
    return 0


def run_self_test() -> int:
    passed = 0
    failures = 0

    def chk(name: str, cond: bool, detail: str = "") -> None:
        nonlocal passed, failures
        if cond:
            passed += 1
            print(f"  ok   {name}")
        else:
            failures += 1
            print(f"  FAIL {name} {detail}")

    print("=== agy_cloud_dispatch.py --self-test ===")
    calls: list[tuple[str, dict]] = []

    def fake_rpc(method: str, body: dict) -> dict:
        calls.append((method, body))
        if method == "ListConversations":
            return {
                "conversations": [
                    {"id": "local-1", "metadata": {"projectId": "p-local"}, "state": {"runState": "RUN_STATE_IDLE"}, "annotations": {"title": "local"}},
                    {"id": "cloud-seed", "metadata": {"projectId": "p-cloud", "environmentId": "env-cloud-99"}, "state": {"runState": "RUN_STATE_IDLE"}, "annotations": {"title": "cloud"}},
                ]
            }
        if method == "CreateConversation":
            return {"conversation": {"id": "cloud-seat-42", "metadata": body, "state": {"runState": "RUN_STATE_RUNNING"}}}
        if method == "GetConversation":
            return {"conversation": {"id": body["conversationId"], "state": {"runState": "RUN_STATE_IDLE"}}}
        if method == "UpdateConversation":
            return {"conversation": {"id": body["conversationId"], "annotations": body.get("annotations", {})}}
        raise SystemExit(f"unexpected method {method}")

    class _MockResp:
        def __init__(self, payload: bytes):
            self._payload = payload

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self) -> bytes:
            return self._payload

    tests_dir = str(Path(__file__).resolve().parents[3] / "tests")
    sys.path.insert(0, tests_dir)
    try:
        from throwaway_git import throwaway_git_clone, throwaway_git_environ, throwaway_git_init
    finally:
        if tests_dir in sys.path:
            sys.path.remove(tests_dir)

    script = str(Path(__file__).resolve())
    with tempfile.TemporaryDirectory() as td, throwaway_git_environ():
        tmp = Path(td)
        cfg_path = tmp / "cloud_config.json"
        state_dir = tmp / "state"
        (state_dir / "r11").mkdir(parents=True)
        (state_dir / "seat-ledger.md").write_text("", encoding="utf-8")

        # 0. Request builder + in-memory opener test (zero sockets)
        captured_reqs: list[urllib.request.Request] = []

        def fake_opener(req: urllib.request.Request):
            captured_reqs.append(req)
            return _MockResp(b'{"conversations": []}')

        res_rpc = call_service("ListConversations", {"pageSize": 5}, ls_addr="127.0.0.1:1234", csrf="tok", opener=fake_opener)
        chk(
            "call_service builds POST JSON request with csrf header cleanly",
            len(captured_reqs) == 1
            and captured_reqs[0].full_url == "http://127.0.0.1:1234/product.v1.ConversationService/ListConversations"
            and captured_reqs[0].get_header("X-antigravity-csrf-token") == "tok"
            and res_rpc == {"conversations": []},
        )
        chk(
            "expected_return_refs maps designer and design-reviewer roles cleanly",
            expected_return_refs("designer", "R11-G", None) == ["refs/heads/design/R11-G"]
            and expected_return_refs("design-reviewer", "R11-G", None) == ["refs/heads/design-verdict/R11-G"],
        )

        # 0b. Fail-closed checks when env vars & flags omitted
        saved_env = {k: os.environ.pop(k) for k in ("HPO_STATE_DIR", "HPO_AGY_CONFIG", "HPO_PLUGIN_ROOT", "PLUGIN_ROOT", "HPO_REPO_DIR", "HPO_REPO") if k in os.environ}
        try:
            missing_state_rc = 0
            try:
                main(["status"], rpc_fn=fake_rpc)
            except SystemExit as exc:
                missing_state_rc = 1 if "HPO_STATE_DIR" in str(exc) else 0
            chk("status refuses fail-closed when HPO_STATE_DIR unset", missing_state_rc == 1)

            missing_cfg_rc = 0
            try:
                require_cloud_config(None)
            except SystemExit as exc:
                missing_cfg_rc = 1 if "HPO_AGY_CONFIG" in str(exc) else 0
            chk("require_cloud_config refuses fail-closed when config env/flag unset", missing_cfg_rc == 1)

            missing_tok_rc = 0
            saved_ls = {k: os.environ.pop(k) for k in ("ANTIGRAVITY_LS_ADDRESS", "ANTIGRAVITY_CSRF_TOKEN") if k in os.environ}
            try:
                build_service_request("ListConversations", {})
            except SystemExit as exc:
                missing_tok_rc = 1 if "ANTIGRAVITY_CSRF_TOKEN" in str(exc) else 0
            finally:
                os.environ.update(saved_ls)
            chk("build_service_request refuses fail-closed when LS tokens unset", missing_tok_rc == 1)
        finally:
            os.environ.update(saved_env)

        # 1. Fail-closed before cloud_config.json exists
        prompt_path = tmp / "prompt.md"
        prompt_path.write_text("Review PR #4240 cleanly.\n", encoding="utf-8")
        try:
            main(["--config", str(cfg_path), "--state-dir", str(state_dir), "fire", "--role", "reviewer", "--topic", "rev-4240", "--pr", "4240", "--model", "opus", "--prompt-file", str(prompt_path)], rpc_fn=fake_rpc)
            chk("refuses fire without cloud_config", False)
        except SystemExit as exc:
            chk("refuses fire without cloud_config", "REFUSE" in str(exc))

        # 2. Local-only config must STILL fail closed
        cfg_path.write_text(json.dumps({"projectId": "p-local", "environmentId": ""}), encoding="utf-8")
        try:
            main(["--config", str(cfg_path), "--state-dir", str(state_dir), "fire", "--role", "reviewer", "--topic", "rev-4240", "--pr", "4240", "--model", "opus", "--prompt-file", str(prompt_path)], rpc_fn=fake_rpc)
            chk("refuses empty environmentId", False)
        except SystemExit as exc:
            chk("refuses empty environmentId", "REFUSE" in str(exc))

        # 3. discover --save ignores local-only session and saves cloud env-cloud-99
        out1 = io.StringIO()
        with contextlib.redirect_stdout(out1):
            rc1 = main(["--config", str(cfg_path), "discover", "--save"], rpc_fn=fake_rpc)
        chk("discover --save writes cloud config", rc1 == 0 and cfg_path.is_file(), out1.getvalue())
        chk("saved env-cloud-99", json.loads(cfg_path.read_text()).get("environmentId") == "env-cloud-99")

        # 4. fire -> CreateConversation with model mapping, ledger + tracking, status, archive
        out3 = io.StringIO()
        with contextlib.redirect_stdout(out3):
            rc3 = main(["--config", str(cfg_path), "--state-dir", str(state_dir), "fire", "--role", "fixer", "--topic", "r11-sample-topic", "--head", "a" * 40, "--model", "fable", "--prompt-file", str(prompt_path)], rpc_fn=fake_rpc)
        chk("fire succeeds", rc3 == 0 and "FIRED conv=cloud-seat-42" in out3.getvalue(), out3.getvalue())
        chk("CreateConversation passed pro + environmentId", any(m == "CreateConversation" and b["environmentId"] == "env-cloud-99" and b["model"] == "pro" for m, b in calls))
        chk("ledger updated", "cloud-fixer-r11-sample-topic" in (state_dir / "seat-ledger.md").read_text())

        out4 = io.StringIO()
        with contextlib.redirect_stdout(out4):
            rc4 = main(["--config", str(cfg_path), "--state-dir", str(state_dir), "status"], rpc_fn=fake_rpc)
        chk("status reads seat state", rc4 == 0 and "cloud-se" in out4.getvalue() and "RUN_STATE_IDLE" in out4.getvalue(), out4.getvalue())

        out5 = io.StringIO()
        with contextlib.redirect_stdout(out5):
            rc5 = main(["--config", str(cfg_path), "--state-dir", str(state_dir), "archive", "cloud-seat-42"], rpc_fn=fake_rpc)
        chk("archive marks archived=true", rc5 == 0 and json.loads((state_dir / "r11" / "agy-cloud-seats.json").read_text())[0]["archived"] is True)

        # 5. git-bus queue: init-queue, enqueue (and host-path refusal), queue-status against bare temp remote
        bare = tmp / "origin.git"
        work = tmp / "work"
        throwaway_git_init(bare, "--bare", "-q")
        throwaway_git_clone(bare, work, "-q")
        env = {k: v for k, v in os.environ.items() if k not in ("HPO_STATE_DIR", "HPO_AGY_CONFIG", "HPO_PLUGIN_ROOT", "PLUGIN_ROOT")}
        env["HPO_STATE_DIR"] = str(state_dir)

        r6 = subprocess.run([sys.executable, "-I", script, "--repo-dir", str(work), "--state-dir", str(state_dir), "init-queue"], env=env, capture_output=True, text=True)
        chk("init-queue creates dispatch/agy-cloud-queue", r6.returncode == 0 and "INIT dispatch/agy-cloud-queue" in r6.stdout, r6.stdout + r6.stderr)

        bad_prompt = tmp / "bad_prompt.md"
        bad_prompt.write_text("Leaks /" + "Users/someone/secret/path\n", encoding="utf-8")
        r_bad = subprocess.run([sys.executable, "-I", script, "--repo-dir", str(work), "--state-dir", str(state_dir), "enqueue", "--id", "job-bad", "--role", "reviewer", "--topic", "rev-1", "--pr", "1", "--model", "inherit", "--prompt-file", str(bad_prompt)], env=env, capture_output=True, text=True)
        chk("enqueue refuses host path leak", r_bad.returncode != 0 and "host path" in r_bad.stderr, r_bad.stderr)

        bad_gem = tmp / "bad_gem.md"
        bad_gem.write_text("Reads ~/" + "." + "gemini/" + "config/plugins/foo\n", encoding="utf-8")
        r_bad_gem = subprocess.run([sys.executable, "-I", script, "--repo-dir", str(work), "--state-dir", str(state_dir), "enqueue", "--id", "job-bad-gem", "--role", "reviewer", "--topic", "rev-2", "--pr", "2", "--model", "inherit", "--prompt-file", str(bad_gem)], env=env, capture_output=True, text=True)
        chk("enqueue refuses hidden config dir leak", r_bad_gem.returncode != 0 and "host path" in r_bad_gem.stderr, r_bad_gem.stderr)

        p_fix1 = build_cloud_prompt("Task A", "fixer", "t-one", None, "a" * 40, "tvofi/heatpump_optimizer", ["refs/heads/handoff/t-one"], model="pro")
        p_fix2 = build_cloud_prompt("Task B", "fixer", "t-two", None, "b" * 40, "tvofi/heatpump_optimizer", ["refs/heads/handoff/t-two"], model="pro")
        prefix = role_block("fixer")
        chk(
            "same-role prompt cache prefix byte-identical up to SEAT_MARKER",
            p_fix1.startswith(prefix) and p_fix2.startswith(prefix) and p_fix1[:len(prefix)] == p_fix2[:len(prefix)] and p_fix1[len(prefix):] != p_fix2[len(prefix):],
        )

        r7 = subprocess.run([sys.executable, "-I", script, "--repo-dir", str(work), "--state-dir", str(state_dir), "enqueue", "--id", "job-rev-4240", "--role", "reviewer", "--topic", "rev-4240", "--pr", "4240", "--head", "b" * 40, "--model", "inherit", "--prompt-file", str(prompt_path)], env=env, capture_output=True, text=True)
        chk("enqueue pushes manifest+prompt", r7.returncode == 0 and "ENQUEUED job=job-rev-4240" in r7.stdout, r7.stdout + r7.stderr)
        chk("ledger logs via=agy-cloud-queue", "via=agy-cloud-queue" in (state_dir / "seat-ledger.md").read_text())

        r8 = subprocess.run([sys.executable, "-I", script, "--repo-dir", str(work), "--state-dir", str(state_dir), "queue-status"], env=env, capture_output=True, text=True)
        chk("queue-status lists pending job-rev-4240", r8.returncode == 0 and "job-rev-4240" in r8.stdout and "state=pending" in r8.stdout, r8.stdout + r8.stderr)

        # 6. ci-runner role enqueue
        ci_prompt = tmp / "ci_prompt.md"
        ci_prompt.write_text("Run tests/coverage for PR #4271.\n", encoding="utf-8")
        r9 = subprocess.run([sys.executable, "-I", script, "--repo-dir", str(work), "--state-dir", str(state_dir), "enqueue", "--id", "ci-4271", "--role", "ci-runner", "--topic", "ci-4271", "--pr", "4271", "--head", "c" * 40, "--model", "flash", "--prompt-file", str(ci_prompt)], env=env, capture_output=True, text=True)
        chk("ci-runner enqueue succeeds with probe/ci-4271 ref", r9.returncode == 0 and "refs/heads/probe/ci-4271-" + "c" * 8 in r9.stdout, r9.stdout + r9.stderr)

        # 7. --payload with cloud_dispatch.render nested events[0].data.message.content + inline Bus nonce
        seat_dir = str(Path(__file__).resolve().parent)
        sys.path.insert(0, seat_dir)
        try:
            import cloud_dispatch
        finally:
            if seat_dir in sys.path:
                sys.path.remove(seat_dir)

        nonce_32 = "0123456789abcdef" * 2
        cd_payload = cloud_dispatch.render(
            "reviewer", "d" * 40, env_id="env-cloud-99", model="opus",
            repo="tvofi/heatpump_optimizer", pr="4299", nonce=nonce_32,
            brief="Verify nested payload parsing.\n",
        )
        cd_pay_file = tmp / "cd_payload.json"
        cd_pay_file.write_text(json.dumps(cd_payload), encoding="utf-8")
        loaded_txt, loaded_nonce = load_prompt_or_payload(None, cd_pay_file)
        chk(
            "load_prompt_or_payload extracts cloud_dispatch.render nested content and inline Bus nonce",
            "Verify nested payload parsing." in loaded_txt and loaded_nonce == nonce_32,
            f"nonce={loaded_nonce!r}",
        )
        r10 = subprocess.run(
            [sys.executable, "-I", script, "--repo-dir", str(work), "--state-dir", str(state_dir),
             "enqueue", "--id", "rev-4299-pay", "--role", "reviewer", "--topic", "rev-4299",
             "--pr", "4299", "--head", "d" * 40, "--model", "opus", "--payload", str(cd_pay_file), "--dry-run"],
            env=env, capture_output=True, text=True,
        )
        chk(
            "enqueue --payload --dry-run succeeds with probe/rev-4299-<nonce8>",
            r10.returncode == 0 and f"refs/heads/probe/rev-4299-{nonce_32[:8]}" in r10.stdout,
            r10.stdout + r10.stderr,
        )

        # Flat events[0].content + line-start bus-nonce fallback, and messages[0].text fallback
        flat_pay = tmp / "flat_payload.json"
        flat_nonce = "fedcba9876543210" * 2
        flat_pay.write_text(json.dumps({"events": [{"content": f"Flat prompt\nbus-nonce: {flat_nonce}\n"}]}), encoding="utf-8")
        flat_txt, got_flat_nonce = load_prompt_or_payload(None, flat_pay)
        chk("load_prompt_or_payload preserves flat content + bus-nonce line fallback", flat_txt.startswith("Flat prompt") and got_flat_nonce == flat_nonce)

        msg_pay = tmp / "msg_payload.json"
        msg_pay.write_text(json.dumps({"messages": [{"text": "Legacy msg prompt"}]}), encoding="utf-8")
        msg_txt, msg_nonce = load_prompt_or_payload(None, msg_pay)
        chk("load_prompt_or_payload preserves messages.text fallback", msg_txt == "Legacy msg prompt" and msg_nonce == "")

        # Negative controls: empty/malformed nested payload schemas refuse cleanly with REFUSE
        bad_payloads = [
            ("empty nested content", {"job_config": {"ccr": {"events": [{"data": {"message": {"content": ""}}}]}}}),
            ("non-dict event/data/message", {"job_config": {"ccr": {"events": ["bad", {"data": None}, {"data": {"message": "bad"}}]}}}),
            ("empty json object", {}),
            ("non-dict ccr", {"job_config": {"ccr": "bad"}}),
            ("non-list events/messages", {"events": "bad", "messages": "bad"}),
        ]
        for label, bad_obj in bad_payloads:
            bp = tmp / "bad_payload.json"
            bp.write_text(json.dumps(bad_obj), encoding="utf-8")
            r_bp = subprocess.run(
                [sys.executable, "-I", script, "--repo-dir", str(work), "--state-dir", str(state_dir),
                 "enqueue", "--id", "job-bad-pay", "--role", "fixer", "--topic", "t-bad",
                 "--model", "flash", "--payload", str(bp), "--dry-run"],
                env=env, capture_output=True, text=True,
            )
            chk(f"enqueue --payload refuses {label}", r_bp.returncode != 0 and "REFUSE no prompt text found in payload" in r_bp.stderr, r_bp.stderr)

        def refuse_exit(fn, *fn_args, **fn_kwargs):
            try:
                fn(*fn_args, **fn_kwargs)
            except SystemExit as exc:
                return str(exc.code)
            return ""

        chk("resolve_model refuses unknown model tier", "REFUSE unknown model tier" in refuse_exit(resolve_model, "bogus"))
        chk("expected_return_refs refuses reviewer without --pr", "REFUSE reviewer requires --pr" in refuse_exit(expected_return_refs, "reviewer", "t", None))
        chk(
            "expected_return_refs refuses ci-runner without --pr or 40-hex --head",
            "REFUSE ci-runner requires --pr and 40-hex --head" in refuse_exit(expected_return_refs, "ci-runner", "t", None, head="a" * 40)
            and "REFUSE ci-runner requires --pr and 40-hex --head" in refuse_exit(expected_return_refs, "ci-runner", "t", 1, head="short"),
        )
        chk("expected_return_refs refuses unknown role", "REFUSE unknown role" in refuse_exit(expected_return_refs, "bogus", "t", None))

        bad_fire_args = argparse.Namespace(
            config=cfg_path, model="flash", prompt_file=prompt_path, payload=None,
            role="fixer", topic="t-nocid", pr=None, head=None, dry_run=False, state_dir=state_dir,
        )
        chk(
            "cmd_fire refuses empty conversation.id",
            "REFUSE CreateConversation returned no conversation.id" in refuse_exit(cmd_fire, bad_fire_args, rpc_fn=lambda *a, **kw: {"conversation": {}}),
        )

        saved_env = {k: os.environ.get(k) for k in ("HPO_REPO", "HPO_REPO_DIR")}
        try:
            for k in saved_env:
                os.environ.pop(k, None)
            chk(
                "resolve_repo_dir refuses missing --repo-dir and beatd.tools",
                "REFUSE --repo-dir omitted" in refuse_exit(resolve_repo_dir, None, tmp / "no-state"),
            )
        finally:
            for k, v in saved_env.items():
                if v is not None:
                    os.environ[k] = v

        bad_id_args = argparse.Namespace(
            job_id="../bad", model="flash", prompt_file=prompt_path, payload=None,
            role="fixer", topic="t-badid", pr=None, head=None, config=cfg_path, dry_run=True, state_dir=state_dir,
        )
        chk("cmd_enqueue refuses invalid --id", "REFUSE invalid --id" in refuse_exit(cmd_enqueue, bad_id_args))

    print(f"agy_cloud_dispatch self-test: {passed + failures} checks, {failures} failed")
    return 1 if failures else 0


def main(argv: list[str] | None = None, *, rpc_fn: Callable = call_service) -> int:
    ap = argparse.ArgumentParser(description="Antigravity Cloud Seat Dispatcher via ConversationService + git-ref bus")
    ap.add_argument("--config", type=Path, default=None)
    ap.add_argument("--state-dir", type=Path, default=None)
    ap.add_argument("--repo-dir", type=Path, default=None)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")

    p_disc = sub.add_parser("discover")
    p_disc.add_argument("--save", action="store_true")
    p_disc.add_argument("--project-id", default="")
    p_disc.add_argument("--environment-id", default="")
    p_disc.add_argument("--repo", default=DEFAULT_REPO)

    p_fire = sub.add_parser("fire")
    p_fire.add_argument("--role", required=True, choices=ROLES)
    p_fire.add_argument("--topic", required=True)
    p_fire.add_argument("--model", required=True)
    p_fire.add_argument("--pr", type=int, default=None)
    p_fire.add_argument("--head", default=None)
    grp = p_fire.add_mutually_exclusive_group(required=True)
    grp.add_argument("--prompt-file", type=Path)
    grp.add_argument("--payload", type=Path)
    p_fire.add_argument("--dry-run", action="store_true")

    sub.add_parser("status")

    p_arch = sub.add_parser("archive")
    p_arch.add_argument("conversation_id")

    sub.add_parser("init-queue")

    p_enq = sub.add_parser("enqueue")
    p_enq.add_argument("--id", dest="job_id", required=True)
    p_enq.add_argument("--role", required=True, choices=ROLES)
    p_enq.add_argument("--topic", required=True)
    p_enq.add_argument("--model", required=True)
    p_enq.add_argument("--pr", type=int, default=None)
    p_enq.add_argument("--head", default=None)
    grp_q = p_enq.add_mutually_exclusive_group(required=True)
    grp_q.add_argument("--prompt-file", type=Path)
    grp_q.add_argument("--payload", type=Path)
    p_enq.add_argument("--dry-run", action="store_true")

    sub.add_parser("queue-status")

    args = ap.parse_args(argv)
    if args.self_test:
        return run_self_test()
    if args.cmd == "discover":
        return cmd_discover(args, rpc_fn=rpc_fn)
    if args.cmd == "fire":
        return cmd_fire(args, rpc_fn=rpc_fn)
    if args.cmd == "status":
        return cmd_status(args, rpc_fn=rpc_fn)
    if args.cmd == "archive":
        return cmd_archive(args, rpc_fn=rpc_fn)
    if args.cmd == "init-queue":
        return cmd_init_queue(args)
    if args.cmd == "enqueue":
        return cmd_enqueue(args)
    if args.cmd == "queue-status":
        return cmd_queue_status(args)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
