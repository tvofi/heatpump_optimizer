"""Joins part 2 (every cell driven) to the part 1 report beside this file. Not a harness. Run once from the repository root."""
import json, re
H = "dev/audit/rounds/round13/D16/s1/"; RUN = "PYTHONPATH=tests/hastub python3 " + H
d = json.load(open(H + "REPORT.json")); md = open(H + "REPORT.md").read()
res = dict(re.findall(r"RESULT (\w+)=(\S+)", open(H + "out/cells.txt").read()))
assert (res["cells"], res["cells_unreached"], res["checks_failed"]) == ("1022", "0", "0"), res
opr = re.findall(r"RESULT.*examined=\d+.*", open(H + "operation_read.txt").read())[-1]


def finding(i, sev, cls, stop, title, claim, mech, script, value, unit, sym, change, metric, prop, seam, null, note, fix, files, steps, tf=1.0):
    return {"id": f"D16-s1-{i:02d}", "step": "D16.M2" if i == 7 else "D16.M1", "severity": sev, "stop_rule_class": stop, "class_guess": cls, "title": title, "claim": claim, "mechanism": mech,
            "evidence": {"command": RUN + script, "harness_path": H + script, "value": value, "unit": unit, "baseline_sha": d["baseline_sha"], "machine": "4-core Linux container, 15 GB",
                         "cpu_or_wall": "count", "contention_note": "count, not a timing", "tolerance": "exact", "load1": 0.65, "thread_factor": tf},
            "instrumented_symbol": sym, "perturbation": {"change": change, "expected_direction": "to_zero", "observed_value": 0.0}, "metric_definition": metric, "phenomenon_property": prop,
            "seam_rule": seam, "null_control": {"command": RUN + script, "value": 0.0, "note": null}, "proposed_fix_scope": fix, "files": files, "reproduction_steps": steps, "scope": "D16-s1"}


P = "custom_components/heatpump_optimizer/"
new = [
    finding(6, "medium", "N-unreleased-hold", "bug", "A mixing-valve target or circulation-pump command the device loses is never sent again",
            "When the valve's target or a circulation pump's state changes at the device after the write (a device restart brings its own value back), the optimizer sends nothing while its own target stands: the space circulation pump stays off through heating steps and the valve stays at its old target.",
            "ValveTarget.command and circulation.command skip a write equal to their own record of the last one, and nothing compares that record with the entity's reading. The heat curve, the supply switch and the water set-point do recover in the same run.",
            "lost_write.py", 180.0, "min of 180 off target, valve and space pump alike; the hot-water pump 180, of which 75 are its own demand windows", "heatpump_optimizer.circulation:command",
            "lost_write.py --fix: the record is dropped where the entity reads another value (in memory): valve 0, space pump 0", "Minutes the entity shows another value than the optimizer's standing command, cycles 5 min apart.",
            "A record that suppresses a repeated write is released, with no person, once the entity reads another value than the one recorded.",
            "grep -n 'commanded_c is not None\\|record.get(entity_id) == on\\|self.commanded is not None' " + P + "*.py", "nothing lost at the device: valve 0, space pump 0",
            "Compare the record with the entity's reading before the skip, with the heat curve's bounded resend as the pattern. Whether a change by hand should instead be left alone is a design choice: today it is neither adopted nor corrected. The frequency record has the same skip but a watchdog that reports the difference; it was not measured.",
            [P + "circulation.py", P + "mixing_valve.py"], ["Run lost_write.py; read minutes_off_target_valve and _space_pump", "Run it with --fix"]),
    finding(7, "low", "new", "bug", "A supply write to an unavailable switch is sent and recorded as landed",
            "While the heat pump's power switch is unavailable, each cycle still calls turn_on, which Home Assistant drops for an unavailable entity, and notes the write in the duty ledger, whose contract is a write that landed.",
            "switch_supply has no delivers_to check, unlike the arbiter's slots, the valve, the frequency and the circulation pumps, and notes the write after any call that did not raise.",
            "supply_gone.py", 4.0, "writes noted as landed over 4 cycles with the switch unavailable (4 calls sent)", "heatpump_optimizer.pump_arbiter:switch_supply",
            "supply_gone.py --skip: switch_supply returns where delivers_to refuses the state (in memory): 0 calls, 0 noted", "duty_ledger.note_write calls for the supply slot while the switch entity is unavailable.",
            "No writer records a write as made while its entity is unavailable.", "grep -n 'delivers_to(' " + P + "*.py", "with the --skip arm; the switch comes on in the first cycle after its return in both arms, so the effect is the record, not the heat",
            "Check delivers_to in switch_supply before the call.", [P + "pump_arbiter.py"], ["Run supply_gone.py; read writes_noted_while_unavailable"]),
]
d["findings"] = [f for f in d["findings"] if f["id"] not in ("D16-s1-06", "D16-s1-07")] + new
ev = (f"cells.py drove all 1022 cells on the real coordinator: {res['cells_hit']} hit at the site in the state, {res['cells_no_write_owed']} where the state owes no write and the same case hit the site in partial; "
      "0 of 2310 checks failed (out/cells.txt, one verdict per cell in out/cells_verdict.tsv). A latch that never clears turns 84 checks red (--perturb stuck). ")
