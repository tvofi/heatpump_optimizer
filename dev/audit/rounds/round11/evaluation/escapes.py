#!/usr/bin/env python3
"""Check the by-hand escapes ledger against the roster and print what it counts.

Usage: python3 dev/audit/rounds/round11/evaluation/escapes.py --repo . --roster <SHA:PATH> [--ref <graded sha>] [--ledger escapes_hand.tsv] [--next-round-passes r12pre]
       python3 dev/audit/rounds/round11/evaluation/escapes.py --self-test
The matching rule: a roster group is a candidate when it lists a file under custom_components/ or blueprints/ and its
`source` is outside or user, or its `kind` is owner, bug, hotfix or owner-step, or its id holds HOTFIX or OUTSIDE, or its
brief matches REPORT below. Required tab-separated header columns: group, pr, reporter, window, owner, step,
input_not_driven, cause_pr, reporting_pass (`-` for no sweep pass, or a case-sensitive pass token matching PASS_RE such as
`r12pre`). Refuses (rc 1) an empty ledger, a missing required column, a row whose field count differs from the header,
`reporting_pass` outside PASS_RE, a `-` entry in --next-round-passes, an `owner`/`outside` row carrying a next-round
pass, a candidate with no row, a row that is no candidate, a group rowed twice, an owner that is neither `none`, `-` nor
a tracked dimension brief, a window outside in, day0, unreleased, out, and any mismatch between `window == out` and
`owner == -`. Rows with `window == in` and `reporting_pass` in --next-round-passes (default `r12pre`; pass `""` for the
unamended literal reading) are attributed to the next round (decision 0018 section 2, card E12-TRIM-INTAKE-ATTRIBUTION):
excluded from `window=in`, `UNOWNED`, `REPORTERS` and `RCA_TRACKED`, and printed under `window=next_round` and
`NEXT_ROUND_FINDS`. Rows with `window == unreleased` and a next-round pass remain out of `window=in` under either reading
and are listed in `NEXT_ROUND_UNRELEASED` (the card's null control). A proxy for `escapes`, `unowned` and `injected`,
never the terms: the roster records no found-by and no owning dimension, and a brief's cause is the fixer's unless a
root-cause record names it.
"""
import argparse, collections, json, re, subprocess, sys, tempfile
from pathlib import Path

REPORT = re.compile(r"owner[- ]report|outside report|owner request|owner order|owner question|outside pull request|outside contribution"
                    r"|outside user|live user|live defect|live bug|reported by the owner|owner[- ]reported"
                    r"|the owner's (own )?(install|export|house|live)|from his (own )?install|\(owner, 20"
                    r"|found by (the )?R10-|found by the .{0,40}fixer|defect still in main|latent", re.I)
PRODUCT = ("custom_components/", "blueprints/")
REQUIRED_COLS = ("group", "pr", "reporter", "window", "owner", "step", "input_not_driven", "cause_pr", "reporting_pass")
PASS_RE = re.compile(r"^(?:-|[A-Za-z0-9][A-Za-z0-9._-]*)$")
INSTALL_REPORTERS = frozenset(("owner", "outside"))
DEFAULT_NEXT_ROUND_PASSES = "r12pre"


def candidate(g):
    if not any(str(f).startswith(PRODUCT) for f in g.get("files") or []):
        return False
    brief = " ".join(str(g.get("brief")).split())
    return bool(g.get("source") in ("outside", "user") or str(g.get("kind")) in ("owner", "bug", "hotfix", "owner-step")
                or "HOTFIX" in g["group"] or "OUTSIDE" in g["group"] or REPORT.search(brief))


def parse_passes(raw):
    passes = {p.strip() for p in raw.split(",") if p.strip()}
    if "-" in passes:
        return None, "REFUSED --next-round-passes: '-' is not a reporting pass"
    bad = sorted(p for p in passes if not PASS_RE.match(p))
    if bad:
        return None, f"REFUSED --next-round-passes: invalid pass token(s) {','.join(bad)}"
    return passes, None


