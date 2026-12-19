#!/usr/bin/env python3
"""Build JUDGE.json, issues.jsonl and SUMMARY.md for the R12 pre-intake D3 judge."""
import json, sys
from pathlib import Path

S = Path(sys.argv[1])
OUT = Path(sys.argv[2])
BASE = "20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674"
CLOSE = f"Baseline: {BASE}. Round-12 intake: re-verify at the round's own baseline before acting."

F = {}
for k in ("k1", "k2", "k3"):
    for line in (S / f"in/find-{k}.jsonl").read_text().splitlines():
        if line.strip():
            d = json.loads(line); d["_ref"] = f"refs/heads/r12pre/find/D3-{k}"; F[d["id"]] = d
V = {}
for lens in ("L1", "L2", "L3"):
    for line in (S / f"in/ver-{lens}.jsonl").read_text().splitlines():
        if line.strip():
            d = json.loads(line); V.setdefault(d["id"], {})[lens] = d


def votes(fid):
    out = []
    for lens in ("L1", "L2", "L3"):
        v = V.get(fid, {}).get(lens, {})
        sev = v.get("severity_v3")
        out.append(f"{lens} {v.get('verdict', 'none')}" + (f" ({sev})" if sev else ""))
    return "; ".join(out)


def harness_of(fid):
    h = F[fid]["harness"]
    if isinstance(h, list):
        h = " ; ".join(h)
    ref = F[fid]["_ref"]
    where = {"k1": "probes/", "k2": "harness/", "k3": "harness/ (the command calls it h/)"}[fid.split("-")[1]]
    return f"`{h}`  \nHarness source: `{where}` on `{ref}`; keep it outside the tree under test (k3's trap: an untracked file in the tree reddens tests/entities.py)."


# Judge re-runs (2026-12-19, load1 0.2-0.6, thread_factor 1, OMP_NUM_THREADS=1).
RERUN = {
    "D3-k1-5": "Judge re-ran thermal_model_168_GUARD_OFF.py: mutant dhw_min_0600_0830 30.512 degC; null holiday_windows_field None, in_force_holiday [(6.0, 8.5), (17.0, 22.0)], dhw_kwh 5.3254, dhw_min 45.860. Reproduced.",
    "D3-k1-7": "Judge re-ran coordinator_5430_GUARD_OFF.py: mutant health_calls 10; null refusal 'observed_cop', cop_scale_after_10 1.000000, health_calls 0. Reproduced.",
    "D3-k1-1": "Judge re-ran optimizer_3094_CMP_BOUND_end.py: mutant plan_maxabs_diff 2.917 kW; null plan_maxabs_diff 0.000, plan_kwh 64.8261, plan_cost 65.5893. Reproduced.",
    "D3-k1-8": "Judge re-ran coordinator_582_CMP_BOUND_lo.py: mutant current_displace 0.0, boundary_resend_skipped True; null current_displace -20.0, boundary_resend_skipped False. Reproduced.",
    "D3-k2-1": "Judge re-ran ledger_reason_lines: reason_keys_in_frozen_lines 0 -> 1, total_sek 150.0 both arms. Reproduced.",
    "D3-k2-2": "Judge re-ran setpoint_zero_step: on_entity_grid_21_3 21.0, exception none -> None, ZeroDivisionError. Reproduced.",
    "D3-k2-6": "Judge re-ran receipt_retention: receipts_kept_after_roll 24 -> 25, keep_months 24 both arms. Reproduced.",
    "D3-k3-1": "Judge re-ran probe.py dhwl510: base [0.8913 x7, 3.5, 0.8913] vs mutant [0.2053, 0.2, ...] differs=1; --null differs=0. Reproduced.",
    "D3-k3-2": "Judge re-ran probe.py away293: base 1.0 mutant 24.0 differs=1; --null differs=0. Reproduced.",
    "D3-k3-4": "Judge re-ran probe.py freq165: base [0.05] mutant [0.042] differs=1; --null differs=0. Reproduced.",
    "D3-k3-5": "Judge re-ran probe.py scen369: base 12.345 mutant 12345.0 differs=1; --null differs=0. Reproduced.",
    "D3-k3-7": "Judge re-ran probe.py presets264: upper_floor_thermal_mass 4.55 -> 1.4 differs=1; --null differs=0. Reproduced.",
}


