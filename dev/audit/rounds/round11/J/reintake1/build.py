"""Assemble JUDGE-reintake-b1.json/.md and REPORT.json from rows/<id>.json, in the brief's order."""
import json, os
H = os.path.expanduser("~/judge")
ORDER = ["D0-s1-01", "D1-s1-02", "D4-s1-02", "D4-s1-04", "D5-s1-01", "D5-s1-02", "D5-s1-03", "D5-s1-04",
         "D13-s1-01", "D13-s3-01", "D13-s3-02", "D13-s3-03", "D14-s2-04", "D14-s3-02", "D14-s3-03"]
KEYS = ["id", "verdict", "severity", "value", "stop_rule_class", "class", "class_mechanism", "status_at_main",
        "fixed_by", "harness", "null_control", "votes", "note", "carry"]
rows, leads = [], []
for i in ORDER:
    p = f"{H}/rows/{i}.json"
    if os.path.exists(p):
        r = json.load(open(p))
        leads += r.pop("_leads", [])
        rows.append({k: r.get(k) for k in KEYS} | {k: v for k, v in r.items() if k not in KEYS})
doc = {"round": 11, "intake": "schema re-intake 2026-12-06", "main_sha": "c6e70c0b9ca71d907797db0bc0810bc0f5a48e22",
       "baseline_sha": "92d38ecb640bd462f2e19c0814d0f0b7df1ee692", "verdicts": rows, "leads": leads}
if os.path.exists(f"{H}/new_classes.json"):
    doc["new_classes"] = json.load(open(f"{H}/new_classes.json"))
s = json.dumps(doc, indent=1, ensure_ascii=False) + "\n"
open(f"{H}/JUDGE-reintake-b1.json", "w").write(s); open(f"{H}/REPORT.json", "w").write(s)
md = ["# Round 11 schema re-intake, judge batch 1", "",
      f"Main {doc['main_sha']}, baseline {doc['baseline_sha']}. One paragraph per id, in the brief's order; the JSON is the record.", ""]
for r in rows:
    v = r["verdict"] + (f"({r['severity']})" if r["verdict"] == "weakened" else "")
    md.append(f"**{r['id']}** -- {v}, severity {r['severity']}, {r['stop_rule_class']}, class {r['class']}, "
              f"{r['status_at_main']}{' (fixed by ' + r['fixed_by'] + ')' if r.get('fixed_by') else ''}. "
              f"Value: {r['value']}. Harness: `{r['harness']}`. Null control: {r['null_control']}. "
              + (f"Parts: {'; '.join(p['part'] + ' -- ' + p['status'] + (' (' + p['commit'] + ')' if p.get('commit') else '') for p in r['parts'])}. " if r.get("parts") else "")
              + f"Votes: {r['votes']}. {r['note']}" + (f" {r['carry']}" if r.get("carry") else ""))
    md.append("")
if leads:
    md.append("## Leads"); md.append("")
    for l in leads:
        md.append(f"- LEADS.md line {l['leads_line']} -> {l['closed_into']}: **{l['ruling']}**. {l['why']}")
    md.append("")
open(f"{H}/JUDGE-reintake-b1.md", "w").write("\n".join(md))
print(f"rows={len(rows)} leads={len(leads)}")
