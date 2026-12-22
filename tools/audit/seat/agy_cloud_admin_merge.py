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
_pw_spec = importlib.util.spec_from_file_location("proof_watch", Path(__file__).resolve().parent / "proof_watch.py")
_pw_mod = importlib.util.module_from_spec(_pw_spec)
_pw_spec.loader.exec_module(_pw_mod)
VERDICT_HEAD_RE = _pw_mod.VERDICT_MERGE
MUTABLE_RULESET_KEYS = ("name", "target", "enforcement", "conditions", "rules", "bypass_actors")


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

    # 2. Verify verdict & delegate CI readiness solely to merge_train.py BEFORE touching any ruleset
    reviewed_head = verify_verdict(repo_dir, pr, head, run_fn=run_fn)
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

    summary = {
        "pr": pr,
        "head": head,
        "reviewed_head": reviewed_head,
        "ci_source": verdict.get("ci_source"),
        "receipt_ref": verdict.get("receipt_ref"),
        "receipt_head": verdict.get("receipt_head"),
        "carried_from": verdict.get("carried_from"),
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
    rs_obj = {
        "id": 23698884,
        "name": "main-protect-checks",
        "target": "branch",
        "enforcement": "active",
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "rules": [],
        "bypass_actors": [],
    }

    def make_runner(state: dict):
        def runner(argv: list[str], cwd=None, stdin=None):
            state["calls"].append((argv, stdin))
            cmd = " ".join(argv)
            if argv[:3] == ["gh", "pr", "view"]:
                if "statusCheckRollup" in " ".join(argv):
                    return 1, "", "statusCheckRollup must not be requested"
                return 0, json.dumps({
                    "number": 4271,
                    "title": "Fix ai setup assistant",
                    "body": "",
                    "headRefOid": head,
                    "state": "OPEN",
                    "isDraft": True,
                    "mergeStateStatus": state.get("merge_state", "BLOCKED"),
                }), ""
            if "ls-remote" in argv and "refs/heads/verdict/4271" in argv:
                return (0, f"{'b'*40}\trefs/heads/verdict/4271\n", "") if state["has_verdict"] else (0, "", "")
            if "fetch" in argv:
                return 0, "", ""
            if "show" in argv and any(":VERDICT.md" in a for a in argv):
                return 0, state.get("verdict_text", f"Fix review: merge {head}\nbus-nonce: {'f' * 32}\n"), ""
            if any("merge_train.py" in a for a in argv):
                state["classify_argv"] = argv
                return state.get("classify_rc", 0), json.dumps(state["classify_json"]), ""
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
        state_dir = tmp / "state"
        state_dir.mkdir(parents=True)
        (state_dir / "seat-ledger.md").write_text("", encoding="utf-8")
        chk("require_state_dir returns explicit path", require_state_dir(state_dir) == state_dir.resolve())

        chk("legacy receipt helpers deleted (dr-9)",
            not any(hasattr(sys.modules[__name__], nm) for nm in ("AGGREGATE_CHECKS", "parse_ci_receipt", "verify_receipt", "check_gh_ci_coverage")))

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

        # 1. Fail-closed on classify non-zero (missing/unsigned/invalid/P843/P844) -> never touches ruleset PUT
        for label, crc, cjson in (
            ("missing/pending", 3, {**good_json, "word": "WAIT", "answer": "pending", "cause": "checks", "exit_code": 3, "ci_source": "none", "receipt_ref": None}),
            ("invalid/unsigned/P843/P844", 1, {**good_json, "word": "RED", "answer": "not-ready", "cause": "red-introduced", "exit_code": 1, "ci_source": "ciproxy"}),
            ("github-only refuses unnecessary toggle", 0, {**good_json, "ci_source": "github", "receipt_ref": None, "receipt_head": None}),
            ("both refuses unnecessary toggle", 0, {**good_json, "ci_source": "both"}),
        ):
            st1 = {"has_verdict": True, "classify_rc": crc, "classify_json": cjson, "fail_merge": False, "calls": [], "ruleset_puts": []}
            try:
                run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st1))
                chk(f"refuse classify ({label}) without touching ruleset", False)
            except SystemExit as e:
                extra = "merge_pr.sh" in str(e) if cjson.get("ci_source") in ("github", "both") else True
                chk(f"refuse classify ({label}) without touching ruleset", extra and st1["ruleset_puts"] == [])

        # 1b. Fail-closed on DIRTY mergeStateStatus
        st_dirty = {"has_verdict": True, "merge_state": "DIRTY", "classify_rc": 0, "classify_json": good_json, "fail_merge": False, "calls": [], "ruleset_puts": []}
        try:
            run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st_dirty))
            chk("refuse DIRTY without touching ruleset", False)
        except SystemExit as e:
            chk("refuse DIRTY without touching ruleset", "DIRTY" in str(e) and st_dirty["ruleset_puts"] == [])

        # 1c. Fail-closed on non-merge / quoted-merge / legacy Merge review verdicts -> never touches rulesets PUT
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
            st_bv = {"has_verdict": True, "verdict_text": vtext, "classify_rc": 0, "classify_json": good_json, "fail_merge": False, "calls": [], "ruleset_puts": []}
            try:
                run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st_bv))
                chk(f"refuse verdict ({label}) without touching ruleset", False)
            except SystemExit:
                chk(f"refuse verdict ({label}) without touching ruleset", st_bv["ruleset_puts"] == [])

        # 2. Fail-closed on preflight rejection before ruleset PUT
        st_pf = {"has_verdict": True, "classify_rc": 0, "classify_json": good_json, "fail_merge": False, "fail_preflight": True, "calls": [], "ruleset_puts": []}
        try:
            run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st_pf))
            chk("refuse preflight rejection without touching ruleset", False)
        except SystemExit as e:
            chk("refuse preflight rejection without touching ruleset", "preflight.sh" in str(e) and st_pf["ruleset_puts"] == [])

        # 3. Happy path (including carried ancestor PASS): disable -> merge -> restore active -> ledger + postmerge
        rs_obj["enforcement"] = "active"
        st3 = {"has_verdict": True, "classify_rc": 0, "classify_json": carried_json, "fail_merge": False, "calls": [], "ruleset_puts": []}
        summ = run_admin_merge(DEFAULT_REPO, 4271, head, 23698884, [], repo_dir, state_dir, run_fn=make_runner(st3))
        argv3 = st3.get("classify_argv") or []
        chk("routes exclusively through classify --stage merge --ciproxy-lane --json",
            "--stage" in argv3 and "merge" in argv3 and "--ciproxy-lane" in argv3 and "--json" in argv3)
        chk("summary carries ci_source/receipt_ref/receipt_head/carried_from without legacy keys (dr-9)",
            summ.get("ci_source") == "ciproxy" and summ.get("carried_from") == "c" * 40
            and "receipt_checks" not in summ and "github_non_green_covered" not in summ)
        chk("happy path toggles disabled then active", st3["ruleset_puts"] == ["disabled", "active"] and rs_obj["enforcement"] == "active")
        chk("happy path logs MERGED to seat-ledger with receipt_ref",
            "via=agy-cloud-admin-merge" in (state_dir / "seat-ledger.md").read_text()
            and "refs/heads/probe/ci-4271-cccccccc" in (state_dir / "seat-ledger.md").read_text())

        # 4. Merge failure path: finally STILL restores active
        rs_obj["enforcement"] = "active"
        st4 = {"has_verdict": True, "classify_rc": 0, "classify_json": good_json, "fail_merge": True, "calls": [], "ruleset_puts": []}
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