def section(fid):
    f = F[fid]
    l3 = V.get(fid, {}).get("L3", {})
    parts = {
        "claim": f"**{fid}.** {f['claim']}",
        "evidence": f"- {fid}: {f['evidence']}"
        + (f"  \n  Line that should be pinned: {l3['missed_line']}" if l3.get("missed_line") else "")
        + (f"  \n  Check that should fail: {l3['should_fail']}" if l3.get("should_fail") else ""),
        "harness": f"- {fid}: {harness_of(fid)}  \n  Metric: {f.get('metric', '')}",
        "pert": f"- {fid}: {f['perturbation']}" + (f"  \n  - {RERUN[fid]}" if fid in RERUN else "  \n  - Judge did not re-take this one; all three lenses reproduced it."),
        "null": f"- {fid}: {f['null_control']}",
        "fix": f"- {fid}: {f['fix']}",
        "suite": f"- {fid}: votes {votes(fid)}. {V.get(fid, {}).get('L1', {}).get('reason', '')}",
    }
    return parts


ISSUES = [
    dict(ids=["D3-k1-5"], sev="high", cls="bug",
         title="[D3] No check fails when holiday hot-water windows default to none instead of everyday",
         sevtext="high. If the guard regresses, a holiday-calendar install with no holiday hot-water spec (the default) loses every hot-water window on holidays and the tank is planned cold through the morning window (dhw_min 45.9 -> 30.5 degC). Reach needs a holiday calendar configured.",
         seam="custom_components/heatpump_optimizer/thermal_model.py:_holiday_dhw_windows (loader ThermalParameters.from_config); test home tests/features.py from_config section"),
    dict(ids=["D3-k1-7"], sev="high", cls="bug",
         title="[D3] No check fails when the COP learner folds zero-heat intervals",
         sevtext="high. If the observed-COP refusal at coordinator.py:5430 regresses, a 0.15 kW thermal reading folds 20 samples and drags cop_scale 1.000 -> 0.552 (L2), silently changing every plan's COP. The NaN-heat arm and COP_REFUSED_MODELLED are sibling seams not yet probed (L3).",
         seam="custom_components/heatpump_optimizer/coordinator.py COP learner (cop_evidence caller); test home tests/guard_pins.py"),
    dict(ids=["D3-k1-1"], sev="medium", cls="bug",
         title="[D3] Holiday day/night setback boundaries at day_start and day_end are unpinned",
         sevtext="medium. Either boundary mutant moves the comfort floor by 2-4 K on one step per holiday day; plan cost 65.59 -> 66.37 SEK in the finder's scenario.",
         seam="custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig.holiday_setback / get_temp_bounds; test home tests/guard_pins.py holiday pin"),
    dict(ids=["D3-k1-8"], sev="medium", cls="bug",
         title="[D3] ECL110 displace window edges (exactly -20 / +20) are unpinned",
         sevtext="medium. A strict-comparison regression refuses a displace payload exactly at a configured window edge (6/6 -> 3/6 accepted shapes, L2), so the controller holds 0.0 instead of -20.0.",
         seam="custom_components/heatpump_optimizer/coordinator.py:_within_window (ECL110 state ingress); test home tests/features.py ECL110 window check"),
    dict(ids=["D3-k2-2"], sev="medium", cls="bug",
         title="[D3] No check fails when a step-0 set-point entity raises ZeroDivisionError",
         sevtext="medium. If the step-0 guard at inputs.py:678 regresses, every set-point write to a climate or number entity stating step 0 raises. Needs an integration that publishes a step of exactly 0; frequency not measured.",
         seam="custom_components/heatpump_optimizer/inputs.py set-point grid snap (line 678); test home tests/features_inputs.py"),
    dict(ids=["D3-k2-1", "D3-k2-6"], sev="medium", cls="bug",
         title="[D3] Monthly receipt freeze: billed-line filter and 24-month retention unpinned",
         sevtext="medium. Regressions leak reason:* attribution lines into the persisted, published frozen receipt (total unchanged), or keep a 25th receipt past the 24-month ledger (grows by one per month).",
         seam="custom_components/heatpump_optimizer/ledger.py freeze_month_report / roll_receipts; test home tests/features.py UX-6 block. Sibling retention sites ledger.py:375 and wear.py:193 (L3)."),
    dict(ids=["D3-k2-3", "D3-k2-5", "D3-k2-7"], sev="low", cls="bug",
         title="[D3] Accuracy tracker: lead-sigma alpha, promise clamp and PROMISE_DAYS unpinned",
         sevtext="low. Each regression changes a published accuracy figure (lead sigma 0.508 -> 0.744 over a step change, L2; no plan_replay for a tank install with a <24 h plan; kept promise days 2 -> 4). The existing PROMISE_DAYS check compares against its own constant, so it cannot fail.",
         seam="custom_components/heatpump_optimizer/accuracy.py (PROMISE_DAYS :72, lead alpha :161, promise clamp :567); test home tests/features.py accuracy checks"),
    dict(ids=["D3-k2-9"], sev="low", cls="bug",
         title="[D3] read_state publishes '' instead of None for an absent mode entity, unpinned",
         sevtext="low. The published mode_state moves None -> '' for the unconfigured and the missing-entity slot. Sibling read_bool inputs.py:1338 (L3).",
         seam="custom_components/heatpump_optimizer/inputs.py:read_state (line 1303); test home tests/features_inputs.py"),
    dict(ids=["D3-k1-2", "D3-k1-3"], sev="low", cls="hygiene",
         title="[D3] DHW planner work shortcuts (contention drop, min-run fast path) unpinned",
         sevtext="low (hygiene). Plans are bit-identical in both arms; the regression costs LP size (147456 -> 239616 cells, ~0.02 s per solve, L2) or one extra slot test on a rare fast path.",
         seam="custom_components/heatpump_optimizer/dhw_planner.py DhwPlanner._plan_dhw_min_cost (contention block) and _apply_dhw_min_run (fast path); test home tests/guard_pins.py work-count pins"),
    dict(ids=["D3-k1-4"], sev="low", cls="hygiene",
         title="[D3] grid_fee min_component tie between fixed and rules is unpinned",
         sevtext="low. On an exact fixed/rule tie the sign notice names 'rules' instead of 'fixed'; the rate is unchanged.",
         seam="custom_components/heatpump_optimizer/grid_fee.py:min_component; test home tests/features.py grid_fee_sign check"),
    dict(ids=["D3-k3-1"], sev="medium", cls="bug",
         title="[D3] No check fails when a learner rollback stops restoring the 24-hour DHW draw profile",
         sevtext="medium. After a rollback (service or automatic) the drifted draw profile keeps shaping the published DHW plan (max profile diff 0.0 -> 1.96, L2).",
         seam="custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.apply_payload (line 510); sibling store loader dhw_learning.py:473-476 (L3); test home tests/features.py apply_payload restore check"),
    dict(ids=["D3-k3-2"], sev="medium", cls="bug",
         title="[D3] No check fails when away recovery estimate stops at target reached",
         sevtext="medium. Every recovery estimate becomes 24 h (8.25 h -> 24.0 h through resolve(), L2), so recovery starts ~16 h early on every away period with a return time: a bounded energy cost, no comfort loss.",
         seam="custom_components/heatpump_optimizer/away.py:estimate_recovery_hours (line 293); test home tests/features.py away checks"),
    dict(ids=["D3-k3-4"], sev="medium", cls="bug",
         title="[D3] FrequencyMap.observe warm-up plain mean for young decile buckets is unpinned",
         sevtext="medium. The bucket reads 0.0448 -> 0.0362 kW/Hz and, in freq_control_mode 'control', the first evidenced recommendation moves 48 Hz -> 100 Hz (L2); it fades as the EWMA folds more samples.",
         seam="custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe (line 165); test home tests/features.py frequency-map checks"),
    dict(ids=["D3-k3-7"], sev="medium", cls="bug",
         title="[D3] Preset derive drops upstairs floor-heating slab mass with no check failing",
         sevtext="medium. A floor-heating-upstairs two-zone preset seeds upper_floor_thermal_mass 1.4 instead of 4.55 (~3.25x too little) until learning corrects it; the entities.py sweep is range-only.",
         seam="custom_components/heatpump_optimizer/presets.py:derive (line 264; siblings 246/266, L3); test home tests/features.py quick_setup preset checks"),
]

