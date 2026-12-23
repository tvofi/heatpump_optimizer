"""Write rows.tsv and votes.json for seat 8 from the check outputs beside this file."""
import json
from pathlib import Path

H = Path(__file__).parent


def read(name):
    out = {}
    for line in (H / name).read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if f[0].isdigit():
            out[f[1]] = dict(n=int(f[0]), v=f[2], units=int(f[3]), ev=f[4], quote=f[5], where=f[6])
    return out


base, main = read("sv_base.tsv"), read("sv_main.tsv")
rows = [("D6-s8-01", r["where"], r["v"], f'{h} "{r["quote"]}" :: {r["ev"]}',
         "yes" if main.get(h, {}).get("v") == r["v"] == "HOLDS" else "n/a" if r["v"] != "HOLDS" else "no")
        for h, r in base.items()]
rows += [
    ("D6-s8-02", "RELEASE_NOTES.md v11.0.0", "HOLDS", "stated 30, first-parent v10.4.22..v11.0.0 gives 31 (the 31st is the delivery-record PR listed separately)", "yes"),
    ("D6-s8-02", "RELEASE_NOTES.md v10.4.11", "NOT_CHECKED", "shallow clone: v10.4.10 stamp absent", "n/a"),
    ("D6-s8-02", "RELEASE_NOTES.md v10.2.6 count", "NOT_CHECKED", "shallow clone: v10.2.x stamps absent", "n/a"),
    ("D6-s8-02", "RELEASE_NOTES.md v10.2.6 #4207", "NOT_CHECKED", "listed under two releases (text confirmed, lines 502 and 525); merge order unavailable: shallow clone", "n/a"),
    ("D6-s8-02", "RELEASE_NOTES.md v10.1.16 restored boost held to two hours", "NOT_CHECKED", "claim is about the tag's tree; tag absent (shallow)", "n/a"),
    ("D6-s8-02", "RELEASE_NOTES.md v10.4.2 raised by an approach time", "NOT_CHECKED", "tag absent (shallow)", "n/a"),
    ("D6-s8-02", "RELEASE_NOTES.md v10.2.5 #4170 moves the loaders", "NOT_CHECKED", "tag and PR commit absent (shallow)", "n/a"),
    ("D6-s8-03", "sv.json grid_fee_rules 'En regel per rad'", "HOLDS", "21 of 56 pairs refused through the options save (10 of 30 finder set); 0 with '; '", "yes"),
]
(H / "rows.tsv").write_text("".join("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in r) + "\n" for r in rows), encoding="utf-8")

hold = [h for h, r in base.items() if r["v"] == "HOLDS"]
why = {"18b77dc05a": "text defect (CJK characters) but the statement itself is true",
       "bf9d15ecaf": "zero-length day; 'ends before it starts' is a fair reading of the refused start=end",
       "86dc1df450": "loose word: 'helgdag' for the holiday calendar's holiday; behaviour as stated with a calendar",
       "93fa84b48e": "switch name differs by one definite article; reader finds it",
       "57ec6c020a": "same"}
behaviour = ["6d0ecb4c45/3c3c726efe review reuses the stored-value error (assistant_flow)", "f9a4815794 prefill message (config_flow)",
             "aae493600f refused-only reply reported as unreadable (assistant_flow)", "cc241acb04 (assistant_flow)",
             "e67aaaebb9 auth failure reported as solve failure (solve_gate)", "836bc487ce notice survives reload (coordinator/issues)",
             "b0eefd9bcc notice survives reload (legionella)", "40106ae90f start hold writes under the low limit (pump_arbiter)",
             "3736e16d4a/afa69514d3 ceiling is the live draw (quiet_windows)", "b8d0df3410 duty learner not restored (coordinator)",
             "b069742773 one-rule-per-line refused (grid_fee)"]
votes = [
 dict(id="D6-s8-01", seat="s8", vote="weaken", severity="medium",
      finder_number="46 distinct sentences / 69 units (re-run: 46 of 46 false again)",
      my_number=f"{len(hold)} of 46 sentences false ({sum(base[h]['units'] for h in hold)} units)",
      metric_definition="Grouped sv.json sentences for which my executed check contradicts the sentence in a reachable configuration.",
      method="sv_check.py: one check per sentence against production code, base and main",
      rerun=dict(command="PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s8/run_checks.py 1 2 3 4 5 6 7 9; perturb.py",
                 result="false=46 error=1; load1 6.94 (counts immune); ledger.py fails here: no tags (shallow)",
                 perturbation_result="false_part1 10 -> 9 (fa157cfb46 turns true), as stated"),
      attacks=[dict(attack="contention", outcome="counts, immune"), dict(attack="null control", outcome="not a cost claim"),
               dict(attack="pedantry/loose translation", outcome="5 sentences do not hold"),
               dict(attack="reachability", outcome="many hold only in narrow non-default configurations (assistant review off-step, unload refused, HA without AI Task structure, non-default interval or legionella interval); 34 is borderline at the default 30 min (plan age exactly 90 at raise)"),
               dict(attack="sv-only?", outcome="most carry the en.json source text; CJK, Tvad and sensor names are sv-only")],
      sentences_total=46, sentences_hold=len(hold),
      sentences_not_hold=[dict(where=base[h]["where"], quote=base[h]["quote"], why=why.get(h, "")) for h, r in base.items() if r["v"] != "HOLDS"],
      sentences_not_checked=[], still_at_main="yes", still_at_main_detail=f"main: {sum(r['v']=='HOLDS' for r in main.values())} HOLDS, same set",
      kind="both", behaviour_rows=behaviour,
      owner_module="translations/sv.json (and strings.json/en.json); behaviour rows as listed"),
 dict(id="D6-s8-02", seat="s8", vote="verify", severity="low",
      finder_number="3 of 41 sections with a wrong merge count", my_number="1 confirmed (v11.0.0 31 vs 30); 13 base sections checkable, 28 not",
      metric_definition="Sections whose stated count differs from the PR numbers on the first-parent range between stamp commits.",
      method="rn_count.py (stamp commits stand in for tags)",
      rerun=dict(command="REPO=<clone> python3 dev/audit/rounds/round12/D6/s8/rn_checks.py --counts",
                 result="all 41 'tag absent' (shallow clone, 0 tags): wrong_count=0 is vacuous, not a refutation",
                 perturbation_result="not run: same reason"),
      attacks=[dict(attack="dated statement", outcome="count excludes the stamp's own delivery-record PR, listed separately; true of merges before the flush, false of the tag range"),
               dict(attack="recurrence", outcome="main's v11.0.2 also states 5 where the range has 6 (same delivery-record shape)")],
      sentences_total=7, sentences_hold=1, sentences_not_hold=[],
      sentences_not_checked=["v10.4.11 count", "v10.2.6 count", "v10.2.6 #4207 merged after", "v10.1.16 boost note", "v10.4.2 approach note", "v10.2.5 #4170 note"],
      still_at_main="yes", still_at_main_detail="v11.0.0 line unchanged at main; other six not checked", kind="text", behaviour_rows=[],
      owner_module="tools/release/stamp.py, RELEASE_NOTES.md"),
 dict(id="D6-s8-03", seat="s8", vote="verify", severity="medium", finder_number="10 of 30 pairs; null 0",
      my_number="21 of 56 pairs refused by the options save",
      metric_definition="Ordered pairs of rules, each accepted alone by the grid_fees page, refused when newline-joined.",
      method="fee_check.py drives HeatPumpOptimizerOptionsFlow.async_step_grid_fees",
      rerun=dict(command="PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12/D6/s8/fee_rules.py [--perturb]",
                 result="10 of 30, null 0, load1 6.94, thread_factor 1.0", perturbation_result="0 of 30, as stated"),
      attacks=[dict(attack="null control", outcome="'; ' and ';'+newline: 0 refused"),
               dict(attack="reachability", outcome="real options step; every refusal is a second line starting with a digit"),
               dict(attack="severity", outcome="visible error, workaround (';'), no silent mispricing seen: medium")],
      sentences_total=1, sentences_hold=1, sentences_not_hold=[], sentences_not_checked=[], still_at_main="yes",
      still_at_main_detail="10 of 30 and 21 of 56 at main", kind="behaviour", behaviour_rows=["grid_fee_rules"],
      owner_module="custom_components/heatpump_optimizer/grid_fee.py:parse_rules"),
]
(H / "votes.json").write_text(json.dumps(votes, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(rows), len(hold))
