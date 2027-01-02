"""Self-test of scorecard.py: a null control and a planted case per line, and one mutant per predicate.

Run through scorecard.py's own test mode, with or without the mutants. Offline, in-process over
planted inputs; the mutants edit a temp copy of scorecard.py, and a mutant that survives, or whose
copy does not run, fails the test.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

H = "a" * 40


def load(path: Path):
    spec = importlib.util.spec_from_file_location("scorecard_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def runs(spec):
    """[(conclusion, id)] -> run rows with ascending stamps."""
    return [{"id": i, "t": f"2026-11-{1 + k // 24:02d}T{k % 24:02d}:00:00Z", "c": c} for k, (c, i) in enumerate(spec)]


def verdicts(spec):
    return [{"pr": p, "head": H, "kind": k, "cls": c, "t": f"2026-11-01T00:{n % 60:02d}:{n // 60:02d}Z"}
            for n, (p, k, c) in enumerate(spec)]


FAM = [("carry-bookkeeping", r"carry"), ("code", r"code")]
TRAIN_CLEAN = "BATCH #1001 #1002\nMERGED #1001\nMERGED #1002\n"


def cases(sc, gate_py: Path) -> dict[str, bool]:
    r: dict[str, bool] = {}
    # A_gate / A_run
    rs = runs([("success", 1)] * 4 + [("failure", 5)])
    ag, ar = sc.line_a(sc.concluded(rs), {5: "success"})  # only a non-gate job failed
    r["A_gate null: a run failing only outside the gate job counts green"] = "5/5 read = 100%" in ag
    r["A_run null: the same run counts red"] = ar.startswith("A_run   4/5 = 80%")
    ag, _ = sc.line_a(sc.concluded(rs), {5: "failure"})
    r["A_gate planted: a run whose gate job failed counts red"] = "4/5 read = 80%" in ag
    ag, _ = sc.line_a(sc.concluded(rs), {})
    r["A_gate: a failed run with no job listing is unread, not guessed"] = "4/4 read = 100%" in ag and "unread 1 of 5" in ag
    ag, ar = sc.line_a(sc.concluded(runs([("cancelled", 9)] + [("success", 1)] * 2)), {})
    r["A_*: a cancelled run is not a concluded run"] = "2/2" in ag and "2/2" in ar
    ag, ar = sc.line_a(sc.concluded(runs([("failure", 100 + i) for i in range(5)] + [("success", i) for i in range(20)])), {})
    r["A_*: only the last 20 concluded runs are read"] = "20/20 read = 100%" in ag and "20/20 = 100%" in ar
    # A_prod / A_mach: gate.py's `status` per cached run (R11-CARRY-TOOLCHAIN part B)
    pr, ma = sc.line_prod(sc.concluded(rs), {5: ("green", "red")})  # a run red only in machinery
    r["A_prod planted: a run red only in machinery counts green in A_prod"] = "5/5 read = 100%" in pr
    r["A_mach planted: the same run counts red in A_mach"] = ma.startswith("A_mach  4/5 read = 80%")
    pr, ma = sc.line_prod(sc.concluded(rs), {5: ("red", "green")})
    r["A_prod planted: a run red in a product job counts red, and green in A_mach"] = \
        pr.startswith("A_prod  4/5 read = 80%") and ma.startswith("A_mach  5/5 read = 100%")
    pr, ma = sc.line_prod(sc.concluded(runs([("success", i) for i in range(25)])), {})
    r["A_prod, A_mach null: a success window prints 100% with no listing"] = \
        pr.startswith("A_prod  20/20 read = 100%") and ma.startswith("A_mach  20/20 read = 100%")
    pr, ma = sc.line_prod(sc.concluded(rs), {})
    r["A_prod: a failed run with no job listing is unread, not guessed"] = "4/4 read" in pr and "unread 1 of 5" in pr and "unread 1 of 5" in ma
    r["A_prod: no gate.py, every pair line unread"] = all("unread (tools/ci/gate.py" in x for x in sc.line_prod(sc.concluded(rs), None))
    r["A_prod: no concluded run, every pair line unread"] = all("unread (no concluded main run)" in x for x in sc.line_prod([], {}))
    ci = sc.load_gate(gate_py)
    if ci is None:
        r["A_prod: tools/ci/gate.py loads by path"] = False
    else:
        full = [{"name": n, "conclusion": "success", "run_attempt": 1} for n in (*ci.REQUIRED["push"], *ci.MACHINERY_JOBS)]
        skip = [dict(j, conclusion="skipped") if j["name"] == "governance / instrument-self-tests" else j for j in full]
        r["[dr11] a success run with a skipped instrument-self-tests: the shortcut equals the function"] = \
            ci.status(sc.latest_jobs({"jobs": skip}), "push") == ("green", "green")
        r["[dr11] null: a skipped required product job reads red, never not-applicable"] = \
            ci.status(sc.latest_jobs({"jobs": [dict(j, conclusion="skipped") if j["name"] == "tests / typing" else j
                                               for j in full]}), "push")[0] == "red"
        rerun = full + [{"name": "tests / typing", "conclusion": "failure", "run_attempt": 0}]
        r["A_prod: a job is read at its latest attempt"] = ci.status(sc.latest_jobs({"jobs": rerun}), "push") == ("green", "green")
        r["A_prod null: the same job red at its latest attempt reads red"] = \
            ci.status(sc.latest_jobs({"jobs": [dict(j, run_attempt=2) for j in rerun if j["conclusion"] == "failure"] + full}),
                      "push")[0] == "red"
        r["A_prod: a cached job with no conclusion is unfinished, so unread"] = \
            ci.status(sc.latest_jobs({"jobs": [dict(j, conclusion=None) if j["name"] == "tests / typing" else j
                                               for j in full]}), "push")[0] == "unread"
    # Y_rev / M_first
    bus = verdicts([(i, "merge", "none") for i in range(60)])
    y, m = sc.line_review(bus, FAM)
    r["Y_rev null: a bus of merge verdicts prints 100% over the last 50"] = "50/50 = 100%" in y
    r["M_first null: the same bus prints 0%"] = m.startswith("M_first 0/50 = 0%")
    mix = verdicts([(1, "blocked", "carry-x"), (2, "blocked", "code-x"), (3, "merge", "carry-x"), (4, "blocked", "zzz"),
                    (1, "merge", "none"), (1, "blocked", "carry-x")])
    y, m = sc.line_review(mix, FAM)
    r["Y_rev planted: one merge first in four pull requests"] = "merge 1/4 = 25%" in y
    r["M_first planted: only a blocked first verdict in a machinery family counts"] = m.startswith("M_first 1/4 = 25%")
    # the first verdict is the earliest by t, in any file order; the window is the 50 latest first verdicts
    shuf = [{"pr": 1, "head": H, "kind": "blocked", "cls": "carry-x", "t": "2026-11-03T00:00:00Z"},
            {"pr": 1, "head": H, "kind": "merge", "cls": "none", "t": "2026-11-01T00:00:00Z"},
            {"pr": 2, "head": H, "kind": "blocked", "cls": "zzz", "t": "2026-11-02T00:00:00Z"}]
    y, m = sc.line_review(shuf, FAM)
    r["Y_rev unordered: the earliest verdict by t is the first, not the first in the file"] = \
        "merge 1/2 = 50%" in y and "first verdicts 2026-11-01T00:00 .. 2026-11-02T00:00" in y and m.startswith("M_first 0/2 = 0%")
    rev = [{"pr": i, "head": H, "kind": "merge" if i < 50 else "blocked", "cls": "none",
            "t": f"2026-11-{1 + (99 - i) // 24:02d}T{(99 - i) % 24:02d}:00:00Z"} for i in range(60)]
    y, _ = sc.line_review(rev, FAM)
    r["Y_rev unordered window: the 50 latest first verdicts, whatever the file order"] = "merge 50/50 = 100%" in y
    y, _ = sc.line_review([{"pr": 1, "head": H, "kind": "blocked", "cls": "zzz", "t": "2026-11-01T00:00:00Z"},
                           {"pr": 1, "head": H, "kind": "merge", "cls": "none", "t": "2026-11-02T00:00:00Z"}], FAM)
    r["Y_rev first verdict: a later merge does not make a blocked first verdict a merge"] = "merge 0/1 = 0%" in y
    y, m = sc.line_review(mix, None)
    r["M_first without a family map is unread, Y_rev still prints"] = "unread" in m and "1/4" in y
    # Y_train
    mg = ["1001", "1002", "1003"]
    t = sc.line_train(mg, TRAIN_CLEAN)
    r["Y_train null: a log with no SKIP or PARK line prints 100%; an unnamed pull request is not counted"] = "2/2 = 100%" in t
    t = sc.line_train(mg, TRAIN_CLEAN + "SKIP #1001 red\nPARK #1002 held\n")
    r["Y_train planted: a SKIP line and a PARK line each cost the pull request"] = "0/2 = 0%" in t
    t = sc.line_train(["1003"], "MERGED #1003\n")
    r["Y_train named: a pull request named only on a MERGED line is counted"] = "1/1 = 100%" in t
    # H
    rows = [{"class": "production", "tokens": "hotfix-x"}, {"class": "instrument", "tokens": "hotfix"},
            {"class": "docs", "tokens": "hotfix"}, {"class": "production", "tokens": "feat"}]
    r["H: hotfix-token merges over code merges, docs not counted, production beside"] = \
        "2/3 of the last 50 code merges; production merges among them 2" in sc.line_hotfix(rows)
    r["H states it has no null control"] = "no null control" in sc.line_hotfix(rows)
    # E
    g = [{"group": "A", "source": "outside", "resume": {"stage": "done"}},
         {"group": "R10-HOTFIX-X", "files": ["custom_components/a.py"], "resume": {"stage": "fix"}},
         {"group": "B", "kind": "bug", "files": ["custom_components/b.py"]},
         {"group": "C", "kind": "bug", "files": ["tools/x.py"]},
         {"group": "D", "files": ["custom_components/d.py"]}]
    e = sc.line_escapes(g)
    r["E planted: one outside, two product hotfix or bug groups, two open"] = "outside reports 1;" in e and "product 2;" in e and "open among both 2" in e
    r["E null: a round with no escape adds none"] = "reports 0; hotfix, bug or user-reported escape groups touching the product 0; open among both 0" in sc.line_escapes([{"group": "D"}])
    r["E split: unread, naming the count, while an escape records no owning dimension"] = "by owning dimension unread (3 of 3 owing groups unrecorded" in e
    g[0]["owned_by"], g[1]["owned_by"], g[2]["owned_by"] = "D8", "none", "D8"
    r["E split: by owning dimension once every escape records one"] = "by owning dimension {D8: 2, none: 1}" in sc.line_escapes(g)
    r["E split null: a round with no escape splits none"] = sc.line_escapes([{"group": "D"}]).endswith("by owning dimension {}")
    # E user-reported escapes and `escape: false` (E13-ESCAPE-FIELDS)
    u_ok = {"group": "U1", "source": "user", "kind": "defect", "files": ["custom_components/u.py"],
            "found_by": "owner", "owned_by": "D2", "resume": {"stage": "fix"}}
    u_out = {"group": "U2", "source": "user", "kind": "fix", "files": ["custom_components/u.py"],
             "found_by": "outside", "owned_by": "D1", "resume": {"stage": "done"}}
    u_none_kind = {"group": "U3", "source": "user", "files": ["custom_components/u.py"],
                   "found_by": "owner", "owned_by": "D3", "resume": {"stage": "done"}}
    u_no_prod = {"group": "U4", "source": "user", "kind": "defect", "files": ["tools/u.py"],
                 "found_by": "owner", "owned_by": "D1"}
    u_rev = {"group": "U5", "source": "user", "kind": "defect", "files": ["custom_components/u.py"],
             "found_by": "reviewer"}
    u_feat_none = {"group": "U6", "source": "user", "kind": "feature", "files": ["custom_components/u.py"]}
    u_feat_owner = {"group": "U7", "source": "user", "kind": "feature", "files": ["custom_components/u.py"],
                    "found_by": "owner"}
    u_no_esc = {"group": "U8", "source": "user", "kind": "defect", "files": ["custom_components/u.py"], "escape": False}
    u_no_esc_owner = {"group": "U9", "source": "user", "kind": "fix", "files": ["custom_components/u.py"],
                      "found_by": "owner", "escape": False}
    u_gap_d = {"group": "U10", "source": "user", "kind": "defect", "files": ["custom_components/u.py"]}
    u_gap_f = {"group": "U11", "source": "user", "kind": "fix", "files": ["tools/u.py"]}
    u_gap_str = {"group": "U12", "source": "user", "kind": "defect", "files": ["custom_components/u.py"], "escape": "no"}
    u_gap_true = {"group": "U13", "source": "user", "kind": "defect", "files": ["custom_components/u.py"], "escape": True}
    u_gap_none = {"group": "U14", "source": "user", "kind": "defect", "files": ["custom_components/u.py"], "escape": None}
    u_gap_blank = {"group": "U15", "source": "user", "kind": "defect", "files": ["custom_components/u.py"], "found_by": "   "}
    u_none_nofb = {"group": "U16", "source": "user", "files": ["custom_components/u.py"]}
    u_hf_dup = {"group": "R12-HOTFIX-DUP", "source": "user", "kind": "defect", "files": ["custom_components/u.py"],
                "found_by": "owner", "owned_by": "D1", "resume": {"stage": "fix"}}
    out_no_esc = {"group": "O1", "source": "outside", "escape": False}
    hf_no_esc = {"group": "R12-HOTFIX-NO", "files": ["custom_components/u.py"], "escape": False}
    audit_defect = {"group": "A1", "source": "audit", "kind": "defect", "files": ["custom_components/u.py"]}
    audit_owner = {"group": "A2", "source": "audit", "kind": "defect", "files": ["custom_components/u.py"], "found_by": "owner"}
    r["E user escapes: source user touching product with owner or outside found_by"] = \
        sc.escape_sets([u_ok, u_out, u_none_kind, u_no_prod, u_rev, u_feat_none, u_feat_owner,
                        u_no_esc, u_no_esc_owner, out_no_esc, hf_no_esc, u_none_nofb, audit_defect, audit_owner]) \
        == ([], [u_ok, u_out, u_none_kind])
    r["E user escape: HOTFIX-named user escape is counted once"] = len(sc.escape_sets([u_hf_dup])[1]) == 1
    r["E user null: kind feature stays out with or without found_by"] = \
        sc.escape_sets([u_feat_none, u_feat_owner]) == ([], []) and sc.user_escape_unread([u_feat_none, u_feat_owner]) == []
    r["E user unread: defect or fix without admissible found_by or strict escape: false"] = \
        [x["group"] for x in sc.user_escape_unread(
            [u_ok, u_out, u_none_kind, u_no_prod, u_rev, u_feat_none, u_feat_owner, u_no_esc, u_no_esc_owner,
             u_gap_d, u_gap_f, u_gap_str, u_gap_true, u_gap_none, u_gap_blank, u_none_nofb, audit_defect, audit_owner]
        )] == ["U10", "U11", "U12", "U13", "U14", "U15"]
    e_u = sc.line_escapes([u_ok, u_out, u_none_kind])
    r["E line: user escapes count and open among them"] = \
        "outside reports 0;" in e_u and "touching the product 3; open among both 1;" in e_u
    r["E line: unread user defect or fix groups are reported"] = \
        "unread (2 groups of kind defect or fix from a user carry no found_by)" in sc.line_escapes([u_gap_d, u_gap_f]) \
        and "unread (" not in sc.line_escapes([u_ok, u_out, u_no_esc, u_feat_none])
    # C / K
    cn = sc.line_ck(runs([("success", 1)] * 4), "all fine\n")
    r["C, K null: no cancelled run and no recycle line are both 0"] = "C 0; K 0" in cn
    cp = sc.line_ck(runs([("cancelled", 1), ("success", 2), ("cancelled", 3), ("cancelled", 4), ("cancelled", 5), ("success", 6)]),
                    "standing-dispatch recycle at 10:00\nstanding triage RECYCLE\nroster recycle\nstanding-dispatch ok\n")
    r["C planted: the longest consecutive cancelled streak"] = "C 3;" in cp
    r["K planted: only recycle lines of the dispatch and triage seats"] = "K 2" in cp
    r["C, K unread input is named, never 0"] = "C unread; K unread" in sc.line_ck(None, None)
    r["C window: only the last 50 runs count"] = "C 0;" in sc.line_ck(
        runs([("cancelled", 1)] + [("success", i) for i in range(2, 52)]), "ok\n")
    r["C window lower: the 50th run still counts"] = "C 1;" in sc.line_ck(
        runs([("cancelled", 1)] + [("success", i) for i in range(2, 51)]), "ok\n")
    # S
    def fake(argv, cwd):
        if "machinery_ratchet.py" in argv[2]:
            return 0, '{"nonproduction_merges": 498, "window": 580, "churn_per_kilo_product_lines": 12299}\n'
        paths = argv[-1:] if False else argv
        n = "100" if "custom_components" in argv else "300"
        return 0, f"origin/main:f:{n}\n"
    s = sc.line_size(Path("."), fake)
    r["S: the ratchet line verbatim and machinery over product"] = any("merges 498 per 580; churn 12299 per" in x for x in s) and any("300 / product 100 = 3.00" in x for x in s)
    s2 = sc.line_size(Path("."), lambda argv, cwd: (0, "x:1\n") if "machinery_ratchet.py" not in argv[2] else (0, '{"nonproduction_merges": 1, "window": 2, "churn_per_kilo_product_lines": 3}'))
    r["S null: frozen machinery and product give an unchanged ratio"] = s2[-1] == sc.line_size(Path("."), lambda argv, cwd: (0, "x:1\n") if "machinery_ratchet.py" not in argv[2] else (0, '{"nonproduction_merges": 1, "window": 2, "churn_per_kilo_product_lines": 3}'))[-1]
    s3 = sc.line_size(Path("."), lambda argv, cwd: (2, ""))
    s4 = sc.line_size(Path("."), lambda argv, cwd: fake(argv, cwd) if "machinery_ratchet.py" in argv[2] else (2, "origin/main:f:5\n"))
    r["S: an unreadable ratchet is unread, never a number"] = "ratchet unread" in s3[0]
    s5 = sc.line_size(Path("."), lambda argv, cwd: (3, '{"nonproduction_merges": 1, "window": 2, "churn_per_kilo_product_lines": 3}\n')
                      if "machinery_ratchet.py" in argv[2] else fake(argv, cwd))
    r["S: a ratchet that exits non-zero is unread even when it printed JSON"] = "ratchet unread" in s5[0]
    r["S: an unreadable line count is unread, never a ratio"] = "498 per 580" in s4[0] and s4[-1].endswith("unread")
    # the whole report over a planted state dir, and over an empty one
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / "scorecard"
        (d / "jobs").mkdir(parents=True)
        (d / "runs.json").write_text(json.dumps(rs))
        (d / "jobs" / "jobs_5.json").write_text(json.dumps({"jobs": [{"name": "gate", "conclusion": "success"},
                                                                    {"name": "governance / instrument-self-tests", "conclusion": "failure"}]}))
        (d / "verdicts.json").write_text(json.dumps({"verdicts": mix}))
        (d / "merges.tsv").write_text("pr\tct\tclass\ttokens\n1001\t1\tproduction\thotfix\n1002\t2\tproduction\tx\n")
        (d / "roster.json").write_text(json.dumps({"groups": g}))
        (Path(td) / "study" / "work").mkdir(parents=True)
        (Path(td) / "study" / "work" / "yield.py").write_text(f"FAMILY = {FAM!r}\ndef fam(c):\n    pass\n")
        (Path(td) / "train.log").write_text(TRAIN_CLEAN)
        (Path(td) / "sweep.txt").write_text("dispatch recycle\n")
        out = sc.report(d, Path(td) / "train.log", None, Path(td) / "sweep.txt", gate_py=gate_py)
        r["report: twelve lines' worth over a planted state dir (S unread without a checkout)"] = \
            len(out) == 12 and not any("unread (" in x for x in out if x[:2] not in ("S ", "R ")) and out[0].startswith("A_gate  5/5")
        r["report: A_gate reads the job named gate, not the last job listed"] = out[0].startswith("A_gate  5/5 read = 100%") and out[1].startswith("A_run   4/5")
        r["report: A_prod and A_mach read the cached listing through gate.py's status"] = \
            out[2].startswith("A_prod  4/4 read = 100%  (unread 1 of 5") and out[3].startswith("A_mach  4/5 read = 80%")
        r["report null: a gate.py that does not load prints the pair lines unread"] = \
            all("unread (tools/ci/gate.py" in x for x in sc.report(d, Path(td) / "train.log", None, None, gate_py=Path(td) / "no.py")[2:4])
        r["report: K reads the sweep record it is given"] = "K 1 " in out[-2] and "K unread" not in out[-2]
        r["report: without a checkout the round lines are one unread R line"] = out[-1].startswith("R       unread (")
        empty = sc.report(Path(td) / "none", Path(td) / "none.log", None, None)
        r["report: an empty state dir prints unread on every line, none a number"] = \
            all("unread" in x for x in empty if not x.startswith("C, K")) and "C unread; K unread" in empty[-2]
    return r


#: (needle, replacement, the case that must fail). One per predicate.
MUTANTS = {
    "A_gate reads the run conclusion": ('"success" if r["c"] == "success" else gate.get(r["id"], "unread")', 'r["c"]', "A_gate null"),
    "A_gate window": ("WINDOW_RUNS = 20", "WINDOW_RUNS = 21", "only the last 20"),
    "A_prod reads MACHINERY": ("enumerate((\"A_prod\", \"A_mach\"))", "zip((1, 0), (\"A_prod\", \"A_mach\"))",
                               "A_prod planted: a run red only"),
    "A_prod shortcut off": ('GREEN if r["c"] == "success" else', 'GREEN if False else', "A_prod, A_mach null"),
    "A_prod unread guessed": ('pairs.get(r["id"], (UNREAD, UNREAD))[i]', 'pairs.get(r["id"], (GREEN, GREEN))[i]', "A_prod: a failed run with no job"),
    "latest attempt": ('key=lambda j: j.get("run_attempt") or 0)', 'key=lambda j: -(j.get("run_attempt") or 0))', "A_prod: a job is read at its latest"),
    "no conclusion unfinished": ('"completed" if j.get("conclusion") else "in_progress"', '"completed"', "A_prod: a cached job with no conclusion"),
    "A_run counts cancelled green": ('sum(r["c"] == "success" for r in ok)', 'sum(r["c"] != "cancelled" for r in ok)', "A_run null"),
    "Y_rev not merge": ('first_merge = sum(v["kind"] == "merge"', 'first_merge = sum(v["kind"] != "merge"', "Y_rev null"),
    "Y_rev window": ("WINDOW_PRS = 50", "WINDOW_PRS = 51", "Y_rev null"),
    "M_first ignores kind": ('v["kind"] == "blocked" and family_of', 'True and family_of', "M_first planted"),
    "M_first family inverted": ("in MACH for v in last", "not in MACH for v in last", "M_first planted"),
    "Y_rev first verdict kept": ("first.setdefault(v[\"pr\"], v)", "first[v[\"pr\"]] = v", "Y_rev first verdict"),
    "Y_rev ordered by t": ('sorted(verdicts, key=lambda v: v["t"])', "list(verdicts)", "Y_rev unordered"),
    "report passes the record": ("rd(record) if record else None", "None", "report: K reads"),
    "Y_train MERGED names": ('(BATCH|SKIP|PARK|MERGED|ADMIT|ALREADY)', '(BATCH|SKIP|PARK|ADMIT|ALREADY)', "Y_train named"),
    "S ratchet exit": ("json.loads(out) if rc == 0 else None", "json.loads(out)", "S: a ratchet that exits non-zero"),
    "Y_train SKIP": ('r"SKIP #(\\d+)"', 'r"SKIPX #(\\d+)"', "Y_train planted"),
    "Y_train PARK": ('ln.startswith("PARK")', 'ln.startswith("PARKX")', "Y_train planted"),
    "Y_train unnamed counted": ("tn = [p for p in merged if p in named]", "tn = [p for p in merged]", "Y_train null"),
    "H token": ('"hotfix" in r["tokens"]', '"hotfixx" in r["tokens"]', "H: hotfix"),
    "H class filter": ('("production", "instrument")', '("production",)', "H: hotfix"),
    "H production beside": ('r["class"] == "production" for r in code', 'r["class"] != "x" for r in code', "H: hotfix"),
    "E outside": ('x.get("source") == "outside"', 'x.get("source") != "outside"', "E planted"),
    "E hotfix name": ('"HOTFIX" in x["group"]', '"HOTFIXX" in x["group"]', "E planted"),
    "E product files": ('str(f).startswith("custom_components/")', 'str(f).startswith("custom_componentsX/")', "E planted"),
    "E open": ('.get("stage") != "done"', '.get("stage") == "done"', "E planted"),
    "E no_escape strict false": ('x.get(NO_ESCAPE_KEY) is False', 'NO_ESCAPE_KEY in x', "E user unread:"),
    "E escape_sets drops no_escape": ('kept = [x for x in groups if not _is_no_escape(x)]', 'kept = list(groups)', "E user escapes:"),
    "E user escape ignores source": ('x.get("source") == "user"\n            and x.get("kind") in (None,', 'True\n            and x.get("kind") in (None,', "E user escapes:"),
    "E user escape ignores kind": ('and x.get("kind") in (None, *USER_ESCAPE_KINDS)', 'and True', "E user null:"),
    "E user escape ignores product": ('and _touches_product(x)\n            and x.get("found_by")', 'and True\n            and x.get("found_by")', "E user escapes:"),
    "E user escape ignores found_by": ('and x.get("found_by") in USER_ESCAPE_FOUND_BY)', 'and True)', "E user escapes:"),
    "E user escape drops outside": ('USER_ESCAPE_FOUND_BY = ("owner", "outside")', 'USER_ESCAPE_FOUND_BY = ("owner",)', "E user escapes:"),
    "E user escape drops owner": ('USER_ESCAPE_FOUND_BY = ("owner", "outside")', 'USER_ESCAPE_FOUND_BY = ("outside",)', "E user escapes:"),
    "E user unread ignores source": ('if x.get("source") == "user"\n            and x.get("kind") in USER_ESCAPE_KINDS', 'if True\n            and x.get("kind") in USER_ESCAPE_KINDS', "E user unread:"),
    "E user unread ignores kind": ('and x.get("kind") in USER_ESCAPE_KINDS', 'and True', "E user null:"),
    "E user unread ignores no_escape": ('and not _is_no_escape(x)', 'and True', "E user unread:"),
    "E user unread ignores ok": ('and not ok(x)]', 'and True]', "E user unread:"),
    "E user unread blank found_by": ('isinstance(g.get("found_by"), str) and bool(g["found_by"].strip())', 'g.get("found_by") is not None', "E user unread:"),
    "E user unread drops fix": ('USER_ESCAPE_KINDS = ("defect", "fix")', 'USER_ESCAPE_KINDS = ("defect",)', "E user unread:"),
    "E user unread drops defect": ('USER_ESCAPE_KINDS = ("defect", "fix")', 'USER_ESCAPE_KINDS = ("fix",)', "E user unread:"),
    "E line_escapes drops unread": ('if ugap else ""', 'if False else ""', "E line: unread"),
    "C streak": ('cur = cur + 1 if r["c"] == "cancelled" else 0', 'cur = cur + 1 if r["c"] == "cancelled" else cur', "C planted"),
    "C window": ("WINDOW_CANCEL = 50", "WINDOW_CANCEL = 51", "C window:"),
    "C window lower": ("WINDOW_CANCEL = 50", "WINDOW_CANCEL = 49", "C window lower:"),
    "K seats": ("RECYCLE.search(ln) and SEATS.search(ln)", "RECYCLE.search(ln) or SEATS.search(ln)", "K planted"),
    "S ratio inverted": ("mach / prod:.2f", "prod / mach:.2f", "S: the ratchet"),
    "S unreadable count": ("if rc not in (0, 1):\n        return None", "if False:\n        return None", "S: an unreadable line count"),
}


def run(path: Path, gate_py: Path, mutants: bool = True) -> int:
    bad: list[str] = []

    def show(res: dict[str, bool]) -> None:
        for name, ok in res.items():
            print(("ok   " if ok else "FAIL ") + name)
            if not ok:
                bad.append(name)

    show(cases(load(path), gate_py))
    if mutants:
        src = path.read_text()
        here = Path(__file__).resolve()
        for name, (old, new, case) in MUTANTS.items():
            if src.count(old) != 1:
                print(f"FAIL mutant {name}: needle found {src.count(old)} times")
                bad.append(name)
                continue
            with tempfile.TemporaryDirectory() as td:
                (Path(td) / path.name).write_text(src.replace(old, new))
                (Path(td) / here.name).write_text(here.read_text())
                (Path(td) / "round_metrics.py").write_text(path.with_name("round_metrics.py").read_text())
                p = subprocess.run([sys.executable, "-I", str(Path(td) / here.name), str(gate_py)],
                                   capture_output=True, text=True, timeout=120)
            killed = p.returncode != 0 and any(ln.startswith("FAIL") and case in ln for ln in p.stdout.splitlines())
            print(("ok   " if killed else "FAIL ") + f"mutant killed: {name} (by '{case}')")
            if not killed:
                bad.append("mutant " + name)
    print("scorecard self-test: " + ("FAIL " + "; ".join(bad) if bad else f"ok ({'with' if mutants else 'without'} mutants)"))
    return 1 if bad else 0


if __name__ == "__main__":  # a mutant copy runs its cases only, given the real gate.py's path
    sys.exit(run(Path(__file__).with_name("scorecard.py"), Path(sys.argv[1]), mutants=False))
