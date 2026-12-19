#!/usr/bin/env python3
"""Fail-closed admin merge for PRs cleared by a Cloud CI receipt and a merge verdict.

Only disables the configured GitHub branch ruleset (default 23698884, `main-protect-checks`)
after verifying ALL pre-conditions, and unconditionally restores `enforcement: active` in a
`finally:` block even if `gh pr merge` fails.

The toggle stands in for the ruleset's required status check only: a check GitHub ran and saw
fail refuses whatever the receipt names, and the ruleset's review rules are read from GitHub
and enforced here -- an approving review at the head, no reviewer's latest review requesting
changes, and on a code-owned path (`.github/CODEOWNERS` at origin/main) the owner's approval
at the head (#4645).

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


VERDICT_HEAD_RE = _load("proof_watch", ROOT / "tools" / "audit" / "seat" / "proof_watch.py").VERDICT_MERGE
# The code-owned reader (anchored CODEOWNERS lines, last match wins, refusing a glob) and the
# owner's pinned identity (login, id, type) each have one owner; both are imported.
_CODEOWNED = _load("dependabot_merge", ROOT / "tools" / "pr" / "dependabot_merge.py").owned
_IS_OWNER = _load("budget_raise_gate", ROOT / "tools" / "policy" / "budget_raise_gate.py")._is_owner
MUTABLE_RULESET_KEYS = ("name", "target", "enforcement", "conditions", "rules", "bypass_actors")
# Aggregate checks that stay blocked only on underlying checks verified by CI-RECEIPT.md:
AGGREGATE_CHECKS = frozenset({"gate", "sweep-self"})
GREEN_CONCLUSIONS = frozenset({"SUCCESS", "NEUTRAL", "SKIPPED"})
# A check that ran and failed or was killed: no receipt covers it (D11-k3-9). ERROR is a status
# context's red. A check not yet run (pending, ACTION_REQUIRED, STALE) is the receipt's to cover.
RED_CONCLUSIONS = frozenset({"FAILURE", "TIMED_OUT", "CANCELLED", "STARTUP_FAILURE", "ERROR"})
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


def verify_verdict(repo_dir: Path, pr: int, head: str, run_fn: Callable = default_run) -> str:
    """Verify origin refs/heads/verdict/<pr> carries a merge verdict valid for `head`."""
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
    """Admit a non-green GitHub check only when it has not run and the receipt covers it, or it is
    an aggregate whose red an unrun covered check explains. A check that ran and failed refuses,
    named in the receipt or not: the receipt is seat-written text, GitHub's conclusion is not."""
    pending_covered: list[str] = []
    aggregates: list[str] = []
    uncovered: list[str] = []
    red: list[str] = []
    for c in checks:
        name = c.get("name") or c.get("context") or "?"
        st = c.get("status")
        conc = c.get("conclusion") or c.get("state")  # a StatusContext carries `state` alone
        if conc in GREEN_CONCLUSIONS and st in ("COMPLETED", None):
            continue
        if name in AGGREGATE_CHECKS:
            aggregates.append(name)
        elif conc in RED_CONCLUSIONS:
            red.append(f"{name}({st}/{conc})")
        elif name in covered:
            pending_covered.append(name)
        else:
            uncovered.append(f"{name}({st}/{conc})")
    if red:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE GitHub checks red on GitHub, which no receipt covers: {', '.join(red)}")
    if uncovered:
        raise SystemExit(
            f"agy_cloud_admin_merge: REFUSE GitHub checks not covered by CI receipt: {', '.join(uncovered)}"
        )
    if aggregates and not pending_covered:
        raise SystemExit(
            f"agy_cloud_admin_merge: REFUSE aggregate check(s) {', '.join(aggregates)} not green while every "
            "check under them is: no unrun check the receipt covers explains the red"
        )
    return pending_covered + aggregates, uncovered


def _pages(repo: str, path: str, what: str, run_fn: Callable) -> list[dict]:
    out: list[dict] = []
    page = 1
    while True:
        rc, raw, err = run_fn(["gh", "api", f"repos/{repo}/{path}?per_page={PAGE}&page={page}"])
        if rc != 0:
            raise SystemExit(f"agy_cloud_admin_merge: REFUSE could not read {what}: {err.strip()}")
        got = json.loads(raw)
        out.extend(got)
        if len(got) < PAGE:
            return out
        page += 1


