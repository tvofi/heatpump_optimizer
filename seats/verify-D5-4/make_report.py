#!/usr/bin/env python3
"""Builds REPORT.json and REPORT.md of verify-D5-4 from the measured outputs. Run: python3 make_report.py (after v_units.py --json)."""
import json, os, re
H = os.path.expanduser("~"); R = H + "/verify-D5-4"
F = json.load(open(H + "/FINDINGS.json")); V1 = json.load(open(H + "/work/v1.json"))
U = json.load(open(R + "/v_units.json")); SE = json.load(open(H + "/work/seam.json"))
OVER = {"D5-s4-44": "d4ea6792d1: 'zero or less is off' is enforced by SecondSource.at, the only producer; a zero-capacity SourceStep is never built, so the sentence holds in the house",
        "D5-s4-58": "d728591566: 'a refit needs {need} settled days' is a true necessary condition; the unmentioned pairs gate makes it incomplete, not false"}
DUP = {"D5-s4-42": "its unit a1e4c5cc85 is D5-s4-02's fault", "D5-s4-43": "its unit 7357f83a96 is D5-s4-01's fault",
       "D5-s4-51": "its units ae3bd28160 and 2ad21dd16c are D5-s4-03's dual_path crash",
       "D5-s4-35": "its units 9948c42521 and 85ac80c8c3 state the same faults as D5-s4-56's strings", "D5-s4-56": "the same faults as two comment units of D5-s4-35",
       "D5-s4-47": "the same renamed verdict word as D5-s4-48", "D5-s4-48": "the same renamed verdict word as D5-s4-47",
       "D5-s4-41": "its unit f50a9f91a3 is the COP-sensor fact of D5-s4-58's three COP strings"}
NOTE = {
 "D5-s4-12": "the corpus tool prints tabled 8 (rotenso_windmi) and 2 (fisher_water_heatpump); the comment says six and two",
 "D5-s4-14": "partly right words: '2026-1-5' does sort last in Jan-Sep 2026, and does not from October 2026 on",
 "D5-s4-40": "peaks 9/5/4 kW: the threshold is 4 kW, so the 8 kW hour the comments call free is charged; the published figure itself is right",
 "D5-s4-43": "wood heat without a valve: buffer 34.76 C with and without 3 kW, room 20.80 -> 20.82 C, so it is not folded into the tank",
 "D5-s4-45": "52 units are 51 faults: bdb31f0c06 and cfa462f89b state one window fallback twice",
 "D5-s4-47": "run: the assumed select with no duty sensor closes 'unmeasured', the header says 'unknown'",
 "D5-s4-48": "run with --assumed: the one-end arm closes 'unmeasured', the header says 'unknown'",
 "D5-s4-54": "the finder's 'only r12_emitter_rows.py imports it' is wrong: tests/features_model.py loads it too; no production module does, which is what the sentence needs",
 "D5-s4-57": "the 11 units are one English sentence, its 5 repeats as a translation key and 5 translations: one fault. Driven: single zone, 50 C, 1 h, no power -> 49.52 C",
 "D5-s4-58": "the lower edge is the plan less sigma and is floored nowhere (45.5 C at sigma 2 -> 43.5 C under a 45 C minimum), so the three translated notes are false for a stronger reason than the finder's, and the English original is false too (a lead)",
}
votes = []
def add(f, **k):
    k = {"id": f["id"], **k}; assert all(v not in ("", None, []) for v in k.values()), k; votes.append(k)
