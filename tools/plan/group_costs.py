#!/usr/bin/env python3
"""Token cost per open roster group, in percent of account A's weekly limit.

    python3 tools/plan/group_costs.py --state DIR [--roster FILE | [--repo DIR]
        [--roster-ref REF] [--roster-path PATH]]
        [--tokens FILE] [--capacity FILE] [--out FILE] [--prev FILE] [--now ISO] [--sims N]
    python3 tools/plan/group_costs.py --self-test

It reads local files and local git objects only. It never calls GitHub or
RemoteTrigger. replan.py reads the JSON it writes (`--group-costs`) and never
imports it.

Measurement basis
    A cloud seat leaves no token record on the host (token_ledger.py, THE
    CLASS). So it is priced in opus-seat-hours (osh):
        osh = wall hours from FIRED to the first RETURNED line naming the seat
              x MODEL_FACTOR[model].
    MODEL_FACTOR is the measured ratio of API-equivalent dollars per wall hour
    for local seats of each model. A local seat or the orchestrator is priced
    from its measured tokens in the token ledger (tokens.tsv). Dollars are
    converted to osh at OPUS_USD_PER_HOUR.
    scale (pct per osh) is
        (measured change in account %  -  known waste in that interval)
        divided by the osh the ledger and the token ledger hold for the same interval.
    The usage samples are capacity.json's: week_started_at at 0 %, then
    measured_at at weekly_used_pct, plus any `samples` [{t, pct}] list.

Refit on each run, which keeps classes stable
    prior   = the class's mean hours if >= MIN_SAMPLES observations, else the same
              role+size across models, else the role mean, else DEFAULT_HOURS
              (XL under MIN_SAMPLES uses 1.5x the L mean).
    recent  = the EWMA of the class's matched durations: half-life HALF_LIFE_H,
              observations up to RECENT_MAX_AGE_H old.
    samples = the number of those observations. Under MIN_SAMPLES the class
              keeps its previous blended value (or its prior).
    blended = (n*recent + K*prior)/(n + K), clamped to within +/-CLAMP of the
              previous run's blended value. The same clamp applies to scale and
              to the overhead rate.
    With zero new samples and no prior clamp, nothing moves.

A group's remaining cost: Monte Carlo over the seat counts of the closed groups
of the same size (fixer, reviewer, designer, design-reviewer fires per group).
A draw is accepted when every role's count (the reviewer's scaled by `rev_corr`)
is at least what the group has already fired; after 50 rejected draws the last
one is used. A role's remaining seats are the larger of its stage's minimum and
the draw minus what has fired. Seat hours are bootstrapped from the class's observed durations,
rescaled to the blended mean. p50 and p90 are taken over the draws.

The orchestrator and the local seats are per-hour overhead (`overhead`), not
part of any group. A planner adds overhead x the run hours of each window.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import os
import random
import re
import sys
from pathlib import Path
from datetime import datetime, timedelta, timezone

PRICE = {"opus": (5.0, 25.0), "fable": (10.0, 50.0), "sonnet": (3.0, 15.0), "haiku": (1.0, 5.0)}
# Measured 2026-12-07 over local transcripts since 2026-12-01: API-equivalent
# dollars per wall hour (opus 7.7, fable 27.8, sonnet 3.1, haiku 1.7).
OPUS_USD_PER_HOUR = 7.7
MODEL_FACTOR = {"opus": 1.0, "fable": 3.6, "sonnet": 0.40, "haiku": 0.22}
# The 2026-12-06 refusal incident (r11/incidents/usersafety-email-20261206.md):
# about 20 % of the week went to refused requests that produced nothing.
KNOWN_WASTE = [("2026-12-06T02:21:00Z", "2026-12-06T10:06:00Z", 20.0, "refusal incident 2026-12-06")]
HALF_LIFE_H = 24.0
RECENT_MAX_AGE_H = 48.0
MIN_SAMPLES = 4
K_PRIOR = 4.0
CLAMP = 0.30
MAX_SEAT_H = 20.0
DEFAULT_HOURS = {"fixer": 2.3, "reviewer": 1.9, "designer": 1.8, "design-reviewer": 1.6, "box": 2.3, "other": 1.0}
ROLES = ("fixer", "reviewer", "designer", "design-reviewer")
CLOSED = ("done", "rca-done", "absorbed", "refused", "deferred")
NO_SEAT_KINDS = ("owner-step",)
TS = re.compile(r"(20\d\d-\d\d-\d\dT\d\d:\d\d:\d\dZ)")


def iso(s: str) -> datetime:
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)


def zstr(d: datetime) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def fam(model: str | None) -> str:
    m = (model or "").lower()
    return next((k for k in PRICE if k in m), "opus")


def role_of(name: str) -> str:
    for p, r in (("design-reviewer", "design-reviewer"), ("designer", "designer"), ("reviewer", "reviewer"),
                 ("rev-", "reviewer"), ("fixer", "fixer"), ("repair", "fixer"), ("reintake", "fixer"),
                 ("hpo-fixer", "fixer"), ("mutpin", "box"), ("box", "box")):
        if name.startswith(p):
            return r
    return "other"


# ---------------------------------------------------------------- reading
def parse_ledger(lines):
    """Return (fires, returns, opened). Fires are deduplicated by trigger id."""
    fires, seen, rets, opened = [], set(), [], []
    for ln in lines:
        m = re.match(r"^FIRED (\S+) (\S+)(.*)", ln) or re.match(r"^(\S+Z) FIRED (\S+)(.*)", ln)
        if m and TS.fullmatch(m.group(1)):
            ts, name, rest = m.groups()
            t = re.search(r"trig_\w+", rest)
            key = t.group(0) if t else ts + name
            if key not in seen:
                seen.add(key)
                n = 1
                b = re.search(r"\((\d+) cloud boxes", rest) or re.search(r"\((\d+) re-split boxes", rest)
                if b:
                    n = int(b.group(1))
                run = re.search(r"run (\d\d:\d\d:\d\d)Z", rest)
                start = ts[:11] + run.group(1) + "Z" if run and ts[:11] + run.group(1) + "Z" >= ts else ts
                mod = re.search(r"\b(opus|fable|sonnet|haiku)\b", rest)
                fires.append({"t": start, "name": name, "rest": rest.strip(), "n": n,
                              "role": role_of(name), "model": mod.group(1) if mod else None,
                              "local": " local" in " " + rest or name == "local"})
        if "RETURNED" in ln:
            m = TS.search(ln)
            if m:
                rets.append((m.group(1), ln))
        m = re.search(r"OPENED #(\d+) (\S+)", ln) or re.search(r"OPENED (\S+) rc=0 PR=(\d+)", ln)
        if m:
            a, b = m.groups()
            pr, slug = (a, b) if a.isdigit() else (b, a)
            opened.append((slug.lower(), int(pr)))
    rets.sort()
    return fires, rets, opened


def match_durations(fires, rets, groups_by_key):
    """Set f['hours'] (or None) and f['group'] for each fire."""
    keys = sorted(groups_by_key, key=len, reverse=True)
    pr_to_group = {str(g.get("resume", {}).get("pr")): k for k, g in groups_by_key.items()
                   if g.get("resume", {}).get("pr")}
    times = [t for t, _ in rets]
    import bisect
    for f in fires:
        hay = (f["name"] + " " + f["rest"]).lower()
        f["group"] = next((k for k in keys if k in hay), None)
        if not f["group"]:
            m = re.search(r"#?(\d{4})\b", hay)
            f["group"] = pr_to_group.get(m.group(1)) if m else None
        ks = set(re.findall(r"\b(\d{4})\b", f["name"]))
        slug = re.sub(r"^(design-reviewer|designer|reviewer|fixer|repair|reintake)-", "", f["name"])
        slug = re.sub(r"-(\d{4}.*|resume\d*|r\d+|repair\d*|conflict|remerge.*|red|part.*)$", "", slug)
        if len(slug) > 8:
            ks.add(slug)
        f["hours"] = None
        if f["local"] or f["n"] != 1:
            continue
        i = bisect.bisect_right(times, f["t"])
        for t, ln in rets[i:]:
            if (iso(t) - iso(f["t"])).total_seconds() > MAX_SEAT_H * 3600:
                break
            if any(k in ln for k in ks):
                f["hours"] = (iso(t) - iso(f["t"])).total_seconds() / 3600
                break


def load_tokens(path):
    rows = []
    if path and os.path.exists(path):
        with open(path) as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                i, o = PRICE[fam(r.get("model"))]
                usd = (int(r["input_tokens"]) * i + int(r["output_tokens"]) * o
                       + int(r["cache_creation_input_tokens"]) * i * 1.25
                       + int(r["cache_read_input_tokens"]) * i * 0.1) / 1e6
                rows.append((r["t"][:19] + "Z", r["seat_class"], usd))
    return rows


def usage_samples(cap):
    acc = next((a for a in cap.get("accounts", []) if a.get("id") == "A"), {})
    s = []
    if acc.get("week_started_at"):
        s.append((acc["week_started_at"], 0.0))
    for x in acc.get("samples", []) or cap.get("usage_samples", []) or []:
        if x.get("account", "A") == "A":
            s.append((x["t"], float(x["pct"])))
    if cap.get("measured_at") and "weekly_used_pct" in acc:
        s.append((cap["measured_at"], float(acc["weekly_used_pct"])))
    return sorted(set(s))


def _roster_lib():
    """tools/audit/seat/roster_lib.py, the one owner of which roster a tool reads."""
    seat = str(Path(__file__).resolve().parent.parent / "audit" / "seat")
    if seat not in sys.path:
        sys.path.insert(0, seat)
    import roster_lib
    return roster_lib


def load_roster(args):
    """(roster, round) -- `--roster FILE` wins, and names no round unless
    `--round` does; otherwise the roster is `roster_lib`'s answer: read at
    `--roster-ref` (default `roster_lib.reader_ref`'s, the newest round's
    roster branch, or MAIN_REF when absent) from `--roster-path` (default the newest roster in that
    ref's tree). No round is named here (owner ruling 2026-11-22); a roster
    that cannot be found refuses, never falls back."""
    if args.roster:
        return _roster_lib().load_roster_file(args.roster), args.round
    rl = _roster_lib()
    ref = rl.reader_ref(args.repo, args.roster_ref)
    try:
        path = rl.roster_path(args.repo, ref, args.roster_path)
        roster = rl.show_roster(args.repo, ref, path)
    except rl.RosterNotFound as exc:
        raise SystemExit(f"group_costs: REFUSED: {exc}") from exc
    return roster, args.round if args.round is not None else rl.roster_round(path)


# ---------------------------------------------------------------- model
def cls_key(role, model, size):
    return f"{role}/{fam(model)}/{size if role == 'fixer' else '-'}"


def model_for(g, role="fixer"):
    gm = (g or {}).get("model")
    if isinstance(gm, str):
        return gm or "opus"
    if isinstance(gm, dict):
        return gm.get(role) or "opus"
    return "opus"


def fire_class(f, gmap):
    g = gmap.get(f["group"]) if f.get("group") else None
    size = (g or {}).get("size") or "-"
    model = f["model"] or model_for(g, "reviewer" if f["role"] == "reviewer" else "fixer")
    return cls_key(f["role"], model, size)


def fit_classes(fires, gmap, now, prev):
    obs = collections.defaultdict(list)
    for f in fires:
        if f["hours"] is not None and f["t"] <= zstr(now) and f["role"] != "box":
            obs[fire_class(f, gmap)].append((f["t"], f["hours"]))
    role_obs = collections.defaultdict(list)
    for k, v in obs.items():
        role_obs[k.split("/")[0]].extend(h for _, h in v)
    keys = set(obs) | set((prev or {}).get("classes", {}))
    for r in ROLES:
        for m in ("opus", "fable", "sonnet", "haiku"):
            for s in (("S", "M", "L", "XL") if r == "fixer" else ("-",)):
                keys.add(cls_key(r, m, s))
    out = {}
    for k in sorted(keys):
        role, model, size = k.split("/")
        same_role = [h for kk, v in obs.items() if kk.split("/")[0] == role and kk.split("/")[2] == size
                     for _, h in v]
        hist = [h for _, h in obs.get(k, [])]
        if len(hist) >= MIN_SAMPLES:
            prior_h = sum(hist) / len(hist)
        elif same_role:
            prior_h = sum(same_role) / len(same_role)
        elif role_obs.get(role):
            prior_h = sum(role_obs[role]) / len(role_obs[role])
        else:
            prior_h = DEFAULT_HOURS.get(role, 1.0)
        if size == "XL" and len(hist) < MIN_SAMPLES:
            lk = [h for kk, v in obs.items() if kk.startswith(f"{role}/") and kk.endswith("/L") for _, h in v]
            prior_h = 1.5 * (sum(lk) / len(lk) if lk else prior_h)
        w_sum = h_sum = 0.0
        n = 0
        for t, h in obs.get(k, []):
            age = (now - iso(t)).total_seconds() / 3600
            if 0 <= age <= RECENT_MAX_AGE_H:
                w = 0.5 ** (age / HALF_LIFE_H)
                w_sum += w
                h_sum += w * h
                n += 1
        recent = h_sum / w_sum if w_sum else None
        pv = ((prev or {}).get("classes", {}).get(k) or {}).get("blended_hours")
        if n >= MIN_SAMPLES:
            raw = (n * recent + K_PRIOR * prior_h) / (n + K_PRIOR)
        else:
            raw = pv if pv is not None else prior_h
        blended = raw if pv is None else min(max(raw, pv * (1 - CLAMP)), pv * (1 + CLAMP))
        out[k] = {"prior_hours": round(prior_h, 3), "recent_hours": None if recent is None else round(recent, 3),
                  "blended_hours": round(blended, 4), "samples": n,
                  "obs": [h for _, h in obs.get(k, [])] or [prior_h]}
    return out


def seat_osh(f, classes, gmap):
    # A mutation box's wall time is dominated by the mutation run, not by tokens:
    # it is priced as an M fixer of its model (stated default).
    k = cls_key("fixer", f["model"] or "opus", "M") if f["role"] == "box" else fire_class(f, gmap)
    c = classes.get(k)
    h = c["blended_hours"] if c else DEFAULT_HOURS.get(f["role"], 1.0)
    return f["n"] * h * MODEL_FACTOR[k.split("/")[1]]


def calibrate(fires, classes, gmap, tokens, samples, prev, now):
    """Return the scale (pct per osh), the overhead in osh per hour, and the record."""
    cal = {"samples": samples, "known_waste": KNOWN_WASTE}
    prev_scale = (prev or {}).get("scale")
    if len(samples) < 2:
        cal["note"] = "fewer than two usage samples; scale kept"
        return prev_scale or 0.0, None, cal
    t0, p0 = samples[0]
    t1, p1 = samples[-1]
    hours = (iso(t1) - iso(t0)).total_seconds() / 3600
    waste = sum(p for a, b, p, _ in KNOWN_WASTE if t0 <= a and b <= t1)
    cloud = [f for f in fires if t0 <= f["t"] <= t1 and not f["local"]]
    cloud_osh = sum(seat_osh(f, classes, gmap) for f in cloud)
    loc_usd = sum(u for t, c, u in tokens if t0 <= t <= t1)
    loc_osh = loc_usd / OPUS_USD_PER_HOUR
    osh = cloud_osh + loc_osh
    raw = (p1 - p0 - waste) / osh if osh else 0.0
    scale = raw if not prev_scale else min(max(raw, prev_scale * (1 - CLAMP)), prev_scale * (1 + CLAMP))
    # overhead: local + orchestrator, EWMA-free mean over the trailing 24 h of the token ledger
    lo = zstr(now - timedelta(hours=24))
    oh_usd = sum(u for t, c, u in tokens if lo <= t <= zstr(now))
    have = [t for t, _, _ in tokens if lo <= t <= zstr(now)]
    oh_rate = (oh_usd / OPUS_USD_PER_HOUR / 24.0) if have else loc_osh / hours
    pv_oh = (prev or {}).get("overhead", {}).get("osh_per_hour")
    if pv_oh:
        oh_rate = min(max(oh_rate, pv_oh * (1 - CLAMP)), pv_oh * (1 + CLAMP))
    by_role = collections.Counter()
    for f in cloud:
        by_role[f["role"]] += f["n"]
    predicted = scale * osh + waste
    cal.update({"interval": [t0, t1], "hours": round(hours, 2), "measured_pct": p1 - p0,
                "waste_pct": waste, "cloud_fires": sum(by_role.values()), "cloud_fires_by_role": dict(by_role),
                "cloud_osh": round(cloud_osh, 1), "local_usd": round(loc_usd, 1), "local_osh": round(loc_osh, 1),
                "scale_raw": raw, "scale": scale, "clamped": raw != scale,
                "reproduced_pct": round(predicted, 2),
                "reproduced_pct_per_hour": round(predicted / hours, 3),
                "null_control": "scale x ledger osh + known waste over the interval equals the measured change"
                                " (exact when unclamped); the share between roles rests on the duration proxy",
                "sensitivity_waste_counted_as_work": {"scale": (p1 - p0) / osh if osh else None}})
    return scale, oh_rate, cal


def counts_by_size(gmap, fires):
    per = collections.defaultdict(collections.Counter)
    for f in fires:
        if f.get("group") and f["role"] in ROLES:
            per[f["group"]][f["role"]] += 1
    # The reviewers that fired under an older PR number are not mapped back to their group; correct for them.
    mapped = sum(v["reviewer"] for v in per.values())
    unmapped = sum(1 for f in fires if f["role"] == "reviewer" and not f.get("group"))
    rev_corr = (mapped + unmapped) / mapped if mapped else 1.0
    dist = collections.defaultdict(list)
    for k, c in per.items():
        g = gmap[k]
        if g.get("resume", {}).get("stage") in ("done", "rca-done"):
            dist[g.get("size") or "M"].append({r: c[r] for r in ROLES})
    return per, dist, rev_corr


def stage_of(g, opened):
    r = g.get("resume", {})
    s = r.get("stage") or "not-started"
    pr = r.get("pr") or opened.get(g["group"].lower())
    nxt = (r.get("next_step") or "") + " " + (r.get("note") or "")
    if g.get("kind") in NO_SEAT_KINDS or "no fixer dispatch" in nxt or "owner's act" in nxt:
        return "owner-act", pr
    if s == "carries-open":
        return "carries-open", pr
    if pr:
        return "pr-open", pr
    if s in ("in-progress", "fixing", "handoff", "review", "in-review", "in-flight"):
        return "fixing", pr
    return s, pr


#: The seat draw when no closed group of the size has fired: one fixer, one reviewer.
ONE_SEAT_POOL = [{"fixer": 1, "reviewer": 1, "designer": 0, "design-reviewer": 0}]


def simulate(g, stage, fired, dist, rev_corr, classes, scale, rng, sims):
    size = g.get("size") or "M"
    fm, rm = model_for(g, "fixer"), model_for(g, "reviewer")
    if stage == "owner-act":
        return 0.0, 0.0, {}, None
    if stage == "carries-open":
        pool, fired, size_used = dist.get("S") or dist.get(size) or ONE_SEAT_POOL, collections.Counter(), "S"
    else:
        size_used = size if dist.get(size) else ("L" if size == "XL" and dist.get("L") else "M")
        pool = dist.get(size_used) or ONE_SEAT_POOL
    minimum = collections.Counter()
    if stage == "pr-open":
        minimum["reviewer"] = 1
    elif stage == "fixing":
        minimum.update({"fixer": 0.5, "reviewer": 1})
    else:
        minimum.update({"fixer": 1, "reviewer": 1})
    xl = 1.5 if size in ("XL",) else 1.0  # non-fixer seats of an XL group; the XL fixer class carries its own hours
    models = {"fixer": fm, "reviewer": rm, "designer": "opus", "design-reviewer": "opus"}
    out, seats = [], collections.Counter()
    for _ in range(sims):
        for _try in range(50):
            d = rng.choice(pool)
            ok = all(d.get(r, 0) * (rev_corr if r == "reviewer" else 1) >= fired.get(r, 0) for r in ROLES)
            if ok:
                break
        tot = 0.0
        for r in ROLES:
            want = d.get(r, 0) * (rev_corr if r == "reviewer" else 1)
            rem = max(minimum.get(r, 0), want - fired.get(r, 0))
            if rem <= 0:
                continue
            seats[r] += rem
            k = cls_key(r, models[r], size)
            c = classes.get(k) or classes.get(cls_key(r, "opus", size))
            mean_obs = sum(c["obs"]) / len(c["obs"])
            whole, frac = int(rem), rem - int(rem)
            for i in range(whole + (1 if frac else 0)):
                h = rng.choice(c["obs"]) * c["blended_hours"] / mean_obs
                tot += (frac if i == whole else 1.0) * h * MODEL_FACTOR[fam(models[r])] * (1.0 if r in ("fixer",) else xl)
        out.append(tot * scale)
    out.sort()
    p50, p90 = out[len(out) // 2], out[int(0.9 * (len(out) - 1))]
    return p50, p90, {r: round(v / sims, 2) for r, v in seats.items()}, size_used


def windows_report(cap, groups_total, oh_pct_h):
    rows = []
    burn = cap.get("burn_pct_per_hour_A")
    for w in cap.get("windows", []):
        if w.get("kind") != "run":
            continue
        a, b = w["from"], w.get("to")
        h = (iso(b) - iso(a)).total_seconds() / 3600 if b else None
        acc = next((x for x in cap["accounts"] if x["id"] == w["account"]), {})
        if w["account"] == "A" and "weekly_used_pct" in acc and b:
            capa = 100.0 - acc["weekly_used_pct"]
        elif "usable_hours_after_reset" in acc and burn:
            capa = acc["usable_hours_after_reset"] * burn
        elif w["account"] == "A" and not b:
            capa = 100.0
        else:
            capa = None
        rows.append({"account": w["account"], "from": a, "to": b, "hours": h, "capacity_pct": capa,
                     "overhead_pct": None if h is None else round(h * oh_pct_h, 2),
                     "for_groups_pct": None if (capa is None or h is None) else round(capa - h * oh_pct_h, 2)})
    before = [r for r in rows if r["to"]]
    tot_for_groups = sum(r["for_groups_pct"] or 0 for r in before)
    return {"runs": rows, "capacity_for_groups_before_reset_pct": round(tot_for_groups, 2),
            "open_work_p50_pct": round(groups_total[0], 2), "open_work_p90_pct": round(groups_total[1], 2),
            "fits_before_last_reset_p50": groups_total[0] <= tot_for_groups,
            "fits_before_last_reset_p90": groups_total[1] <= tot_for_groups,
            "note": "B's capacity = usable_hours_after_reset x burn_pct_per_hour_A (assumes B's 60 h are at A's burn rate)"}


def build(args, ledger_lines, roster, tokens, cap, prev, now):
    rng = random.Random(args.seed)
    groups = roster["groups"] if isinstance(roster["groups"], list) else list(roster["groups"].values())
    gmap = {g["group"].lower(): g for g in groups}
    fires, rets, opened_l = parse_ledger(ledger_lines)
    fires = [f for f in fires if f["t"] <= zstr(now)]
    match_durations(fires, rets, gmap)
    opened = {}
    for slug, pr in opened_l:
        for k in sorted(gmap, key=len, reverse=True):
            if k in slug or slug in k:
                opened[gmap[k]["group"].lower()] = pr
                break
    classes = fit_classes(fires, gmap, now, prev)
    scale, oh_rate, cal = calibrate(fires, classes, gmap, tokens, usage_samples(cap), prev, now)
    per, dist, rev_corr = counts_by_size(gmap, fires)
    res, t50, t90 = {}, 0.0, 0.0
    for g in groups:
        if (g.get("resume", {}).get("stage") or "not-started") in CLOSED:
            continue
        stage, pr = stage_of(g, opened)
        fired = per.get(g["group"].lower(), collections.Counter())
        p50, p90, seats, size_used = simulate(g, stage, fired, dist, rev_corr, classes, scale, rng, args.sims)
        fm = model_for(g, "fixer")
        res[g["group"]] = {"stage": stage, "pr": pr, "size": g.get("size"), "class": cls_key("fixer", fm, g.get("size") or "M"),
                           "p50": round(p50, 3), "p90": round(p90, 3), "seats": seats,
                           "basis": (f"{stage}: remaining seats sampled from closed {size_used} groups"
                                     f" (n={len(dist.get(size_used, []))}) less fired so far {dict(fired)}"
                                     if stage != "owner-act" else "owner act, no seat")}
        t50 += p50
        t90 += p90
    sum_p90 = t90
    # The p90 of a sum is below the sum of p90s; for the total use p50 + sqrt(sum (p90-p50)^2).
    tot90 = t50 + math.sqrt(sum((v["p90"] - v["p50"]) ** 2 for v in res.values()))
    classes_out = {}
    for k, c in classes.items():
        f = MODEL_FACTOR[k.split("/")[1]] * scale
        classes_out[k] = {"prior": round(c["prior_hours"] * f, 4),
                          "recent": None if c["recent_hours"] is None else round(c["recent_hours"] * f, 4),
                          "blended": round(c["blended_hours"] * f, 4), "samples": c["samples"],
                          "blended_hours": c["blended_hours"], "prior_hours": c["prior_hours"],
                          "recent_hours": c["recent_hours"], "observations": len(c["obs"])}
    oh_pct = (oh_rate or 0.0) * scale
    return {
        "unit": "pct_week_A",
        "generated_at": zstr(now),
        "scale": scale,
        "scale_unit": "pct_week_A per opus-seat-hour",
        "calibration": cal,
        "overhead": {"osh_per_hour": oh_rate, "pct_per_hour": round(oh_pct, 4),
                     "what": "orchestrator + local seats, from the token ledger, trailing 24 h"},
        "classes": classes_out,
        "by_role_model_size": {k: {"p50_pct_per_seat": v["blended"], "seat_hours": v["blended_hours"]}
                               for k, v in classes_out.items()},
        "seat_counts_closed_groups": {s: {"n": len(l), **{r: round(sum(x[r] for x in l) / len(l)
                                      * (rev_corr if r == "reviewer" else 1), 2) for r in ROLES}}
                                      for s, l in dist.items()},
        "reviewer_unmapped_correction": round(rev_corr, 3),
        "groups": res,
        "totals": {"p50": round(t50, 2), "p90_of_total": round(tot90, 2), "sum_of_p90": round(sum_p90, 2)},
        "windows": windows_report(cap, (t50, tot90), oh_pct),
        "params": {"half_life_h": HALF_LIFE_H, "recent_max_age_h": RECENT_MAX_AGE_H, "min_samples": MIN_SAMPLES,
                   "k_prior": K_PRIOR, "clamp": CLAMP, "model_factor": MODEL_FACTOR,
                   "opus_usd_per_hour": OPUS_USD_PER_HOUR, "sims": args.sims, "seed": args.seed},
    }


# ---------------------------------------------------------------- self-test
def self_test():
    now = iso("2026-12-07T00:00:00Z")
    roster = {"groups": [
        {"group": "G-ALPHA-WORK", "size": "M", "model": {"fixer": "opus"}, "resume": {"stage": "done"}},
        {"group": "G-BRAVO-WORK", "size": "M", "model": {"fixer": "opus"}, "resume": {"stage": "done"}},
        {"group": "G-OPEN", "size": "M", "model": {"fixer": "opus"}, "resume": {"stage": "in-progress", "pr": 9001}},
        {"group": "G-NEW", "size": "S", "model": "sonnet", "resume": {"stage": "not-started"}},
        {"group": "G-OWN", "size": "S", "kind": "owner-step", "model": None, "resume": {"stage": "not-started"}},
    ]}

    def ledger(extra_fix_h=None, n_recent=0):
        L = []
        t = iso("2026-12-04T18:00:00Z")
        for i, g in enumerate(("g-alpha-work", "g-bravo-work", "g-alpha-work", "g-bravo-work")):
            a = t + timedelta(hours=i)
            L.append(f"FIRED {zstr(a)} fixer-{g} trig_F{i}")
            L.append(f"{zstr(a + timedelta(hours=2))} RETURNED handoff/{g} abc")
            L.append(f"FIRED {zstr(a + timedelta(hours=3))} reviewer-{g} trig_R{i}")
            L.append(f"{zstr(a + timedelta(hours=4))} RETURNED verdict {g} ok")
        for i in range(n_recent):
            a = now - timedelta(hours=10 - i)
            L.append(f"FIRED {zstr(a)} fixer-g-bravo-work-repair{i} trig_X{i}")
            L.append(f"{zstr(a + timedelta(hours=extra_fix_h))} RETURNED handoff/g-bravo-work-repair{i} x")
        return L

    cap = {"measured_at": "2026-12-06T23:46:00Z", "burn_pct_per_hour_A": 1.8,
           "accounts": [{"id": "A", "weekly_used_pct": 50, "week_started_at": "2026-12-04T00:00:00Z"},
                        {"id": "B", "usable_hours_after_reset": 10}],
           "windows": [{"kind": "run", "account": "A", "from": "2026-12-07T00:00:00Z", "to": "2026-12-07T05:00:00Z"}]}
    a = argparse.Namespace(sims=400, seed=1)
    global KNOWN_WASTE
    saved, KNOWN_WASTE = KNOWN_WASTE, []
    try:
        tokens = [("2026-12-06T12:00:00Z", "orchestrator", 77.0)]
        r1 = build(a, ledger(), roster, tokens, cap, None, now)
        # null control: the calibration reproduces the measured change
        assert abs(r1["calibration"]["reproduced_pct"] - 50) < 1e-6, r1["calibration"]
        # owner act costs nothing; open PR (M) and fresh group (S) both cost > 0
        assert r1["groups"]["G-OWN"]["p50"] == 0.0
        assert r1["groups"]["G-OPEN"]["p50"] > 0 and r1["groups"]["G-NEW"]["p50"] > 0
        assert "G-ALPHA-WORK" not in r1["groups"]
        # zero new samples: a refit with the previous output changes nothing
        r2 = build(a, ledger(), roster, tokens, cap, r1, now)
        for k in r1["classes"]:
            assert r1["classes"][k]["blended"] == r2["classes"][k]["blended"], k
        assert r1["scale"] == r2["scale"]
        # a spike in one class moves only that class, and by at most CLAMP
        r3 = build(a, ledger(extra_fix_h=15, n_recent=6), roster, tokens, cap, r1, now)
        k = "fixer/opus/M"
        assert r3["classes"][k]["blended_hours"] > r1["classes"][k]["blended_hours"]
        assert abs(r3["classes"][k]["blended_hours"] - round(r1["classes"][k]["blended_hours"] * 1.30, 4)) < 1e-3  # the spike hits the +30 % clamp exactly
        for kk in r1["classes"]:
            if kk != k:
                assert r3["classes"][kk]["blended_hours"] == r1["classes"][kk]["blended_hours"], kk
        assert abs(r3["scale"] / r1["scale"] - 1) <= 0.30 + 1e-9
        # under MIN_SAMPLES the class does not move: three recent samples stay under the floor of four
        r4 = build(a, ledger(extra_fix_h=15, n_recent=3), roster, tokens, cap, r1, now)
        assert r4["classes"][k]["blended_hours"] == r1["classes"][k]["blended_hours"]
    finally:
        KNOWN_WASTE = saved
    # which roster, and so which round's state paths, is roster_lib's answer, never a literal:
    # a throwaway repository whose `side` branch alone carries a round-7 roster over main's round 6
    import subprocess
    import tempfile
    rl = _roster_lib()
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
    from throwaway_git import throwaway_git_environ, throwaway_git_init
    with throwaway_git_environ(), tempfile.TemporaryDirectory() as td:
        repo = os.path.join(td, "repo")
        rdir = Path(repo) / rl.ROSTERS_DIR
        rdir.mkdir(parents=True)
        throwaway_git_init(repo, "-q", "-b", "main")

        def commit(name, r):
            (rdir / name).write_text(json.dumps(r), encoding="utf-8")
            subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
            subprocess.run(["git", "-C", repo, "commit", "-q", "-m", name], check=True)
        r6 = {"groups": roster["groups"][:2]}
        commit("wave-r6-groups.json", r6)
        subprocess.run(["git", "-C", repo, "checkout", "-q", "-b", "side"], check=True)
        commit("wave-r7-groups.json", roster)
        subprocess.run(["git", "-C", repo, "checkout", "-q", "main"], check=True)
        ns = argparse.Namespace(roster=None, repo=repo, roster_ref="side", roster_path=None, round=None)
        assert load_roster(ns) == (roster, 7), "the newest roster at --roster-ref, and its round"
        assert load_roster(argparse.Namespace(**{**vars(ns), "roster_path": f"{rl.ROSTERS_DIR}/wave-r6-groups.json"})) == (r6, 6)
        assert load_roster(argparse.Namespace(**{**vars(ns), "roster_ref": "main"})) == (r6, 6), "null control: main's roster"
        assert load_roster(argparse.Namespace(**{**vars(ns), "round": 9})) == (roster, 9), "--round overrides"
        try:
            load_roster(argparse.Namespace(**{**vars(ns), "roster_path": f"{rl.ROSTERS_DIR}/wave-r0-absent.json"}))
            raise AssertionError("a roster path the ref does not carry was read")
        except SystemExit as exc:
            assert "REFUSED" in str(exc), exc
    # a group with open carries and no closed group of size S or its own size draws the one-seat
    # default pool, as every other stage does, never an empty one
    cls = {"fixer/opus/M": {"obs": [2.0], "blended_hours": 2.0},
           "reviewer/opus/-": {"obs": [1.0], "blended_hours": 1.0}}
    got = simulate({"size": "M"}, "carries-open", collections.Counter(), {}, 1.0, cls, 1.0, random.Random(1), 5)
    assert got == (3.0, 3.0, {"fixer": 1.0, "reviewer": 1.0}, "S"), got
    # main's default state paths take the round from the roster, or --round with a --roster fixture
    with tempfile.TemporaryDirectory() as td:
        def state(n):
            d = os.path.join(td, f"s{n}")
            os.makedirs(os.path.join(d, f"r{n}", "capacity"))
            with open(os.path.join(d, "seat-ledger.md"), "w") as fh:
                fh.write("\n".join(ledger()) + "\n")
            with open(os.path.join(d, f"r{n}", "capacity", "capacity.json"), "w") as fh:
                json.dump(cap, fh)
            return d
        rf = os.path.join(td, "roster.json")
        with open(rf, "w") as fh:
            json.dump(roster, fh)
        common = ["--now", "2026-12-07T00:00:00Z", "--sims", "50"]
        d = state(7)
        assert main(["--state", d, "--roster", rf, "--round", "7", *common]) is None
        assert sorted(json.load(open(os.path.join(d, "r7", "capacity", "group-costs.json")))["groups"]) == ["G-NEW", "G-OPEN", "G-OWN"]
        try:  # a fixture roster names no round: refused, never a guessed one
            main(["--state", state(8), "--roster", rf, *common])
            raise AssertionError("a --roster fixture with no --round wrote to a guessed round")
        except SystemExit as exc:
            assert exc.code == 2, exc
    print("group_costs self-test: ok (null control, zero-sample stability, spike isolation, clamp, min samples, roster resolution, state paths)")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--state", default=os.environ.get("HPO_STATE"),
                    help="the orchestrator's state directory (default: $HPO_STATE)")
    ap.add_argument("--roster", help="a roster JSON file (a fixture); pass --round with it for the default paths")
    ap.add_argument("--repo", default=".", help="the checkout the roster is read from (default: .)")
    ap.add_argument("--roster-ref", help="the ref the roster is read at (default: roster_lib.reader_ref's)")
    ap.add_argument("--roster-path", help="the roster's path at that ref (default: the newest roster there)")
    ap.add_argument("--round", type=int, help="the round whose state paths are the defaults (default: the roster's)")
    ap.add_argument("--ledger")
    ap.add_argument("--tokens")
    ap.add_argument("--capacity")
    ap.add_argument("--out")
    ap.add_argument("--prev")
    ap.add_argument("--now")
    ap.add_argument("--sims", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=20261207)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if not a.state:
        ap.error("--state (or HPO_STATE) is required: the state directory holding the seat ledger")
    S = a.state
    roster, round_n = load_roster(a)
    if round_n is None and not (a.capacity and a.out):
        ap.error("--roster FILE names no round: pass --round, or --capacity and --out")
    rdir = os.path.join(S, f"r{round_n}", "capacity")
    ledger = a.ledger or os.path.join(S, "seat-ledger.md")
    capf = a.capacity or os.path.join(rdir, "capacity.json")
    out = a.out or os.path.join(rdir, "group-costs.json")
    prevf = a.prev or out
    prev = json.load(open(prevf)) if os.path.exists(prevf) else None
    now = iso(a.now) if a.now else datetime.now(timezone.utc).replace(microsecond=0)
    res = build(a, open(ledger, errors="replace").read().splitlines(), roster,
                load_tokens(a.tokens or os.path.join(S, "scorecard/tokens.tsv")),
                json.load(open(capf)), prev, now)
    for c in res["classes"].values():
        c.pop("obs", None)
    tmp = out + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=False)
    os.replace(tmp, out)
    w = res["windows"]
    print(f"group_costs: {len(res['groups'])} groups, scale {res['scale']:.4f} pct/osh, "
          f"open work p50 {w['open_work_p50_pct']} p90 {w['open_work_p90_pct']} vs capacity for groups "
          f"{w['capacity_for_groups_before_reset_pct']} -> {out}")


if __name__ == "__main__":
    sys.exit(main())
