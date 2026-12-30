#!/usr/bin/env python3
"""objective_r12.py -- every term of round 12's objective record (decision 0018) in one go.

  python3 objective_r12.py --repo WT --out DIR [--until SHA] [--roster REF] [--records-ref REF] [--jobs N] [--reuse] [--all-runs]

WT is a full-history checkout at the tree to measure, with every origin head and tag fetched (the verdict bus is refs).
It runs the tracked enumerators at the same time (regret, operation, generality are the long ones: about 8 minutes on four
cores), keeps each one's whole output in DIR/logs, and writes DIR/OBJECTIVE.json. A term gets a `value` only from the line
its enumerator printed; a line that says unread, or a read this file names a reason to doubt, becomes `no_read` with that text.
Needs GITHUB_TOKEN for product_green only: one listing and one call per concluded CI run of main (about 30), or every run of the round
with --all-runs (about 1,600). Without --all-runs the report's runner_s line, no term, is cut from its log: it would count too little. --reuse keeps the logs already in DIR/logs. Exit 1 when an enumerator failed unexpectedly.
"""
import argparse, collections, concurrent.futures as cf, csv, json, os, re, subprocess, sys, time
from pathlib import Path

GH, ROSTER = "tvofi/heatpump_optimizer", "dev/programme/rosters/wave-r12-groups.json"
SEED = "dev/audit/rounds/round11/product-reads/"
FROM = "v11.0.0"
# check_scopes.py --round 13 takes as builder a group a carry may still go to, or a card of round 13's evaluation. Every round 12 group that
# would fit (R12-CLOSEOUT-CLEANUP, R12-OWNER-BUG-CAUSE) is carries-open and refused, so these are cards round 13's evaluator has to write.
CARD = {"escapes": "E13-ESCAPE-FIELDS", "unowned": "E13-ESCAPE-FIELDS", "injected": "E13-CAUSE-PER-BUG", "coverage": "E13-FINDER-RECORDS", "unexamined": "E13-FINDER-RECORDS",
        "closure_slip": "E13-FINDER-RECORDS", "tokens_per_change": "E13-TOKEN-LEDGER"}
