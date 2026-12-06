"""Form-only re-intake normaliser, round 11 schema rejections (owner order 2026-12-06).

Reuses dev/audit/rounds/round10/intake/normalise.py rules R1-R9 unchanged, plus:
  R10 perturbation given as a string -> {"change": <the string verbatim>,
      "expected_direction": direction(<string>) by R1-R3}; original kept in
      perturbation_original. Unresolved direction -> left as it was.
  R11 evidence given as a list of evidence objects -> the first object; the
      whole list is kept verbatim in evidence_original.
  R12 null_control absent, and the seat's own report text states one ->
      {command, value, note} copied from that text (source cited in note).
No claim, number or command is changed. Usage: normalise_r11.py <repo> <ids.txt> <outdir>
"""
import glob, json, os, sys
repo, ids, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, os.path.join(repo, "dev/audit/rounds/round10/intake"))
import normalise as N  # noqa: E402

schema = json.load(open(os.path.join(repo, "dev/audit/config/finding.schema.json")))
enum_cw = schema["definitions"]["evidence"]["properties"]["cpu_or_wall"]["enum"]
NULL_FROM_REPORT = {
    "D13-s3-03": {
        "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D13/s3/ci_seconds.py (RESULT null_control_single_commit_merges_omitted_share)",
        "value": 0.492,
        "note": "Copied from the seat's REPORT.md line 100-102 and proposed_fix_scope: single-commit PRs with no re-run attempt still omit 0.492, the merge-commit push run alone.",
    },
}
os.makedirs(out, exist_ok=True)
log = []
for fid in open(ids).read().split():
    src = glob.glob(os.path.join(repo, f"dev/audit/rounds/round11/*/*/findings/{fid}.json"))[0]
    f = json.load(open(src))
    p = f.get("perturbation")
    if isinstance(p, str):
        d, rule = N.direction(p)
        if d:
            f["perturbation_original"] = p
            f["perturbation"] = {"change": p, "expected_direction": d}
            log.append({"id": fid, "field": "perturbation", "before": f"(str, {len(p)} chars)", "after": f"object, expected_direction={d}", "rule": f"R10/{rule}"})
        else:
            log.append({"id": fid, "field": "perturbation", "before": p, "after": "(unchanged)", "rule": rule})
    ev = f.get("evidence")
    if isinstance(ev, list) and ev and all(isinstance(e, dict) for e in ev):
        f["evidence_original"] = ev
        f["evidence"] = dict(ev[0])
        log.append({"id": fid, "field": "evidence", "before": f"list of {len(ev)}", "after": f"first entry (value {ev[0].get('value')} {ev[0].get('unit')}); all kept in evidence_original", "rule": "R11"})
    N.normalise_finding(f, enum_cw, log, fid=fid)
    if "null_control" not in f and fid in NULL_FROM_REPORT:
        f["null_control"] = NULL_FROM_REPORT[fid]
        log.append({"id": fid, "field": "null_control", "before": "(absent)", "after": f"value {NULL_FROM_REPORT[fid]['value']} from REPORT.md", "rule": "R12"})
    f["_normalised_from"] = os.path.relpath(src, repo)
    json.dump(f, open(os.path.join(out, f"{fid}.json"), "w"), indent=1, ensure_ascii=False)
esc = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
rows = ["| id | field | before | after | rule |", "|---|---|---|---|---|"]
rows += [f"| {r['id']} | {r['field']} | {esc(r['before'])} | {esc(r['after'])} | {esc(r['rule'])} |" for r in log]
open(os.path.join(out, "NORMALISE-R11-REINTAKE.md"), "w").write("\n".join(rows) + "\n")
print("\n".join(rows))