for f in F:
    i = f["id"]
    if i == "D5-s4-01":
        add(f, vote="verify", severity="medium", value=1,
            metric_definition="zone-group installs (layouts x group counts) whose own card Tidy + Save payload SERVICE_SCHEMA_APPLY_TOPOLOGY refuses",
            method="finder's probes.py with its perturbation; own v_zone_save.py: the real card's drawing, LayoutEditor.tidy and save in Node, its payload through the real schema",
            attacks="What goes wrong: a household with zone groups cannot save a layout after moving a zone box or pressing Tidy, the layout change is lost with the positions, an error is shown, and Undo plus a save without moving a zone box is the way round. Heating is unaffected, so not high. Reach attacked: not only a drag, Tidy alone sends every box, 6 of 6 refused. Null control 0 of 3 houses without groups. Perturbation to 0 in both harnesses. Same fault as D5-s4-43 unit 7357f83a96.",
            reproduced=1, independent_value="6 of 6 refused; null 0 of 3; zone places admitted: 0 of 6",
            reachable="yes: the admin's layout editor in the real card, and the service schema Home Assistant applies; no stub in the path measured",
            **{"class": "N-vocabulary-drift"}, seam_rule_enumerates="no: it finds the set and the schema, not the card's box and save side, where the refused keys are made")
        continue
    if i == "D5-s4-02":
        add(f, vote="weaken", severity="low", value=55.0,
            metric_definition="lowest tap temperature, less the tap minimum, that a written combi target delivers where the need exceeds the user's limit, over 534 set-point, minimum and effectiveness cells per entity step",
            method="finder's probes.py with its perturbation; own v_combi.py sweep of dhw_step_target_c over steps 0.5, 1 and 5 C",
            attacks="What goes wrong in the house: the store is asked for less than the need by up to 4.44 K (0.89 K on a 1 C step), but the need carries a 4 K tap margin and the written target still gives the tap its minimum in every one of 1602 cells (lowest margin 0.0 K at step 5, 3.2 K at step 1). The docstring is false and no cold tap follows from the rounding, hence low. Perturbation (round up): 0 cells below the need. Null control, a tank that is no combi: no raised need, and steps 0.5 and 1 write no shortfall. Same fault as D5-s4-42 unit a1e4c5cc85.",
            reproduced=55.0, independent_value="334 of 534 cells under the need at step 5, 287 at step 1, 260 at step 0.5; lowest tap margin 0.0, 3.2 and 3.6 K",
            reachable="yes: pump_arbiter, setpoint_check and dhw_start call it with the entity's grid on a combi install",
            **{"class": "I5"}, seam_rule_enumerates="yes: it lists every caller and every bounded() rounding")
        continue
    if i == "D5-s4-03":
        add(f, vote="verify", severity="low", value=6,
            metric_definition="accused header commands that exit non-zero with a traceback and print no RESULT line, each in a fresh one-commit copy of the tree",
            method="finder's run_headers.py, base and perturbed; own v_headers.py",
            attacks="Who meets it: a developer or judge who re-runs the harness; no household does. Null control 0 of 2. Perturbation: the eg_b11 stub repaired runs, 6 -> 5. Attack that lands in part: moved_paths.py already flags dual_path.py [STALE?], and dev/audit/README.md makes such a harness a record that is not re-run, so 5 commands of 4 harnesses are live faults. Overlaps D5-s4-51 (dual_path).",
            reproduced=6, independent_value="6 crash, 1 of them already a record by the README's rule; null 0 of 2",
            reachable="developer only: the harness headers; production code is not at fault",
            **{"class": "I5"}, seam_rule_enumerates="yes for this directory: it lists every tracked harness there; it does not run them")
        continue
    rows = U[i]; n = len(rows); mine = sum(r[5] == "contradicted" for r in rows); drv = sum(r[2] == "driven" for r in rows)
    got = int(V1[i][1]); s = SE[i]; strings = f["metric_definition"].startswith("user-visible")
    kind = "strings" if strings else "comment units"
    at = (f"The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the {n} was read against the code it describes and given its own check, {drv} by driving production code. "
          f"Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. ")
    if i in OVER: at += f"Overturned: {OVER[i]}. "
    if i in NOTE: at += NOTE[i][0].upper() + NOTE[i][1:] + ". "
    if i in DUP: at += "Overlap: " + DUP[i] + ". "
    at += "Consequence: " + ("a reader of the text is told something untrue; nothing in the house is controlled by it." if strings else "a maintainer is misled; the house does nothing wrong.")
    dev = f["files"][0].startswith(("tests/", "dev/"))
    if i == "D5-s4-56": reach = "no: the strings are Domain.whole documentation, read by no production or test code found, so the finder's user-visible does not hold; maintainers read them"
    elif i == "D5-s4-59": reach = "developer only: a test's printed name"
    elif dev: reach = "developer only: a harness or test file that never runs in Home Assistant"
    elif strings: reach = "yes: shown in the card's interface in real Home Assistant"
    else: reach = "the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs"
    add(f, vote="weaken" if mine < n else "verify", severity="low", value=mine,
        metric_definition=f"{kind} of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)",
        method=f"finder's c1.py, base and both perturbations; own v_units.py with v_table.py ({n} checks, {drv} driven)", attacks=at,
        reproduced=got, independent_value=mine, reachable=reach, **{"class": "I5"},
        seam_rule_enumerates=f"yes: exit {s[0]}, {s[1]} units listed, all {s[2]} of the {s[3]} disputed ones among them")
json.dump({"unit": "verify-D5-4", "votes": votes}, open(R + "/REPORT.json", "w"), indent=1, ensure_ascii=False)
import collections
c = collections.Counter(v["vote"] for v in votes)
md = ["# verify-D5-4, audit round 13", "", f"{len(votes)} findings: " + ", ".join(f"{k} {c[k]}" for k in ("verify", "weaken", "refute", "unresolved")) + ".", "",
      "Counts and delivered values only, so contention does not touch them; load1 was 1.5 to 6.6 over the runs, thread_factor 1.00 to 1.08.", "",
      "Harnesses: `v_zone_save.py` (01), `v_combi.py` (02), `v_headers.py` (03), `v_units.py` with `v_table.py` (04 to 59, and the units inside 03).",
      "Evidence quotes for the units were gathered by read-only helpers; every check, run and vote is the verifier's.", ""]
for v in votes:
    md += [f"## {v['id']}: {v['vote']}, {v['severity']}", "", f"- metric: {v['metric_definition']}", f"- finder's number re-run: {v['reproduced']}; mine: {v['independent_value']}",
           f"- method: {v['method']}", f"- attacks: {v['attacks']}", f"- reach: {v['reachable']}", f"- class {v['class']}; seam rule enumerates: {v['seam_rule_enumerates']}", ""]
md += open(R + "/LEDGER_SAMPLE.md").read().splitlines()
open(R + "/REPORT.md", "w").write("\n".join(md) + "\n"); print(dict(c), len(votes))
