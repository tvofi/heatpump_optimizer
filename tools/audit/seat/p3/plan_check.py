#!/usr/bin/env python3
"""Refuse a P3 plan that drops, doubles or misstates something the contract wants.

    plan_check.py --plan PLAN.json --register JUDGE.json --cards CARDS.json \
        --live-roster ROSTER.json --roster DRAFT.json --items ITEMS.json \
        --contract dev/governance/roles/architect-planner.md \
        [--fork-json FORK.json] [--previous PREV.json --late IDS] [--tree DIR]
    plan_check.py --self-test

`plan_audit.py objective-check` owns the objective block; this owns what it does
not read: that every surviving finding, open card, open roster group and owner
item is placed exactly once, that every fact with two owners has one named
owner or a named check, the target as the contract states it (or computed from
`tools/audit/archscore/score.py` weights from round 14), the spread rule, the
late lanes, a delta that leaves started groups alone, and that nothing private
leaves. One refusal per line, exit 1.
"""
from __future__ import annotations

import argparse
import collections
import copy
import json
import math
import pathlib
import re
import sys

VERIFIED = {"verified", "weakened"}
STARTED = {"in-progress", "in-review", "ci", "gates", "done", "merged"}
LIVE_DIR = "dev/programme/rosters/"
PRIVATE = re.compile(r"/[U]sers/|d15[-]bundles|assistant[-]study/private|@icloud\.com")
CLASS_OF = {"hub_solve_writes": "N-shared-config", "shared_inplace_writes": "N-shared-config",
            "duplication_copies": "P2+P3", "untyped_payload_keys": "P6", "family_splits": "N-name-sort"}
REPO_ROOT = pathlib.Path(__file__).resolve().parents[4]
_COMPUTED_RULE_RE = re.compile(
    r"from round (\d+) over the scored metrics not zero at the fork,\s*`duplication_copies` left out",
    re.IGNORECASE,
)


def _archscore_weights() -> tuple[dict[str, float], tuple[str, ...]]:
    """Read frozen weights and SCORE_METRICS from their one owner: tools/audit/archscore/."""
    audit_dir = str(REPO_ROOT / "tools" / "audit")
    if audit_dir not in sys.path:
        sys.path.insert(0, audit_dir)
    from archscore import score as arch_score  # type: ignore[import-not-found]
    return arch_score.weights(), tuple(arch_score.SCORE_METRICS)


def _fork_vector(raw: object) -> dict[str, float] | None:
    """Extract the metric map from a `plan_audit.py snapshot` document or a flat vector dict."""
    if not isinstance(raw, dict):
        return None
    vec = raw.get("vector")
    if isinstance(vec, dict):
        return vec
    return raw


def computed_target_ds(fork_vector: dict[str, float], *, exclude: tuple[str, ...] = ("duplication_copies",)) -> float:
    """log2(1/0.7) * sum(weights[m]) over scored metrics > 0 at the fork, excluding `duplication_copies`."""
    weights, metrics = _archscore_weights()
    excluded = set(exclude)
    weight_sum = sum(
        float(weights[m])
        for m in metrics
        if m not in excluded and isinstance(fork_vector.get(m), (int, float)) and not isinstance(fork_vector.get(m), bool) and fork_vector[m] > 0
    )
    return round(math.log2(1.0 / 0.7) * weight_sum, 1)


def contract_target(text: str, rnd: int, fork_vector: dict[str, float] | None = None) -> float | None:
    """The programme target the contract states for this round, never a default.

    Matches both ``**dS >= +22.2** in round 13`` / ``**+22.2** from round 13``
    and the round-14+ rule computed from ``fork.json`` via ``archscore.score.weights()``.
    """
    flat = " ".join(text.split())
    rows = re.findall(r"\*\*(?:dS\s*>=\s*)?\+(\d+(?:\.\d+)?)\*\*\s+(in round|from round)\s+(\d+)", flat)
    exact = [float(v) for v, how, n in rows if how == "in round" and int(n) == rnd]
    if exact:
        return exact[0]
    rule = _COMPUTED_RULE_RE.search(flat)
    if rule and rnd >= int(rule.group(1)):
        if fork_vector is None:
            return None
        return computed_target_ds(fork_vector)
    since = sorted((int(n), float(v)) for v, how, n in rows if how == "from round" and int(n) <= rnd)
    return since[-1][1] if since else None


