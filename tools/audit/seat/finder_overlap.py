#!/usr/bin/env python3
"""Two-finder overlap: pair independent finders per area, join for the judge, estimate unseen bugs, and price seats/tokens.

    python3 -I finder_overlap.py seat --scopes scopes.json (--seat D1-s1 | --all) --model-a M --model-b M --round N [--ask-pair D5 ...] [--prior-estimate EST.json] --out PAIR.json
    python3 -I finder_overlap.py join --scopes scopes.json --pair PAIR.json (--reports-dir DIR | --reports FILE... | --report-a A.json --report-b B.json) [--out JUDGE-INPUT.json]
    python3 -I finder_overlap.py estimate --scopes scopes.json --pair PAIR.json (--report-a A.json --report-b B.json | --reports-dir DIR | --reports FILE...) --judge JUDGE.json [--per-dimension] [--out-json EST.json]
    python3 -I finder_overlap.py ledger --scopes scopes.json [--tokens tokens.tsv] [--since ISO] [--until ISO]
    python3 -I finder_overlap.py --self-test [--no-mutants]

Decision 0018 section 5's second held-out check, extended on tvofi's 2026-12-26
order ("two independent finders per area"). From round 13 every area (seat of
scopes.json) in product dimensions runs two independent finders who do not see
each other's work: on different models, or on differently ordered briefs when
one model runs both. Seat A is the scopes.json seat itself (ids 01-50, leads
51-70); seat B is its twin (ids 71-99, `<dim>/<key>-twin/REPORT.json`).
Dimensions marked `finder_pairs: false` in scopes.json (D5, D6, D11, D13) keep
one finder unless their own estimate asks for two (`--ask-pair` or
`--prior-estimate`).

OWNER-ONLY: a dimension whose scopes.json entry carries `owner_only: true`
publishes nothing and is never paired (even if `--ask-pair` names it). `seat`,
`join`, and `estimate` (each requiring `--scopes`) refuse any seat or pair of
an owner-only dimension before opening any report or judge record, printing the
seat id and that its dimension is owner-only, never a path or a count.

`join` merges seat A and seat B reports into one finding list for the judge,
refusing id collisions or out-of-range ids and flagging missing reports as
`unread`. `estimate` resolves canonical findings through the judge's merges and
computes the Chapman estimate (n1 + 1)(n2 + 1) / (m + 1) - 1 and unseen count
per area and per dimension, listing single-finder misses (`missed_by_a`,
`missed_by_b`). `ledger` prints seats with and without pairing from scopes.json
and tokens with and without from round 12's token ledger (`unread` if missing
or incomplete, never fabricated).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plant_recall  # noqa: E402 -- the judge's merge grammar has one reader, there

TWIN_FROM = 71
TWIN_TO = 99
ASK_TWO_THRESHOLD = 1.0

SEAT_RE = re.compile(r"(D(?:[0-9]+|X0))-(s[0-9]+)")
SEAT_FULL_RE = re.compile(r"(D(?:[0-9]+|X0))-(s[0-9]+)(?:-twin)?")
ADMITTED_DIM_RE = re.compile(r"D(?:1[0-7]|[0-9])")


def owner_only(scopes: dict) -> set[str]:
    """The dimensions scopes.json declares owner-only: the one declaration, read by every caller."""
    return {d for d, e in scopes.items() if isinstance(e, dict) and e.get("owner_only") is True}


def single_finder(scopes: dict) -> set[str]:
    """Public dimensions that keep one finder unless their own estimate asks for two."""
    own = owner_only(scopes)
    return {d for d, e in scopes.items()
            if not d.startswith("_") and isinstance(e, dict) and d not in own and e.get("finder_pairs") is False}


def paired_dims(scopes: dict, ask_two=()) -> list[str]:
    """Dimensions paired this round: product dims plus any single-finder dim asked for two, never owner-only."""
    ask = set(ask_two or ())
    return sorted(
        d for d, e in scopes.items()
        if not d.startswith("_") and isinstance(e, dict)
        and e.get("owner_only") is not True
        and ADMITTED_DIM_RE.fullmatch(d)
        and (e.get("finder_pairs") is not False or d in ask)
    )


def ask_two_from_estimate(est_doc: dict | None) -> set[str]:
    """Dimensions whose prior estimate record asks for two finders (`ask_two: true`)."""
    if not isinstance(est_doc, dict):
        return set()
    dims = est_doc.get("dimensions")
    if not isinstance(dims, dict):
        return set()
    return {d for d, info in dims.items() if isinstance(info, dict) and info.get("ask_two") is True}


def owner_only_seat(scopes: dict, name) -> bool:
    m = SEAT_RE.match(name) if isinstance(name, str) else None
    return bool(m) and m.group(1) in owner_only(scopes)


def _pair_names(doc: dict | None) -> list[str]:
    if not isinstance(doc, dict):
        return []
    if isinstance(doc.get("pairs"), list):
        names = [x for p in doc["pairs"] if isinstance(p, dict) for x in _pair_names(p)]
        return names + [s for s in (doc.get("single_finder") or []) if isinstance(s, str)]
    return [doc.get("universe")] + [s.get("name") for s in (doc.get("seats") or []) if isinstance(s, dict)]


def refuse_owner_only(scopes: dict, pair: dict | None) -> str:
    """Why this pair may not be estimated, or "": its universe or any seat is of an owner-only dimension."""
    names = _pair_names(pair)
    hit = [n for n in names if owner_only_seat(scopes, n)]
    return f"{SEAT_RE.match(hit[0]).group(0)} is a seat of an owner-only dimension" if hit else ""


def seat_pair(scopes: dict, seat: str, model_a: str, model_b: str, rnd: int, ask_two=()) -> tuple[dict | None, str]:
    m = SEAT_RE.fullmatch(seat)
    if not m or m.group(2) not in ((scopes.get(m.group(1)) or {}).get("seats") or {}):
        return None, f"{seat!r} is no seat of scopes.json"
    if owner_only_seat(scopes, seat):
        return None, f"{seat} is a seat of an owner-only dimension"
    # The owner-only test above reads any dimension number (SEAT_RE); a seat is seated only in the
    # dimensions a round's report schema admits (audit-find.js, D0 to D17).
    if not ADMITTED_DIM_RE.fullmatch(m.group(1)):
        return None, f"{seat!r} names no dimension a round's report admits (D0 to D17)"
    if m.group(1) in single_finder(scopes) and m.group(1) not in set(ask_two or ()):
        return None, f"{seat} is in single-finder dimension {m.group(1)} (pass --ask-pair {m.group(1)} when its estimate asks for two)"
    if not model_a.strip() or not model_b.strip():
        return None, "both seats' models are required: the estimate is reported with them"
    dim, key = m.groups()
    same = model_a.strip().lower() == model_b.strip().lower()
    twin = f"dev/audit/rounds/round{rnd}/{dim}/{key}-twin/REPORT.json"
    return {
        "round": rnd,
        "universe": seat,
        "independence": "reordered-brief" if same else "different-models",
        "seats": [
            {"name": seat, "model": model_a.strip(), "ids": f"{seat}-01..50", "brief_order": "forward"},
            {"name": seat + "-twin", "model": model_b.strip(), "ids": f"{seat}-{TWIN_FROM}..{TWIN_TO}",
             "report": twin, "brief_order": "reversed" if same else "forward"},
        ],
    }, ""


def seat_round(scopes: dict, model_a: str, model_b: str, rnd: int, ask_two=()) -> tuple[dict | None, str]:
    """Seat every area of every paired dimension, keep single-finder dims single unless asked, never pair owner-only."""
    if not (model_a.strip() and model_b.strip()):
        return None, "both seats' models are required: the estimate is reported with them"
    paired = paired_dims(scopes, ask_two)
    pairs = []
    for dim in paired:
        for key in (scopes.get(dim) or {}).get("seats") or {}:
            p, why = seat_pair(scopes, f"{dim}-{key}", model_a, model_b, rnd, ask_two=ask_two)
            if not p:
                return None, why
            pairs.append(p)
    singles = [
        f"{dim}-{key}"
        for dim in sorted(single_finder(scopes) - set(paired))
        for key in (scopes.get(dim) or {}).get("seats") or {}
    ]
    return {
        "round": rnd,
        "pairs": pairs,
        "single_finder": singles,
        "excluded_owner_only": sorted(owner_only(scopes)),
    }, ""


def extract_report(rep: dict | None, name: str) -> dict | None:
    if not isinstance(rep, dict):
        return None
    if "reports" in rep:
        rep = (rep.get("reports") or {}).get(name)
    if not isinstance(rep, dict) or not isinstance(rep.get("findings"), list):
        return None
    return rep


def report_ids(rep: dict | None, name: str) -> set[str] | None:
    got = extract_report(rep, name)
    if got is None:
        return None
    return {f["id"] for f in got["findings"] if isinstance(f, dict) and "id" in f}


def report_findings(rep: dict | None, name: str) -> list[dict] | None:
    got = extract_report(rep, name)
    if got is None:
        return None
    return [f for f in got["findings"] if isinstance(f, dict) and "id" in f]


def canonical(judge: dict) -> dict[str, str | None]:
    """id -> its canonical id when that one is judged real, else None."""
    return {i: cid if v in plant_recall.REAL else None for i, (cid, v) in plant_recall.resolve(judge).items()}


def chapman(bugs_a: set[str], bugs_b: set[str]) -> tuple[int, int, int, float, float]:
    """(n1, n2, m, est, unseen) from two sets of canonical judged-real bug ids."""
    n1, n2, m = len(bugs_a), len(bugs_b), len(bugs_a & bugs_b)
    est = (n1 + 1) * (n2 + 1) / (m + 1) - 1
    unseen = est - (n1 + n2 - m)
    return n1, n2, m, est, unseen


def estimate(pair: dict | None, ids_a: set | None, ids_b: set | None, judge: dict | None) -> list[str]:
    if not pair or len(pair.get("seats") or []) != 2:
        return ["overlap unread (no pair record)"]
    if ids_a is None or ids_b is None:
        return ["overlap unread (a seat's report is missing: a seat that never reported is not one that found nothing)"]
    if not judge or not judge.get("verdicts"):
        return ["overlap unread (no judge verdicts: JUDGE.json missing or empty)"]
    canon = canonical(judge)
    bugs_a = {canon[i] for i in ids_a if canon.get(i)}
    bugs_b = {canon[i] for i in ids_b if canon.get(i)}
    n1, n2, m, est, unseen = chapman(bugs_a, bugs_b)
    a, b = pair["seats"]
    same = a["model"].strip().lower() == b["model"].strip().lower()
    order_note = " (reordered brief)" if same and b.get("brief_order") == "reversed" else ""
    return [f"overlap {pair['universe']}: n1={n1} n2={n2} m={m}, estimate {est:.1f} bugs, "
            f"{unseen:.1f} unseen ((n1+1)(n2+1)/(m+1)-1, judged real)",
            f"overlap models: {a['name']}={a['model']} {b['name']}={b['model']}"
            + (f" -- one model{order_note}: the estimate is biased low (0018 section 4, assumption 2)" if same
               else " -- two models: the bias is narrowed, not measured")]


def _pairs_of(doc: dict | None) -> list[dict]:
    if not isinstance(doc, dict):
        return []
    if isinstance(doc.get("pairs"), list):
        return [p for p in doc["pairs"] if isinstance(p, dict) and len(p.get("seats") or []) == 2]
    if len(doc.get("seats") or []) == 2:
        return [doc]
    return []


def _finding_num(fid: str, seat_prefix: str | None = None) -> int | None:
    if not isinstance(fid, str):
        return None
    if seat_prefix is not None:
        m = re.fullmatch(rf"{re.escape(seat_prefix)}-([0-9]{{2}})", fid)
        return int(m.group(1)) if m else None
    tail = fid.rsplit("-", 1)[-1]
    return int(tail) if re.fullmatch(r"[0-9]{2}", tail) else None


def join_reports(scopes: dict, doc: dict | None, reports_by_seat: dict[str, dict]) -> tuple[dict | None, str]:
    """Join seat A and seat B reports (plus single-finder reports) for the judge without merging findings."""
    why = refuse_owner_only(scopes, doc)
    if why:
        return None, why
    pairs = _pairs_of(doc)
    singles = [s for s in ((doc or {}).get("single_finder") or []) if isinstance(s, str)]
    if not pairs and not singles:
        return None, "no pair or round record"
    joined, unread, collisions, range_errors = [], [], [], []
    seen_ids: dict[str, str] = {}
    counts = {"a": 0, "b": 0, "single": 0}
    def _record_id(fid, owner: str, scope: str) -> None:
        if not isinstance(fid, str):
            return
        if fid in seen_ids:
            kind = "duplicate" if seen_ids[fid] == owner else f"colliding ({seen_ids[fid]} and {owner})"
            collisions.append(f"{scope}: {kind} finding id {fid}")
        else:
            seen_ids[fid] = owner
    for p in pairs:
        u = p["universe"]
        a_name, b_name = p["seats"][0]["name"], p["seats"][1]["name"]
        fa = report_findings(reports_by_seat.get(a_name), a_name)
        fb = report_findings(reports_by_seat.get(b_name), b_name)
        if fa is None:
            unread.append(a_name)
        if fb is None:
            unread.append(b_name)
        for f in fa or ():
            fid = f["id"]
            _record_id(fid, a_name, u)
            num = _finding_num(fid, a_name)
            if num is None or not (1 <= num < TWIN_FROM):
                range_errors.append(f"{a_name}: id {fid} outside 01..{TWIN_FROM - 1} (prefix {a_name})")
            joined.append({**f, "scope": u, "finder": a_name})
            counts["a"] += 1
        for f in fb or ():
            fid = f["id"]
            _record_id(fid, b_name, u)
            num = _finding_num(fid, a_name)
            if num is None or not (TWIN_FROM <= num <= TWIN_TO):
                range_errors.append(f"{b_name}: id {fid} outside {TWIN_FROM}..{TWIN_TO} (prefix {a_name})")
            joined.append({**f, "scope": u, "finder": b_name})
            counts["b"] += 1
    for s in singles:
        fs = report_findings(reports_by_seat.get(s), s)
        if fs is None:
            unread.append(s)
            continue
        for f in fs:
            fid = f["id"]
            _record_id(fid, s, s)
            num = _finding_num(fid, s)
            if num is None or not (1 <= num < TWIN_FROM):
                range_errors.append(f"{s}: id {fid} outside 01..{TWIN_FROM - 1} (prefix {s})")
            joined.append({**f, "scope": s, "finder": s})
            counts["single"] += 1
    if collisions or range_errors:
        return None, "; ".join(collisions + range_errors)
    joined.sort(key=lambda f: (str(f.get("id", "")), str(f.get("finder", ""))))
    counts["total"] = len(joined)
    return {"joined": joined, "unread": unread, "counts": counts, "paired_areas": len(pairs), "single_areas": len(singles)}, ""


def estimate_round(
    scopes: dict,
    doc: dict | None,
    reports_by_seat: dict[str, dict],
    judge: dict | None,
    single_threshold: float = ASK_TWO_THRESHOLD,
) -> tuple[list[str], dict | None, str]:
    """Compute per-area and per-dimension overlap estimates, unseen bugs, and single-finder ask_two decisions."""
    why = refuse_owner_only(scopes, doc)
    if why:
        return [], None, why
    pairs = _pairs_of(doc)
    if not pairs:
        return ["overlap unread (no pair record)"], {"unread": True, "areas": {}, "dimensions": {}}, ""
    if not (isinstance(judge, dict) and judge.get("verdicts")):
        return ["overlap unread (no judge verdicts: JUDGE.json missing or empty)"], {"unread": True, "areas": {}, "dimensions": {}}, ""
    canon = canonical(judge)
    singles_dims = single_finder(scopes)
    lines: list[str] = []
    area_res: dict[str, dict] = {}
    by_dim: dict[str, list[dict]] = {}
    for p in pairs:
        u = p["universe"]
        dim = u.split("-", 1)[0]
        by_dim.setdefault(dim, []).append(p)
        a_name, b_name = p["seats"][0]["name"], p["seats"][1]["name"]
        ids_a = report_ids(reports_by_seat.get(a_name), a_name)
        ids_b = report_ids(reports_by_seat.get(b_name), b_name)
        lines.extend(estimate(p, ids_a, ids_b, judge))
        if ids_a is None:
            area_res[u] = {"unread": True}
            continue
        if ids_b is None:
            area_res[u] = {"unread": True}
            continue
        bugs_a = {canon[i] for i in ids_a if canon.get(i)}
        bugs_b = {canon[i] for i in ids_b if canon.get(i)}
        n1, n2, m, est, unseen = chapman(bugs_a, bugs_b)
        missed_a = sorted(bugs_b - bugs_a)
        missed_b = sorted(bugs_a - bugs_b)
        area_res[u] = {
            "unread": False, "n1": n1, "n2": n2, "m": m,
            "estimate": est, "unseen_estimate": unseen,
            "missed_by_a": missed_a, "missed_by_b": missed_b,
        }
        lines.append(
            f"overlap unseen {u}: est_unseen={unseen:.1f}, "
            f"missed_by_a={','.join(missed_a) or 'none'}, missed_by_b={','.join(missed_b) or 'none'}"
        )
    dim_res: dict[str, dict] = {}
    for dim in sorted(by_dim):
        dim_pairs = by_dim[dim]
        missing = [p["universe"] for p in dim_pairs if area_res[p["universe"]]["unread"]]
        if missing:
            dim_res[dim] = {"unread": True, "missing": missing}
            lines.append(f"overlap dimension {dim}: unread (missing reports for {', '.join(missing)})")
            continue
        bugs_a = set()
        bugs_b = set()
        for p in dim_pairs:
            a_name, b_name = p["seats"][0]["name"], p["seats"][1]["name"]
            bugs_a |= {canon[i] for i in (report_ids(reports_by_seat.get(a_name), a_name) or ()) if canon.get(i)}
            bugs_b |= {canon[i] for i in (report_ids(reports_by_seat.get(b_name), b_name) or ()) if canon.get(i)}
        n1, n2, m, est, unseen = chapman(bugs_a, bugs_b)
        missed_a = sorted(bugs_b - bugs_a)
        missed_b = sorted(bugs_a - bugs_b)
        entry = {
            "unread": False, "areas": len(dim_pairs), "n1": n1, "n2": n2, "m": m,
            "estimate": est, "unseen_estimate": unseen,
            "missed_by_a": missed_a, "missed_by_b": missed_b,
        }
        lines.append(
            f"overlap dimension {dim}: areas={len(dim_pairs)} n1={n1} n2={n2} m={m}, "
            f"estimate {est:.1f} bugs, {unseen:.1f} unseen ((n1+1)(n2+1)/(m+1)-1, judged real)"
        )
        lines.append(
            f"overlap unseen dimension {dim}: est_unseen={unseen:.1f}, "
            f"missed_by_a={','.join(missed_a) or 'none'}, missed_by_b={','.join(missed_b) or 'none'}"
        )
        if dim in singles_dims:
            ask_two = unseen >= single_threshold
            entry["ask_two"] = ask_two
            lines.append(
                f"dimension {dim} estimate decision: {'ask_two' if ask_two else 'keep_one'} "
                f"(unseen {unseen:.1f} {'>=' if ask_two else '<'} {single_threshold:.1f})"
            )
        dim_res[dim] = entry
    return lines, {"unread": False, "areas": area_res, "dimensions": dim_res}, ""


def ledger_summary(scopes: dict, token_rows: list[dict] | None = None, since: str = "", until: str = "") -> list[str]:
    """State seats and tokens with and without pairing from scopes.json and the token ledger (unread if unavailable)."""
    prod_dims = paired_dims(scopes)
    single_dims = sorted(single_finder(scopes))
    own_dims = sorted(owner_only(scopes))
    prod_seats = sum(len((scopes.get(d) or {}).get("seats") or {}) for d in prod_dims)
    single_seats = sum(len((scopes.get(d) or {}).get("seats") or {}) for d in single_dims)
    own_seats = sum(len((scopes.get(d) or {}).get("seats") or {}) for d in own_dims)
    pub_without = prod_seats + single_seats
    pub_with = 2 * prod_seats + single_seats
    out = [
        f"seats without pairing: public {pub_without} (product {prod_seats}, single {single_seats}), "
        f"owner_only {own_seats}, total {pub_without + own_seats}",
        f"seats with pairing: public {pub_with} (product {2 * prod_seats}, single {single_seats}), "
        f"owner_only {own_seats}, total {pub_with + own_seats} (+{prod_seats} twin seats)",
    ]
    if token_rows is None:
        return out + ["tokens without/with pairing: unread (no token ledger provided or file unreadable)"]
    win = [r for r in token_rows if since <= r.get("t", "") and (not until or r.get("t", "") < until)]
    finder_rows: list[tuple[str, str, int]] = []
    for r in win:
        if r.get("role") != "finder":
            continue
        raw_seat = r.get("seat") or ""
        m = SEAT_FULL_RE.fullmatch(raw_seat)
        if raw_seat not in ("", "-") and not m:
            return out + [f"tokens without/with pairing: unread (malformed seat {raw_seat!r} in finder row)"]
        raw_dim = r.get("dimension") or ""
        if raw_dim not in ("", "-"):
            if not (ADMITTED_DIM_RE.fullmatch(raw_dim) or raw_dim == "DX0"):
                return out + [f"tokens without/with pairing: unread (unadmitted dimension {raw_dim!r} in finder row)"]
            if m and m.group(1) != raw_dim:
                return out + [f"tokens without/with pairing: unread (seat {raw_seat!r} mismatches dimension {raw_dim!r})"]
            dim = raw_dim
        else:
            dim = m.group(1) if m else ""
        try:
            tok = int(r["tokens"])
        except (KeyError, TypeError, ValueError):
            return out + ["tokens without/with pairing: unread (non-integer token field in finder row)"]
        if tok < 0:
            return out + [f"tokens without/with pairing: unread (negative token count {tok} in finder row)"]
        seat_name = raw_seat or "-"
        finder_rows.append((dim or "-", seat_name, tok))
    if not finder_rows:
        classes = ",".join(sorted({r.get("seat_class", "?") for r in win})) or "none"
        cloud_n = sum(1 for r in win if r.get("seat_class") == "cloud")
        return out + [
            f"tokens without/with pairing: unread (0 finder rows in ledger window; "
            f"window_rows={len(win)}, classes={classes}, cloud_rows={cloud_n})"
        ]
    pub_dims = prod_dims + single_dims
    pub_set = set(pub_dims)
    by_dim_seat: dict[str, dict[str, int]] = {}
    for dim, seat_name, tok in finder_rows:
        if dim not in scopes:
            return out + ["tokens without/with pairing: unread (finder row missing valid dimension)"]
        sm = SEAT_FULL_RE.fullmatch(seat_name)
        dim_seats = (scopes.get(dim) or {}).get("seats") or {}
        if sm and sm.group(2) not in dim_seats:
            return out + [f"tokens without/with pairing: unread (unknown seat {seat_name!r} for dimension {dim})"]
        base = seat_name[:-5] if seat_name.endswith("-twin") else seat_name
        by_dim_seat.setdefault(dim, {})[base] = by_dim_seat.get(dim, {}).get(base, 0) + tok
    by_dim_single: dict[str, int] = {}
    for dim, seat_map in by_dim_seat.items():
        passes: set[str] = set()
        expected_seats = len((scopes.get(dim) or {}).get("seats") or {})
        for d, s_name, _ in finder_rows:
            if d == dim:
                sm = SEAT_FULL_RE.fullmatch(s_name)
                if dim in pub_set and expected_seats > 1 and (not sm or sm.group(1) != dim):
                    return out + [
                        f"tokens without/with pairing: unread (ambiguous seat {s_name!r} in multi-seat dimension {dim})"
                    ]
                passes.add(s_name)
        pass_count = max(1, len(passes))
        dim_total = sum(seat_map.values())
        by_dim_single[dim] = round(dim_total * expected_seats / pass_count) if expected_seats else dim_total
    missing_dims = [d for d in pub_dims if d not in by_dim_single]
    if missing_dims:
        return out + [
            f"tokens without/with pairing: unread (missing finder ledger rows for {', '.join(missing_dims)})"
        ]
    prod_tok = sum(by_dim_single[d] for d in prod_dims)
    single_tok = sum(by_dim_single[d] for d in single_dims)
    without_tok = prod_tok + single_tok
    with_tok = 2 * prod_tok + single_tok
    return out + [
        f"tokens without pairing: {without_tok} (product {prod_tok}, single {single_tok})",
        f"tokens with pairing: {with_tok} (product {2 * prod_tok}, single {single_tok}, +{prod_tok} twin tokens)",
    ]


def load_reports_dir(root: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    if not root.is_dir():
        return out
    for p in sorted(root.glob("reports-*.json")):
        doc = load(p)
        if isinstance(doc, dict) and isinstance(doc.get("reports"), dict):
            for s, rep in doc["reports"].items():
                if isinstance(rep, dict):
                    out[s] = rep
    for p in sorted(root.glob("*/*/REPORT.json")):
        doc = load(p)
        if not isinstance(doc, dict):
            continue
        dim, key = p.parent.parent.name, p.parent.name
        seat = f"{dim}-{key}"
        out[seat] = doc
    return out


def load_reports_inputs(
    pair_doc: dict | None,
    report_a: Path | None,
    report_b: Path | None,
    report_files: list[Path],
    reports_dir: Path | None,
) -> dict[str, dict]:
    out: dict[str, dict] = {}
    if reports_dir is not None:
        out.update(load_reports_dir(reports_dir))
    for rf in report_files:
        doc = load(rf)
        if not isinstance(doc, dict):
            continue
        if isinstance(doc.get("reports"), dict):
            for s, rep in doc["reports"].items():
                if isinstance(rep, dict):
                    out[s] = rep
        elif isinstance(doc.get("findings"), list):
            # Try deriving seat from path (<dim>/<key>/REPORT.json or <dim>/<key>-twin/REPORT.json)
            dim, key = rf.parent.parent.name, rf.parent.name
            base_key = key[:-5] if key.endswith("-twin") else key
            if SEAT_RE.fullmatch(f"{dim}-{base_key}"):
                out[f"{dim}-{key}"] = doc
    pairs = _pairs_of(pair_doc)
    if len(pairs) == 1:
        names = [s.get("name", "") for s in pairs[0].get("seats", [])]
        if report_a is not None and names[0]:
            doc = load(report_a)
            if isinstance(doc, dict):
                out[names[0]] = doc
        if report_b is not None and len(names) > 1 and names[1]:
            doc = load(report_b)
            if isinstance(doc, dict):
                out[names[1]] = doc
    return out


def load(path: Path | None):
    try:
        return json.loads(path.read_text()) if path else None
    except (OSError, ValueError):
        return None


def load_tsv(path: Path | None) -> list[dict] | None:
    if path is None:
        return None
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    return list(csv.DictReader(io.StringIO(text), delimiter="\t"))


def parse_ask_pair(raw: list[str], scopes: dict) -> tuple[set[str], str]:
    tokens = [part.strip() for item in raw for part in str(item).split(",")]
    if any(not tok for tok in tokens):
        return set(), "empty dimension token in --ask-pair"
    own = owner_only(scopes)
    singles = single_finder(scopes)
    for tok in tokens:
        if tok in own:
            return set(), f"{tok} is an owner-only dimension"
        if tok not in singles:
            if tok in scopes and not tok.startswith("_"):
                return set(), f"{tok} is not a single-finder dimension"
            return set(), f"{tok!r} is not a known single-finder dimension in scopes.json"
    return set(tokens), ""


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test(Path(__file__), mutants="--no-mutants" not in argv)
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("cmd", choices=["seat", "join", "estimate", "ledger"])
    ap.add_argument("--scopes", type=Path)
    ap.add_argument("--seat", default="")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--model-a", default="")
    ap.add_argument("--model-b", default="")
    ap.add_argument("--round", type=int, default=0)
    ap.add_argument("--ask-pair", action="append", default=[])
    ap.add_argument("--prior-estimate", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--out-json", type=Path)
    ap.add_argument("--pair", type=Path)
    ap.add_argument("--report-a", type=Path)
    ap.add_argument("--report-b", type=Path)
    ap.add_argument("--reports", action="append", type=Path, default=[])
    ap.add_argument("--reports-dir", type=Path)
    ap.add_argument("--judge", type=Path)
    ap.add_argument("--per-dimension", action="store_true")
    ap.add_argument("--tokens", type=Path)
    ap.add_argument("--since", default="")
    ap.add_argument("--until", default="")
    a = ap.parse_args(argv)
    scopes = load(a.scopes)
    if a.cmd == "seat":
        if not isinstance(scopes, dict) or not a.out or a.round < 1:
            print("seat: REFUSED --scopes (readable), --round and --out are required")
            return 2
        cli_ask, awhy = parse_ask_pair(a.ask_pair, scopes)
        if awhy:
            print("seat: REFUSED " + awhy)
            return 1
        ask_two = cli_ask | ask_two_from_estimate(load(a.prior_estimate))
        if a.all:
            doc, why = seat_round(scopes, a.model_a, a.model_b, a.round, ask_two=ask_two)
            if not doc:
                print("seat: REFUSED " + why)
                return 1
            a.out.write_text(json.dumps(doc, indent=1) + "\n")
            print(f"SEATED round {a.round}: {len(doc['pairs'])} pair(s), "
                  f"{len(doc['single_finder'])} single-finder seat(s), "
                  f"owner-only excluded: {', '.join(doc['excluded_owner_only']) or 'none'}")
            return 0
        pair, why = seat_pair(scopes, a.seat, a.model_a, a.model_b, a.round, ask_two=ask_two)
        if not pair:
            print("seat: REFUSED " + why)
            return 1
        a.out.write_text(json.dumps(pair, indent=1) + "\n")
        print(f"SEATED {pair['universe']}: twin report {pair['seats'][1]['report']}, twin ids {pair['seats'][1]['ids']}")
        return 0
    if not isinstance(scopes, dict):
        print(f"{a.cmd}: REFUSED --scopes (readable) is required: it names the owner-only dimensions")
        return 2
    if a.cmd == "ledger":
        print("\n".join(ledger_summary(scopes, load_tsv(a.tokens), a.since, a.until)))
        return 0
    pair = load(a.pair)
    why = refuse_owner_only(scopes, pair if isinstance(pair, dict) else None)
    if why:
        print(f"{a.cmd}: REFUSED " + why)
        return 1
    rep_map = load_reports_inputs(pair if isinstance(pair, dict) else None, a.report_a, a.report_b, a.reports, a.reports_dir)
    if a.cmd == "join":
        res, jwhy = join_reports(scopes, pair if isinstance(pair, dict) else None, rep_map)
        if res is None:
            print("join: REFUSED " + jwhy)
            return 1
        if a.out:
            a.out.write_text(json.dumps(res["joined"], indent=1) + "\n")
        c = res["counts"]
        print(f"joined {c['total']} findings (primary={c['a']}, twin={c['b']}, single={c['single']}) "
              f"across {res['paired_areas']} paired area(s); unread={','.join(res['unread']) or 'none'}")
        return 0
    is_multi = (isinstance(pair, dict) and isinstance(pair.get("pairs"), list)) or a.per_dimension or bool(a.reports) or bool(a.reports_dir) or bool(a.out_json)
    if not is_multi:
        names = [s.get("name", "") for s in (pair or {}).get("seats", [])] + ["", ""]
        print("\n".join(estimate(pair, report_ids(load(a.report_a), names[0]), report_ids(load(a.report_b), names[1]),
                                 load(a.judge))))
        return 0
    lines, est_doc, ewhy = estimate_round(scopes, pair if isinstance(pair, dict) else None, rep_map, load(a.judge))
    if ewhy:
        print("estimate: REFUSED " + ewhy)
        return 1
    if a.out_json and est_doc is not None:
        a.out_json.write_text(json.dumps(est_doc, indent=1) + "\n")
    print("\n".join(lines))
    return 0


SELF_TEST_MARK = "# ---" + "--- self-test: mutants edit only the code above this line"
# ------ self-test: mutants edit only the code above this line

def safe(fn, *a):
    try:
        return fn(*a)
    except Exception as e:  # a crash is a failed case, never a skipped one
        return [f"crash {type(e).__name__}"]


def cases(m) -> dict[str, bool]:
    import contextlib
    import io
    import os
    import tempfile
    r: dict[str, bool] = {}
    scopes = {"D1": {"seats": {"s1": [{"files": ["**"]}]}}}
    pair, why = m.seat_pair(scopes, "D1-s1", "opus", "sonnet", 11)
    r["seat null: a scopes seat with two models is seated"] = pair is not None and why == "" and \
        pair["seats"][1]["report"] == "dev/audit/rounds/round11/D1/s1-twin/REPORT.json" and \
        pair["seats"][1]["model"] == "sonnet" and pair["independence"] == "different-models" and \
        pair["seats"][1]["brief_order"] == "forward"
    r["seat: the twin's ids start at 71, above the seat's own"] = pair["seats"][1]["ids"] == "D1-s1-71..99"
    r["seat: a seat scopes.json does not hold is refused"] = m.seat_pair(scopes, "D1-s2", "a", "b", 11)[0] is None and \
        m.seat_pair(scopes, "D2-s1", "a", "b", 11)[0] is None
    r["seat: a missing model is refused"] = m.seat_pair(scopes, "D1-s1", "a", " ", 11)[0] is None
    hi = {"D16": {"seats": {"s1": []}}, "D17": {"seats": {"s3": []}}, "D18": {"seats": {"s1": []}}}
    r["seat: a D16 and a D17 seat are seated, a D18 one refused"] = \
        (m.seat_pair(hi, "D16-s1", "a", "b", 11)[0] or {}).get("universe") == "D16-s1" and \
        (m.seat_pair(hi, "D17-s3", "a", "b", 11)[0] or {}).get("universe") == "D17-s3" and \
        m.seat_pair(hi, "D18-s1", "a", "b", 11)[0] is None
    rep = lambda *ids: {"findings": [{"id": i} for i in ids]}
    A, B = m.report_ids(rep("D1-s1-01", "D1-s1-02", "D1-s1-03"), "x"), m.report_ids(rep("D1-s1-71", "D1-s1-72"), "x")
    r["report: a box file is read under the seat's name"] = \
        m.report_ids({"reports": {"D1-s1": rep("D1-s1-05")}}, "D1-s1") == {"D1-s1-05"} and \
        m.report_ids({"reports": {"D1-s1": rep("D1-s1-05")}}, "D1-s1-twin") is None
    J = {"verdicts": [{"id": "D1-s1-01", "verdict": "verified"}, {"id": "D1-s1-02", "verdict": "weakened"},
                      {"id": "D1-s1-03", "verdict": "refuted"},
                      {"id": "D1-s1-71", "verdict": "merged into D1-s1-01 (same harness)"},
                      {"id": "D1-s1-72", "verdict": "verified"}]}
    out = safe(m.estimate, pair, A, B, J)
    r["estimate: n1, n2, m after the judge and the Chapman estimate"] = \
        out[0] == "overlap D1-s1: n1=2 n2=2 m=1, estimate 3.5 bugs, 0.5 unseen ((n1+1)(n2+1)/(m+1)-1, judged real)"
    r["estimate: two models are printed and the bias called unmeasured"] = \
        out[1].startswith("overlap models: D1-s1=opus D1-s1-twin=sonnet") and "not measured" in out[1]
    same, _ = m.seat_pair(scopes, "D1-s1", "Opus", "opus ", 11)
    r["seat: one model uses a reordered brief for the twin"] = \
        same is not None and same["independence"] == "reordered-brief" and \
        same["seats"][0]["brief_order"] == "forward" and same["seats"][1]["brief_order"] == "reversed"
    r["estimate: one model is printed as biased low"] = "biased low" in safe(m.estimate, same, A, B, J)[-1]
    J2 = {"verdicts": J["verdicts"][:3] + [{"id": "D1-s1-71", "verdict": "merged", "into": "D1-s1-03"},
                                          {"id": "D1-s1-72", "verdict": "unreproduced"}]}
    r["estimate: a merge into a refuted finding and an unreproduced one count no bug"] = \
        safe(m.estimate, pair, A, B, J2)[0].startswith("overlap D1-s1: n1=2 n2=0 m=0, estimate 2.0")
    r["estimate: disjoint finds share nothing"] = \
        safe(m.estimate, pair, A, {"D1-s1-72"}, J)[0].startswith("overlap D1-s1: n1=2 n2=1 m=0, estimate 5.0")
    r["estimate null: no pair prints unread"] = safe(m.estimate, None, A, B, J) == ["overlap unread (no pair record)"] and \
        safe(m.estimate, {"universe": "D1-s1", "seats": pair["seats"][:1]}, A, B, J) == ["overlap unread (no pair record)"]
    r["estimate null: a missing report prints unread"] = safe(m.estimate, pair, A, None, J)[0].startswith("overlap unread (a seat")
    r["estimate null: no judge verdicts print unread"] = safe(m.estimate, pair, A, B, {"verdicts": []})[0].startswith(
        "overlap unread (no judge")

    # Round-wide pairing, single-finder policy (D5/D6/D11/D13), join, per-dimension estimate, and ledger
    real_path = Path(os.environ.get("FINDER_OVERLAP_SCOPES") or Path(__file__).resolve().parents[3] / "dev/audit/config/scopes.json")
    real_scopes = json.loads(real_path.read_text())
    r["scopes: D5, D6, D11, D13 are single-finder and DX0 owner-only"] = \
        m.single_finder(real_scopes) == {"D5", "D6", "D11", "D13"} and m.owner_only(real_scopes) == {"DX0"}
    r["seat: a single-finder dimension seat is refused unless asked"] = \
        m.seat_pair(real_scopes, "D5-s1", "opus", "sonnet", 13)[0] is None and \
        m.seat_pair(real_scopes, "D5-s1", "opus", "sonnet", 13, ask_two={"D5"})[0] is not None
    r["seat: owner-only dimension is never paired even if asked"] = \
        "DX0" not in m.paired_dims(real_scopes, ask_two={"DX0", "D5"}) and \
        "D17" not in m.paired_dims({**real_scopes, "D17": {**real_scopes["D17"], "owner_only": True}}, ask_two={"D17"}) and \
        m.seat_pair(real_scopes, "DX0-s1", "opus", "sonnet", 13, ask_two={"DX0"})[0] is None
    rround, rwhy = m.seat_round(real_scopes, "opus", "sonnet", 13)
    r["seat --all: pairs all 45 product seats, keeps 31 single-finder seats, excludes DX0"] = \
        rround is not None and rwhy == "" and len(rround["pairs"]) == 45 and \
        len(rround["single_finder"]) == 31 and rround["excluded_owner_only"] == ["DX0"] and \
        all(not p["universe"].startswith(("D5-", "D6-", "D11-", "D13-", "DX0-")) for p in rround["pairs"])
    rround_ask, _ = m.seat_round(real_scopes, "opus", "sonnet", 13, ask_two={"D13"})
    r["seat --all: --ask-pair D13 pairs D13's 3 seats while keeping D5, D6, D11 single"] = \
        rround_ask is not None and len(rround_ask["pairs"]) == 48 and len(rround_ask["single_finder"]) == 28

    # Join and multi-area / per-dimension estimation + unseen bugs + ask_two decision
    mini = {
        "D0": {"seats": {"s1": [], "s2": []}},
        "D5": {"finder_pairs": False, "seats": {"s1": []}},
        "DX0": {"owner_only": True, "seats": {"s1": []}},
    }
    mini_round, _ = m.seat_round(mini, "opus", "sonnet", 13, ask_two={"D5"})
    mini_reps = {
        "D0-s1": rep("D0-s1-01", "D0-s1-02"),
        "D0-s1-twin": rep("D0-s1-71", "D0-s1-72"),
        "D0-s2": rep("D0-s2-01"),
        "D0-s2-twin": rep("D0-s2-71"),
        "D5-s1": rep("D5-s1-01", "D5-s1-02"),
        "D5-s1-twin": rep("D5-s1-71", "D5-s1-72"),
    }
    jres, jwhy = m.join_reports(mini, mini_round, mini_reps)
    r["join: merges all paired and twin findings for the judge without collisions"] = \
        jres is not None and jwhy == "" and jres["counts"] == {"a": 5, "b": 5, "single": 0, "total": 10} and \
        jres["unread"] == []
    bad_col, cwhy = m.join_reports(mini, mini_round, {**mini_reps, "D0-s1-twin": rep("D0-s1-01")})
    r["join: refuses colliding or out-of-range ids"] = bad_col is None and "colliding" in cwhy
    bad_rng, rngwhy = m.join_reports(mini, mini_round, {**mini_reps, "D0-s1-twin": rep("D0-s1-09")})
    r["join: refuses twin id below 71"] = bad_rng is None and "outside 71..99" in rngwhy
    j_wrong_pfx, _ = m.join_reports(mini, mini_round, {**mini_reps, "D0-s1": rep("D0-s2-01")})
    j_intra_dup, why_intra = m.join_reports(mini, mini_round, {**mini_reps, "D0-s1": rep("D0-s1-01", "D0-s1-01")})
    j_cross_pair, why_cross = m.join_reports(mini, mini_round, {**mini_reps, "D0-s1": rep("D0-s2-01"), "D0-s2": rep("D0-s2-01")})
    j_3digit, _ = m.join_reports(mini, mini_round, {**mini_reps, "D0-s1": rep("D0-s1-001")})
    j_unicode_digit, _ = m.join_reports(mini, mini_round, {**mini_reps, "D0-s1": rep("D0-s1-\u0660\u0661")})
    j_single_oor, _ = m.join_reports(mini, {"round": 13, "pairs": [], "single_finder": ["D5-s1"]}, {"D5-s1": rep("D5-s1-99")})
    r["join null: refuses wrong prefix, intra-report dup, cross-pair collision, 3-digit tail, unicode digits, single out-of-range"] = \
        j_wrong_pfx is None and j_intra_dup is None and "duplicate" in why_intra \
        and j_cross_pair is None and "colliding" in why_cross \
        and j_3digit is None and j_unicode_digit is None and j_single_oor is None
    bad_own_j, _ = m.join_reports(mini, {"round": 13, "pairs": [], "single_finder": ["DX0-s1"]}, {})
    r["join: refuses owner-only dimension before reading reports"] = bad_own_j is None
    j_multi = {"verdicts": [
        {"id": "D0-s1-01", "verdict": "verified"},
        {"id": "D0-s1-02", "verdict": "verified"},
        {"id": "D0-s1-71", "verdict": "merged into D0-s1-01"},
        {"id": "D0-s1-72", "verdict": "verified"},
        {"id": "D0-s2-01", "verdict": "verified"},
        {"id": "D0-s2-71", "verdict": "verified"},
        # D5-s1: A found 01, 02; B found 71, 72 (disjoint -> n1=2, n2=2, m=0 => est 8.0, unseen 4.0 >= 1.0 => ask_two)
        {"id": "D5-s1-01", "verdict": "verified"},
        {"id": "D5-s1-02", "verdict": "verified"},
        {"id": "D5-s1-71", "verdict": "verified"},
        {"id": "D5-s1-72", "verdict": "verified"},
    ]}
    elines, edoc, ewhy = m.estimate_round(mini, mini_round, mini_reps, j_multi)
    edims = (edoc or {}).get("dimensions") or {}
    d0 = edims.get("D0") or {}
    d5 = edims.get("D5") or {}
    r["estimate multi: prints per-area and per-dimension estimates with unseen bugs listed"] = \
        ewhy == "" and edoc is not None and \
        d0.get("n1") == 3 and d0.get("n2") == 3 and d0.get("m") == 1 and \
        abs((d0.get("unseen_estimate") or 0) - 2.0) < 1e-9 and \
        d0.get("missed_by_a") == ["D0-s1-72", "D0-s2-71"] and \
        d0.get("missed_by_b") == ["D0-s1-02", "D0-s2-01"] and \
        any("overlap dimension D0:" in ln for ln in elines) and \
        any("missed_by_a=D0-s1-72,D0-s2-71" in ln for ln in elines)
    r["estimate multi: D5 asks for two when unseen >= 1.0, and feeds ask_two_from_estimate"] = \
        d5.get("ask_two") is True and m.ask_two_from_estimate(edoc) == {"D5"} and \
        any("dimension D5 estimate decision: ask_two" in ln for ln in elines)
    j_low = {"verdicts": [
        {"id": "D5-s1-01", "verdict": "verified"},
        {"id": "D5-s1-02", "verdict": "verified"},
        {"id": "D5-s1-71", "verdict": "merged into D5-s1-01"},
        {"id": "D5-s1-72", "verdict": "merged into D5-s1-02"},
    ]}
    d5_only, _ = m.seat_round(mini, "opus", "sonnet", 13, ask_two={"D5"})
    if d5_only is not None:
        d5_only["pairs"] = [p for p in d5_only["pairs"] if p["universe"].startswith("D5-")]
    _, edoc_low, _ = m.estimate_round(mini, d5_only, mini_reps, j_low)
    r["estimate multi null: D5 keeps one when unseen < 1.0 (0.0 unseen)"] = \
        ((edoc_low or {}).get("dimensions") or {}).get("D5", {}).get("ask_two") is False and \
        m.ask_two_from_estimate(edoc_low) == set()

    # Ledger: seats exact, tokens unread when unavailable/partial, exact when complete
    l_none = m.ledger_summary(real_scopes, None)
    r["ledger null: missing token ledger prints exact seats and unread tokens"] = \
        "public 76 (product 45, single 31), owner_only 5, total 81" in l_none[0] and \
        "public 121 (product 90, single 31), owner_only 5, total 126 (+45 twin seats)" in l_none[1] and \
        "tokens without/with pairing: unread" in l_none[2]
    l_nofind = m.ledger_summary(real_scopes, [{"t": "2026-12-22T00:00:00Z", "seat_class": "local", "tokens": "100", "role": "orchestrator", "dimension": "-", "seat": "-"}])
    r["ledger null: non-finder rows leave tokens unread (never fabricated)"] = \
        "unread (0 finder rows" in l_nofind[2]
    mini_tok = [
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "1000", "role": "finder", "dimension": "D0", "seat": "D0-s1"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "2000", "role": "finder", "dimension": "D0", "seat": "D0-s2"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "500", "role": "finder", "dimension": "D5", "seat": "D5-s1"},
    ]
    l_ok = m.ledger_summary(mini, mini_tok)
    r["ledger: complete finder rows compute exact tokens without and with pairing"] = \
        l_ok[2] == "tokens without pairing: 3500 (product 3000, single 500)" and \
        l_ok[3] == "tokens with pairing: 6500 (product 6000, single 500, +3000 twin tokens)"
    l_part = m.ledger_summary(mini, mini_tok[:2])
    r["ledger null: partial dimension coverage prints unread"] = "unread (missing finder ledger rows for D5)" in l_part[2]
    l_nonfinder = m.ledger_summary(mini, mini_tok + [
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "999", "role": "verifier", "dimension": "D0", "seat": "-"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "9999", "role": "fixer", "dimension": "D0", "seat": "D0-s1"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "888", "role": "judge", "dimension": "D5", "seat": "D5-s1"},
    ])
    l_only_other = m.ledger_summary(mini, [
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "999", "role": "verifier", "dimension": "D0", "seat": "-"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "9999", "role": "fixer", "dimension": "D0", "seat": "D0-s1"},
    ])
    r["ledger: ignores non-finder verifier/fixer/judge rows even with dimension or seat"] = \
        l_nonfinder[2] == "tokens without pairing: 3500 (product 3000, single 500)" and \
        l_nonfinder[3] == "tokens with pairing: 6500 (product 6000, single 500, +3000 twin tokens)" and \
        l_only_other[2].startswith("tokens without/with pairing: unread (0 finder rows")
    l_ambig = m.ledger_summary(mini, [
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "1000", "role": "finder", "dimension": "D0", "seat": "-"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "1000", "role": "finder", "dimension": "D0", "seat": "-"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "500", "role": "finder", "dimension": "D5", "seat": "D5-s1"},
    ])
    r["ledger null: ambiguous seat '-' on multi-seat dimension prints unread (never double-counts)"] = \
        "unread" in l_ambig[2] and "4500" not in l_ambig[2]
    l_dim_mismatch = m.ledger_summary(mini, [
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "1000", "role": "finder", "dimension": "D0", "seat": "D5-s1"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "500", "role": "finder", "dimension": "D5", "seat": "D5-s1"},
    ])
    l_seat_suffix = m.ledger_summary(mini, [
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "1000", "role": "finder", "dimension": "D0", "seat": "D0-s1-extra"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "500", "role": "finder", "dimension": "D5", "seat": "D5-s1"},
    ])
    r["ledger null: mismatched dimension/seat and malformed seat suffix print unread"] = \
        "unread" in l_dim_mismatch[2] and "unread" in l_seat_suffix[2]
    l_unadmitted_dim = m.ledger_summary(mini, [
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "1000", "role": "finder", "dimension": "D99", "seat": "D0-s1"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "500", "role": "finder", "dimension": "D5", "seat": "D5-s1"},
    ])
    r["ledger null: unadmitted dimension D99 prints unread"] = "unread" in l_unadmitted_dim[2]
    l_unknown_seat = m.ledger_summary(mini, [
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "1000", "role": "finder", "dimension": "D0", "seat": "D0-s99"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "500", "role": "finder", "dimension": "D5", "seat": "D5-s1"},
    ])
    r["ledger null: unknown seat key D0-s99 prints unread"] = "unread" in l_unknown_seat[2]
    l_neg_tok = m.ledger_summary(mini, [
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "-100", "role": "finder", "dimension": "D0", "seat": "D0-s1"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "500", "role": "finder", "dimension": "D5", "seat": "D5-s1"},
    ])
    r["ledger null: negative token count prints unread"] = "unread" in l_neg_tok[2]
    l_dup_seat = m.ledger_summary(mini, [
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "400", "role": "finder", "dimension": "D0", "seat": "D0-s1"},
        {"t": "2026-12-23T00:00:00Z", "seat_class": "cloud", "tokens": "600", "role": "finder", "dimension": "D0", "seat": "D0-s1"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "2000", "role": "finder", "dimension": "D0", "seat": "D0-s2"},
        {"t": "2026-12-22T00:00:00Z", "seat_class": "cloud", "tokens": "500", "role": "finder", "dimension": "D5", "seat": "D5-s1"},
    ])
    r["ledger: multiple rows for one named seat aggregate without double-counting passes"] = \
        l_dup_seat[2] == "tokens without pairing: 3500 (product 3000, single 500)"

    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        (d / "s.json").write_text(json.dumps(scopes))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = m.main(["estimate", "--scopes", str(d / "s.json"), "--pair", str(d / "P"), "--report-a", str(d / "A"),
                         "--report-b", str(d / "B"), "--judge", str(d / "J")])
        r["estimate null: an empty input directory prints unread and no digit"] = rc == 0 and "unread" in buf.getvalue() \
            and not re.search(r"\d", buf.getvalue())
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = m.main(["estimate", "--pair", str(d / "P"), "--report-a", str(d / "A"), "--report-b", str(d / "B"),
                         "--judge", str(d / "J")])
        r["estimate: no --scopes is refused and prints no estimate"] = rc == 2 and "REFUSED" in buf.getvalue() \
            and "overlap" not in buf.getvalue()
        with contextlib.redirect_stdout(io.StringIO()):
            rc = m.main(["seat", "--scopes", str(d / "s.json"), "--seat", "D1-s1", "--model-a", "a", "--model-b", "b",
                         "--round", "11", "--out", str(d / "pair.json")])
        r["seat: the pair record is written"] = rc == 0 and json.loads((d / "pair.json").read_text())["universe"] == "D1-s1"
        (d / "pair.json").unlink()
        with contextlib.redirect_stdout(io.StringIO()):
            rc = m.main(["seat", "--scopes", str(d / "s.json"), "--seat", "D1-s1", "--model-a", "a", "--model-b", "b",
                         "--out", str(d / "pair.json")])
        r["seat: no --round is refused and writes nothing"] = rc == 2 and not (d / "pair.json").exists()
        # End-to-end CLI test for seat --all -> join -> estimate --out-json -> seat --prior-estimate
        (d / "mini.json").write_text(json.dumps(mini))
        (d / "reps" / "D0" / "s1").mkdir(parents=True)
        (d / "reps" / "D0" / "s1-twin").mkdir(parents=True)
        (d / "reps" / "D0" / "s2").mkdir(parents=True)
        (d / "reps" / "D0" / "s2-twin").mkdir(parents=True)
        (d / "reps" / "D5" / "s1").mkdir(parents=True)
        for p_rel, content in (
            ("D0/s1/REPORT.json", mini_reps["D0-s1"]),
            ("D0/s1-twin/REPORT.json", mini_reps["D0-s1-twin"]),
            ("D0/s2/REPORT.json", mini_reps["D0-s2"]),
            ("D0/s2-twin/REPORT.json", mini_reps["D0-s2-twin"]),
            ("D5/s1/REPORT.json", mini_reps["D5-s1"]),
        ):
            (d / "reps" / p_rel).write_text(json.dumps(content))
        (d / "jmini.json").write_text(json.dumps(j_multi))
        rc_all, _ = run_main(m, ["seat", "--scopes", str(d / "mini.json"), "--all", "--model-a", "a", "--model-b", "a",
                                  "--round", "13", "--out", str(d / "pairs.json")])
        rc_j, _ = run_main(m, ["join", "--scopes", str(d / "mini.json"), "--pair", str(d / "pairs.json"),
                                "--reports-dir", str(d / "reps"), "--out", str(d / "joined.json")])
        rc_e, e_txt = run_main(m, ["estimate", "--scopes", str(d / "mini.json"), "--pair", str(d / "pairs.json"),
                                   "--reports-dir", str(d / "reps"), "--judge", str(d / "jmini.json"),
                                   "--out-json", str(d / "est.json")])
        r["cli round: seat --all -> join -> estimate writes joined findings and dimension estimate"] = \
            rc_all == 0 and rc_j == 0 and rc_e == 0 and len(json.loads((d / "joined.json").read_text())) == 8 and \
            "overlap dimension D0:" in e_txt and json.loads((d / "est.json").read_text())["dimensions"]["D0"]["n1"] == 3
        for bad_rel in ("D0/s1-twin-twin/REPORT.json", "BAD/s1/REPORT.json", "D0/s1-other/REPORT.json", "D0-s1/s2/REPORT.json"):
            bp = d / "reps" / bad_rel
            bp.parent.mkdir(parents=True)
            bp.write_text(json.dumps(mini_reps["D0-s1"]))
        rf_loaded = m.load_reports_inputs(
            None, None, None,
            [
                d / "reps" / "D0" / "s1" / "REPORT.json",
                d / "reps" / "D0" / "s1-twin" / "REPORT.json",
                d / "reps" / "D0" / "s1-twin-twin" / "REPORT.json",
                d / "reps" / "BAD" / "s1" / "REPORT.json",
                d / "reps" / "D0" / "s1-other" / "REPORT.json",
                d / "reps" / "D0-s1" / "s2" / "REPORT.json",
            ],
            None,
        )
        r["load_reports_inputs: derives seat and twin keys via SEAT_RE and rejects malformed paths"] = \
            sorted(rf_loaded) == ["D0-s1", "D0-s1-twin"]
        (d / "real.json").write_text(json.dumps(real_scopes))
        rc_comma, txt_comma = run_main(m, ["seat", "--scopes", str(d / "real.json"), "--all", "--model-a", "opus", "--model-b", "sonnet",
                                          "--round", "13", "--ask-pair", "D5,D6", "--out", str(d / "p_comma.json")])
        p_comma = json.loads((d / "p_comma.json").read_text()) if (d / "p_comma.json").exists() else {}
        r["seat --all: --ask-pair D5,D6 splits comma-separated dimensions"] = \
            rc_comma == 0 and "66 pair(s), 10 single-finder" in txt_comma and \
            len(p_comma.get("pairs") or []) == 66 and len(p_comma.get("single_finder") or []) == 10
        rc_bad1, txt_bad1 = run_main(m, ["seat", "--scopes", str(d / "real.json"), "--all", "--model-a", "opus", "--model-b", "sonnet",
                                        "--round", "13", "--ask-pair", "BOGUS", "--out", str(d / "p_bad1.json")])
        rc_bad2, txt_bad2 = run_main(m, ["seat", "--scopes", str(d / "real.json"), "--all", "--model-a", "opus", "--model-b", "sonnet",
                                        "--round", "13", "--ask-pair", "D0", "--out", str(d / "p_bad2.json")])
        rc_bad3, txt_bad3 = run_main(m, ["seat", "--scopes", str(d / "real.json"), "--all", "--model-a", "opus", "--model-b", "sonnet",
                                        "--round", "13", "--ask-pair", "D5,DX0", "--out", str(d / "p_bad3.json")])
        r["seat --all: --ask-pair refuses unknown, product, and owner-only tokens"] = \
            rc_bad1 == 1 and "REFUSED" in txt_bad1 and \
            rc_bad2 == 1 and "REFUSED" in txt_bad2 and \
            rc_bad3 == 1 and "REFUSED" in txt_bad3 and "owner-only" in txt_bad3
    r.update(owner_only_cases(m))
    return r


def run_main(m, argv: list[str]) -> tuple[int, str]:
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = m.main(argv)
    return rc, buf.getvalue()


def owner_only_cases(m) -> dict[str, bool]:
    """Row P10 of the owner-only channel: a canary seat and a nonce, drawn per run and never written to the tree."""
    import os
    import secrets
    import tempfile
    r: dict[str, bool] = {}
    k, rnd, nonce = 1 + secrets.randbelow(9000), 11, secrets.token_hex(16)
    dim, key = "D17", f"s{k}"
    canary = f"{dim}-{key}"
    real = Path(os.environ.get("FINDER_OVERLAP_SCOPES") or Path(__file__).resolve().parents[3] / "dev/audit/config/scopes.json")
    base = json.loads(real.read_text())

    def scratch(flag) -> dict:
        entry = {"mode": "cells", "universe": [], "seats": {key: [{"cells": "all"}]}}
        if flag is not None:
            entry["owner_only"] = flag
        return {"D15": base["D15"], dim: entry}

    def drive(d: Path, flag, seat: str) -> dict:
        """seat, then estimate over a hand-written pair with stub reports and a stub judge carrying the nonce."""
        (d / "s.json").write_text(json.dumps(scratch(flag)))
        out = d / "pair.json"
        rc_s, txt_s = run_main(m, ["seat", "--scopes", str(d / "s.json"), "--seat", seat, "--model-a", "a", "--model-b", "b",
                                   "--round", str(rnd), "--out", str(out)])
        wrote = out.exists()
        out.unlink(missing_ok=True)
        (d / "hand.json").write_text(json.dumps({"round": rnd, "universe": seat, "seats": [
            {"name": seat, "model": "a"}, {"name": seat + "-twin", "model": "b"}]}))
        finding = lambda n: {"id": f"{seat}-{n}", "title": nonce}
        (d / "A.json").write_text(json.dumps({"findings": [finding("01")]}))
        (d / "B.json").write_text(json.dumps({"findings": [finding("71")]}))
        (d / "J.json").write_text(json.dumps({"verdicts": [
            {"id": f"{seat}-01", "verdict": "verified", "note": nonce},
            {"id": f"{seat}-71", "verdict": f"merged into {seat}-01"}]}))
        before = sorted(p.name for p in d.iterdir())
        rc_e, txt_e = run_main(m, ["estimate", "--scopes", str(d / "s.json"), "--pair", str(d / "hand.json"),
                                   "--report-a", str(d / "A.json"), "--report-b", str(d / "B.json"), "--judge", str(d / "J.json")])
        return {"rc_s": rc_s, "txt_s": txt_s, "wrote": wrote, "rc_e": rc_e, "txt_e": txt_e,
                "new": sorted(p.name for p in d.iterdir()) != before}

    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        x = drive(d, True, canary)
        r["owner-only seat: the canary seat is refused, no pair written, no twin path printed"] = \
            x["rc_s"] == 1 and not x["wrote"] and "REFUSED" in x["txt_s"] and "owner-only" in x["txt_s"] \
            and "-twin" not in x["txt_s"] and f"round{rnd}/{dim}" not in x["txt_s"] and "/" not in x["txt_s"]
        r["owner-only estimate: a pair naming the canary seat is refused before any report is read"] = \
            x["rc_e"] == 1 and "REFUSED" in x["txt_e"] and "owner-only" in x["txt_e"] and "n1=" not in x["txt_e"] \
            and nonce not in x["txt_e"] and "/" not in x["txt_e"] and not x["new"]
        (d / "twin.json").write_text(json.dumps({"round": rnd, "universe": "D15-s1", "seats": [
            {"name": "D15-s1", "model": "a"}, {"name": canary + "-twin", "model": "b"}]}))
        rc, txt = run_main(m, ["estimate", "--scopes", str(d / "s.json"), "--pair", str(d / "twin.json"),
                               "--report-a", str(d / "A.json"), "--report-b", str(d / "B.json"), "--judge", str(d / "J.json")])
        r["owner-only estimate: a public universe with an owner-only seat's name is refused"] = \
            rc == 1 and "n1=" not in txt and nonce not in txt
        for label, flag in (("removed", None), ("false", False)):
            n = drive(d, flag, canary)
            r[f"owner-only null: the same seat with the flag {label} is admitted and its twin path printed"] = \
                n["rc_s"] == 0 and n["wrote"] and f"round{rnd}/{dim}/{key}-twin/REPORT.json" in n["txt_s"] \
                and n["rc_e"] == 0 and "n1=1" in n["txt_e"]
        n = drive(d, True, "D15-s1")
        r["owner-only null: a D15 seat of the committed scopes is admitted beside an owner-only dimension"] = \
            "s1" in base["D15"]["seats"] and n["rc_s"] == 0 and n["wrote"] \
            and f"round{rnd}/D15/s1-twin/REPORT.json" in n["txt_s"] and n["rc_e"] == 0 and "n1=1" in n["txt_e"]
    pair, why = m.seat_pair(base, "DX0-s1", "a", "b", rnd)
    declared = isinstance(base.get("DX0"), dict)
    r["owner-only: DX0-s1 over the committed scopes is refused (no seat until the dimension lands, owner-only after)"] = \
        pair is None and (("owner-only" in why) if declared else ("no seat of scopes.json" in why)) \
        and (not declared or base["DX0"].get("owner_only") is True)
    return r


#: (needle, replacement, the case that must fail). One per predicate.
MUTANTS = {
    "seat in scopes": ('m.group(2) not in ((scopes.get(m.group(1)) or {}).get("seats") or {})', "False", "does not hold"),
    "seat bound D15": ("1[0-7]|[0-9]", "1[0-5]|[0-9]", "D17 seat are seated"),
    "seat bound D16": ("1[0-7]|[0-9]", "1[0-6]|[0-9]", "D17 seat are seated"),
    "seat bound D18": ("1[0-7]|[0-9]", "1[0-8]|[0-9]", "D17 seat are seated"),
    "seat models": ("if not model_a.strip() or not model_b.strip():", "if False:", "missing model"),
    "single-finder dim refused": ("if m.group(1) in single_finder(scopes) and m.group(1) not in set(ask_two or ()):", "if False:", "single-finder dimension seat is refused"),
    "ask_two override": ("and (e.get(\"finder_pairs\") is not False or d in ask)", "and e.get(\"finder_pairs\") is not False", "ask_two"),
    "owner-only never paired": ("and e.get(\"owner_only\") is not True", "and True", "owner-only dimension is never paired"),
    "same model brief order": ('"brief_order": "reversed" if same else "forward"', '"brief_order": "forward"', "reordered brief"),
    "box key": ('rep = (rep.get("reports") or {}).get(name)', "rep = rep", "box file"),
    "shared": ("m = len(bugs_a), len(bugs_b), len(bugs_a & bugs_b)", "m = len(bugs_a), len(bugs_b), 0", "Chapman"),
    "chapman": ("(n1 + 1) * (n2 + 1) / (m + 1) - 1", "n1 * n2 / max(m, 1)", "Chapman"),
    "unseen": ("est - (n1 + n2 - m)", "est - (n1 + n2)", "Chapman"),
    "one model": ('a["model"].strip().lower() == b["model"].strip().lower()', 'a["model"] == b["model"]', "biased low"),
    "null pair": ('if not pair or len(pair.get("seats") or []) != 2:', "if not pair:", "no pair prints unread"),
    "null report": ("if ids_a is None or ids_b is None:", "if ids_a is None:", "missing report"),
    "null judge": ('if not judge or not judge.get("verdicts"):', "if not judge:", "no judge verdicts"),
    "twin ids": ("TWIN_FROM = 71", "TWIN_FROM = 72", "twin's ids start at 71"),
    "join collision": ("if fid in seen_ids:", "if False:", "colliding or out-of-range"),
    "join twin range": ("if num is None or not (TWIN_FROM <= num <= TWIN_TO):", "if False:", "twin id below 71"),
    "ask_two threshold": ("ask_two = unseen >= single_threshold", "ask_two = False", "asks for two when unseen"),
    "ledger no finder unread": ("if not finder_rows:", "if False:", "non-finder rows leave tokens unread"),
    "any dimension number": ('SEAT_RE = re.compile(r"(D(?:[0-9]+|X0))-(s[0-9]+)")',
                             'SEAT_RE = re.compile(r"(D(?:1[0-5]|[0-9]))-(s[0-9]+)")', "flag removed is admitted"),
    "owner-only declared": ('e.get("owner_only") is True', 'e.get("owner_only") is not None', "flag false is admitted"),
    "owner-only seat": ("    if owner_only_seat(scopes, seat):\n", "    if False:\n", "canary seat is refused"),
    "owner-only estimate": ("    if why:\n        print(f\"{a.cmd}: REFUSED \" + why)", "    if False:\n        print(f\"{a.cmd}: REFUSED \" + why)",
                            "refused before any report is read"),
    "owner-only seat name": ('return [doc.get("universe")] + [s.get("name") for s in (doc.get("seats") or []) if isinstance(s, dict)]', "return []",
                             "owner-only seat's name is refused"),
    "scopes required": ('        print(f"{a.cmd}: REFUSED --scopes (readable) is required: it names the owner-only dimensions")\n        return 2',
                        '        print(f"{a.cmd}: REFUSED --scopes (readable) is required: it names the owner-only dimensions")\n        scopes = {}',
                        "no --scopes is refused"),
    "round required": ('ap.add_argument("--round", type=int, default=0)', 'ap.add_argument("--round", type=int, default=1)', "no --round"),
    "ledger strict finder role": ('        if r.get("role") != "finder":\n            continue',
                                  '        if r.get("role") != "finder" and not r.get("dimension"):\n            continue',
                                  "ignores non-finder verifier/fixer/judge rows"),
    "ledger ambiguous dash seat": ('if dim in pub_set and expected_seats > 1 and (not sm or sm.group(1) != dim):',
                                   'if False:',
                                   "ambiguous seat '-' on multi-seat dimension"),
    "ask-pair comma split": ('tokens = [part.strip() for item in raw for part in str(item).split(",")]',
                             'tokens = [str(item).strip() for item in raw]',
                             "splits comma-separated dimensions"),
    "ask-pair refuse unknown": ('if tok not in singles:',
                                'if False:',
                                "refuses unknown, product, and owner-only tokens"),
    "finding_num ascii digits": ('m = re.fullmatch(rf"{re.escape(seat_prefix)}-([0-9]{{2}})", fid)',
                                 'm = re.fullmatch(rf"{re.escape(seat_prefix)}-(\\d{{2}})", fid)',
                                 "unicode digits"),
    "ledger unadmitted dim": ('if raw_dim not in ("", "-"):',
                              'if ADMITTED_DIM_RE.fullmatch(raw_dim) or raw_dim == "DX0":',
                              "unadmitted dimension D99"),
    "ledger unknown seat key": ('if sm and sm.group(2) not in dim_seats:',
                                'if False:',
                                "unknown seat key D0-s99"),
    "ledger negative tokens": ('if tok < 0:',
                               'if False:',
                               "negative token count"),
}


def self_test(path: Path, mutants: bool = True) -> int:
    import importlib.util
    import os
    import subprocess
    import tempfile
    scopes_file = Path(os.environ.get("FINDER_OVERLAP_SCOPES") or path.resolve().parents[3] / "dev/audit/config/scopes.json")
    spec = importlib.util.spec_from_file_location("finder_overlap_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    bad = []
    for name, ok in cases(mod).items():
        print(("ok   " if ok else "FAIL ") + name)
        if not ok:
            bad.append(name)
    if mutants:
        code, sep, tail = path.read_text().partition(SELF_TEST_MARK)
        for name, (old, new, case) in MUTANTS.items():
            if code.count(old) != 1:
                print(f"FAIL mutant {name}: needle found {code.count(old)} times in the code")
                bad.append("mutant " + name)
                continue
            with tempfile.TemporaryDirectory() as td:
                mp = Path(td) / path.name
                mp.write_text(code.replace(old, new) + sep + tail)
                (Path(td) / "plant_recall.py").write_text(path.with_name("plant_recall.py").read_text())
                p = subprocess.run([sys.executable, "-I", str(mp), "--self-test", "--no-mutants"],
                                   capture_output=True, text=True, timeout=120,
                                   env={**os.environ, "FINDER_OVERLAP_SCOPES": str(scopes_file)})
            killed = p.returncode != 0 and any(ln.startswith("FAIL") and case in ln for ln in p.stdout.splitlines())
            print(("ok   " if killed else "FAIL ") + f"mutant killed: {name} (by '{case}')")
            if not killed:
                bad.append("mutant " + name)
    print("finder_overlap self-test: " + ("FAIL " + "; ".join(bad) if bad else f"ok ({'with' if mutants else 'without'} mutants)"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
