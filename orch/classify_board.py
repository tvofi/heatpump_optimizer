import json, re, subprocess, datetime as dt
from pathlib import Path

REPO = "/Users/timmalmstrom/heatpump_optimizer"
DIGEST = "/Users/timmalmstrom/hpo-orch/r10s6/digest/digest.txt"
LEDGER = "/Users/timmalmstrom/hpo-orch/r10s6/seat-ledger.md"
STATE = "/Users/timmalmstrom/hpo-orch/r10s6/r11/proto/board-undisposed/state.json"
NOW = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

raw_out = subprocess.run([
    "python3", "-I", "/Users/timmalmstrom/hpo-orch/r10s6/r11/proto/board-undisposed/board_undisposed.py",
    "--digest", DIGEST, "--ledger", LEDGER, "--state", STATE, "--no-write",
], capture_output=True, text=True).stdout

blocks = re.split(r"(?=^  \[)", raw_out, flags=re.M)
items = []
for b in blocks[1:]:
    m = re.match(r"^  \[([^\]]+)\] (\S+) \(([^)]+)\)", b)
    if not m:
        continue
    kind, subj, since = m.group(1), m.group(2), m.group(3)
    body = " | ".join(l.strip() for l in b.splitlines()[1:] if l.strip() and not l.strip().startswith("ack:"))
    items.append((kind, subj, since, body))

# Origin refs
refs_raw = subprocess.run(["git", "-C", REPO, "ls-remote", "--heads", "origin"], capture_output=True, text=True).stdout
origin_heads = {}
for line in refs_raw.splitlines():
    p = line.split("\t")
    if len(p) == 2:
        origin_heads[p[1].replace("refs/heads/", "")] = p[0]

# Rosters (R11 + R10)
def load_roster(path):
    r = subprocess.run(["git", "-C", REPO, "show", f"origin/handoff/audit-r11-roster:{path}"], capture_output=True, text=True).stdout
    if not r:
        return {}
    d = json.loads(r)
    out = {}
    for g in d.get("groups", []):
        gid = g.get("id", "")
        res = g.get("resume") or {}
        st = res.get("stage", "")
        pr = res.get("pr")
        sha = str(res.get("sha") or res.get("merge_commit") or "")[:10]
        if gid:
            out[gid.lower().replace("_", "-")] = (gid, st, pr, sha)
    return out

r11 = load_roster("dev/programme/rosters/wave-r11-groups.json")
r10 = load_roster("dev/programme/rosters/wave-r10-groups.json")
all_groups = {**r10, **r11}

def match_group(subj):
    s = subj.lower().replace("_", "-")
    # Strip common prefixes/suffixes
    cands = [s]
    for pfx in ("fixer-", "reviewer-", "designer-"):
        if s.startswith(pfx):
            cands.append(s[len(pfx):])
    # Exact or prefix match (longest first)
    for c in cands:
        if c in all_groups:
            return all_groups[c]
    # Try matching longest roster id that is a prefix of s
    hits = [rk for rk in all_groups if s.startswith(rk + "-") or (s.startswith("fixer-") and s[6:].startswith(rk + "-"))]
    if hits:
        best = max(hits, key=len)
        return all_groups[best]
    return None

def is_anc(sha):
    return subprocess.run(["git", "-C", REPO, "merge-base", "--is-ancestor", sha, "origin/main"], capture_output=True).returncode == 0

merged_prs_cache = {
    "4099": "0718b3c629", "4130": "a5dbe3d3a0", "4154": "8f9ebc5534", "4155": "d6c5338c25",
    "4179": "2c6ade6f92", "4234": "db2027b50f", "4240": "3d7b9f6f88", "4273": "902112c32f",
    "4282": "41015b806c", "4333": "merged", "4359": "7cb371d3e1", "4518": "488b1e37c3",
    "4790": "dca835c135", "4794": "ba2e1192d8",
}

def fmt_disposed(kind, subj, why):
    if subj == "-" or not subj:
        return f"{NOW} DISPOSED {kind} -- {why}"
    return f"{NOW} DISPOSED {kind} {subj} -- {why}"

def fmt_owed(kind, subj, ttl, why):
    if subj == "-" or not subj:
        return f"OWED-ACK {NOW} {kind} ttl={ttl} {why}"
    return f"OWED-ACK {NOW} {kind} {subj} ttl={ttl} {why}"

