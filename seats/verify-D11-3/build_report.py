"""Writes REPORT.json and REPORT.md from the votes below. Run: python3 build_report.py"""
import json, pathlib
H = pathlib.Path(__file__).parent; V = []
def v(id, vote, sev, value, metric, method, attacks, rep, ind, reach, cls, seam):
    V.append(dict(id=id, vote=vote, severity=sev, value=value, metric_definition=metric, method=method, attacks=attacks, reproduced=rep, independent_value=ind, reachable=reach, **{"class": cls}, seam_rule_enumerates=seam))
exec((H/"votes.py").read_text())
assert len(V) == 11 and all(str(x) != "" for r in V for x in r.values())
(H/"REPORT.json").write_text(json.dumps({"unit": "verify-D11-3", "votes": V}, indent=1, ensure_ascii=False) + "\n")
c = {k: sum(r["vote"] == k for r in V) for k in ("verify", "weaken", "refute", "unresolved")}
m = [f"# verify-D11-3: the D11 verifier's votes, round 13\n\nTree 9b111749abb5, Linux x86_64, 4 cores. {c['verify']} verify, {c['weaken']} weaken, {c['refute']} refute, {c['unresolved']} unresolved.\nEvery number is a count or an exit status; the box ran at load1 5 to 38 and thread_factor is 1.0 throughout, so none rests on a timing.\nHarnesses lie beside this file, each with its run line in the header.\n"]
for r in V:
    m.append(f"\n## {r['id']}: {r['vote']}, {r['severity']}\n\n- number: {r['value']}\n- metric: {r['metric_definition']}\n- method: {r['method']}\n- reproduced (V1): {r['reproduced']}\n- independent (V2): {r['independent_value']}\n- attacks: {r['attacks']}\n- reachable (V3): {r['reachable']}\n- class: {r['class']}\n- seam rule: {r['seam_rule_enumerates']}\n")
(H/"REPORT.md").write_text("".join(m)); print(c)