def once(noun: str, wanted: set, placed: list) -> list[str]:
    seen = collections.Counter(placed)
    return ([f"DROPPED {noun} {x}" for x in sorted(wanted - set(seen), key=str)]
            + [f"DOUBLED {noun} {x}: placed {n} times" for x, n in sorted(seen.items(), key=str) if n > 1]
            + [f"UNKNOWN {noun} {x}" for x in sorted(set(seen) - wanted, key=str)])


def cycle(after: dict) -> list[str]:
    state: dict = {}

    def walk(g, path):
        if state.get(g) == 2:
            return None
        if state.get(g) == 1:
            return path[path.index(g):] + [g]
        state[g] = 1
        for a in after.get(g, []):
            hit = walk(a, path + [g])
            if hit:
                return hit
        state[g] = 2
        return None
    for g in after:
        hit = walk(g, [])
        if hit:
            return hit
    return []


def refusals(plan, register, cards, live, roster, items, target, previous=None, late=frozenset()) -> list[str]:
    bad = []
    groups = {g.get("group") for g in plan.get("groups") or []}
    bad += [f"DOUBLED group {g}" for g, n in collections.Counter(
        g.get("group") for g in plan.get("groups") or []).items() if n > 1]
    if not groups:
        bad.append("NO group: a round with verified findings cannot hand off an empty roster")
    # Findings.
    survive = {v["id"] for v in register if v.get("verdict") in VERIFIED}
    bugs = {v["id"] for v in register if v["id"] in survive and v.get("stop_rule_class") == "bug"}
    triage = plan.get("triage") or []
    bad += once("finding", survive, [t.get("id") for t in triage])
    verdict = {t.get("id"): t for t in triage}
    for t in triage:
        v, into = t.get("verdict"), t.get("into")
        if v not in ("keep", "merge", "defer", "refuse"):
            bad.append(f"VERDICT {t.get('id')}: {v!r} is none of keep, merge, defer, refuse")
        elif v == "keep" and into not in groups:
            bad.append(f"HOMELESS finding {t['id']}: kept into {into!r}, no planned group")
        elif v == "merge" and (verdict.get(into) or {}).get("verdict") != "keep":
            bad.append(f"MERGE {t['id']} into {into!r}: not a finding this plan keeps")
        if v != "keep" and not t.get("reason"):
            bad.append(f"REASON {t.get('id')}: {v} with no reason")
        if v == "defer" and t.get("id") in bugs and not t.get("card"):
            bad.append(f"DEFERRED bug {t['id']} with no card")
        if v == "defer" and not t.get("round"):
            bad.append(f"DEFER {t.get('id')}: names no round")
    # Cards, open groups, owner items: each once, each in a planned group.
    for noun, want, rows in (
            ("card", set(cards.get("open_cards") or []), plan.get("cards") or []),
            ("open group", set(cards.get("open_groups") or []) or {g["group"] for g in live.get("groups") or []},
             plan.get("open_groups") or []),
            ("owner item", {i["id"] for i in items.get("items") or []}, plan.get("owner_items") or []),
            ("fact with two owners", {i["id"] for i in items.get("one_source") or []}, plan.get("one_source") or [])):
        bad += once(noun, want, [r.get("id") for r in rows])
        for r in rows:
            closed = r.get("verdict") in ("close", "done", "refuse") and r.get("reason")
            if r.get("into") not in groups and not closed:
                bad.append(f"HOMELESS {noun} {r.get('id')}: into {r.get('into')!r}, no planned group and no reasoned close")
    for r in plan.get("one_source") or []:
        if not r.get("owner") and not r.get("check"):
            bad.append(f"TWO OWNERS {r.get('id')}: names neither the one owner nor the check that compares them")
    for r in plan.get("owner_items") or []:
        if r.get("verdict") in ("defer", "refuse"):
            bad.append(f"SMALLER SET {r.get('id')}: the owner ruled every accepted feature into this round")
    # Moves and the target.
    moves = plan.get("moves") or []
    moved = {m.get("group") for m in moves}
    bad += [f"NO move entry {g}" for g in sorted(groups - moved)]
    bad += [f"MOVE for no group {g}" for g in sorted(moved - groups, key=str)]
    if target is None:
        bad.append("TARGET: the contract states none this check can read (or --fork-json is missing for round >= 14)")
    elif plan.get("target_dS") != target:
        bad.append(f"TARGET {plan.get('target_dS')!r}: the contract says {target} for this round")
    total = round(sum(float(m.get("dS") or 0) for m in moves), 2)
    if abs(total - float(plan.get("projected_dS") or 0)) > 0.05:
        bad.append(f"PROJECTED {plan.get('projected_dS')}: the moves sum to {total}")
    per = collections.Counter()
    for m in moves:
        stated = {k: float(v) for k, v in (m.get("metrics") or {}).items()}
        if abs(sum(stated.values()) - float(m.get("dS") or 0)) > 0.05:
            bad.append(f"MOVE {m.get('group')}: its metrics sum to {round(sum(stated.values()), 2)}, its dS is {m.get('dS')}")
        per.update(stated)
        if stated and not m.get("fitness"):
            bad.append(f"FITNESS {m.get('group')}: a scored move with no fitness function")
        if stated and not m.get("adr"):
            bad.append(f"ADR {m.get('group')}: a scored move with no ADR")
    if target and total < target and not plan.get("short_of_target"):
        bad.append(f"SHORT {total} < {target}: the plan must say so with its options")
    if total > 0:
        for k, v in per.items():
            if v > 0.4 * total + 0.05 and not plan.get("spread_note"):
                bad.append(f"SPREAD {k} gives {round(v, 2)} of {total}, above 40%, and the plan does not say what it does about it")
        if len({CLASS_OF.get(k, k) for k, v in per.items() if v > 0}) < 3:
            bad.append("SPREAD: fewer than three scored classes improve")
    if not plan.get("seam_search"):
        bad.append("SEAM SEARCH: no list of every seam looked at, its best move left and why it is not made")
    # Edges and the draft roster.
    after = {g["group"]: list(g.get("after") or []) for g in plan.get("groups") or []}
    for g, edges in after.items():
        bad += [f"EDGE {g} after {a}: no planned group" for a in edges if a not in groups]
    loop = cycle(after)
    if loop:
        bad.append("CYCLE " + " > ".join(loop))
    path = (((plan.get("objective") or {}).get("pin")) or {}).get("roster_path") or ""
    if path.startswith(LIVE_DIR) or not path:
        bad.append(f"ROSTER {path!r}: the draft is pinned beside the plan, never at the live roster's path")
    drafted = {g["group"] for g in roster.get("groups") or []}
    bad += [f"ROSTER lacks planned group {g}" for g in sorted(groups - drafted)]
    for g in roster.get("groups") or []:
        if g["group"] in after and sorted(g.get("after") or []) != sorted(after[g["group"]]):
            bad.append(f"ROSTER {g['group']}: its edges are not the plan's")
    # Late lanes.
    for lane in items.get("late_lanes") or []:
        row = next((x for x in plan.get("late_lanes") or [] if x.get("lane") == lane), None)
        if not row or not row.get("files") or row.get("waits") is None or row.get("may_start") is None:
            bad.append(f"LATE LANE {lane}: name the files it may touch, the groups that may start and those that wait")
    # An earlier plan is settled, or its absence is said; silence refuses.
    if plan.get("round", 0) > 12 and not (plan.get("previous_plan") or {}).get("sha"):
        bad.append("PREVIOUS plan: no sha; a missing earlier plan refuses, it is never read as a first plan")
    # The update as a delta.
    if previous is not None:
        before = {t["id"]: t for t in previous.get("triage") or []}
        bad += once("late finding", set(late), [t["id"] for t in triage if t["id"] not in before])
        moved_ids = [t["id"] for t in triage if t["id"] in before
                     and (t.get("verdict"), t.get("into")) != (before[t["id"]].get("verdict"), before[t["id"]].get("into"))]
        said = set((plan.get("delta") or {}).get("moved") or [])
        bad += [f"SILENT move {i}: placed elsewhere than in the plan before, and the delta does not say so"
                for i in moved_ids if i not in said]
        stage = {g["group"]: (g.get("resume") or {}).get("stage") for g in live.get("groups") or []}
        reshaped = set((plan.get("delta") or {}).get("reshaped_started") or [])
        old = {g["group"]: g for g in previous.get("groups") or []}
        for g in plan.get("groups") or []:
            was = old.get(g["group"])
            if was and stage.get(g["group"]) in STARTED and g["group"] not in reshaped and any(
                    was.get(k) != g.get(k) for k in ("findings", "seam", "size", "after")):
                bad.append(f"RESHAPED started group {g['group']} without saying so")
    return bad


