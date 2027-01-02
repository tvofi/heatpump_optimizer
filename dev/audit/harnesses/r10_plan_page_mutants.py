#!/usr/bin/env python3
"""R10-PLAN-ARTIFACT: each behaviour plan_page.py's self-test pins dies alone.

Each mutant is one exact one-occurrence replacement in
tools/audit/seat/plan_page.py, tools/plan/replan.py (the freshness rule the
page shares), tools/audit/seat/state_docs.py (which publishes the page) or
tools/audit/seat/plan_phases.py (the round's phases section the page draws).
The driver applies one, runs `plan_page.py --self-test` (and the mutated
file's own `--self-test` too, and every one for M0), restores
the file byte for byte, and refuses to start on a file with uncommitted edits.
Metric, one line per mutant:

  RESULT mutant=<name> rc=<rc> fails=<n> verdict=killed|SURVIVED|CRASHED

then the FAIL lines. A mutant that kills only by crashing (no FAIL line) is
CRASHED, not killed. Null control: M0, nothing replaced, must print rc=0
fails=0; a replacement whose text is not found exactly once aborts.

    python3 dev/audit/harnesses/r10_plan_page_mutants.py [NAME ...]
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
PAGE = "tools/audit/seat/plan_page.py"
PLAN = "tools/plan/replan.py"
STATE = "tools/audit/seat/state_docs.py"
PHASES = "tools/audit/seat/plan_phases.py"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mutant_guard  # noqa: E402 -- restores the mutated file on a kill (SIGTERM/SIGINT) and refuses a leftover mutant

MUTANTS = [
    ("M0", PAGE, None, None),
    ("live", PAGE, "elif pg.get(\"live\"):", "elif False:"),
    # R11-PLAN-PAGE-TWO-TAB: liveness is replan's, the lede's refs clause is evidence-only,
    # and the next round stays off this round's tab and closure (carry 0's null control).
    ("live-by-stage-word", PAGE, "elif pg.get(\"live\"):", "elif _stage(entry) in replan.LIVE_STAGES:"),
    ("demoted-suffix", PAGE, "        if g in demoted:\n", "        if False:\n"),
    ("page-round-exclusion", PAGE, "    roster = roster_lib.round_roster(roster, round_n) if later else roster\n", ""),
    ("page-round-issues", PAGE, "    if theirs - mine:\n", "    if False:\n"),
    ("plan-round-exclusion", PLAN, "    plan = build_plan(roster_lib.round_roster(roster, round_n), durations,",
     "    plan = build_plan(roster, durations,"),
    ("lede-refs-unconditional", PAGE, "if gen.get(\"liveness\") == \"evidence\" else \"\")", "if True else \"\")"),
    ("blocked", PAGE, "elif blk and not part:", "elif False:"),
    ("hotfix-mark", PAGE, "g not in done and roster_lib.is_hotfix(entry),",
     "g not in done and False,"),
    ("hotfix-gates-crit", PAGE, "gating_crit = {a for c in crit if c in G",
     "gating_crit = {a for c in () if c in G"),
    # Round 2's four survivors (fix review 9774026d05): the mark as rendered,
    # and each term of the row's `hot` and of `gating_crit`.
    ("hot-render", PAGE, '           if r["hot"] else "")', '           if False else "")'),
    ("hot-gates", PAGE, "if a in G and roster_lib.gates(G[a])}", "if a in G}"),
    ("hot-notdone", PAGE, "g in gating_crit and g not in done and", "g in gating_crit and"),
    ("hot-crit", PAGE, "gating_crit = {a for c in crit if c in G for a",
     "gating_crit = {a for c in G for a"),
    ("closure-conditions-text", PAGE, "{', '.join(summ.get('closure_conditions') or",
     "{', '.join([] or"),
    ("partial", PAGE, "if m and m.group(1) in G:", "if False:"),
    ("blocked-by-less-done", PAGE,
     "if a in G and a not in discharged and roster_lib.gates(G[a])]",
     "if a in G]"),
    ("pr-by-merge-commit", PAGE,
     "if sha.startswith(commit) or commit.startswith(sha[:len(commit)]):", "if False:"),
    ("pr-by-branch", PAGE, "            by_group[g] = p[\"number\"]", "            pass"),
    ("pr-sha8-fallback", PAGE, "label, pr = f\"merged at {commit[:8]}\", \"merged\"",
     "label, pr = \"folded into another group (no merge of its own)\", \"merged\""),
    ("branch-tail-fallback", PAGE,
     "return tails.get(tail) or tails.get(tail.replace(\"-pr\", \"\"))", "return None"),
    ("title-fallback", PAGE,
     "return named.pop() if len(named) == 1 else None", "return None"),
    ("closed-strike", PAGE, "(\"\" if is_open else \" closed\")", "\"\""),
    ("tracking-excluded", PAGE,
     "if i[\"state\"] == \"OPEN\" and i[\"number\"] not in TRACKING_ISSUES)",
     "if i[\"state\"] == \"OPEN\")"),
    ("page-refuses-stale", PAGE, "    if stale:\n        bad.append", "    if False:\n        bad.append"),
    ("freshness-rule", PLAN, "if have != want:", "if False:"),
    # Round 2: the fix review's survivors B to E (probe/rev-2558-e98d4b97).
    # B moved with its rule (2026-11-01): `replan.check_plan` refuses a plan
    # recording no model, which the page reads through C, so the page's own
    # duplicate refusal was deleted and the mutant targets the one owner.
    ("B-model-record-refusal", PLAN,
     "        bad.append(\"model: the plan records no duration model (generated.model)\")",
     "        pass"),
    ("C-check_plan-refusal", PAGE, "bad = replan.check_plan(plan)", "bad = []"),
    ("D-caption-drawn-count", PAGE, "f\"start, ETA and wave. {drawn} of",
     "f\"start, ETA and wave. {max(0, len(chain) - 1) - drawn} of"),
    ("E-explicit-ref-wins", PLAN, "    ref = ref or gen.get(\"roster_ref\") or \"\"",
     "    ref = gen.get(\"roster_ref\") or ref or \"\""),
    # R10-PLAN-PRIO: the Tier column is the plan's computed dispatch priority.
    ("tier-column", PAGE,
     '{r["tier"] if r["tier"] is not None else "—"}', '"—"'),
    # R10-ORCH-PLANPAGE: the scratch generator's five defects (orch-machinery
    # DESIGN.md S8, 6.7), each mutant restoring its pre-fix shape.
    ("defect-1-hardcoded-override", PAGE,
     "    G = roster_lib.groups_of(roster)\n    PG = plan[\"groups\"]",
     "    G = roster_lib.groups_of(roster)\n    G.update({g: {**G[g], \"resume\": "
     "{\"stage\": \"not-started\"}} for g in list(G)[:1]})\n    PG = plan[\"groups\"]"),
    ("defect-2-scratch-graph", PAGE,
     "blk = [a for a in entry.get(\"after\") or []\n",
     "blk = [a for a in {\"R9-READY\": [\"R9-LIVE\"]}.get(g, entry.get(\"after\") or [])\n"),
    ("defect-3-count-wrong-set", PAGE,
     "open_iss = (\"—\" if snap.get(\"offline\") else str(sum(",
     "open_iss = (\"—\" if snap.get(\"offline\") else str(len(snap[\"issues\"]) - 1 + 0 * sum("),
    ("defect-4-sha8-as-pr", PAGE,
     "label, pr = f\"merged at {commit[:8]}\", \"merged\"",
     "label, pr = f\"merged at {commit[:8]}\", f\"#{commit[:8]}\""),
    ("defect-5-absorbed-as-done", PAGE,
     "            st = \"held\"\n", "            st = \"done\"\n"),
    ("held-label", PAGE,
     "label = _stage(entry) + (f\" into {short(into)}\" if into else \"\") + sfx",
     "label = \"delivered\" + sfx"),
    ("unavailable-page-written", PAGE,
     "    Path(html_out).write_text(unavailable_page(what), encoding=\"utf-8\")\n",
     "    pass\n"),
    ("state-page-published", STATE, "        return {page_path: text}, None",
     "        return {}, None"),
    ("state-keeps-last-good", STATE,
     "    return ({} if held else {page_path: text}), why",
     "    return {page_path: text}, why"),
    ("state-unavailable-where-none", STATE,
     "    return ({} if held else {page_path: text}), why", "    return {}, why"),
    ("state-unread-exits-1", STATE, "rc = 1 if unread else 0", "rc = 0"),
    ("state-crash-guard", STATE,
     'if r.returncode != 1 or "PLAN UNAVAILABLE" not in text:', "if False:"),
    ("unavailable-no-figures", PAGE,
     "f'<div class=\"stat\"><b>—</b><span>{e(v)}</span></div>'",
     "f'<div class=\"stat\"><b>0</b><span>{e(v)}</span></div>'"),
    # R11-PRE-PLAN-RENDER: one mutant per predicate of the phases file and section.
    ("phases-unknown-status", PHASES,
     "    if not isinstance(st, str) or st not in STATUSES:\n", "    if False:\n"),
    ("phases-status-unhashable", PHASES,
     "    if not isinstance(st, str) or st not in STATUSES:\n", "    if st not in STATUSES:\n"),
    ("phases-text-typed", PHASES,
     "if x.get(k) is not None and not isinstance(x[k], str)]", "if False]"),
    ("phases-items-list", PHASES,
     "if items is not None and not isinstance(items, list):", "if False:"),
    ("phases-item-name-text", PHASES,
     'isinstance(it.get("name"), str) and it["name"].strip()', 'it.get("name")'),
    ("phases-waiting-named", PHASES,
     'if st == "waiting" and not (isinstance(wo, str) and wo.strip()):', "if False:"),
    ("phases-unknown-phase", PHASES,
     "            bad.append(f\"{where}: unknown phase (one of {', '.join(order)})\")\n", ""),
    ("phases-order", PHASES, "if order.index(pid) <= last:", "if False:"),
    ("phases-iso-date", PHASES, "if ph.get(k) is not None and not _date_ok(ph[k]):", "if False:"),
    ("phases-not-started-date", PHASES,
     'if st == "not-started" and (ph.get("started") or ph.get("finished")):', "if False:"),
    ("phases-finished-not-done", PHASES, 'if ph.get("finished") and st != "done":', "if False:"),
    ("phases-forecast-basis", PHASES,
     'if not (isinstance(fc, dict) and isinstance(fc.get("basis"), str) and fc["basis"].strip()):',
     "if not isinstance(fc, dict):"),
    ("phases-unlisted-drawn", PHASES, "            for pid, title in PHASES]",
     "            for pid, title in PHASES if pid in given]"),
    ("phases-items-under-open", PHASES, 'if r.get("items") and r["status"] != "done":',
     'if r.get("items"):'),
    ("phases-waiting-label", PHASES,
     "return f\"waiting on {x['waiting_on']}\" if st == \"waiting\" else STATUSES[st]",
     "return STATUSES[st]"),
    ("phases-forecast-basis-shown", PHASES,
     "f'<div class=\"lanec\">{e(fc[\"basis\"])}</div>' if fc else", "'' if fc else"),
    ("phases-unavailable", PHASES, "    if bad:\n        return (f'<section>",
     "    if False:\n        return (f'<section>"),
    ("phases-newest-round", PHASES, "return max(found)[1] if found else None",
     "return min(found)[1] if found else None"),
    ("phases-no-host-path", PHASES, "        return p.name\n", "        return str(p)\n"),
    ("phases-drawn", PAGE,
     '"phases": plan_phases.section(*phases, axis=time_axis(plan),',
     '"phases": "" if True else plan_phases.section(*phases, axis=time_axis(plan),'),
    ("phases-shared-axis", PAGE, "plan_phases.section(*phases, axis=time_axis(plan),",
     "plan_phases.section(*phases, axis=None,"),
    ("phases-keep-groups-page", PAGE, '        "flow": flow_section(plan, rows, flow),',
     '        "flow": "" if phases else flow_section(plan, rows, flow),'),
    ("phases-cut-off-axis", PHASES, "if b < t0 or a > t_end:", "if False:"),
    ("phases-cut-since", PHASES, "f'{_when(r[\"started\"])}</text>' if a < t0 else \"\")",
     "f'{_when(r[\"started\"])}</text>' if False else \"\")"),
    ("phases-forecast-past-axis", PHASES, "            if a > t_end:\n", "            if False:\n"),
    ("phases-now-on-axis", PHASES, "    if t0 <= now <= t_end:\n", "    if True:\n"),
    ("phases-discovered", PAGE, "pf = a.phases or plan_phases.discover(", "pf = a.phases or (lambda *_, **__: None)("),
    # R13-PLAN-one-date: one closing date at every place, its parts, and none beside an unread input.
    ("closing-second-tile", PAGE, 'if cap.get("closure_without_pauses") and not told:', 'if cap.get("closure_without_pauses"):'),
    ("closing-second-note", PAGE, 'if cap.get("closure_without_pauses") and not plan.get("closing") else',
     'if cap.get("closure_without_pauses") else'),
    ("closing-block-drawn", PAGE, '"closing_block": closing_block(plan),', '"closing_block": "",'),
    ("closing-approved-tile", PAGE, "    if ap:\n", "    if False:\n"),
    ("closing-parts", PAGE, 'for x in c["parts"]]', "for x in []]"),
    ("closing-unread-why", PAGE, "could not be read ({why})", "could not be read"),
    ("closing-unread-stamp", PAGE, 'if x["kind"] != replan.ROUND_CLOSE]', "if True]"),
    ("closing-unread-line", PAGE, "    if cl:\n        cl_txt", "    cl = cl or end\n    if cl:\n        cl_txt"),
    ("closing-names-capped", PAGE, "if len(xs) > CLOSING_NAMES_MAX:", "if False:"),
    ("closing-tile-error", PAGE, "about.append(replan.closing_error(told))", "pass"),
    ("closing-tile-day", PAGE, '{_date(summ["closure"]) if', '{_when(summ["closure"]) if'),
    ("closing-dark-post-bars", PAGE, '"groups": {k: {**g, "start": None, "finish": None} if k in post else g', '"groups": {k: g'),
    ("closing-dark-post-finish", PAGE, '"summary": {**plan["summary"], "post_closure_finish": None},',
     '"summary": plan["summary"],'),
    ("closing-issue-day", PAGE, "cl_txt = f'closure {cl.strftime(\"%d %b\")}'",
     "cl_txt = f'closure {_when(iso_(cl))}'"),
    ("closing-next-day", PAGE, '{e(_date(nr["starts_at"]) if nr["starts_at"] else "not known")}',
     '{e(_when(nr["starts_at"]) if nr["starts_at"] else "not known")}'),
    ("closing-list-after", PAGE, "{f['after_merged']} of them merged", "{len(f['after'])} batches merged"),
]


def fail_name(line: str) -> str:
    """A self-test FAIL line without its `(got: ...)` evidence tail; the one
    grammar of that line, shared with r10_plan_issues_chart_mutants.py."""
    return re.sub(r"\(got: .*", "", line)


def main(argv: list[str]) -> int:
    chosen = mutant_guard.select(MUTANTS, argv, name=lambda m: m[0])
    mutant_guard.arm([PAGE, PLAN, STATE, PHASES])
    survived = 0
    for name, rel, old, new in chosen:
        path = ROOT / rel
        orig = path.read_bytes()
        try:
            if old is not None:
                text = orig.decode()
                if text.count(old) != 1:
                    print(f"abort: {name}: {old!r} occurs {text.count(old)} times in {rel}")
                    return 2
                path.write_text(text.replace(old, new), encoding="utf-8")
            runs = [subprocess.run([sys.executable, "-I", str(ROOT / s), "--self-test"],
                                   capture_output=True, text=True)
                    for s in (PAGE, PLAN, STATE) if s == PAGE or s == rel or old is None]
        finally:
            path.write_bytes(orig)
        fails = [ln for r in runs for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
        # state_docs.py reports its failures on one line, comma-joined.
        fails += [f"FAIL {ln}" for r in runs for ln in r.stdout.splitlines()
                  if re.match(r"\d+ self-test check\(s\) failed: ", ln)]
        rc = max(r.returncode for r in runs)
        if name == "M0":
            verdict = "null" if rc == 0 and not fails else "SURVIVED"
        elif fails and rc:
            verdict = "killed"
        elif rc:
            verdict = "CRASHED"
        else:
            verdict = "SURVIVED"
        survived += verdict in ("SURVIVED", "CRASHED")
        print(f"RESULT mutant={name} rc={rc} fails={len(fails)} verdict={verdict}")
        for ln in fails:
            print("   ", fail_name(ln))
    print(f"RESULT survived={survived}")
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