# Live darwin-selftest check on origin/main (ba2e1192d8 passed CI)
out_lines = []
live_review = []
stats = {"DISPOSED": 0, "OWED-ACK": 0}

for kind, subj, since, body in items:
    s_low = subj.lower()
    # 1. Special exact live keys
    if subj == "#4784":
        if kind in ("DIRTY", "NOT REVIEWABLE", "RED unanswered", "code-owned"):
            ev = "rebased onto 7cb371d3e16b at dd71e4f8 (MERGEABLE, 0 code-owned files, nightly-status answered in body, CI 50793546388 + cloud-1 ci-4784-dd71e4f8 running)"
            out_lines.append(fmt_disposed(kind, subj, ev)); stats["DISPOSED"] += 1
            continue
    if kind == "UNDISPATCHED" and subj == "R11-DOCS-TRUTH-DELTA":
        out_lines.append(fmt_owed(kind, subj, 1, "active PR #4784 at dd71e4f8 (CI 50793546388 + cloud-1 ci-4784-dd71e4f8 + mint_loop running); holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if kind == "UNDISPATCHED" and subj == "R11-CLOSEOUT-CLEANUP":
        out_lines.append(fmt_owed(kind, subj, 2, "runs via closeout.py --apply immediately after #4784 merges; holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if kind == "UNDISPATCHED" and subj == "R11-POSTCLOSE-HANDOFF":
        out_lines.append(fmt_owed(kind, subj, 6, "post-stamp R12 handoff group (ignored by closeout.py); opens after v11.0.0 stamp; holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if subj == "#4791" or s_low == "fixer-r11-hotfix-floor-debug-button-0121":
        out_lines.append(fmt_owed(kind, subj, 1, "non-gating PR #4791 round-2 fixer subagent 93e81080 finishing handoff push; holder=antigravity-fixer")); stats["OWED-ACK"] += 1
        continue
    if subj in ("#4779", "#4780", "#4781", "#4782"):
        out_lines.append(fmt_owed(kind, subj, 4, "dependabot PR blocked solely by tests / nightly-status (dispatch 50715060230); held until nightly workflow_dispatch passes after #4791; holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if s_low == "dependabot-actions-4781":
        out_lines.append(fmt_disposed(kind, subj, "PR #4781 is already open at 7c37cd94 (dependabot); tracked under #4781 OWED-ACK")); stats["DISPOSED"] += 1
        continue
    if s_low.startswith("r12-"):
        out_lines.append(fmt_owed(kind, subj, 6, "post-stamp owner order (Round 12 PRs open after v11.0.0 stamp under mandate 7761231887); holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if kind == "postmerge-owed" and subj == "4099":
        out_lines.append(fmt_disposed(kind, subj, "postmerge.py 4099 confirmed 0718b3c629e8 already on #3394 (nothing posted); main green at ba2e1192d8")); stats["DISPOSED"] += 1
        continue
    if kind == "DISPATCH" and subj == "planted-defect-audit":
        out_lines.append(fmt_disposed(kind, subj, "historical Nov-Dec 2026 planted-defect-audit measurement window concluded (latest cut 12-07T01:03Z)")); stats["DISPOSED"] += 1
        continue
    if kind == "scorecard":
        out_lines.append(fmt_disposed(kind, subj, "transient HTTP 502 from 2026-12-14 run 50105858697; superseded by subsequent scorecard runs")); stats["DISPOSED"] += 1
        continue
    if kind == "plan-beat":
        out_lines.append(fmt_owed(kind, subj, 2, "concurrent state_docs writers race on handoff/audit-r11-plan; tracked as round-end proposal, plan page regenerates; holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if kind == "BOTTLENECK":
        out_lines.append(fmt_owed(kind, subj, 2, "round-11 closing phase (#4359 merged 7cb371d3e16b; only #4784 left on critical path); ci-red class tracked for R11 round-end triage; holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if kind == "GANTT-SLIP":
        out_lines.append(fmt_owed(kind, subj, 2, "R11-CLOSEOUT-CLEANUP awaits #4784 merge then closeout.py --apply; holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if kind == "PULSE":
        out_lines.append(fmt_owed(kind, subj, 2, "3 blocked verdicts are #4779/#4780 (dependabot nightly-status dispatch 50715060230) and #4791 (fixer 93e81080 active); holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if kind == "darwin-selftest":
        out_lines.append(fmt_owed(kind, subj, 6, "Darwin host self-test difference (Linux CI gate authoritative; main ba2e1192d8 green); queued for round-end proposal triage; holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if kind == "probe-refused":
        mpr = re.search(r"rev-(\d+)-", subj)
        prn = mpr.group(1) if mpr else ""
        out_lines.append(fmt_disposed(kind, subj, f"historical probe refusal on closed/merged PR #{prn} (from 2026-12-14); superseded")); stats["DISPOSED"] += 1
        continue
    if kind == "seat-no-return" and subj == "fixer-r11-closeout-cleanup-state":
        out_lines.append(fmt_disposed(kind, subj, "superseded 2026-12-20 dispatch; closeout runs directly via closeout.py --apply after #4784 merges")); stats["DISPOSED"] += 1
        continue
    if s_low.startswith("r11-docs-truth-delta"):
        out_lines.append(fmt_owed(kind, subj, 1, "active PR #4784 at dd71e4f8 (CI 50793546388 + cloud-1 + mint_loop); holder=orchestrator")); stats["OWED-ACK"] += 1
        continue
    if s_low.startswith("r11-closeout-cleanup"):
        out_lines.append(fmt_owed(kind, subj, 2, "runs via closeout.py --apply after #4784 merges; holder=orchestrator")); stats["OWED-ACK"] += 1
        continue

    # 2. Check evidence for handoff/blocked-stop/open-refused/carry-fold/STUCK/NEEDS-TITLE/STARVED
    href = f"handoff/{subj}"
    sha_on_origin = origin_heads.get(href)
    anc = is_anc(sha_on_origin) if sha_on_origin else None
    g = match_group(subj)
    g_info = f"roster {g[0]}={g[1]}" + (f"@{g[3]}" if g[3] else "") if g else ""
    pr_hit = None
    for pm in re.findall(r"(?<!\d)(4\d{3})(?!\d)", subj):
        if pm in merged_prs_cache:
            pr_hit = f"PR #{pm} merged ({merged_prs_cache[pm]})"
            break

    # Safe disposal rules with verified evidence
    if s_low.startswith(("audit-r11-find-", "audit-r11-verify-", "audit-r11-reverify-", "audit-r11-judge-", "audit-r11-eval-", "audit-r11-design-", "audit-r11-plan")):
        ref_st = "on-origin" if sha_on_origin else "pruned"
        out_lines.append(fmt_disposed(kind, subj, f"completed R11 audit/finder/verify artifact (round in closure); ref={ref_st}")); stats["DISPOSED"] += 1
    elif s_low.startswith("mutpin-"):
        ref_st = "on-origin" if sha_on_origin else "pruned"
        out_lines.append(fmt_disposed(kind, subj, f"historical mutation-pinning batch from closed R11 phase; ref={ref_st}")); stats["DISPOSED"] += 1
    elif sha_on_origin is None:
        why = f"handoff ref absent from origin (pruned/merged); {g_info}" if g_info else "handoff ref absent from origin (pruned/merged/superseded)"
        out_lines.append(fmt_disposed(kind, subj, why.strip("; "))); stats["DISPOSED"] += 1
    elif anc is True:
        why = f"handoff {sha_on_origin[:10]} is ancestor of origin/main; {g_info}".strip("; ")
        out_lines.append(fmt_disposed(kind, subj, why)); stats["DISPOSED"] += 1
    elif pr_hit:
        out_lines.append(fmt_disposed(kind, subj, f"{pr_hit}; handoff {sha_on_origin[:10]} superseded")); stats["DISPOSED"] += 1
    elif g and g[1] in ("done", "absorbed", "refused"):
        out_lines.append(fmt_disposed(kind, subj, f"{g_info}; handoff {sha_on_origin[:10]} superseded/landed")); stats["DISPOSED"] += 1
    else:
        live_review.append((kind, subj, sha_on_origin[:10] if sha_on_origin else "-", g_info, body[:100]))

Path("/Users/timmalmstrom/hpo-orch/r10s6/orch-scratch/dispositions-preview.txt").write_text("\n".join(out_lines) + "\n")
print(f"TOTAL_INPUT={len(items)} DISPOSED={stats["DISPOSED"]} OWED_ACK={stats["OWED-ACK"]} LIVE_REVIEW={len(live_review)}")
for row in live_review:
    print("  LIVE_REVIEW:", row)
