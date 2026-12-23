#!/usr/bin/env python3
"""Fail-closed admin merge for PRs cleared by a Cloud CI receipt and a merge verdict.

Only disables the configured GitHub branch ruleset (default 23698884, `main-protect-checks`)
after verifying ALL pre-conditions, and unconditionally restores `enforcement: active` in a
`finally:` block even if `gh pr merge` fails.

Usage:
  agy_cloud_admin_merge.py --pr N --head <40-hex> [--issues N ...] [--ruleset-id 23698884] [--dry-run]
  agy_cloud_admin_merge.py --self-test
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable

DEFAULT_REPO = os.environ.get("HPO_CLOUD_REPO", "tvofi/heatpump_optimizer")
DEFAULT_RULESET_ID = 23698884
HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
ROOT = Path(__file__).resolve().parents[3]


def _load(name: str, path: Path):
    """Import a sibling tool by path: the concept stays in its one owner, never copied."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_pw_mod = _load("proof_watch", ROOT / "tools" / "audit" / "seat" / "proof_watch.py")
VERDICT_HEAD_RE = _pw_mod.VERDICT_MERGE
# The code-owned reader (anchored CODEOWNERS lines, last match wins, refusing a glob) and the
# reading of an owner-account approval and its mandate (decision 0013) each have one owner, as does
# the policy set (policy_lint.mjs's arrays, through outside.py); all are imported.
_CODEOWNED = _load("dependabot_merge", ROOT / "tools" / "pr" / "dependabot_merge.py").owned
_GATE = _load("budget_raise_gate", ROOT / "tools" / "policy" / "budget_raise_gate.py")
_POLICY = _load("outside", ROOT / "tools" / "pr" / "outside.py").policy_patterns()
MUTABLE_RULESET_KEYS = ("name", "target", "enforcement", "conditions", "rules", "bypass_actors")
PAGE = 100
FILES_API_CAP = 3000  # GitHub's pulls/<n>/files lists at most this many; a list that long is not known complete


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def require_state_dir(state_dir: Path | None) -> Path:
    if state_dir is not None:
        return state_dir.resolve()
    raw = os.environ.get("HPO_STATE_DIR", "").strip()
    if raw:
        return Path(raw).resolve()
    raise SystemExit("agy_cloud_admin_merge: REFUSE --state-dir or HPO_STATE_DIR must be set")


def resolve_repo_dir(repo_dir: Path | None, state_dir: Path) -> Path:
    if repo_dir is not None:
        return repo_dir.resolve()
    env_repo = (os.environ.get("HPO_REPO_DIR") or os.environ.get("HPO_REPO") or "").strip()
    if env_repo and Path(env_repo).exists():
        return Path(env_repo).resolve()
    beat_tools = state_dir / "beatd" / "beatd.tools"
    if beat_tools.is_file():
        cand = Path(beat_tools.read_text(encoding="utf-8").strip())
        if cand.exists():
            return cand.resolve()
    raise SystemExit(f"agy_cloud_admin_merge: REFUSE --repo-dir omitted and {beat_tools} missing")