PRODUCE = '''import sys
from pathlib import Path
repo, out, roster, gh = sys.argv[1:5]
sys.path[:0] = [f"{repo}/tools/audit/seat", f"{repo}/tools/ci"]
import ghapi, round_metrics
unread = set()
def paginate(path, params):  # round_metrics.py produce, cut to what a term reads: main's push runs, and the jobs of the concluded ones
    if path.endswith("/ci.yml/runs"):
        runs = ghapi.paginate(path, {**params, "event": "push", "branch": "main"})
        unread.update(str(r["id"]) for r in runs if r["conclusion"] not in round_metrics.CONCLUDED)
        return runs
    return [] if path.split("/")[-2] in unread else ghapi.paginate(path, params)
(Path(out) / "jobs").mkdir(parents=True, exist_ok=True)
notes = round_metrics.produce(Path(out), Path(repo), gh, roster, paginate)
print("\\n".join(notes) or "produce ok"); sys.exit(bool(notes))
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--repo", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--until", default="HEAD"); ap.add_argument("--roster", default="origin/handoff/audit-r12-roster")
    ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--reuse", action="store_true"); ap.add_argument("--all-runs", action="store_true")
    a = ap.parse_args()
    repo, out = Path(a.repo).resolve(), Path(a.out).resolve()
    logs, sc = out / "logs", out / "sc"
    logs.mkdir(parents=True, exist_ok=True); (sc / "jobs").mkdir(parents=True, exist_ok=True)
    git = lambda *c: subprocess.run(["git", "-C", str(repo), *c], capture_output=True, text=True, check=True).stdout.strip()
    if git("rev-parse", "--is-shallow-repository") == "true":
        sys.exit("REFUSE: a shallow clone; fetch the whole history")
    head, rsha = git("rev-parse", a.until + "^{commit}"), git("rev-parse", a.roster + "^{commit}")
    if head != git("rev-parse", "HEAD"):
        sys.exit("REFUSE: --until is not the checkout's HEAD; the tree reads and the window would differ")
    iso = lambda s: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(int(git("show", "-s", "--format=%ct", s + "^{commit}"))))
    t0, t1, n = iso(FROM), iso(head), git("rev-list", "--first-parent", "--merges", "--count", f"{FROM}..{head}")
    roster_at = f"{rsha}:{ROSTER}"
    groups = json.loads(git("show", roster_at)); groups = groups if isinstance(groups, list) else groups["groups"]

    # round 11's seed ledger names lines of its own tree: give each row the lines the site has now
    key = lambda c: re.sub(r":\d+ ", " ", c)
    cells = collections.defaultdict(list)
    for c in subprocess.run([sys.executable, "tools/audit/enumerate.py", "d16-writes", "--cells"], cwd=repo, capture_output=True, text=True, check=True).stdout.splitlines():
        cells[key(c)].append(c)
    rows = []
    for l in (repo / SEED / "operation.tsv").read_text().splitlines():
        if l and not l.startswith("#"):
            cell, check = l.split("\t")
            if key(cell) not in cells:
                sys.exit(f"REFUSE: no write or hold site is now {key(cell)}")
            rows += [f"{c}\t{check}" for c in cells[key(cell)]]
    op = out / "operation.tsv"
    op.write_text("# `product_reads.py operation` ledger: round 11's seed rows at the sites of the measured tree.\n" + "\n".join(rows) + "\n")
    (out / "produce_main.py").write_text(PRODUCE)
    py = [sys.executable, "-I"]
    produce = ([*py, "tools/audit/seat/round_metrics.py", "produce", "--dir", str(sc), "--repo", ".", "--gh-repo", GH, "--roster-ref", a.roster]
               if a.all_runs else [sys.executable, str(out / "produce_main.py"), str(repo), str(sc), a.roster, GH])
    cmds = {
        "regret": [*py, "tools/audit/regret_oracle.py", "grid", "--repo", ".", "--jobs", str(a.jobs)],
        "operation": [*py, "tools/audit/product_reads.py", "operation", "--ledger", str(op), "--repo", ".", "--jobs", "1"],
        "generality": [*py, "tools/audit/product_reads.py", "generality", "--ledger", SEED + "generality.tsv", "--repo", ".", "--jobs", "1"],
        "population": [*py, "tools/audit/check_scopes.py", "--repo", ".", "--ref", head, "--population"],
        "ledger": [*py, "tools/audit/seat/loop_ledger.py", "--repo", ".", "--roster-ref", a.roster],
        "flow": [*py, "tools/audit/seat/flow_metrics.py", "--repo", ".", "--tree", head, "--window", f"{t0}..{t1}", "--roster", roster_at, "--prefix", "R12-"],
        "strength": [*py, "tools/audit/seat/review_strength.py", "--repo", ".", "--tree", head, "--window", f"r12={t0}..{t1}", "--roster", roster_at],
        "merges": [*py, "tools/audit/machinery_ratchet.py", "--measure", "--repo", ".", "--head", head, "--window", n],
        "tokens": [*py, "tools/audit/seat/token_ledger.py", "collect", "--cloud-repo", ".", "--out", str(sc / "tokens.tsv")],
        "produce": produce,
    }
    report = [*py, "tools/audit/seat/round_metrics.py", "report", "--dir", str(sc), "--repo", ".", "--round", "12"]
    home = [(str(out), "<out>"), (str(repo), "<repo>"), (sys.executable, "python3"), (os.path.expanduser("~"), "<home>")]
    def clean(s):
        for x, y in home:
            s = s.replace(x, y)
        return s
    def run(item):
        name, cmd = item; f = logs / f"{name}.txt"
        if a.reuse and f.exists() and re.search(r"^rc=0 ", f.read_text(), re.M):
            return name, f.read_text()
        s = time.time(); p = subprocess.run(cmd, cwd=repo, capture_output=True, text=True)
        txt = clean(f"$ {' '.join(cmd)}\n{p.stdout}{p.stderr}rc={p.returncode} secs={time.time() - s:.0f}\n")
        if name == "report" and not a.all_runs:
            txt = re.sub(r"^runner_s .*\n", "", txt, flags=re.M)
        f.write_text(txt); print(f"{name} rc={p.returncode} {time.time() - s:.0f}s", flush=True)
        return name, txt
    with cf.ThreadPoolExecutor(len(cmds)) as ex:
        L = dict(ex.map(run, cmds.items()))
    (logs / "report.txt").unlink(missing_ok=True)
    L["report"] = run(("report", report))[1]
    failed = [k for k, v in L.items() if "\nrc=0 " not in v]

    line = lambda log, pat: next((m for l in L[log].splitlines() if (m := re.search(pat, l))), None)
    shown = lambda log, start: next((l for l in L[log].splitlines() if l.startswith(start)), f"(no line {start!r}; rc not 0)")
    sh = lambda c: clean(" ".join(c)).replace(" -I ", " ", 1)
    rep = "python3 tools/audit/seat/round_metrics.py report --dir <produced> --repo . --round 12"
    after = f"after `round_metrics.py produce --dir <produced> --repo . --gh-repo {GH} --roster-ref {rsha}`" + ("" if a.all_runs else ", its listing cut to main's push runs and its job listings to the concluded ones")
    no = lambda why, would, **k: {"no_read": why, "would_read": would, "builder": "", **k}
    mr = json.loads(next(l for l in L["merges"].splitlines() if l.startswith("{")))
    prod = {"production_merges_in_window": mr["production"], "machinery_merges_in_window": mr["machinery"], "record_merges_in_window": mr["record"], "command": sh(cmds["merges"])}
    T = {}

    m = line("regret", r"^RESULT read=regret universe=(\d+) examined=(\d+) value=([\d.]+)")
    T["regret"] = ({"value": float(m[3]), "enumerator": sh(cmds["regret"]), "counts": f"{m[0]}; {shown('regret', 'MEAN')}",
                    "note": "default plane, --plant-error 1.0 --days 1, as round 11's read. Each cell's band is undecided: thresholds.band_model_gap is null. No install-day read: no bundle is in the tree."}
                   if m else no(shown("regret", "RESULT"), sh(cmds["regret"])))
    m = line("operation", r"^RESULT read=operation universe=(\d+) examined=(\d+) moved=(\d+) reached=(\d+)")
    T["operation"] = ({"value": {"share": round(int(m[2]) / int(m[1]), 4), "examined": int(m[2]), "universe": int(m[1]), "moved": int(m[3]), "reached": int(m[4])},
                       "enumerator": sh(cmds["operation"]).replace("<out>/operation.tsv", "dev/audit/rounds/round12/product-reads/operation.tsv"), "counts": m[0],
                       "note": "the ledger is round 11's seed rows at this tree's lines (this folder's operation.tsv; not in the tree yet). The share says how little is examined, not that the other cells are wrong."}
                      if m else no(shown("operation", "REFUSE"), sh(cmds["operation"])))
    m, lv, pr = line("generality", r"^RESULT read=generality universe=(\d+) examined=(\d+) levels=(\d+) pairs=(\d+) reached-only=(\d+)"), line("population", r"^LEVELS: (\d+)"), line("population", r"^PAIRS: (\d+)")
    T["generality"] = ({"value": {"share": round(int(m[2]) / int(m[1]), 6), "examined": int(m[2]), "universe": int(m[1]), "levels": int(m[3]), "pairs": int(m[4]), "reached_only": int(m[5])},
                        "enumerator": sh(cmds["generality"]), "counts": m[0], "beside": {"denominator": {"levels": int(lv[1]), "pairs": int(pr[1])} if lv and pr else "unread", "command": sh(cmds["population"])},
                        "note": "round 11's seed ledger; no round 12 ledger exists. The defects an owner's install could not have shown are not counted by any command."}
                       if m else no(shown("generality", "REFUSE"), sh(cmds["generality"])))

    sect = L["ledger"].split("\nround 12 (", 1)[-1].split("\nweek ", 1)[0] if "round 12 (" in L["ledger"] else ""
    esc, own, inj = (re.search(p, sect, re.M) for p in (r"^  escapes (\d+) by found_by.*$", r"by owned_by (\{.*\})$", r"^  injected (\d+) .*$"))
    # a report by the owner or an outside user counts (0018 section 5), but loop_ledger.py takes only `source: outside`, a HOTFIX name or kind bug/hotfix
    cand = [g["group"] for g in groups if g.get("source") == "user" and g.get("kind") in ("defect", "fix") and not g.get("found_by")
            and any(f.startswith(("custom_components/", "blueprints/")) for f in g.get("files") or [])]
    ledger = sh(cmds["ledger"])
    if esc and not cand:
        T["escapes"] = {"value": int(esc[1]), "enumerator": ledger, "counts": esc[0].strip()}
        T["unowned"] = {"value": len(re.findall(r"none", own[1])) and int(re.search(r"none\D+(\d+)", own[1])[1]), "enumerator": ledger, "counts": esc[0].strip()}
    else:
        why = (f"the ledger prints `{esc[0].strip() if esc else 'escapes unread'}`, and that is no count of the reports: it takes a group for an escape only by `source: outside`, a HOTFIX name or "
               f"kind bug/hotfix, and {len(cand)} product groups of kind defect or fix carry `source: user` with no found_by and no owned_by. Whether each is a defect of a released version is a ruling per group, which nobody has recorded")
        would = f"{ledger}, once each group under `beside.unclassified` carries `source: outside` with found_by and owned_by, or is ruled no escape"
        T["escapes"] = no(why, would, beside={"ledger_prints": esc[0].strip() if esc else None, "unclassified": cand})
        T["unowned"] = no("reads off `escapes`' owned_by, and escapes is not read; the printed 0 is an empty set, not a set with owners", would)
    bugs = line("ledger", r"^bugs injected .*$")
    if T["escapes"].get("value") is not None and inj:
        T["injected"] = {"value": round(100 * int(inj[1]) / mr["production"], 1), "enumerator": ledger, "counts": f"{inj[0].strip()}; {mr['production']} production merges"}
    else:
        T["injected"] = no("the escapes it reads off are not read; for the finders' bugs the ledger prints `" + (bugs[0] if bugs else "nothing") + "`",
                           "a cause per bug, from the root-cause seat, and the merge time of that cause against this window and the last", by_hand=causes(groups, git, mr["production"], head))

    m = line("report", r"^product_green (\d+)/(\d+) = .*$")
    T["product_green"] = {"value": round(int(m[1]) / int(m[2]), 4), "enumerator": rep, "counts": m[0], "note": f"{after}. thresholds.product_green_floor is 0.9. {shown('report', 'restore')}"} if m else no(shown("report", "product_green"), rep)
    m = line("report", r"^coverage (\d+)/(\d+) dimensions at 1.*$")
    T["coverage"] = {"value": round(int(m[1]) / int(m[2]), 4), "enumerator": rep, "counts": m[0]} if m else no(
        shown("report", "coverage") + "; the test-coverage floors of tests/coverage_budgets.json are another measure and not this term", rep + ", once the round's finder reports are on main as dev/audit/rounds/round12/reports-*.json")
    m = line("report", r"^unexamined (\d+)/(\d+) = .*$")
    T["unexamined"] = {"value": round(int(m[1]) / int(m[2]), 4), "enumerator": rep, "counts": m[0]} if m else no(
        shown("report", "unexamined"), rep + ", once the finder reports, which carry baseline_sha, are on main", beside=prod)
    f, s = line("flow", r"first-pass yield (\d+)/(\d+).*$"), line("strength", r"^  all .*first-pass (\d+)/(\d+)")
    T["first_pass"] = {"value": {"flow_metrics": round(int(f[1]) / int(f[2]), 4), "review_strength": round(int(s[1]) / int(s[2]), 4)}, "enumerator": sh(cmds["flow"]), "second_enumerator": sh(cmds["strength"]),
                       "counts": {"flow_metrics": f[0], "review_strength": " ".join(s[0].split())}, "note": "the two scripts count different pull requests; both are carried and neither is chosen"} if f and s else no("an enumerator printed no line", sh(cmds["flow"]))
    m = line("report", r"^lead_time production p50 ([\d.]+) h p90 ([\d.]+) h .*$")
    T["lead_time"] = {"value": {"p50_h": float(m[1]), "p90_h": float(m[2])}, "enumerator": rep, "counts": m[0], "note": after, "beside": {"machinery": shown("report", "lead_time machinery")}} if m else no(shown("report", "lead_time production"), rep)
    m = line("report", r"^closure_slip ([\d.]+) days per day.*$")
    T["closure_slip"] = {"value": float(m[1]), "enumerator": rep, "counts": m[0]} if m else no(shown("report", "closure_slip"), rep + ", once dev/audit/rounds/round12/JUDGE.json, whose first commit opens the register, is on main")
    m = line("report", r"^tokens ([\d.,]+)\S* per production merge.*$")
    T["tokens_per_change"] = {"value": float(m[1].replace(",", "")), "enumerator": rep, "counts": m[0]} if m else no(
        f"{shown('report', 'tokens')}; the collector here prints `{next((l for l in L['tokens'].splitlines() if l.startswith('token_ledger:')), 'nothing')}`",
        "token_ledger.py collect over the transcripts of the orchestrator, the local seats and the cloud seats, into <produced>/tokens.tsv; then " + rep)

    for t, row in T.items():
        if "no_read" in row:
            row["builder"] = "card:" + CARD.get(t, "E13-RERUN-" + t.upper().replace("_", "-"))
    order = json.loads(git("show", f"{head}:dev/audit/config/objective.json"))["terms"]
    rec = {"_rule": "Round 12's objective record, decision 0018 section 6: per term of dev/audit/config/objective.json either a `value` with the `enumerator`, a command on a tracked script, that printed it, or `no_read` with `would_read` and `builder`. "
                    "A `by_hand` or `beside` block is no value. Written before the round's closeout stamp, so the window is open at its upper end.",
           "round": 12,
           "window": {"from": FROM, "from_sha": git("rev-parse", FROM + "^{commit}"), "from_time": t0, "until": "the measured tree", "until_sha": head, "until_time": t1,
                      "why": f"0018 section 2: from the last closeout stamp to this round's own; {n} first-parent merges ({mr['production']} production, {mr['machinery']} machinery, {mr['record']} record). round_metrics.py reads its lines off origin/main, at {git('rev-parse', 'origin/main')}"},
           "roster": {"ref": roster_at, "groups": len(groups)}, "tree": head, "terms": {t: T[t] for t in order}}
    (out / "OBJECTIVE.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    for t in order:
        print(f"{t}: {json.dumps(T[t]['value']) if 'value' in T[t] else 'NO-READ'}")
    print("FAILED " + ", ".join(failed) if failed else "ALL READS ANSWERED"); return bool(failed)


def causes(groups, git, production, head):
    """The roster's cause per bug set against 0018's window (a cause merged in this window or the last one)."""
    when, tally, shared, many = {}, collections.Counter(), 0, 0
    lo, mid = (int(git("show", "-s", "--format=%ct", t + "^{commit}")) for t in ("v10.0.0", FROM))
    for g in groups:
        cs = [(b.get("caused_by") or {}).get("cause") for b in (g.get("bugs") or {}).values()]
        many += len(cs) > 1; shared += len(cs) > 1 and len(set(cs)) == 1
        for c in cs:
            if c and c.startswith("#") and c not in when:
                got = git("log", "--format=%ct", "-E", "--grep", f"^Merge pull request {c} |\\({c}\\)$", head).split()
                when[c] = int(got[-1]) if got else None
            t = when.get(c)
            tally["no pull request named" if not (c or "").startswith("#") else "not found" if t is None else "before the last window" if t < lo else "last window" if t < mid else "this window"] += 1
    k = tally["this window"] + tally["last window"]
    return {"bugs_by_when_their_cause_merged": dict(tally), "per_100_production_merges": round(100 * k / production, 1), "groups_with_more_than_one_bug": many, "of_them_with_one_cause_for_all": shared,
            "why_no_value": "the causes were blamed per group from files, not judged per bug"}


if __name__ == "__main__":
    sys.exit(main())