D7_SURVIVOR = "[D7] scenario_offer._scale_stat_value keeps its own partial unit table"

VOIDS = {
    "D3-k1-6": "Suite kills it. Judge re-ran: tests/dst_checks.py (run by tests/features.py:29615 as a subprocess with HASTUB_TZ=Europe/Stockholm, checked for rc 0) reads rc=0 'ALL 142 DST / QUARTER-GRID CHECKS PASSED' at baseline and rc=1 ZeroDivisionError at thermal_model.py:3549 with line 3546 `cold <= 0.0` -> `cold < 0.0`. The finder did not run features.py. Not a suite gap.",
    "D3-k3-3": "Harness moves only at the leaf on a naive datetime (judge re-ran probe.py away550: 2.0 -> 4.0; null 2.0). Every production caller of _apply_return passes parse_return_time output (away.py:603-614, coordinator.py:9585), and parse_return_time returns drift.stored_instant(value, DEFAULT_TIME_ZONE), which localises any naive value (drift.py:138). At the production entry both arms read 2.0 (L1, L2, L3 executed). The mutant is equivalent from production; line 550 is a dead defensive branch (a D7 lead), not a suite gap.",
    "D3-k3-6": "Harness moves only at the helper (judge re-ran probe.py pv67: [0,0,0] -> [0,2.4,4.8]; null flat). The sole caller coordinator.py:9549-9551 returns zeros for enabled=False before calling forecast_production_kw, and with enabled and peak_kw=0 the formula (pv.py:70-75) multiplies by peak_kw and clips to [0, peak_kw], giving zeros in both arms. Equivalent on every reachable input (L2, L3 executed).",
    "D3-k2-4": "Harness moves on a non-finite actual (judge re-ran lead_nan_actual: has_lead_history 0 -> 1, pending 1 -> 0). The production actual comes from InputReader, which raises on a non-finite state at inputs.py:956-957 and records not_numeric (inputs.py:1257-1258); the claimed NaN sigma does not occur from a live reading (L3 executed). Defence-in-depth guard; not a suite gap on a reachable behaviour.",
    "D3-k2-8": "Harness moves on a NaN volume (judge re-ran buffer_nan_volume: lo/hi 0.5/30.0 -> nan/nan). A NaN volume is excluded by the config flow (10-1500 L), finite_float and JSON storage; 303 config-reachable volumes give identical bounds in both arms (L3), and 0 or negative volumes are floored by max(v, 1e-6) before the guard (L2). For a NaN volume the planner-facing coefficient is already NaN at baseline (L2). Not a suite gap on a reachable behaviour.",
}