def default_run(argv: list[str], cwd: Path | None = None, stdin: str | None = None) -> tuple[int, str, str]:
    p = subprocess.run(argv, cwd=str(cwd) if cwd else None, input=stdin, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def fetch_main(repo_dir: Path, run_fn: Callable = default_run) -> None:
    """Move origin/main to GitHub's tip, or refuse: the carry, classify and CODEOWNERS readers
    all judge against origin/main, and a stale one hides an owner main has since named."""
    rc, _, err = run_fn(["git", "-C", str(repo_dir), "fetch", "-q", "--no-tags", "origin",
                         "+refs/heads/main:refs/remotes/origin/main"])
    if rc != 0:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE could not fetch main: {err.strip()}")


def approver_allowlist(repo_dir: Path) -> "tuple[set[str], int]":
    allow = _pw_mod.verdict_allowlist(repo_dir / "tools" / "pr" / "app_approve.sh")
    if allow is None:
        raise SystemExit("agy_cloud_admin_merge: REFUSE could not read the approver App allowlist off tools/pr/app_approve.sh (fail closed)")
    return allow


def verify_app_verdict(repo_dir: Path, repo: str, pr: int, reviewed: str, run_fn: Callable = default_run) -> None:
    """Refuse unless the approver App's NEWEST `Fix review:` comment on <pr> is
    `Fix review: merge <reviewed>`. The verdict ref's commit metadata authenticates
    nobody (#4596); the App's comment is the record of a seat other than the author.
    Identity, filter and grammar are app_approve.sh's, read through proof_watch."""
    allow = approver_allowlist(repo_dir)
    rc, raw, err = run_fn(["gh", "api", "--paginate", f"repos/{repo}/issues/{pr}/comments?per_page={PAGE}"])
    if rc != 0:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE could not read the comments on #{pr}: {err.strip()}")
    c = _pw_mod.newest_app_verdict(_pw_mod._json_docs(raw), allow)
    if c is None:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE no 'Fix review:' verdict on #{pr} from the approver App; the verdict ref alone authenticates nobody")
    first = (c.get("body") or "").split("\n", 1)[0].strip()
    if _pw_mod.parse_verdict(first) != ("merge", reviewed):
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE the approver App's newest verdict on #{pr} is {first[:120]!r}, not 'Fix review: merge {reviewed}'")


def verify_verdict(repo_dir: Path, repo: str, pr: int, head: str, run_fn: Callable = default_run) -> str:
    """Verify origin refs/heads/verdict/<pr> carries a merge verdict valid for `head`,
    posted by the approver App at the same reviewed head."""
    ref = f"refs/heads/verdict/{pr}"
    rc, out, err = run_fn(["git", "-C", str(repo_dir), "ls-remote", "origin", ref])
    if rc != 0 or not out.strip():
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE missing verdict ref {ref} on origin ({err.strip()})")
    tip = out.strip().split()[0]
    rc_f, _, err_f = run_fn(["git", "-C", str(repo_dir), "fetch", "-q", "--no-tags", "origin", ref])
    if rc_f != 0:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE could not fetch {ref}: {err_f.strip()}")
    rc_s, vtext, err_s = run_fn(["git", "-C", str(repo_dir), "show", f"{tip}:VERDICT.md"])
    if rc_s != 0 or not vtext.strip():
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE unreadable {tip}:VERDICT.md ({err_s.strip()})")
    first = vtext.splitlines()[0]
    m = VERDICT_HEAD_RE.match(first)
    if not m:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE verdict/PR does not record a merge verdict at a 40-hex head: {first!r}")
    reviewed = m.group(1).lower()
    verify_app_verdict(repo_dir, repo, pr, reviewed, run_fn=run_fn)
    if reviewed == head:
        return reviewed
    rc_c, out_c, err_c = run_fn(
        [sys.executable, "-I", str(repo_dir / "tools" / "audit" / "seat" / "review_carry.py"), reviewed, head, "--main", "origin/main"],
        cwd=repo_dir,
    )
    if rc_c != 0:
        raise SystemExit(
            f"agy_cloud_admin_merge: REFUSE verdict head {reviewed[:8]} does not carry to {head[:8]}: {(out_c + err_c).strip()}"
        )
    return reviewed


def _pages(repo: str, path: str, what: str, run_fn: Callable) -> list[dict]:
    out: list[dict] = []
    page = 1
    while True:
        rc, raw, err = run_fn(["gh", "api", f"repos/{repo}/{path}{'&' if '?' in path else '?'}per_page={PAGE}&page={page}"])
        if rc != 0:
            raise SystemExit(f"agy_cloud_admin_merge: REFUSE could not read {what}: {err.strip()}")
        got = json.loads(raw)
        out.extend(got)
        if len(got) < PAGE:
            return out
        page += 1


def _mandate_read(repo: str, cid: int, run_fn: Callable) -> "tuple[dict | None, list[dict]]":
    """budget_raise_gate._mandate's reads through `run_fn`: the cited comment (None on GitHub's 404)
    and the record issues' comments since it was written, where a revocation would be."""
    rc, raw, err = run_fn(["gh", "api", f"repos/{repo}/issues/comments/{cid}"])
    if rc != 0:
        if "HTTP 404" in err:
            return None, []
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE could not read mandate {cid}: {err.strip()}")
    comment = json.loads(raw)
    return comment, [c for n in _GATE.RECORD_ISSUES
                     for c in _pages(repo, f"issues/{n}/comments?since={comment.get('created_at')}",
                                     f"the mandate thread on #{n}", run_fn)]


def owner_approval(repo: str, reviews: list[dict], head: str, paths: list[str], run_fn: Callable) -> "tuple[bool, str]":
    """(approved, why) by budget_raise_gate.approval, the one reading of the owner's account: an
    approval an agent declares counts only under one mandate, here in force NOW (the merge, not the
    review) and scoped `all` where a policy path changes, `code-owned` or `all` elsewhere."""
    policy = any(rx.search(p) for rx in _POLICY for p in paths)
    covers, what = ((_GATE.MANDATE_COVERS_POLICY, "policy merging") if policy
                    else (_GATE.MANDATE_COVERS_CODE_OWNED, "an owner approval outside policy"))
    now = datetime.datetime.now(datetime.timezone.utc)

    def at_merge(_review, cid, comment, thread):
        return _GATE.mandate_state(cid, comment, thread, now, now.strftime("%Y-%m-%dT%H:%M:%SZ"), "merge", covers, what)

    return _GATE.approval(reviews, head, lambda cid: _mandate_read(repo, cid, run_fn), at_merge)


def check_reviews(repo: str, pr: int, head: str, repo_dir: Path, run_fn: Callable = default_run) -> dict:
    """The ruleset's review rules, read from GitHub, because disabling the ruleset lifts them too
    (D11-k2-7). Refuses unless `owner_approval` or the approver App's latest decisive review approves
    `head`, no reviewer's latest is CHANGES_REQUESTED, and -- when a changed path (or a rename's source) is code-owned at
    origin/main -- `owner_approval` does. The owner's own reviews and those an agent declares under
    the same account are two reviewers: an agent's approval never supersedes the owner's change request,
    and the owner's own review supersedes the agent's. GitHub refuses an author's approval of their own PR,
    so the author needs no exclusion here.
    GitHub counts an approval only from an account with write access, and anyone may review a public
    repository: the two pinned identities are the only ones counted. An outsider's change request
    still refuses, which is stricter than GitHub. Not enforced: the ruleset's
    `require_extra_approval_for_unattributed_changes`."""
    allow = approver_allowlist(repo_dir)
    latest: dict = {}
    reviews = _pages(repo, f"pulls/{pr}/reviews", f"reviews of #{pr}", run_fn)
    for r in reviews:
        if r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            u = r.get("user") or {}
            agent = _GATE._is_owner(u) and bool(_GATE.AGENT_DECLARED.search(r.get("body") or ""))
            if not agent:
                latest.pop((u.get("login"), u.get("id"), True), None)
            latest[(u.get("login"), u.get("id"), agent)] = r
    changes = sorted(str(k[0]) for k, r in latest.items() if r.get("state") == "CHANGES_REQUESTED")
    if changes:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE PR #{pr} has a latest review CHANGES_REQUESTED by {', '.join(changes)}")
    files = _pages(repo, f"pulls/{pr}/files", f"files of #{pr}", run_fn)
    if len(files) >= FILES_API_CAP:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE could not read files of #{pr}: {len(files)} is GitHub's cap, not a complete list")
    paths = sorted({p for f in files for p in (f.get("filename"), f.get("previous_filename")) if p})
    rc, co, err = run_fn(["git", "-C", str(repo_dir), "show", "origin/main:.github/CODEOWNERS"])
    if rc != 0:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE unreadable origin/main:.github/CODEOWNERS ({err.strip()})")
    try:
        owned = _CODEOWNED(co, paths)
    except ValueError as exc:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE CODEOWNERS unreadable by the code-owned reader: {exc}")
    counted = [r["user"]["login"] for r in latest.values() if r.get("state") == "APPROVED"
               and (r.get("commit_id") or "").lower() == head and _pw_mod.is_approver_app(r.get("user"), allow)]
    owner_ok, why = owner_approval(repo, reviews, head, paths, run_fn)
    if not (counted or owner_ok):
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE PR #{pr} has no approving review by the owner or the approver App at {head[:8]}: {why}")
    if owned and not owner_ok:
        raise SystemExit(
            f"agy_cloud_admin_merge: REFUSE PR #{pr} changes code-owned path(s) {', '.join(owned)} "
            f"with no approval by the owner at {head[:8]}: {why}"
        )
    return {"approvals_at_head": sorted(counted + [_GATE.OWNER_LOGIN] * owner_ok),
            "owner_approval": why if owner_ok else None, "code_owned": owned}


def ruleset_put_payload(rs: dict, enforcement: str) -> dict:
    payload = {k: rs[k] for k in MUTABLE_RULESET_KEYS if k in rs}
    payload["enforcement"] = enforcement
    return payload


def classify_ciproxy_merge(repo_dir: Path, repo: str, pr: int, head: str,
                           run_fn: Callable = default_run) -> dict:
    """Delegate all receipt/check readiness exclusively to merge_train.py classify --stage merge --ciproxy-lane --json."""
    rc, out, err = run_fn(
        [sys.executable, "-I", str(repo_dir / "tools" / "audit" / "seat" / "merge_train.py"),
         "classify", head, "--repo", repo, "--pr", str(pr), "--stage", "merge", "--ciproxy-lane", "--json"],
        cwd=repo_dir,
    )
    try:
        verdict = json.loads(out)
    except ValueError as exc:
        raise SystemExit(
            f"agy_cloud_admin_merge: REFUSE unreadable classify JSON (rc {rc}): {(out + err).strip()[:200]}"
        ) from exc
    if not isinstance(verdict, dict) or verdict.get("schema") != 1:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE unexpected classify JSON schema: {verdict!r}")
    if rc != 0 or verdict.get("exit_code") != 0 or verdict.get("answer") != "ready":
        raise SystemExit(
            f"agy_cloud_admin_merge: REFUSE classify rejected #{pr}@{head[:8]} "
            f"(rc={rc} cause={verdict.get('cause')} ci_source={verdict.get('ci_source')})"
        )
    ci_source = verdict.get("ci_source")
    if ci_source != "ciproxy":
        raise SystemExit(
            f"agy_cloud_admin_merge: REFUSE ci_source={ci_source!r} requires no ruleset toggle; use tools/audit/seat/merge_pr.sh"
        )
    return verdict


def run_admin_merge(
    repo: str,
    pr: int,
    head: str,
    ruleset_id: int,
    issues: list[str],
    repo_dir: Path,
    state_dir: Path,
    dry_run: bool = False,
    run_fn: Callable = default_run,
) -> dict:
    head = head.lower()
    if not HEX40_RE.match(head):
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE --head must be 40 lowercase hex chars, got {head!r}")

    # 1. Inspect PR on GitHub (no statusCheckRollup: merge_train.py owns REST check-runs)
    rc_pr, pr_raw, err_pr = run_fn([
        "gh", "pr", "view", str(pr), "--repo", repo,
        "--json", "number,title,body,headRefOid,state,isDraft,mergeStateStatus",
    ])
    if rc_pr != 0:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE gh pr view #{pr} failed: {err_pr.strip()}")
    prd = json.loads(pr_raw)
    if prd.get("state") != "OPEN":
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE PR #{pr} is state={prd.get('state')!r}, not OPEN")
    if (prd.get("headRefOid") or "").lower() != head:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE live PR #{pr} head {prd.get('headRefOid')} != {head}")
    if prd.get("mergeStateStatus") == "DIRTY":
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE PR #{pr} has mergeStateStatus=DIRTY (merge conflicts)")

    # 2. Verify verdict, App comment and CI readiness BEFORE touching any ruleset
    fetch_main(repo_dir, run_fn=run_fn)
    reviewed_head = verify_verdict(repo_dir, repo, pr, head, run_fn=run_fn)
    verdict = classify_ciproxy_merge(repo_dir, repo, pr, head, run_fn=run_fn)

    # 3. Preflight on PR title
    title = prd.get("title") or ""
    rc_pf, out_pf, err_pf = run_fn(
        ["bash", str(repo_dir / "tools" / "pr" / "preflight.sh"), *issues],
        cwd=repo_dir,
        stdin=title + "\n",
    )
    pf_txt = out_pf + err_pf
    if rc_pf != 0 or "REFUSE" in pf_txt or "clean" not in pf_txt:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE preflight.sh rejected title: {pf_txt.strip()}")

    # 4. Read ruleset
    rc_rs, rs_raw, err_rs = run_fn(["gh", "api", f"repos/{repo}/rulesets/{ruleset_id}"])
    if rc_rs != 0:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE could not read ruleset {ruleset_id}: {err_rs.strip()}")
    rs = json.loads(rs_raw)
    orig_enforcement = rs.get("enforcement") or "active"

    # 5. The ruleset's review rules, last: a mandate is judged at the merge, not minutes before it
    reviews = check_reviews(repo, pr, head, repo_dir, run_fn=run_fn)

    summary = {
        "pr": pr,
        "head": head,
        "reviewed_head": reviewed_head,
        "ci_source": verdict.get("ci_source"),
        "receipt_ref": verdict.get("receipt_ref"),
        "receipt_head": verdict.get("receipt_head"),
        "carried_from": verdict.get("carried_from"),
        "approvals_at_head": reviews["approvals_at_head"],
        "owner_approval": reviews["owner_approval"],
        "code_owned": reviews["code_owned"],
        "ruleset_id": ruleset_id,
        "orig_enforcement": orig_enforcement,
    }
    if dry_run:
        print(json.dumps({"dry_run": True, **summary}, indent=2))
        return summary

    # 6. Atomic toggle -> ready -> merge -> unconditional restore
    disabled_payload = json.dumps(ruleset_put_payload(rs, "disabled"))
    restore_payload = json.dumps(ruleset_put_payload(rs, orig_enforcement))

    if orig_enforcement != "disabled":
        rc_dis, _, err_dis = run_fn(
            ["gh", "api", "-X", "PUT", f"repos/{repo}/rulesets/{ruleset_id}", "--input", "-"],
            stdin=disabled_payload,
        )
        if rc_dis != 0:
            raise SystemExit(f"agy_cloud_admin_merge: REFUSE disabling ruleset {ruleset_id} failed: {err_dis.strip()}")

    merge_err: str | None = None
    try:
        if prd.get("isDraft"):
            rc_rdy, _, err_rdy = run_fn(["gh", "pr", "ready", str(pr), "--repo", repo])
            if rc_rdy != 0:
                raise RuntimeError(f"gh pr ready #{pr} failed: {err_rdy.strip()}")
        rc_m, out_m, err_m = run_fn([
            "gh", "pr", "merge", str(pr), "--repo", repo, "--merge", "--match-head-commit", head,
        ])
        if rc_m != 0:
            raise RuntimeError(f"gh pr merge #{pr} failed: {(out_m + err_m).strip()}")
    except Exception as exc:
        merge_err = str(exc)
    finally:
        if orig_enforcement != "disabled":
            rc_res, _, err_res = run_fn(
                ["gh", "api", "-X", "PUT", f"repos/{repo}/rulesets/{ruleset_id}", "--input", "-"],
                stdin=restore_payload,
            )
            if rc_res != 0:
                print(
                    f"CRITICAL: FAILED TO RESTORE RULESET {ruleset_id} TO {orig_enforcement!r}: {err_res.strip()}",
                    file=sys.stderr,
                )
            rc_chk, chk_raw, _ = run_fn(["gh", "api", f"repos/{repo}/rulesets/{ruleset_id}"])
            if rc_chk != 0 or json.loads(chk_raw).get("enforcement") != orig_enforcement:
                print(f"CRITICAL: ruleset {ruleset_id} verification after restore failed!", file=sys.stderr)

    if merge_err is not None:
        raise SystemExit(f"agy_cloud_admin_merge: ABORTED (ruleset restored to {orig_enforcement}): {merge_err}")

    # 7. Ledger + postmerge
    ledger = state_dir / "seat-ledger.md"
    if ledger.parent.exists():
        with ledger.open("a", encoding="utf-8") as fp:
            fp.write(
                f"MERGED {utc_now()} #{pr} {head[:10]} via=agy-cloud-admin-merge "
                f"(ruleset={ruleset_id} receipt={verdict.get('receipt_ref') or f'probe/ci-{pr}-{head[:8]}'})\n"
            )
    rc_pm, out_pm, err_pm = run_fn([
        sys.executable, "-I", str(repo_dir / "tools" / "audit" / "seat" / "postmerge.py"),
        str(pr), "--repo", repo, "--queue-state", str(state_dir),
    ], cwd=repo_dir)
    print(f"MERGED #{pr} @ {head[:8]} (ruleset {ruleset_id} restored to {orig_enforcement})")
    if out_pm or err_pm:
        print((out_pm + err_pm).strip())
    if rc_pm != 0:
        print(f"OWED postmerge: postmerge.py exited {rc_pm}", file=sys.stderr)
    return summary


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

    print("=== agy_cloud_admin_merge.py --self-test ===")
    head = "a" * 40
    owner = {"login": "tvofi", "id": 70032254, "type": "User"}
    approver = {"login": "hpo-approver[bot]", "id": 330097732, "type": "Bot"}
    human = {"login": "outsider", "id": 2, "type": "User"}
    rs_obj = {
        "id": 23698884,
        "name": "main-protect-checks",
        "target": "branch",
        "enforcement": "active",
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "rules": [],
        "bypass_actors": [],
    }
    good_json = {
        "schema": 1, "pr": 4271, "asked": head, "live": head, "stage": "merge",
        "word": "GREEN", "answer": "ready", "cause": "none", "exit_code": 0,
        "ci_source": "ciproxy", "receipt_ref": f"refs/heads/probe/ci-4271-{head[:8]}",
        "receipt_head": head, "carried_from": None, "waits": [], "reds": {},
        "gating_set": "ruleset", "notes": [],
    }
    carried_json = {
        **good_json, "receipt_ref": "refs/heads/probe/ci-4271-cccccccc",
        "receipt_head": "c" * 40, "carried_from": "c" * 40,
    }
    approve_sh = 'VERDICT_AUTHORS="hpo-approver[bot]"\nVERDICT_AUTHOR_ID=330097732\n'

    def app_comment(first: str, at: str = "2026-12-01T00:00:00Z", cid: int = 10, user: dict | None = None) -> dict:
        return {"id": cid, "created_at": at, "user": dict(user or approver), "body": f"{first}\n\nbody"}

    def world(**over) -> dict:
        w = {
            "state": "OPEN", "headRefOid": head, "isDraft": True, "merge_state": "BLOCKED",
            "has_verdict": True,
            "verdict_text": f"Fix review: merge {head}\nbus-nonce: {'f' * 32}\n",
            "comments": [app_comment(f"Fix review: merge {head}")],
            "classify_rc": 0, "classify_json": good_json, "classify_raw": None,
            "reviews": [{"user": approver, "state": "APPROVED", "commit_id": head}],
            "files": [{"filename": "tools/audit/seat/example.py"}],
            "codeowners": "/CLAUDE.md @tvofi\n/tools/policy/ @tvofi\n/dev/governance/roles/ @tvofi\n/dev/governance/roles/COMMON.md\n",
            "mandates": {}, "thread": [],
            "carry_rc": 0,
            "fail": set(), "fail_merge": False, "fail_preflight": False,
            "calls": [], "ruleset_puts": [], "merges": 0,
        }
        w.update(over)
        return w

    def _slice_page(items: list, cmd: str) -> list:
        m_pp = re.search(r"per_page=(\d+)", cmd)
        m_pg = re.search(r"(?:^|[?&])page=(\d+)", cmd)
        pp = int(m_pp.group(1)) if m_pp else 100
        pg = int(m_pg.group(1)) if m_pg else 1
        return items[(pg - 1) * pp: pg * pp]

    def make_runner(state: dict):
        def runner(argv: list[str], cwd=None, stdin=None):
            state["calls"].append((argv, stdin))
            cmd = " ".join(argv)
            fail = state["fail"]
            if argv[:3] == ["gh", "pr", "view"]:
                if "statusCheckRollup" in cmd:
                    return 1, "", "statusCheckRollup must not be requested"
                if "pr_view" in fail:
                    return 1, "", "simulated gh failure"
                return 0, json.dumps({
                    "number": 4271,
                    "title": "Fix ai setup assistant",
                    "body": "",
                    "headRefOid": state["headRefOid"],
                    "state": state["state"],
                    "isDraft": state["isDraft"],
                    "mergeStateStatus": state["merge_state"],
                }), ""
            if "ls-remote" in argv and "refs/heads/verdict/4271" in argv:
                return (0, f"{'b'*40}\trefs/heads/verdict/4271\n", "") if state["has_verdict"] else (0, "", "")
            if "fetch" in argv and any("refs/heads/main" in a for a in argv):
                return (1, "", "simulated fetch failure") if "fetch_main" in fail else (0, "", "")
            if "fetch" in argv:
                if "fetch_verdict" in fail and "refs/heads/verdict/4271" in argv:
                    return 1, "", "simulated fetch failure"
                return 0, "", ""
            if "show" in argv and any(":VERDICT.md" in a for a in argv):
                return (1, "", "no such path") if "show_verdict" in fail else (0, state["verdict_text"], "")
            if "show" in argv and any(a.endswith(":.github/CODEOWNERS") for a in argv):
                return (1, "", "no such path") if "codeowners" in fail else (0, state["codeowners"], "")
            if any("review_carry.py" in a for a in argv):
                return (state["carry_rc"], "carry", "") if state["carry_rc"] == 0 else (state["carry_rc"], "", "no carry")
            if argv[:2] == ["gh", "api"] and "issues/4271/comments" in cmd:
                state["comments_read"] = argv[-1]
                if "comments" in fail:
                    return 1, "", "HTTP 502"
                return 0, json.dumps(state["comments"]), ""
            if argv[:2] == ["gh", "api"] and "/issues/comments/" in cmd:
                cid = int(cmd.rsplit("/", 1)[1])
                if "mandate" in fail:
                    return 1, "", "HTTP 502"
                return (0, json.dumps(state["mandates"][cid]), "") if cid in state["mandates"] else (1, "", "gh: Not Found (HTTP 404)")
            if argv[:2] == ["gh", "api"] and re.search(r"/issues/(201|3394)/comments", cmd):
                if "thread" in fail:
                    return 1, "", "HTTP 502"
                return 0, json.dumps(_slice_page(state["thread"] if "/3394/" in cmd else [], cmd)), ""
            if any("merge_train.py" in a for a in argv):
                state["classify_argv"] = argv
                raw = state["classify_raw"] if state["classify_raw"] is not None else json.dumps(state["classify_json"])
                return state["classify_rc"], raw, ""
            if any("preflight.sh" in a for a in argv):
                if state["fail_preflight"]:
                    return 1, "REFUSE bad title\n", ""
                return 0, "  clean    no refusal\n", ""
            if argv[:2] == ["gh", "api"] and "/pulls/4271/reviews" in cmd:
                if "reviews" in fail:
                    return 1, "", "simulated reviews failure"
                return 0, json.dumps(_slice_page(state["reviews"], cmd)), ""
            if argv[:2] == ["gh", "api"] and "/pulls/4271/files" in cmd:
                if "files" in fail:
                    return 1, "", "simulated files failure"
                return 0, json.dumps(_slice_page(state["files"], cmd)), ""
            if argv[:4] == ["gh", "api", "-X", "PUT"]:
                body = json.loads(stdin)
                if "ruleset_put" in fail and body["enforcement"] == "disabled":
                    return 1, "", "simulated PUT failure"
                state["ruleset_puts"].append(body["enforcement"])
                rs_obj["enforcement"] = body["enforcement"]
                return 0, json.dumps(rs_obj), ""
            if argv[:2] == ["gh", "api"] and "rulesets/23698884" in cmd:
                return (1, "", "simulated 403") if "ruleset_read" in fail else (0, json.dumps(rs_obj), "")
            if argv[:3] == ["gh", "pr", "ready"]:
                return 0, "", ""
            if argv[:3] == ["gh", "pr", "merge"]:
                if state["fail_merge"]:
                    return 1, "", "simulated merge fail"
                state["merges"] += 1
                return 0, "merged", ""
            if any("postmerge.py" in a for a in argv):
                return 0, "postmerge: ok", ""
            return 1, "", f"unexpected cmd: {argv}"
        return runner

    saved_env = {k: os.environ.pop(k, None) for k in ("HPO_STATE_DIR", "HPO_REPO_DIR", "HPO_REPO")}
    try:
        refused_missing_state = False
        try:
            require_state_dir(None)
        except SystemExit as e:
            refused_missing_state = "HPO_STATE_DIR" in str(e)
        chk("require_state_dir refuses fail-closed when unset", refused_missing_state)
        with tempfile.TemporaryDirectory() as td0:
            refused_repo = False
            try:
                resolve_repo_dir(None, Path(td0))
            except SystemExit as e:
                refused_repo = "REFUSE --repo-dir omitted" in str(e)
            chk("resolve_repo_dir refuses fail-closed with no repo source", refused_repo)
    finally:
        for k, v in saved_env.items():
            if v is not None:
                os.environ[k] = v

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        repo_dir = tmp / "repo"
        (repo_dir / "tools" / "pr").mkdir(parents=True)
        (repo_dir / "tools" / "audit" / "seat").mkdir(parents=True)
        (repo_dir / "tools" / "pr" / "app_approve.sh").write_text(approve_sh, encoding="utf-8")
        state_dir = tmp / "state"
        state_dir.mkdir(parents=True)
        (state_dir / "seat-ledger.md").write_text("", encoding="utf-8")
        chk("require_state_dir returns explicit path", require_state_dir(state_dir) == state_dir.resolve())

        chk("legacy receipt helpers deleted (dr-9)",
            not any(hasattr(sys.modules[__name__], nm) for nm in ("AGGREGATE_CHECKS", "parse_ci_receipt", "verify_receipt", "check_gh_ci_coverage")))

        def drive(w: dict, head_arg: str = head, repo_arg: str = DEFAULT_REPO) -> "tuple[dict | None, str | None]":
            rs_obj["enforcement"] = "active"
            try:
                summ = run_admin_merge(repo_arg, 4271, head_arg, 23698884, [], repo_dir, state_dir, run_fn=make_runner(w))
                return summ, None
            except SystemExit as e:
                return None, str(e)

        def refuses(label: str, w: dict, needle: str, head_arg: str = head, repo_arg: str = DEFAULT_REPO) -> None:
            _, out = drive(w, head_arg, repo_arg)
            chk(f"refuse {label} without disabling the ruleset or merging",
                out is not None and needle in out and "disabled" not in w["ruleset_puts"] and w["merges"] == 0,
                f"(out={out!r} puts={w['ruleset_puts']} merges={w['merges']})")

        # One arm per refusal before the ruleset is disabled (D11-k3-8: each line's own control).
        refuses("--head not 40-hex", world(), "--head must be 40", head_arg="A" * 39)
        refuses("gh pr view failure", world(fail={"pr_view"}), "gh pr view #4271 failed")
        refuses("PR not OPEN", world(state="CLOSED"), "not OPEN")
        refuses("live head differs from --head", world(headRefOid="d" * 40), "live PR #4271 head")
        refuses("DIRTY merge state", world(merge_state="DIRTY"), "mergeStateStatus=DIRTY")
        refuses("missing verdict ref", world(has_verdict=False), "missing verdict ref")
        refuses("unfetchable verdict ref", world(fail={"fetch_verdict"}), "could not fetch refs/heads/verdict/")
        refuses("unreadable VERDICT.md", world(fail={"show_verdict"}), ":VERDICT.md")
        refuses("verdict carry failure", world(verdict_text=f"Fix review: merge {'e' * 40}\n",
                                                comments=[app_comment(f"Fix review: merge {'e' * 40}")],
                                                carry_rc=1), "does not carry")

        # 1c. Fail-closed on non-merge / quoted-merge / legacy Merge review verdicts
        bad_verdicts = [
            ("blocked quoting merge on line 2", f"Fix review: blocked {head} harness: quoted\nFix review: merge {head}\n"),
            ("Merge review: blocked", f"Merge review: blocked {head}\n"),
            ("Merge review: approve", f"Merge review: approve {head}\n"),
            ("Fix review: blocked single-line", f"Fix review: blocked {head} harness: bad\n"),
            ("leading blank line before merge", f"\nFix review: merge {head}\n"),
            ("trailing token after 40-hex head", f"Fix review: merge {head} extra\n"),
        ]
        for label, vtext in bad_verdicts:
            refuses(f"verdict ({label})", world(verdict_text=vtext), "REFUSE")

        # #4596: verdict ref alone authenticates nobody; require approver App's newest Fix review: comment.
        refuses("ref-only verdict with no App comment", world(comments=[]), "no 'Fix review:' verdict")
        refuses("impostor login with wrong user id",
                world(comments=[app_comment(f"Fix review: merge {head}", user={**approver, "id": 1})]), "no 'Fix review:' verdict")
        refuses("impostor login with User type",
                world(comments=[app_comment(f"Fix review: merge {head}", user={**approver, "type": "User"})]), "no 'Fix review:' verdict")
        refuses("App verdict is for a different head",
                world(comments=[app_comment(f"Fix review: merge {'e' * 40}")]), "not 'Fix review: merge")
        refuses("App's newer verdict blocks the merge",
                world(comments=[app_comment(f"Fix review: merge {head}", cid=1),
                                app_comment(f"Fix review: blocked {head} harness: bad", at="2026-12-02T00:00:00Z", cid=2)]),
                "not 'Fix review: merge")
        refuses("unreadable comments", world(fail={"comments"}), "could not read the comments", repo_arg="o/r")
        st_fc = world(fail={"comments"})
        drive(st_fc, repo_arg="o/r")
        chk("comments read off the named repository's pull request",
            st_fc.get("comments_read") == "repos/o/r/issues/4271/comments?per_page=100",
            str(st_fc.get("comments_read")))
        (repo_dir / "tools" / "pr" / "app_approve.sh").write_text("# no allowlist\n", encoding="utf-8")
        refuses("unreadable approver allowlist", world(), "allowlist")
        (repo_dir / "tools" / "pr" / "app_approve.sh").write_text(approve_sh, encoding="utf-8")

        # 1. Fail-closed on classify non-zero / malformed / non-ciproxy
        refuses("unreadable classify JSON", world(classify_raw="not-json"), "unreadable classify JSON")
        refuses("unexpected classify schema", world(classify_json={"schema": 2}), "unexpected classify JSON schema")
        for label, crc, cjson in (
            ("missing/pending", 3, {**good_json, "word": "WAIT", "answer": "pending", "cause": "checks", "exit_code": 3, "ci_source": "none", "receipt_ref": None}),
            ("invalid/unsigned/P843/P844", 1, {**good_json, "word": "RED", "answer": "not-ready", "cause": "red-introduced", "exit_code": 1, "ci_source": "ciproxy"}),
            ("github-only refuses unnecessary toggle", 0, {**good_json, "ci_source": "github", "receipt_ref": None, "receipt_head": None}),
            ("both refuses unnecessary toggle", 0, {**good_json, "ci_source": "both"}),
        ):
            needle = "merge_pr.sh" if cjson.get("ci_source") in ("github", "both") else "classify rejected"
            refuses(f"classify ({label})", world(classify_rc=crc, classify_json=cjson), needle)

        # D11-k2-7 / #4645: the toggle stands in for the required check only, never the review rules.
        refuses("no approving review at all", world(reviews=[]), "no approving review")
        refuses("approval only at an older commit",
                world(reviews=[{"user": approver, "state": "APPROVED", "commit_id": "e" * 40}]), "no approving review")
        refuses("a reviewer's latest review requests changes",
                world(reviews=[{"user": approver, "state": "APPROVED", "commit_id": head},
                               {"user": owner, "state": "CHANGES_REQUESTED", "commit_id": head}]), "CHANGES_REQUESTED by tvofi")
        refuses("approval superseded by the same reviewer's change request",
                world(reviews=[{"user": approver, "state": "APPROVED", "commit_id": head},
                               {"user": approver, "state": "CHANGES_REQUESTED", "commit_id": head}]), "CHANGES_REQUESTED")
        refuses("unreadable reviews", world(fail={"reviews"}), "could not read reviews")
        refuses("code-owned path without the owner's approval at the head",
                world(files=[{"filename": "CLAUDE.md"}]), "code-owned")
        refuses("code-owned rename source without the owner's approval",
                world(files=[{"filename": "docs/x.md", "previous_filename": "dev/governance/roles/fixer.md"}]), "code-owned")
        refuses("code-owned path with the owner's approval only at an older commit",
                world(files=[{"filename": "CLAUDE.md"}],
                      reviews=[{"user": approver, "state": "APPROVED", "commit_id": head},
                               {"user": owner, "state": "APPROVED", "commit_id": "e" * 40}]), "code-owned")
        refuses("code-owned path approved by an impostor login",
                world(files=[{"filename": "CLAUDE.md"}],
                      reviews=[{"user": approver, "state": "APPROVED", "commit_id": head},
                               {"user": {**owner, "id": 5}, "state": "APPROVED", "commit_id": head}]),
                "code-owned")
        # GitHub counts an approving review only from an account with write access; the repository is public.
        for assoc in ("NONE", "FIRST_TIME_CONTRIBUTOR", "CONTRIBUTOR"):
            refuses(f"approval by an outsider (author_association {assoc})",
                    world(reviews=[{"user": human, "author_association": assoc, "state": "APPROVED", "commit_id": head}]),
                    "no approving review")
        for label, over in (("login", {"login": "hpo-approver"}), ("id", {"id": 5}), ("type", {"type": "User"})):
            refuses(f"approval by an approver-App impostor ({label})",
                    world(reviews=[{"user": {**approver, **over}, "state": "APPROVED", "commit_id": head}]), "no approving review")
        refuses("approval with no user (a deleted account)",
                world(reviews=[{"user": None, "state": "APPROVED", "commit_id": head}]), "no approving review")
        refuses("an outsider's change request (stricter than GitHub, by choice)",
                world(reviews=[{"user": approver, "state": "APPROVED", "commit_id": head},
                               {"user": human, "state": "CHANGES_REQUESTED", "commit_id": head}]), "CHANGES_REQUESTED by outsider")
        refuses("unfetchable main", world(fail={"fetch_main"}), "could not fetch main")
        refuses("unreadable PR files", world(fail={"files"}), "could not read files")
        refuses("PR files at GitHub's 3000 cap",
                world(files=[{"filename": f"f{i}.py"} for i in range(3000)]), "cap")
        refuses("unreadable CODEOWNERS", world(fail={"codeowners"}), "CODEOWNERS")
        refuses("CODEOWNERS pattern the reader cannot judge", world(codeowners="*.md @tvofi\n"), "CODEOWNERS")

        # Decision 0013: an owner-account approval an agent declares counts only under one mandate in
        # force at the merge, scoped for the act. The App approves too, so only the owner rule decides.
        def ago(minutes: int) -> str:
            return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")

        def grant(scope: str = "all", until: int = -600, rest: str = "", **over) -> dict:
            return {"id": 9000001, "user": owner, "created_at": ago(600), "updated_at": ago(600),
                    "issue_url": "https://api.github.com/repos/tvofi/heatpump_optimizer/issues/3394",
                    "body": f"MANDATE: agents may approve as tvofi, scope {scope}, from {ago(600)} until {ago(until)}{rest}", **over}

        app_ok = {"user": approver, "state": "APPROVED", "commit_id": head}
        own_ok = {"user": owner, "state": "APPROVED", "commit_id": head, "body": "ok", "submitted_at": ago(60)}
        own_no = {**own_ok, "state": "CHANGES_REQUESTED"}
        seat_ok = {**own_ok, "body": "Approved by a seat under mandate 9000001."}
        seat_no = {**seat_ok, "state": "CHANGES_REQUESTED"}
        policy, code_owned, unowned = "CLAUDE.md", "tools/policy/example.py", "docs/x.md"

        def mandated(path: str, *reviews: dict, given: dict | None = None, **over) -> dict:
            return world(**{"files": [{"filename": path}], "reviews": [app_ok, *reviews],
                            "mandates": {9000001: given or grant()}, **over})

        for label, w, needle in (
            ("an expired mandate, in force when the review was given", mandated(policy, seat_ok, given=grant(until=30)), "expired"),
            ("a revoked mandate", mandated(policy, seat_ok, thread=[{"id": 9000002, "user": owner, "body": "revoked: mandate 9000001"}]), "was revoked"),
            ("a revocation past the thread's first page",
             mandated(policy, seat_ok, thread=[{"id": 1, "user": human, "body": "x"}] * 100
                      + [{"id": 9000002, "user": owner, "body": "revoked: mandate 9000001"}]), "was revoked"),
            ("a grant an agent posted", mandated(policy, seat_ok, given=grant(rest="\nPosted by the orchestrator.")), "declares an agent posted it"),
            ("a mandate that does not exist", mandated(policy, seat_ok, mandates={}), "not a comment that exists"),
            ("no mandate cited", mandated(policy, {**seat_ok, "body": "Approved by a seat."}), "declare an agent gave them"),
            ("a budget-raise mandate", mandated(code_owned, seat_ok, given=grant("budget-raise")), "does not cover"),
            ("a code-owned mandate where a policy path changes", mandated(policy, seat_ok, given=grant("code-owned")), "does not cover"),
            ("a mandate comment off the record issues", mandated(policy, seat_ok, given=grant(issue_url="https://api.github.com/repos/tvofi/heatpump_optimizer/issues/7")), "record issues"),
            ("a mandate over an approval at an older commit", mandated(policy, {**seat_ok, "commit_id": "e" * 40}), "not this head"),
            ("an unreadable mandate", mandated(policy, seat_ok, fail={"mandate"}), "could not read mandate 9000001"),
            ("an unreadable mandate thread", mandated(policy, seat_ok, fail={"thread"}), "could not read the mandate thread"),
        ):
            refuses(f"an agent's owner-account approval under {label}", w, needle)
        for label, path in (("code-owned", policy), ("unowned", unowned)):
            refuses(f"a mandated approval over the owner's CHANGES_REQUESTED ({label} path)",
                    mandated(path, own_no, seat_ok), "CHANGES_REQUESTED by tvofi")
        refuses("an agent's own change request under the owner account", mandated(unowned, own_ok, seat_no), "CHANGES_REQUESTED by tvofi")
        refuses("an unmandated owner-account approval as the only one on an unowned path",
                world(files=[{"filename": unowned}], reviews=[seat_ok]), "no approving review")
        for label, w in (
            ("the owner's own undeclared approval", mandated(policy, own_ok)),
            ("the owner's own approval after their change request", mandated(policy, own_no, own_ok)),
            ("the owner's own approval after an agent's change request", mandated(policy, seat_no, own_ok)),
            ("an approval under a mandate in force", mandated(policy, seat_ok)),
            ("an approval under a code-owned mandate on a code-owned path that is not policy",
             mandated(code_owned, seat_ok, given=grant("code-owned"))),
        ):
            _, err = drive(w)
            chk(f"null control: {label} merges", err is None and w["merges"] == 1, str(err))
        st_last = mandated(policy, seat_ok)
        s_last, _ = drive(st_last)
        chk("the summary names the mandate the owner approval stands on",
            s_last is not None and "under mandate 9000001 (scope all" in str(s_last["owner_approval"]), str(s_last))
        cmds_last = [" ".join(a) for a, _ in st_last["calls"]]
        at_read = [i for i, c in enumerate(cmds_last) if "/issues/comments/9000001" in c]
        at_put = [i for i, c in enumerate(cmds_last) if "-X PUT" in c]
        chk("both record issues' threads are read since the mandate was written",
            [c.split("/issues/")[1] for c in cmds_last if re.search(r"/issues/(201|3394)/", c)]
            == [f"{n}/comments?since={st_last['mandates'][9000001]['created_at']}&per_page=100&page=1" for n in (201, 3394)], str(cmds_last))
        chk("the mandate is read last, with only its thread between it and the ruleset write",
            len(at_read) == 1 and all("/issues/" in c for c in cmds_last[at_read[0]:at_put[0]]),
            str(cmds_last))

        refuses("preflight rejection", world(fail_preflight=True), "preflight.sh")
        refuses("ruleset read failure", world(fail={"ruleset_read"}), "could not read ruleset")
        refuses("ruleset disable failure", world(fail={"ruleset_put"}), "disabling ruleset")

        # 3. Happy paths (including carried ancestor PASS, multi-page reviews, owner approval, COMMENTED after APPROVED)
        st3 = world(classify_json=carried_json,
                    comments=[app_comment(f"Fix review: blocked {head} harness: x", cid=1),
                              app_comment(f"Fix review: merge {head}", at="2026-12-02T00:00:00Z", cid=2),
                              app_comment(f"Fix review: blocked {head} x: y", at="2026-12-03T00:00:00Z", cid=3, user=human)])
        summ, err3 = drive(st3)
        argv3 = st3.get("classify_argv") or []
        chk("happy path returns (later human blocked comment ignored)", err3 is None and summ is not None, str(err3))
        chk("routes exclusively through classify --stage merge --ciproxy-lane --json",
            "--stage" in argv3 and "merge" in argv3 and "--ciproxy-lane" in argv3 and "--json" in argv3)
        chk("summary carries ci_source/receipt_ref/receipt_head/carried_from without legacy keys (dr-9)",
            summ is not None and summ.get("ci_source") == "ciproxy" and summ.get("carried_from") == "c" * 40
            and "receipt_checks" not in summ and "github_non_green_covered" not in summ)
        chk("happy path toggles disabled then active", st3["ruleset_puts"] == ["disabled", "active"] and rs_obj["enforcement"] == "active")
        chk("happy path merges once", st3["merges"] == 1)
        chk("happy path logs MERGED to seat-ledger with receipt_ref",
            "via=agy-cloud-admin-merge" in (state_dir / "seat-ledger.md").read_text()
            and "refs/heads/probe/ci-4271-cccccccc" in (state_dir / "seat-ledger.md").read_text())

        cmds3 = [" ".join(a) for a, _ in st3["calls"]]
        fetched = [i for i, c in enumerate(cmds3) if "+refs/heads/main:refs/remotes/origin/main" in c]
        readers = [i for i, c in enumerate(cmds3) if "origin/main:" in c and "fetch" not in c
                   or "review_carry.py" in c or "merge_train.py" in c]
        chk("main is fetched into origin/main before any reader of origin/main",
            len(fetched) == 1 and len(readers) >= 2 and fetched[0] < min(readers), f"(fetched={fetched} readers={readers})")

        st_co = world(files=[{"filename": "CLAUDE.md"}, {"filename": "dev/governance/roles/COMMON.md"}],
                      reviews=[{"user": owner, "state": "APPROVED", "commit_id": head}])
        chk("code-owned path with the owner's approval at the head merges", drive(st_co)[1] is None and st_co["merges"] == 1)
        st_free = world(files=[{"filename": "dev/governance/roles/COMMON.md"}])
        chk("an owner-less CODEOWNERS line needs no owner approval", drive(st_free)[1] is None and st_free["merges"] == 1)
        st_cmt = world(reviews=[{"user": approver, "state": "APPROVED", "commit_id": head},
                                {"user": approver, "state": "COMMENTED", "commit_id": head}])
        chk("a later COMMENTED review leaves an approval standing", drive(st_cmt)[1] is None and st_cmt["merges"] == 1)
        st_pg = world(reviews=[{"user": human, "state": "COMMENTED", "commit_id": head}] * 100
                      + [{"user": approver, "state": "APPROVED", "commit_id": head}])
        st_out = world(reviews=[{"user": human, "state": "APPROVED", "commit_id": head},
                                {"user": owner, "state": "APPROVED", "commit_id": head}])
        s_out, e_out = drive(st_out)
        chk("the summary names counted approvals only", e_out is None and s_out["approvals_at_head"] == ["tvofi"], str(s_out or e_out))
        chk("multi-page reviews read past page 1", drive(st_pg)[1] is None and st_pg["merges"] == 1)

        # 4. Merge failure path: finally STILL restores active
        st4 = world(fail_merge=True)
        _, out4 = drive(st4)
        chk("merge failure still restores ruleset active",
            out4 is not None and st4["ruleset_puts"] == ["disabled", "active"] and rs_obj["enforcement"] == "active")

    print(f"agy_cloud_admin_merge self-test: {passed + failures} checks, {failures} failed")
    return 1 if failures else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Fail-closed admin merge for Cloud-CI-approved PRs")
    ap.add_argument("--pr", type=int)
    ap.add_argument("--head")
    ap.add_argument("--issues", nargs="*", default=[])
    ap.add_argument("--ruleset-id", type=int, default=DEFAULT_RULESET_ID)
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--state-dir", type=Path, default=None)
    ap.add_argument("--repo-dir", type=Path, default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.pr or not args.head:
        ap.error("--pr and --head are required outside --self-test")
    state_dir = require_state_dir(args.state_dir)
    repo_dir = resolve_repo_dir(args.repo_dir, state_dir)
    run_admin_merge(args.repo, args.pr, args.head, args.ruleset_id, args.issues, repo_dir, state_dir, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
