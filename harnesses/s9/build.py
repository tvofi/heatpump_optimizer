"""Write rows.tsv and votes.json for seat 9 from the check outputs beside this file."""
import json
from pathlib import Path
H = Path(__file__).parent


def read(name):
    out = {}
    for line in (H / name).read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if f[0].isdigit():
            out[int(f[0])] = dict(kind=f[1], v=f[2], units=int(f[3]), ev=f[4], quote=f[5], where=f[6])
    return out


base, main = read("da_base.tsv"), read("da_main.tsv")
FID = {"da": "D6-s9-01", "index": "D6-s9-02"}
note = {2: "loose: everyday Danish for hour-varying prices", 39: "'redigerede' is loose for redacted, not false",
        53: "literal rendering of the English figure 'floor'", 55: "omits a restriction, states nothing false",
        62: "omits a fourth control path; the sentence itself stays true"}
partial = {8: "options-page unit true (package prefix route)", 9: "options-page unit true (package prefix route)",
           10: "executed on the config default; same sentence on options page", 11: "options-page unit true (package prefix route)",
           12: "options-page unit true (package prefix route)", 14: "options-page unit true (shown only with no values)",
           49: "false for night_above_day; the sentence is shared by 7 notices", 50: "false for day_window_empty",
           57: "false at the service field; options-page unit true"}
rows = []
for n, r in base.items():
    ev = r["ev"] + ("; " + partial[n] if n in partial else "")
    rows.append((FID[r["kind"]], f'{n}: {r["where"]}', r["v"], f'"{r["quote"]}" :: {ev}',
                 "n/a" if r["v"] != "HOLDS" else "yes" if main[n]["v"] == "HOLDS" else "no"))
(H / "rows.tsv").write_text("".join("\t".join(str(x).replace("\t", " ") for x in row) + "\n" for row in rows), encoding="utf-8")


def part(kind):
    rs = {n: r for n, r in base.items() if r["kind"] == kind}
    hold = [n for n, r in rs.items() if r["v"] == "HOLDS"]
    return rs, hold, [dict(where=f'{n}: {r["where"]}', quote=r["quote"], why=note.get(n, r["ev"])) for n, r in rs.items() if r["v"] != "HOLDS"]


behaviour = ["14 prefill message for an already-assigned device (config_flow)", "15 is text", "23-25 a cleared field keeps the old value (config_flow)",
             "36 DSO product overwrites later edits (config_flow/grid_fee)", "38 factory reset drops fault text entities (entry_config)",
             "40 notice names the wrong entity (coordinator)", "56 expiry silently clamped (manual_plan)",
             "63-like none"]
votes = []
for kind, fid, sev, num, probe, pert, owner in (
        ("da", "D6-s9-01", "medium", "57 facts (77 units); 21 probed", "da_false_rows=21", "19", "translations/da.json (en.json source for most)"),
        ("index", "D6-s9-02", "low", "9 facts (10 units); 6 probed", "html_false_rows=6", "5", "docs/index.html + README.md/docs")):
    rs, hold, nothold = part(kind)
    votes.append(dict(id=fid, seat="s9", vote="weaken", severity=sev, finder_number=num,
        my_number=f"{len(hold)} of {len(rs)} facts false",
        metric_definition="Grouped facts whose sentence my executed check contradicts in a reachable configuration.",
        method="check.py: one check per fact, sentences asserted present; base and main",
        rerun=dict(command="PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s9/probes.py [--perturb]",
                   result=probe + "; load1 0.98, thread_factor 1.0", perturbation_result=f"{pert}, as stated direction"),
        attacks=[dict(attack="contention", outcome="counts, immune"), dict(attack="null control", outcome="not a cost claim"),
                 dict(attack="pedantry/loose translation", outcome=f"{len(nothold)} do not hold"),
                 dict(attack="reachability", outcome="many only in narrow configurations; 23-25 rest on the HA frontend omitting a cleared text field (not executable here); submitted as '' the clear does work"),
                 dict(attack="unit counts", outcome="several groups include a unit that is true on the options page (8, 9, 11, 12, 14, 57)")],
        sentences_total=len(rs), sentences_hold=len(hold), sentences_not_hold=nothold, sentences_not_checked=
        (["66: the second clause 'every learner with its bounds' (how-it-works)"] if kind == "index" else []),
        still_at_main="yes", still_at_main_detail="main gives the same verdict for every row", kind="both" if kind == "da" else "text",
        behaviour_rows=[b for b in behaviour if b[0:2] in ("14", "23", "36", "38", "40", "56")] if kind == "da" else [], owner_module=owner))
(H / "votes.json").write_text(json.dumps(votes, indent=1, ensure_ascii=False), encoding="utf-8")
for k in ("da", "index"):
    rs, hold, nh = part(k)
    print(k, len(hold), len(rs), sum(r["units"] for r in rs.values()), sum(rs[n]["units"] for n in hold), [x["where"].split(":")[0] for x in nh])