def body(issue):
    secs = [section(i) for i in issue["ids"]]
    j = lambda k: "\n".join(s[k] for s in secs)
    return "\n\n".join([
        "## Claim\n" + "\n\n".join(s["claim"] for s in secs),
        f"## Evidence at the baseline sha, file:line\nBaseline {BASE}.\n" + j("evidence") + "\n\nSuite side and verifier votes:\n" + j("suite"),
        "## Harness\n" + j("harness"),
        "## Perturbation with both readings\n" + j("pert"),
        "## Null control\n" + j("null"),
        "## Severity\n" + issue["sevtext"],
        "## Owning seam\n" + issue["seam"],
        "## Suggested fix\n" + j("fix"),
        "## Finding ids\n" + ", ".join(issue["ids"]),
        CLOSE,
    ])


issues, judge = [], {}
for iss in ISSUES:
    b = body(iss)
    for w in ("close #", "closes #", "fix #", "fixes #", "resolve #", "resolves #"):
        assert w not in b.lower(), (iss["title"], w)
    assert len(iss["title"]) < 90 and iss["title"].startswith("[D3] "), iss["title"]
    issues.append({"title": iss["title"], "body": b, "severity": iss["sev"], "dimension": "D3"})
    for fid in iss["ids"]:
        judge[fid] = {"ruling": "real", "issue_title": iss["title"], "severity": iss["sev"],
                      "stop_rule_class": iss["cls"], "class": "I1",
                      "verifier_votes": votes(fid),
                      "reason": (RERUN.get(fid, "Not re-taken by the judge; all three lenses reproduced it, moved under its perturbation, null flat.")
                                 + (f" Grouped with {', '.join(x for x in iss['ids'] if x != fid)}: one owning seam, one fix." if len(iss["ids"]) > 1 else ""))}
judge["D3-k3-5"] = {"ruling": f"duplicate-of D7: {D7_SURVIVOR}", "verifier_votes": votes("D3-k3-5"),
                    "reason": RERUN["D3-k3-5"] + " Dedup test: with the D3 mutant (scenario_offer.py:369 `if src_unit == \"Wh\":` -> `if False:`) the D7 harness M8-B_parse_agreement.py (refs/heads/r12pre/find/D7-k3) moves disagreements_unit 12 -> 13. Same owning seam; the D7 fix (delegate _scale_stat_value to the inputs normalizers) removes the line and its pin lives with the normalizers."}
for fid, why in VOIDS.items():
    judge[fid] = {"ruling": "void", "verifier_votes": votes(fid), "reason": why}

assert set(judge) == set(F), set(F) ^ set(judge)
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "JUDGE.json").write_text(json.dumps({"baseline": BASE, "dimension": "D3", "security_privacy_dropped": 0,
                                            "findings": dict(sorted(judge.items()))}, indent=1) + "\n")
(OUT / "issues.jsonl").write_text("".join(json.dumps(i) + "\n" for i in issues))
print(len(issues), "issues;", sum(1 for v in judge.values() if v["ruling"] == "real"), "real;",
      sum(1 for v in judge.values() if v["ruling"] == "void"), "void;",
      sum(1 for v in judge.values() if v["ruling"].startswith("duplicate")), "duplicate")
