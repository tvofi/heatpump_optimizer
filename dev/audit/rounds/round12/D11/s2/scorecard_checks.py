#!/usr/bin/env python3
"""OpenSSF Scorecard, ten checks, evaluated by hand over the tree and saved API JSON.

Purpose: D11 step M2 (Scorecard part). Per check, the score the Scorecard
  implementation (ossf/scorecard main, checks/evaluation/*.go and the probes
  they read, fetched 2026-12-19, text saved beside this script as
  data/scorecard_checks.md) would give, with its reason string, and the
  per-check count over that check's own sub-universe. Never an aggregate.
  The binary itself could not run here (no Go toolchain, release download
  refused by the proxy, and the GraphQL API it needs is refused to this seat).
Command (from the worktree root, baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/scorecard_checks.py [--check NAME] [--data DIR] [--root DIR]
Count keys (RESULT lines):
  <check>_score            0..10, or -1 for inconclusive (Scorecard's ?)
  token_perm_penalised_files   workflow files that cost points
  pinned_uses_unpinned / pinned_uses_total, pinned_shell_unpinned / pinned_shell_total
  dangerous_untrusted_checkout, dangerous_script_injection
  code_review_unapproved / code_review_changesets   (changesets as Scorecard groups them)
  ci_tests_tested / ci_tests_merged, sast_analyzed / sast_merged
  signed_releases_signed / signed_releases_lookback
Expected at baseline (machine: shared Linux sandbox, any): Branch-Protection 4,
  Code-Review 0, Dangerous-Workflow 0 (implementation; the text reading,
  dangerous_untrusted_checkout_head, is 0 sites), Token-Permissions 0, Pinned-Dependencies 10,
  CI-Tests 10, SAST 10, Maintained 10, Security-Policy 10, Signed-Releases 0; +-0.
Keys are on what the tree and the saved API JSON deliver (workflow YAML,
  ruleset JSON, commit->PR association, reviews, check-runs, release assets),
  never on a label this script writes.
Writes nothing.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import datetime as dt
import glob
import json
import math
import re
import shlex
import subprocess
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
BASELINE_TIME = dt.datetime(2026, 12, 19, 14, 15, 42, tzinfo=dt.timezone.utc)
CHECKS = ["Branch-Protection", "Code-Review", "Dangerous-Workflow", "Token-Permissions",
          "Pinned-Dependencies", "CI-Tests", "SAST", "Maintained", "Security-Policy",
          "Signed-Releases"]


def jload(data, name):
    with open(os.path.join(data, name)) as f:
        return json.load(f)


def workflows(root):
    out = {}
    for p in sorted(glob.glob(os.path.join(root, ".github/workflows/*.y*ml"))):
        with open(p) as f:
            out[os.path.relpath(p, root)] = yaml.safe_load(f) or {}
    return out


def triggers(doc):
    on = doc.get(True, doc.get("on"))
    if isinstance(on, str):
        return [on]
    if isinstance(on, list):
        return on
    return list((on or {}).keys())


# ---------------------------------------------------------------- Branch-Protection
def branch_protection(data, verbose):
    rulesets = [jload(data, f"ruleset_{r['id']}.json") for r in jload(data, "rulesets.json")]
    applying = [r for r in rulesets if r["enforcement"] == "active" and r["target"] == "branch"
                and "~DEFAULT_BRANCH" in r["conditions"]["ref_name"]["include"]]
    rules = {}
    for r in applying:
        for x in r["rules"]:
            rules.setdefault(x["type"], []).append(x.get("parameters") or {})
    pr = rules.get("pull_request", [{}])
    pr = pr[0] if pr else {}
    rsc = (rules.get("required_status_checks") or [{}])[0]
    bypass = [b for r in applying for b in (r.get("bypass_actors") or [])]
    p = {
        "blocks_delete": "deletion" in rules,
        "blocks_force_push": "non_fast_forward" in rules,
        "reviewers": int(pr.get("required_approving_review_count", 0)) if "pull_request" in rules else 0,
        "requires_prs": "pull_request" in rules,
        "up_to_date": bool(rsc.get("strict_required_status_checks_policy")) or "merge_queue" in rules,
        "last_push_approval": bool(pr.get("require_last_push_approval")),
        "status_checks": len(rsc.get("required_status_checks", [])) > 0,
        "code_owners": bool(pr.get("require_code_owner_review")),
        "dismiss_stale": bool(pr.get("dismiss_stale_reviews_on_push")),
        "enforce_admins": not bypass,  # bypass_actors is null to a non-admin token
    }
    # computeFinalScore, levels 3/3/2/1/1 (checks/evaluation/branch_protection.go)
    score = 0.0
    basic = p["blocks_delete"] + p["blocks_force_push"]
    score += basic * 3 / 2
    tier = 1
    if basic == 2:
        t2 = (2 if p["reviewers"] > 0 else 0) + p["requires_prs"] + p["up_to_date"] + p["last_push_approval"]
        score += t2 * 3 / 5
        tier = 2
        if t2 == 5:
            score += 2 * p["status_checks"]
            tier = 3
            if p["status_checks"]:
                t4 = (p["reviewers"] >= 2) + p["code_owners"]
                score += t4 / 2
                tier = 4
                if t4 == 2:
                    score += (p["dismiss_stale"] + p["enforce_admins"]) / 2
                    tier = 5
    s = int(score)
    reason = ("branch protection is fully enabled on development and all release branches" if s == 10
              else "branch protection not enabled on development/release branches" if s == 0
              else "branch protection is not maximal on development and all release branches")
    missing = [k for k, v in p.items() if k != "reviewers" and not v] + (["reviewers>=2"] if p["reviewers"] < 2 else [])
    if verbose:
        print("  rulesets on ~DEFAULT_BRANCH:", [r["name"] for r in applying])
        print("  settings:", json.dumps(p))
    print(f"RESULT branch_protection_stop_tier={tier} tier")
    print(f"RESULT branch_protection_unmet={len(missing)} settings  # {','.join(missing)}")
    return s, reason


# ---------------------------------------------------------------- Code-Review
def is_bot(login, typ=None):
    return bool(login) and (login.endswith("[bot]") or typ == "Bot")


def code_review(data, verbose):
    cp = jload(data, "commit_prs.json")
    prs = jload(data, "prs.json")
    changesets = {}
    for sha, c in cp.items():
        merged = [p for p in c["prs"] if p["merged_at"]]
        key = ("pr", merged[0]["number"]) if merged else ("sha", sha)
        changesets.setdefault(key, []).append(sha)
    n_changes = n_approved = 0
    doc_unrev_human = doc_unrev_bot = 0
    unapproved = []
    for key, shas in changesets.items():
        if key[0] == "pr":
            pr = prs[str(key[1])]
            author = pr["user"]
            reviews = [r for r in pr["reviews"] if r["state"] == "APPROVED"]
            approvers = [r["user"] for r in reviews] + ([pr["merged_by"]] if pr["merged_by"] else [])
            approved = any(a and a != author for a in approvers)
            human_approved = any(r["user"] and r["user"] != author and not is_bot(r["user"], r.get("user_type"))
                                 for r in reviews) or (pr["merged_by"] and pr["merged_by"] != author
                                                       and not is_bot(pr["merged_by"]))
            bot = is_bot(author, pr.get("user_type"))
        else:
            author, approved, human_approved, bot = "", False, False, False
            first = cp[shas[0]]
            doc_bot = is_bot(first["author"])
        # codeApproved.approvedRun: skip approved bot changesets
        if approved and bot:
            pass
        else:
            n_changes += 1
            n_approved += approved
            if not approved:
                unapproved.append(f"{key[0]}:{str(key[1])[:10]}")
        # the doc's text: bot reviews do not count; split unreviewed by author kind
        if not human_approved:
            if key[0] == "pr":
                if bot:
                    doc_unrev_bot += 1
                else:
                    doc_unrev_human += 1
            elif doc_bot:
                doc_unrev_bot += 1
            else:
                doc_unrev_human += 1
    if verbose:
        print("  unapproved changesets:", unapproved)
    print(f"RESULT code_review_changesets={len(changesets)} changesets")
    print(f"RESULT code_review_counted={n_changes} changesets")
    print(f"RESULT code_review_unapproved={n_changes - n_approved} changesets")
    doc_score = 10 - (3 if doc_unrev_bot else 0) - (7 if doc_unrev_human else 0) - (3 if doc_unrev_human > 1 else 0)
    print(f"RESULT code_review_doc_unreviewed_human={doc_unrev_human} changesets")
    print(f"RESULT code_review_doc_unreviewed_bot={doc_unrev_bot} changesets")
    print(f"RESULT code_review_doc_text_score={max(doc_score, 0)} score")
    if n_changes == 0:
        return -1, f"Found no human activity in the last {len(changesets)} changesets"
    if n_approved == n_changes:
        return 10, "all changesets reviewed"
    return int(math.floor(10 * n_approved / n_changes)), f"Found {n_approved}/{n_changes} approved changesets"


# ---------------------------------------------------------------- Dangerous-Workflow
UNTRUSTED = re.compile(r".*(issue\.title|issue\.body|pull_request\.title|pull_request\.body|discussion\.title|"
                       r"discussion\.body|comment\.body|review\.body|review_comment\.body|pages.*\.page_name|"
                       r"commits.*\.message|head_commit\.message|head_commit\.author\.email|head_commit\.author\.name|"
                       r"commits.*\.author\.email|commits.*\.author\.name|blocked_user\.name|blocked_user\.email|"
                       r"pull_request\.head\.ref|pull_request\.head\.label|pull_request\.head\.repo\.default_branch).*")
TOJSON = re.compile(r"(?i)tojson\s*\(\s*github(\.event)?\s*\)")


def untrusted(var):
    return ("github.head_ref" in var or bool(TOJSON.search(var))
            or ("github.event." in var and bool(UNTRUSTED.match(var))))


def dangerous_workflow(root, verbose):
    wfs = workflows(root)
    checkout = inject = steps_seen = 0
    hits = []
    for path, doc in wfs.items():
        trig = triggers(doc)
        risky = "pull_request_target" in trig or "workflow_run" in trig
        for jid, job in (doc.get("jobs") or {}).items():
            for st in (job or {}).get("steps") or []:
                steps_seen += 1
                uses = st.get("uses") or ""
                if risky and "actions/checkout" in uses:
                    ref = str((st.get("with") or {}).get("ref", ""))
                    if "github.event.pull_request" in ref or "github.event.workflow_run" in ref:
                        checkout += 1
                        hits.append(f"checkout {path}:{jid}:{ref}")
                run = st.get("run")
                if isinstance(run, str):
                    s = run
                    while "${{" in s:
                        i = s.index("${{")
                        e = s.find("}}", i)
                        if e == -1:
                            break
                        var = s[i + 3:e]
                        if untrusted(var):
                            inject += 1
                            hits.append(f"inject {path}:{jid}:{var.strip()}")
                        s = s[e:]
    if verbose:
        for h in hits:
            print("  ", h)
    print(f"RESULT dangerous_workflows={len(wfs)} files")
    print(f"RESULT dangerous_steps={steps_seen} steps")
    head = sum(1 for h in hits if h.startswith("checkout") and re.search(r"pull_request\.head|workflow_run\.head|head_ref", h))
    print(f"RESULT dangerous_untrusted_checkout={checkout} sites")
    print(f"RESULT dangerous_untrusted_checkout_head={head} sites  # the check's text: a checkout of the PR's own code")
    print(f"RESULT dangerous_script_injection={inject} sites")
    if checkout or inject:
        return 0, "dangerous workflow patterns detected"
    return 10, "no dangerous workflow patterns detected"


# ---------------------------------------------------------------- Token-Permissions
def perm_level(perm):
    """'none' | 'read' | 'write' | 'undeclared', plus the write scopes."""
    if perm is None:
        return "undeclared", []
    if perm in ("write-all",):
        return "write", ["write-all"]
    if perm in ("read-all",) or perm == {}:
        return ("read" if perm == "read-all" else "none"), []
    if isinstance(perm, dict):
        w = [k for k, v in perm.items() if v == "write"]
        return ("write" if w else "read"), w
    return "undeclared", []


REDUCE = {"checks": 0.5, "statuses": 0.5, "contents": 10, "packages": 10, "actions": 10,
          "deployments": 1.0, "security-events": 1.0}


def token_permissions(root, verbose):
    wfs = workflows(root)
    score = 10.0
    penalised = {}
    cells = 0
    for path, doc in wfs.items():
        top_l, top_w = perm_level(doc.get("permissions"))
        cells += 1
        jobs = doc.get("jobs") or {}
        job_levels = {}
        for jid, job in jobs.items():
            cells += 1
            job_levels[jid] = perm_level((job or {}).get("permissions"))
        pen = []
        if top_l == "undeclared":
            if any(l == "undeclared" for l, _ in job_levels.values()):
                score = 0
                pen.append("top undeclared and a job undeclared -> 0")
            else:
                score -= 0.5
                pen.append("top undeclared -0.5")
        elif top_l == "write":
            if "write-all" in top_w:
                if any(l in ("write", "undeclared") for l, _ in job_levels.values()):
                    score = 0
                    pen.append("top write-all with job write/undeclared -> 0")
                else:
                    score -= 0.5
                    pen.append("top write-all -0.5")
            else:
                for w in top_w:
                    r = REDUCE.get(w, 0)
                    if r:
                        score -= r
                        pen.append(f"top {w}: write -{r}")
            for jid, (l, w) in job_levels.items():
                if l == "write":
                    score = 0
                    pen.append(f"job {jid} write under top write -> 0")
        if top_l == "undeclared":
            for jid, (l, w) in job_levels.items():
                if l == "write":
                    score -= 0.5
                    pen.append(f"job {jid} write under undeclared top -0.5")
        if pen:
            penalised[path] = pen
    score = max(score, 0)
    if verbose:
        for p, v in penalised.items():
            print("  ", p, v)
    print(f"RESULT token_perm_cells={cells} workflow-or-job blocks")
    print(f"RESULT token_perm_workflows={len(wfs)} files")
    print(f"RESULT token_perm_penalised_files={len(penalised)} files")
    if score != 10:
        return int(score), "detected GitHub workflow tokens with excessive permissions"
    return 10, "GitHub workflow tokens follow principle of least privilege"


# ---------------------------------------------------------------- Pinned-Dependencies
def uses_pinned(u):
    return (u.startswith("./") or bool(re.match(r".*@[a-fA-F\d]{40,}", u))
            or bool(re.match(r"docker://.*@sha256:[a-fA-F\d]{64}", u)))


def shell_commands(script):
    s = re.sub(r"\\\n", " ", script)
    s = re.sub(r"\$\{\{[^{}]*\}\}", "GITHUB_REDACTED_VAR", s)
    cmds = []
    for line in s.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for part in re.split(r"\s*(?:&&|\|\||;|\|(?!\|))\s*", line):
            try:
                toks = shlex.split(part, comments=True)
            except ValueError:
                toks = part.split()
            while toks and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", toks[0]):
                toks = toks[1:]
            if toks and toks[0] in ("sudo", "env", "exec", "time", "command"):
                toks = toks[1:]
            if toks:
                cmds.append((line, toks))
    return cmds


def binname(t):
    return os.path.basename(t.strip("\"'"))


def classify(toks):
    """(kind, pinned) for a download command Scorecard counts, else None."""
    b = binname(toks[0])
    if b == "npm" and any(t.lower() in ("install", "i", "install-test", "update", "ci") for t in toks[1:]):
        return "npmCommand", any(t.lower() == "ci" for t in toks[1:])
    if b == "go" and len(toks) > 2 and toks[1] in ("get", "install"):
        pkg = toks[-1]
        ok = "@" in pkg and re.match(r"^(v\d+\.\d+\.\d+.*|[A-Fa-f0-9]{40,}|none)$", pkg.split("@")[1] or "")
        return "goCommand", bool(ok)
    pip = None
    if b in ("pip", "pip3") and len(toks) > 1 and toks[1].lower() == "install":
        pip = toks
    elif re.match(r"^python[0-9.]*$", b) or b.endswith("python") or b.endswith("python3"):
        for i in range(1, len(toks) - 1):
            if toks[i] == "-m" and toks[i + 1] == "pip":
                if len(toks) > i + 2 and toks[i + 2].lower() == "install":
                    pip = toks[i + 1:]
                break
    if pip is not None:
        has_req = any(t.lower() == "--require-hashes" for t in pip[2:])
        editable = any(t in ("-e", "--editable") for t in pip[2:])
        extra = [t for t in pip[2:] if not re.match(r"^(\-\-?\w+)+$", t) and not t.endswith(".whl")]
        wheel = any(t.endswith(".whl") for t in pip[2:])
        if editable:
            return "pipCommand", False
        if has_req:
            return "pipCommand", True
        if extra:
            return "pipCommand", False
        return "pipCommand", wheel
    return None


def fetch_pipe_exec(line):
    return bool(re.search(r"\b(curl|wget)\b[^|]*\|\s*(sudo\s+)?(ba|z|k|da)?sh\b", line))


def shell_files(root):
    files = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True).stdout.split()
    out = []
    for f in files:
        p = os.path.join(root, f)
        if not os.path.isfile(p) or f.startswith(".github/workflows/"):
            continue
        if f.endswith((".sh", ".bash", ".zsh", ".ksh", ".mksh")):
            out.append(f)
            continue
        try:
            with open(p, "rb") as fh:
                head = fh.readline(200)
        except OSError:
            continue
        if re.match(rb"^#!\s*(/usr/bin/env\s+)?\S*/?(ba|z|k|mk)?sh\b", head):
            out.append(f)
    return out


def pinned_dependencies(root, verbose):
    wfs = workflows(root)
    gh = [0, 0]
    third = [0, 0]
    unp_uses = []
    kinds = {}
    unp_shell = []
    total_uses = 0
    for path, doc in wfs.items():
        for jid, job in (doc.get("jobs") or {}).items():
            job = job or {}
            if isinstance(job.get("uses"), str):
                total_uses += 1
                u = job["uses"]
                bucket = gh if u.split("/")[0] in ("actions", "github") else third
                bucket[1] += 1
                if uses_pinned(u):
                    bucket[0] += 1
                else:
                    unp_uses.append(f"{path}:{jid}:{u}")
            shell = (job.get("defaults") or {}).get("run", {}).get("shell", "bash") if isinstance(job.get("defaults"), dict) else "bash"
            for st in job.get("steps") or []:
                u = st.get("uses")
                if isinstance(u, str):
                    total_uses += 1
                    bucket = gh if u.split("/")[0] in ("actions", "github") else third
                    bucket[1] += 1
                    if uses_pinned(u):
                        bucket[0] += 1
                    else:
                        unp_uses.append(f"{path}:{jid}:{u}")
                run = st.get("run")
                sh = st.get("shell", shell)
                if isinstance(run, str) and str(sh).split()[0] in ("bash", "sh", "zsh", "ksh", "mksh"):
                    for line, toks in shell_commands(run):
                        c = classify(toks)
                        if fetch_pipe_exec(line):
                            c = ("downloadThenRun", False)
                        if c:
                            k = kinds.setdefault(c[0], [0, 0])
                            k[1] += 1
                            k[0] += c[1]
                            if not c[1]:
                                unp_shell.append(f"{path}:{jid}: {line[:90]}")
    sfiles = shell_files(root)
    for f in sfiles:
        with open(os.path.join(root, f), errors="replace") as fh:
            text = fh.read()
        for line, toks in shell_commands(text):
            c = classify(toks)
            if fetch_pipe_exec(line):
                c = ("downloadThenRun", False)
            if c:
                k = kinds.setdefault(c[0], [0, 0])
                k[1] += 1
                k[0] += c[1]
                if not c[1]:
                    unp_shell.append(f"{f}: {line[:90]}")
    groups = []
    if gh[1] and third[1]:
        groups += [(gh[0], gh[1], 2), (third[0], third[1], 8)]
    elif gh[1]:
        groups.append((gh[0], gh[1], 10))
    elif third[1]:
        groups.append((third[0], third[1], 10))
    groups += [(v[0], v[1], 10) for v in kinds.values()]
    ws = sum(10 * s * w // t for s, t, w in groups if t)
    wt = sum(w for s, t, w in groups if t)
    score = ws // wt if wt else -1
    if verbose:
        print("  GitHub-owned uses", gh, "third-party uses", third, "shell kinds", kinds)
        print("  shell script files scanned:", len(sfiles))
        for x in unp_uses + unp_shell:
            print("   unpinned:", x)
    st = sum(v[1] for v in kinds.values())
    su = sum(v[1] - v[0] for v in kinds.values())
    print(f"RESULT pinned_uses_total={total_uses} uses")
    print(f"RESULT pinned_uses_unpinned={len(unp_uses)} uses")
    print(f"RESULT pinned_shell_total={st} download-commands")
    print(f"RESULT pinned_shell_unpinned={su} download-commands")
    print(f"RESULT pinned_shell_files={len(sfiles)} files")
    if score == -1:
        return -1, "no dependencies found"
    if score == 10:
        return 10, "all dependencies are pinned"
    return score, "dependency not pinned by hash detected"


# ---------------------------------------------------------------- CI-Tests and SAST
TESTPAT = ["appveyor", "buildkite", "circleci", "e2e", "github-actions", "jenkins", "mergeable",
           "packit-as-a-service", "semaphoreci", "test", "travis-ci", "flutter-dashboard", "cirrus-ci",
           "cirrus ci", "azure-pipelines", "ci/woodpecker", "vstfs:///build/build"]


def merged_heads(data):
    cp = jload(data, "commit_prs.json")
    prs = jload(data, "prs.json")
    heads = {}
    for c in cp.values():
        for p in c["prs"]:
            if p["merged_at"]:
                heads[str(p["number"])] = prs[str(p["number"])]
                break
    return heads


def ci_tests(data, verbose):
    heads = merged_heads(data)
    tested = 0
    untested = []
    for n, pr in heads.items():
        ok = any(s["state"] == "success" and any(t in (s["context"] + (s.get("target_url") or "")).lower() for t in TESTPAT)
                 for s in pr["statuses"])
        ok = ok or any(r["status"] == "completed" and r["conclusion"] == "success"
                       and any(t in (r["app"] or "").lower() for t in TESTPAT) for r in pr["check_runs"])
        tested += ok
        if not ok:
            untested.append(n)
    if verbose:
        print("  untested merged PRs:", untested)
    print(f"RESULT ci_tests_merged={len(heads)} prs")
    print(f"RESULT ci_tests_tested={tested} prs")
    if not heads:
        return -1, "no pull request found"
    return int(10 * tested / len(heads)), f"{tested} out of {len(heads)} merged PRs checked by a CI test"


SAST_APPS = {"github-advanced-security", "github-code-scanning", "sonarcloud", "sonarqubecloud"}


def sast(root, data, verbose):
    heads = merged_heads(data)
    analyzed = sum(any(r["status"] == "completed" and r["conclusion"] in ("success", "neutral")
                       and r["app"] in SAST_APPS for r in pr["check_runs"]) for pr in heads.values())
    codeql = 0
    for path, doc in workflows(root).items():
        for job in (doc.get("jobs") or {}).values():
            for st in (job or {}).get("steps") or []:
                u = (st.get("uses") or "").split("@")[0]
                if re.match(r"^github/codeql-action/analyze$", u):
                    codeql += 1
    print(f"RESULT sast_merged={len(heads)} prs")
    print(f"RESULT sast_analyzed={analyzed} prs")
    print(f"RESULT sast_codeql_analyze_steps={codeql} steps")
    sast_score = int(10 * analyzed / len(heads)) if heads else -1
    codeql_score = 10 if codeql else 0
    if sast_score != -1:
        if sast_score == 10:
            return 10, "SAST tool is run on all commits"
        if codeql_score == 0:
            return sast_score, f"SAST tool is not run on all commits -- score normalized to {sast_score}"
        return int((sast_score * 3 + codeql_score * 7) / 10), "SAST tool detected but not run on all commits"
    return (10, "SAST tool detected: CodeQL") if codeql_score == 10 else (0, "no SAST tool detected")


# ---------------------------------------------------------------- Maintained
def parse_t(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def maintained(data, verbose):
    repo = jload(data, "repo.json")
    commits = jload(data, "commits30.json")
    issues = jload(data, "issues30.json")
    since = BASELINE_TIME - dt.timedelta(days=90)
    if repo["archived"]:
        return 0, "project is archived"
    if parse_t(repo["created_at"]) > since:
        return 0, "project was created within the last 90 days. Please review its contents carefully"
    nc = sum(parse_t(c["commit"]["committer"]["date"]) > since for c in commits)
    ni = sum(parse_t(i["updated_at"]) > since and i["author_association"] in ("OWNER", "MEMBER", "COLLABORATOR")
             for i in issues)
    print(f"RESULT maintained_commits_90d={nc} commits")
    print(f"RESULT maintained_issue_activity_90d={ni} issues")
    print(f"RESULT maintained_repo_age_days={(BASELINE_TIME - parse_t(repo['created_at'])).days} days")
    return min(10, int(10 * (nc + ni) / 12)), f"{nc} commit(s) and {ni} issue activity found in the last 90 days"


# ---------------------------------------------------------------- Security-Policy
SP_NAMES = ["security.md", ".github/security.md", "docs/security.md", "security.markdown",
            ".github/security.markdown", "docs/security.markdown", "security.adoc", ".github/security.adoc",
            "docs/security.adoc", "security.rst", ".github/security.rst", "docs/security.rst"]


def security_policy(root, verbose):
    files = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True).stdout.split()
    found = [f for f in files if f.lower() in SP_NAMES]
    print(f"RESULT security_policy_files={len(found)} files")
    if not found:
        return 0, "security policy file not detected"
    with open(os.path.join(root, found[0]), "rb") as fh:
        content = fh.read().decode("utf-8", "replace")
    urls = re.findall(r"(?:http|https)://[a-zA-Z0-9./?=_%:-]*", content)
    urls = [m.group(0) for m in re.finditer(r"(http|https)://[a-zA-Z0-9./?=_%:-]*", content)]
    emails = [m.group(0) for m in re.finditer(r"\b[A-Za-z0-9._%+-]+(@|\\?\[at\\?\])[A-Za-z0-9.-]+\.[A-Za-z]{2,6}\b", content)]
    dig = [m.group(0) for m in re.finditer(r"(?i)([0-9]{1,4}\b|(Disclos|Vuln))", content)]
    size = len(content.encode())
    linked = sum(len(x) for x in urls + emails)
    score = 0
    score += 6 if urls or emails else 0
    score += 3 if size > 1 and size > linked + (len(urls) + len(emails)) * 2 else 0
    score += 1 if len(dig) > 1 else 0
    print(f"RESULT security_policy_links={len(urls) + len(emails)} links")
    print(f"RESULT security_policy_disclosure_hits={len(dig)} hits")
    return score, "security policy file detected"


# ---------------------------------------------------------------- Signed-Releases
SIG_EXT = (".asc", ".minisig", ".sig", ".sign", ".sigstore", ".sigstore.json")


def signed_releases(data, verbose):
    rels = [r for r in jload(data, "releases.json") if not r["draft"]][:5]
    scores = {}
    signed = 0
    for r in rels:
        sig = any(a.endswith(SIG_EXT) for a in r["assets"])
        prov = any(a.endswith(".intoto.jsonl") for a in r["assets"])
        imm = bool(r.get("immutable"))
        if prov or imm:
            scores[r["tag_name"]] = 10
        elif sig:
            scores[r["tag_name"]] = 8
        signed += sig + prov
    print(f"RESULT signed_releases_lookback={len(rels)} releases")
    print(f"RESULT signed_releases_signed={len(scores)} releases")
    print(f"RESULT signed_releases_assets={sum(len(r['assets']) for r in rels)} assets")
    if not rels:
        return -1, "no releases found"
    if not scores:
        return 0, "Project has not signed or included provenance with any releases."
    return (int(sum(scores.values()) / len(rels)),
            f"{len(scores)} out of the last {len(rels)} releases have a total of {signed} signed artifacts")


def enumerate_universe(check, root, data):
    """Print the check's own sub-universe, one item per line."""
    wfs = workflows(root)
    if check == "all":
        for c in CHECKS:
            print(c)
        return
    if check == "Branch-Protection":
        for s in ["blocksDeleteOnBranches", "blocksForcePushOnBranches", "branchesAreProtected",
                  "branchProtectionAppliesToAdmins", "dismissesStaleReviews", "requiresApproversForPullRequests",
                  "requiresCodeOwnersReview", "requiresLastPushApproval", "requiresUpToDateBranches",
                  "runsStatusChecksBeforeMerging", "requiresPRsToChangeCode"]:
            print(f"main:{s}")
        for r in jload(data, "rulesets.json"):
            print(f"ruleset:{r['id']}:{r['name']}")
    elif check in ("Code-Review",):
        for sha in jload(data, "commit_prs.json"):
            print(sha)
    elif check in ("CI-Tests",):
        for n in merged_heads(data):
            print(f"pr:{n}")
    elif check == "SAST":
        for n in merged_heads(data):
            print(f"pr:{n}")
        for p in wfs:
            print(p)
    elif check == "Maintained":
        print("repo:archived")
        print("repo:created_at")
        for c in jload(data, "commits30.json"):
            print(f"commit:{c['sha']}")
        for i in jload(data, "issues30.json"):
            print(f"issue:{i['number']}")
    elif check == "Security-Policy":
        for n in SP_NAMES:
            print(n)
    elif check == "Signed-Releases":
        for r in [r for r in jload(data, "releases.json") if not r["draft"]][:5]:
            print(r["tag_name"])
    elif check == "Token-Permissions":
        for p, doc in wfs.items():
            print(f"{p}:<top>")
            for j in doc.get("jobs") or {}:
                print(f"{p}:{j}")
    elif check == "Dangerous-Workflow":
        for p, doc in wfs.items():
            for j, job in (doc.get("jobs") or {}).items():
                for i, _ in enumerate((job or {}).get("steps") or []):
                    print(f"{p}:{j}:step{i}")
    elif check == "Pinned-Dependencies":
        for p, doc in wfs.items():
            for j, job in (doc.get("jobs") or {}).items():
                job = job or {}
                if isinstance(job.get("uses"), str):
                    print(f"uses:{p}:{j}:{job['uses']}")
                for i, st in enumerate(job.get("steps") or []):
                    if isinstance(st.get("uses"), str):
                        print(f"uses:{p}:{j}:step{i}:{st['uses']}")
                    if isinstance(st.get("run"), str):
                        print(f"run:{p}:{j}:step{i}")
        for f in shell_files(root):
            print(f"shellfile:{f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", default="all", choices=["all"] + CHECKS)
    ap.add_argument("--data", default=os.path.join(HERE, "data"))
    ap.add_argument("--root", default=".")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--enumerate", action="store_true", help="print the sub-universe, one item per line")
    a = ap.parse_args()
    if a.enumerate:
        enumerate_universe(a.check, a.root, a.data)
        return
    t0, w0 = time.process_time(), time.thread_time()
    run = {
        "Branch-Protection": lambda: branch_protection(a.data, a.verbose),
        "Code-Review": lambda: code_review(a.data, a.verbose),
        "Dangerous-Workflow": lambda: dangerous_workflow(a.root, a.verbose),
        "Token-Permissions": lambda: token_permissions(a.root, a.verbose),
        "Pinned-Dependencies": lambda: pinned_dependencies(a.root, a.verbose),
        "CI-Tests": lambda: ci_tests(a.data, a.verbose),
        "SAST": lambda: sast(a.root, a.data, a.verbose),
        "Maintained": lambda: maintained(a.data, a.verbose),
        "Security-Policy": lambda: security_policy(a.root, a.verbose),
        "Signed-Releases": lambda: signed_releases(a.data, a.verbose),
    }
    for name in (CHECKS if a.check == "all" else [a.check]):
        print(f"== {name}")
        s, reason = run[name]()
        key = name.lower().replace("-", "_")
        print(f"RESULT {key}_score={s} score  # reason: {reason}")
    pc, tc = time.process_time() - t0, time.thread_time() - w0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as f:
            sw = next((l.split()[1] for l in f if l.startswith("pswpin")), "0")
    except OSError:
        sw = "0"
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
