#!/usr/bin/env python3
"""D13-s3 / round 13 -- the number behind each finding, its control, leave-one-out and perturbation.

METRICS (one block per finding, all over the pull requests merged 2026-12-12T14:15:42Z ..
2026-12-31T19:15:35Z unless a RESULT says otherwise; seconds are completed_at - started_at):
  mainrow   merges whose merge commit is on main but not first-parent, and governance_cost.py's
            `main` row with them present (delivered) and credited to their landing commit.
  gov       governance_cost.py's governance share under its GOV, and under GOV plus the jobs
            tools/ci/gate.py MACHINERY_JOBS names as grading the process, never the product.
  cancelled dora_keys.py's two main-side failure rates, against the same reds over the ci.yml
            push runs whose `gate` concluded success or failure (merge_state, cancelled = unmeasured).
  late      merges whose head-keyed red names change when only check runs started by mergedAt are
            read; the control reads every attempt with no cut, so only the cut is left to move it.
  pins      mutation-pins seconds, the share of executions cancelled before they ended, and the
            seconds per bot commit "ci: pin killed mutants" whose parent is a measured head.
KEY: the delivered check run (name, times, suite, conclusion), never a workflow's text.
HOOKS: governance_cost main/GOV/seconds/executions/on_main, dora_keys merge_state/cfr_keyings/
latest_by_name, gate.MACHINERY_JOBS.
COMMAND (repo root; ciwindow.py first fills the cache):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/findings.py [block ...]
PERTURBATION: printed as `*_perturbed` beside each number, applied in memory.
EXPECTED: REPORT.md's table (closed window; re-runs GitHub adds later can move a head's latest run).
BASELINE 9b111749ab. MACHINE: any, no CPU claim.
"""
import collections
import contextlib
import importlib
import io
import re
import subprocess
import sys

import ciwindow as W
W.install()
L = W.L
G = importlib.import_module("governance_cost")
D = importlib.import_module("dora_keys")
sys.path.insert(0, str(W.ROOT / "tools/ci"))
import gate  # noqa: E402

fp = W.first_parent()
held = {s for s, _ in fp}
window = [s for s, t in fp if W.START <= t <= W.END]
prs = L.merged_prs(W.START)
win = {n: p for n, p in sorted(prs.items()) if W.START <= p["mergedAt"] <= W.END}
DAY = lambda n: win[n]["mergedAt"][:10]
ratio = lambda a, b: round(a / b, 3) if b else "n/a"


def loo(name, cells, best=max):
    """cells {day: (k, n)}: the range across days and the aggregate without the most favourable one."""
    k, n = (sum(c[i] for c in cells.values()) for i in (0, 1))
    per = [a / b for a, b in cells.values() if b]
    drops = [(k - a) / (n - b) for a, b in cells.values() if n > b]
    L.result(f"{name}_cells", len(per))
    L.result(f"{name}_min", round(min(per), 3))
    L.result(f"{name}_max", round(max(per), 3))
    L.result(f"{name}_drop_most_favourable", round(min(drops) if best is max else max(drops), 3))


def capture(fn):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn()
    return dict(re.findall(r"^RESULT (\S+)=(\S+)", buf.getvalue(), re.M))


def mainrow():
    real_git = L.git
    L.git = lambda *a, **k: real_git(*[W.BASE if x == "origin/main" else x for x in a], **k)
    inside = [n for n, p in win.items() if p["baseRefName"] == "main" and p["mergeCommit"]["oid"] not in held]
    on = [n for n in inside if subprocess.run(["git", "merge-base", "--is-ancestor", win[n]["mergeCommit"]["oid"], W.BASE]).returncode == 0]
    L.result("mainrow_merges_landed_inside_another", len(on))
    print("  pull requests", on)
    L.result("mainrow_merge_commits_not_on_main_at_all", len(inside) - len(on))
    L.result("mainrow_delivered", capture(G.main)["main_governance_seconds_mean"], "s/merge")
    keep = L.merged_prs
    order = {s: i for i, (s, _) in enumerate(fp)}  # newest first: the landing commit is the oldest holder
    landing = lambda n: max((s for s in L.git(
        "rev-list", "--ancestry-path", f"{win[n]['mergeCommit']['oid']}..{W.BASE}").split() if s in order), key=order.get)
    fix = {n: {**win[n], "mergeCommit": {"oid": landing(n)}} for n in on}
    L.merged_prs = lambda *a, **k: {**keep(*a, **k), **fix}
    r = capture(G.main)
    L.merged_prs = keep
    for k in ("main_governance_seconds_mean", "main_gate_seconds_mean", "main_governance_share"):
        L.result(f"mainrow_perturbed_{k}", r[k])
    L.git = real_git