def check_reviews(repo: str, pr: int, head: str, repo_dir: Path, run_fn: Callable = default_run) -> dict:
    """The ruleset's review rules, read from GitHub, because disabling the ruleset lifts them too
    (D11-k2-7). Refuses unless some reviewer's latest decisive review is APPROVED at `head`, none
    is CHANGES_REQUESTED, and -- when a changed path (or a rename's source) is code-owned at
    origin/main -- an approval at `head` is by the owner's pinned identity. GitHub refuses an
    author's approval of their own PR, so the author needs no exclusion here."""
    latest: dict = {}
    for r in _pages(repo, f"pulls/{pr}/reviews", f"reviews of #{pr}", run_fn):
        if r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            u = r.get("user") or {}
            latest[(u.get("login"), u.get("id"))] = r
    changes = sorted(str(k[0]) for k, r in latest.items() if r.get("state") == "CHANGES_REQUESTED")
    if changes:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE PR #{pr} has a latest review CHANGES_REQUESTED by {', '.join(changes)}")
    at_head = [r for r in latest.values() if r.get("state") == "APPROVED" and (r.get("commit_id") or "").lower() == head]
    if not at_head:
        raise SystemExit(f"agy_cloud_admin_merge: REFUSE PR #{pr} has no approving review at {head[:8]}")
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
    owner_ok = any(_IS_OWNER(r.get("user")) for r in at_head)
    if owned and not owner_ok:
        raise SystemExit(
            f"agy_cloud_admin_merge: REFUSE PR #{pr} changes code-owned path(s) {', '.join(owned)} "
            f"with no approval by the owner at {head[:8]}"
        )
    return {"approvals_at_head": sorted(str((r.get("user") or {}).get("login")) for r in at_head), "code_owned": owned}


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
    reviewed_head = verify_verdict(repo_dir, pr, head, run_fn=run_fn)
    receipt = verify_receipt(repo_dir, pr, head, run_fn=run_fn)
    covered_gh, _ = check_gh_ci_coverage(prd.get("statusCheckRollup") or [], receipt["checks"])
    reviews = check_reviews(repo, pr, head, repo_dir, run_fn=run_fn)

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
        **reviews,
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
    owner = {"login": "tvofi", "id": 70032254, "type": "User"}
    approver = {"login": "hpo-approver[bot]", "id": 1, "type": "Bot"}
    rs_obj = {
        "id": 23698884,
        "name": "main-protect-checks",
        "target": "branch",
        "enforcement": "active",
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "rules": [],
        "bypass_actors": [],
    }
    good_receipt = f"PR: #4271\nHead: {head}\nStatus: PASS\nChecks: tests / coverage\n"

    def world(**over) -> dict:
        """One stubbed GitHub + origin: every key a precondition reads, overridable per arm."""
        w = {
            "state": "OPEN", "headRefOid": head, "isDraft": True, "mergeStateStatus": "BLOCKED",
            "rollup": [
                {"name": "tests / coverage", "status": "IN_PROGRESS", "conclusion": None},
                {"name": "gate", "status": "COMPLETED", "conclusion": "FAILURE"},
                {"name": "tests / typing", "status": "COMPLETED", "conclusion": "SUCCESS"},
            ],
            "has_verdict": True, "has_receipt": True,
            "verdict_text": f"Fix review: merge {head}\nbus-nonce: {'f' * 32}\n",
            "receipt_text": good_receipt,
            "reviews": [{"user": approver, "state": "APPROVED", "commit_id": head}],
            "files": [{"filename": "tools/audit/seat/example.py"}],
            "codeowners": "/CLAUDE.md @tvofi\n/dev/governance/roles/ @tvofi\n/dev/governance/roles/COMMON.md\n",
            "fail": set(), "fail_merge": False, "fail_preflight": False,
            "calls": [], "ruleset_puts": [], "merges": 0,
        }
        w.update(over)
        return w

    def make_runner(state: dict):
        def runner(argv: list[str], cwd=None, stdin=None):
            state["calls"].append((argv, stdin))
            cmd = " ".join(argv)
            fail = state["fail"]
            # GitHub's own paging: per_page as asked, capped at 100 -- never this module's PAGE.
            pg, pp = re.search(r"[?&]page=(\d+)", cmd), re.search(r"[?&]per_page=(\d+)", cmd)
            per = min(int(pp.group(1)) if pp else 30, 100)
            sl = slice((int(pg.group(1)) - 1) * per, int(pg.group(1)) * per) if pg else slice(0, 0)
            if argv[:3] == ["gh", "pr", "view"]:
                if "pr_view" in fail:
                    return 1, "", "simulated gh failure"
                return 0, json.dumps({
                    "number": 4271, "title": "Fix ai setup assistant", "body": "",
                    "headRefOid": state["headRefOid"], "state": state["state"], "isDraft": state["isDraft"],
                    "mergeStateStatus": state["mergeStateStatus"], "statusCheckRollup": state["rollup"],
                }), ""
            if "ls-remote" in argv and "refs/heads/verdict/4271" in argv:
                return (0, f"{'b'*40}\trefs/heads/verdict/4271\n", "") if state["has_verdict"] else (0, "", "")
            if "ls-remote" in argv and f"refs/heads/probe/ci-4271-{head[:8]}" in argv:
                return (0, f"{'c'*40}\trefs/heads/probe/ci-4271-{head[:8]}\n", "") if state["has_receipt"] else (0, "", "")
            if "fetch" in argv:
                if "fetch_verdict" in fail and "refs/heads/verdict/4271" in argv:
                    return 1, "", "simulated fetch failure"
                if "fetch_receipt" in fail and any(a.startswith("refs/heads/probe/") for a in argv):
                    return 1, "", "simulated fetch failure"
                return 0, "", ""
            if "show" in argv and any(":VERDICT.md" in a for a in argv):
                return (1, "", "no such path") if "show_verdict" in fail else (0, state["verdict_text"], "")
            if "show" in argv and any(":CI-RECEIPT.md" in a for a in argv):
                return (1, "", "no such path") if "show_receipt" in fail else (0, state["receipt_text"], "")
            if "show" in argv and any(a.endswith(":.github/CODEOWNERS") for a in argv):
                return (1, "", "no such path") if "codeowners" in fail else (0, state["codeowners"], "")
            if any("preflight.sh" in a for a in argv):
                if state["fail_preflight"]:
                    return 1, "REFUSE bad title\n", ""
                return 0, "  clean    no refusal\n", ""
            if argv[:2] == ["gh", "api"] and "/pulls/4271/reviews" in cmd:
                if "reviews" in fail:
                    return 1, "", "simulated reviews failure"
                return 0, json.dumps(state["reviews"][sl]), ""
            if argv[:2] == ["gh", "api"] and "/pulls/4271/files" in cmd:
                if "files" in fail:
                    return 1, "", "simulated files failure"
                return 0, json.dumps(state["files"][sl]), ""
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
        state_dir = tmp / "state"
        state_dir.mkdir(parents=True)
        (state_dir / "seat-ledger.md").write_text("", encoding="utf-8")
        chk("require_state_dir returns explicit path", require_state_dir(state_dir) == state_dir.resolve())

        def drive(w: dict, head_arg: str = head) -> str | None:
            """None when run_admin_merge returned; else the refusal text."""
            rs_obj["enforcement"] = "active"
            try:
                run_admin_merge(DEFAULT_REPO, 4271, head_arg, 23698884, [], repo_dir, state_dir, run_fn=make_runner(w))
            except SystemExit as e:
                return str(e)
            return None

        def refuses(label: str, w: dict, needle: str, head_arg: str = head) -> None:
            """Every precondition arm: the named REFUSE, the ruleset never disabled, nothing merged."""
            out = drive(w, head_arg)
            chk(f"refuse {label} without disabling the ruleset or merging",
                out is not None and needle in out and "disabled" not in w["ruleset_puts"] and w["merges"] == 0,
                f"(out={out!r} puts={w['ruleset_puts']} merges={w['merges']})")

        # One arm per refusal before the ruleset is disabled (D11-k3-8: each line's own control).
        refuses("--head not 40-hex", world(), "--head must be 40", head_arg="A" * 39)
        refuses("gh pr view failure", world(fail={"pr_view"}), "gh pr view #4271 failed")
        refuses("PR not OPEN", world(state="CLOSED"), "not OPEN")
        refuses("live head differs from --head", world(headRefOid="d" * 40), "live PR #4271 head")
        refuses("DIRTY merge state", world(mergeStateStatus="DIRTY"), "mergeStateStatus=DIRTY")
        refuses("missing verdict ref", world(has_verdict=False), "missing verdict ref")
        refuses("unfetchable verdict ref", world(fail={"fetch_verdict"}), "could not fetch refs/heads/verdict/")
        refuses("unreadable VERDICT.md", world(fail={"show_verdict"}), ":VERDICT.md")
        refuses("missing CI receipt", world(has_receipt=False), "missing Cloud CI receipt")
        refuses("unfetchable CI receipt", world(fail={"fetch_receipt"}), "could not fetch refs/heads/probe/")
        refuses("unreadable CI-RECEIPT.md", world(fail={"show_receipt"}), ":CI-RECEIPT.md")
        refuses("receipt PR mismatch", world(receipt_text=good_receipt.replace("#4271", "#4272")), "PR mismatch")
        refuses("receipt head mismatch", world(receipt_text=good_receipt.replace(head, "d" * 40)), "Head mismatch")
        refuses("receipt Status FAIL", world(receipt_text=good_receipt.replace("PASS", "FAIL")), "Status is 'FAIL'")
        refuses("receipt with empty Checks", world(receipt_text=good_receipt.replace("tests / coverage", " ,")),
                "lists no verified checks")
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
            refuses(f"verdict ({label})", world(verdict_text=vtext), "REFUSE")

        # D11-k3-9: a check GitHub ran and saw fail is red whatever the seat-written receipt names.
        for conc in ("FAILURE", "TIMED_OUT", "CANCELLED", "STARTUP_FAILURE"):
            refuses(f"receipt-named check {conc} on GitHub",
                    world(rollup=[{"name": "tests / coverage", "status": "COMPLETED", "conclusion": conc}]),
                    "red on GitHub")
        refuses("receipt-named status context in ERROR",
                world(rollup=[{"context": "tests / coverage", "state": "ERROR"}]), "red on GitHub")
        refuses("uncovered pending check", world(rollup=[{"name": "policy-docs", "status": "IN_PROGRESS", "conclusion": None}]),
                "not covered by CI receipt")
        refuses("aggregate gate red with nothing unrun to explain it",
                world(rollup=[{"name": "gate", "status": "COMPLETED", "conclusion": "FAILURE"},
                              {"name": "tests / coverage", "status": "COMPLETED", "conclusion": "SUCCESS"}]),
                "aggregate")

        # D11-k2-7 / D11-k3-9: the toggle stands in for the required check only, never the review.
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
                      reviews=[{"user": {"login": "tvofi", "id": 5, "type": "User"}, "state": "APPROVED", "commit_id": head}]),
                "code-owned")
        refuses("unreadable PR files", world(fail={"files"}), "could not read files")
        refuses("a file list at GitHub's cap", world(files=[{"filename": f"f{i}.py"} for i in range(3000)]),
                "GitHub's cap")
        refuses("code-owned path on the second page of files",
                world(files=[{"filename": f"f{i}.py"} for i in range(100)] + [{"filename": "CLAUDE.md"}]), "code-owned")
        refuses("unreadable CODEOWNERS", world(fail={"codeowners"}), "CODEOWNERS")
        refuses("CODEOWNERS pattern the reader cannot judge", world(codeowners="*.md @tvofi\n"), "CODEOWNERS")

        refuses("preflight rejection", world(fail_preflight=True), "preflight.sh")
        refuses("ruleset read failure", world(fail={"ruleset_read"}), "could not read ruleset")
        refuses("ruleset disable failure", world(fail={"ruleset_put"}), "disabling ruleset")

        # Happy paths: disable -> merge -> restore active -> ledger + postmerge
        st3 = world()
        chk("happy path returns", drive(st3) is None)
        chk("happy path toggles disabled then active", st3["ruleset_puts"] == ["disabled", "active"] and rs_obj["enforcement"] == "active")
        chk("happy path merges once", st3["merges"] == 1)
        chk("happy path logs MERGED to seat-ledger", "via=agy-cloud-admin-merge" in (state_dir / "seat-ledger.md").read_text())
        st_co = world(files=[{"filename": "CLAUDE.md"}, {"filename": "dev/governance/roles/COMMON.md"}],
                      reviews=[{"user": owner, "state": "APPROVED", "commit_id": head}])
        chk("code-owned path with the owner's approval at the head merges", drive(st_co) is None and st_co["merges"] == 1)
        st_free = world(files=[{"filename": "dev/governance/roles/COMMON.md"}])
        chk("an owner-less CODEOWNERS line needs no owner approval", drive(st_free) is None and st_free["merges"] == 1)
        st_cmt = world(reviews=[{"user": approver, "state": "APPROVED", "commit_id": head},
                                {"user": approver, "state": "COMMENTED", "commit_id": head}])
        chk("a later COMMENTED review leaves an approval standing", drive(st_cmt) is None and st_cmt["merges"] == 1)
        st_ctx = world(rollup=[{"context": "ci/legacy-status", "state": "SUCCESS"},
                               {"name": "tests / coverage", "status": "QUEUED", "conclusion": None}])
        chk("a green status context (state SUCCESS, no status) needs no receipt", drive(st_ctx) is None and st_ctx["merges"] == 1)
        st_held = world(rollup=[{"name": "tests / coverage", "status": "COMPLETED", "conclusion": "ACTION_REQUIRED"},
                                {"name": "gate", "status": "COMPLETED", "conclusion": "FAILURE"}])
        chk("a held (ACTION_REQUIRED) run the receipt covers merges", drive(st_held) is None and st_held["merges"] == 1)

        # Merge failure path: finally STILL restores active
        st4 = world(fail_merge=True)
        out4 = drive(st4)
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