def evaluate(repo, roster, ref, ledger, next_round_passes):
    git = lambda *x: subprocess.run(["git", "-C", str(repo), *x], capture_output=True, text=True).stdout
    groups = {g["group"]: g for g in json.loads(git("show", roster))["groups"]}
    cands = {k for k, g in groups.items() if candidate(g)}
    with open(ledger, encoding="utf-8") as fh:
        lines = [l.rstrip("\n").split("\t") for l in fh if l.strip() and not l.startswith("#")]
    if not lines:
        return ["REFUSED header: empty ledger", f"CANDIDATES {len(cands)} ROWS 0 REFUSED 1"], 1
    header = lines[0]
    missing = [c for c in REQUIRED_COLS if c not in header]
    if missing:
        return [f"REFUSED header: missing column {c}" for c in missing] + [
            f"CANDIDATES {len(cands)} ROWS 0 REFUSED {len(missing)}"
        ], 1
    bad = []
    rows = []
    for idx, fields in enumerate(lines[1:], start=2):
        if len(fields) != len(header):
            label = fields[0] if fields else f"row {idx}"
            bad.append(f"{label}: expected {len(header)} columns, got {len(fields)}")
            continue
        rows.append(dict(zip(header, fields)))
    seen = collections.Counter(r["group"] for r in rows)
    bad += [f"{k}: rowed {n} times" for k, n in seen.items() if n > 1]
    bad += [f"{k}: a candidate with no row" for k in sorted(cands - set(seen))]
    bad += [f"{k}: a row that is no candidate" for k in sorted(set(seen) - cands)]
    for r in rows:
        if r["window"] not in ("in", "day0", "unreleased", "out"):
            bad.append(f"{r['group']}: window {r['window']}")
        if r["owner"] not in ("none", "-") and not git("ls-tree", "--name-only", ref, f"dev/governance/dimensions/{r['owner']}.md").strip():
            bad.append(f"{r['group']}: owner {r['owner']} is no dimension brief")
        if (r["window"] == "out") != (r["owner"] == "-"):
            bad.append(f"{r['group']}: an `out` row carries owner `-`, and no other row does")
        rpass = r["reporting_pass"]
        if not PASS_RE.match(rpass):
            bad.append(f"{r['group']}: reporting_pass {rpass!r} is invalid")
        elif r["reporter"].strip().lower() in INSTALL_REPORTERS and rpass in next_round_passes:
            bad.append(f"{r['group']}: reporter {r['reporter']} cannot carry next-round pass {rpass}")
    out = [f"REFUSED {b}" for b in bad]
    order = lambda kv: (kv[0] in ("none", "-"), int(kv[0][1:]) if kv[0][1:].isdigit() else 0)
    in_all = [r for r in rows if r["window"] == "in"]
    inw = [r for r in in_all if r["reporting_pass"] not in next_round_passes]
    next_in = [r for r in in_all if r["reporting_pass"] in next_round_passes]
    next_unrel = [r for r in rows if r["window"] == "unreleased" and r["reporting_pass"] in next_round_passes]
    for w, subset in (("in", inw),
                      ("day0", [r for r in rows if r["window"] == "day0"]),
                      ("unreleased", [r for r in rows if r["window"] == "unreleased"]),
                      ("out", [r for r in rows if r["window"] == "out"]),
                      ("next_round", next_in)):
        c = collections.Counter(r["owner"] for r in subset)
        out.append(f"window={w}\trows={sum(c.values())}\t" + " ".join(f"{k}={v}" for k, v in sorted(c.items(), key=order)))
    out.append("NEXT_ROUND_FINDS " + ",".join(r["group"] for r in next_in))
    out.append("NEXT_ROUND_UNRELEASED " + ",".join(r["group"] for r in next_unrel))
    out.append("UNOWNED " + ",".join(r["group"] for r in inw if r["owner"] == "none"))
    out.append("CAUSE_NAMED " + ",".join(f"{r['group']}<-#{r['cause_pr']}({r['window']})" for r in rows if r["cause_pr"] != "-"))
    out.append(f"CAUSES {len({c for r in rows if r['cause_pr'] != '-' for c in r['cause_pr'].split(',')})}")
    out.append(f"REPORTING_PASSES {dict(sorted(collections.Counter(r['reporting_pass'] for r in in_all).items()))}")
    out.append(f"REPORTERS {dict(collections.Counter(r['reporter'] for r in inw))}")
    rca = [l for l in git("ls-tree", "-r", "--name-only", ref, "dev/audit/rca/").split("\n") if l]
    stem = lambda k: re.sub(r"^R1[01]-(HOTFIX-|OUTSIDE-)?", "", k)
    out.append("RCA_TRACKED " + ",".join(r["group"] for r in inw if any(stem(r["group"]) in f for f in rca)))
    out.append(f"CANDIDATES {len(cands)} ROWS {len(rows)} REFUSED {len(bad)}")
    return out, (1 if bad else 0)