def gov():
    seen = {p["headRefOid"] for p in win.values()} | held
    rows = {"head": {n: G.executions(p["headRefOid"]) for n, p in win.items()}}
    rows["earlier_heads"] = {n: G.earlier(n, seen) for n in win}
    machinery = {L.bare(j) for j in gate.MACHINERY_JOBS}
    L.result("gov_machinery_jobs_outside_GOV", ",".join(sorted(machinery - G.GOV)))
    real = set(G.GOV)
    main_rows = [G.on_main(s) for s in window]
    for arm, s in (("delivered", real), ("perturbed", real | machinery)):
        G.GOV = s
        tot = [0, 0]
        for name, listings in (*((k, v.values()) for k, v in rows.items()), ("main", main_rows)):
            g, t = map(sum, zip(*map(G.seconds, listings)))
            tot[0] += g
            tot[1] += t
            L.result(f"gov_{name}_share_{arm}", ratio(g, g + t))
        L.result(f"gov_all_share_{arm}", ratio(tot[0], sum(tot)))
        L.result(f"gov_all_seconds_{arm}", round(tot[0] / len(win)), "s/merge")
    cells = collections.defaultdict(lambda: [0, 0])
    for n in win:
        both = rows["head"][n] + rows["earlier_heads"][n]
        G.GOV = machinery - real
        g, t = G.seconds(both)
        cells[DAY(n)][0] += g
        cells[DAY(n)][1] += g + t
    G.GOV = real
    L.result("gov_omitted_share_of_pr_seconds", ratio(*map(sum, zip(*cells.values()))))
    loo("gov_omitted_share", cells)


def cancelled():
    pushes = {}
    for r in sorted(W.day_runs(), key=lambda r: r["created_at"]):
        if r["event"] == "push" and r["head_branch"] == "main" and D.workflow(r) == "ci.yml" and W.START <= r["created_at"] <= W.END:
            pushes[r["head_sha"]] = r
    concl = collections.Counter(r["conclusion"] for r in pushes.values())
    print("  latest ci.yml push run per main head:", dict(concl))
    red = concl["failure"]
    L.result("cancelled_main_heads", len(pushes))
    L.result("cancelled_main_heads_cancelled", concl["cancelled"])
    L.result("cancelled_cfr_ci_delivered", D.rate(red, len(pushes)))
    L.result("cancelled_cfr_ci_perturbed", D.rate(red, red + concl["success"]))
    states, days = {}, {}
    drop = set(D.load_exclusions(root=str(W.ROOT)))
    for n, p in win.items():
        mc = p["mergeCommit"]["oid"]
        if mc not in pushes:
            continue
        own = D.latest_by_name(r for r in L.check_runs(mc) if r["check_suite"]["id"] == pushes[mc]["check_suite_id"])
        names = {k for k, r in own.items() if D.red(r)}
        g = (own.get("gate") or {}).get("conclusion")
        states[n] = (D.merge_state(names, g, drop), g)
    f = sum(s == "failed" for s, _ in states.values())
    ok = sum(s == "passed" for s, _ in states.values())
    fc = sum(s == "failed" and g in ("success", "failure") for s, g in states.values())
    L.result("cancelled_merges", len(states))
    L.result("cancelled_failed_whose_gate_was_cancelled", f - fc)
    L.result("cancelled_unmeasured_whose_gate_was_cancelled", sum(s == "unmeasured" and g == "cancelled" for s, g in states.values()))
    L.result("cancelled_cfr_merge_keyed_delivered", D.rate(f, f + ok))
    L.result("cancelled_cfr_merge_keyed_perturbed", D.rate(fc, fc + ok))
    L.result("cancelled_delivered_over_perturbed", round(f / (f + ok) / (fc / (fc + ok)), 2))
    cells = collections.defaultdict(lambda: [0, 0])
    for n, (s, g) in states.items():
        if s == "failed":
            cells[DAY(n)][1] += 1
            cells[DAY(n)][0] += g not in ("success", "failure")
    loo("cancelled_share_of_failed", cells)


def late():
    moved = control = gates = gates_at_merge = 0
    cells = collections.defaultdict(lambda: [0, 0])
    for n, p in win.items():
        every = L.check_runs(p["headRefOid"], True)
        red = lambda runs: {k for k, r in D.latest_by_name(runs).items() if D.red(r)}
        delivered = red(L.check_runs(p["headRefOid"]))
        at_merge = red(r for r in every if (r["started_at"] or "9") <= p["mergedAt"])
        control += delivered != red(every)
        differs = delivered != at_merge
        moved += differs
        gates += "gate" in delivered
        gates_at_merge += "gate" in at_merge
        cells[DAY(n)][0] += differs
        cells[DAY(n)][1] += 1
    L.result("late_merges_whose_red_set_moves", moved)
    L.result("late_share_of_merges", ratio(moved, len(win)))
    L.result("late_null_control_all_attempts_without_the_cut", control)
    L.result("late_gate_reds_delivered", gates)
    L.result("late_gate_reds_perturbed_cut_at_the_merge", gates_at_merge)
    loo("late_share", cells)