ext = {"D16.M1": "Each hold was broken, held, healed and seen to write again; the release that is missing is finding 06. product_reads.py cannot witness writers outside pump_arbiter.apply, nor the states boost-partial, disinfection and upgrade (findings 04 and 05); own run of its operation read: " + opr + ". Known open D16-s1-04 (stale on an idle step) was not driven.",
       "D16.M2": "Delivered values were graded against the plan arrays by rig.grade and per actuator. units_more.py covers climate and water_heater set-points in degC and Fahrenheit. Known open D16-s1-02 and -03 were met in part 1. In observe and off the supply switch, frequency, curve and valve still follow the plan: they have their own settings, so the row was applied to the mode and the two set-points."}
for r in d["coverage"]:
    r.update(examined=1022, not_reached=[], evidence=ev + ext[r["step"]]); r["redispatched"] = [{"item": x["item"], "state": "examined"} for x in r["redispatched"]]
d["unfinished"] = []
nf = [("every write and hold site in all 14 states: the refused, unread, capped or dropped write is held, and writes again on its own once the cause is gone, ending equal to a clean run", "cells.py", "0 of 2310 checks failed"),
      ("control changed to observe or off by a reload, 3 set-point units: mode and both set-points return to their baseline once and are not written again", "cells.py", "0 failures in 6 runs (case_duty)"),
      ("a disinfection cycle is credited at 59.0 for a target of 60.0, not at 58.9; the 1 degC margin is the documented one", "cells.py", "59.0 degC first credited"),
      ("plan gone stale: frequency, curve (offset and persistent), MQTT displace, valve and space pump are each handed back once, also after a refused hand-back", "cells.py", "0 failures (state baseline)"),
      ("set-points on climate and water_heater entities, degC and Fahrenheit, steps 0.5, 1 and 5; 6 of 12 fail with the unit conversion removed", "units_more.py", "0 of 12"),
      ("a refused compressor frequency, curve, valve, MQTT or pump write is retried within the documented interval", "cells.py", "0 failures over 14 states"),
      ("harness limit: the tank and room readings are held constant within a case, so no thermal feedback is measured here", "cells.py", "stated, not measured")]
have = {x["claim"] for x in d["non_findings"]}
d["non_findings"] += [{"claim": c, "command": RUN + s, "value": v} for c, s, v in nf if c not in have]
for h in ("cells.py", "lost_write.py", "supply_gone.py", "units_more.py", "build_part2.py"):
    if H + h not in d["harnesses"]:
        d["harnesses"].append(H + h)
d["leads"] = [{"owner_seat": "D16-s2", "file": P + "pump_arbiter.py", "symbol": "_pump_off",
               "what": "Entering a heating step from idle, the pass that switches the supply on writes the mode only; the tank and water set-points follow on the next pass (seen while driving cells.py, not measured). Whether the step tick makes that pass soon enough is a timing question."}]
json.dump(d, open(H + "REPORT.json", "w"), indent=1)
n, k = len(d["findings"]), len(d["non_findings"])
md = re.sub(r"## Result\n.*?\n## Method", f"## Result\n\n{n} findings, {k} non-findings. **All 1022 cells examined, none left unreached.** Part 1 (132 cells) and part 2 (the rest) are joined here.\n\n## Method", md, flags=re.S)
fm = ""
for f in new:
    fm += (f"### {f['id']} ({f['severity']}, {f['stop_rule_class']}): {f['title']}\n\n{f['claim']}\n\n- Measured: **{f['evidence']['value']}** {f['evidence']['unit']}\n- Command: `{f['evidence']['command']}`\n"
           f"- Mechanism: {f['mechanism']}\n- Perturbation: {f['perturbation']['change']}\n- Null control: {f['null_control']['value']} ({f['null_control']['note']})\n- Property: {f['phenomenon_property']}\n- Seams: `{f['seam_rule']}`\n- Fix scope: {f['proposed_fix_scope']}\n\n")
md = md.replace("## Non-findings\n", fm + "## Non-findings\n", 1)
rows = "".join(f"| {c} | {v} | `{s}` |\n" for c, s, v in nf)
md = md.replace("\n## The sites, classed (M1)", rows + "\n## The sites, classed (M1)", 1)
md = re.sub(r"## Coverage\n.*?(?=## Exposure)", "## Coverage\n\n| step | universe | examined | not reached |\n|---|---|---|---|\n| D16.M1 | 1022 | 1022 | 0 |\n| D16.M2 | 1022 | 1022 | 0 |\n\n" + ev + "\n\n- M1: " + ext["D16.M1"] + "\n- M2: " + ext["D16.M2"]
            + "\n- C1, C2: examined.\n\n## Leads\n\n- D16-s2, `pump_arbiter.py` `_pump_off`: " + d["leads"][0]["what"] + "\n\n## Unfinished\n\nNothing.\n\n", md, flags=re.S)
md = md.rstrip() + "\n" + "".join(f"- `{H}{h}`\n" for h in ("cells.py", "lost_write.py", "supply_gone.py", "units_more.py", "build_part2.py"))
open(H + "REPORT.md", "w").write(md)
print(n, k)
