#!/usr/bin/env python3
"""Fail-closed admin merge for PRs cleared by a Cloud CI receipt and a merge verdict the approver App posted.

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
_pw_spec = importlib.util.spec_from_file_location("proof_watch", Path(__file__).resolve().parent / "proof_watch.py")
_pw_mod = importlib.util.module_from_spec(_pw_spec)
_pw_spec.loader.exec_module(_pw_mod)
VERDICT_HEAD_RE = _pw_mod.VERDICT_MERGE
MUTABLE_RULESET_KEYS = ("name", "target", "enforcement", "conditions", "rules", "bypass_actors")
# Aggregate checks that stay blocked only on underlying checks verified by CI-RECEIPT.md:
AGGREGATE_CHECKS = frozenset({"gate", "sweep-self"})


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


def parse_ci_receipt(text: str, pr: int, head: str) -> dict:
    """Parse and strictly validate CI-RECEIPT.md pushed to probe/ci-<pr>-<head8>."""
    kv: dict[str, str] = {}
    for line in text.splitlines():
        m = re.match(r"^([A-Za-z][A-Za-z0-9 _-]*):\s*(.+?)\s*$", line)
        if m:
            kv[m.group(1).strip().lower()] = m.group(2).strip()
    pr_val = (kv.get("pr") or "").lstrip("#")
    if pr_val != str(pr):
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE CI-RECEIPT PR mismatch ({pr_val!r} != {pr!r})")
    head_val = (kv.get("head") or "").lower()
    if head_val != head:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE CI-RECEIPT Head mismatch ({head_val!r} != {head!r})")
    status_val = (kv.get("status") or "").upper()
    if status_val != "PASS":
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE CI-RECEIPT Status is {status_val!r}, expected PASS")
    raw_checks = kv.get("checks") or ""
    covered = {c.strip() for c in raw_checks.split(",") if c.strip()}
    if not covered:
        raise SystemExit("agy_cloud_admin_merge: REFUSE CI-RECEIPT Checks header lists no verified checks")
    return {"pr": pr, "head": head, "status": status_val, "checks": covered}


def verify_app_verdict(repo_dir: Path, repo: str, pr: int, reviewed: str, run_fn: Callable = default_run) -> None:
    """Refuse unless the approver App's NEWEST `Fix review:` comment on <pr> is
    `Fix review: merge <reviewed>`. The verdict ref's commit metadata authenticates
    nobody (#4596); the App's comment is the record of a seat other than the author.
    Identity, filter and grammar are app_approve.sh's, read through proof_watch."""
    allow = _pw_mod.verdict_allowlist(repo_dir / "tools" / "pr" / "app_approve.sh")
    if allow is None:
        raise SystemExit("agy_cloud_admin_merge: REFUSE could not read the approver App allowlist off tools/pr/app_approve.sh (fail closed)")
    rc, raw, err = run_fn(["gh", "api", "--paginate", f"repos/{repo}/issues/{pr}/comments?per_page=100"])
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


def verify_receipt(repo_dir: Path, pr: int, head: str, run_fn: Callable = default_run) -> dict:
    ref = f"refs/heads/probe/ci-{pr}-{head[:8]}"
    rc, out, err = run_fn(["git", "-C", str(repo_dir), "ls-remote", "origin", ref])
    if rc != 0 or not out.strip():
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE missing Cloud CI receipt {ref} on origin ({err.strip()})")
    tip = out.strip().split()[0]
    rc_f, _, err_f = run_fn(["git", "-C", str(repo_dir), "fetch", "-q", "--no-tags", "origin", ref])
    if rc_f != 0:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE could not fetch {ref}: {err_f.strip()}")
    rc_s, rtext, err_s = run_fn(["git", "-C", str(repo_dir), "show", f"{tip}:CI-RECEIPT.md"])
    if rc_s != 0 or not rtext.strip():
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE unreadable {tip}:CI-RECEIPT.md ({err_s.strip()})")
    return parse_ci_receipt(rtext, pr, head)


def check_gh_ci_coverage(checks: list[dict], covered: set[str]) -> tuple[list[str], list[str]]:
    """Verify every non-green GitHub check is either an aggregate gate or covered by Cloud CI receipt."""
    pending_covered: list[str] = []
    uncovered: list[str] = []
    for c in checks:
        name = c.get("name") or c.get("context") or "?"
        st = c.get("status")
        conc = c.get("conclusion")
        if st == "COMPLETED" and conc in ("SUCCESS", "NEUTRAL", "SKIPPED"):
            continue
        if name in covered:
            pending_covered.append(name)
        elif name in AGGREGATE_CHECKS:
            pending_covered.append(name)
        else:
            uncovered.append(f"{name}({st}/{conc})")
    if uncovered:
        raise SystemExit(
            f"agy_cloud_admin_merge: REFUSE GitHub checks not covered by CI receipt: {', '.join(uncovered)}"
        )
    return pending_covered, uncovered


def ruleset_put_payload(rs: dict, enforcement: str) -> dict:
    payload = {k: rs[k] for k in MUTABLE_RULESET_KEYS if k in rs}
    payload["enforcement"] = enforcement
    return payload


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

    # 1. Inspect PR on GitHub
    rc_pr, pr_raw, err_pr = run_fn([
        "gh", "pr", "view", str(pr), "--repo", repo,
        "--json", "number,title,body,headRefOid,state,isDraft,mergeStateStatus,statusCheckRollup",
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

    # 2. Verify verdict & Cloud CI receipt BEFORE touching any ruleset
    reviewed_head = verify_verdict(repo_dir, repo, pr, head, run_fn=run_fn)
    receipt = verify_receipt(repo_dir, pr, head, run_fn=run_fn)
    covered_gh, _ = check_gh_ci_coverage(prd.get("statusCheckRollup") or [], receipt["checks"])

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

    summary = {
        "pr": pr,
        "head": head,
        "reviewed_head": reviewed_head,
        "receipt_checks": sorted(receipt["checks"]),
        "github_non_green_covered": covered_gh,
        "ruleset_id": ruleset_id,
        "orig_enforcement": orig_enforcement,
    }
    if dry_run:
        print(json.dumps({"dry_run": True, **summary}, indent=2))
        return summary

    # 5. Atomic toggle -> ready -> merge -> unconditional restore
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

    # 6. Ledger + postmerge
    ledger = state_dir / "seat-ledger.md"
    if ledger.parent.exists():
        with ledger.open("a", encoding="utf-8") as fp:
            fp.write(
                f"MERGED {utc_now()} #{pr} {head[:10]} via=agy-cloud-admin-merge "
                f"(ruleset={ruleset_id} receipt=probe/ci-{pr}-{head[:8]})\n"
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
    rs_obj = {
        "id": 23698884,
        "name": "main-protect-checks",
        "target": "branch",
        "enforcement": "active",
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "rules": [],
        "bypass_actors": [],
    }

    approver = {"login": "hpo-approver[bot]", "type": "Bot", "id": 330097732}

    def app_comment(first: str, user: "dict | None" = None, at: str = "2026-12-01T00:00:00Z", cid: int = 1) -> dict:
        return {"id": cid, "created_at": at, "user": user or approver, "body": f"{first}\nEvidence: /x/\n"}

    def make_runner(state: dict):
        def runner(argv: list[str], cwd=None, stdin=None):
            state["calls"].append((argv, stdin))
            cmd = " ".join(argv)
            if argv[:3] == ["gh", "pr", "view"]:
                return 0, json.dumps({
                    "number": 4271,
                    "title": "Fix ai setup assistant",
                    "body": "",
                    "headRefOid": head,
                    "state": "OPEN",
                    "isDraft": True,
                    "mergeStateStatus": "BLOCKED",
                    "statusCheckRollup": [
                        {"name": "tests / coverage", "status": "IN_PROGRESS", "conclusion": None},
                        {"name": "gate", "status": "COMPLETED", "conclusion": "FAILURE"},
                        {"name": "tests / typing", "status": "COMPLETED", "conclusion": "SUCCESS"},
                    ],
                }), ""
            if "ls-remote" in argv and "refs/heads/verdict/4271" in argv:
                return (0, f"{'b'*40}\trefs/heads/verdict/4271\n", "") if state["has_verdict"] else (0, "", "")
            if "ls-remote" in argv and f"refs/heads/probe/ci-4271-{head[:8]}" in argv:
                return (0, f"{'c'*40}\trefs/heads/probe/ci-4271-{head[:8]}\n", "") if state["has_receipt"] else (0, "", "")
            if argv[:2] == ["gh", "api"] and "issues/4271/comments" in cmd:
                state["comments_read"] = argv[-1]
                if state.get("fail_comments"):
                    return 1, "", "HTTP 502"
                return 0, json.dumps(state.get("comments", [app_comment(f"Fix review: merge {head}")])), ""
            if "fetch" in argv:
                return 0, "", ""
            if "show" in argv and any(":VERDICT.md" in a for a in argv):
                return 0, state.get("verdict_text", f"Fix review: merge {head}\nbus-nonce: {'f' * 32}\n"), ""
            if "show" in argv and any(":CI-RECEIPT.md" in a for a in argv):
                return 0, state["receipt_text"], ""
            if any("preflight.sh" in a for a in argv):
                if state.get("fail_preflight"):
                    return 1, "REFUSE bad title\n", ""
                return 0, "  clean    no refusal\n", ""
            if argv[:4] == ["gh", "api", "-X", "PUT"]:
                body = json.loads(stdin)
                state["ruleset_puts"].append(body["enforcement"])
                rs_obj["enforcement"] = body["enforcement"]
                return 0, json.dumps(rs_obj), ""
            if argv[:2] == ["gh", "api"] and "rulesets/23698884" in cmd:
                return 0, json.dumps(rs_obj), ""
            if argv[:3] == ["gh", "pr", "ready"]:
                return 0, "", ""
            if argv[:3] == ["gh", "pr", "merge"]:
                return (1, "", "simulated merge fail") if state["fail_merge"] else (0, "merged", "")
            if any("postmerge.py" in a for a in argv):
                return 0, "postmerge: ok", ""
            return 1, "", f"unexpected cmd: {argv}"
        return runner

    saved_state = os.environ.pop("HPO_STATE_DIR", None)
    try:
        refused_missing_state = False
        try:
            require_state_dir(None)
        except SystemExit as e:
            refused_missing_state = "HPO_STATE_DIR" in str(e)
        chk("require_state_dir refuses fail-closed when unset", refused_missing_state)
    finally:
        if saved_state is not None:
            os.environ["HPO_STATE_DIR"] = saved_state

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        repo_dir = tmp / "repo"
        (repo_dir / "tools" / "pr").mkdir(parents=True)
        (repo_dir / "tools" / "audit" / "seat").mkdir(parents=True)
        (repo_dir / "tools" / "pr" / "app_approve.sh").write_text(
            'VERDICT_AUTHORS="hpo-approver[bot]"\nVERDICT_AUTHOR_ID=330097732\n', encoding="utf-8")
        state_dir = tmp / "state"
        state_dir.mkdir(parents=True)
        (state_dir / "seat-ledger.md").write_text("", encoding="utf-8")
        chk("require_state_dir returns explicit path", require_state_dir(state_dir) == state_dir.resolve())

        good_receipt = f"PR: #4271\nHead: {head}\nStatus: PASS\nChecks: tests / coverage\n"

        # 1. Fail-closed without receipt -> never touches rulesets PUT
        st1 = {"has_verdict": True, "has_receipt": False, "receipt_text": good_receipt, "fail_merge": False, "calls": [], "ruleset_puts": []}
        try:
            run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st1))
            chk("refuse missing CI receipt", False)
        except SystemExit as e:
            chk("refuse missing CI receipt without touching ruleset", "CI receipt" in str(e) and st1["ruleset_puts"] == [])

        # 1b. Fail-closed on non-merge / quoted-merge / legacy Merge review verdicts -> never touches rulesets PUT
        bad_verdicts = [
            ("blocked quoting merge on line 2", f"Fix review: blocked {head} harness: quoted\nFix review: merge {head}\n"),
            ("Merge review: blocked", f"Merge review: blocked {head}\n"),
            ("Merge review: approve", f"Merge review: approve {head}\n"),
            ("Fix review: blocked single-line", f"Fix review: blocked {head} harness: bad\n"),
            ("leading blank line before merge", f"\nFix review: merge {head}\n"),
            ("trailing token after 40-hex head", f"Fix review: merge {head} extra\n"),
            ("unverified different head", f"Fix review: merge {'e' * 40}\n"),
        ]
        for label, vtext in bad_verdicts:
            st_bv = {"has_verdict": True, "has_receipt": True, "verdict_text": vtext, "receipt_text": good_receipt, "fail_merge": False, "calls": [], "ruleset_puts": []}
            try:
                run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st_bv))
                chk(f"refuse verdict ({label}) without touching ruleset", False)
            except SystemExit:
                chk(f"refuse verdict ({label}) without touching ruleset", st_bv["ruleset_puts"] == [])

        # 1c. A merge verdict on the verdict ref alone is unauthenticated (#4596): the
        # approver App's NEWEST `Fix review:` comment must be `merge <reviewed head>`.
        impostor_login = {"login": "hpo-approver[bot]", "type": "Bot", "id": 1}
        human = {"login": "tvofi", "type": "User", "id": 70032254}
        bad_comments = [
            ("no approver App comment at all", []),
            ("merge line by a human account", [app_comment(f"Fix review: merge {head}", user=human)]),
            ("merge line by a Bot reusing the App's login, another id", [app_comment(f"Fix review: merge {head}", user=impostor_login)]),
            ("App merge verdict at another head", [app_comment(f"Fix review: merge {'e' * 40}")]),
            ("App's newest verdict blocked, older merge", [
                app_comment(f"Fix review: merge {head}", cid=1),
                app_comment(f"Fix review: blocked {head} harness: x", at="2026-12-02T00:00:00Z", cid=2)]),
            ("App comment quoting the merge line on line 2", [app_comment(f"Note\nFix review: merge {head}")]),
        ]
        for label, cs in bad_comments:
            st_bc = {"has_verdict": True, "has_receipt": True, "receipt_text": good_receipt, "comments": cs,
                     "fail_merge": False, "calls": [], "ruleset_puts": []}
            try:
                run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st_bc))
                chk(f"refuse ref-only verdict ({label}) without touching ruleset", False)
            except SystemExit as e:
                chk(f"refuse ref-only verdict ({label}) without touching ruleset",
                    "approver App" in str(e) and st_bc["ruleset_puts"] == [], str(e))
        st_ok = {"has_verdict": True, "has_receipt": True, "receipt_text": good_receipt, "fail_merge": False, "calls": [], "ruleset_puts": [],
                 "comments": [app_comment(f"Fix review: blocked {head} harness: x", cid=1),
                              app_comment(f"Fix review: merge {head}", at="2026-12-02T00:00:00Z", cid=2),
                              app_comment(f"Fix review: blocked {head} x: y", user=human, at="2026-12-03T00:00:00Z", cid=3)]}
        verify_verdict(repo_dir, "o/r", 4271, head, run_fn=make_runner(st_ok))
        chk("null control: the App's newest verdict is merge at the head, a later human line ignored", True)
        chk("... read off the named repository's pull request", st_ok.get("comments_read") == "repos/o/r/issues/4271/comments?per_page=100",
            str(st_ok.get("comments_read")))
        st_fc = {"has_verdict": True, "has_receipt": True, "receipt_text": good_receipt, "fail_merge": False, "calls": [], "ruleset_puts": [],
                 "fail_comments": True}
        try:
            run_admin_merge("o/r", 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st_fc))
            chk("refuse when the comments cannot be read, without touching ruleset", False)
        except SystemExit as e:
            chk("refuse when the comments cannot be read, without touching ruleset",
                "could not read the comments" in str(e) and st_fc["ruleset_puts"] == []
                and st_fc.get("comments_read") == "repos/o/r/issues/4271/comments?per_page=100", str(e))
        st_nr = {"has_verdict": True, "has_receipt": True, "receipt_text": good_receipt, "fail_merge": False, "calls": [], "ruleset_puts": [],
                 "comments": [app_comment(f"Fix review: merge {head}")]}
        (repo_dir / "tools" / "pr" / "app_approve.sh").write_text("# no allowlist\n", encoding="utf-8")
        try:
            verify_verdict(repo_dir, "o/r", 4271, head, run_fn=make_runner(st_nr))
            chk("refuse when the approver allowlist is unreadable (fail closed)", False)
        except SystemExit as e:
            chk("refuse when the approver allowlist is unreadable (fail closed)", "allowlist" in str(e), str(e))
        (repo_dir / "tools" / "pr" / "app_approve.sh").write_text(
            'VERDICT_AUTHORS="hpo-approver[bot]"\nVERDICT_AUTHOR_ID=330097732\n', encoding="utf-8")

        # 2. Fail-closed on head mismatch in receipt
        bad_receipt = f"PR: #4271\nHead: {'d'*40}\nStatus: PASS\nChecks: tests / coverage\n"
        st2 = {"has_verdict": True, "has_receipt": True, "receipt_text": bad_receipt, "fail_merge": False, "calls": [], "ruleset_puts": []}
        try:
            run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st2))
            chk("refuse receipt head mismatch", False)
        except SystemExit as e:
            chk("refuse receipt head mismatch without touching ruleset", "Head mismatch" in str(e) and st2["ruleset_puts"] == [])

        # 2b. Fail-closed on uncovered pending GH check
        uncovered_refused = False
        try:
            check_gh_ci_coverage([{"name": "policy-docs", "status": "IN_PROGRESS", "conclusion": None}], {"tests / coverage"})
        except SystemExit as e:
            uncovered_refused = "policy-docs" in str(e)
        chk("check_gh_ci_coverage refuses uncovered check", uncovered_refused)

        # 2c. Fail-closed on preflight rejection before ruleset PUT
        st_pf = {"has_verdict": True, "has_receipt": True, "receipt_text": good_receipt, "fail_merge": False, "fail_preflight": True, "calls": [], "ruleset_puts": []}
        try:
            run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st_pf))
            chk("refuse preflight rejection without touching ruleset", False)
        except SystemExit as e:
            chk("refuse preflight rejection without touching ruleset", "preflight.sh" in str(e) and st_pf["ruleset_puts"] == [])

        # 3. Happy path: disable -> merge -> restore active -> ledger + postmerge
        rs_obj["enforcement"] = "active"
        st3 = {"has_verdict": True, "has_receipt": True, "receipt_text": good_receipt, "fail_merge": False, "calls": [], "ruleset_puts": []}
        run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st3))
        chk("happy path toggles disabled then active", st3["ruleset_puts"] == ["disabled", "active"] and rs_obj["enforcement"] == "active")
        chk("happy path logs MERGED to seat-ledger", "via=agy-cloud-admin-merge" in (state_dir / "seat-ledger.md").read_text())

        # 4. Merge failure path: finally STILL restores active
        rs_obj["enforcement"] = "active"
        st4 = {"has_verdict": True, "has_receipt": True, "receipt_text": good_receipt, "fail_merge": True, "calls": [], "ruleset_puts": []}
        try:
            run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st4))
            chk("merge failure raises SystemExit", False)
        except SystemExit:
            chk("merge failure still restores ruleset active", st4["ruleset_puts"] == ["disabled", "active"] and rs_obj["enforcement"] == "active")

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