def pins():
    seen = {p["headRefOid"] for p in win.values()} | held
    execs, commits = [], {}
    for n, p in win.items():
        for r in (G.executions(p["headRefOid"]), G.earlier(n, seen)):
            execs += [(n, c) for c in r]
        for pg in L.api(f"{W.R}/pulls/{n}/commits?per_page=100", True):
            commits.update({c["sha"]: c["message"].splitlines()[0] for c in pg})
    total = sum(G.dur(c) for _, c in execs)
    mine = [(n, c) for n, c in execs if L.bare(c["name"]).startswith("mutation-pins")]
    sec = sum(G.dur(c) for _, c in mine)
    cut = [(n, c) for n, c in mine if c["conclusion"] == "cancelled"]
    by_head = collections.Counter()
    for _, c in mine:
        by_head[c["head_sha"]] += G.dur(c)
    bot = [s for s, m in commits.items() if m.startswith("ci: pin killed mutants")]
    parents = {L.git("rev-parse", "-q", "--verify", s + "^1").strip() for s in bot}
    L.result("pins_seconds_per_merge", round(sec / len(win)), "s/merge")
    L.result("pins_share_of_pr_seconds", ratio(sec, total))
    L.result("pins_executions", len(mine))
    L.result("pins_executions_cancelled", len(cut))
    L.result("pins_cancelled_seconds_share", ratio(sum(G.dur(c) for _, c in cut), sec))
    other = [c for _, c in execs if not L.bare(c["name"]).startswith("mutation-pins")]
    L.result("pins_null_control_other_jobs_cancelled_seconds_share",
             ratio(sum(G.dur(c) for c in other if c["conclusion"] == "cancelled"), sum(map(G.dur, other))))
    week = [(n, c) for n, c in mine if DAY(n) >= "2026-12-24"]
    L.result("pins_executions_merged_since_12_24", len(week))
    L.result("pins_cancelled_seconds_share_since_12_24", ratio(
        sum(G.dur(c) for _, c in week if c["conclusion"] == "cancelled"), sum(G.dur(c) for _, c in week)))
    L.result("pins_share_of_pr_seconds_since_12_24", ratio(
        sum(G.dur(c) for _, c in week), sum(G.dur(c) for n, c in execs if DAY(n) >= "2026-12-24")))
    lost = collections.defaultdict(lambda: [0, 0])
    for n, c in mine:
        lost[DAY(n)][1] += G.dur(c)
        lost[DAY(n)][0] += G.dur(c) * (c["conclusion"] == "cancelled")
    loo("pins_cancelled_share", lost)
    L.result("pins_cancelled_seconds_share_perturbed_largest_pull_request_dropped", (lambda top: ratio(
        sum(G.dur(c) for n, c in cut if n != top), sum(G.dur(c) for n, c in mine if n != top)))(
        max({n for n, _ in mine}, key=lambda m: sum(G.dur(c) for n, c in cut if n == m))))
    L.result("pins_heads_measured", len(by_head))
    L.result("pins_bot_commits", len(bot))
    landed = [s for s in by_head if s in parents]
    L.result("pins_heads_whose_pins_landed", len(landed))
    L.result("pins_seconds_share_on_landed_heads", ratio(sum(by_head[s] for s in landed), sec))
    L.result("pins_seconds_per_bot_commit", round(sec / max(1, len(bot))), "s")
    cells = collections.defaultdict(lambda: [0, 0])
    for n, c in execs:
        cells[DAY(n)][1] += G.dur(c)
        cells[DAY(n)][0] += G.dur(c) * L.bare(c["name"]).startswith("mutation-pins")
    loo("pins_share", cells)
    top = collections.Counter()
    for n, c in mine:
        top[n] += G.dur(c)
    print("  most by pull request:", [(n, round(v)) for n, v in top.most_common(6)])
    L.result("pins_share_perturbed_without_the_largest_pull_request", ratio(
        sec - top.most_common(1)[0][1], total - sum(G.dur(c) for n, c in execs if n == top.most_common(1)[0][0])))


if __name__ == "__main__":
    for b in sys.argv[1:] or ["mainrow", "gov", "cancelled", "late", "pins"]:
        print(f"== {b} ==")
        globals()[b]()
    L.footer()