def private_lines(tree: pathlib.Path) -> list[str]:
    bad = []
    for p in sorted(tree.rglob("*")):
        if p.is_file():
            for n, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
                if PRIVATE.search(line):
                    bad.append(f"PRIVATE {p.relative_to(tree)}:{n}: {PRIVATE.search(line).group(0)}")
    return bad


def self_test() -> int:
    contract = "reads **dS >= +22.7** in round 12, **+22.2** from round 13"
    reg = [{"id": "A-1", "verdict": "verified", "stop_rule_class": "bug"},
           {"id": "A-2", "verdict": "weakened", "stop_rule_class": "hygiene"},
           {"id": "A-3", "verdict": "refuted", "stop_rule_class": "bug"}]
    cards = {"open_cards": ["E-1"], "open_groups": ["OLD-1"]}
    live = {"groups": [{"group": "OLD-1", "resume": {"stage": "not-started"}}, {"group": "G1", "resume": {"stage": "in-progress"}}]}
    items = {"items": [{"id": "feature"}], "one_source": [{"id": "fact"}], "late_lanes": ["D3"]}
    mv = lambda g, m: {"group": g, "metrics": m, "dS": sum(m.values()), "adr": "ADR-1", "fitness": ["structure"]}  # noqa: E731
    good = {"round": 13, "target_dS": 22.2, "projected_dS": 24.0, "previous_plan": {"sha": "f" * 40},
            "groups": [{"group": "G1", "after": [], "findings": ["A-1"]}, {"group": "G2", "after": ["G1"]}],
            "triage": [{"id": "A-1", "verdict": "keep", "into": "G1"},
                       {"id": "A-2", "verdict": "merge", "into": "A-1", "reason": "same root"}],
            "cards": [{"id": "E-1", "into": "G2"}], "open_groups": [{"id": "OLD-1", "into": "G1"}],
            "owner_items": [{"id": "feature", "into": "G2"}], "one_source": [{"id": "fact", "into": "G1", "owner": "const.py"}],
            "moves": [mv("G1", {"duplication_copies": 8.0, "literal_clone_copies": 8.0}), mv("G2", {"params_over_10": 8.0})],
            "seam_search": [{"seam": "x"}], "late_lanes": [{"lane": "D3", "files": ["tests/"], "may_start": [], "waits": []}],
            "objective": {"pin": {"roster_path": "dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json"}}}
    roster = {"groups": [{"group": "G1", "after": []}, {"group": "G2", "after": ["G1"]}]}
    run = lambda p, **k: refusals(p, reg, cards, live, k.pop("roster", roster), items,  # noqa: E731
                                  contract_target(contract, 13), **k)
    n = failed = 0

    def t(name, ok):
        nonlocal n, failed
        n += 1
        failed += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    def plant(name, want, edit, **k):
        p = copy.deepcopy(good)
        edit(p)
        got = run(p, **k)
        t(f"{name} -> {want}", any(x.startswith(want) for x in got))

    t("the sound plan passes", run(good) == [])
    t("the contract's number: 22.7 for 12, 22.2 from 13, 22.2 for 14",
      [contract_target(contract, r) for r in (12, 13, 14)] == [22.7, 22.2, 22.2])
    t("the contract's number: none before the first stated round", contract_target(contract, 11) is None)
    # Faults f & g: read the real architect-planner.md in the tree for round 13 and round 14.
    real_contract = (REPO_ROOT / "dev" / "governance" / "roles" / "architect-planner.md").read_text()
    weights, metrics = _archscore_weights()
    sample_fork = {m: (0 if m == "duplication_copies" else 5) for m in metrics}
    with_dup = {m: 5 for m in metrics}
    want_r14 = round(math.log2(1.0 / 0.7) * sum(weights[m] for m in metrics if m != "duplication_copies"), 1)
    t("real architect-planner.md gives 22.2 for round 13", contract_target(real_contract, 13) == 22.2)
    t("real architect-planner.md refuses round 14 without fork vector", contract_target(real_contract, 14) is None)
    t("real architect-planner.md computes round 14 from fork vector without duplication_copies",
      contract_target(real_contract, 14, sample_fork) == want_r14
      and contract_target(real_contract, 14, with_dup) == want_r14)
    plant("a dropped finding", "DROPPED finding A-2", lambda p: p["triage"].pop())
    plant("a doubled finding", "DOUBLED finding A-1", lambda p: p["triage"].append(dict(p["triage"][0])))
    plant("a refuted finding placed", "UNKNOWN finding A-3", lambda p: p["triage"].append({"id": "A-3", "verdict": "keep", "into": "G1"}))
    plant("a finding kept in no group", "HOMELESS finding A-1", lambda p: p["triage"][0].update(into="G9"))
    plant("a merge into nothing", "MERGE A-2", lambda p: p["triage"][1].update(into="A-9"))
    plant("a merge with no reason", "REASON A-2", lambda p: p["triage"][1].pop("reason"))
    plant("a bug deferred with no card", "DEFERRED bug A-1", lambda p: p["triage"][0].update(verdict="defer", reason="x", round=14))
    plant("a dropped card", "DROPPED card E-1", lambda p: p["cards"].clear())
    plant("a doubled card", "DOUBLED card E-1", lambda p: p["cards"].append({"id": "E-1", "into": "G1"}))
    plant("a dropped open group", "DROPPED open group OLD-1", lambda p: p["open_groups"].clear())
    plant("a doubled open group", "DOUBLED open group OLD-1", lambda p: p["open_groups"].append({"id": "OLD-1", "into": "G2"}))
    plant("an open group closed with no reason", "HOMELESS open group", lambda p: p["open_groups"][0].update(into=None, verdict="close"))
    plant("a dropped owner feature", "DROPPED owner item feature", lambda p: p["owner_items"].clear())
    plant("an owner feature deferred", "SMALLER SET feature", lambda p: p["owner_items"][0].update(verdict="defer", reason="x"))
    plant("a fact left with two owners", "TWO OWNERS fact", lambda p: p["one_source"][0].pop("owner"))
    plant("a dropped two-owner fact", "DROPPED fact", lambda p: p["one_source"].clear())
    plant("a group with no move", "NO move entry G2", lambda p: p["moves"].pop())
    plant("last round's target", "TARGET 22.7", lambda p: p.update(target_dS=22.7))
    plant("a projection its moves do not give", "PROJECTED", lambda p: p.update(projected_dS=30))
    plant("a dS its metrics do not give", "MOVE G2", lambda p: p["moves"][1].update(dS=9.0))
    plant("a scored move with no fitness function", "FITNESS G1", lambda p: p["moves"][0].pop("fitness"))
    plant("a scored move with no ADR", "ADR G1", lambda p: p["moves"][0].pop("adr"))
    plant("short of the target in silence", "SHORT", lambda p: (p["moves"][1].update(metrics={}, dS=0), p.update(projected_dS=16.0)))
    plant("one metric above 40% in silence", "SPREAD duplication_copies", lambda p: (p["moves"][0].update(metrics={"duplication_copies": 16.0}, dS=16.0)))
    plant("no search for what is left", "SEAM SEARCH", lambda p: p.pop("seam_search"))
    plant("an edge to no group", "EDGE G2 after G7", lambda p: p["groups"][1].update(after=["G7"]))
    plant("a cycle", "CYCLE", lambda p: p["groups"][0].update(after=["G2"]))
    plant("the live roster's path", "ROSTER 'dev/programme", lambda p: p["objective"]["pin"].update(roster_path="dev/programme/rosters/wave-r13-groups.json"))
    plant("a draft roster without a group", "ROSTER lacks planned group G2", lambda p: None, roster={"groups": [{"group": "G1", "after": []}]})
    plant("a draft roster with other edges", "ROSTER G2", lambda p: None, roster={"groups": [{"group": "G1"}, {"group": "G2", "after": []}]})
    plant("a late lane unsaid", "LATE LANE D3", lambda p: p["late_lanes"].clear())
    plant("no earlier plan, in silence", "PREVIOUS plan", lambda p: p.pop("previous_plan"))
    prev = copy.deepcopy(good)
    prev["triage"].pop()
    t("a delta that places its one late finding passes", run(good, previous=prev, late={"A-2"}) == [])
    plant("a late finding not placed", "DROPPED late finding A-7", lambda p: None, previous=prev, late={"A-2", "A-7"})
    plant("a silent move in the delta", "SILENT move A-1", lambda p: p["triage"][0].update(into="G2"), previous=prev, late={"A-2"})
    plant("a started group reshaped in silence", "RESHAPED started group G1", lambda p: p["groups"][0].update(findings=["A-1", "A-2"]), previous=prev, late={"A-2"})
    t("a private path is seen", bool(PRIVATE.search("see /" + "Users/x/y")) and not PRIVATE.search("see tests/x.py"))
    print(f"plan_check self-test: {n} checks, {failed} failed")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    for f in ("plan", "register", "cards", "live-roster", "roster", "items", "contract", "fork-json", "previous", "late", "tree"):
        ap.add_argument(f"--{f}")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    load = lambda p: json.loads(pathlib.Path(p).read_text())  # noqa: E731
    plan, reg = load(a.plan), load(a.register)
    reg = reg.get("verdicts", reg) if isinstance(reg, dict) else reg
    fork_vec = _fork_vector(load(a.fork_json)) if a.fork_json else None
    target = contract_target(pathlib.Path(a.contract).read_text(), plan.get("round") or 0, fork_vec)
    bad = refusals(plan, reg, load(a.cards), load(a.live_roster), load(a.roster), load(a.items), target,
                   load(a.previous) if a.previous else None, frozenset((a.late or "").split(",")) - {""})
    if a.tree:
        bad += private_lines(pathlib.Path(a.tree))
    for line in bad:
        print("  FAIL", line)
    print("PLAN CHECK", f"FAIL ({len(bad)})" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