def _self_test():
    checks = []
    def ck(name, cond, detail=""):
        checks.append((name, bool(cond), detail))

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        repo = root / "repo"
        repo.mkdir()
        git = lambda *x: subprocess.check_output(["git", "-C", str(repo), *x], text=True).strip()
        git("init", "-q")
        git("config", "user.name", "t")
        git("config", "user.email", "t@t")
        (repo / "dev/governance/dimensions").mkdir(parents=True)
        for d in ("D1", "D2", "D3"):
            (repo / f"dev/governance/dimensions/{d}.md").write_text(f"# {d}\n", encoding="utf-8")
        roster = {"groups": [
            {"group": "R11-HOTFIX-SWEEP-NONE", "files": ["custom_components/a.py"], "kind": "hotfix", "brief": "found"},
            {"group": "R11-HOTFIX-SWEEP-D1", "files": ["custom_components/b.py"], "kind": "hotfix", "brief": "found"},
            {"group": "R11-HOTFIX-SWEEP-UNREL", "files": ["custom_components/c.py"], "kind": "hotfix", "brief": "found"},
            {"group": "R11-HOTFIX-OWNER", "files": ["custom_components/d.py"], "kind": "hotfix", "brief": "owner report"},
            {"group": "R11-HOTFIX-UNRULED", "files": ["custom_components/e.py"], "kind": "hotfix", "brief": "found"},
            {"group": "R11-HOTFIX-CASE", "files": ["custom_components/f.py"], "kind": "hotfix", "brief": "found"},
            {"group": "R11-HOTFIX-OUT", "files": ["custom_components/g.py"], "kind": "hotfix", "brief": "feature"},
        ]}
        (repo / "roster.json").write_text(json.dumps(roster), encoding="utf-8")
        git("add", ".")
        git("commit", "-qm", "init")
        sha = git("rev-parse", "HEAD")

        def run_tsv(name, text, passes="r12pre"):
            p = root / name
            p.write_text(text, encoding="utf-8")
            ps, err = parse_passes(passes)
            if err:
                return [err], 1
            return evaluate(repo, f"{sha}:roster.json", sha, p, ps)

        hdr = "\t".join(REQUIRED_COLS)
        base_rows = [
            "R11-HOTFIX-SWEEP-NONE\t1\tprogramme\tin\tnone\t-\tx\t-\tr12pre",
            "R11-HOTFIX-SWEEP-D1\t2\tprogramme\tin\tD1\tD1.M1\tx\t-\tr12pre",
            "R11-HOTFIX-SWEEP-UNREL\t3\tprogramme\tunreleased\tD2\tD2.M1\tx\t99\tr12pre",
            "R11-HOTFIX-OWNER\t4\towner\tin\tD3\tD3.M1\tx\t-\t-",
            "R11-HOTFIX-UNRULED\t5\tprogramme\tin\tnone\t-\tx\t-\tadhoc",
            "R11-HOTFIX-CASE\t6\tprogramme\tin\tnone\t-\tx\t-\tR12PRE",
            "R11-HOTFIX-OUT\t7\t-\tout\t-\t-\tfeature\t-\tr12pre",
        ]
        # Amended reading (default r12pre)
        lines, rc = run_tsv("full.tsv", hdr + "\n" + "\n".join(base_rows) + "\n", "r12pre")
        ck("amended: rc 0", rc == 0, "\n".join(lines))
        ck("amended: window=in excludes r12pre, keeps owner + unruled + wrong-case",
           "window=in\trows=3\tD3=1 none=2" in lines, str(lines))
        ck("amended: window=next_round holds both released r12pre rows",
           "window=next_round\trows=2\tD1=1 none=1" in lines, str(lines))
        ck("amended: NEXT_ROUND_FINDS lists released r12pre only",
           "NEXT_ROUND_FINDS R11-HOTFIX-SWEEP-NONE,R11-HOTFIX-SWEEP-D1" in lines, str(lines))
        ck("amended: NEXT_ROUND_UNRELEASED lists unreleased r12pre null control",
           "NEXT_ROUND_UNRELEASED R11-HOTFIX-SWEEP-UNREL" in lines, str(lines))
        ck("amended: UNOWNED excludes r12pre, keeps unruled + wrong-case",
           "UNOWNED R11-HOTFIX-UNRULED,R11-HOTFIX-CASE" in lines, str(lines))
        ck("amended: window=out keeps out row even with reporting_pass=r12pre",
           "window=out\trows=1\t-=1" in lines, str(lines))
        ck("amended: REPORTING_PASSES counts all window=in rows",
           "REPORTING_PASSES {'-': 1, 'R12PRE': 1, 'adhoc': 1, 'r12pre': 2}" in lines, str(lines))
        ck("amended: REPORTERS excludes moved r12pre rows",
           "REPORTERS {'owner': 1, 'programme': 2}" in lines, str(lines))

        # Literal unamended reading (--next-round-passes "")
        lit, lrc = run_tsv("full.tsv", hdr + "\n" + "\n".join(base_rows) + "\n", "")
        ck("literal: rc 0", lrc == 0, "\n".join(lit))
        ck("literal: released r12pre rows return to window=in; unreleased stays out",
           "window=in\trows=5\tD1=1 D3=1 none=3" in lit and "window=next_round\trows=0\t" in lit
           and "window=unreleased\trows=1\tD2=1" in lit and "NEXT_ROUND_FINDS " in lit, str(lit))
        ck("literal: UNOWNED includes released r12pre none row",
           "UNOWNED R11-HOTFIX-SWEEP-NONE,R11-HOTFIX-UNRULED,R11-HOTFIX-CASE" in lit, str(lit))

        # Column-order independence (reporting_pass moved before group)
        reordered_cols = ("reporting_pass",) + REQUIRED_COLS[:-1]
        reordered_rows = ["\t".join(r.split("\t")[-1:] + r.split("\t")[:-1]) for r in base_rows]
        rlines, rrc = run_tsv("reorder.tsv", "\t".join(reordered_cols) + "\n" + "\n".join(reordered_rows) + "\n", "r12pre")
        ck("reordered header: same window=in and NEXT_ROUND_FINDS",
           rrc == 0 and "window=in\trows=3\tD3=1 none=2" in rlines
           and "NEXT_ROUND_FINDS R11-HOTFIX-SWEEP-NONE,R11-HOTFIX-SWEEP-D1" in rlines, str(rlines))

        # Schema refusals
        legacy_hdr = "\t".join(REQUIRED_COLS[:-1])
        legacy_rows = ["\t".join(r.split("\t")[:-1]) for r in base_rows]
        llines, llrc = run_tsv("legacy.tsv", legacy_hdr + "\n" + "\n".join(legacy_rows) + "\n")
        ck("missing reporting_pass header refused",
           llrc == 1 and "REFUSED header: missing column reporting_pass" in llines, str(llines))
        elines, elrc = run_tsv("empty.tsv", "# comment only\n")
        ck("empty ledger refused", elrc == 1 and "REFUSED header: empty ledger" in elines, str(elines))
        short_rows = list(base_rows)
        short_rows[0] = "\t".join(short_rows[0].split("\t")[:-1])
        slines, slrc = run_tsv("short.tsv", hdr + "\n" + "\n".join(short_rows) + "\n")
        ck("short row refused", slrc == 1 and any("expected 9 columns, got 8" in l for l in slines), str(slines))
        long_rows = list(base_rows)
        long_rows[0] += "\textra"
        xlines, xlrc = run_tsv("long.tsv", hdr + "\n" + "\n".join(long_rows) + "\n")
        ck("wide row refused", xlrc == 1 and any("expected 9 columns, got 10" in l for l in xlines), str(xlines))

        # reporting_pass domain & install-reporter guard
        for bad_val in ("", " ", " r12pre", "r12pre ", "r12 pre", "--", "-r12", "r12pre,r11", "r12/pre", '"r12pre"'):
            brows = list(base_rows)
            parts = brows[0].split("\t")
            parts[-1] = bad_val
            brows[0] = "\t".join(parts)
            blines, blrc = run_tsv("badpass.tsv", hdr + "\n" + "\n".join(brows) + "\n")
            ck(f"invalid reporting_pass refused: {bad_val!r}",
               blrc == 1 and any("reporting_pass" in l and "invalid" in l for l in blines), str(blines))
        for valid_val in ("-", "r12pre", "r11-s1", "r12.0", "r12_pre"):
            ck(f"valid reporting_pass accepted by PASS_RE: {valid_val!r}", PASS_RE.match(valid_val) is not None)
        for rep in ("owner", "Owner", "outside", "OUTSIDE"):
            grows = list(base_rows)
            parts = grows[3].split("\t")
            parts[2] = rep
            parts[-1] = "r12pre"
            grows[3] = "\t".join(parts)
            glines, glrc = run_tsv("install_sweep.tsv", hdr + "\n" + "\n".join(grows) + "\n")
            ck(f"install reporter {rep!r} with r12pre refused",
               glrc == 1 and any("cannot carry next-round pass r12pre" in l for l in glines), str(glines))

        # CLI --next-round-passes guard
        dash_lines, dash_rc = run_tsv("full.tsv", hdr + "\n" + "\n".join(base_rows) + "\n", "-")
        ck("--next-round-passes '-' refused",
           dash_rc == 1 and "REFUSED --next-round-passes: '-' is not a reporting pass" in dash_lines, str(dash_lines))
        inv_lines, inv_rc = run_tsv("full.tsv", hdr + "\n" + "\n".join(base_rows) + "\n", "r12/pre")
        ck("--next-round-passes invalid token refused",
           inv_rc == 1 and "REFUSED --next-round-passes: invalid pass token(s) r12/pre" in inv_lines, str(inv_lines))

        # Existing invariants still fire
        dlines, drc = run_tsv("dup.tsv", hdr + "\n" + "\n".join(base_rows + [base_rows[0]]) + "\n")
        ck("duplicate row refused", drc == 1 and any("rowed 2 times" in l for l in dlines), str(dlines))
        mlines, mrc = run_tsv("miss.tsv", hdr + "\n" + "\n".join(base_rows[1:]) + "\n")
        ck("missing candidate refused", mrc == 1 and any("candidate with no row" in l for l in mlines), str(mlines))
        nlines, nrc = run_tsv("extra.tsv", hdr + "\n" + "\n".join(base_rows + ["R11-NOPE\t9\tprogramme\tout\t-\t-\tx\t-\t-"]) + "\n")
        ck("non-candidate row refused", nrc == 1 and any("no candidate" in l for l in nlines), str(nlines))
        wlines, wrc = run_tsv("win.tsv", hdr + "\n" + "\n".join(base_rows[:-1] + ["R11-HOTFIX-OUT\t7\t-\tbogus\t-\t-\tx\t-\t-"]) + "\n")
        ck("invalid window refused", wrc == 1 and any("window bogus" in l for l in wlines), str(wlines))
        olines, orc = run_tsv("owner.tsv", hdr + "\n" + "\n".join(["R11-HOTFIX-SWEEP-NONE\t1\tprogramme\tin\tD99\t-\tx\t-\t-"] + base_rows[1:]) + "\n")
        ck("unknown owner brief refused", orc == 1 and any("no dimension brief" in l for l in olines), str(olines))
        flines, frc = run_tsv("outowner.tsv", hdr + "\n" + "\n".join(base_rows[:-1] + ["R11-HOTFIX-OUT\t7\t-\tout\tD1\t-\tx\t-\t-"]) + "\n")
        ck("out row with non-dash owner refused", frc == 1 and any("owner `-`" in l for l in flines), str(flines))

    failed = [c for c in checks if not c[1]]
    for name, ok, detail in failed:
        print(f"FAIL {name}: {detail}")
    print(f"escapes self-test: {len(checks)} checks, {len(failed)} failed")
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--roster")
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--ledger", default=str(Path(__file__).with_name("escapes_hand.tsv")))
    ap.add_argument("--next-round-passes", default=DEFAULT_NEXT_ROUND_PASSES,
                    help="comma-separated owner-ruled pre-round intake passes attributed to the next round (empty for literal reading)")
    a = ap.parse_args(argv)
    if a.self_test:
        sys.exit(_self_test())
    if not a.roster:
        ap.error("--roster is required unless --self-test is given")
    passes, err = parse_passes(a.next_round_passes)
    if err:
        print(err)
        sys.exit(1)
    lines, rc = evaluate(a.repo, a.roster, a.ref, a.ledger, passes)
    for line in lines:
        print(line)
    sys.exit(rc)


if __name__ == "__main__":
    main()
